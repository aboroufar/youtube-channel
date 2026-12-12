# Design

## Context

Greenfield repo. See proposal.md for why. Later changes plug stages into this runner, so the file contracts below are the API between stages.

## Goals / Non-Goals

**Goals:** plain files you can open and edit by hand, crash-safe resume, one place that knows stage order.

**Non-Goals:** parallel stage execution, distributed workers, a database, a UI.

## Decisions

**Files, not a database.** Each episode is a folder. Reviewers open `script.json` or `final.mp4` directly, and git or rsync are enough for backups. A SQLite queue was considered and rejected: it adds a migration story for a single-user tool.

**Episode layout (the contract between stages):**
```
episodes/<slug>/
  episode.json            # state, history[], notes{stage: text}, done{stage: bool}
  research/factsheet.json # owned by add-incident-research
  script/script.json      # owned by add-script-writing
  audio/voice.mp3, audio/timings.json      # add-voiceover
  render/final.mp4, render/short.mp4, render/captions.srt  # add-animation-render
  package/thumbnail.png, package/metadata.json             # add-packaging-metadata
  publish/youtube.json    # add-youtube-publish
  REVIEW.md
```
Each file has a pydantic model in `ytp/schemas.py`, so a stage fails fast when its input is malformed.

**Stage interface.** A stage is a module with `NAME` and `run(ep: Episode) -> None` that writes its outputs. The runner holds `STAGES = [research, script, GATE_SCRIPT, voiceover, render, package, GATE_FINAL, publish]`, and that list is the only place order is defined. A stage writes into a temp dir and renames it into place when done, so a crash never leaves half outputs that look finished.

**State machine.** States: `proposed`, `running:<stage>`, `awaiting_script_review`, `awaiting_final_review`, `failed`, `published`. `episode.json` is written atomically (write temp file, then `os.replace`).

**Providers.** External AI services (LLM, TTS, image, video, YouTube) are reached through a small Protocol per kind in `ytp/providers/`, chosen by env var. Tests use fake providers that return fixture files, so the whole pipeline runs offline in CI.

**Scheduler.** A documented crontab or launchd plist runs `ytp run --all` daily. No scheduler code of our own.

**Notification.** One HTTP POST of JSON `{text}` to `YTP_NOTIFY_WEBHOOK`. That works with Slack, Discord, ntfy and Telegram-bridge URLs.

## Risks / Trade-offs

- [Two runs on the same episode at once] → a lock file `episodes/<slug>/.lock` with the PID; a stale lock (dead PID) is removed.
- [Schema drift between stages] → pydantic models are shared, and the sample episode E2E test runs in every change.
- [Large media in repo] → `episodes/*/audio|render` are git-ignored; only the sample fixture's small JSON is committed.

## Migration Plan

New project, no migration.
