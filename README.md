# Chasing Jake Growth Autopilot

A Claude Web-compatible remote MCP starter for YouTube channel research and growth workflows.

## What this starter does
- Read public channel/video data through the YouTube Data API.
- Search public YouTube videos and inspect public statistics.
- Read private YouTube Analytics reports when OAuth credentials are configured.
- Create approval-ready content plans. This first release does **not** publish videos or reply to comments.
- Keeps credentials out of Git.

## Architecture
Claude Web (remote MCP connector) -> HTTPS MCP server -> YouTube Data API / YouTube Analytics API.

## Deploy (free/minimum-cost)
1. Create a Google Cloud project and enable **YouTube Data API v3** and **YouTube Analytics API**.
2. Create an API key for public data. Restrict it to YouTube Data API v3.
3. Deploy this repository as a Python web service on a host that supports persistent HTTPS services (for example, Render). Build: `pip install -r requirements.txt`; start: `python server.py`.
4. Set environment variables `YOUTUBE_API_KEY` and `CHANNEL_ID`. Set `MCP_TRANSPORT=streamable-http`, `HOST=0.0.0.0`, and the host-provided `PORT`.
5. Add the deployed HTTPS MCP endpoint to Claude Web's custom/remote MCP connector settings. The exact URL depends on the host's MCP mount path; check its service logs after deployment.
6. For private Analytics, create OAuth credentials in Google Cloud with YouTube Analytics read-only scope, complete the OAuth consent flow for the channel owner, and set `GOOGLE_TOKEN_JSON` as a secure environment secret. Never commit token JSON or client secrets.

## Environment
See [.env.example](.env.example). Do not put secrets in GitHub.

## Local run
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
cp .env.example .env
python server.py
```

## Important limits
- Public competitor data is limited to what YouTube exposes publicly. Competitors' impressions, CTR, retention, and private revenue are not available.
- Private channel analytics require OAuth authorization by the channel owner.
- This starter is read-only for YouTube. No video can be published and no comment can be posted from this version.
- YouTube API quotas and host free-tier limits apply. Views and subscriber growth cannot be guaranteed.

## Approval policy
Future write actions must use a two-step flow: prepare a proposed action, then execute only after a separate explicit approval from the channel owner. Never auto-publish.
