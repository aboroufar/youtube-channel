# Proposal

## Why

Version 1 animated still pictures with camera moves, before/after reveals and region effects. It works, but the characters never change expression or move, scenes have no depth, the lighting is fixed, and transitions are plain dissolves. Region "wobbles" also show doubled edges. The production standard asks for expressive character animation, cinematic lighting, continuity across scenes and varied transitions.

## What Changes

- A **Character Consistency Engine**: per-episode cast and location sheets (from Version 1), plus similarity checks against them on every picture and continuity references between consecutive cuts in the same place.
- **Expressions and body movement**: 2–4 pose or expression variants of the same panel, made as image edits, switched or blended on emotion-map cues. For example, the manager's face goes from neutral to dismayed as the doors open.
- **Depth and parallax**: each key panel is split into background, midground and foreground layers (cut out and inpainted), moving at different speeds. This replaces region wobbles and their doubled edges.
- **Dynamic lighting**: light layers in the channel palette (alarm glow, flicker, light sweep, time-of-day grade) keyed to story events.
- **Richer transitions**: match cuts, light-leak dissolves, push and whip transitions, chosen by the director.
- **Optional hero clips**: at most 2 short image-to-video clips per episode (for example Veo) for moments a still can't carry.
- **Lip sync** only when a character speaks on screen. It's designed here and switched off for narrator-led episodes.

Out of scope: 3D rigs, full-body frame-by-frame animation, live-action.

## Capabilities

### New Capabilities
- `character-animation`: consistent characters and locations, expressive pose and expression changes, layered depth, dynamic lighting and transitions for illustrated panels.

### Modified Capabilities
- None. It extends the shot types of `scene-animation` (add-animation-render) with new layer data and leaves existing behaviour unchanged.

## Impact

- New: `ytp/stages/layers.py`, per-cut `layers/` and `variants/` folders, new Remotion components (`Parallax`, `LightLayer`, `Transition`, `VariantSwitch`).
- Image cost rises by about 2–3 extra edits per key cut; hero clips are opt-in.
