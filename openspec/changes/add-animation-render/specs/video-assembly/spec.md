# Spec Delta

## Purpose

Combines scene clips, narration, music, sound effects, overlays and captions into finished long-form and Shorts videos ready for review and upload.

## ADDED Requirements

### Requirement: Final long-form video
The stage SHALL write `render/final.mp4`: 1920×1080, 30 fps, H.264 and AAC, with the intro sting, all scenes in order and the narration track.

#### Scenario: Final file valid
- **WHEN** ffprobe reads final.mp4
- **THEN** it reports 1920×1080, 30 fps, and duration equal to narration plus intro within 1 second

### Requirement: Music under narration
Background music SHALL be ducked under narration, and the full mix SHALL measure -14 ±1 LUFS integrated. Only tracks with a licence file in `channel/music/` SHALL be used.

#### Scenario: Track without licence
- **WHEN** a music file has no matching licence file
- **THEN** it is never selected

### Requirement: Adaptive music and strategic silence
Each episode SHALL have a music bed that follows its emotional progression, ducked under narration so speech stays dominant, and the script SHALL be able to mark moments where music drops to silence before a key line.

#### Scenario: Silence before the turn
- **WHEN** a beat marks silence on the word "Defrost"
- **THEN** the music fades out just before that word and returns after it

### Requirement: Sound-effects layer
SFX cues from the script and automatic cues (whoosh on scene change, pop on callout) SHALL be mixed at their word or scene times, using only licensed files in `channel/sfx/`, and SHALL NOT mask narration.

#### Scenario: Alarm cue
- **WHEN** a scene has an `alarm` cue on the word "down"
- **THEN** the alarm SFX starts within 50 ms of that word, at least 6 dB below the narration

### Requirement: Engagement and progress overlays
The final video SHALL show an animated subscribe/like/comment overlay at the script's marked position (default about 15% in), and a chapter progress bar at each chapter start. Overlays SHALL NOT cover native callouts.

#### Scenario: Subscribe overlay
- **WHEN** final.mp4 is rendered
- **THEN** the overlay appears once near the marked time, for 4 seconds or less

### Requirement: Captions
The stage SHALL write `render/captions.srt` from word timings, with lines of 42 characters or fewer and 2 lines or fewer per cue.

#### Scenario: Caption sync
- **WHEN** the SRT is loaded with final.mp4
- **THEN** each cue starts within 100 ms of its first word, offset by the intro length

### Requirement: Vertical Short
The stage SHALL write `render/short.mp4`: 1080×1920, 60 seconds or less, using the Shorts narration, burned-in word-by-word captions, and panels re-framed or re-composed for vertical format.

#### Scenario: Short length
- **WHEN** ffprobe reads short.mp4
- **THEN** it is 1080×1920 and 60 seconds or less
