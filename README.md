# Chasing Jake Growth Autopilot

A low-cost, vidIQ-independent YouTube research MCP starter for Chasing Jake.

## Research stack (no vidIQ required)
- **YouTube Data API v3:** discover public videos, compare views and publication dates, and inspect public channel/video statistics.
- **Google Trends (manual companion):** use https://trends.google.com/trends/ to check whether a story/search interest is rising or falling. There is no official Google Trends API configured in this starter.
- **AI analysis:** turn research results into topic angles, title options, thumbnail concepts, and approval-ready briefs.

This is a research assistant, not a guarantee of views or virality. Public competitor data does not include their private CTR, retention, impressions, or revenue.

## Tools
- `channel_overview` — public channel details and counts.
- `search_public_videos` — search public YouTube videos and return public view/like/comment counts.
- `topic_research` — search a business-story topic and calculate transparent descriptive comparisons (views per day and sample median). These are research signals, not a viral prediction.
- `video_public_stats` — inspect public statistics for a video.
- `my_channel_analytics` — private channel Analytics; requires a valid owner OAuth token.
- `prepare_video_idea` — create a draft brief that requires your review.

## Setup
1. Enable **YouTube Data API v3** in Google Cloud.
2. Create an API key and restrict it to YouTube Data API v3.
3. Set `YOUTUBE_API_KEY` as a private environment variable.
4. Set `CHANNEL_ID` to the Chasing Jake channel ID.
5. Install dependencies with `pip install -r requirements.txt`, then run `python server.py`.

For local configuration, copy `.env.example` to `.env` and fill in the values. Never commit `.env`, API keys, OAuth client secrets, or token files to GitHub or share them in chat.

## Private Analytics status
The private Analytics tool is included, but a valid authorized-user OAuth token must be generated separately. The earlier README instructions referred to an `auth_setup.py` helper that is not present in this repository; do not run that command. Until a verified OAuth setup helper is added, use the public research tools. Do not paste credentials into chat or commit them to GitHub.

## Approval and publishing
- This version does **not** upload or publish videos.
- It does **not** post comments.
- Ideas and content briefs remain drafts for owner review.
- Publishing must remain a manual action after your approval.

## Windows note
This project needs a supported Python version and compatible runtime. Windows 7 may not support current Python/dependency versions, so don't assume the setup commands will work there. The research workflow can still be used through Claude Web by pasting YouTube search results and Google Trends observations into the chat.

## Cost and limitations
- No vidIQ account or subscription is required.
- YouTube Data API has a daily quota; requests consume quota.
- Google Trends checking is manual in this version.
- No subscriber/view growth is guaranteed.
