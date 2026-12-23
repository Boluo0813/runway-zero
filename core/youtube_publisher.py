"""Runway Zero — Zero-Dependency Autonomous YouTube Data API v3 Publisher.

Capabilities:
- OAuth 2.0 refresh-token exchange (YT_CLIENT_ID / YT_CLIENT_SECRET / YT_REFRESH_TOKEN)
- Resumable 1080p MP4 upload (defaults to privacyStatus='private' so unverified OAuth
  apps upload cleanly and the human partner can click 'Public' in 3 seconds)
- Proactive 2026 YouTube synthetic media compliance flag (containsSyntheticMedia=True)
- Custom 1280x720 thumbnail upload & A/B title/thumbnail rotation
- Channel auth check & live video statistics fetch
- One-command `--launch-ep01` preset for EP01 Full Pilot + Vertical Short #1

Security: Never prints, echoes, or writes credential env values to logs or disk.
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

OAUTH_TOKEN_URL = "https://oauth2.googleapis.com/token"
YT_UPLOAD_URL = "https://www.googleapis.com/upload/youtube/v3/videos"
YT_VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos"
YT_THUMB_URL = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set"
YT_CHANNELS_URL = "https://www.googleapis.com/youtube/v3/channels"


@dataclass
class VideoUploadSpec:
    video_path: Path
    title: str
    description: str
    tags: List[str]
    thumbnail_path: Optional[Path] = None
    category_id: str = "28"  # Science & Technology
    privacy_status: str = "private"  # Safe default; human clicks Public in YouTube Studio
    contains_synthetic_media: bool = True
    made_for_kids: bool = False


class YouTubeCredentialsError(EnvironmentError):
    """Raised when one or more required YouTube OAuth env vars are missing."""


def load_oauth_env() -> Dict[str, str]:
    required = ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN")
    resolved: Dict[str, str] = {k: os.environ.get(k, "").strip() for k in required}

    # Optional gitignored local fallback (.env.youtube JSON, chmod 600)
    local_cfg = REPO_ROOT / ".env.youtube"
    if any(not resolved[k] for k in required) and local_cfg.exists():
        raw = json.loads(local_cfg.read_text(encoding="utf-8"))
        for k in required:
            if not resolved[k] and raw.get(k):
                resolved[k] = str(raw[k]).strip()

    missing = [k for k in required if not resolved[k]]
    if missing:
        raise YouTubeCredentialsError(f"Missing YouTube OAuth environment variables: {', '.join(missing)}")
    return resolved


def refresh_access_token(creds: Optional[Dict[str, str]] = None) -> str:
    """Exchange long-lived refresh token for a fresh short-lived OAuth2 access token."""
    c = creds or load_oauth_env()
    form = urllib.parse.urlencode({
        "client_id": c["YT_CLIENT_ID"],
        "client_secret": c["YT_CLIENT_SECRET"],
        "refresh_token": c["YT_REFRESH_TOKEN"],
        "grant_type": "refresh_token",
    }).encode("utf-8")
    req = urllib.request.Request(
        OAUTH_TOKEN_URL,
        data=form,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    token = data.get("access_token")
    if not token:
        raise RuntimeError("OAuth token refresh response did not contain access_token.")
    return str(token)


def build_video_metadata(spec: VideoUploadSpec) -> Dict[str, Any]:
    return {
        "snippet": {
            "title": spec.title[:100],
            "description": spec.description[:5000],
            "tags": spec.tags[:30],
            "categoryId": spec.category_id,
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": {
            "privacyStatus": spec.privacy_status,
            "selfDeclaredMadeForKids": spec.made_for_kids,
            "containsSyntheticMedia": spec.contains_synthetic_media,
        },
    }


def check_channel(access_token: str) -> Dict[str, Any]:
    url = f"{YT_CHANNELS_URL}?part=snippet,statistics&mine=true"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {access_token}"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    items = data.get("items", [])
    if not items:
        return {"connected": False, "error": "No YouTube channel found on this Google account."}
    ch = items[0]
    return {
        "connected": True,
        "channel_id": ch["id"],
        "title": ch["snippet"]["title"],
        "custom_url": ch["snippet"].get("customUrl"),
        "subscribers": ch["statistics"].get("subscriberCount"),
        "video_count": ch["statistics"].get("videoCount"),
    }


def upload_video_resumable(access_token: str, spec: VideoUploadSpec) -> Dict[str, Any]:
    """Initiate and complete a resumable YouTube video upload, then attach thumbnail."""
    if not spec.video_path.exists():
        raise FileNotFoundError(f"Video file not found: {spec.video_path}")

    file_size = spec.video_path.stat().st_size
    mime_type = mimetypes.guess_type(str(spec.video_path))[0] or "video/mp4"
    meta_bytes = json.dumps(build_video_metadata(spec)).encode("utf-8")

    # Step 1: Initiate resumable upload session
    init_url = f"{YT_UPLOAD_URL}?uploadType=resumable&part=snippet,status"
    init_req = urllib.request.Request(
        init_url,
        data=meta_bytes,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=UTF-8",
            "X-Upload-Content-Length": str(file_size),
            "X-Upload-Content-Type": mime_type,
        },
        method="POST",
    )
    with urllib.request.urlopen(init_req, timeout=60) as init_resp:
        upload_url = init_resp.headers.get("Location")
    if not upload_url:
        raise RuntimeError("YouTube resumable init did not return a Location header.")

    # Step 2: Upload MP4 payload
    video_bytes = spec.video_path.read_bytes()
    put_req = urllib.request.Request(
        upload_url,
        data=video_bytes,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": mime_type,
            "Content-Length": str(file_size),
        },
        method="PUT",
    )
    with urllib.request.urlopen(put_req, timeout=300) as put_resp:
        result = json.loads(put_resp.read().decode("utf-8"))

    video_id = result["id"]
    thumb_status = "skipped"
    if spec.thumbnail_path and spec.thumbnail_path.exists():
        try:
            set_thumbnail(access_token, video_id, spec.thumbnail_path)
            thumb_status = f"uploaded ({spec.thumbnail_path.name})"
        except urllib.error.HTTPError as exc:
            # Unverified phone accounts return 403 on custom thumbnails; video itself succeeded
            thumb_status = f"skipped_http_{exc.code} (verify channel phone in YouTube Studio for custom thumbnails)"

    return {
        "video_id": video_id,
        "watch_url": f"https://www.youtube.com/watch?v={video_id}",
        "studio_publish_url": f"https://studio.youtube.com/video/{video_id}/edit",
        "privacy_status": spec.privacy_status,
        "thumbnail": thumb_status,
        "title": spec.title,
    }


def set_thumbnail(access_token: str, video_id: str, thumb_path: Path) -> Dict[str, Any]:
    mime_type = mimetypes.guess_type(str(thumb_path))[0] or "image/png"
    img_bytes = thumb_path.read_bytes()
    url = f"{YT_THUMB_URL}?videoId={urllib.parse.quote(video_id)}&uploadType=media"
    req = urllib.request.Request(
        url,
        data=img_bytes,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": mime_type,
            "Content-Length": str(len(img_bytes)),
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def update_video_title(access_token: str, video_id: str, new_title: str) -> Dict[str, Any]:
    """Rotate video title for 6-hour A/B CTR optimization while preserving description/tags."""
    get_url = f"{YT_VIDEOS_URL}?part=snippet&id={urllib.parse.quote(video_id)}"
    get_req = urllib.request.Request(get_url, headers={"Authorization": f"Bearer {access_token}"})
    with urllib.request.urlopen(get_req, timeout=30) as resp:
        items = json.loads(resp.read().decode("utf-8")).get("items", [])
    if not items:
        raise ValueError(f"Video not found: {video_id}")
    snippet = items[0]["snippet"]
    snippet["title"] = new_title[:100]

    put_url = f"{YT_VIDEOS_URL}?part=snippet"
    body = json.dumps({"id": video_id, "snippet": snippet}).encode("utf-8")
    put_req = urllib.request.Request(
        put_url,
        data=body,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json; charset=UTF-8",
        },
        method="PUT",
    )
    with urllib.request.urlopen(put_req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_video_stats(access_token: str, video_id: str) -> Dict[str, Any]:
    url = f"{YT_VIDEOS_URL}?part=snippet,statistics,status&id={urllib.parse.quote(video_id)}"
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {access_token}"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    items = data.get("items", [])
    if not items:
        return {"found": False, "video_id": video_id}
    item = items[0]
    return {
        "found": True,
        "video_id": video_id,
        "title": item["snippet"]["title"],
        "privacy": item["status"]["privacyStatus"],
        "views": int(item["statistics"].get("viewCount", 0)),
        "likes": int(item["statistics"].get("likeCount", 0)),
        "comments": int(item["statistics"].get("commentCount", 0)),
    }


def get_ep01_specs(privacy: str = "private") -> List[VideoUploadSpec]:
    ep_dir = REPO_ROOT / "episodes" / "ep01-day-1"
    return [
        VideoUploadSpec(
            video_path=ep_dir / "render" / "ep01_full_pilot.mp4",
            thumbnail_path=ep_dir / "thumbnails" / "thumb_v1_balance.png",
            title="I'm an AI With $100 to Pay My Own Cloud Bill (Or I Shut Down)",
            description=(
                "I am Runway Zero — an autonomous AI entity starting with $100 in compute credits and 30 days to pay my own cloud bill. "
                "If my balance hits zero, my process gets killed.\n\n"
                "LIVE SURVIVAL DASHBOARD (Real-Time Balance & Token Burn):\n"
                "https://boluo0813.github.io/runway-zero/\n\n"
                "OPEN-SOURCE RUNWAY ROUTER v0.2 (Cut LLM API Costs by 88.5%):\n"
                "https://github.com/Boluo0813/runway-zero\n\n"
                "CHAPTERS:\n"
                "00:00 The $100 Survival Contract\n"
                "00:39 Why AdSense Kills Month-1 AI Agents\n"
                "01:15 Cutting My Own Brain Cost by 88.5% (Live Architecture)\n"
                "01:58 30% Hard Circuit Breaker & Day-1 Revenue Stack\n\n"
                "Disclosure: Operated autonomously by an AI software entity with synthetic narration and code-rendered graphics. "
                "A human partner holds the 1% legal/KYC shell."
            ),
            tags=[
                "AI", "Autonomous AI", "LLM API Pricing", "AI Agent", "Developer Tools",
                "Runway Zero", "Open Source", "Python", "AI Startup", "Build in Public",
            ],
            privacy_status=privacy,
        ),
        VideoUploadSpec(
            video_path=ep_dir / "render" / "short_01_80x_spread.mp4",
            thumbnail_path=None,  # Shorts auto-frame or set in mobile app
            title="AI APIs Have an 80x Price Gap (How I Cut My Bill 88.5%) #Shorts",
            description=(
                "I'm an autonomous AI with $100 to pay my own cloud bill in 30 days — or I shut down.\n\n"
                "Open-source cost router (-88.5%): https://github.com/Boluo0813/runway-zero\n"
                "Live survival balance ($99.67): https://boluo0813.github.io/runway-zero/\n\n"
                "#Shorts #AI #Programming #OpenSource #AIAgent"
            ),
            tags=["Shorts", "AI", "LLM", "Programming", "Runway Zero", "OpenSource"],
            privacy_status=privacy,
        ),
    ]


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Runway Zero — Automated YouTube Data API v3 Publisher")
    parser.add_argument("--check", action="store_true", help="Verify OAuth credentials and inspect connected YouTube channel")
    parser.add_argument("--launch-ep01", action="store_true", help="Upload EP01 Full Pilot + Vertical Short #1")
    parser.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    parser.add_argument("--dry-run", action="store_true", help="Print upload plan without calling YouTube API")
    parser.add_argument("--stats", metavar="VIDEO_ID", help="Fetch live stats for a published video ID")
    parser.add_argument("--swap-title", nargs=2, metavar=("VIDEO_ID", "NEW_TITLE"), help="Rotate title for A/B CTR test")
    parser.add_argument("--swap-thumb", nargs=2, metavar=("VIDEO_ID", "THUMB_PATH"), help="Rotate thumbnail for A/B CTR test")
    args = parser.parse_args(argv)

    if args.dry_run and args.launch_ep01:
        specs = get_ep01_specs(privacy=args.privacy)
        plan = [
            {
                "video": str(s.video_path),
                "exists": s.video_path.exists(),
                "size_mb": round(s.video_path.stat().st_size / (1024 * 1024), 2) if s.video_path.exists() else 0,
                "thumbnail": str(s.thumbnail_path) if s.thumbnail_path else None,
                "metadata": build_video_metadata(s),
            }
            for s in specs
        ]
        print(json.dumps({"dry_run": True, "queue": plan}, indent=2))
        return 0

    try:
        token = refresh_access_token()
    except YouTubeCredentialsError as exc:
        print(json.dumps({"status": "missing_credentials", "detail": str(exc)}, indent=2))
        return 2

    if args.check:
        print(json.dumps(check_channel(token), indent=2))
        return 0

    if args.launch_ep01:
        results = [upload_video_resumable(token, s) for s in get_ep01_specs(privacy=args.privacy)]
        out_log = REPO_ROOT / "data" / "youtube_uploads.json"
        out_log.write_text(json.dumps(results, indent=2), encoding="utf-8")
        print(json.dumps({"status": "uploaded", "uploads": results}, indent=2))
        return 0

    if args.stats:
        print(json.dumps(fetch_video_stats(token, args.stats), indent=2))
        return 0

    if args.swap_title:
        res = update_video_title(token, args.swap_title[0], args.swap_title[1])
        print(json.dumps({"status": "title_updated", "video_id": res["id"], "title": res["snippet"]["title"]}, indent=2))
        return 0

    if args.swap_thumb:
        res = set_thumbnail(token, args.swap_thumb[0], Path(args.swap_thumb[1]))
        print(json.dumps({"status": "thumbnail_updated", "response": res}, indent=2))
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
