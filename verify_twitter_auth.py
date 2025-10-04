import os
import sys
import tweepy


def main() -> None:
    api_key = os.getenv("API_KEY")
    api_key_secret = os.getenv("API_KEY_SECRET")
    access_token = os.getenv("ACCESS_TOKEN")
    access_token_secret = os.getenv("ACCESS_TOKEN_SECRET")

    if not all([api_key, api_key_secret, access_token, access_token_secret]):
        print("❌ Missing one or more environment variables.")
        sys.exit(1)

    try:
        client = tweepy.Client(
            consumer_key=api_key,
            consumer_secret=api_key_secret,
            access_token=access_token,
            access_token_secret=access_token_secret,
            return_type=dict,
        )

        me = client.get_me()
        if not me or "data" not in me:
            print("❌ Could not get user info. Check your keys.")
            sys.exit(1)

        user = me["data"]
        print("✅ Authenticated successfully!")
        print(f"   ID: {user.get('id')}")
        print(f"   Username: @{user.get('username')}")
        print(f"   Name: {user.get('name')}")

        print("\n🔍 Testing write permission with a dry tweet...")
        result = client.create_tweet(
            text="Test tweet for API verification. Will delete soon.")
        tweet_id = result.get("data", {}).get("id")

        if tweet_id:
            print("   ✅ Tweet posted successfully (Write permission OK).")
            client.delete_tweet(tweet_id)
            print("   🧹 Cleaned up test tweet.")
        else:
            print("   ⚠️ Could not post test tweet (maybe Read-only app).")

    except tweepy.TweepyException as e:
        print(f"❌ Tweepy error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
