#!/usr/bin/env python3
"""Generate an episode's assets from <episode>/storyboard.json: Gemini images, edits and object boxes, ElevenLabs narration.

Usage (from anywhere):
  python3 demo/make_assets.py demo/crowdstrike-2024              # images + voice, skips files that already exist
  python3 demo/make_assets.py demo/crowdstrike-2024 --only voice
  python3 demo/make_assets.py demo/crowdstrike-2024 --force      # regenerate everything
  python3 demo/make_assets.py demo/crowdstrike-2024 --selftest

Keys are read from <project>/.env or the environment:
  GEMINI_API_KEY, ELEVENLABS_API_KEY
Optional: GEMINI_IMAGE_MODEL, ELEVENLABS_VOICE_ID, ELEVENLABS_MODEL
"""
import base64, json, os, re, shutil, subprocess, sys, urllib.request, urllib.error
from pathlib import Path

HERE = Path(__file__).resolve().parent
EP = ASSETS = MANIFEST = None  # set from the episode argument in main()


def load_env():
    env = HERE.parent / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            m = re.match(r"\s*([A-Z0-9_]+)\s*=\s*(.*)\s*$", line)
            if m and m[1] not in os.environ:
                os.environ[m[1]] = m[2].strip().strip('"').strip("'")


def post(url, body, headers, fatal=True):
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        # error bodies from these APIs never echo the key
        msg = f"HTTP {e.code} from {url.split('?')[0]}: {e.read().decode(errors='replace')[:600]}"
        if fatal:
            sys.exit(msg)
        print("  " + msg)
        return None


TAG = re.compile(r"\s*\[[^\]]*\]\s*")


def untag(text):
    """Delivery tags like [whispers] steer the voice but are never shown or spoken."""
    return re.sub(r"\s+", " ", TAG.sub(" ", text)).strip()


def drop_tag_words(words):
    out, inside = [], False
    for w in words:
        if w[0].startswith("["):
            inside = True
        if not inside:
            out.append(w)
        if "]" in w[0]:
            inside = False
    return out


def norm(w):
    return re.sub(r"[^a-z0-9-]", "", w.lower())


def words_from_alignment(al):
    """Fold ElevenLabs character timings into [word, start, end] triples."""
    out, cur, start, end = [], "", None, 0.0
    for ch, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch.isspace():
            if cur:
                out.append([cur, round(start, 3), round(end, 3)])
            cur, start = "", None
        else:
            cur += ch
            start = s if start is None else start
            end = e
    if cur:
        out.append([cur, round(start, 3), round(end, 3)])
    return out


def gemini_image(prompt, refs, out_stem):
    model = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
    parts = [{"text": prompt}] + [
        {"inline_data": {"mime_type": "image/png" if p.suffix == ".png" else "image/jpeg", "data": base64.b64encode(p.read_bytes()).decode()}}
        for p in refs
    ]
    res = post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        {"contents": [{"parts": parts}], "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "16:9"}}},
        {"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
    )
    for part in res.get("candidates", [{}])[0].get("content", {}).get("parts", []):
        data = part.get("inlineData") or part.get("inline_data")
        if data:
            ext = ".jpg" if "jpeg" in data.get("mimeType", data.get("mime_type", "")) else ".png"
            path = out_stem.with_suffix(ext)
            path.write_bytes(base64.b64decode(data["data"]))
            return path
    sys.exit(f"Gemini returned no image for {out_stem.name}: {json.dumps(res)[:600]}")


def existing(stem):
    return next((p for p in (stem.with_suffix(".png"), stem.with_suffix(".jpg")) if p.exists()), None)


def to_jpg(path):
    """Shrink a generated PNG for the web (macOS sips); keeps the PNG if sips is missing."""
    if path.suffix != ".png" or not shutil.which("sips"):
        return path
    jpg = path.with_suffix(".jpg")
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "82", str(path), "--out", str(jpg)], check=True, capture_output=True)
    path.unlink()
    return jpg


def vision(path, text):
    """Ask a Gemini vision model about one image; returns parsed JSON or None."""
    model = os.environ.get("GEMINI_CHECK_MODEL", "gemini-2.5-flash")
    res = post(
        f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
        {"contents": [{"parts": [
            {"inline_data": {"mime_type": "image/jpeg" if path.suffix == ".jpg" else "image/png", "data": base64.b64encode(path.read_bytes()).decode()}},
            {"text": text}]}], "generationConfig": {"responseMimeType": "application/json"}},
        {"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
    )
    try:
        return json.loads(res["candidates"][0]["content"]["parts"][0]["text"])
    except (KeyError, IndexError, ValueError):
        return None


def check_image(path, must):
    """Which checklist items are missing from the picture."""
    got = vision(path, "Strictly check this illustration against the checklist. An item counts only if it is clearly visible and matches its description exactly: a wrong color, wrong state (open vs closed, lying vs sitting), wrong count or wrong object counts as missing. "
                 'Also add "readable text or letters in the image" if any lettering appears. Reply as JSON {"missing": [items]}.\nChecklist:\n- ' + "\n- ".join(must))
    return got.get("missing", []) if isinstance(got, dict) else ["(check failed to parse)"]


def boxes_from_detection(items, keys):
    """Gemini box_2d is [ymin, xmin, ymax, xmax] in 0-1000; the player wants [x, y, w, h] in percent."""
    out = {k: [] for k in keys}
    for it in items or []:
        if isinstance(it, dict) and it.get("label") in out and len(it.get("box_2d") or []) == 4:
            y0, x0, y1, x1 = it["box_2d"]
            out[it["label"]].append([round(x0 / 10, 2), round(y0 / 10, 2), round((x1 - x0) / 10, 2), round((y1 - y0) / 10, 2)])
    return out


def locate(path, boxes):
    """Find the regions the player animates (screens, characters, props)."""
    got = vision(path, "Detect these things in the illustration. Return a JSON array of objects "
                       '{"label": <one of the keys below>, "box_2d": [ymin, xmin, ymax, xmax]} with coordinates normalized to 0-1000. '
                       "Return one object per instance; for plural descriptions return every instance (at most 12).\n"
                       + "\n".join(f"{k}: {v}" for k, v in boxes.items()))
    return boxes_from_detection(got, boxes)


SHEET_STYLE = "Character and prop reference sheet. Same art style: hand-drawn comic editorial illustration, bold black ink outlines, loose watercolor wash, crosshatch shading, warm paper texture. Absolutely no text, labels, letters or numbers."


def cuts(sb):
    """Every picture to draw: the cuts inside each narration beat (a beat without cuts is its own picture), plus the thumbnail."""
    out = [c for s in sb["shots"] for c in (s.get("cuts") or [s])]
    if sb.get("thumbnail"):
        out.append({"id": "thumb", "camera": [1, 1, "50% 50%"], **sb["thumbnail"]})
    return out


def post_bytes(url, body, headers):
    """For endpoints that answer with audio; returns None (after saying why) if refused."""
    req = urllib.request.Request(url, json.dumps(body).encode(), {"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        print(f"  HTTP {e.code} from {url.split('?')[0]}: {e.read().decode(errors='replace')[:300]}")
        return None


def make_audio(sb, force, manifest):
    """Music bed and sound effects from ElevenLabs; anything refused is skipped and the player falls back."""
    key = {"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}
    au = manifest.setdefault("_audio", {"sfx": {}})
    if sb.get("music"):
        mp3 = ASSETS / "music.mp3"
        if force or not mp3.exists():
            total = sum(manifest.get(s["id"], {}).get("dur", 8) + 0.35 for s in sb["shots"]) + 2
            print(f"music: {round(total)} s")
            data = post_bytes("https://api.elevenlabs.io/v1/music", {"prompt": sb["music"], "music_length_ms": int(total * 1000)}, key)
            au.pop("music_loop", None)
            if not data:
                # shortcut: the Music API needs a paid plan; a looped ambient bed from the sound model stands in until then
                print("music: falling back to a looped ambient bed")
                data = post_bytes("https://api.elevenlabs.io/v1/sound-generation", {
                    "text": "Seamless looping cinematic underscore: sparse low piano notes over a dark ambient synth pad and a soft low pulse, tense and quiet, no vocals, no drums",
                    "duration_seconds": 22, "prompt_influence": 0.5}, key)
                if data:
                    au["music_loop"] = True
            if data:
                mp3.write_bytes(data)
        if mp3.exists():
            au["music"] = mp3.name
    for name, (prompt, secs) in sb.get("sfx", {}).items():
        mp3 = ASSETS / f"sfx_{name}.mp3"
        if force or not mp3.exists():
            print(f"sfx: {name}")
            data = post_bytes("https://api.elevenlabs.io/v1/sound-generation", {"text": prompt, "duration_seconds": secs, "prompt_influence": 0.6}, key)
            if data:
                mp3.write_bytes(data)
        if mp3.exists():
            au["sfx"][name] = mp3.name
    MANIFEST.write_text(json.dumps(manifest, indent=1))


def make_images(sb, force, manifest):
    refs = {}
    for key, desc in sb["cast"].items():
        stem = ASSETS / ("host" if key == "host" else f"cast_{key}")
        if force or not existing(stem):
            print(f"image: cast sheet {key}")
            # later sheets see the host sheet so the whole cast shares one look
            gemini_image(desc + " " + SHEET_STYLE, [refs["host"]] if "host" in refs else [], stem)
        refs[key] = existing(stem)
    report = {}
    for s in cuts(sb):
        stem = ASSETS / s["id"]
        if existing(stem) and not force:
            make_extras(s, force, manifest)
            continue
        manifest.get(s["id"], {}).pop("boxes", None)  # a new picture needs new boxes and states
        for st in s.get("states", []):
            for old in (ASSETS / f"{s['id']}{st['key']}").with_suffix(".png"), (ASSETS / f"{s['id']}{st['key']}").with_suffix(".jpg"):
                old.unlink(missing_ok=True)
        names = [k for k in s["cast"] if k in refs]
        imgs = [refs[k] for k in names]
        prompt = s["image"] + " " + sb["style"]
        if names:
            prompt += " Recurring characters and props must match the reference images exactly (same shapes, colors, clothes, hats, props): " + "; ".join(
                f"reference {i + 1} is the {k}" for i, k in enumerate(names)) + "."
        if s.get("continuity"):
            imgs.append(existing(ASSETS / s["continuity"]))
            prompt += f" The last reference image is the previous shot: keep the same room, furniture, colors and camera angle."
        prompt += " The picture MUST clearly show: " + "; ".join(s["must"]) + "."
        missing = []
        for attempt in (1, 2):
            print(f"image: {s['id']} (attempt {attempt})")
            for old in (stem.with_suffix(".png"), stem.with_suffix(".jpg")):
                old.unlink(missing_ok=True)
            path = to_jpg(gemini_image(prompt + (f" A previous attempt was missing: {'; '.join(missing)}. Fix that." if missing else ""), imgs, stem))
            missing = check_image(path, s["must"])
            if not missing:
                break
        if any("text" in x for x in missing):
            missing = scrub_text(stem, s["must"])
        report[s["id"]] = missing
        print(f"  check: {'all items present' if not missing else 'still missing: ' + '; '.join(missing)}")
        make_extras(s, force, manifest)
    return report


def scrub_text(stem, must):
    """Generators keep sneaking lettering in; erasing it from the finished picture works better than re-prompting."""
    print(f"image: {stem.name} (erasing lettering)")
    src = existing(stem)
    tmp = stem.with_name(stem.name + "_clean")
    out = to_jpg(gemini_image("Edit this exact image: remove every letter, word and number (on signs, labels, scales, mats, boxes, screens), "
                              "leaving those surfaces blank or with plain tick marks only. Keep everything else identical: composition, characters, colors, style.", [src], tmp))
    src.unlink()
    final = out.rename(stem.with_suffix(out.suffix))
    return check_image(final, must)


def make_extras(s, force, manifest):
    """Second states (edited copies of the same picture) and the boxes the player animates."""
    base, m = existing(ASSETS / s["id"]), manifest.setdefault(s["id"], {})
    for st in s.get("states", []):
        stem = ASSETS / f"{s['id']}{st['key']}"
        if force or not existing(stem):
            print(f"image: {s['id']} state {st['key']}")
            to_jpg(gemini_image(st["edit"], [base], stem))
        m.setdefault("states", {})[st["key"]] = existing(stem).name
    if s.get("boxes") and (force or "boxes" not in m):
        print(f"boxes: {s['id']}")
        m["boxes"] = locate(base, s["boxes"])
        empty = [k for k, v in m["boxes"].items() if not v]
        if empty:
            print(f"  not found: {', '.join(empty)} (those effects will be skipped)")
    MANIFEST.write_text(json.dumps(manifest, indent=1))


def make_voice(sb, force, manifest):
    """Per-shot delivery: the expressive model reads the [tags] in `say`; if it is refused, fall back to the
    stable model with the tags removed and per-shot voice settings standing in for the tone."""
    voice = os.environ.get("ELEVENLABS_VOICE_ID", "JBFqnCBsd6RMkjVDRZzb")  # premade "George", warm storyteller
    model = sb.get("voice_model") or os.environ.get("ELEVENLABS_MODEL", "eleven_multilingual_v2")
    shots = sb["shots"]
    for i, s in enumerate(shots):
        mp3 = ASSETS / f"{s['id']}.mp3"
        if mp3.exists() and "words" in manifest.get(s["id"], {}) and not force:
            continue
        say, v = s.get("say", s["narration"]), s.get("voice", {})
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128"
        key = {"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}
        res = None
        if model == "eleven_v3":
            print(f"voice: {s['id']} (expressive)")
            res = post(url, {"text": say, "model_id": model, "voice_settings": {"stability": v.get("v3_stability", 0.0)}}, key, fatal=False)
        if res is None:
            print(f"voice: {s['id']}")
            res = post(url, {
                "text": untag(say),
                "model_id": "eleven_multilingual_v2" if model == "eleven_v3" else model,
                "voice_settings": {"stability": v.get("stability", 0.38), "similarity_boost": 0.8, "style": v.get("style", 0.35),
                                   "use_speaker_boost": True, "speed": v.get("speed", sb.get("voice_speed", 1.0))},
                # neighbouring lines keep the delivery continuous across clips
                "previous_text": untag(shots[i - 1].get("say", shots[i - 1]["narration"])) if i else None,
                "next_text": untag(shots[i + 1].get("say", shots[i + 1]["narration"])) if i + 1 < len(shots) else None,
            }, key)
        mp3.write_bytes(base64.b64decode(res["audio_base64"]))
        words = drop_tag_words(words_from_alignment(res["alignment"]))
        manifest.setdefault(s["id"], {}).update(dur=round(words[-1][2] + 0.15, 3), words=words)
        MANIFEST.write_text(json.dumps(manifest, indent=1))


def make_acting(sb, force, manifest):
    """Voice-acting mode: an emotion map directs every sentence (ytp.emotion), performed and measured per sentence."""
    sys.path.insert(0, str(HERE.parent / "src"))
    from ytp import emotion as E, providers
    root = HERE.parent
    beats = {s["id"]: s["narration"] for s in sb["shots"]}
    mp = EP / "emotion_map.json"
    given = {s["id"]: s["voice_direction"] for s in sb["shots"] if s.get("voice_direction")}
    if force or not mp.exists():
        print(f"acting: writing the emotion map ({len(given)} beat directions given, {len(beats) - len(given)} to write)")
        standard = (root / "channel" / "production-standard.md").read_text()
        mp.write_text(E.write_map(beats, providers.get("llm"), standard=standard, given=given).model_dump_json(indent=2))
    emap = E.EmotionMap.model_validate_json(mp.read_text())
    # voice_direction is mandatory with voice_acting: the storyboard always shows the direction each beat is performed with
    for s in sb["shots"]:
        if s["id"] in emap.beats:
            s["voice_direction"] = emap.beats[s["id"]].model_dump()
    (EP / "storyboard.json").write_text(json.dumps(sb, indent=2, ensure_ascii=False))
    missing = [s["id"] for s in sb["shots"] if not s.get("voice_direction")]
    errs = E.validate(emap, beats) + [f"beat {m} has no voice_direction" for m in missing]
    if errs:
        sys.exit("voice acting refused: " + "; ".join(errs))
    print(f"acting: performing {len(emap.sentences)} sentences")
    out = E.perform(emap, providers.get("tts"), E.load_pronunciations(root / "channel" / "pronunciations.yaml"))
    E.normalize(out)
    for b, v in out.items():
        wav = ASSETS / f"{b}.wav"
        wav.write_bytes(E.wav_bytes(v["audio"]))
        manifest.setdefault(b, {}).update(audio=wav.name, dur=round(len(v["audio"]) / E.RATE + 0.15, 3), words=v["words"],
                                          acting=v["report"], pauses=v.get("pauses", []))
        for r in v["report"]:
            print(f"  {'ok ' if r['ok'] else 'OFF'} {r['measured_wpm']:>3}/{r['target_wpm']} wpm  revoiced {r['revoiced']}  {r['text'][:60]}")
    MANIFEST.write_text(json.dumps(manifest, indent=1))


def check_storyboard(sb):
    if sb.get("voice_acting"):
        sys.path.insert(0, str(HERE.parent / "src"))
        from ytp.emotion import BeatDirection, validate_beat
        for s in sb["shots"]:
            if s.get("voice_direction"):
                errs = validate_beat(s["id"], BeatDirection.model_validate(s["voice_direction"]), s["narration"])
                assert not errs, "; ".join(errs)
    ids = [c["id"] for c in cuts(sb)] + [s["id"] for s in sb["shots"] if s.get("cuts")]
    assert len(ids) == len(set(ids)), "beat and cut ids must be unique"
    for s in sb["shots"]:
        assert untag(s.get("say", s["narration"])) == s["narration"], f"{s['id']}: say (minus tags) must equal narration"
        ws = [norm(w) for w in s["narration"].split()]
        for c in s["callouts"] + s.get("fx", []) + s.get("cuts", []):
            assert c.get("at", ws[0]) in ws, f"{s['id']}: cue word '{c.get('at')}' not in narration"
        for cut in s.get("cuts") or [s]:
            for f in cut.get("fx", []):
                assert f.get("at", ws[0]) in ws, f"{cut['id']}: cue word '{f.get('at')}' not in narration"
                assert f.get("box") is None or f["box"] in cut.get("boxes", {}), f"{cut['id']}: fx box '{f['box']}' not declared"
                assert f.get("state") is None or f["state"] in [x["key"] for x in cut.get("states", [])], f"{cut['id']}: fx state '{f['state']}' not declared"
                assert f.get("t") != "sfx" or f["s"] in sb.get("sfx", {}) or not sb.get("sfx"), f"{cut['id']}: sound '{f['s']}' not declared"


def selftest():
    al = {"characters": list("Hi there."), "character_start_times_seconds": [0, .1, .2, .3, .4, .5, .6, .7, .8],
          "character_end_times_seconds": [.1, .2, .3, .4, .5, .6, .7, .8, .9]}
    assert words_from_alignment(al) == [["Hi", 0, .2], ["there.", .3, .9]], words_from_alignment(al)
    assert drop_tag_words([["[whispers]", 0, 0], ["Hi", 0, 1], ["[dramatic", 1, 1], ["pause]", 1, 1], ["there.", 1, 2]]) == [["Hi", 0, 1], ["there.", 1, 2]]
    assert untag("[whispers] Hi [sighs]  there.") == "Hi there."
    assert boxes_from_detection([{"label": "a", "box_2d": [100, 200, 300, 600]}, {"label": "zz", "box_2d": [0, 0, 1, 1]}], ["a", "b"]) == {"a": [[20, 10, 40, 20]], "b": []}
    check_storyboard(json.loads((EP / "storyboard.json").read_text()))
    print("selftest ok")


def main():
    global EP, ASSETS, MANIFEST
    args = sys.argv[1:]
    if not args or args[0].startswith("--") or not (Path(args[0]) / "storyboard.json").exists():
        sys.exit("usage: make_assets.py <episode-folder-with-storyboard.json> [--only images|voice|audio] [--force] [--selftest]")
    EP = Path(args[0]).resolve()
    ASSETS, MANIFEST = EP / "assets", EP / "assets" / "manifest.json"
    if "--selftest" in args:
        return selftest()
    load_env()
    sb = json.loads((EP / "storyboard.json").read_text())
    check_storyboard(sb)
    only = args[args.index("--only") + 1] if "--only" in args else None
    force = "--force" in args
    need = {"images": "GEMINI_API_KEY", "voice": "ELEVENLABS_API_KEY", "audio": "ELEVENLABS_API_KEY"}
    missing = [k for job, k in need.items() if only in (None, job) and not os.environ.get(k)]
    if missing:
        sys.exit(f"Missing {', '.join(missing)}: add to {HERE.parent / '.env'} (see .env.example)")
    ASSETS.mkdir(exist_ok=True)
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    if only in (None, "images"):
        report = make_images(sb, force, manifest)
        if any(report.values()):
            print("Review these shots by eye:", {k: v for k, v in report.items() if v})
    if only in (None, "voice"):
        (make_acting if sb.get("voice_acting") else make_voice)(sb, force, manifest)
    if only in (None, "audio"):
        make_audio(sb, force, manifest)
    # record image filenames so the player knows png vs jpg
    for s in cuts(sb):
        img = existing(ASSETS / s["id"])
        if img:
            manifest.setdefault(s["id"], {})["img"] = img.name
    MANIFEST.write_text(json.dumps(manifest, indent=1))
    print(f"done: {sum(len(s['narration']) for s in sb['shots'])} narration characters, assets in {ASSETS}")


if __name__ == "__main__":
    main()
