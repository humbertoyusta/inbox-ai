import asyncio
import os
import pickle
import logging
import base64
import traceback
from typing import List, Dict, Set, Optional
from datetime import datetime, timedelta

from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from messages_crud import preprocess_and_store_message

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

CREDENTIALS_FILE = os.environ.get('GMAIL_CREDENTIALS_PATH', 'server/src/integrations/gmail/credentials-oauth2.json')
TOKEN_FILE = os.environ.get('GMAIL_TOKEN_PATH', 'server/src/integrations/gmail/token.pickle')
POLL_INTERVAL = int(os.environ.get('GMAIL_POLL_INTERVAL', '10'))
USER_ID = 'me'

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class GmailWatcher:
    def __init__(self, credentials_path: str = CREDENTIALS_FILE, token_path: str = TOKEN_FILE):
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.service = None
        self.seen_messages: Set[str] = set()

    def get_gmail_service(self):
        creds = None

        if os.path.exists(self.token_path):
            with open(self.token_path, 'rb') as token:
                creds = pickle.load(token)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(self.credentials_path):
                    raise FileNotFoundError(f"OAuth2 credentials not found at {self.credentials_path}")
                flow = InstalledAppFlow.from_client_secrets_file(self.credentials_path, SCOPES)
                creds = flow.run_local_server(port=0)

            with open(self.token_path, 'wb') as token:
                pickle.dump(creds, token)

        self.service = build('gmail', 'v1', credentials=creds)
        return self.service

    def list_unread_message_ids(self, query: str = None) -> List[str]:
        if query is None:
            query = 'is:unread newer_than:1h'

        message_ids: List[str] = []

        request = self.service.users().messages().list(
            userId=USER_ID,
            labelIds=['INBOX'],
            q=query,
            maxResults=100
        )

        while request:
            response = request.execute()
            messages = response.get('messages', [])
            ids = [msg['id'] for msg in messages]
            message_ids.extend(ids)
            request = self.service.users().messages().list_next(request, response)

        return message_ids

    def get_message_details(self, msg_id: str) -> Optional[Dict]:
        message = self.service.users().messages().get(
            userId=USER_ID,
            id=msg_id,
            format='full'
        ).execute()

        payload = message.get('payload', {})
        headers = payload.get('headers', [])

        def get_header(name: str) -> str:
            for header in headers:
                if header.get('name', '').lower() == name.lower():
                    return header.get('value', '')
            return ''

        return {
            'id': msg_id,
            'subject': get_header('Subject'),
            'from': get_header('From'),
            'date': get_header('Date'),
            'snippet': message.get('snippet', ''),
            'body': self._extract_body_text(payload),
            'timestamp': datetime.now().isoformat()
        }

    def _extract_body_text(self, payload: Dict) -> str:
        def decode_body_data(data: str) -> str:
            decoded_bytes = base64.urlsafe_b64decode(data)
            return decoded_bytes.decode('utf-8')

        def extract_text_from_parts(parts: List[Dict]) -> str:
            text = ''
            for part in parts:
                mime_type = part.get('mimeType', '')
                body = part.get('body', {})
                data = body.get('data', '')

                if 'parts' in part:
                    text += extract_text_from_parts(part['parts'])
                elif data and mime_type in ('text/plain', 'text/html'):
                    text += decode_body_data(data) + '\n'

            return text

        if 'parts' in payload:
            return extract_text_from_parts(payload['parts'])
        else:
            body = payload.get('body', {})
            data = body.get('data', '')
            if data:
                return decode_body_data(data)
            else:
                return '[No body content]'

    def print_email_to_console(self, email_data: Dict):
        print("\n" + "="*60)
        print("📧 NEW EMAIL RECEIVED")
        print("="*60)
        print(f"📨 From: {email_data['from']}")
        print(f"📋 Subject: {email_data['subject']}")
        print(f"📅 Date: {email_data['date']}")
        print(f"🔍 Snippet: {email_data['snippet']}")
        print("-"*60)
        print("📄 Body Preview:")

        body = email_data['body'][:500]
        if len(email_data['body']) > 500:
            body += "\n... [truncated]"
        print(body)

        print("="*60)
        print(f"🕐 Processed at: {email_data['timestamp']}")
        print("="*60 + "\n")

    async def watch_for_new_emails(self, poll_interval: int = POLL_INTERVAL):
        logger.info(f"Starting Gmail watcher with {poll_interval} second polling interval...")

        self.get_gmail_service()

        existing_ids = self.list_unread_message_ids()
        self.seen_messages.update(existing_ids)

        while True:
            try:
                current_ids = self.list_unread_message_ids()
                new_message_ids = [msg_id for msg_id in current_ids if msg_id not in self.seen_messages]

                for msg_id in new_message_ids:
                    email_data = self.get_message_details(msg_id)
                    if email_data:
                        self.print_email_to_console(email_data)
                        await preprocess_and_store_message("GMAIL", email_data['body'])
                        self.seen_messages.add(msg_id)

                if new_message_ids:
                    logger.info(f"Processed {len(new_message_ids)} new emails")
            except HttpError:
                logger.error(f"Error while processing emails:\n{traceback.format_exc()}")

            await asyncio.sleep(poll_interval)

async def main():
    load_dotenv()
    watcher = GmailWatcher()
    await watcher.watch_for_new_emails()

if __name__ == '__main__':
    asyncio.run(main())
