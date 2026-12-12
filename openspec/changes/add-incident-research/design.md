# Design

## Context

Uses the provider and stage interfaces from setup-pipeline-foundation. See proposal.md for why.

## Goals / Non-Goals

**Goals:** cheap, cited research; output a reviewer can check in minutes.

**Non-Goals:** full article archiving, multi-language sources.

## Decisions

**Claude with server-side web search and web fetch tools.** One agent loop asks the model to find and read sources, then return JSON that matches the `FactSheet` schema (structured output). This beats our own scraper plus a search API: there is less code, and the model reads the pages it cites. Model: `claude-sonnet-5-5` for research; `claude-opus-5-5` only for the conflict check if quality needs it.

**Validation in code, not trust in the model.** After the model returns, code checks that each `source_id` exists, each source URL returns HTTP 200, and counts sources by kind. A failure triggers one retry with the errors fed back; a second failure fails the stage.

**Topic refresh = same provider, different prompt.** Seed queries: "major outage", "postmortem", "post-incident review", plus status-history pages of AWS, Azure, GCP, Cloudflare and GitHub. Dedupe is an LLM yes/no comparison against existing titles. Fuzzy string matching misses rewordings like "CrowdStrike Falcon update" vs "Windows BSOD July 2024".

**Countdowns research each incident separately.** One agent call per member incident, run in parallel, with results merged into one fact sheet and sources de-duplicated by URL. This keeps each call focused and lets weak items drop without redoing the rest.

**Rejection notes.** If the script gate is rejected with a note about facts, that note is passed to research too when the user runs `--from research`.

## Risks / Trade-offs

- [Model invents a URL] → the HTTP check rejects it, so it never reaches the fact sheet.
- [Recent incident, postmortem not out yet] → the impact score is lowered for incidents under 7 days old, so they wait for the official summary.
- [Cost per episode] → research is capped by `max_uses` on the search tool (e.g. 15) and logged per episode.
