# Spec Delta

## Purpose

Judges pictures, animation and the finished video for consistency, relevance and quality, so repetitive, off-story or glitchy visuals are corrected automatically.

## ADDED Requirements

### Requirement: Per-picture checks
Every cut SHALL pass strict checks for lettering, style match to the style references, character match to cast sheets, relevance to the sentence it covers (score of 3 or more out of 5), and no near-duplicate of another cut in the episode.

#### Scenario: Off-story picture
- **WHEN** a cut covering "the fridges did exactly what they were told" shows only a car park
- **THEN** relevance scores below 3 and the cut is regenerated with the sentence attached

#### Scenario: Character drift
- **WHEN** the manager's apron changes from green to blue between cuts
- **THEN** the cut fails the character match and is regenerated with the cast sheet

### Requirement: Final video review
The rendered video SHALL be reviewed as a whole: frames sampled at least twice per second for glitches (doubled edges, misaligned effect regions, popping), checks that on-screen numbers match the narration at that moment, holds over 8 seconds, and effect overuse against the director's budget.

#### Scenario: Doubled edges
- **WHEN** a wobble effect shows a visible duplicate edge in sampled frames
- **THEN** the finding names the cut and time, and the effect is removed or replaced with a layer-based move

### Requirement: Automatic revision loop
Major audio or visual findings SHALL be sent to the responsible stage as revision notes, up to 2 rounds; remaining findings SHALL be listed in REVIEW.md, and the episode SHALL NOT be marked ready while any major finding remains.

#### Scenario: Still failing after two rounds
- **WHEN** a cut fails relevance after 2 regenerations
- **THEN** the episode reaches the human gate marked "not ready" with that finding at the top of REVIEW.md
