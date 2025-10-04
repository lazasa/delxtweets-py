from __future__ import annotations
import os
import sys
import time
import argparse
from typing import List, Optional, Dict, Any
from datetime import datetime
import tweepy
from dateutil import parser as dateparser


ACCESS_TOKEN: Optional[str] = os.getenv("ACCESS_TOKEN")
ACCESS_TOKEN_SECRET: Optional[str] = os.getenv("ACCESS_TOKEN_SECRET")
API_KEY: Optional[str] = os.getenv("API_KEY")
API_KEY_SECRET: Optional[str] = os.getenv("API_KEY_SECRET")
BEARER_TOKEN: Optional[str] = os.getenv("BEARER_TOKEN")


# Client setup
def make_client() -> tweepy.Client:
    if not (API_KEY and API_KEY_SECRET and ACCESS_TOKEN and ACCESS_TOKEN_SECRET):
        print(API_KEY)
        print("ERROR: Missing required environment variables.")
        sys.exit(1)

    return tweepy.Client(
        bearer_token=BEARER_TOKEN,
        consumer_key=API_KEY,
        consumer_secret=API_KEY_SECRET,
        access_token=ACCESS_TOKEN,
        access_token_secret=ACCESS_TOKEN_SECRET,
        return_type=dict,
        wait_on_rate_limit=True,
    )


def get_my_user_id(client: tweepy.Client) -> str:
    resp: Dict[str, Any] = client.get_me()
    if not resp or "data" not in resp:
        raise RuntimeError("Unable to fetch authenticated user.")
    return str(resp["data"]["id"])


# Parse CLI args
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Delete your tweets.")
    parser.add_argument("--dry-run", action="store_true",
                        help="Preview deletions only.")
    parser.add_argument(
        "--since", help="Only delete tweets created at/after this date (YYYY-MM-DD).")
    parser.add_argument(
        "--until", help="Only delete tweets created before this date (YYYY-MM-DD).")
    parser.add_argument("--max", type=int, default=500,
                        help="Maximum tweets to process (default 500).")
    parser.add_argument("--confirm", action="store_true",
                        help="Actually perform deletions.")
    return parser.parse_args()


# Helper
def tweet_in_range(created_at: str, since_dt: Optional[datetime], until_dt: Optional[datetime]) -> bool:
    t: datetime = dateparser.parse(created_at)
    if since_dt and t < since_dt:
        return False
    if until_dt and t >= until_dt:
        return False
    return True


# Main logic
def delete_tweets() -> None:
    # Get CLI args and tweepy client
    args = parse_args()
    since_dt: Optional[datetime] = dateparser.parse(
        args.since) if args.since else None
    until_dt: Optional[datetime] = dateparser.parse(
        args.until) if args.until else None

    client: tweepy.Client = make_client()
    user_id: str = get_my_user_id(client)
    print(f"Authenticated as user {user_id}")

    # Start processing tweets
    processed: int = 0
    deleted: int = 0
    next_token: Optional[str] = None

    while processed < args.max:
        resp: Dict[str, Any] = client.get_users_tweets(
            id=user_id,
            max_results=min(100, args.max - processed),
            pagination_token=next_token,
            tweet_fields=["created_at", "id", "text"],
        )

        tweets: List[Dict[str, Any]] = resp.get("data", [])
        meta: Dict[str, Any] = resp.get("meta", {})
        next_token = meta.get("next_token")

        if not tweets:
            print("No more tweets found.")
            break

        for tw in tweets:
            processed += 1
            tid: str = str(tw["id"])
            created_at: str = tw["created_at"]
            snippet: str = tw.get("text", "").replace("\n", " ")[:80]

            if not tweet_in_range(created_at, since_dt, until_dt):
                continue

            print(f"[MATCH] {tid} at {created_at}: {snippet!r}")

            if args.dry_run or not args.confirm:
                continue

            try:
                result: Dict[str, Any] = client.delete_tweet(
                    tid, user_auth=True)  # type: ignore
                if result.get("data", {}).get("deleted"):
                    deleted += 1
                    print(f"  -> Deleted")
                else:
                    print(f"  -> Failed: {result}")
            except tweepy.TweepyException as e:
                print(f"  -> Error deleting {tid}: {e}")
                if hasattr(e, "response") and getattr(e, "response", None) is not None:
                    if e.response.status_code == 429:
                        print("Rate limited. Sleeping 60s...")
                        time.sleep(60)

            time.sleep(0.5)  # small safety delay

            if processed >= args.max:
                break

        if not next_token:
            break

    print(f"Done. Processed={processed}, Deleted={deleted}")


if __name__ == "__main__":
    delete_tweets()
