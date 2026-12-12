# Spec Delta

## Purpose

Defines and enforces one recognisable illustrated look, recurring host and stick-figure cast, so hundreds of AI-generated panels read as a single show.

## ADDED Requirements

### Requirement: Style kit on disk
The channel SHALL have a style kit in `channel/style/`: a style bible (text), 3–6 style reference images, a palette, fonts, a host character sheet (front, three-quarter, side, 4 or more poses) and one sheet for each cast role.

#### Scenario: Kit check
- **WHEN** `ytp style check` runs
- **THEN** it confirms every required file exists and reports any missing ones

### Requirement: Every generated panel uses the style references
Every image generation request SHALL include the style bible prompt and the style reference images, plus the host or cast sheets when the scene includes those characters.

#### Scenario: Host in scene
- **WHEN** a scene's characters include `host`
- **THEN** the request carries the host sheet as a reference image

### Requirement: Episode cast and prop references
Each episode SHALL define its recurring characters and props (for example the engineer, a cat, the address book, worker robots) with a reference sheet generated once, and every scene that shows one SHALL send its sheet as a reference image. Consecutive scenes in the same place SHALL also send the previous scene as a reference.

#### Scenario: Prop stays the same
- **WHEN** the address book appears in five scenes
- **THEN** it has the same color, shape and details in all five

### Requirement: Storyboard adherence check
Each scene SHALL carry a must-show checklist. After generation a vision model SHALL check the panel strictly against it (wrong color, state, count or object counts as missing). A failing panel SHALL be regenerated once with the missing items named, then flagged in REVIEW.md for a human look.

#### Scenario: Wrong object
- **WHEN** a scene asks for a glowing phone and the panel shows a burning tablet
- **THEN** the check lists the phone as missing and the panel is regenerated

### Requirement: Style consistency check
Each generated panel SHALL be compared to the style references with an image-similarity score, and panels below the threshold SHALL be regenerated up to 2 times, then flagged in REVIEW.md.

#### Scenario: Off-style panel
- **WHEN** a panel comes back photorealistic
- **THEN** it scores below the threshold, is regenerated, and is flagged if it still fails

### Requirement: No text inside generated art
Generated panels SHALL contain no lettering. An OCR pass SHALL reject any panel with detected text and regenerate it, up to 2 times. All words on screen SHALL be native text layers.

#### Scenario: Garbled label
- **WHEN** OCR finds "OCTER DE PAREMPONCL" on a generated building
- **THEN** the panel is regenerated, and the final video shows no text that was not rendered as a native layer

#### Scenario: Lettering survives regeneration
- **WHEN** a regenerated panel still contains lettering
- **THEN** an image-edit pass erases the lettering from that panel and the check runs again

### Requirement: No real people or company logos
Generated art SHALL NOT depict real people's likenesses or company logos. Companies appear only as native text or neutral icons.

#### Scenario: Prompt mentions a CEO
- **WHEN** a scene description names a real person
- **THEN** the person is replaced with a generic cast role before sending and a warning is logged
