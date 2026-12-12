# Spec Delta

## Purpose

Judges the actual narration and mix, not the files' existence, so robotic or overacted delivery, mispronunciations and bad mixing are caught and fixed before a human reviews the episode.

## ADDED Requirements

### Requirement: Pronunciation and wording check
Each narration clip SHALL be transcribed and compared to its script sentence; a word error rate above 5% or any misheard name, number or acronym SHALL be a major finding for that sentence.

#### Scenario: Number misheard
- **WHEN** "seven hundred" transcribes as "seventy"
- **THEN** that sentence is re-voiced with the pronunciation dictionary entry and checked again

### Requirement: Naturalness rating per sentence
An audio-capable model SHALL rate each sentence from 1 to 5 on natural delivery and flag robotic, monotone, newsreader, exaggerated or stitched-seam issues. A score below 3 or any flag SHALL be a major finding.

#### Scenario: Overacted line
- **WHEN** the fire sentence is rated "exaggerated"
- **THEN** the emotion map energy for that sentence is lowered by 0.2 and the sentence is re-voiced

### Requirement: Mix check
The full mix SHALL measure -14 ±1 LUFS, narration SHALL sit at least 10 dB above music while speaking, music SHALL be near-silent inside marked silences, and every sound effect SHALL start within 80 ms of its cue.

#### Scenario: Music too loud
- **WHEN** music sits 4 dB under the voice during a sentence
- **THEN** the finding names the time range and the mix is re-balanced
