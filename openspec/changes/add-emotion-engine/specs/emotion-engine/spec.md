# Spec Delta

## Purpose

Turns the story's emotional arc into exact, per-sentence voice-acting directions and uses them to drive and verify narration, so delivery follows the story without sounding robotic or overacted.

## ADDED Requirements

### Requirement: Emotion map for every sentence
The stage SHALL write `script/emotion_map.json` with one entry per narration sentence: emotion label, energy from 0 to 1, pace (slow, natural or brisk, with a words-per-minute target), pitch tendency (lower, neutral, higher), volume offset in dB, an optional breath before the sentence, pause before and after in milliseconds, and emphasis words that exist in the sentence.

#### Scenario: Map covers the script
- **WHEN** the emotion stage runs on the sample episode
- **THEN** every narration sentence has exactly one map entry and every emphasis word appears in its sentence

#### Scenario: Story moments get the intended delivery
- **WHEN** the map is built for the fridge-attack episode
- **THEN** the opening is quiet and mysterious, "Defrost" is slow and deliberate with a pause before it, the rising heat is stronger and faster, the fire is urgent, the 700 stores line is serious and weighted, and the ending is calm and thoughtful

### Requirement: Voice direction is mandatory for every story section
When voice acting is enabled, every beat SHALL carry a `voice_direction` with emotion, intensity (1-5), speed, pitch level and variation, delivery, ordered pauses after named words, and performance notes; voicing SHALL refuse to run while any beat lacks one, and a human-written direction SHALL be kept exactly.

#### Scenario: Missing direction
- **WHEN** voice acting is on and beat b3 has no voice_direction
- **THEN** the map writer fills it, writes it back into the storyboard, and voicing is refused if it is still missing

#### Scenario: Pause after a named word
- **WHEN** b1's direction asks for 650 ms after "managers"
- **THEN** the silence between "managers" and the next word measures 650 ms ±20 ms in the word timings

### Requirement: Smooth arc and no overacting
Adjacent sentences SHALL NOT differ in energy by more than 0.4 unless the later one is marked a turning point. No more than 20% of sentences (and always at least one) MAY have energy above 0.8, and only delivery tags from the channel whitelist SHALL be used.

#### Scenario: Shouting requested
- **WHEN** the map asks for a "shouts" tag
- **THEN** validation fails because the tag is not on the whitelist, and the stage retries once with the rule stated

### Requirement: Narration rendered from the map
Each sentence SHALL be synthesized with its own direction, using the previous and next sentences as context. Pauses SHALL be inserted as real silence of the mapped length, not left to the model.

#### Scenario: Pause before the turn
- **WHEN** the map sets 900 ms of silence before "Defrost"
- **THEN** the word timings show a gap of 900 ms ±100 ms before that word

### Requirement: Measured delivery matches the map
After synthesis, each sentence's measured words per minute and pause lengths SHALL be within 15% of the map's targets. A sentence outside tolerance SHALL be re-voiced up to 2 times, then flagged in REVIEW.md.

#### Scenario: Rushed sentence
- **WHEN** a sentence mapped as slow measures 30% faster than its target
- **THEN** it is re-voiced with a slower setting and the result is measured again

### Requirement: Pronunciation dictionary
Names, acronyms, model numbers and figures SHALL be rewritten to their spoken form from `channel/pronunciations.yaml` before synthesis, while captions keep the written form.

#### Scenario: Product name
- **WHEN** narration contains "AK-SM 800"
- **THEN** the voice receives the dictionary's spoken form and the caption still shows "AK-SM 800"
