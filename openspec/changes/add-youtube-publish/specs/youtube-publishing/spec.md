# Spec Delta

## Purpose

Uploads and schedules approved episodes and their Shorts to the YouTube channel, so publishing needs no manual browser work after the final review.

## ADDED Requirements

### Requirement: Publish only after final approval
The publish stage SHALL run only when the final review gate is approved.

#### Scenario: Not approved
- **WHEN** the episode is `awaiting_final_review`
- **THEN** nothing is uploaded

### Requirement: Scheduled private upload
The stage SHALL upload final.mp4 as private with a scheduled publish time equal to the next free slot in `channel/calendar.yaml`, with the chosen title, description, tags, category "Science & Technology", language English and not made for kids.

#### Scenario: Next slot
- **WHEN** the calendar says Tue and Fri 15:00 UTC and Tuesday is taken
- **THEN** the video is scheduled for Friday 15:00 UTC

### Requirement: Thumbnail, captions and disclosure
After upload the stage SHALL set the thumbnail, upload captions.srt as English captions, and mark the video as containing altered or synthetic content.

#### Scenario: Thumbnail rejected
- **WHEN** YouTube refuses the thumbnail (e.g. account not verified)
- **THEN** the upload still succeeds, and the warning is in the notification and youtube.json

### Requirement: Short upload
The stage SHALL upload short.mp4 with the Shorts title and description, scheduled one day after the main video, and its description SHALL link to the main video.

#### Scenario: Short links main video
- **WHEN** both uploads succeed
- **THEN** the Short's description contains the main video URL

### Requirement: No duplicate uploads
If `publish/youtube.json` already has a video id, the stage SHALL NOT upload again. An interrupted upload SHALL resume or restart without creating a second video.

#### Scenario: Re-run after success
- **WHEN** `ytp run` is called on a published episode
- **THEN** no API upload call is made

### Requirement: Record and notify
On success the stage SHALL write `publish/youtube.json` (ids, URLs, scheduled times, warnings), set the episode state to `published` and send a notification with the URLs.

#### Scenario: Success
- **WHEN** both uploads finish
- **THEN** youtube.json has two video ids and the state is `published`
