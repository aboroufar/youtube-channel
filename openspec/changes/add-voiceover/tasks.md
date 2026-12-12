# Tasks

## 1. TTS provider

- [ ] 1.1 Implement `providers/tts_elevenlabs.py` (with-timestamps, previous-text context, retry) and a fake TTS that returns a silent clip with synthetic word times; verify unit tests with the fake and one manual live call
- [ ] 1.2 Add `channel/pronunciations.yaml` and apply it to spoken text; verify the test that `us-east-1` becomes the spoken form

## 2. Voiceover stage

- [ ] 2.1 Implement `stages/voiceover.py` with per-scene caching, concat with gaps, `timings.json`; verify the timings and re-voice scenario tests
- [ ] 2.2 Add ffmpeg loudnorm two-pass and the short.mp3 output; verify loudness is -14 ±1 LUFS by `ffmpeg -af ebur128` in a test
- [ ] 2.3 Document voice choice and env vars in `docs/providers.md`; verify `.env.example` lists `ELEVENLABS_API_KEY` and `YTP_VOICE_ID`

## 3. End to end

- [ ] 3.1 Approve the sample script and run voiceover live; verify by listening to the first 60 s and that timings.json scene ends match the audio duration
