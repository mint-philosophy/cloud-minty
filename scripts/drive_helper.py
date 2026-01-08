#!/usr/bin/env python3
"""
drive_helper.py - Read Google Drive files for cloud Minty.

Capabilities:
- List files and folders
- Read file contents (Docs, Sheets, text files, PDFs)
- Search by name or content
- Navigate folder hierarchies
- Get file metadata

Usage:
    python3 drive_helper.py list [folder_id] [--limit 20]
    python3 drive_helper.py search "query" [--limit 20]
    python3 drive_helper.py read <file_id> [--format text|json]
    python3 drive_helper.py info <file_id>
    python3 drive_helper.py path "folder/subfolder/file.txt"
    python3 drive_helper.py tree [folder_id] [--depth 2]

Output: JSON to stdout for easy parsing by the assistant.

Note: For Google Docs/Sheets, content is exported as plain text.
      For binary files (images, PDFs), metadata is returned instead.
"""

import argparse
import json
import sys
import io
from pathlib import Path
from typing import Optional, List, Dict, Any

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

# Paths
SCRIPT_DIR = Path(__file__).parent
PROJECT_DIR = SCRIPT_DIR.parent
TOKEN_FILE = PROJECT_DIR / '.google_token.json'

SCOPES = ['https://www.googleapis.com/auth/drive.readonly']

# MIME types
GOOGLE_DOC = 'application/vnd.google-apps.document'
GOOGLE_SHEET = 'application/vnd.google-apps.spreadsheet'
GOOGLE_SLIDES = 'application/vnd.google-apps.presentation'
GOOGLE_FOLDER = 'application/vnd.google-apps.folder'

# Export formats for Google Workspace files
EXPORT_FORMATS = {
    GOOGLE_DOC: 'text/plain',
    GOOGLE_SHEET: 'text/csv',
    GOOGLE_SLIDES: 'text/plain',
}

# Text-readable MIME types
TEXT_MIMES = [
    'text/plain',
    'text/markdown',
    'text/csv',
    'text/html',
    'application/json',
    'application/xml',
    'text/xml',
]


def get_service():
    """Get authenticated Drive service."""
    if not TOKEN_FILE.exists():
        print(json.dumps({"error": "Not authorized. Run google_auth.py first."}))
        sys.exit(1)

    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    return build('drive', 'v3', credentials=creds)


def list_files(service, folder_id: str = None, limit: int = 20,
               file_type: str = None) -> List[Dict]:
    """List files, optionally in a specific folder."""
    query_parts = ["trashed = false"]

    if folder_id:
        query_parts.append(f"'{folder_id}' in parents")

    if file_type == 'folder':
        query_parts.append(f"mimeType = '{GOOGLE_FOLDER}'")
    elif file_type == 'file':
        query_parts.append(f"mimeType != '{GOOGLE_FOLDER}'")

    query = " and ".join(query_parts)

    results = service.files().list(
        q=query,
        pageSize=limit,
        fields="files(id, name, mimeType, size, modifiedTime, parents)",
        orderBy="modifiedTime desc"
    ).execute()

    files = results.get('files', [])
    return [format_file(f) for f in files]


def search_files(service, query: str, limit: int = 20) -> List[Dict]:
    """Search for files by name or content."""
    # Use fullText for content search, name for filename
    search_query = f"fullText contains '{query}' and trashed = false"

    results = service.files().list(
        q=search_query,
        pageSize=limit,
        fields="files(id, name, mimeType, size, modifiedTime, parents)",
        orderBy="modifiedTime desc"
    ).execute()

    files = results.get('files', [])
    return [format_file(f) for f in files]


def get_file_info(service, file_id: str) -> Dict:
    """Get detailed file metadata."""
    file = service.files().get(
        fileId=file_id,
        fields="id, name, mimeType, size, modifiedTime, createdTime, parents, webViewLink, description"
    ).execute()
    return format_file(file, detailed=True)


def read_file(service, file_id: str) -> Dict:
    """Read file contents."""
    # First get file info
    file = service.files().get(
        fileId=file_id,
        fields="id, name, mimeType, size"
    ).execute()

    mime_type = file.get('mimeType', '')
    name = file.get('name', '')

    result = {
        'id': file_id,
        'name': name,
        'mimeType': mime_type,
    }

    # Handle Google Workspace files (export)
    if mime_type in EXPORT_FORMATS:
        export_mime = EXPORT_FORMATS[mime_type]
        request = service.files().export_media(fileId=file_id, mimeType=export_mime)
        content = request.execute()
        result['content'] = content.decode('utf-8', errors='replace')
        result['exported_as'] = export_mime
        return result

    # Handle text files (download)
    if mime_type in TEXT_MIMES or name.endswith(('.md', '.txt', '.json', '.csv', '.py', '.js', '.yaml', '.yml')):
        request = service.files().get_media(fileId=file_id)
        fh = io.BytesIO()
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()
        content = fh.getvalue().decode('utf-8', errors='replace')
        result['content'] = content
        return result

    # Binary files - return metadata only
    result['content'] = None
    result['note'] = f"Binary file ({mime_type}). Use webViewLink to access."

    # Try to get webViewLink
    file_detail = service.files().get(
        fileId=file_id,
        fields="webViewLink"
    ).execute()
    result['webViewLink'] = file_detail.get('webViewLink')

    return result


def resolve_path(service, path: str) -> Optional[str]:
    """Resolve a path like 'folder/subfolder/file.txt' to a file ID."""
    parts = [p for p in path.split('/') if p]

    if not parts:
        return 'root'

    current_id = 'root'

    for part in parts:
        # Search for item with this name in current folder
        query = f"name = '{part}' and '{current_id}' in parents and trashed = false"
        results = service.files().list(
            q=query,
            fields="files(id, name, mimeType)",
            pageSize=1
        ).execute()

        files = results.get('files', [])
        if not files:
            return None

        current_id = files[0]['id']

    return current_id


def get_tree(service, folder_id: str = 'root', depth: int = 2,
             current_depth: int = 0, prefix: str = "") -> List[str]:
    """Get folder tree as text lines."""
    if current_depth >= depth:
        return []

    lines = []
    files = list_files(service, folder_id, limit=50)

    # Sort: folders first, then files
    folders = [f for f in files if f['type'] == 'folder']
    regular_files = [f for f in files if f['type'] != 'folder']
    sorted_files = folders + regular_files

    for i, f in enumerate(sorted_files):
        is_last = (i == len(sorted_files) - 1)
        connector = "└── " if is_last else "├── "

        if f['type'] == 'folder':
            lines.append(f"{prefix}{connector}{f['name']}/")
            # Recurse
            new_prefix = prefix + ("    " if is_last else "│   ")
            lines.extend(get_tree(service, f['id'], depth, current_depth + 1, new_prefix))
        else:
            lines.append(f"{prefix}{connector}{f['name']}")

    return lines


def format_file(f: Dict, detailed: bool = False) -> Dict:
    """Format file info for output."""
    result = {
        'id': f.get('id'),
        'name': f.get('name'),
        'type': 'folder' if f.get('mimeType') == GOOGLE_FOLDER else 'file',
        'mimeType': f.get('mimeType'),
    }

    if f.get('size'):
        result['size'] = int(f['size'])

    if f.get('modifiedTime'):
        result['modified'] = f['modifiedTime'][:10]  # Just date

    if detailed:
        if f.get('createdTime'):
            result['created'] = f['createdTime'][:10]
        if f.get('webViewLink'):
            result['webViewLink'] = f['webViewLink']
        if f.get('description'):
            result['description'] = f['description']
        if f.get('parents'):
            result['parents'] = f['parents']

    return result


def main():
    parser = argparse.ArgumentParser(description='Google Drive helper for cloud Minty')
    subparsers = parser.add_subparsers(dest='command', required=True)

    # list command
    list_parser = subparsers.add_parser('list', help='List files in a folder')
    list_parser.add_argument('folder_id', nargs='?', default=None,
                            help='Folder ID (default: root)')
    list_parser.add_argument('--limit', type=int, default=20)
    list_parser.add_argument('--type', choices=['file', 'folder'],
                            help='Filter by type')

    # search command
    search_parser = subparsers.add_parser('search', help='Search for files')
    search_parser.add_argument('query', help='Search query')
    search_parser.add_argument('--limit', type=int, default=20)

    # read command
    read_parser = subparsers.add_parser('read', help='Read file contents')
    read_parser.add_argument('file_id', help='File ID')

    # info command
    info_parser = subparsers.add_parser('info', help='Get file metadata')
    info_parser.add_argument('file_id', help='File ID')

    # path command
    path_parser = subparsers.add_parser('path', help='Resolve path to file ID')
    path_parser.add_argument('path', help='Path like "folder/subfolder/file.txt"')

    # tree command
    tree_parser = subparsers.add_parser('tree', help='Show folder tree')
    tree_parser.add_argument('folder_id', nargs='?', default='root',
                            help='Folder ID (default: root)')
    tree_parser.add_argument('--depth', type=int, default=2,
                            help='Max depth (default: 2)')

    args = parser.parse_args()
    service = get_service()

    if args.command == 'list':
        files = list_files(service, args.folder_id, args.limit, args.type)
        print(json.dumps({'files': files}, indent=2))

    elif args.command == 'search':
        files = search_files(service, args.query, args.limit)
        print(json.dumps({'files': files}, indent=2))

    elif args.command == 'read':
        result = read_file(service, args.file_id)
        print(json.dumps({'file': result}, indent=2))

    elif args.command == 'info':
        info = get_file_info(service, args.file_id)
        print(json.dumps({'file': info}, indent=2))

    elif args.command == 'path':
        file_id = resolve_path(service, args.path)
        if file_id:
            print(json.dumps({'path': args.path, 'file_id': file_id}, indent=2))
        else:
            print(json.dumps({'error': f'Path not found: {args.path}'}))
            sys.exit(1)

    elif args.command == 'tree':
        lines = get_tree(service, args.folder_id, args.depth)
        # Get folder name for root
        if args.folder_id == 'root':
            folder_name = "My Drive"
        else:
            info = service.files().get(fileId=args.folder_id, fields="name").execute()
            folder_name = info.get('name', args.folder_id)

        tree_output = [folder_name + "/"] + lines
        print(json.dumps({'tree': '\n'.join(tree_output)}, indent=2))


if __name__ == '__main__':
    main()
