# Google API Setup

One-time setup to enable Gmail, Calendar, and Drive access for cloud Minty.

---

## Quick Start

If you already have Google Cloud credentials:

```bash
# 1. Place your credentials file
cp /path/to/credentials.json .google_credentials.json

# 2. Install dependencies
pip3 install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client

# 3. Authorize (opens browser)
python3 scripts/google_auth.py

# 4. Test
python3 scripts/drive_helper.py list --limit 5
```

---

## Full Setup Guide

### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select existing)
3. Note the project name

### Step 2: Enable APIs

In the Cloud Console, go to **APIs & Services > Library** and enable:
- **Gmail API**
- **Google Calendar API**
- **Google Drive API**

### Step 3: Create OAuth Credentials

1. Go to **APIs & Services > Credentials**
2. Click **Create Credentials > OAuth client ID**
3. If prompted, configure the OAuth consent screen:
   - User type: External (or Internal if using Workspace)
   - App name: "Cloud Minty" (or whatever you prefer)
   - Add your email as a test user
4. For Application type, select **Desktop app**
5. Name it (e.g., "Cloud Minty Desktop")
6. Click **Create**
7. **Download JSON** — save as `.google_credentials.json` in the repo root

### Step 4: Install Dependencies

```bash
pip3 install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

### Step 5: Authorize

```bash
python3 scripts/google_auth.py
```

This opens a browser. Sign in and grant permissions for:
- Gmail (read)
- Calendar (read)
- Drive (read)

Token is saved to `.google_token.json` (auto-refreshes).

---

## Usage

### Google Drive

```bash
# List files in root
python3 scripts/drive_helper.py list

# List files in a folder
python3 scripts/drive_helper.py list <folder_id>

# Search files
python3 scripts/drive_helper.py search "quarterly report"

# Read a file (Docs/Sheets exported as text)
python3 scripts/drive_helper.py read <file_id>

# Get file metadata
python3 scripts/drive_helper.py info <file_id>

# Navigate by path
python3 scripts/drive_helper.py path "Research/Papers/draft.md"

# Show folder tree
python3 scripts/drive_helper.py tree --depth 3
```

### Gmail

```bash
# List inbox
python3 scripts/gmail_helper.py inbox --limit 10

# Search
python3 scripts/gmail_helper.py search "from:collaborator subject:paper"

# Read message
python3 scripts/gmail_helper.py read <message_id>

# Get unread counts
python3 scripts/gmail_helper.py unread

# List labels
python3 scripts/gmail_helper.py labels

# Download attachments
python3 scripts/gmail_helper.py download <message_id> --output-dir ./downloads
```

### Calendar

```bash
# Today's events (all calendars)
python3 scripts/calendar_helper.py today

# Upcoming events
python3 scripts/calendar_helper.py upcoming --days 7

# List calendars
python3 scripts/calendar_helper.py list-calendars
```

---

## Files

| File | Purpose | Commit? |
|:-----|:--------|:--------|
| `scripts/google_auth.py` | OAuth setup script | Yes |
| `scripts/drive_helper.py` | Drive operations | Yes |
| `scripts/gmail_helper.py` | Gmail operations | Yes |
| `scripts/calendar_helper.py` | Calendar operations | Yes |
| `.google_credentials.json` | OAuth client credentials | **NO** (in .gitignore) |
| `.google_token.json` | User access token | **NO** (in .gitignore) |

---

## Troubleshooting

### "Not authorized" error
Run `python3 scripts/google_auth.py` to authorize.

### "Credentials file not found"
Download OAuth credentials from Google Cloud Console and save as `.google_credentials.json` in repo root.

### Token expired
The token auto-refreshes. If issues persist, delete `.google_token.json` and re-run auth.

### "Access blocked: This app's request is invalid"
Your OAuth consent screen may need configuration. Add yourself as a test user in Cloud Console.

### Rate limits
Google APIs have quotas. For heavy use, check [API quotas](https://console.cloud.google.com/apis/api/drive.googleapis.com/quotas).

---

## Security Notes

- **Never commit** `.google_credentials.json` or `.google_token.json`
- These files are in `.gitignore` by default
- Tokens grant read access to your Gmail, Calendar, and Drive
- Revoke access anytime at [Google Account Permissions](https://myaccount.google.com/permissions)
