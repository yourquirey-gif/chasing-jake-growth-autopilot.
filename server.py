"""Read-only, vidIQ-independent YouTube research MCP server for Chasing Jake."""
import json
import os
from datetime import date, datetime, timedelta, timezone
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
        raise ValueError("Private Analytics requires GOOGLE_TOKEN_JSON. Public research tools do not need it.")
    info = json.loads(raw)
    creds = Credentials.from_authorized_user_info(info, scopes=[
        "https://www.googleapis.com/auth/yt-analytics.readonly"
    ])
    return build("youtubeAnalytics", "v2", credentials=creds, cache_discovery=False)


def clean(obj: Any):
    return json.loads(json.dumps(obj, default=str))


def _search_videos(query: str, max_results: int = 10, order: str = "relevance") -> list:
    max_results = max(1, min(int(max_results), 25))
    if order not in {"relevance", "date", "viewCount", "rating"}:
        order = "relevance"
    api = youtube()
    found = api.search().list(part="snippet", q=query, type="video", maxResults=max_results, order=order).execute()
    ids = [x["id"]["videoId"] for x in found.get("items", [])]
    stats = api.videos().list(part="statistics,contentDetails", id=",".join(ids)).execute() if ids else {"items": []}
    by_id = {x["id"]: x for x in stats.get("items", [])}
    rows = []
    now = datetime.now(timezone.utc)
    for item in found.get("items", []):
        vid = item["id"]["videoId"]
        published = item["snippet"]["publishedAt"]
        published_dt = datetime.fromisoformat(published.replace("Z", "+00:00"))
        age_days = max(1, (now - published_dt).days)
        stat = by_id.get(vid, {}).get("statistics", {})
        views = int(stat.get("viewCount", 0))
        rows.append({
            "video_id": vid,
            "title": item["snippet"]["title"],
            "channel": item["snippet"]["channelTitle"],
            "published_at": published,
            "age_days": age_days,
            "views": views,
            "views_per_day_since_publish": round(views / age_days, 1),
            "likes": int(stat.get("likeCount", 0)),
            "comments": int(stat.get("commentCount", 0)),
            "url": f"https://www.youtube.com/watch?v={vid}"
        })
    return rows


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
    """Search public YouTube videos and return public stats. No vidIQ account is used."""
    return {"query": query, "results": _search_videos(query, max_results, order)}


@mcp.tool()
def topic_research(topic: str, max_results: int = 15) -> dict:
    """Research a business-story topic using public YouTube results; descriptive metrics are not a virality prediction."""
    rows = _search_videos(topic, max_results, "viewCount")
    rates = sorted(x["views_per_day_since_publish"] for x in rows)
    median_rate = rates[len(rates) // 2] if rates else 0
    return {
        "topic": topic,
        "sample_size": len(rows),
        "sample_median_views_per_day": median_rate,
        "results": rows,
        "interpretation": "Compare several related searches and channel sizes. Views-per-day is a rough descriptive signal, not proof of demand or a prediction. Check Google Trends manually for interest over time.",
        "google_trends_url": "https://trends.google.com/trends/"
    }


@mcp.tool()
def video_public_stats(video_id: str) -> dict:
    """Get public metadata, views, likes and comments count for a video."""
    result = youtube().videos().list(part="snippet,statistics,contentDetails,status", id=video_id).execute()
    return clean(result.get("items", []))


@mcp.tool()
def my_channel_analytics(start_date: str = "", end_date: str = "", metrics: str = "views,estimatedMinutesWatched,averageViewDuration,subscribersGained,subscribersLost") -> dict:
    """Read private channel-level YouTube Analytics. Requires channel-owner OAuth token."""
    end = end_date or (date.today().replace(day=max(1, date.today().day - 2))).isoformat()
    start = start_date or (date.today()).isoformat()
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
        "checklist": ["Check Google Trends interest", "Compare relevant YouTube videos and their age/views",
                      "Verify every factual claim and source", "Review title and thumbnail promise",
                      "Check originality and copyright", "Owner approval required before production or publishing"],
        "publishing": "DISABLED_IN_THIS_VERSION"
    }


if __name__ == "__main__":
    transport = os.getenv("MCP_TRANSPORT", "streamable-http")
    mcp.run(transport=transport)
