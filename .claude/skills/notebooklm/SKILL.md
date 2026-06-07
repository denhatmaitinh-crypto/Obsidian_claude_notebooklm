---
name: notebooklm
description: Drive Google NotebookLM from the CLI via the notebooklm-py tool. Use to create a notebook, add sources (URLs, YouTube links, PDFs, files), ask questions across sources, and generate deliverables (audio overview, video, mind-map, flashcards, infographic, quiz, slide-deck). Heavy analysis runs on Google's servers, not on Claude tokens.
---

# NotebookLM (via notebooklm-py)

Wraps the unofficial [`notebooklm-py`](https://github.com/teng-lin/notebooklm-py)
CLI. NotebookLM does the heavy reading/analysis on Google's infrastructure, so
it does not consume Claude tokens.

> ⚠️ **Unofficial tool.** `notebooklm-py` uses undocumented Google APIs that can
> break or rate-limit without notice. Don't use a sensitive account; install
> from PyPI (not the `main` branch). The user must have run `notebooklm login`
> on their own machine first — that step can't be done from a cloud session.

## Setup (one-time, on the user's machine)

```bash
pip install "notebooklm-py[browser]"
notebooklm login                 # opens a browser for Google OAuth
notebooklm auth check --test --json   # expect "status": "ok"
```

## Core commands

Always use **explicit notebook IDs** (`-n <id>` / `--notebook <id>`) rather than
relying on `notebooklm use`, so parallel runs don't clobber each other's state.
Append `--json` when you need to parse IDs programmatically.

```bash
# Create a notebook -> capture .notebook.id from the JSON
notebooklm create "My Research" --json

# Add sources (URLs, YouTube, PDFs, local files)
notebooklm source add "https://www.youtube.com/watch?v=XXXX" -n <id>
notebooklm source add "./paper.pdf" -n <id>
notebooklm source wait <source_id> -n <id>      # wait until status: ready

# Ask across all sources (optionally save the answer as a note)
notebooklm ask "What are the key themes and disagreements?" -n <id> --json
notebooklm ask "Summarize the consensus" -n <id> --save-as-note
```

## Deliverables

Generation is slow (audio ~minutes, video longer). Use `--wait` to block until
done, then `download`. **Confirm with the user before generating** — these are
long-running and may write files.

```bash
notebooklm generate audio "make it engaging" -n <id> --wait
notebooklm generate mind-map -n <id> --wait
notebooklm generate flashcards --quantity more -n <id> --wait
notebooklm generate infographic --orientation portrait -n <id> --wait
notebooklm generate quiz --difficulty hard -n <id> --wait
notebooklm generate slide-deck -n <id> --wait
notebooklm generate video --style whiteboard -n <id> --wait

# Download into the vault (or an attachments folder)
notebooklm download audio ./Research/attachments/overview.mp3
notebooklm download mind-map --format json ./Research/attachments/mindmap.json
notebooklm download flashcards --format markdown ./Research/attachments/cards.md
notebooklm download infographic ./Research/attachments/infographic.png
```

## Error recovery

- `auth check` fails / session expired → tell the user to run `notebooklm login`.
- Rate-limit error → wait 5–10 minutes and retry.
- Exit codes: `0` success, `1` error, `2` timeout.

## When NOT to use this

For plain text analysis you can often skip NotebookLM and analyze sources
directly with WebFetch/your own reasoning, then save to the vault — that avoids
depending on a fragile unofficial API. Reach for NotebookLM when you specifically
want its **free deliverables**: audio overview, video, mind-map, infographic.
