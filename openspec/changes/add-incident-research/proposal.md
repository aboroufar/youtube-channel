# Proposal

## Why

The channel's value is getting the facts right about incidents that really happened. Topic choice and research need to be automatic, so the pipeline never runs dry. They also need sources, so every claim in a video can be traced and checked at the script review gate.

## What Changes

- A topic backlog (`topics.yaml`) that AI fills from news, cloud status pages and post-incident reports, ranked by impact and search interest. It holds two kinds of candidate: single incidents (for deep dives) and **countdown themes** (e.g. "10 cloud outages that broke the internet", "7 deploys that cost millions") with their incident lists, the format that holds the reference channel's audience for 20+ minutes.
- `ytp topics refresh` proposes new candidates. `ytp topics pick` turns the best one into an episode (`ytp new`).
- A research stage that collects sources (official postmortem first, then reputable news) and writes `research/factsheet.json` with one entry per incident (one for a deep dive, 5–10 for a countdown). Each entry has a timeline, root cause, impact numbers and a source list, with every fact linked to source ids.

Out of scope: paid news APIs, scraping behind paywalls, non-English sources (a later change).

## Capabilities

### New Capabilities
- `topic-discovery`: finding, ranking and de-duplicating candidate incidents in a backlog.
- `incident-research`: producing a sourced fact sheet for one incident.

### Modified Capabilities
- None.

## Impact

- New code: `ytp/stages/research.py`, `ytp/topics.py`, LLM provider (Claude with the web search tool).
- Env vars: `ANTHROPIC_API_KEY`.
- Writes `research/factsheet.json`, the contract the script stage reads.
