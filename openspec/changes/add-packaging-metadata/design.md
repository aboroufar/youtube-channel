# Design

## Context

Thumbnail rendering reuses the Remotion project from add-animation-render (`npx remotion still`). See proposal.md for why.

## Goals / Non-Goals

**Goals:** strong click-through packaging that stays factual; YouTube rules enforced in code.

**Non-Goals:** keyword volume APIs, competitor scraping.

## Decisions

**One LLM call for text** (`claude-sonnet-5-5`, structured output) with fact sheet, script hook and scene list. Code then checks lengths and that sources are present, and builds chapters itself from timings rather than trusting the model's timestamps.

**Thumbnail = episode panels + host pose + Remotion still.** Reuse the episode's strongest generated panel (or 3–4 for countdowns) and a host pose layer from the style kit, so no extra generation is usually needed. A `Thumbnail` composition adds 2–4 words of bold outlined text and a brand frame. Rendering text in code keeps it legible, which AI images get wrong (see the reference's garbled labels).

**Repo skills.** The installed `yt-package` and `yt-seo` skills can be used by a human at the review gate to improve options. The pipeline does not depend on them.

## Risks / Trade-offs

- [Clickbait that misstates facts] → the title-vs-fact-sheet check by the LLM fact checker from add-script-writing, plus the human gate.
- [Thumbnail upload needs a verified YouTube account] → noted in the publish change; packaging still produces the file.
