# CLAUDE.md — Research vault guide

This repo is an Obsidian vault wired up as a research machine: Claude Code
orchestrates, NotebookLM analyzes, and the vault is long-term memory. Read this
before doing research work here.

## Skills available

- **`yt-search`** — structured YouTube search (metadata + engagement ratio).
- **`notebooklm`** — drive NotebookLM via the `notebooklm-py` CLI.
- **`yt-pipeline`** — end-to-end: find sources → NotebookLM → analyze → save report.

The data source is interchangeable. The pipeline structure (gather → analyze →
save to memory) is the reusable part; YouTube is just one source.

## Output conventions

- Save research reports to `Research/` as `YYYY-MM-DD - <topic>.md`.
- Use lowercase-hyphen slugs for filenames; keep titles human-readable in
  frontmatter.
- Every report has YAML frontmatter: `title`, `date`, `tags`, and (if used)
  `notebook_id` and `deliverable`.
- Binary deliverables (audio, infographic, mind-map) go in
  `Research/attachments/`.

## Analysis style (default — tune over time)

- Lead with a 3–5 bullet TL;DR, then evidence.
- Always separate signal from hype: say what's actually adopted vs. talked about.
- Flag outliers and disagreement explicitly; note what's *under-covered*, not
  just what's popular.
- Always include a sources table with metadata so claims are traceable.

## Long-term memory

Past reports in `Research/` are context. Before a new study on a related topic,
skim existing reports and build on them rather than starting cold.

To keep this file aligned with how the user actually works, periodically run:

> "Update CLAUDE.md to better reflect my work style, analysis approach, and
> output preferences based on our recent sessions."

## Important caveats

- `notebooklm-py` is **unofficial** (undocumented Google APIs); it can break or
  rate-limit. Don't use it for sensitive data on a primary account.
- Interactive setup steps (`notebooklm login`, plugin installs, browser OAuth)
  must be done on the user's own machine, not in a cloud session.
