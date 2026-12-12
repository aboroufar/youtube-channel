# Tasks

## 1. Audio analyzer

- [ ] 1.1 Transcribe clips and compute per-sentence word error and name and number mismatches; verify the misheard-number scenario with a fixture clip
- [ ] 1.2 Add the per-sentence naturalness rating with an audio-capable model and rubric; verify on Version 1 fridge clips that a JSON score and flags are returned for every sentence
- [ ] 1.3 Add mix checks (loudness, speech-to-music margin per window, silence windows, sound-effect onset timing); verify the music-too-loud scenario with a test mix

## 2. Visual analyzer

- [ ] 2.1 Add embedding-based duplicate and style or character similarity checks; verify the apron-colour drift fixture fails
- [ ] 2.2 Add relevance scoring per cut against its sentence; verify the off-story scenario
- [ ] 2.3 Add the final video review (frame sampling around effects and cuts, number-versus-narration check, hold length, effect budget, holistic video pass); verify the doubled-edge fixture is reported with cut and time

## 3. Revision loop

- [ ] 3.1 Route findings to owning stages with notes (max 2 rounds) and write the remaining ones to REVIEW.md; verify the still-failing scenario

## 4. End to end

- [ ] 4.1 Run both analyzers on the fridge-attack Version 1 episode; verify the report covers every sentence and cut, and compare its audio verdicts with a human listen
