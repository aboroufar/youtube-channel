# Design

## Context

Version 1 had a strict picture checklist, text detection and lettering scrub in `demo/make_assets.py`, but no audio judgement and no review of the finished video. See proposal.md for why.

## Goals / Non-Goals

**Goals:** catch what a viewer would notice; give concrete revision notes.

**Non-Goals:** replace the human gate; perfect scores.

## Decisions

**Audio: three independent signals.** (1) Speech-to-text versus script for wording and pronunciation. (2) Measured prosody from word timings versus the emotion map. (3) A multimodal model with audio input (Gemini) given the clip, the sentence, its emotion-map entry and a rubric from the production standard, returning JSON scores and flags. No single signal decides alone: wording comes from (1), pacing from (2), naturalness from (3).

**Mix with ffmpeg.** `ebur128` for loudness and per-window measures of voice and music stems before mixing, to compute the speech-to-music margin.

**Visual: cheap checks first.** Image embeddings for duplicates and style or character similarity, then vision-model calls only for lettering and relevance. The final video is sampled into frames, and the whole render is also sent to a video-capable model for a holistic pass with timestamps.

**Findings route to owners.** Pronunciation and naturalness go to the emotion engine and voiceover. Mix goes to assembly. Picture issues go to image generation. Effect overuse goes to the story director.

## Risks / Trade-offs

- [A model's judgement of "natural" is imperfect] → it only gates sentences it flags; a human hears the final cut at the gate.
- [Cost of video review] → one holistic pass per render, and frame checks only around effects and cut points.
