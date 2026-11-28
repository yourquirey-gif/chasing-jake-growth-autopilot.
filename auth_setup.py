"""Run once on your own PC to authorize read-only YouTube Analytics access.

Keep client_secret.json and google_token.json private. Never commit either file.
"""
import json
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/yt-analytics.readonly"]
CLIENT_FILE = Path("client_secret.json")
TOKEN_FILE = Path("google_token.json")


def main():
    if not CLIENT_FILE.exists():
        raise SystemExit(
            "Missing client_secret.json. Put the OAuth client JSON downloaded "
            "from Google Cloud beside this script. Do not upload it to GitHub."
        )

    flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_FILE), SCOPES)
    credentials = flow.run_local_server(
        host="localhost",
        port=8080,
        open_browser=True,
        access_type="offline",
        prompt="consent",
    )
    TOKEN_FILE.write_text(credentials.to_json(), encoding="utf-8")
    print("\nSuccess: google_token.json created.")
    print("Keep this file private. Add its COMPLETE JSON contents to Render as GOOGLE_TOKEN_JSON.")
    print("Do not paste the contents into chat or commit them to GitHub.")


if __name__ == "__main__":
    main()
