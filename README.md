# Chasing Jake Growth Autopilot

A Claude Web-compatible remote MCP starter for YouTube research and channel-growth workflows.

## What it does
- Read public channel/video data using the YouTube Data API.
- Search public videos and inspect public statistics.
- Read private channel Analytics when the channel owner authorizes read-only access.
- Prepare approval-ready video briefs. This version does **not** publish videos or reply to comments.

## Google Cloud setup
1. Enable **YouTube Data API v3** and **YouTube Analytics API**.
2. Create an API key for public data; restrict it to YouTube Data API v3.
3. Create an OAuth Client ID with application type **Web application**.
4. Add this exact Authorized redirect URI for local setup: `http://localhost:8080/`.
5. Configure the OAuth consent screen. If the app is in Testing, add the channel-owner Google account as a test user.
6. Download the OAuth client JSON. Save it locally as `client_secret.json`. Never upload it to GitHub or share it in chat.

## Generate the private Analytics token on your PC
Run these commands in the repository folder (Windows PowerShell):

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python auth_setup.py
```

The browser will open Google consent. Sign in with the Google account that owns/manages the Chasing Jake channel and approve the **YouTube Analytics read-only** permission. The script saves `google_token.json` locally. Keep this file private. The OAuth client JSON and token file are ignored by Git.

## Deploy on Render
1. Create a Render Web Service from this GitHub repository.
2. Build command: `pip install -r requirements.txt`
3. Start command: `python server.py`
4. Add environment variables in Render:
   - `MCP_TRANSPORT` = `streamable-http`
   - `HOST` = `0.0.0.0`
   - `YOUTUBE_API_KEY` = your API key
   - `CHANNEL_ID` = your channel ID
   - `GOOGLE_TOKEN_JSON` = paste the complete contents of local `google_token.json` into this secret field
5. Never put API keys, OAuth client secrets, or token JSON in GitHub, source code, or chat.

The OAuth client uses localhost only for the one-time local authorization. The deployed server uses the refresh token stored in `GOOGLE_TOKEN_JSON`; it does not need a public OAuth callback URL for this read-only token-based setup.

## Local server
```powershell
python server.py
```

## Tools
- `channel_overview`
- `search_public_videos`
- `video_public_stats`
- `my_channel_analytics`
- `prepare_video_idea`

## Limits and approval
- Competitors' private impressions, CTR, retention, and revenue are not publicly available.
- Private Analytics requires the channel owner's OAuth consent.
- Publishing and comment replies are disabled in this version. All content ideas remain drafts for owner review.
- YouTube API quotas and hosting free-tier limits apply. No view or subscriber growth is guaranteed.
