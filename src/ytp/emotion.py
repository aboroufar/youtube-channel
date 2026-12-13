"""Emotion engine: per-sentence voice-acting directions, narration performed from them, and a measured check.

Flow: write_map (LLM) -> validate -> perform (TTS per sentence, real silences, gain) -> measure -> re-voice misses.
"""
import array
import io
import json
import math
import re
import wave
from pathlib import Path
from typing import Literal

from pydantic import Field, ValidationError

from .schemas import Model

# subtle delivery only: the production standard bans exaggerated performance (no shouting, laughing, crying)
WHITELIST = {"quietly", "softly", "serious", "thoughtful", "curious", "dry", "tense", "urgent",
             "slowly", "deliberately", "warmly", "sighs", "inhales", "exhales"}
PACE_SPEED = {"slow": 0.9, "natural": 1.0, "brisk": 1.08}
RATE = 24000  # PCM sample rate requested from the TTS provider
TOLERANCE = 0.15
GAP_TOLERANCE = 0.1


class Direction(Model):
    beat: str
    text: str
    emotion: str
    energy: float = Field(ge=0, le=1)
    pace: Literal["slow", "natural", "brisk"]
    wpm: int = Field(ge=130, le=220)  # speaking rate while talking, pauses excluded
    pitch: Literal["lower", "neutral", "higher"] = "neutral"
    volume_db: float = Field(0, ge=-4, le=4)
    breath: bool = False
    pause_before_ms: int = Field(0, ge=0, le=2500)
    pause_after_ms: int = Field(0, ge=0, le=2500)
    emphasis: list[str] = []
    tags: list[str] = []
    turning_point: bool = False
    note: str = ""


class Pitch(Model):
    level: Literal["low", "slightly_low", "neutral", "slightly_high", "high"] = "neutral"
    variation: Literal["flat", "subtle", "expressive"] = "subtle"


class Pause(Model):
    after: str  # a word of the beat's narration; pauses apply in order of appearance
    duration_ms: int = Field(ge=0, le=2500)


class BeatDirection(Model):
    """The director's instruction for a whole story section; mandatory for every beat when voice acting is on."""
    emotion: str
    intensity: int = Field(ge=1, le=5)
    speed: float = Field(ge=0.7, le=1.2)
    pitch: Pitch = Pitch()
    delivery: str
    pauses: list[Pause] = []
    performance_notes: str = ""


class EmotionMap(Model):
    beats: dict[str, BeatDirection] = {}
    sentences: list[Direction]


def split_sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'])", text.strip()) if s]


def norm(w: str) -> str:
    return re.sub(r"[^a-z0-9-]", "", w.lower())


def validate_beat(beat: str, bd: BeatDirection, narration: str) -> list[str]:
    """Pause words must appear in the narration, in the order given."""
    words, i, errs = [norm(w) for w in narration.split()], 0, []
    for p in bd.pauses:
        try:
            i = words.index(norm(p.after), i) + 1
        except ValueError:
            errs.append(f"{beat}: pause after '{p.after}' does not match a later word of the narration")
    return errs


def validate(emap: EmotionMap, beats: dict[str, str]) -> list[str]:
    """Coverage, arc and direction rules; returns human-readable errors (empty means valid)."""
    errs = []
    for b, text in beats.items():
        if b not in emap.beats:
            errs.append(f"beat {b} has no voice_direction (mandatory when voice acting is on)")
        else:
            errs += validate_beat(b, emap.beats[b], text)
    want = [(b, s) for b, text in beats.items() for s in split_sentences(text)]
    got = [(d.beat, d.text.strip()) for d in emap.sentences]
    if got != want:
        errs.append(f"map must have exactly one entry per sentence, in order; expected {len(want)} sentences: "
                    + json.dumps([s for _, s in want]))
    ds = emap.sentences
    for prev, d in zip(ds, ds[1:]):
        if abs(d.energy - prev.energy) > 0.4 and not d.turning_point:
            errs.append(f"energy jumps {prev.energy}->{d.energy} at '{d.text[:40]}' without a turning point")
    high = [d for d in ds if d.energy > 0.8]
    if len(high) > max(1, int(0.2 * len(ds))):  # one peak is always allowed, otherwise at most 20%
        errs.append(f"{len(high)} of {len(ds)} sentences above energy 0.8 (max 20%, at least one allowed): overacting")
    for d in ds:
        bad = [t for t in d.tags if t not in WHITELIST]
        if bad:
            errs.append(f"tags {bad} not allowed at '{d.text[:40]}'; use only {sorted(WHITELIST)}")
        words = {norm(w) for w in d.text.split()}
        missing = [e for e in d.emphasis if not all(norm(w) in words for w in e.split())]
        if missing:
            errs.append(f"emphasis {missing} not in '{d.text[:40]}'")
    return errs


PROMPT = """You are the voice director of a documentary YouTube channel. Write voice-acting directions for EVERY sentence of
the narration below, as a professional director would for a human narrator. Follow the production standard: natural,
conversational, emotionally expressive, never exaggerated, never a newsreader. Shape one clear arc across the episode.

First, for EACH BEAT give a voice_direction: emotion (e.g. "mysterious curiosity"), intensity (1-5), speed (0.7-1.2,
1.0 = natural), pitch {{level: low|slightly_low|neutral|slightly_high|high, variation: flat|subtle|expressive}}, delivery
(one line, e.g. "restrained investigative documentary narration"), pauses (list of {{after: a word from the beat, duration_ms}}
for dramatic or breathing pauses INSIDE the beat, in order), performance_notes (how to perform it, as to a human actor).
{fixed}
Then, for each sentence give: beat (the beat id), text (the sentence exactly as given), emotion (a short performance note like
"quiet, mysterious"), energy (0-1), pace (slow|natural|brisk) and wpm (target speaking rate in words per minute WHILE TALKING, pauses excluded:
slow 140-160, natural 160-185, brisk 185-210; slowness for drama comes from pauses, not from dragging words),
pitch (lower|neutral|higher), volume_db (-4..4, relative), breath (true only before a big moment), pause_before_ms and
pause_after_ms (real silences; use them for suspense, max 1500 except before the single biggest reveal), emphasis (1-2 words
from the sentence that carry the meaning), tags (0-2 delivery tags from: {whitelist}), turning_point (true for the hook, the
reveal, the impact), note (one line on WHY, for the human reviewer).

Rules: adjacent sentences may differ in energy by at most 0.4 unless the later one is a turning point; at most 20% of
sentences above energy 0.8 (one peak is always allowed); tags only from the list.
{extra}
Reply as JSON: {{"beats": {{"<beat id>": {{...voice_direction...}}}}, "sentences": [...]}}

PRODUCTION STANDARD:
{standard}

NARRATION (beat id: text):
{narration}
"""


def write_map(beats: dict[str, str], llm, standard: str = "", note: str | None = None,
              given: dict[str, dict] | None = None) -> EmotionMap:
    """Ask the LLM for the map; one retry with the validation errors fed back.
    `given` beat directions (written or edited by a human) are kept as they are."""
    given = given or {}
    fixed = ("Keep these beat voice_directions EXACTLY as given and make the sentences consistent with them:\n"
             + json.dumps(given, indent=1)) if given else ""
    sentences = [{"beat": b, "text": s} for b, t in beats.items() for s in split_sentences(t)]
    extra = f"Reviewer note to respect: {note}" if note else ""
    errs: list[str] = []
    for _ in range(2):
        prompt = PROMPT.format(whitelist=", ".join(sorted(WHITELIST)), extra=extra, standard=standard, fixed=fixed,
                               narration="\n".join(f"{s['beat']}: {s['text']}" for s in sentences))
        if errs:
            prompt += "\nYOUR PREVIOUS ANSWER WAS INVALID. Fix these problems:\n- " + "\n- ".join(errs)
        answer = llm.complete(prompt, schema={"type": "object"})  # provider errors propagate; they are not bad answers
        try:
            if isinstance(answer, dict) and given:
                answer = {**answer, "beats": {**answer.get("beats", {}), **given}}
            emap = EmotionMap.model_validate(answer)
        except ValidationError as e:  # wrong shape or out-of-range values count as an invalid answer
            errs = [f"answer did not match the schema: {e}"]
            continue
        errs = validate(emap, beats)
        if not errs:
            return emap
    raise ValueError("emotion map still invalid after retry: " + "; ".join(errs))


# ---------- pronunciation ----------

def load_pronunciations(path: Path) -> dict[str, str]:
    """`written: spoken` per line (a flat YAML mapping)."""
    out = {}
    if path.exists():
        for line in path.read_text().splitlines():
            line = line.split("#", 1)[0].strip()
            if ":" in line:
                k, v = line.split(":", 1)
                out[k.strip().strip('"\'')] = v.strip().strip('"\'')
    return out


def spoken_words(text: str, pron: dict[str, str]) -> tuple[list[str], list[int]]:
    """Written words -> spoken words, plus how many spoken words each written word became (for captions)."""
    written = text.split()
    spoken, counts, i = [], [], 0
    keys = sorted(pron, key=lambda k: -len(k.split()))
    while i < len(written):
        for k in keys:
            n = len(k.split())
            chunk = " ".join(written[i:i + n])
            core = chunk.rstrip(".,!?;:")
            if core == k:
                rep = (pron[k] + chunk[len(core):]).split()
                spoken += rep
                counts.append((len(rep), n))
                i += n
                break
        else:
            spoken.append(written[i])
            counts.append((1, 1))
            i += 1
    return spoken, counts


def to_written(words: list[list], text: str, counts) -> list[list]:
    """Merge spoken-word timings back onto the written words shown in captions."""
    written, out, j, w = text.split(), [], 0, 0
    for k, n in counts:
        part = words[j:j + k]
        if part:
            out.append([" ".join(written[w:w + n]), part[0][1], part[-1][2]])
        j, w = j + k, w + n
    return out


# ---------- audio helpers (16-bit mono PCM) ----------

def samples(pcm: bytes) -> array.array:
    a = array.array("h")
    a.frombytes(pcm)
    return a


def gain(a: array.array, db: float) -> array.array:
    f = 10 ** (db / 20)
    return array.array("h", (max(-32768, min(32767, int(x * f))) for x in a))


def fade(a: array.array, ms: int = 15) -> array.array:
    """Short fade in and out so trimmed clips join without clicks."""
    n = min(len(a) // 2, int(RATE * ms / 1000))
    a = array.array("h", a)
    for i in range(n):
        f = i / n
        a[i] = int(a[i] * f)
        a[-1 - i] = int(a[-1 - i] * f)
    return a


def normalize(beats: dict, target_db: float = -20.0) -> None:
    """One gain for the whole episode so its overall level hits the target (relative sentence volumes are kept)."""
    allv = array.array("h")
    for b in beats.values():
        allv += b["audio"]
    peak = max((abs(x) for x in allv), default=0)
    if not peak:
        return
    g = target_db - rms_db(allv)
    g = min(g, 20 * math.log10(32000 / peak))  # never clip
    for b in beats.values():
        b["audio"] = gain(b["audio"], g)


def rms_db(a: array.array) -> float:
    if not a:
        return -120.0
    return 20 * math.log10(max(1e-9, math.sqrt(sum(x * x for x in a) / len(a)) / 32768))


def silence(ms: int) -> array.array:
    return array.array("h", bytes(2 * int(RATE * ms / 1000)))


def wav_bytes(a: array.array) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(a.tobytes())
    return buf.getvalue()


def fold_words(al: dict) -> list[list]:
    out, cur, start, end = [], "", None, 0.0
    for ch, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch.isspace():
            if cur:
                out.append([cur, start, end])
            cur, start = "", None
        else:
            cur, start, end = cur + ch, (s if start is None else start), e
    if cur:
        out.append([cur, start, end])
    # drop [tag] words, including multi-word tags
    res, inside = [], False
    for w in out:
        if w[0].startswith("["):
            inside = True
        if not inside:
            res.append(w)
        if "]" in w[0]:
            inside = False
    return res


# ---------- performance ----------

PITCH_TAG = {"low": "low voice", "slightly_low": "lower voice", "slightly_high": "brighter", "high": "bright, raised voice"}


def direction_text(d: Direction, spoken: list[str], bd: BeatDirection | None = None) -> str:
    tags = (["inhales"] if d.breath else []) + d.tags
    level = {"lower": "slightly_low", "higher": "slightly_high"}.get(d.pitch) or (bd.pitch.level if bd else "neutral")
    if level in PITCH_TAG:
        tags.append(PITCH_TAG[level])
    emph = {norm(w) for e in d.emphasis for w in e.split()}
    # the expressive model stresses capitalised words
    words = [w.upper() if norm(w) in emph else w for w in spoken]
    return "".join(f"[{t}] " for t in tags) + " ".join(words)


def speak(d: Direction, tts, pron, speed: float, bd: BeatDirection | None = None):
    """One sentence -> (trimmed samples, word timings relative to the trimmed clip)."""
    spoken, counts = spoken_words(d.text, pron)
    lively = d.energy >= 0.75 or (bd is not None and bd.intensity >= 4 and bd.pitch.variation == "expressive")
    pcm, al = tts.speak_pcm(direction_text(d, spoken, bd), speed=speed, stability=0.0 if lively else 0.5)
    words = to_written(fold_words(al), d.text, counts)
    a = samples(pcm)
    if not words:
        return a, []
    t0, t1 = max(0.0, words[0][1] - 0.03), words[-1][2] + 0.12  # cut the provider's own lead-in/out so pauses are exact
    a = a[int(t0 * RATE):int(t1 * RATE)]
    return a, [[w, round(s - t0, 3), round(e - t0, 3)] for w, s, e in words]


def measure(words: list[list]) -> float:
    if len(words) < 2:
        return 0.0
    span = words[-1][2] - words[0][1]
    return len(words) / span * 60 if span > 0 else 0.0


def perform(emap: EmotionMap, tts, pron: dict[str, str] | None = None, max_revoice: int = 2) -> dict:
    """Voice every sentence from its direction, re-voicing pace misses; returns per-beat audio, words and a report."""
    pron = pron or {}
    beats: dict[str, dict] = {}
    for i, d in enumerate(emap.sentences):
        bd = emap.beats.get(d.beat)
        # the beat sets the base tempo; the sentence's pace nudges it
        speed = (bd.speed * PACE_SPEED[d.pace] if bd else PACE_SPEED[d.pace])
        speed, tries = max(0.7, min(1.2, speed)), 0
        while True:
            clip, words = speak(d, tts, pron, speed, bd)
            wpm = measure(words)
            off = (wpm - d.wpm) / d.wpm if wpm else 0
            if abs(off) <= TOLERANCE or tries >= max_revoice:
                break
            tries += 1
            speed = max(0.7, min(1.2, speed * (1 - off * 0.8)))  # too fast -> slow down, too slow -> speed up
            # speed alone barely moves this voice (about 8% across its range), so the direction changes too
            d = d.model_copy(update={"tags": ([t for t in d.tags if t != "slowly"] + (["slowly"] if off > 0 else []))[-2:]})
        clip = fade(gain(clip, d.volume_db))
        b = beats.setdefault(d.beat, {"audio": array.array("h"), "words": [], "report": []})
        prev = emap.sentences[i - 1] if i and emap.sentences[i - 1].beat == d.beat else None
        gap_ms = d.pause_before_ms + (prev.pause_after_ms if prev else 0)
        b["audio"] += silence(gap_ms)
        off_s = len(b["audio"]) / RATE
        b["words"] += [[w, round(s + off_s, 3), round(e + off_s, 3)] for w, s, e in words]
        b["audio"] += clip
        b["report"].append({"text": d.text, "target_wpm": d.wpm, "measured_wpm": round(wpm), "gap_ms": gap_ms,
                            "revoiced": tries, "rms_db": round(rms_db(clip), 1),
                            "ok": abs(off) <= TOLERANCE, "speed": round(speed, 3)})
    for beat, bd in emap.beats.items():
        if beat in beats:
            beats[beat]["pauses"] = apply_pauses(beats[beat], bd.pauses)
    return beats


def apply_pauses(b: dict, pauses: list[Pause]) -> list[dict]:
    """Make the gap after each named word last `duration_ms` by inserting silence mid-gap; later words shift."""
    done, i = [], 0
    for p in pauses:
        words = b["words"]
        j = next((k for k in range(i, len(words)) if norm(words[k][0]) == norm(p.after)), None)
        if j is None:
            done.append({"after": p.after, "applied_ms": 0, "error": "word not found"})
            continue
        end = words[j][2]
        nxt = words[j + 1][1] if j + 1 < len(words) else end
        add = max(0.0, p.duration_ms / 1000 - (nxt - end))
        at = int((end + (nxt - end) / 2) * RATE)
        b["audio"] = b["audio"][:at] + silence(int(add * 1000)) + b["audio"][at:]
        for w in words[j + 1:]:
            w[1], w[2] = round(w[1] + add, 3), round(w[2] + add, 3)
        done.append({"after": p.after, "gap_ms": round((nxt - end + add) * 1000), "inserted_ms": round(add * 1000)})
        i = j + 1
    return done


def measured_gap_before(words: list[list], word: str) -> float | None:
    """Seconds of silence before the first occurrence of `word` (for checks and tests)."""
    for i, w in enumerate(words):
        if norm(w[0]) == norm(word):
            return w[1] - (words[i - 1][2] if i else 0.0)  # first word of a beat: silence from the beat start
    return None
