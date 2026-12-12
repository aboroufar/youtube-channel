# Design

## Context

Version 1 voiced each beat as one request, with one subtle tag and shared settings, so delivery could not change inside a beat. See proposal.md for why.

## Goals / Non-Goals

**Goals:** delivery that follows the story arc; numbers you can measure; no exaggeration.

**Non-Goals:** emotion recognition from video, multiple voices.

## Decisions

**Map first, then voice.** An LLM call (`claude-opus-5-5`) reads the script, the director's turning points (add-story-director) and the production standard. It returns the emotion map as structured JSON. Code validates the arc rules. Keeping direction separate from synthesis means a human can read and edit the map at the script gate, like a director's notes.

**Sentence-level synthesis with context.** Each sentence is a separate ElevenLabs request, with neighbouring sentences as context and its own settings: an expressive-model tag from a whitelist (`quietly, softly, serious, thoughtful, curious, dry, tense, urgent`), stability and speed. Clips are joined with generated silence of the mapped length. Volume offsets are applied as gain per clip (±4 dB maximum) before loudness normalisation of the whole track. Breaths come from the model's subtle breath tag or a short recorded breath sample at turning points. Pitch tendency is passed as part of the direction, because the provider has no direct pitch control. The measured check verifies pace and pauses, and the audio analyzer judges pitch and breath. This gives exact control of pauses, which the model alone does not.

**Measurement from data we already have.** Word timings give words per minute and gap lengths per sentence. Loudness per sentence comes from ffmpeg `ebur128`. No new provider is needed for this check; the naturalness judgement lives in add-quality-analyzers.

**Arc rules in code.** Energy deltas, the high-energy cap and the tag whitelist are checked deterministically, so overacting cannot slip through.

## Risks / Trade-offs

- [Per-sentence clips sound stitched] → neighbouring text as context, matching voice settings within a beat, and short crossfades of 20 ms at the joins. The audio analyzer listens for seams.
- [More requests cost more] → about 15–30 sentences per short episode, with cached clips reused when a sentence is unchanged.
- [Tags behave differently across model versions] → the whitelist and settings live in config, and the measured check catches drift.
