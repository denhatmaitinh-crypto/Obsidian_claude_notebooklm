---
name: yt-pipeline
description: End-to-end YouTube research pipeline. Given a research topic, find relevant YouTube videos (yt-search), push them into a new NotebookLM notebook, run analysis, optionally generate a deliverable, then save a structured markdown report to the Obsidian vault and show it in chat. Use when the user wants a full research session on a topic from one command.
---

# YouTube Research Pipeline

Combines the `yt-search` and `notebooklm` skills into one flow. The data source
is YouTube here, but the *structure* is the point — swap in PDFs, web pages, or
Drive docs and the pipeline logic stays the same.

## Inputs

- **Topic** (required): what the user wants researched, in their own words.
- **Source count** (default 10): how many videos to pull.
- **Deliverable** (optional): `flashcards`, `infographic`, `mind-map`, `audio`,
  `video`. If the user didn't specify one, **ask once**; if they decline or
  don't answer, assume none.

## Steps

1. **Find sources.** Run yt-search as JSON and keep the top N:
   ```bash
   python3 .claude/skills/yt-search/scripts/yt_search.py "<topic>" --limit 10 --json
   ```
   Keep all metadata (title, channel, subscribers, views, engagement ratio, URL)
   — it goes into the final report.

2. **Create the notebook.**
   ```bash
   notebooklm create "<topic>" --json    # capture .notebook.id
   ```

3. **Add the video URLs as sources** (`source add ... -n <id>`), then
   `source wait` each one until ready.

4. **Analyze.** Ask NotebookLM questions framed by the user's request, e.g.
   what's rising vs. stalling, repeated developer complaints/questions, outliers
   with unusual engagement, and content angles that are under-covered. Use
   `notebooklm ask ... -n <id> --json`.

5. **Deliverable (optional).** Only if the user asked for one. Confirm first
   (generation is slow), then `generate ... --wait` and `download` into
   `Research/attachments/`.

6. **Save + show.** Write a markdown report to the vault (see template below),
   then also print it in chat.

## Output location & naming

Save to: `Research/YYYY-MM-DD - <slugified topic>.md`
(Follow any naming/format rules in the vault's `CLAUDE.md` if they differ.)

## Report template

```markdown
---
title: "<topic>"
date: <YYYY-MM-DD>
tags: [research, youtube]
notebook_id: <id>
deliverable: <none | flashcards | ...>
---

# <topic>

## TL;DR
- 3–5 bullet conclusions.

## What's rising vs. stalling
...

## Repeated questions / pain points
...

## Outliers (unusual engagement vs. channel size)
...

## Under-covered angles
...

## Sources
| # | Title | Channel | Subs | Views | Views/Sub | URL |
|---|-------|---------|------|-------|-----------|-----|
| 1 | ...   | ...     | ...  | ...   | ...       | ... |

## Open questions
...
```

## Notes

- The user must have completed NotebookLM setup (`notebooklm login`) first.
- Whole run is typically a few minutes — most of it is NotebookLM analyzing on
  Google's side. Don't busy-wait; use the tools' `--wait` flags.
- Each saved report becomes long-term context: later sessions read the
  `Research/` folder to build on past work.
