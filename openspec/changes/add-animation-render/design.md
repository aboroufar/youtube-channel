# Design

## Context

Inputs: `script.json` (shot type, scene description, characters, effects, callouts and SFX for each scene) and `audio/timings.json`. Visual target is the reference channel's illustrated comic-explainer look. See proposal.md for why.

## Goals / Non-Goals

**Goals:** one consistent illustrated look with a recurring host; motion in every second; zero garbled text; deterministic, cached re-renders.

**Non-Goals:** frame-by-frame character animation, bone rigs, manual editor work.

## Decisions

**Style lock = references, not just prompts.** Prompts alone drift. Every request sends the style bible text plus 3–6 style reference images and, when needed, the host or cast sheet. The image provider must therefore accept reference images; the chosen default is Google Gemini image generation (prototyped in `demo/make_assets.py`), behind `ImageProvider` so FLUX Kontext or others can replace it. The kit is made once, in task group 1, by generating candidates and having the user pick. That choice is the channel's brand, so it is a human decision.

**Generate layers, not flat panels.** For each `illustration` scene: (1) a background plate with no characters, (2) each character or prop on a plain background, cut out with `rembg`. Remotion composes them, which gives parallax, character slide-ins and bobbing, pointing gestures (swapping between pose variants) and effects between layers. This is how the reference keeps "rotating gears, flickering flames, rising smoke" without hand animation.

**Remotion compositions per shot type.** `Illustration`, `SplitScreen`, `Diagram`, `TitleCard`, `Montage`, `AiVideo`, plus shared `Effects` (smoke, sparks, flicker, alarm-light, gear, packets, glitch, as particle or CSS loops tinted to the palette), `Callout` (native text with outline and drop shadow, the reference's readability trick) and `Camera` (pan, zoom, shake). Word timings drive everything through `useCurrentFrame()`. Alternatives: After Effects templates (needs a GUI licence and no headless pipeline); MoviePy (no layout engine).

**Text hygiene.** Prompts end with "no text, no letters, no signage". OCR (`rapidocr`) runs on each plate; any detected text box above a confidence threshold triggers regeneration. Diagram labels and all callouts are Remotion text in the channel font.

**Style score.** CLIP-style embedding similarity between the panel and the mean of the style references; the threshold is tuned on the first 50 panels. Cheap and local.

**Montage recap.** A `montage` shot reuses already generated hero panels from the episode in a collage with the host pointing. No new generation is needed.

**Python builds props, Remotion renders.** `stages/render.py` generates and caches layers (`render/cache/<prompt-hash>.png`), writes props per scene, renders scenes in parallel, then one `Episode` composition sequences clips, narration, music, SFX and overlays. ffmpeg is only used for loudness checks and the SRT.

## Risks / Trade-offs

- [Host face drifts between panels] → host sheet as reference on every request, similarity check against the sheet, and the flag shows in REVIEW.md; worst case, the host appears in fewer, reused poses.
- [Image cost: about 60–120 layers per 15-minute episode] → cache by prompt hash, reuse host poses and generic plates (data center, office, war room) across episodes from a growing `channel/library/`.
- [Render time] → per-scene props-hash cache; a fixed typo re-renders one scene.
- [Looks like a copy of the reference channel] → our own palette, our own host design and a tech-incident cast. Only the production approach is borrowed, not their characters or art.
- [Remotion licence] → free for individuals and small companies; check the terms before the channel grows past that.
