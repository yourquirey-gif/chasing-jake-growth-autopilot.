"""Read-only YouTube MCP server for Chasing Jake."""
import json
import os
from datetime import date, timedelta
from typing import Any

from dotenv import load_dotenv
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from mcp.server.fastmcp import FastMCP

load_dotenv()
mcp = FastMCP("Chasing Jake Growth Autopilot", host=os.getenv("HOST", "0.0.0.0"), port=int(os.getenv("PORT", "8000")))


def youtube():
    key = os.getenv("YOUTUBE_API_KEY")
    if not key:
        raise ValueError("YOUTUBE_API_KEY is missing. Add it as a secure environment variable.")
    return build("youtube", "v3", developerKey=key, cache_discovery=False)


def analytics():
    raw = os.getenv("GOOGLE_TOKEN_JSON")
    if not raw:
        raise ValueError("Private Analytics requires GOOGLE_TOKEN_JSON. See README.md OAuth setup.")
    info = json.loads(raw)
    creds = Credentials.from_authorized_user_info(info, scopes=[
        "https://www.googleapis.com/auth/yt-analytics.readonly"
    ])
    return build("youtubeAnalytics", "v2", credentials=creds, cache_discovery=False)


def clean(obj: Any):
    return json.loads(json.dumps(obj, default=str))


@mcp.tool()
def channel_overview(channel_id: str = "") -> dict:
    """Get public channel details and lifetime public view/subscriber/video counts."""
    cid = channel_id or os.getenv("CHANNEL_ID")
    if not cid:
        raise ValueError("Pass channel_id or configure CHANNEL_ID.")
    result = youtube().channels().list(part="snippet,statistics,contentDetails", id=cid).execute()
    return clean(result.get("items", []))


@mcp.tool()
def search_public_videos(query: str, max_results: int = 10, order: str = "relevance") -> dict:
    """Search public YouTube videos. Useful for topic and competitor research."""
    max_results = max(1, min(int(max_results), 25))
    if order not in {"relevance", "date", "viewCount", "rating"}:
        order = "relevance"
    api = youtube()
    found = api.search().list(part="snippet", q=query, type="video", maxResults=max_results, order=order).execute()
    ids = [x["id"]["videoId"] for x in found.get("items", [])]
    stats = api.videos().list(part="statistics,contentDetails", id=",".join(ids)).execute() if ids else {"items": []}
    by_id = {x["id"]: x for x in stats.get("items", [])}
    rows = []
    for item in found.get("items", []):
        vid = item["id"]["videoId"]
        rows.append({"video_id": vid, "title": item["snippet"]["title"], "channel": item["snippet"]["channelTitle"],
                     "published_at": item["snippet"]["publishedAt"], "url": f"https://www.youtube.com/watch?v={vid}",
                     "statistics": by_id.get(vid, {}).get("statistics", {})})
    return {"results": rows}


@mcp.tool()
def video_public_stats(video_id: str) -> dict:
    """Get public metadata, views, likes and comments count for a video."""
    result = youtube().videos().list(part="snippet,statistics,contentDetails,status", id=video_id).execute()
    return clean(result.get("items", []))


@mcp.tool()
def my_channel_analytics(start_date: str = "", end_date: str = "", metrics: str = "views,estimatedMinutesWatched,averageViewDuration,subscribersGained,subscribersLost") -> dict:
    """Read private channel-level YouTube Analytics. Requires channel-owner OAuth token."""
    end = end_date or (date.today() - timedelta(days=2)).isoformat()
    start = start_date or (date.today() - timedelta(days=30)).isoformat()
    allowed = {"views", "estimatedMinutesWatched", "averageViewDuration", "subscribersGained", "subscribersLost", "likes", "comments", "shares"}
    selected = [m.strip() for m in metrics.split(",") if m.strip() in allowed]
    if not selected:
        raise ValueError("No supported metrics selected.")
    report = analytics().reports().query(ids="channel==MINE", startDate=start, endDate=end,
                                          metrics=",".join(selected), dimensions="day",
                                          sort="day").execute()
    return clean(report)


@mcp.tool()
def prepare_video_idea(title: str, angle: str, target_audience: str = "English-speaking viewers interested in business stories") -> dict:
    """Create an approval-ready content brief. This tool does not upload or publish anything."""
    return {
        "status": "DRAFT_REQUIRES_OWNER_REVIEW",
        "channel": "Chasing Jake",
        "proposed_title": title,
        "story_angle": angle,
        "target_audience": target_audience,
        "checklist": ["Verify every factual claim and source", "Review title and thumbnail promise",
                      "Check originality and copyright", "Owner approval required before production or publishing"],
        "publishing": "DISABLED_IN_THIS_VERSION"
    }


if __name__ == "__main__":
    transport = os.getenv("MCP_TRANSPORT", "streamable-http")
    mcp.run(transport=transport)
