# Spec Delta

## Purpose

Produces the title, thumbnail, description, chapters and tags for each episode, so videos are clickable and findable without manual copywriting.

## ADDED Requirements

### Requirement: Title options
The stage SHALL produce 3 title options of 60 characters or fewer and mark one as chosen. Titles SHALL NOT state facts absent from the fact sheet.

#### Scenario: Title length
- **WHEN** metadata.json is read
- **THEN** it has 3 titles of 60 characters or fewer, and exactly one is chosen

### Requirement: Description with sources and chapters
The description SHALL contain a 2–3 sentence summary in its first 150 characters, chapters, the list of source URLs from the fact sheet, and an AI-assistance disclosure line.

#### Scenario: Sources listed
- **WHEN** the description is generated
- **THEN** every `official` source URL from the fact sheet appears in it

### Requirement: Valid chapters
Chapters SHALL start at 0:00, have at least 3 entries, and each SHALL be at least 10 seconds long. Chapter titles and times SHALL come from the script's chapter marks (one per segment) and scene timings plus the intro offset.

#### Scenario: Short scene merged
- **WHEN** a scene is under 10 seconds
- **THEN** it is merged into the previous chapter

### Requirement: Thumbnail
The stage SHALL write `package/thumbnail.png` at 1280×720 and under 2 MB, with text of 4 words or fewer, plus one alternative `thumbnail_b.png`.

#### Scenario: Host on thumbnail
- **WHEN** the thumbnail is composed
- **THEN** it includes a host pose from the style kit and all text is a native layer (OCR reads exactly the intended words)

#### Scenario: Thumbnail file valid
- **WHEN** thumbnail.png is inspected
- **THEN** it is 1280×720 PNG under 2 MB

### Requirement: Final review gate
After packaging, REVIEW.md SHALL show the chosen title, both thumbnails, the description and the path to final.mp4 and short.mp4, and the episode SHALL enter `awaiting_final_review`.

#### Scenario: Gate reached
- **WHEN** the package stage finishes
- **THEN** the episode state is `awaiting_final_review` and a notification is sent
