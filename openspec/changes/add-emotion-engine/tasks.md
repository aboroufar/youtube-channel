# Tasks

## 1. Emotion map

- [x] 1.1 Define the `EmotionMap` schema and arc validator (energy deltas, high-energy cap, tag whitelist, emphasis words exist); verify unit tests for each rule including the "shouts" scenario
- [x] 1.2 Implement the map-writing LLM call with the production standard and turning points as input; verify on the fake provider that the output validates

- [x] 1.3 Make beat `voice_direction` mandatory with voice acting (schema, keep human directions, write back to storyboard, refuse voicing when missing, word-level pauses); verify the missing-direction and pause-after-word tests

## 2. Synthesis from the map

- [x] 2.1 Split beats into sentences, synthesize each with context and mapped settings, insert mapped silences, join with 20 ms crossfades; verify the pause-before-"Defrost" timing test
- [x] 2.2 Add `channel/pronunciations.yaml` with spoken and caption forms; verify the "AK-SM 800" scenario

## 3. Verification

- [ ] 3.1 Measure words per minute, gaps and loudness per sentence, re-voice out-of-tolerance sentences (max 2), write flags to REVIEW.md; verify the rushed-sentence test with a fake clip

## 4. End to end

- [ ] 4.1 Regenerate the fridge-attack narration from an emotion map; verify every sentence is within tolerance and the six story moments in the spec are present in the map, then listen and compare with Version 1
