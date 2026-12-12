# Tasks

## 1. Extraction

- [ ] 1.1 Add `TranscribeProvider` (ElevenLabs Scribe) and a fake; verify a transcript of the b4 clip contains "seven hundred"
- [ ] 1.2 Extract claims from transcript, callouts, counters, title, thumbnail text, description and image checklists into `review/claims.json`; verify each claim has a location

## 2. Judgement and rules

- [ ] 2.1 Label claims (documented, reported, inference, dramatization) against the fact sheet; verify the conflicting-store-count scenario
- [ ] 2.2 Add code rules (counter approximation, title numbers, attribution words, framed dramatization); verify the "one word" and attribution scenarios

## 3. Gate and references

- [ ] 3.1 Block the final gate on unsupported claims, write the claims table and Sources section to REVIEW.md and the description; verify the clean-episode scenario

## 4. End to end

- [ ] 4.1 Run the agent on the fridge-attack Version 1 episode; verify it flags the "one word" opening and the "700 Fridges" title wording, and lists every source
