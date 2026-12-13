import array

import pytest

from ytp import emotion as E

BEATS = {"b1": "Sunday night. Then someone types one word.", "b2": "Defrost. The fridges obeyed."}


def d(beat, text, energy=0.3, **kw):
    base = dict(beat=beat, text=text, emotion="quiet", energy=energy, pace="natural", wpm=170)
    return E.Direction(**{**base, **kw})


def good_map():
    return E.EmotionMap(beats={"b1": bd(), "b2": bd(intensity=4)}, sentences=[d("b1", "Sunday night."), d("b1", "Then someone types one word.", 0.5),
                                   d("b2", "Defrost.", 0.85, turning_point=True, pause_before_ms=900, pace="slow", wpm=145),
                                   d("b2", "The fridges obeyed.", 0.5)])


class FakeTTS:
    """Speaks at `wpm * speed`; returns real PCM samples and per-character timings like the provider."""

    def __init__(self, wpm=170):
        self.wpm, self.calls = wpm, []

    def speak_pcm(self, text, speed=1.0, stability=0.5):
        self.calls.append((text, speed))
        per_word, t = 60 / (self.wpm * speed), 0.2
        chars, starts, ends = [], [], []
        for tok in text.split(" "):
            if tok.startswith("[") or tok.endswith("]"):
                step = 0.0
            else:
                step = per_word / max(1, len(tok))
            for ch in tok:
                chars.append(ch); starts.append(t); ends.append(t + step); t += step
            chars.append(" "); starts.append(t); ends.append(t)
        pcm = array.array("h", [1000] * int((t + 0.3) * E.RATE)).tobytes()
        return pcm, {"characters": chars, "character_start_times_seconds": starts, "character_end_times_seconds": ends}


def test_valid_map_passes():
    assert E.validate(good_map(), BEATS) == []


def test_shouting_tag_is_refused():
    m = good_map()
    m.sentences[3].tags = ["shouts"]
    assert any("not allowed" in e for e in E.validate(m, BEATS))


def test_energy_jump_needs_a_turning_point():
    m = good_map()
    m.sentences[2].turning_point = False
    m.sentences[2].energy = 0.95  # 0.5 -> 0.95 is a jump of 0.45
    assert any("energy jumps" in e for e in E.validate(m, BEATS))


def test_overacting_cap():
    m = good_map()
    for s in m.sentences:
        s.energy, s.turning_point = 0.9, True
    assert any("overacting" in e for e in E.validate(m, BEATS))


def test_emphasis_must_be_in_sentence_and_coverage_complete():
    m = good_map()
    m.sentences[0].emphasis = ["midnight"]
    del m.sentences[3]
    errs = E.validate(m, BEATS)
    assert any("emphasis" in e for e in errs) and any("one entry per sentence" in e for e in errs)


def test_write_map_retries_with_errors_fed_back():
    class LLM:
        def __init__(self):
            self.prompts = []

        def complete(self, prompt, schema=None):
            self.prompts.append(prompt)
            m = good_map().model_dump()
            if len(self.prompts) == 1:
                m["sentences"][0]["tags"] = ["shouts"]
            return m

    llm = LLM()
    assert E.validate(E.write_map(BEATS, llm), BEATS) == []
    assert len(llm.prompts) == 2 and "shouts" in llm.prompts[1] and "INVALID" in llm.prompts[1]


def test_pause_before_defrost_is_real_silence():
    out = E.perform(good_map(), FakeTTS())
    gap = E.measured_gap_before(out["b2"]["words"], "Defrost.")
    assert abs(gap - 0.9) <= 0.1


def test_pronunciation_spoken_but_caption_written(tmp_path):
    p = tmp_path / "pronunciations.yaml"
    p.write_text('# written: spoken\nAK-SM 800: A K S M eight hundred\n')
    pron = E.load_pronunciations(p)
    m = E.EmotionMap(sentences=[d("b1", "Old AK-SM 800 controllers.")])
    tts = FakeTTS()
    out = E.perform(m, tts, pron)
    assert "A K S M eight hundred" in tts.calls[0][0]
    assert [w[0] for w in out["b1"]["words"]] == ["Old", "AK-SM 800", "controllers."]


def test_rushed_sentence_is_revoiced_slower():
    m = E.EmotionMap(sentences=[d("b1", "Around seven hundred supermarkets had been hit.", pace="slow", wpm=145)])
    tts = FakeTTS(wpm=240)  # this voice runs fast
    out = E.perform(m, tts)
    r = out["b1"]["report"][0]
    assert r["revoiced"] >= 1 and tts.calls[-1][1] < tts.calls[0][1]
    assert r["measured_wpm"] < 240 * E.PACE_SPEED["slow"] and "[slowly]" in tts.calls[-1][0]


def test_emphasis_and_tags_reach_the_voice():
    m = E.EmotionMap(sentences=[d("b1", "Then someone types one word.", tags=["quietly"], emphasis=["one word"], breath=True, pitch="lower")])
    tts = FakeTTS()
    E.perform(m, tts)
    sent = tts.calls[0][0]
    assert sent.startswith("[inhales] [quietly] [lower voice]") and "ONE WORD." in sent


def bd(**kw):
    base = dict(emotion="mysterious curiosity", intensity=3, speed=0.85, delivery="restrained documentary narration")
    return E.BeatDirection(**{**base, **kw})


def with_beats(m, **beat_dirs):
    m.beats = {"b1": bd(), "b2": bd(intensity=4), **beat_dirs}
    return m


def test_voice_direction_is_mandatory_for_every_beat():
    m = good_map()
    m.beats = {}
    assert any("b1 has no voice_direction" in e for e in E.validate(m, BEATS))
    assert E.validate(with_beats(m), BEATS) == []


def test_pause_word_must_exist_in_order():
    m = with_beats(good_map(), b1=bd(pauses=[{"after": "midnight", "duration_ms": 400}]))
    assert any("pause after 'midnight'" in e for e in E.validate(m, BEATS))


def test_pause_after_word_makes_the_gap_that_long():
    m = with_beats(good_map(), b1=bd(pauses=[{"after": "someone", "duration_ms": 650}]))
    out = E.perform(m, FakeTTS())
    gap = E.measured_gap_before(out["b1"]["words"], "types")
    assert abs(gap - 0.65) <= 0.02
    assert out["b1"]["pauses"][0]["gap_ms"] == 650


def test_beat_speed_and_pitch_reach_the_voice():
    m = with_beats(good_map(), b1=bd(speed=0.85, pitch={"level": "slightly_low", "variation": "subtle"}))
    tts = FakeTTS()
    E.perform(m, tts)
    first_text, first_speed = tts.calls[0]
    assert first_speed == 0.85 and "[lower voice]" in first_text


def test_human_beat_directions_are_kept_by_the_writer():
    given = {"b1": bd(emotion="hushed").model_dump(), "b2": bd().model_dump()}

    class LLM:
        def complete(self, prompt, schema=None):
            assert "EXACTLY as given" in prompt
            m = good_map().model_dump()
            m["beats"] = {"b1": bd(emotion="something else").model_dump(), "b2": bd().model_dump()}
            return m

    assert E.write_map(BEATS, LLM(), given=given).beats["b1"].emotion == "hushed"
