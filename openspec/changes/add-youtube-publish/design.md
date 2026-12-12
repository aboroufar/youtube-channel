# Design

## Context

Reads `render/` and `package/`. Runs after the final gate. See proposal.md for why.

## Goals / Non-Goals

**Goals:** safe, idempotent, scheduled uploads.

**Non-Goals:** multi-channel support, analytics.

## Decisions

**YouTube Data API v3 with resumable upload** (`videos.insert`, `thumbnails.set`, `captions.insert`) via `google-api-python-client`. Desktop-app OAuth flow run once with `ytp auth youtube`. The refresh token is stored at `YTP_YOUTUBE_TOKEN_PATH` (default `~/.config/ytp/youtube_token.json`, mode 600), never in the repo.

**Upload private plus `publishAt`.** YouTube publishes on schedule, so the machine doesn't need to be on at publish time.

**Synthetic content flag.** Set `status.containsSyntheticMedia: true`. Confirm the field name against the current API reference at implementation time; if unsupported, add it to the review checklist as a manual toggle.

**Idempotency.** Before calling insert, write `publish/pending.json` with the upload start time. If it exists without a video id, search the channel's recent uploads for the exact title before re-uploading.

**Quota.** `videos.insert` is the expensive call (check current unit cost; the default daily quota allows only a few uploads). With 2 uploads per episode, cap at 2 episodes per day; extra episodes wait.

## Risks / Trade-offs

- [Unverified API project: uploads forced private] → a Google API audit is needed for public scheduling. Document it in docs; until approved, uploads stay private and the user flips them to public by hand.
- [Mass-produced content policy] → human gates, original analysis in scripts, and disclosure; low cadence (2/week) in the default calendar.
- [Token expiry or revocation] → the stage fails with "run ytp auth youtube" and notifies.
