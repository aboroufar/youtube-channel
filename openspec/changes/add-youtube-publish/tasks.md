# Tasks

## 1. Auth and provider

- [ ] 1.1 Implement `ytp auth youtube` (desktop OAuth, token saved at `YTP_YOUTUBE_TOKEN_PATH` with mode 600); verify a manual run stores the token and the repo has no token file
- [ ] 1.2 Implement `providers/youtube.py` (resumable insert, thumbnails.set, captions.insert, recent-upload search) and a fake; verify unit tests with the fake
- [ ] 1.3 Write `docs/youtube-setup.md` (Google Cloud project, OAuth client, API audit for public videos, quota); verify the steps by following them once

## 2. Publish stage

- [ ] 2.1 Implement `channel/calendar.yaml` and next-free-slot logic; verify the next-slot scenario test
- [ ] 2.2 Implement `stages/publish.py`: main upload, thumbnail and captions with non-fatal warnings, synthetic flag, Short with main-video link; verify the thumbnail-rejected and Short-link tests
- [ ] 2.3 Add pending-file idempotency and the no-duplicate check; verify the re-run and interrupted-upload tests

## 3. End to end

- [ ] 3.1 Approve the sample episode's final review and publish live as private (not scheduled public); verify both videos appear in YouTube Studio with thumbnail, captions and correct metadata, then delete them or leave them private
- [ ] 3.2 Full-pipeline run on a fresh topic from `ytp topics pick` through both gates to a scheduled upload; verify youtube.json and the notification
