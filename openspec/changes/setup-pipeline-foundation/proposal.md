# Proposal

## Why

The channel must turn an incident topic into a published, animated video with almost no manual work. Every later stage (research, script, voice, animation, packaging, upload) needs a shared backbone first. That backbone holds one episode's state on disk, runs the stages in order, resumes after a crash, and stops at human review points so wrong facts about real incidents never reach YouTube.

## What Changes

- New Python project `ytp` (YouTube pipeline) with a CLI: `ytp new [--format deep_dive|countdown]`, `ytp run`, `ytp run --all`, `ytp status`, `ytp approve`, `ytp reject`.
- An episode is a folder `episodes/<slug>/` with `episode.json` (state and history) plus one subfolder of files for each stage.
- A fixed, ordered list of stages. Each stage reads the previous stage's files and writes its own. Re-running skips stages that already finished.
- Two review gates: after the script, and after the final render. The pipeline pauses there, writes a `REVIEW.md` and sends one notification.
- A sample episode fixture (AWS us-east-1 outage, 20 Oct 2025) used by every change for end-to-end checks.
- A daily scheduler entry (cron/launchd) that runs `ytp run --all`.

Out of scope: the stages themselves (separate changes), a web UI, multi-user access, cloud hosting, a database.

## Capabilities

### New Capabilities
- `episode-pipeline`: episode lifecycle on disk, ordered stage execution, resume and idempotency, batch runs.
- `review-gates`: pausing at human approval points, approve/reject with notes, notification.

### Modified Capabilities
- None.

## Impact

- New code: `src/ytp/` (CLI, pipeline runner, episode store, provider registry), `tests/`, `episodes/sample-aws-us-east-1-2025-10/`.
- Dependencies: Python 3.12, `typer` (CLI), `pydantic` (file schemas), `pytest`.
- Env vars: `YTP_NOTIFY_WEBHOOK` (optional).
