# Design

## Context

Reads `script.json` (`spoken` per scene). See proposal.md for why.

## Goals / Non-Goals

**Goals:** natural voice, word timestamps for captions, low cost on re-runs.

**Non-Goals:** emotion control per line, SSML authoring by hand.

## Decisions

**ElevenLabs with-timestamps endpoint, one request per scene.** It returns audio and character-level alignment in one call. We fold characters into words. Per-scene requests keep the cache simple (key = hash of voice id, model and text) and isolate retries. The previous scene's text is passed as context for consistent prosody. Alternatives: OpenAI TTS (no timestamps, so a Whisper pass would be needed) or Azure (good, but SSML-heavy). Either can be swapped in behind the `TTSProvider` interface.

**Concatenate and normalise with ffmpeg.** Scene clips are joined with 300 ms gaps (the gap is added to the timings), then run through the `loudnorm` two-pass filter.

**Cache folder** `audio/cache/<hash>.mp3` plus alignment JSON.

## Risks / Trade-offs

- [Mispronounced tech terms] → a pronunciation dictionary `channel/pronunciations.yaml` is applied to `spoken` text before TTS.
- [Provider price changes] → characters billed are logged per episode.
