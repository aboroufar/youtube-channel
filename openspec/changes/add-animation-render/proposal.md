# Proposal

## Why

The reference channel (Vid-Core) holds viewers for 20+ minutes with one recognisable look: hand-drawn comic/editorial illustrations (ink outlines, watercolor and crosshatch shading), a recurring host avatar, white stick-figure characters with big eyes and hands, and constant 2D motion. Its weak spot is garbled text inside AI-generated art. We want that same production model for incident stories: a locked style and host, AI-generated panels, code-driven motion, and all text as clean native layers.

## What Changes

- A **visual identity kit**: a style bible (line weight, palette, shading, composition rules), a recurring **host character** reference sheet, and a stick-figure **cast** (engineer, on-call SRE, customer, executive, attacker) used in every episode.
- **Illustrated scene generation**: AI image generation with style and character reference images, so every panel looks like one show. Characters and props are generated as separate layers from backgrounds for parallax and movement.
- **Six shot types** with matching Remotion compositions: `illustration` (main format), `split_screen` (before/after, theory vs. reality), `diagram` (illustrated mechanism plus native labels), `title_card` (chapter titles), `montage` (recap collage) and `ai_video` (rare cinematic beat).
- **2D motion layer**: camera pans and zooms, parallax, character bobs and gestures, effect loops (smoke, sparks, flicker, alarm lights, rotating gears, data packets), all synced to narration words.
- **Text hygiene**: generation prompts forbid text; an OCR check rejects panels that still contain lettering; every label, title and callout is rendered as a native text layer.
- **Assembly**: scene clips, narration, music, a **sound-effects layer** (whoosh, click, alarm, typing, glitch), animated **engagement overlays** (subscribe/like/comment, chapter progress bar), captions, and a vertical Short.

Out of scope: 3D, lip-sync, hand-rigged character animation (puppet bones), manual editing in After Effects or Premiere.

## Capabilities

### New Capabilities
- `visual-identity`: the locked channel style, host character and cast, and how they are applied consistently to generated art.
- `scene-animation`: producing one animated clip per script scene from shot types, generated layers and motion effects.
- `video-assembly`: combining clips, narration, music, sound effects, overlays and captions into the final long-form and Short videos.

### Modified Capabilities
- None.

## Impact

- New code: `render/` (Remotion project, Node 20), `ytp/stages/render.py`, `providers/image_*.py` (must support reference images), `providers/video_*.py`, OCR and background-removal helpers.
- New assets: `channel/style/` (style bible, host sheet, cast sheets, palette, fonts, logo), `channel/sfx/` and `channel/music/` (licensed, each with a licence file).
- Replaces the stub `render/templates.json` from add-script-writing with the real shot-type registry.
- Dependencies: Node 20, Remotion, ffmpeg, `rembg` (background removal), `rapidocr` or Tesseract (OCR).
