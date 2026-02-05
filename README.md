# PDF Workflow Automation

Automated pipeline that monitors a Google Drive folder for new PDF files and processes them through AI-powered analysis, posting results to Slack and Notion.

## What It Does

```
Google Drive (PDF) → Extract Text → GPT-4o Analysis → Slack + Notion
```

When a new PDF is uploaded to your monitored Google Drive folder:

1. **Downloads** the PDF automatically
2. **Extracts** text content using PyPDF2
3. **Analyzes** with GPT-4o to generate:
   - Executive Summary (3 sentences)
   - Key Terms (5 critical terms)
   - Tweet Thread Draft (3 viral tweets)
4. **Posts** Summary + Key Terms to Slack
5. **Creates** a Notion page with all content

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

| Variable | Description |
|----------|-------------|
| `OPENAI_API_KEY` | OpenAI API key |
| `SLACK_BOT_TOKEN` | Slack bot token (xoxb-...) |
| `SLACK_CHANNEL_ID` | Target Slack channel ID |
| `NOTION_TOKEN` | Notion integration token |
| `NOTION_DATABASE_ID` | Target Notion database ID |
| `GOOGLE_CREDENTIALS_JSON` | Path to service account JSON |
| `GOOGLE_DRIVE_FOLDER_ID` | Google Drive folder ID to monitor |

### 3. Setup Services

<details>
<summary><b>Google Drive Setup</b></summary>

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable the Google Drive API
4. Create a Service Account and download the JSON key
5. Place the JSON file in `credentials/google_service_account.json`
6. Share your target Drive folder with the service account email

</details>

<details>
<summary><b>Slack Setup</b></summary>

1. Go to [Slack API](https://api.slack.com/apps)
2. Create a new app → From scratch
3. Add OAuth scopes: `chat:write`, `channels:read`
4. Install to workspace and copy the Bot Token
5. Invite the bot to your target channel

</details>

<details>
<summary><b>Notion Setup</b></summary>

1. Go to [Notion Integrations](https://www.notion.so/my-integrations)
2. Create new integration and copy the token
3. Create a database with these properties:
   - `Name` (title)
   - `Summary` (rich text)
   - `Key Terms` (multi-select)
   - `Status` (select)
4. Share the database with your integration

</details>

<details>
<summary><b>OpenAI Setup</b></summary>

1. Go to [OpenAI Platform](https://platform.openai.com/api-keys)
2. Create a new API key
3. Ensure you have access to GPT-4o

</details>

### 4. Run

```bash
# Test authentication
python main.py --test

# Process once and exit
python main.py --once

# Run continuous monitoring (polls every 60s)
python main.py
```

## Project Structure

```
├── main.py                 # Entry point & monitoring loop
├── config.py               # Environment configuration
├── requirements.txt        # Python dependencies
├── .env.example            # Environment template
├── auth/
│   ├── google_drive_auth.py
│   ├── openai_auth.py
│   ├── slack_auth.py
│   └── notion_auth.py
├── services/
│   ├── ai_processor.py     # GPT-4o analysis
│   ├── pdf_extractor.py    # PDF text extraction
│   ├── drive_monitor.py    # Drive folder monitoring
│   ├── slack_poster.py     # Slack messaging
│   ├── notion_creator.py   # Notion page creation
│   └── history_tracker.py  # Duplicate prevention
└── credentials/            # Google service account JSON
```

## Features

- **Duplicate Prevention**: Tracks processed files in `history.json`
- **Graceful Shutdown**: Ctrl+C finishes current file before stopping
- **Error Resilience**: Continues processing if one file fails
- **Rich Formatting**: Slack Block Kit messages, Notion callout blocks
- **Token Logging**: Tracks OpenAI API usage per document

## Requirements

- Python 3.10+
- Google Drive API access
- OpenAI API key (GPT-4o access)
- Slack workspace with bot permissions
- Notion workspace with integration

## License

MIT
