import os
import io
import sys
import subprocess

# Auto-install required packages if they are not already available
REQUIRED_PACKAGES = [
    "google-api-python-client",
    "google-auth-oauthlib",
    "google-auth-httplib2"
]

def install_dependencies():
    for package in REQUIRED_PACKAGES:
        try:
            if package == "google-api-python-client":
                import googleapiclient
            elif package == "google-auth-oauthlib":
                import google_auth_oauthlib
            elif package == "google-auth-httplib2":
                import google_auth_httplib2
        except ImportError:
            print(f"Installing missing dependency: {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])

# Install dependencies first
install_dependencies()

from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

# Scopes required to read/download Drive files
SCOPES = ['https://www.googleapis.com/auth/drive.readonly']

# The new Google Drive folder ID to download (for health-data-science-game)
FOLDER_ID = "1Adzj4sMxYtqQdNp_4ATu21aTNYnJEdjV"

def get_gdrive_service(career_path):
    creds = None
    token_path = os.path.join(career_path, 'token.json')
    creds_path = os.path.join(career_path, 'credentials.json')

    # Try to load existing credentials
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
        
    # If credentials are not valid/refreshable, try to authenticate again
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing expired credentials...")
            creds.refresh(Request())
        else:
            if not os.path.exists(creds_path):
                # Fallback to current directory if not found in career directory
                local_creds = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'credentials.json')
                if os.path.exists(local_creds):
                    creds_path = local_creds
                else:
                    print(f"\nERROR: 'credentials.json' not found at {creds_path} or locally.")
                    sys.exit(1)
                
            print("Opening browser for OAuth authentication...")
            flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
            creds = flow.run_local_server(port=0)
            
        # Save credentials back to career_path token file to keep it updated
        with open(token_path, 'w') as token:
            token.write(creds.to_json())

    return build('drive', 'v3', credentials=creds)

def download_folder_recursive(service, folder_id, local_dir):
    if not os.path.exists(local_dir):
        os.makedirs(local_dir)
        print(f"Created local directory: {local_dir}")

    print(f"Listing contents of Drive folder: {folder_id}...")
    
    query = f"'{folder_id}' in parents and trashed = false"
    page_token = None
    
    while True:
        results = service.files().list(
            q=query,
            spaces='drive',
            fields='nextPageToken, files(id, name, mimeType)',
            pageToken=page_token
        ).execute()

        items = results.get('files', [])

        for item in items:
            name = item['name']
            mime_type = item['mimeType']
            file_id = item['id']
            local_path = os.path.join(local_dir, name)

            if mime_type == 'application/vnd.google-apps.folder':
                print(f"\nEntering subfolder: {name}...")
                download_folder_recursive(service, file_id, local_path)
            else:
                download_file(service, file_id, name, mime_type, local_path)

        page_token = results.get('nextPageToken', None)
        if not page_token:
            break

def download_file(service, file_id, name, mime_type, local_path):
    print(f"Downloading file: {name} ({mime_type})...")
    
    is_workspace_doc = False
    export_mime_type = None
    export_suffix = ""

    if mime_type == 'application/vnd.google-apps.document':
        is_workspace_doc = True
        export_mime_type = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document' # DOCX
        export_suffix = '.docx'
    elif mime_type == 'application/vnd.google-apps.spreadsheet':
        is_workspace_doc = True
        export_mime_type = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' # XLSX
        export_suffix = '.xlsx'
    elif mime_type == 'application/vnd.google-apps.presentation':
        is_workspace_doc = True
        export_mime_type = 'application/vnd.openxmlformats-officedocument.presentationml.presentation' # PPTX
        export_suffix = '.pptx'

    try:
        if is_workspace_doc:
            if not local_path.lower().endswith(export_suffix):
                local_path += export_suffix
            print(f"  Exporting Workspace Doc to: {export_suffix} format...")
            request = service.files().export_media(fileId=file_id, mimeType=export_mime_type)
        else:
            request = service.files().get_media(fileId=file_id)

        fh = io.BytesIO()
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            status, done = downloader.next_chunk()
            if status:
                print(f"  Progress: {int(status.progress() * 100)}%", end="\r")
        print("  Progress: 100% - Done!")

        with open(local_path, 'wb') as f:
            f.write(fh.getvalue())
            
    except Exception as e:
        print(f"  ERROR downloading {name}: {e}")

def main():
    career_path = "/home/jonvitale/Projects/career"
    workspace_path = os.path.dirname(os.path.abspath(__file__))
    print("Initializing Google Drive API client using credentials from 'career' project...")
    
    try:
        service = get_gdrive_service(career_path)
    except Exception as e:
        print(f"\nAuthentication failed: {e}")
        sys.exit(1)

    print("\nSuccessfully authenticated with Google Drive!")
    print(f"Target local directory: {workspace_path}")
    print(f"Google Drive folder ID: {FOLDER_ID}")
    
    download_folder_recursive(service, FOLDER_ID, workspace_path)
    print("\nAll files downloaded successfully!")

if __name__ == '__main__':
    main()
