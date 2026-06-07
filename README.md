# Obsidian × Claude Code × NotebookLM — Research Machine

A research pipeline: **Claude Code** orchestrates, **NotebookLM** does heavy
analysis (on Google's servers, not Claude tokens), and your **Obsidian vault**
is long-term memory that makes every future session smarter.

This repo already ships the three skills pre-built, so you skip the
`/skill-creator` steps from the original guide:

```
.claude/skills/
  yt-search/      # structured YouTube search (yt-dlp or YouTube Data API)
  notebooklm/     # drive NotebookLM via notebooklm-py
  yt-pipeline/    # end-to-end: find → analyze → save report to the vault
CLAUDE.md         # vault rules + analysis style (your "memory")
Research/         # reports land here
```

## Setup (≈10 min, on your own machine)

These steps are interactive and must run locally — they can't be done from a
cloud session.

### 1. Get this vault onto your machine
Clone/pull this repo and **open Obsidian on this folder**. Open Claude Code in
the same folder so it sees `.claude/skills/` and `CLAUDE.md`.

### 2. YouTube search backend
Default (no key):
```bash
pip install -U yt-dlp
```
Optional, for accurate subscriber/view counts — create a free key in Google
Cloud Console (enable **YouTube Data API v3**), then:
```bash
export YOUTUBE_API_KEY="your-key"   # the skill auto-switches to the API
```

### 3. NotebookLM (unofficial tool — read the caveat below)
```bash
pip install "notebooklm-py[browser]"
notebooklm login                      # opens a browser for Google OAuth
notebooklm auth check --test --json   # expect "status": "ok"
```

> ⚠️ `notebooklm-py` uses **undocumented Google APIs** that can break or
> rate-limit without notice, and isn't affiliated with Google. Use a
> non-sensitive account and install from PyPI (not `main`). Best for personal
> research, not production.

## Use it

Quick source search:
```
/yt-search AI agent frameworks 2026
```

Full research session (find videos → NotebookLM analysis → markdown report
saved to `Research/` and shown in chat):
```
/yt-pipeline Research AI agent frameworks in 2026: which are developers actually
adopting (LangGraph, CrewAI, AutoGen, Agno)? Find 10 sources, analyze adoption
vs. hype, outliers, and under-covered angles. Generate an infographic.
```

## Optimizations baked in (vs. the original guide)

- **No custom NotebookLM skill needed** — wraps the upstream-maintained
  `notebooklm-py` CLI directly, so it won't drift from the real API.
- **YouTube metadata works two ways** — yt-dlp by default, auto-upgrades to the
  YouTube Data API when a key is present.
- **Results sorted by engagement ratio** (views ÷ subscribers) so over-performing
  outliers surface first.
- **`CLAUDE.md` seeded** with output + analysis conventions from day one.

## Swap the source

YouTube is just one input. The pipeline structure stays identical for PDFs,
academic papers, web pages, or Google Drive docs — point `notebooklm source add`
at them instead.

---
Inspired by GiangxAI's free workflow guide.
