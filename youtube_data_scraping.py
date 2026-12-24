"""Extract public video metadata from a YouTube channel with YouTube Data API v3.

Set YOUTUBE_API_KEY in your environment before running:
    python youtube_data_scraping.py --channel-id UCtYLUTtgS3k1Fg4y5tAhLbw
"""
from __future__ import annotations

import argparse
import os
import re
from pathlib import Path
from typing import Any

import pandas as pd
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

VIDEO_COLUMNS = [
    "video_id", "video_title", "video_description", "published_at",
    "duration", "view_count", "like_count", "comment_count",
    "privacy_status", "duration_seconds",
]


def duration_to_seconds(value: str | None) -> int | None:
    """Convert an ISO-8601 YouTube duration (for example, PT4M13S) to seconds."""
    if not value:
        return None
    match = re.fullmatch(
        r"P(?:(?P<days>\d+)D)?(?:T(?:(?P<hours>\d+)H)?"
        r"(?:(?P<minutes>\d+)M)?(?:(?P<seconds>\d+(?:\.\d+)?)S)?)?",
        value,
    )
    if not match:
        raise ValueError(f"Unsupported ISO-8601 duration: {value}")
    parts = {key: float(number or 0) for key, number in match.groupdict().items()}
    total = parts["days"] * 86400 + parts["hours"] * 3600
    total += parts["minutes"] * 60 + parts["seconds"]
    return int(total)


def get_channel(youtube: Any, channel_id: str) -> dict[str, Any]:
    response = youtube.channels().list(
        part="snippet,statistics,contentDetails",
        id=channel_id,
    ).execute()
    items = response.get("items", [])
    if not items:
        raise ValueError(f"No channel found for channel ID: {channel_id}")
    item = items[0]
    stats = item.get("statistics", {})
    return {
        "channel_id": item["id"],
        "channel_title": item.get("snippet", {}).get("title"),
        "channel_description": item.get("snippet", {}).get("description"),
        "published_at": item.get("snippet", {}).get("publishedAt"),
        "subscriber_count": stats.get("subscriberCount"),
        "view_count": stats.get("viewCount"),
        "video_count": stats.get("videoCount"),
        "uploads_playlist_id": item.get("contentDetails", {})
            .get("relatedPlaylists", {}).get("uploads"),
    }


def get_upload_video_ids(youtube: Any, playlist_id: str, limit: int | None = None) -> list[str]:
    """Read upload playlist pages; YouTube returns up to 50 playlist items per page."""
    video_ids: list[str] = []
    page_token = None
    while True:
        response = youtube.playlistItems().list(
            part="contentDetails",
            playlistId=playlist_id,
            maxResults=50,
            pageToken=page_token,
        ).execute()
        for item in response.get("items", []):
            video_ids.append(item["contentDetails"]["videoId"])
            if limit is not None and len(video_ids) >= limit:
                return video_ids
        page_token = response.get("nextPageToken")
        if not page_token:
            break
    return video_ids


def get_video_details(youtube: Any, video_ids: list[str]) -> list[dict[str, Any]]:
    """Fetch video metadata in batches instead of making one request per video."""
    records: list[dict[str, Any]] = []
    for start in range(0, len(video_ids), 50):
        batch = video_ids[start:start + 50]
        response = youtube.videos().list(
            part="snippet,contentDetails,statistics,status",
            id=",".join(batch),
        ).execute()
        for item in response.get("items", []):
            snippet = item.get("snippet", {})
            content = item.get("contentDetails", {})
            stats = item.get("statistics", {})
            duration = content.get("duration")
            records.append({
                "video_id": item.get("id"),
                "video_title": snippet.get("title"),
                "video_description": snippet.get("description"),
                "published_at": snippet.get("publishedAt"),
                "duration": duration,
                "view_count": pd.to_numeric(stats.get("viewCount"), errors="coerce"),
                "like_count": pd.to_numeric(stats.get("likeCount"), errors="coerce"),
                "comment_count": pd.to_numeric(stats.get("commentCount"), errors="coerce"),
                "privacy_status": item.get("status", {}).get("privacyStatus"),
                "duration_seconds": duration_to_seconds(duration),
            })
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel-id", required=True, help="YouTube channel ID")
    parser.add_argument("--output", default="youtube_video_data.csv", help="CSV output path")
    parser.add_argument("--limit", type=int, default=None, help="Optional maximum number of videos")
    args = parser.parse_args()

    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        raise SystemExit(
            "YOUTUBE_API_KEY is not set. Add your new API key as an environment variable."
        )

    try:
        youtube = build("youtube", "v3", developerKey=api_key)
        channel = get_channel(youtube, args.channel_id)
        playlist_id = channel.get("uploads_playlist_id")
        if not playlist_id:
            raise ValueError("The channel did not return an uploads playlist ID.")

        video_ids = get_upload_video_ids(youtube, playlist_id, args.limit)
        records = get_video_details(youtube, video_ids)
        result = pd.DataFrame(records, columns=VIDEO_COLUMNS)
        output_path = Path(args.output)
        result.to_csv(output_path, index=False)

        print(f"Channel: {channel.get('channel_title')}")
        print(f"Video IDs found: {len(video_ids)}")
        print(f"Video records saved: {len(result)}")
        print(f"CSV saved to: {output_path.resolve()}")
    except HttpError as exc:
        raise SystemExit(f"YouTube API request failed: {exc}") from exc


if __name__ == "__main__":
    main()
