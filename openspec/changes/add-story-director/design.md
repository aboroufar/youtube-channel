# Design

## Context

In Version 1 the treatment data was authored by hand in `storyboard.json`. The player and render stage already support cuts, reveal, glow, flicker, bob, shake, punch, focus, bars, flash, counters, silence and sound cues. See proposal.md for why.

## Goals / Non-Goals

**Goals:** deliberate, budgeted emphasis; editing rhythm from story intensity; explainable decisions.

**Non-Goals:** learning from audience data (add-retention-optimizer), generating the pictures themselves.

## Decisions

**Two steps: judge, then treat.** Step 1 (LLM) scores importance and labels turning points; it does not see the toolbox, so it can't be biased toward effects. Step 2 (LLM plus rules) assigns treatments from the toolbox under the budget. Code enforces the budget and keeps the top-scoring treatments. Separating them avoids the Version 1 failure of putting an effect on everything.

**Inputs:** script, emotion map (energy per sentence), fact sheet (so counters use only sourced numbers), cast and location list, and the production standard.

**Shot plan rules in code:** cut frequency from energy, an 8-second hold cap, and shot-size variety (no 3 cuts of the same size in a row). The LLM proposes image descriptions per cut, and the visual stage generates them.

**Output is plain storyboard JSON.** The renderer and player need no new concepts, and a human can edit the result.

## Risks / Trade-offs

- [The director plays it too safe] → every sentence of 0.7 or more must get a treatment; the retention optimizer flags flat stretches.
- [Repetitive treatment choices across episodes] → per-channel usage stats; treatments used in more than 60% of recent highlights lose priority.
