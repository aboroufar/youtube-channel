# Proposal

## Why

In Version 1, every callout, zoom, silence and sound cue was placed by hand on a chosen word. That doesn't scale, and it either overused effects (the "artificial" pass) or underused them. The production standard asks to identify the turning points and highlight them with controlled cues. A director should decide how important each moment is before deciding what to do with it.

## What Changes

- An **AI Story Director** stage that scores each sentence's importance (0–1, with a reason) and marks the turning points: hook, reveal, escalation, impact, resolution.
- A **treatment plan** chosen from a toolbox, within a budget: cut, camera move, punch-in, before/after reveal, silence, sound accent, text overlay, counter, music change.
- A **shot plan** per beat: shot sizes, cut points and hold lengths matched to intensity.
- The director's output generates the storyboard's cuts, effects, callouts and sound cues, which replaces the hand-written JSON of Version 1. A human can still override any decision at the script gate.

Out of scope: choosing the music track itself, thumbnails (add-packaging-metadata).

## Capabilities

### New Capabilities
- `story-direction`: scoring narrative importance and turning it into a budgeted plan of shots, camera, emphasis and sound for every moment.

### Modified Capabilities
- None. It produces the storyboard data that add-animation-render already consumes.

## Impact

- New: `ytp/stages/direct.py`, `script/direction.json`. Writes the storyboard's `cuts`, `fx`, `callouts` and `sfx` cues.
- Runs after script and emotion map, before images and voice. Feeds add-retention-optimizer.
