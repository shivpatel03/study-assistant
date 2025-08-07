import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import json

SCOPES = ['https://www.googleapis.com/auth/drive.readonly']

class GoogleDriveClient:
    def __init__(self, credentials_path='credentials.json', token_path='token.json'):
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.service = self.authenticate()
    
    def authenticate(self):
        creds = None

        if os.path.exists(self.token_path):
            creds = Credentials.from_authorized_user_file(self.token_path, SCOPES)

        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(self.credentials_path, SCOPES)
                creds = flow.run_local_server(port=0)
        
        with open(self.token_path, 'w') as token:
            token.write(creds.to_json())
        return build('drive', 'v3', credentials=creds)

    def get_all_files(self):
        try:
            query = 'mimeType = "application/vnd.google-apps.folder"';
            results = self.service.files().list(
                q=query, 
                fields='files(id, name, mimeType)',
                ).execute()
            files = results.get('files', [])
            return json.dumps(files, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error getting files: {e}")
            return json.dumps([], indent=2)

    def get_files_recursively(self, folder_id=None, max_depth=3, start_date=None, end_date=None):
        try:
            all_files = []
            self._traverse_folder(folder_id, all_files, depth=0, max_depth=max_depth, start_date=start_date, end_date=end_date)
            return json.dumps(all_files, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error getting files recursively: {e}")
            return json.dumps([], indent=2)

    def _traverse_folder(self, folder_id, all_files, depth, max_depth, start_date=None, end_date=None):
        """Helper method to recursively traverse folders"""
        if depth >= max_depth:
            return

        # Build query for this folder
        if folder_id:
            base_query = f"'{folder_id}' in parents"
        else:
            base_query = "'root' in parents"
        
        # Add date filtering if dates are provided
        if start_date and end_date:
            query = f"{base_query} and modifiedTime > '{start_date}' and modifiedTime < '{end_date}'"
        else:
            query = base_query

        try:
            results = self.service.files().list(
                q=query,
                fields='files(id, name, mimeType, parents, modifiedTime)',
                pageSize=1000
            ).execute()
            
            items = results.get('files', [])
            
            for item in items:
                file_info = {
                    'id': item.get('id'),
                    'name': item.get('name'),
                    'mimeType': item.get('mimeType'),
                    'depth': depth,
                    'modifiedTime': item.get('modifiedTime')
                }
                all_files.append(file_info)
                
                if item.get('mimeType') == 'application/vnd.google-apps.folder':
                    self._traverse_folder(item.get('id'), all_files, depth + 1, max_depth, start_date=start_date, end_date=end_date)
                    
        except Exception as e:
            print(f"Error traversing folder at depth {depth}: {e}")