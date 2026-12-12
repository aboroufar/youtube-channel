# Tasks

## 1. Consistency engine

- [ ] 1.1 Add location sheets beside cast sheets, embedding similarity checks for both, and continuity references for same-location cuts; verify the same-store scenario

## 2. Variants

- [ ] 2.1 Generate expression and pose variants by image edit with a pixel-difference region check; verify the manager-reacts fixture changes only the face region
- [ ] 2.2 Add `VariantSwitch` playback on emotion-map cues (6-frame blend); verify the switch timing

## 3. Depth and light

- [ ] 3.1 Implement segmentation cut-outs, background inpainting and the `Parallax` component; verify the parallax-pan scenario with no doubled edges in sampled frames
- [ ] 3.2 Implement `LightLayer` (glow, flicker, sweep, grade) keyed to director events; verify the alarm-light scenario

## 4. Transitions and hero clips

- [ ] 4.1 Implement `Transition` (match cut, light-leak, push, whip) chosen by the director's plan; verify each renders between two fixture cuts
- [ ] 4.2 Add optional hero clips through `VideoProvider` with a limit of 2 per episode and still fallback; verify the hero-clip-fails scenario

## 5. End to end

- [ ] 5.1 Re-render the fridge-attack episode with layers, variants, lighting and transitions; verify visual QA reports no doubled edges and a human watch finds characters consistent across all cuts
