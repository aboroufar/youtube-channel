# Spec Delta

## Purpose

Checks the story's rhythm against what keeps viewers watching, fixes weak spots before publishing, and learns from real retention data afterwards.

## ADDED Requirements

### Requirement: Rhythm timeline
The optimizer SHALL build a timeline sampled every 2 seconds with new-information, visual-change, emotional-intensity and audio-event signals, built from the script, emotion map, shot plan and sound cues.

#### Scenario: Timeline built
- **WHEN** the optimizer runs on a 53-second episode
- **THEN** `review/retention.json` holds 27 samples, each with all four signals

### Requirement: Weak-spot detection
The optimizer SHALL flag a hook without tension or a question in the first 5 seconds, any 8-second window with no new information and no visual change, and a key reveal placed after 60% of the runtime without an earlier tease.

#### Scenario: Dead zone
- **WHEN** seconds 20 to 29 add no new fact and hold one picture
- **THEN** a dead-zone finding names that window and proposes a trim or an added cut

### Requirement: Fixes routed and re-checked
Each finding SHALL carry one concrete fix routed to the script or director stage; after fixes the timeline SHALL be rebuilt and re-checked, up to 2 rounds.

#### Scenario: Hook fixed
- **WHEN** the weak-hook finding is fixed by moving the "one word" line into the first 5 seconds
- **THEN** the re-check no longer flags the hook

### Requirement: Learning from real retention
After publishing, the optimizer SHALL import the YouTube Studio retention export, compare actual drop points with its predictions, and append lessons (pattern, time, effect size) to `channel/retention-lessons.yaml` for use on later episodes.

#### Scenario: Missed drop
- **WHEN** viewers drop sharply at 0:38 where the prediction showed low risk
- **THEN** a lesson records what was on screen and in the narration at 0:38, and the next episode's check includes that pattern
