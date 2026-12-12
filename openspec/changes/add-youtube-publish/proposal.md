# Proposal

## Why

The last manual step is uploading. Once a human approves the final review, the pipeline should upload the video, Short, thumbnail and captions, schedule them on the channel's posting calendar and report the link, with no browser work.

## What Changes

- A publish stage that uploads `final.mp4` and `short.mp4` through the YouTube Data API v3 as private, scheduled to the next free slot in the posting calendar.
- Sets thumbnail, captions, category, tags, language, the "altered or synthetic content" disclosure and the made-for-kids flag (no).
- Writes `publish/youtube.json` with video ids, URLs and the scheduled time, and sends a notification.
- One-time `ytp auth youtube` OAuth setup.

Out of scope: comment replies, analytics, community posts, other platforms (TikTok, Instagram).

## Capabilities

### New Capabilities
- `youtube-publishing`: uploading and scheduling approved episodes and their Shorts to the channel.

### Modified Capabilities
- None.

## Impact

- New code: `ytp/stages/publish.py`, `providers/youtube.py`, `ytp auth youtube` command, `channel/calendar.yaml`.
- Dependencies: `google-api-python-client`, `google-auth-oauthlib`.
- Secrets: OAuth client JSON and refresh token stored outside the repo (path from `YTP_YOUTUBE_TOKEN_PATH`).
