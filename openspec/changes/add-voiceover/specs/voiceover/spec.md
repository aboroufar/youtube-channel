# Spec Delta

## Purpose

Produces narration audio with scene and word timings from the approved script, so animation and captions can be synchronised automatically.

## ADDED Requirements

### Requirement: Narration audio per episode
The voiceover stage SHALL produce `audio/voice.mp3` for all scenes in order and `audio/short.mp3` for the Shorts script, using the configured channel voice.

#### Scenario: Sample episode voiced
- **WHEN** voiceover runs on an approved script
- **THEN** both files exist and their durations match the sum of scene audio within 0.5 seconds

### Requirement: Natural human delivery
Narration SHALL use one fixed, human-sounding ElevenLabs voice chosen by a blind listening test, with expressive settings and neighbouring lines passed as context so delivery flows across scenes. Operating-system or browser speech voices SHALL NOT be used for published audio.

#### Scenario: Voice selection
- **WHEN** the channel voice is chosen
- **THEN** 3 to 5 candidate voices read the same sample shot and the chosen voice id is stored in config with the listening notes

### Requirement: Delivery follows each scene
Each scene SHALL be voiced with its delivery direction using the expressive voice model's inline tags. If that model is refused, the stage SHALL fall back to the stable model with the tags removed and per-scene voice settings standing in for the tone. Tags SHALL never be spoken or shown in captions.

#### Scenario: Expressive model refused
- **WHEN** the provider rejects the expressive model for a scene
- **THEN** that scene is voiced by the stable model and its captions contain no bracketed tags

### Requirement: Timings file
The stage SHALL write `audio/timings.json` with, for each scene, start and end seconds and a list of words with start and end seconds.

#### Scenario: Scene boundaries
- **WHEN** timings.json is read
- **THEN** scenes are in script order, do not overlap, and the last scene ends at the audio duration

### Requirement: Only runs after script approval
The stage SHALL NOT run unless the script gate is approved.

#### Scenario: Unapproved script
- **WHEN** the episode is `awaiting_script_review`
- **THEN** voiceover does not run

### Requirement: Loudness target
Final narration audio SHALL be normalised to -14 LUFS integrated, with true peak at or below -1 dBTP.

#### Scenario: Loudness check
- **WHEN** voice.mp3 is measured with an EBU R128 meter
- **THEN** integrated loudness is -14 ±1 LUFS

### Requirement: Re-voice only changed scenes
When a scene's spoken text is unchanged since the last run, its cached audio SHALL be reused.

#### Scenario: One scene edited
- **WHEN** the reviewer edits one scene and the stage re-runs
- **THEN** only that scene is sent to the TTS provider
