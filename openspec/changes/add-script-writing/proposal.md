# Proposal

## Why

The script decides retention and accuracy. The reference channel holds 20+ minutes with a clear structure: a countdown of items, each told as hook → context → investigation → open question, plus a recap montage. Every line is paired with a visual beat. Our scripts need the same structure for incidents. Each scene must carry a full visual direction (shot type, characters, effects, callouts, SFX) so the animation stage can build it without a human. Every spoken claim must point to the fact sheet.

## What Changes

- Two episode formats: **deep dive** (one incident, 8–15 min) and **countdown** (5–10 incidents on a theme, 15–22 min, e.g. "10 outages that broke the internet").
- Each incident follows the segment beats **hook → context → technical investigation → impact → lesson / open question**. Countdowns end with a **recap montage**.
- A script stage that writes `script/script.json`: scenes with narration, `spoken` TTS text, and a visual direction (shot type, scene description, characters from the cast, effects, native-text callouts, SFX cues, word-synced cue points), plus claims with source ids.
- A marked position for the engagement overlay and chapter breaks, one for each segment.
- A 45–60 s Shorts script built from the strongest segment.
- An automatic fact-check pass that lists warnings in REVIEW.md.
- A channel style guide (`channel/style.md`) used as the system prompt.

Out of scope: multilingual scripts, A/B hook testing on YouTube (later change).

## Capabilities

### New Capabilities
- `script-writing`: producing a scene-by-scene, source-linked narration script with full visual directions, in deep-dive or countdown format, plus a Shorts script.

### Modified Capabilities
- None.

## Impact

- New code: `ytp/stages/script.py`, `channel/style.md`.
- Reads `research/factsheet.json` (one or several incidents); writes `script/script.json`, the contract for voiceover and render.
- Triggers the script review gate from setup-pipeline-foundation.
