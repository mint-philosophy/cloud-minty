#!/usr/bin/env python3
"""
google_auth.py - OAuth2 authorization for Google APIs.

Run this once to authorize. It will open a browser for you to grant permissions,
then save the tokens locally for future use.

Usage:
    python3 google_auth.py

Outputs:
    ../.google_token.json - saved OAuth tokens (auto-refreshes)

Required:
    pip3 install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
"""

import os
import sys
from pathlib import Path

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
except ImportError:
    print("Missing required packages. Install with:")
    print("  pip3 install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client")
    sys.exit(1)

# Scopes for Gmail, Calendar, and Drive
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',      # Read email
    'https://www.googleapis.com/auth/calendar.readonly',   # Read calendar
    'https://www.googleapis.com/auth/drive.readonly',      # Read Drive files
]

# Paths
SCRIPT_DIR = Path(__file__).parent
PROJECT_DIR = SCRIPT_DIR.parent
CREDENTIALS_FILE = PROJECT_DIR / '.google_credentials.json'
TOKEN_FILE = PROJECT_DIR / '.google_token.json'


def main():
    """Run OAuth flow and save tokens."""

    if not CREDENTIALS_FILE.exists():
        print(f"ERROR: Credentials file not found at {CREDENTIALS_FILE}")
        print()
        print("To set up Google API access:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a project (or select existing)")
        print("3. Enable Gmail API, Calendar API, and Drive API")
        print("4. Create OAuth 2.0 credentials (Desktop app type)")
        print("5. Download and save as .google_credentials.json in repo root")
        sys.exit(1)

    creds = None

    # Check for existing token
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
        print(f"Found existing token at {TOKEN_FILE}")

    # If no valid creds, do the OAuth flow
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Token expired, refreshing...")
            creds.refresh(Request())
        else:
            print("Starting OAuth flow...")
            print("A browser window will open. Sign in and grant permissions.")
            print()

            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE), SCOPES
            )
            creds = flow.run_local_server(port=0)

        # Save the token
        with open(TOKEN_FILE, 'w') as f:
            f.write(creds.to_json())
        print(f"Token saved to {TOKEN_FILE}")

    # Verify access
    print()
    print("Authorization successful!")
    print()
    print("Granted scopes:")
    for scope in SCOPES:
        name = scope.split('/')[-1]
        print(f"  - {name}")
    print()
    print("You can now use the helper scripts:")
    print("  - drive_helper.py  (Google Drive)")
    print("  - gmail_helper.py  (Gmail)")
    print("  - calendar_helper.py (Calendar)")


if __name__ == '__main__':
    main()
