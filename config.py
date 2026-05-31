import os
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("ENTRA_CLIENT_ID")
CLIENT_SECRET = os.getenv("ENTRA_CLIENT_SECRET")
TENANT_ID = os.getenv("ENTRA_TENANT_ID")
REDIRECT_URI = os.getenv("REDIRECT_URI", "http://localhost:5000/auth/callback")
FLASK_SECRET_KEY = os.getenv("FLASK_SECRET_KEY")
SCOPES = []  # MSAL adds openid/profile/email automatically; passing them explicitly throws ValueError
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
