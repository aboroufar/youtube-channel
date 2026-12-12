# Proposal

## Why

Narration drives the timing of the whole video. Animation scenes, captions and cuts all line up to it, so the voiceover must produce audio plus exact timings, in one consistent channel voice.

## What Changes

- A voiceover stage that reads each scene's `spoken` text and produces `audio/voice.mp3` (long-form), `audio/short.mp3`, and `audio/timings.json` with scene start and end times and word-level timestamps.
- One fixed channel voice, configured once.
- Loudness normalised to YouTube's target.

Out of scope: voice cloning of a real person, multiple narrators, background music (render stage).

## Capabilities

### New Capabilities
- `voiceover`: turning script narration into timed narration audio.

### Modified Capabilities
- None.

## Impact

- New code: `ytp/stages/voiceover.py`, `providers/tts_elevenlabs.py`.
- Dependencies: `ffmpeg` on PATH.
- Env vars: `ELEVENLABS_API_KEY`, `YTP_VOICE_ID`.
