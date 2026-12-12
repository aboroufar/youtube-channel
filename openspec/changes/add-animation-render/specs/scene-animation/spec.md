# Spec Delta

## Purpose

Turns each script scene into an animated clip in the channel style, keeping illustrated panels in constant motion and synced to narration, without manual editing.

## ADDED Requirements

### Requirement: Clip per scene matching narration length
The render stage SHALL produce one clip per scene whose duration equals that scene's duration in `audio/timings.json`, within one frame at 30 fps.

#### Scenario: All scenes rendered
- **WHEN** render runs on a voiced episode
- **THEN** `render/scenes/<scene-id>.mp4` exists for every scene with the correct duration

### Requirement: Editing rhythm follows intensity
Each narration beat SHALL be covered by one or more visual cuts (wide, medium, close-up) placed on its words; tense beats SHALL cut faster than atmospheric ones, and no single picture SHALL hold longer than 8 seconds.

#### Scenario: Tense beat
- **WHEN** a beat is marked tense and lasts 9 seconds
- **THEN** it contains at least 3 cuts

### Requirement: Shot types from a registry
Each scene SHALL be rendered by one shot type in `render/templates.json`: `illustration`, `split_screen`, `diagram`, `title_card`, `montage` or `ai_video`. Each shot type SHALL validate its parameters before rendering.

#### Scenario: Bad parameters
- **WHEN** a split_screen scene has only one side
- **THEN** the stage fails naming the scene and the missing field

### Requirement: Layered panels for depth and movement
`illustration` and `split_screen` scenes SHALL be built from a background plate plus separately generated character and prop layers with backgrounds removed, so layers can move independently.

#### Scenario: Parallax
- **WHEN** an illustration scene with a camera pan renders
- **THEN** the foreground layers move faster than the background

### Requirement: Story-driven panel motion
Scenes SHALL animate what the narration describes, not only the camera: a before/after state of the same panel revealed on a cue word, effects (flicker, glow, wobble, shake) placed on regions a vision model located in the panel, and rolling counters for key numbers.

#### Scenario: State change on a word
- **WHEN** a scene's narration says "defrost" and the scene has an after-state where the fridges glow red
- **THEN** the after-state sweeps over the panel starting within 2 frames of that word

#### Scenario: Region not found
- **WHEN** the vision model cannot locate a region an effect needs
- **THEN** that effect is skipped, the scene still renders, and REVIEW.md lists the skipped effect

### Requirement: Highlight beats feel important
On each highlight word the scene SHALL apply at least one emphasis treatment (punch-in zoom on the located region, spotlight that darkens the rest, cinema bars, color flash, big centered number) with a matching sound cue (boom, heartbeat, riser, record scratch).

#### Scenario: Big number lands
- **WHEN** the narration says "seven hundred stores"
- **THEN** a large number counts up to 700 in the center of the frame with a boom, and leaves before the next beat

### Requirement: Constant motion
No shot SHALL hold a fully static frame for more than 2 seconds. Every shot SHALL have at least a camera move, plus the effects and character gestures named in the scene.

#### Scenario: Static check
- **WHEN** consecutive frames of any scene clip are compared
- **THEN** no run of identical frames lasts longer than 2 seconds

### Requirement: Word-synced cues
Shots SHALL trigger elements on spoken words from word timings: callout text appearing, a diagram node failing, an effect starting, a character gesture.

#### Scenario: Failure on keyword
- **WHEN** a diagram marks the node "DynamoDB" to fail on the word "DNS"
- **THEN** the node turns red within 2 frames of that word's start time

### Requirement: Diagrams with native labels
`diagram` shots SHALL use an illustrated base in the channel style with every label, arrow and number drawn as native vector or text layers.

#### Scenario: Request flow diagram
- **WHEN** a diagram scene shows client → load balancer → DynamoDB
- **THEN** the three labels are native text and the base image passed the OCR check

### Requirement: Rare AI video with fallback
`ai_video` scenes SHALL use a generated clip in the channel style, looped or trimmed to length. After two provider failures the scene SHALL fall back to an `illustration` with camera motion, and REVIEW.md SHALL note the fallback.

#### Scenario: Video generation fails
- **WHEN** the video provider errors twice
- **THEN** the scene renders as an illustration and REVIEW.md lists the fallback
