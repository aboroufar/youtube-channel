# Proposal

## Why

A video can be accurate and well made and still lose viewers in its first 15 seconds or in a flat middle. The production standard asks for a strong hook, steady momentum and pacing matched to intensity. That needs an explicit check of the story's rhythm before publishing, and learning from real audience-retention data afterwards.

## What Changes

- A **Retention Optimizer** that builds a timeline of the cut episode, sampled every 2 seconds:
  - new information
  - visual change (cuts, reveals, motion)
  - emotional intensity (from the emotion map)
  - audio events and silence
- It flags weak hooks, dead zones, predictable stretches and late payoffs, predicts the risk of viewers leaving for every 5-second window, and sends concrete fixes (trim, reorder, add a cut, move a reveal earlier) to the script or director stage. At most 2 rounds.
- After publishing, it imports YouTube Studio retention exports, compares predicted and actual drop points, and stores the lessons for future episodes.

Out of scope: A/B title testing, thumbnail optimization (add-packaging-metadata).

## Capabilities

### New Capabilities
- `retention-optimization`: analysing story rhythm, predicting where viewers leave, sending fixes before publish, and learning from real retention data after.

### Modified Capabilities
- None.

## Impact

- New: `ytp/stages/retention.py`, `review/retention.json`, `channel/retention-lessons.yaml`.
- Runs after the director and before rendering (on the plan), then on the rendered episode. Uses the installed `yt-retention` skill's export format for real data.
