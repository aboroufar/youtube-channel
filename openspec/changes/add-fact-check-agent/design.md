# Design

## Context

The fact sheet with source ids exists (add-incident-research), and the script stage already runs a claim check on script text (add-script-writing). See proposal.md for why.

## Goals / Non-Goals

**Goals:** catch claims in every channel, including spoken numbers that TTS may alter; separate fact from storytelling.

**Non-Goals:** fixing the facts automatically; the writer revises.

## Decisions

**Check what was actually said.** Run speech-to-text on the final narration (ElevenLabs Scribe, or Whisper behind the `TranscribeProvider` interface) and check the transcript, not the script. That catches "seven hundred" voiced as "seventy" and pronunciation slips that change meaning.

**Separate extraction from judgement.** One call extracts atomic claims with their location (beat, word time, or screen element). A second call (`claude-opus-5-5`) labels each claim against the fact sheet only, with no web access, so judgement stays grounded in cited sources. If a claim needs a new source, research is re-run.

**Rules in code:** counters must match fact-sheet numbers, or be shown approximate when the label is reported. Titles must not contain numbers that differ from the narration. Attribution words ("Russia", "Iran", "state-backed", "gang") require a documented source.

## Risks / Trade-offs

- [Over-flagging creative language] → only statements about the world are claims; metaphors are labelled dramatization and need framing, not deletion.
- [Transcription errors raise false alarms] → a mismatch is re-checked by timing the clip; if the audio is right, the transcript is ignored.
