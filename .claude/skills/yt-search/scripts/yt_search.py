#!/usr/bin/env python3
"""Search YouTube and return structured video results.

Two backends:
  * yt-dlp (default)   - no API key required.
  * YouTube Data API v3 - cleaner metadata (subscribers, views). Needs a key.

The backend is chosen automatically:
  - If --api-key is passed OR the YOUTUBE_API_KEY env var is set -> Data API.
  - Otherwise -> yt-dlp.
Force a backend with --backend {ytdlp,api}.

Outputs a human-readable report by default, or JSON with --json.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def human(n) -> str:
    """1234567 -> '1.2M'. Falls back to str() for non-numbers."""
    try:
        n = float(n)
    except (TypeError, ValueError):
        return "N/A"
    for unit in ("", "K", "M", "B"):
        if abs(n) < 1000:
            return f"{n:.0f}{unit}" if unit == "" else f"{n:.1f}{unit}"
        n /= 1000
    return f"{n:.1f}T"


def parse_duration_seconds(value) -> int | None:
    """Accept seconds (yt-dlp) or ISO-8601 'PT#H#M#S' (Data API)."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return int(value)
    # ISO 8601 e.g. PT1H2M3S
    import re

    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", str(value))
    if not m:
        return None
    h, mi, s = (int(x) if x else 0 for x in m.groups())
    return h * 3600 + mi * 60 + s


def fmt_duration(seconds) -> str:
    if seconds is None:
        return "N/A"
    seconds = int(seconds)
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def within_months(upload_date: dt.date | None, months: int) -> bool:
    if upload_date is None or months <= 0:
        return True
    cutoff = dt.date.today() - dt.timedelta(days=months * 30)
    return upload_date >= cutoff


# --------------------------------------------------------------------------- #
# Backend: yt-dlp
# --------------------------------------------------------------------------- #
def search_ytdlp(query: str, limit: int) -> list[dict]:
    """Use yt-dlp to fetch per-video metadata as JSON lines."""
    # Over-fetch so the date filter still leaves enough results.
    n = max(limit * 3, limit + 10)
    cmd = [
        "yt-dlp",
        f"ytsearch{n}:{query}",
        "--dump-json",
        "--no-warnings",
        "--ignore-errors",
        "--no-playlist",
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    except FileNotFoundError:
        sys.exit("ERROR: yt-dlp not found. Install it: pip install -U yt-dlp")
    except subprocess.TimeoutExpired:
        sys.exit("ERROR: yt-dlp timed out.")

    results = []
    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        upload_date = None
        if d.get("upload_date"):
            try:
                upload_date = dt.datetime.strptime(d["upload_date"], "%Y%m%d").date()
            except ValueError:
                pass
        results.append(
            {
                "title": d.get("title"),
                "channel": d.get("channel") or d.get("uploader"),
                "subscribers": d.get("channel_follower_count"),
                "views": d.get("view_count"),
                "duration_s": parse_duration_seconds(d.get("duration")),
                "upload_date": upload_date,
                "url": d.get("webpage_url")
                or f"https://www.youtube.com/watch?v={d.get('id')}",
            }
        )
    return results


# --------------------------------------------------------------------------- #
# Backend: YouTube Data API v3
# --------------------------------------------------------------------------- #
def _api_get(path: str, params: dict, key: str) -> dict:
    params = {**params, "key": key}
    url = f"https://www.googleapis.com/youtube/v3/{path}?{urllib.parse.urlencode(params)}"
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        sys.exit(f"ERROR: YouTube Data API HTTP {e.code}: {body[:300]}")


def search_api(query: str, limit: int, months: int, key: str) -> list[dict]:
    published_after = None
    if months > 0:
        cutoff = dt.datetime.utcnow() - dt.timedelta(days=months * 30)
        published_after = cutoff.strftime("%Y-%m-%dT%H:%M:%SZ")

    search_params = {
        "part": "snippet",
        "q": query,
        "type": "video",
        "maxResults": min(max(limit, 1), 50),
        "order": "relevance",
    }
    if published_after:
        search_params["publishedAfter"] = published_after

    sr = _api_get("search", search_params, key)
    video_ids, channel_ids = [], set()
    meta = {}
    for item in sr.get("items", []):
        vid = item["id"]["videoId"]
        sn = item["snippet"]
        video_ids.append(vid)
        channel_ids.add(sn["channelId"])
        meta[vid] = {"channel_id": sn["channelId"], "title": sn["title"],
                     "channel": sn["channelTitle"], "published": sn["publishedAt"]}

    if not video_ids:
        return []

    # videos.list -> statistics + contentDetails (duration, view count)
    vr = _api_get("videos", {"part": "statistics,contentDetails",
                             "id": ",".join(video_ids)}, key)
    for item in vr.get("items", []):
        m = meta[item["id"]]
        m["views"] = int(item.get("statistics", {}).get("viewCount", 0))
        m["duration_s"] = parse_duration_seconds(
            item.get("contentDetails", {}).get("duration"))

    # channels.list -> subscriber counts
    cr = _api_get("channels", {"part": "statistics",
                              "id": ",".join(channel_ids)}, key)
    subs = {}
    for item in cr.get("items", []):
        st = item.get("statistics", {})
        subs[item["id"]] = None if st.get("hiddenSubscriberCount") else int(
            st.get("subscriberCount", 0))

    results = []
    for vid in video_ids:
        m = meta[vid]
        try:
            published = dt.datetime.strptime(
                m["published"], "%Y-%m-%dT%H:%M:%SZ").date()
        except ValueError:
            published = None
        results.append({
            "title": m["title"],
            "channel": m["channel"],
            "subscribers": subs.get(m["channel_id"]),
            "views": m.get("views"),
            "duration_s": m.get("duration_s"),
            "upload_date": published,
            "url": f"https://www.youtube.com/watch?v={vid}",
        })
    return results


# --------------------------------------------------------------------------- #
# Output
# --------------------------------------------------------------------------- #
def engagement_ratio(views, subs):
    if not views or not subs:
        return None
    return views / subs


def render_text(rows: list[dict], query: str, months: int, backend: str) -> str:
    lines = [
        f"# YouTube search: {query}",
        f"_backend: {backend} · window: last {months} months · {len(rows)} results_",
        "",
    ]
    for i, r in enumerate(rows, 1):
        ratio = engagement_ratio(r["views"], r["subscribers"])
        lines += [
            "-" * 60,
            f"{i}. {r['title']}",
            f"   Channel:     {r['channel']}  ({human(r['subscribers'])} subs)",
            f"   Views:       {human(r['views'])}",
            f"   Engagement:  {ratio:.2f} views/sub" if ratio else
            "   Engagement:  N/A",
            f"   Duration:    {fmt_duration(r['duration_s'])}",
            f"   Uploaded:    {r['upload_date'] or 'N/A'}",
            f"   URL:         {r['url']}",
        ]
    lines.append("-" * 60)
    return "\n".join(lines)


def to_jsonable(rows: list[dict]) -> list[dict]:
    out = []
    for r in rows:
        d = dict(r)
        d["upload_date"] = r["upload_date"].isoformat() if r["upload_date"] else None
        d["duration"] = fmt_duration(r["duration_s"])
        d["engagement_ratio"] = engagement_ratio(r["views"], r["subscribers"])
        out.append(d)
    return out


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main():
    p = argparse.ArgumentParser(description="Structured YouTube search.")
    p.add_argument("query", help="search query")
    p.add_argument("--months", type=int, default=6,
                   help="only keep videos from the last N months (0 = no filter)")
    p.add_argument("--limit", type=int, default=20, help="max results (default 20)")
    p.add_argument("--api-key", default=os.environ.get("YOUTUBE_API_KEY"),
                   help="YouTube Data API v3 key (or set YOUTUBE_API_KEY)")
    p.add_argument("--backend", choices=["auto", "ytdlp", "api"], default="auto")
    p.add_argument("--json", action="store_true", help="emit JSON instead of text")
    args = p.parse_args()

    backend = args.backend
    if backend == "auto":
        backend = "api" if args.api_key else "ytdlp"
    if backend == "api" and not args.api_key:
        sys.exit("ERROR: --backend api needs --api-key or YOUTUBE_API_KEY.")

    if backend == "api":
        rows = search_api(args.query, args.limit, args.months, args.api_key)
    else:
        rows = search_ytdlp(args.query, args.limit)
        rows = [r for r in rows if within_months(r["upload_date"], args.months)]

    # Sort by engagement ratio (desc), then views.
    rows.sort(key=lambda r: (engagement_ratio(r["views"], r["subscribers"]) or 0,
                             r["views"] or 0), reverse=True)
    rows = rows[: args.limit]

    if args.json:
        print(json.dumps({"query": args.query, "backend": backend,
                          "months": args.months, "results": to_jsonable(rows)},
                         ensure_ascii=False, indent=2))
    else:
        print(render_text(rows, args.query, args.months, backend))


if __name__ == "__main__":
    main()
