# Spec Delta

## Purpose

Turns a sourced fact sheet into a narrated, scene-by-scene script with full visual directions, in deep-dive or countdown format, so voice and animation can be produced automatically and claims can be reviewed against sources.

## ADDED Requirements

### Requirement: Episode formats and length
The script SHALL use the episode's format: `deep_dive` (one incident, 1,300–2,300 words) or `countdown` (5–10 incidents, 2,300–3,300 words, ordered from least to most impactful).

#### Scenario: Countdown script
- **WHEN** the script stage runs on a countdown episode with 10 incidents
- **THEN** script.json has 10 segments ordered by ascending impact score and total narration within the word range

### Requirement: Segment beats
Each incident segment SHALL contain, in order, the beats hook, context, investigation, impact, and lesson or open question, each tagged on its scenes. The episode SHALL open with a cold-open hook of 30 seconds or less.

#### Scenario: Missing investigation beat
- **WHEN** a segment has no `investigation` scene
- **THEN** the stage retries once with the error, then fails if still missing

### Requirement: Recap montage for countdowns
A countdown script SHALL end with a recap scene of shot type `montage` that references every segment.

#### Scenario: Recap present
- **WHEN** a countdown script is written
- **THEN** its last scene is a montage listing all segment ids

### Requirement: Full visual direction per scene
Each scene SHALL have a shot type from `render/templates.json`, a scene description with no on-screen words, characters from the cast list, effects, callouts (native on-screen text), SFX cues, and word cue points. At most 10% of scenes SHALL be `ai_video`.

#### Scenario: Unknown shot type or cast member
- **WHEN** the model names a shot type or character that does not exist
- **THEN** the stage retries once with the valid lists, then fails if still invalid

### Requirement: Visual variety
No more than 3 consecutive scenes SHALL share a shot type, and each segment SHALL include at least one `diagram` or `split_screen` scene.

#### Scenario: Monotone sequence
- **WHEN** five illustration scenes appear in a row
- **THEN** the stage retries with the variety error

### Requirement: Chapters and engagement cue
The script SHALL mark one chapter start per segment (with a short chapter title) and one engagement-overlay cue point between 10% and 25% of the runtime.

#### Scenario: Cue placement
- **WHEN** script.json is validated
- **THEN** exactly one engagement cue exists and it falls in the allowed range

### Requirement: Conversational spoken style
Narration SHALL read like a person talking to a friend: contractions, short sentences, direct address ("you"), natural pauses written with ellipses or dashes, and at least one light joke or wry aside per segment. Dates and times SHALL be phrased the way people say them.

#### Scenario: Written-style sentence
- **WHEN** a scene's narration contains a sentence over 25 words or no contractions in a whole segment
- **THEN** the stage retries once with a "make it sound spoken" note, then flags it in REVIEW.md

### Requirement: YouTube storytelling, not news reading
Narration SHALL be told as a story to the viewer: a hook that withholds the payoff, rising stakes, at least one punchline, and an ending that opens a new question. Each scene SHALL carry a delivery direction (for example whisper, excited, sigh, sarcastic) matching its picture and beat, and mark its highlight words.

#### Scenario: News-style opening
- **WHEN** the first scene opens with a date and a plain statement of what happened
- **THEN** the stage retries once asking for a hook that withholds the payoff

#### Scenario: Delivery direction present
- **WHEN** script.json is validated
- **THEN** every scene has a delivery direction and at least one highlight word that exists in its narration

### Requirement: One visual gag per illustrated scene
Every `illustration` and `split_screen` scene description SHALL contain one specific, family-friendly visual gag tied to the narration (for example a phone levitating from vibration, a worker riding a snail), and no two scenes in an episode SHALL reuse the same gag.

#### Scenario: Plain scene
- **WHEN** a scene description only depicts the literal action with no gag
- **THEN** the stage retries once asking for a gag for that scene

### Requirement: Claims linked to sources
Each factual statement in narration SHALL appear in the scene's `claims` list with source ids from the fact sheet. A claim with no matching fact sheet entry SHALL produce a fact-check warning.

#### Scenario: Unsupported claim
- **WHEN** narration states a dollar loss not in the fact sheet
- **THEN** REVIEW.md lists that claim under "Fact-check warnings"

### Requirement: Shorts script
The stage SHALL also write a Shorts script of 110–160 words from the strongest segment, with its own hook and vertical-friendly visual directions.

#### Scenario: Shorts present
- **WHEN** the script stage finishes
- **THEN** script.json contains a `short` section within the word range

### Requirement: Use rejection notes
When the script gate was rejected, the next run SHALL include the reviewer's note in the generation request, and the new REVIEW.md SHALL show the note and the scenes that changed.

#### Scenario: Rewrite after rejection
- **WHEN** the reviewer rejected with "hook is too slow"
- **THEN** the new script's hook differs from the previous one and REVIEW.md shows the note
