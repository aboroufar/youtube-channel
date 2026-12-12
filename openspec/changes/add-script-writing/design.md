# Design

## Context

Reads FactSheet from add-incident-research (one or several incidents). Shot types and the cast list come from add-animation-render (`render/templates.json`, `channel/style/`). See proposal.md for why.

## Goals / Non-Goals

**Goals:** a consistent voice, a strong hook, the reference channel's segment rhythm, scenes that can be drawn automatically, reviewable claims.

**Non-Goals:** per-scene timing (comes from TTS), music selection.

## Decisions

**Two calls, not one.** Call 1 (`claude-opus-5-5`): write the script as structured JSON, with the style guide as a cached system prompt plus the fact sheet, shot-type registry and cast list. Call 2 (`claude-sonnet-5-5`): fact check. It gets claims and fact sheet only and returns supported, unsupported or contradicted for each claim. A separate checker catches what the writer talked itself into.

**Countdowns: one call per segment.** A 3,000-word countdown in one call loses quality at the end. For countdowns, call 1 first writes an outline (order, chapter titles, hook), then one call per segment with the outline as context, then the recap. Deep dives stay one call.

**Beat structure in the style guide.** Hook (the moment of failure, a stick figure staring at a red dashboard), context (what the system is, as an illustration), investigation (the technical root cause, always a diagram), impact (split screen: before vs. during), lesson or open question (the host to camera). This maps each beat to a shot type by default and keeps visuals varied.

**The host is the narrator on screen.** The host appears in the cold open, at every segment's lesson beat, and in the recap. The cast plays the incident's people. Real people are never drawn (see visual-identity spec).

**Scene descriptions never contain words to render.** Anything the viewer must read goes in `callouts`, which become native text. This prevents the garbled-label problem seen in the reference.

**Humor and voice are part of the style guide.** `channel/style.md` carries example lines (good: "Bzzt. Then again. And again." / bad: "On October 19, 2025, the engineer received alerts") and a gag checklist. The demo storyboard (`demo/storyboard.json`) is the reference episode.

**Narration written for TTS:** a `spoken` field with numbers and acronyms spelled the way they should be spoken (`us-east-1` → "U.S. East One"), separate from on-screen callouts.

**Variety and structure rules are checked in code** (beats present, shot-type runs, cue range, word counts). Any violation is fed back for one retry.

## Risks / Trade-offs

- [Countdown topics thin on facts for some items] → research must provide all items with sources, or the countdown drops to fewer items (minimum 5).
- [Script too generic, risking YouTube's "inauthentic content" policy] → a required investigation beat with real technical depth, an opinionated lesson beat, and the human gate.
- [Shot registry not built yet] → until add-animation-render lands, a stub `templates.json` with the 6 shot types and a stub cast list ship here.
