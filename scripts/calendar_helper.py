#!/usr/bin/env python3
"""
calendar_helper.py - Read Google Calendar for cloud Minty.

Capabilities:
- List today's events
- List upcoming events
- List calendars

Usage:
    python3 calendar_helper.py today [--calendar all]
    python3 calendar_helper.py upcoming [--days 7]
    python3 calendar_helper.py list-calendars

Output: JSON to stdout for easy parsing by the assistant.

Note: Timezone is configurable via LOCAL_TZ constant.
"""

import argparse
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any
from zoneinfo import ZoneInfo

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

# Configure timezone (change as needed)
LOCAL_TZ = ZoneInfo('America/New_York')  # US Eastern for DC

# Paths
SCRIPT_DIR = Path(__file__).parent
PROJECT_DIR = SCRIPT_DIR.parent
TOKEN_FILE = PROJECT_DIR / '.google_token.json'

SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']


def get_service():
    """Get authenticated Calendar service."""
    if not TOKEN_FILE.exists():
        print(json.dumps({"error": "Not authorized. Run google_auth.py first."}))
        sys.exit(1)

    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    return build('calendar', 'v3', credentials=creds)


def convert_to_local(dt_str: str) -> str:
    """Convert an ISO datetime string to local timezone."""
    if not dt_str or 'T' not in dt_str:
        return dt_str
    try:
        dt = datetime.fromisoformat(dt_str)
        dt_local = dt.astimezone(LOCAL_TZ)
        return dt_local.isoformat()
    except Exception:
        return dt_str


def parse_event(event: Dict[str, Any]) -> Dict[str, Any]:
    """Parse a calendar event into a clean dict with local timezone."""
    start = event.get('start', {})
    end = event.get('end', {})

    start_str = start.get('dateTime', start.get('date', ''))
    end_str = end.get('dateTime', end.get('date', ''))
    all_day = 'date' in start and 'dateTime' not in start

    start_local = convert_to_local(start_str) if not all_day else start_str
    end_local = convert_to_local(end_str) if not all_day else end_str

    return {
        'id': event.get('id', ''),
        'summary': event.get('summary', '(no title)'),
        'description': event.get('description', ''),
        'location': event.get('location', ''),
        'start': start_local,
        'end': end_local,
        'all_day': all_day,
        'status': event.get('status', ''),
        'html_link': event.get('htmlLink', ''),
    }


def list_events(service, calendar_id: str = 'primary',
                time_min: datetime = None, time_max: datetime = None,
                limit: int = 50) -> List[Dict]:
    """List events from a calendar within a time range."""
    if time_min is None:
        time_min = datetime.now(LOCAL_TZ).replace(hour=0, minute=0, second=0, microsecond=0)
    elif time_min.tzinfo is None:
        time_min = time_min.replace(tzinfo=LOCAL_TZ)

    if time_max is None:
        time_max = time_min + timedelta(days=1)
    elif time_max.tzinfo is None:
        time_max = time_max.replace(tzinfo=LOCAL_TZ)

    events_result = service.events().list(
        calendarId=calendar_id,
        timeMin=time_min.isoformat(),
        timeMax=time_max.isoformat(),
        maxResults=limit,
        singleEvents=True,
        orderBy='startTime'
    ).execute()

    events = events_result.get('items', [])
    return [parse_event(e) for e in events]


def list_calendars(service) -> List[Dict]:
    """List all accessible calendars."""
    result = service.calendarList().list().execute()
    calendars = result.get('items', [])
    return [
        {
            'id': cal['id'],
            'summary': cal.get('summary', ''),
            'primary': cal.get('primary', False),
            'access_role': cal.get('accessRole', ''),
        }
        for cal in calendars
    ]


def get_all_events_today(service) -> List[Dict]:
    """Get events from all calendars for today."""
    calendars = list_calendars(service)
    all_events = []

    today_start = datetime.now(LOCAL_TZ).replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)

    for cal in calendars:
        try:
            events = list_events(service, cal['id'], today_start, today_end)
            for e in events:
                e['calendar_name'] = cal['summary']
            all_events.extend(events)
        except Exception:
            continue

    all_events.sort(key=lambda x: x['start'])
    return all_events


def main():
    parser = argparse.ArgumentParser(description='Calendar helper for cloud Minty')
    subparsers = parser.add_subparsers(dest='command', required=True)

    # today command
    today_parser = subparsers.add_parser('today', help='List today\'s events')
    today_parser.add_argument('--calendar', default='all', help='Calendar ID or "all"')

    # upcoming command
    upcoming_parser = subparsers.add_parser('upcoming', help='List upcoming events')
    upcoming_parser.add_argument('--days', type=int, default=7)
    upcoming_parser.add_argument('--calendar', default='primary')

    # list-calendars command
    subparsers.add_parser('list-calendars', help='List all calendars')

    args = parser.parse_args()
    service = get_service()

    if args.command == 'today':
        if args.calendar == 'all':
            events = get_all_events_today(service)
        else:
            events = list_events(service, args.calendar)
        print(json.dumps({'events': events}, indent=2))

    elif args.command == 'upcoming':
        now = datetime.now(LOCAL_TZ)
        end = now + timedelta(days=args.days)
        events = list_events(service, args.calendar, now, end)
        print(json.dumps({'events': events}, indent=2))

    elif args.command == 'list-calendars':
        calendars = list_calendars(service)
        print(json.dumps({'calendars': calendars}, indent=2))


if __name__ == '__main__':
    main()
