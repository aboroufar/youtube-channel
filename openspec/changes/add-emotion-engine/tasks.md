# Tasks

## 1. Emotion map

- [ ] 1.1 Define the `EmotionMap` schema and arc validator (energy deltas, high-energy cap, tag whitelist, emphasis words exist); verify unit tests for each rule including the "shouts" scenario
- [ ] 1.2 Implement the map-writing LLM call with the production standard and turning points as input; verify on the fake provider that the output validates

## 2. Synthesis from the map

- [ ] 2.1 Split beats into sentences, synthesize each with context and mapped settings, insert mapped silences, join with 20 ms crossfades; verify the pause-before-"Defrost" timing test
- [ ] 2.2 Add `channel/pronunciations.yaml` with spoken and caption forms; verify the "AK-SM 800" scenario

## 3. Verification

- [ ] 3.1 Measure words per minute, gaps and loudness per sentence, re-voice out-of-tolerance sentences (max 2), write flags to REVIEW.md; verify the rushed-sentence test with a fake clip

## 4. End to end

- [ ] 4.1 Regenerate the fridge-attack narration from an emotion map; verify every sentence is within tolerance and the six story moments in the spec are present in the map, then listen and compare with Version 1
