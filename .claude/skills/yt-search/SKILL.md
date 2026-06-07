---
name: yt-search
description: Search YouTube and return structured video results (title, channel, subscribers, views, duration, upload date, URL, and a views-to-subscribers engagement ratio). Use when the user wants to find videos on a topic, gauge community interest, or collect YouTube sources for research. Supports yt-dlp (no API key) and the YouTube Data API v3.
---

# YouTube Search

Find videos on a topic and return clean, structured metadata so you can read
market signals (what's getting watched, which channels punch above their size).

## How to run

The work is done by `scripts/yt_search.py`. Run it with the skill directory:

```bash
python3 .claude/skills/yt-search/scripts/yt_search.py "QUERY" [options]
```

Options:
- `--limit N`     max results (default 20)
- `--months N`    only videos from the last N months (default 6; `0` = no filter)
- `--json`        machine-readable output (use this when feeding a pipeline)
- `--api-key KEY` YouTube Data API v3 key (or set the `YOUTUBE_API_KEY` env var)
- `--backend {auto,ytdlp,api}`  force a backend (default `auto`)

## Backends

- **yt-dlp** (default, no key): works out of the box. Subscriber counts may be
  missing for some channels — that's a yt-dlp limitation, not a bug.
- **YouTube Data API v3** (cleaner): used automatically when an API key is
  present. Gives accurate subscriber/view counts and reliable date filtering.

Pick the backend based on what the user has. If they ask for accurate
engagement numbers and have a key, prefer the API.

## Prerequisites

- `pip install -U yt-dlp` for the default backend.
- For the API backend: a free key from Google Cloud Console (enable
  "YouTube Data API v3"), then `export YOUTUBE_API_KEY=...`.

## Output

Results are sorted by engagement ratio (views ÷ subscribers), then raw views,
so outliers that over-perform their channel size rise to the top. Always
preserve the metadata (views, channel, subscribers, ratio, URL) when you pass
results onward — the pipeline depends on it.

## Examples

```bash
# Top 20, last 6 months, no key needed
python3 .claude/skills/yt-search/scripts/yt_search.py "AI agent frameworks 2026"

# 10 results as JSON for a pipeline
python3 .claude/skills/yt-search/scripts/yt_search.py "Solana DeFi" --limit 10 --json

# Accurate metadata via the Data API, last 12 months
YOUTUBE_API_KEY=xxxx python3 .claude/skills/yt-search/scripts/yt_search.py \
  "Rust async runtime" --months 12
```
