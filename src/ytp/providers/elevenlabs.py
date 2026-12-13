"""ElevenLabs voice: raw PCM plus character timings, so pauses and gain can be applied exactly."""
import base64
import os

import httpx

from ..emotion import RATE


class ElevenLabsTTS:
    def __init__(self):
        self.key = os.environ["ELEVENLABS_API_KEY"]
        self.voice = os.environ.get("ELEVENLABS_VOICE_ID", "JBFqnCBsd6RMkjVDRZzb")
        self.model = os.environ.get("ELEVENLABS_MODEL_EXPRESSIVE", "eleven_v3")

    def speak_pcm(self, text: str, speed: float = 1.0, stability: float = 0.5) -> tuple[bytes, dict]:
        # eleven_v3 takes stability 0.0/0.5/1.0 and refuses previous/next text, so each sentence carries its own direction
        r = httpx.post(f"https://api.elevenlabs.io/v1/text-to-speech/{self.voice}/with-timestamps",
                       params={"output_format": f"pcm_{RATE}"}, headers={"xi-api-key": self.key}, timeout=120,
                       json={"text": text, "model_id": self.model,
                             "voice_settings": {"stability": stability, "speed": round(speed, 2)}})
        if r.status_code != 200:
            raise RuntimeError(f"ElevenLabs {r.status_code}: {r.text[:300]}")
        d = r.json()
        return base64.b64decode(d["audio_base64"]), d["alignment"]
