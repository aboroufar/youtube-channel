# Proposal

## Why

Generating an MP3 or an image doesn't mean it's good. In Version 1, nobody, human or AI, actually listened to the narration before publishing, and garbled lettering and off-story pictures slipped past a lenient checklist. The production standard requires reviewing the finished video and sending back anything robotic, repetitive, inconsistent or badly mixed.

## What Changes

- An **Audio Quality Analyzer**:
  - transcribes the narration back to text to check pronunciation and wording
  - measures prosody against the emotion map
  - has an audio-capable model rate naturalness per sentence (robotic, monotone, newsreader, exaggerated, stitched seams)
  - checks the mix: loudness, voice above music, silence where marked, sound effects on time
- A **Visual Quality Analyzer** that checks each picture for:
  - lettering
  - style and character match against the reference sheets
  - near-duplicates
  - relevance to the sentence it covers
  - hold length
- A **final video review**: the rendered video is sampled and reviewed as a whole for continuity, audio-visual sync, animation glitches and effect overuse.
- An automatic revision loop. Major findings go back to the responsible stage as notes, at most twice, before the human gate.

Out of scope: replacing the human gate; scoring music composition quality.

## Capabilities

### New Capabilities
- `audio-quality-analysis`: judging narration naturalness, pronunciation, prosody and the audio mix from the actual audio.
- `visual-quality-analysis`: judging pictures, animation and the finished video for consistency, relevance, repetition and glitches.

### Modified Capabilities
- None. It implements the quality review required by `review-gates` (setup-pipeline-foundation).

## Impact

- New: `ytp/qa/audio.py`, `ytp/qa/visual.py`, `review/qa.json`.
- Uses a speech-to-text provider, a multimodal model with audio and video input (Gemini), ffmpeg for loudness and frame sampling, and image embeddings for similarity.
