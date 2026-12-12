# Tasks

## 1. Visual identity kit (needs your picks)

- [ ] 1.1 Write `channel/style/bible.md` (ink outline weight, watercolor and crosshatch shading, palette, white stick-figure cast rules, composition, "no text" rule); verify `ytp style check` reads it
- [ ] 1.2 Implement `ImageProvider` with reference-image support, one real provider and a fake, with prompt-hash cache; verify unit tests with the fake and one live call
- [ ] 1.3 Generate 12 host character candidates; you pick one; generate the host sheet (4 angles, 6 poses: point, think, shocked, explain, walk, facepalm); verify `ytp style check` passes for the host
- [ ] 1.4 Generate cast sheets (engineer, on-call SRE, customer, executive, attacker) and 4 style reference plates (data center, office, war room, city at night); verify `ytp style check` passes for the full kit

## 2. Generation quality gates

- [ ] 2.1 Add background removal for character and prop layers; verify a cut-out PNG has a transparent background in a test
- [ ] 2.2 Add OCR text rejection with regeneration (max 2) and the REVIEW.md flag; verify the garbled-label test using a fixture image with text
- [ ] 2.3 Add the style-similarity score, threshold config and regeneration; verify a photorealistic fixture fails and a kit plate passes
- [ ] 2.4 Add real-person replacement in prompts; verify the CEO-name test
- [ ] 2.5 Add per-episode cast/prop reference sheets, previous-scene continuity reference, and the strict storyboard adherence check with one regeneration (port from `demo/make_assets.py`); verify a fixture panel with a wrong object fails the check

## 3. Remotion shot types

- [ ] 3.1 Scaffold `render/` (Node 20), brand tokens, `Camera`, `Callout` and intro sting; verify `npx remotion render Intro out.mp4`
- [ ] 3.2 Build `Illustration` (layers, parallax, pose swaps) and `Effects` (smoke, sparks, flicker, alarm, gear, packets, glitch); verify the parallax and static-frame tests on a sample scene
- [ ] 3.3 Build `Diagram` with native labels and word-synced failure cues; verify the "DynamoDB turns red on DNS" frame test
- [ ] 3.5 Port story-driven motion from `demo/player.html` (after-state reveal, region flicker/glow/bob/shake from located boxes, counters) into Remotion; verify the "defrost" reveal frame test
- [ ] 3.6 Port highlight treatments (punch-in, spotlight, bars, flash, big counters) and the sound cue set from `demo/player.html`; verify the punch-in frame centers the located region
- [ ] 3.4 Build `SplitScreen`, `TitleCard`, `Montage`, `AiVideo` with Ken Burns fallback; write the real `templates.json` with JSON Schemas; verify each renders from sample props and bad props fail

## 4. Render stage and assembly

- [ ] 4.1 Implement `stages/render.py`: layer generation, props per scene, parallel cached renders; verify every clip duration matches timings within a frame
- [ ] 4.2 Build the `Episode` composition: intro, scenes, narration, ducked licensed music, SFX layer, engagement overlay, chapter progress bar; verify ffprobe values, -14 ±1 LUFS and the alarm-cue timing test
- [ ] 4.3 Generate captions.srt; verify the caption sync test
- [ ] 4.4 Build the `Short` composition (vertical re-compose, burned word captions); verify 1080×1920 and ≤60 s

## 5. End to end

- [ ] 5.1 Render the sample episode live; verify final.mp4, short.mp4 and captions.srt exist, OCR finds no stray text in sampled frames, and a full human watch-through finds no off-style panel, host drift or out-of-sync scene
