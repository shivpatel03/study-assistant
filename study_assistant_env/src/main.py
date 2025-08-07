import os 
import json
import google_drive_client as drive_client

new_client = drive_client.GoogleDriveClient()

# Example: Get files from the last 30 days
from datetime import datetime, timedelta
end_date = datetime.now().isoformat() + 'Z'
start_date = (datetime.now() - timedelta(days=30)).isoformat() + 'Z'

# Get files recursively with date filtering
files_json = new_client.get_files_recursively(max_depth=3, start_date=start_date, end_date=end_date)
print("Google Drive Files (Last 30 days):")
print("=" * 50)
print(files_json)