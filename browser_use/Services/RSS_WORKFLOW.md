# RSS Feed Workflow Guide

## How RSS Feeds Work

### Analogy
Think of an RSS feed like a bulletin board:
- The bulletin board shows the latest 40 announcements
- You walk by and check it once a day
- You remember which announcements you've already seen
- You only read the new ones

### Technical Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    RSS Feed Server                          │
│            (https://rsshub.app/huggingface/...)            │
│                                                             │
│  Returns XML with latest 40 papers                         │
│  Updates whenever Hugging Face adds new papers             │
└─────────────────────────────────────────────────────────────┘
                            ▲
                            │ HTTP GET Request
                            │ (You initiate this)
                            │
┌─────────────────────────────────────────────────────────────┐
│                    Your Application                         │
│                                                             │
│  1. Fetch feed (every 24 hours via scheduler)              │
│  2. Parse XML → Article objects                            │
│  3. Check each article's GUID against database             │
│  4. Process new articles only                              │
│  5. Store in database                                      │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    SQLite Database                          │
│                                                             │
│  articles table:                                           │
│  - guid (unique identifier)                                │
│  - title, url, abstract, etc.                              │
│  - ai_interest_score                                       │
│  - reviewed_status                                         │
└─────────────────────────────────────────────────────────────┘
```

## Scheduling Options

### Option 1: Windows Task Scheduler (Native)
- Schedule Python script to run daily at 6 AM
- No additional dependencies
- Runs even when Python IDE is closed

### Option 2: Python Scheduler (schedule library)
```python
import schedule
import time

schedule.every().day.at("06:00").do(fetch_and_process_feeds)

while True:
    schedule.run_pending()
    time.sleep(60)
```

### Option 3: n8n (Future Integration)
- Visual workflow builder
- Can trigger based on time or events
- Easy to add notifications, webhooks, etc.

## Detecting New Content

### The GUID (Globally Unique Identifier)
Every RSS article has a unique ID:

```python
# Example from Hugging Face feed:
article_guid = "https://arxiv.org/abs/2410.12345"

# Check if we've seen it before:
if guid_exists_in_database(article_guid):
    print("Already processed, skip")
else:
    print("New article! Process it")
    save_to_database(article)
```

### First Run vs. Subsequent Runs

**First Run:**
- Database is empty
- All 40 articles in feed are "new"
- Process all of them
- Store their GUIDs

**Subsequent Runs (next day):**
- Feed has 40 articles (some old, some new)
- Maybe 5 are new papers from today
- Your DB already has GUIDs for the 35 old papers
- Only process the 5 new ones

## Feed Polling Best Practices

1. **Be Respectful**: Don't poll more than once per hour
2. **Handle Errors**: Feed might be temporarily down
3. **Cache Results**: Store the raw feed temporarily
4. **Check Etag/Last-Modified**: Some feeds tell you if content changed
5. **Use User-Agent**: Identify your application in requests

## Example: Daily Workflow

```
6:00 AM - Scheduler triggers script
  │
  ├─ Fetch RSS feed from RSSHub
  │   └─ Returns 40 papers (mix of old and new)
  │
  ├─ Parse XML → Article objects
  │
  ├─ For each article:
  │   ├─ Check GUID in database
  │   ├─ If new:
  │   │   ├─ Score with Azure OpenAI (0-5)
  │   │   ├─ Extract tags (practical/theoretical, etc.)
  │   │   ├─ If score > 3: Generate summary
  │   │   └─ Save to database
  │   └─ If exists: Skip
  │
  └─ Generate markdown digest
      └─ Save to: daily_digest_2025-10-15.md
```

## Key Takeaways

✅ **RSS is pull-based** - You must check the feed regularly
✅ **Use a scheduler** - Cron, Task Scheduler, or n8n
✅ **Track GUIDs** - To identify new vs. seen articles
✅ **Poll daily** - Perfect for "Daily Papers" feeds
✅ **Store everything** - Build historical database for trends

## What's Next

After you run `uv pip install -r requirements.txt`, we can:
1. Test the RSS parser
2. Build the database layer
3. Integrate Azure OpenAI for scoring
4. Set up the scheduler
