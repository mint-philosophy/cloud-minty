#!/usr/bin/env python3
"""
gmail_helper.py - Read Gmail messages for cloud Minty.

Capabilities:
- List recent messages (inbox, specific labels)
- Read message content
- Search messages
- Get unread counts
- List and download attachments

Usage:
    python3 gmail_helper.py inbox [--limit 10]
    python3 gmail_helper.py label "Label Name" [--limit 10]
    python3 gmail_helper.py read <message_id>
    python3 gmail_helper.py search "from:someone subject:grant"
    python3 gmail_helper.py unread
    python3 gmail_helper.py labels
    python3 gmail_helper.py attachments <message_id>
    python3 gmail_helper.py download <message_id> [--output-dir DIR]

Output: JSON to stdout for easy parsing by the assistant.
"""

import argparse
import base64
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

# Paths
SCRIPT_DIR = Path(__file__).parent
PROJECT_DIR = SCRIPT_DIR.parent
TOKEN_FILE = PROJECT_DIR / '.google_token.json'

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']


def get_service():
    """Get authenticated Gmail service."""
    if not TOKEN_FILE.exists():
        print(json.dumps({"error": "Not authorized. Run google_auth.py first."}))
        sys.exit(1)

    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    return build('gmail', 'v1', credentials=creds)


def get_label_id(service, label_name: str) -> Optional[str]:
    """Get label ID from label name."""
    results = service.users().labels().list(userId='me').execute()
    labels = results.get('labels', [])
    for label in labels:
        if label['name'].lower() == label_name.lower():
            return label['id']
    return None


def parse_message(msg: Dict[str, Any], include_body: bool = False) -> Dict[str, Any]:
    """Parse a Gmail message into a clean dict."""
    headers = {h['name'].lower(): h['value'] for h in msg['payload'].get('headers', [])}

    # Parse date
    date_str = headers.get('date', '')
    try:
        for fmt in ['%a, %d %b %Y %H:%M:%S %z', '%d %b %Y %H:%M:%S %z']:
            try:
                dt = datetime.strptime(date_str.split(' (')[0].strip(), fmt)
                date_str = dt.strftime('%Y-%m-%d %H:%M')
                break
            except ValueError:
                continue
    except Exception:
        pass

    result = {
        'id': msg['id'],
        'thread_id': msg['threadId'],
        'subject': headers.get('subject', '(no subject)'),
        'from': headers.get('from', 'unknown'),
        'to': headers.get('to', ''),
        'date': date_str,
        'snippet': msg.get('snippet', ''),
        'labels': msg.get('labelIds', []),
        'unread': 'UNREAD' in msg.get('labelIds', []),
    }

    if include_body:
        body = extract_body(msg['payload'])
        result['body'] = body

    return result


def extract_body(payload: Dict[str, Any]) -> str:
    """Extract plain text body from message payload."""
    if 'body' in payload and payload['body'].get('data'):
        return base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8', errors='replace')

    if 'parts' in payload:
        for part in payload['parts']:
            if part.get('mimeType') == 'text/plain':
                if part.get('body', {}).get('data'):
                    return base64.urlsafe_b64decode(part['body']['data']).decode('utf-8', errors='replace')
            if 'parts' in part:
                result = extract_body(part)
                if result:
                    return result

    return ''


def list_messages(service, label_ids: List[str] = None, query: str = None, limit: int = 10) -> List[Dict]:
    """List messages with optional filters."""
    kwargs = {'userId': 'me', 'maxResults': limit}
    if label_ids:
        kwargs['labelIds'] = label_ids
    if query:
        kwargs['q'] = query

    results = service.users().messages().list(**kwargs).execute()
    messages = results.get('messages', [])

    parsed = []
    for msg_ref in messages:
        msg = service.users().messages().get(userId='me', id=msg_ref['id'], format='full').execute()
        parsed.append(parse_message(msg))

    return parsed


def read_message(service, message_id: str) -> Dict:
    """Read a specific message with full body."""
    msg = service.users().messages().get(userId='me', id=message_id, format='full').execute()
    return parse_message(msg, include_body=True)


def get_unread_counts(service) -> Dict[str, int]:
    """Get unread counts for inbox."""
    counts = {}

    results = service.users().messages().list(userId='me', labelIds=['INBOX', 'UNREAD'], maxResults=1).execute()
    counts['inbox'] = results.get('resultSizeEstimate', 0)

    return counts


def extract_attachments_info(payload: Dict[str, Any], attachments: List[Dict] = None) -> List[Dict]:
    """Recursively extract attachment info from message payload."""
    if attachments is None:
        attachments = []

    if 'body' in payload and payload['body'].get('attachmentId'):
        attachments.append({
            'id': payload['body']['attachmentId'],
            'filename': payload.get('filename', 'unknown'),
            'mimeType': payload.get('mimeType', 'application/octet-stream'),
            'size': payload['body'].get('size', 0)
        })

    if 'parts' in payload:
        for part in payload['parts']:
            extract_attachments_info(part, attachments)

    return attachments


def list_attachments(service, message_id: str) -> List[Dict]:
    """List all attachments in a message."""
    msg = service.users().messages().get(userId='me', id=message_id, format='full').execute()
    return extract_attachments_info(msg['payload'])


def download_attachment(service, message_id: str, attachment_id: str, filename: str, output_dir: Path) -> Dict:
    """Download a specific attachment and save to file."""
    attachment = service.users().messages().attachments().get(
        userId='me', messageId=message_id, id=attachment_id
    ).execute()

    data = base64.urlsafe_b64decode(attachment['data'])

    safe_filename = "".join(c for c in filename if c.isalnum() or c in '._- ')
    if not safe_filename:
        safe_filename = 'attachment'

    output_path = output_dir / safe_filename

    counter = 1
    original_stem = output_path.stem
    while output_path.exists():
        output_path = output_dir / f"{original_stem}_{counter}{output_path.suffix}"
        counter += 1

    output_path.write_bytes(data)

    return {
        'filename': safe_filename,
        'saved_as': str(output_path),
        'size': len(data)
    }


def download_all_attachments(service, message_id: str, output_dir: Path) -> List[Dict]:
    """Download all attachments from a message."""
    attachments = list_attachments(service, message_id)
    results = []

    output_dir.mkdir(parents=True, exist_ok=True)

    for att in attachments:
        try:
            result = download_attachment(
                service, message_id, att['id'], att['filename'], output_dir
            )
            result['original_filename'] = att['filename']
            result['status'] = 'success'
            results.append(result)
        except Exception as e:
            results.append({
                'original_filename': att['filename'],
                'status': 'error',
                'error': str(e)
            })

    return results


def main():
    parser = argparse.ArgumentParser(description='Gmail helper for cloud Minty')
    subparsers = parser.add_subparsers(dest='command', required=True)

    # inbox command
    inbox_parser = subparsers.add_parser('inbox', help='List inbox messages')
    inbox_parser.add_argument('--limit', type=int, default=10)

    # label command
    label_parser = subparsers.add_parser('label', help='List messages with a specific label')
    label_parser.add_argument('label_name', help='Label name')
    label_parser.add_argument('--limit', type=int, default=10)

    # read command
    read_parser = subparsers.add_parser('read', help='Read a specific message')
    read_parser.add_argument('message_id', help='Message ID')

    # search command
    search_parser = subparsers.add_parser('search', help='Search messages')
    search_parser.add_argument('query', help='Gmail search query')
    search_parser.add_argument('--limit', type=int, default=10)

    # unread command
    subparsers.add_parser('unread', help='Get unread counts')

    # labels command
    subparsers.add_parser('labels', help='List all labels')

    # attachments command
    attach_parser = subparsers.add_parser('attachments', help='List attachments in a message')
    attach_parser.add_argument('message_id', help='Message ID')

    # download command
    download_parser = subparsers.add_parser('download', help='Download attachments from a message')
    download_parser.add_argument('message_id', help='Message ID')
    download_parser.add_argument('--output-dir', '-o', type=str, default='.')

    args = parser.parse_args()
    service = get_service()

    if args.command == 'inbox':
        messages = list_messages(service, label_ids=['INBOX'], limit=args.limit)
        print(json.dumps({'messages': messages}, indent=2))

    elif args.command == 'label':
        label_id = get_label_id(service, args.label_name)
        if not label_id:
            print(json.dumps({'error': f'Label "{args.label_name}" not found'}))
            sys.exit(1)
        messages = list_messages(service, label_ids=[label_id], limit=args.limit)
        print(json.dumps({'messages': messages}, indent=2))

    elif args.command == 'read':
        message = read_message(service, args.message_id)
        print(json.dumps({'message': message}, indent=2))

    elif args.command == 'search':
        messages = list_messages(service, query=args.query, limit=args.limit)
        print(json.dumps({'messages': messages}, indent=2))

    elif args.command == 'unread':
        counts = get_unread_counts(service)
        print(json.dumps({'unread': counts}, indent=2))

    elif args.command == 'labels':
        results = service.users().labels().list(userId='me').execute()
        labels = [{'id': l['id'], 'name': l['name']} for l in results.get('labels', [])]
        print(json.dumps({'labels': labels}, indent=2))

    elif args.command == 'attachments':
        attachments = list_attachments(service, args.message_id)
        print(json.dumps({'attachments': attachments}, indent=2))

    elif args.command == 'download':
        output_dir = Path(args.output_dir)
        results = download_all_attachments(service, args.message_id, output_dir)
        print(json.dumps({'downloaded': results}, indent=2))


if __name__ == '__main__':
    main()
