# Delete Tweet Python

A Python script to bulk delete your Twitter/X tweets with flexible filtering options.

## Features

- **Bulk delete tweets** from your Twitter/X account
- **Date range filtering** - delete tweets from specific time periods
- **Dry run mode** - preview deletions before executing
- **Rate limit handling** - automatically waits when hitting API limits
- **Progress tracking** - shows processed and deleted tweet counts
- **Safe defaults** - requires explicit confirmation to actually delete

## Prerequisites

- Python 3.10+
- Twitter/X Developer Account with API access
- App with **Read and Write** permissions

## Installation

1. Clone this repository:
   ```bash
   git clone <your-repo-url>
   cd delete-tweet-py
   ```

2. Install dependencies using uv:
   ```bash
   uv sync
   ```

3. Copy the environment template:
   ```bash
   copy .env.example .env  # Windows
   cp .env.example .env    # Linux/Mac
   ```

4. Fill in your Twitter API credentials in `.env`:
   ```env
   API_KEY=your_api_key
   API_KEY_SECRET=your_api_key_secret
   BEARER_TOKEN=your_bearer_token
   ACCESS_TOKEN=your_access_token
   ACCESS_TOKEN_SECRET=your_access_token_secret
   ```

## Usage

### Test Authentication
First, verify your API credentials work:
```bash
uv run verify_twitter_auth.py
```

### Basic Commands

**Preview deletions (safe to run):**
```bash
uv run delete_tweets.py --dry-run --max 10
```

**Delete recent tweets:**
```bash
uv run delete_tweets.py --confirm --max 50
```

**Delete tweets from date range:**
```bash
uv run delete_tweets.py --confirm --since 2023-01-01 --until 2024-01-01 --max 100
```

**Delete all tweets (up to limit):**
```bash
uv run delete_tweets.py --confirm --max 1000
```

### Command Line Options

- `--dry-run` - Preview only, don't actually delete
- `--confirm` - Actually perform deletions (⚠️ **required** for real deletions)
- `--since YYYY-MM-DD` - Only delete tweets created after this date
- `--until YYYY-MM-DD` - Only delete tweets created before this date
- `--max N` - Maximum number of tweets to process (default: 500)

## Safety Features

- **Explicit confirmation required** - Must use `--confirm` flag to actually delete
- **Dry run by default** - Preview mode when no `--confirm` flag
- **Rate limit respect** - Automatically waits when hitting API limits
- **Processing limits** - Default max of 500 tweets (configurable)
- **Progress feedback** - Shows what's being processed and deleted

## Example Workflows

1. **Test run** (see what would be deleted):
   ```bash
   uv run delete_tweets.py --dry-run --max 10
   ```

2. **Delete old tweets** (before 2023):
   ```bash
   uv run delete_tweets.py --confirm --until 2023-01-01 --max 200
   ```

3. **Delete recent spam** (last 30 days):
   ```bash
   uv run delete_tweets.py --confirm --since 2024-09-01 --max 50
   ```

## License

MIT License

## ⚠️ Important Notes

- **Irreversible action** - Deleted tweets cannot be recovered
- **Always test first** - Use `--dry-run` before real deletions
- **API limits apply** - Twitter has rate limits for deletions
- **Account security** - Keep your `.env` file secure and never commit it