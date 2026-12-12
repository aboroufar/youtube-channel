# Spec Delta

## Purpose

Decides how important each moment of the story is and turns that into a controlled plan of shots, camera moves, emphasis, silence and sound, so attention is directed deliberately instead of by fixed word triggers.

## ADDED Requirements

### Requirement: Importance and turning points
The director SHALL score every sentence's importance from 0 to 1 with a one-line reason, and SHALL label the episode's turning points (hook, reveal, escalation, impact, resolution).

#### Scenario: Turning points found
- **WHEN** the director runs on the fridge-attack script
- **THEN** "Defrost" is labelled the reveal, "seven hundred supermarkets" the impact, and both score 0.8 or higher

### Requirement: Important moments get a treatment
Each sentence with importance of 0.7 or more SHALL get at least one treatment from the toolbox (cut, camera move, punch-in, freeze frame, reveal, scene transition, pause, music change, sound accent, text highlight, counter). Sentences below 0.4 SHALL get no treatment beyond camera movement.

#### Scenario: Quiet line
- **WHEN** a connecting sentence scores 0.3
- **THEN** its only treatment is a slow camera move

### Requirement: High-intensity budget
High-intensity treatments (punch-in, freeze frame, flash, big counter, sound impact, silence drop, sudden music change) SHALL be limited to 2 per minute and SHALL NOT occur on consecutive sentences.

#### Scenario: Over budget
- **WHEN** the plan puts high-intensity treatments on three sentences within one minute
- **THEN** validation keeps the two highest-scoring and downgrades the third to a camera move

### Requirement: Shot plan follows intensity
Each beat SHALL be split into cuts with a shot size (wide, medium, close-up) and cut points on words. Beats with average energy above 0.6 SHALL cut at least every 4 seconds; calm beats may hold up to 8 seconds; no picture SHALL hold longer than 8 seconds.

#### Scenario: Tense beat
- **WHEN** the fire beat lasts 9 seconds at energy 0.7
- **THEN** the shot plan has at least 3 cuts

### Requirement: Plan becomes the storyboard
The director's plan SHALL be written as the storyboard's cuts, effects, callouts and sound cues, every cue word SHALL exist in the narration, and the decisions with their reasons SHALL appear in REVIEW.md.

#### Scenario: Human override
- **WHEN** a reviewer removes a punch-in in REVIEW.md and rejects with that note
- **THEN** the next plan omits that treatment and keeps the rest unchanged
