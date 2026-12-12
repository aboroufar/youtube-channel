# Tasks

## 1. Inputs

- [ ] 1.1 Write `channel/style.md` (voice, beat structure, beat-to-shot defaults, host appearances, banned phrases, word counts per format); verify it is loaded as the system prompt in a unit test
- [ ] 1.2 Add stub `render/templates.json` (illustration, split_screen, diagram, title_card, montage, ai_video with parameter schemas) and stub cast list; verify both parse

## 2. Script stage

- [ ] 2.1 Implement deep-dive generation producing `Script` (segments, beats, scenes with full visual direction, claims, `spoken`, chapters, engagement cue, `short`); verify with the fake provider that output validates
- [ ] 2.2 Implement the countdown flow (outline call, per-segment calls, recap montage); verify with the fake provider that a 10-item countdown validates and is ordered by impact
- [ ] 2.3 Add code checks (word counts, beats, ai_video ≤10%, variety, cue range, valid shot types and cast) with one retry; verify tests for every structural scenario in the spec
- [ ] 2.4 Implement the fact-check call and REVIEW.md warnings; verify the unsupported-claim test
- [ ] 2.5 Pass rejection notes into the prompt and show note and changed scenes in REVIEW.md; verify the rejection test

## 3. End to end

- [ ] 3.1 Run the script stage live on the sample episode; verify the episode stops at `awaiting_script_review`, REVIEW.md is readable, and a human read-through finds the hook lands within 30 s and visuals are varied
