# Design

## Context

Version 1 has cast sheets, continuity references, before/after states and region effects (`demo/player.html`, `demo/make_assets.py`). Region effects clone a crop of the image, which leaves doubled edges. See proposal.md for why.

## Goals / Non-Goals

**Goals:** expressive, deep and consistent panels while keeping the illustrated look the user approved.

**Non-Goals:** full character rigs; frame-by-frame animation.

## Decisions

**Variants as image edits.** Expressions and poses are made by editing the same picture ("change only his face to dismayed, keep everything else identical"), which keeps composition aligned. A pixel-difference check confirms the change stayed inside the target region, and the edit is rejected otherwise. This is the before/after method from Version 1, generalised.

**Layers by segmentation and inpainting.** Characters and props are cut out (`rembg` or a segmentation model) and the background is inpainted behind them (an image edit: "remove the person, fill the background"). That gives true parallax with no doubled edges. Region-clone effects are retired wherever layers exist.

**Lighting as colour layers in Remotion.** Gradient and blend layers in the palette, driven by the director's event times. They are cheap, consistent and never need regeneration.

**Hero clips behind `VideoProvider`.** Image-to-video from the panel, so style matches. At most 2 per episode, chosen by the director for high-importance moments a still can't carry, with automatic fallback.

**Lip sync deferred by design.** Mouth-shape variants (rest, open, wide, closed) timed to phonemes from the alignment. Built only when an episode has on-screen dialogue, which the channel format rarely needs.

## Risks / Trade-offs

- [Edits drift outside the target region] → the pixel-difference check plus visual QA; fall back to the base panel.
- [Inpainting artifacts behind cut-outs] → the inpainted region sits mostly behind the foreground, and the parallax amount is capped so little of it shows.
- [Cost] → layers and variants only for cuts the director marks key, typically 4–6 per minute.
