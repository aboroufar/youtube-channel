# Proposal

## Why

In Version 1, voice direction was a single tag per paragraph with the same voice settings everywhere. The delivery could not follow the story moment by moment. The quiet open, the deliberate "Defrost", the rising heat, the urgent fire, the heavy "700 stores" and the calm ending all sounded alike or were overacted. The production standard asks for professional voice acting with dynamic pace, pauses and intensity, and no exaggeration.

## What Changes

- An **emotion map** for the whole episode (`script/emotion_map.json`). Every sentence gets an emotion, energy, pace target, pauses before and after, and emphasis words, all placed on one story arc.
- Validation of the map: no jarring jumps between sentences except at marked turning points, and a cap on high-energy delivery.
- Voice rendering driven by the map: synthesis per sentence with its own direction and neighbouring context, explicit silences for pauses, and a whitelist of subtle delivery tags.
- Measured verification: each sentence's real pace and pauses (from word timings) must land within tolerance of the map, or it is re-voiced.
- A pronunciation dictionary for names, acronyms and numbers.

Out of scope: voice cloning, multiple narrators, singing, non-English delivery.

## Capabilities

### New Capabilities
- `emotion-engine`: turning the story's emotional arc into exact, verifiable voice-acting directions and driving narration synthesis from them.

### Modified Capabilities
- None. This builds on `voiceover` (add-voiceover) without changing its file contracts.

## Impact

- New: `ytp/stages/emotion.py`, `script/emotion_map.json`, `channel/pronunciations.yaml`.
- Voiceover synthesizes per sentence instead of per beat; `audio/timings.json` is unchanged for later stages.
- Depends on: add-script-writing, add-voiceover; feeds add-story-director and add-quality-analyzers.
