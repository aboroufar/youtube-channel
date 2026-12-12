# Tasks

## 1. Metadata

- [ ] 1.1 Implement title, description and tags generation with code checks (lengths, sources, disclosure line); verify title-length and sources scenario tests
- [ ] 1.2 Implement chapters from timings with merge rule; verify the short-scene merge test

## 2. Thumbnail

- [ ] 2.1 Build the `Thumbnail` Remotion composition (hero panel or countdown collage, host pose layer, native text, frame); verify a 1280×720 PNG under 2 MB is produced and the host-on-thumbnail OCR test passes
- [ ] 2.2 Produce variant B with a different text and background; verify both files exist

## 3. Stage and gate

- [ ] 3.1 Wire `stages/package.py` and the final-gate REVIEW.md content; verify the gate-reached scenario test

## 4. End to end

- [ ] 4.1 Package the sample episode live; verify REVIEW.md shows title, thumbnails and description, and the state is `awaiting_final_review`
