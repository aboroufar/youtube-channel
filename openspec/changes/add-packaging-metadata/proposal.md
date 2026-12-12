# Proposal

## Why

Title and thumbnail decide whether anyone clicks. Description, tags and chapters decide whether anyone finds the video. These have to be produced automatically and consistently, and checked at the final review together with the video.

## What Changes

- A package stage that writes `package/metadata.json` (3 title options plus a chosen one, description with sources and chapters, tags, category, Shorts title and description) and `package/thumbnail.png` (1280×720).
- Thumbnails in the channel's illustrated style: the recurring host reacting (shocked or pointing) beside the incident's hero panel, plus 2–4 words of bold native text and the brand frame. 2 variants for later A/B tests. Countdown thumbnails show 3–4 mini panels from the episode, like the reference channel's collage frames.
- Chapters taken from scene timings, checked against YouTube's chapter rules.
- Triggers the final review gate.

Out of scope: running A/B tests on YouTube, analytics-driven retitling (later change).

## Capabilities

### New Capabilities
- `video-packaging`: producing title, thumbnail, description, chapters and tags for an episode and its Short.

### Modified Capabilities
- None.

## Impact

- New code: `ytp/stages/package.py`, a `Thumbnail` composition in `render/` (reuses Remotion `still` rendering).
- Reads script, timings and fact sheet; writes `package/`, the contract the publish stage reads.
