# Spec Delta

## Purpose

Verifies every factual statement the viewer hears or sees, separates documented facts from storytelling, and keeps references, so dramatization is never presented as history.

## ADDED Requirements

### Requirement: Claims from everything the viewer perceives
The agent SHALL extract claims from the transcript of the final narration audio, on-screen callouts and counters, title options, thumbnail text, description, and image checklists that depict events.

#### Scenario: Counter mismatch
- **WHEN** a counter ends at 700 but the narration says "around seven hundred" and the fact sheet records 700 as a minister's estimate
- **THEN** the claim is labelled reported and the counter must show an approximate form such as "~700"

### Requirement: Four labels
Each claim SHALL be labelled documented (two or more reliable sources agree), reported (single source or conflicting sources), inference (reasoned from facts), or dramatization (storytelling device), with source ids for documented and reported claims.

#### Scenario: Conflicting store counts
- **WHEN** sources give 300, 700 and "hundreds" for affected stores
- **THEN** the claim is labelled reported, all values are listed with sources, and the narration must hedge it

### Requirement: Dramatization must be framed
A dramatization SHALL NOT be phrased as a documented event. Specific attacker messages, motives, identities and attribution SHALL NOT be stated without a documented source.

#### Scenario: The "one word" opening
- **WHEN** the narration says hackers sent supermarkets "a message… just one word"
- **THEN** it is labelled dramatization, and the agent requires wording that makes the figure of speech clear (for example "in effect, a one-word order: defrost") or a documented source for a literal message

#### Scenario: Attribution
- **WHEN** a script line suggests a state actor was behind the attack and no source attributes it
- **THEN** the claim is unsupported and blocks the gate

### Requirement: Block and reference
Any unsupported claim SHALL block the final gate with the exact line and a suggested fix. All documented and reported claims SHALL be listed with source URLs in REVIEW.md and appended to the video description.

#### Scenario: Clean episode
- **WHEN** every claim is labelled and none is unsupported
- **THEN** the gate is not blocked and the description contains a Sources section with every cited URL
