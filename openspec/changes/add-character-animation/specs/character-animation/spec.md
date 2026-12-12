# Spec Delta

## Purpose

Brings illustrated panels to life with consistent characters, expressive pose and expression changes, layered depth, story-driven lighting and cinematic transitions, without the artifacts of simple region effects.

## ADDED Requirements

### Requirement: Consistent characters and places
Every cut showing a cast member or a recurring location SHALL be generated with its reference sheet and SHALL pass a similarity check against it; consecutive cuts in the same location SHALL use the previous cut as a continuity reference.

#### Scenario: Same store, next shot
- **WHEN** a close-up follows a wide shot of the same freezer aisle
- **THEN** the close-up keeps the aisle's colours, lighting and fixtures and passes the similarity check

### Requirement: Expressions and poses follow the story
A cut MAY define 2–4 variants of the same panel differing only in expression or pose; the player SHALL switch or blend between them on emotion-map cues, and variants SHALL keep identical composition outside the changed region.

#### Scenario: Manager reacts
- **WHEN** the narration reaches "the cold aisles were warm" on the manager cut
- **THEN** the manager's face changes from neutral to dismayed within 6 frames while the rest of the frame stays identical

### Requirement: Layered depth instead of region wobble
Key cuts SHALL be split into at least background and foreground layers, with the background inpainted behind the cut-out; camera moves SHALL move the layers at different speeds, and region-clone wobble SHALL NOT be used where layers exist.

#### Scenario: Parallax pan
- **WHEN** a layered cut pans left
- **THEN** the foreground moves at least 1.5 times faster than the background and no doubled edge appears in sampled frames

### Requirement: Lighting keyed to events
Light layers (glow, flicker, sweep, grade) SHALL be keyed to story events from the director's plan and limited to the channel palette.

#### Scenario: Alarm light
- **WHEN** the fire event starts
- **THEN** an orange-red flicker light layer fades in over 0.3 seconds on that cut and fades out at the cut's end

### Requirement: Transitions and hero clips by plan
Transitions between beats SHALL be chosen by the director from match cut, light-leak dissolve, push and whip; at most 2 image-to-video hero clips SHALL be used per episode, each 6 seconds or less, falling back to the layered still if generation fails.

#### Scenario: Hero clip fails
- **WHEN** the video model errors on a hero shot
- **THEN** the layered still with parallax is used and REVIEW.md notes the fallback

### Requirement: Lip sync only for on-screen speech
Lip sync SHALL be applied only to cuts where a character speaks on screen, using mouth-shape variants timed to phonemes; narrator-led cuts SHALL have no mouth animation.

#### Scenario: Narrator-led episode
- **WHEN** no cut has on-screen dialogue
- **THEN** no mouth variants are generated
