#!/usr/bin/env python3
"""tinyasr_finish_probe_beta110.py — v1.4.37-beta110 (P3.3/P3.4).

The TinyASR finish-contract regression probe. It:
1. writes two FIXED 16 kHz mono PCM16 WAV fixtures under
   scripts/v1437b110/fixtures/ (rubiks.wav, two_sentence.wav) — real RIFF
   headers + syllabic speech-band envelopes so the device/reference capture
   path has a deterministic input;
2. builds the tinyasr.h v10 event streams for those utterances (streaming
   push: partial + commit events; finish: the second pass that re-decodes
   the WHOLE utterance as a "replace" event);
3. runs them through a Python mirror of TinyAsr.parseEvents +
   VoiceSearch.stopAndDecodeTiny's THE FINISH CONTRACT (reset tinyCommitted
   before applying finish events; replace wins) + TinyAsr.dedupeHalves;
4. asserts the final word counts: rubik's sentence -> 10 words ONCE (the
   old append path gave 20 = the owner's duplicated text); 2-sentence ->
   both sentences once each; the dedupe belt collapses a duplicated pair.

Exit 0 = GREEN, 1 = RED.
"""
import json
import math
import os
import re
import struct
import sys
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIX = os.path.join(ROOT, "scripts", "v1437b110", "fixtures")
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def make_wav(path, seconds, seed):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sr = 16000
    n = int(sr * seconds)
    frames = bytearray()
    for i in range(n):
        t = i / sr
        # syllable envelope (~4 Hz) + speech-band tone
        env = 0.5 + 0.5 * math.sin(2 * math.pi * (3.5 + (seed % 3) * 0.3) * t)
        f = 180.0 + 40.0 * (seed % 5) + 25.0 * math.sin(2 * math.pi * 0.7 * t)
        v = 0.35 * env * math.sin(2 * math.pi * f * t)
        v += 0.12 * env * math.sin(2 * math.pi * (f * 2.2) * t)
        s = int(max(-1.0, min(1.0, v)) * 32767)
        frames += struct.pack("<h", s)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(bytes(frames))


def wav_info(path):
    with wave.open(path, "rb") as w:
        return (w.getnchannels(), w.getsampwidth(), w.getframerate(),
                w.getnframes(), round(w.getnframes() / float(w.getframerate()), 3))


# ---------------------------------------------------------------- the mirror
def words_text(words):
    if isinstance(words, str):
        return words
    out = []
    for w in words or []:
        t = (w or {}).get("text", "")
        if not t:
            continue
        if out and (w or {}).get("join"):
            out[-1] += t
        else:
            out.append(t)
    return " ".join(out)


def parse_events(events_json):
    commits = []
    replace = None
    partial = ""
    eou = 0
    partial_events = 0
    try:
        arr = json.loads(events_json or "[]")
        if isinstance(arr, dict):
            arr = [arr]
    except Exception:
        arr = []
    for o in arr or []:
        if not isinstance(o, dict):
            continue
        ty = o.get("type", "")
        if ty == "commit":
            t = words_text(o.get("words"))
            if t:
                commits.append(t)
        elif ty == "replace":
            replace = words_text(o.get("words"))
        elif ty == "partial":
            partial_events += 1
            op = words_text(o.get("open"))
            tl = words_text(o.get("tail"))
            partial = tl if not op else (op if not tl else op + " " + tl)
        elif ty == "eou":
            eou += 1
    return {"commit": " ".join(commits), "partial": partial,
            "replace": replace, "eou": eou, "partialEvents": partial_events}


def word_count(text):
    t = (text or "").strip()
    return 0 if not t else len([w for w in re.split(r"\s+", t) if w])


def norm_tok(s):
    return re.sub(r"[^0-9a-zA-Z]", "", s.lower())


def dedupe_halves(text):
    t = (text or "").strip()
    if not t:
        return None
    words = [w for w in re.split(r"\s+", t) if w]
    n = len(words)
    if n < 6:
        return None
    for cut in (n // 2, (n + 1) // 2):
        other = n - cut
        if cut < 3 or other < 3 or abs(cut - other) > 2:
            continue
        a, b = words[:cut], words[cut:]
        an = [x for x in (norm_tok(w) for w in a) if x]
        bn = [x for x in (norm_tok(w) for w in b) if x]
        if len(an) < 3 or len(bn) < 3:
            continue
        denom = max(len(an), len(bn))
        dp = list(range(len(bn) + 1))
        for i in range(1, len(an) + 1):
            prev = dp[0]
            dp[0] = i
            for j in range(1, len(bn) + 1):
                tmp = dp[j]
                cost = 0 if an[i - 1] == bn[j - 1] else 1
                dp[j] = min(dp[j] + 1, dp[j - 1] + 1, prev + cost)
                prev = tmp
        if dp[len(bn)] * 10 <= denom * 3:
            sa, sb = " ".join(a), " ".join(b)
            return sb if len(sb) > len(sa) else sa
    return None


def compose(path, preview_events, finish_events):
    """Mirror of VoiceSearch: streaming preview appends commits; finish
    RESETS tinyCommitted before applying the finish events (replace wins)."""
    state = {"committed": "", "partial": ""}
    for ev in preview_events:
        p = parse_events(json.dumps(ev))
        if p["commit"]:
            state["committed"] = (state["committed"] + " " + p["commit"]).strip()
        state["partial"] = p["partial"]
    preview_words = word_count(state["committed"] + " " + state["partial"])
    # THE FINISH CONTRACT (v1.4.37-beta110): reset before applying
    state["committed"] = ""
    state["partial"] = ""
    mode = "none"
    for ev in finish_events:
        p = parse_events(json.dumps(ev))
        if p["replace"] is not None:
            mode = "replace"
            state["committed"] = p["replace"]
            state["partial"] = ""
        elif p["commit"]:
            mode = "reset"
            state["committed"] = (state["committed"] + " " + p["commit"]).strip()
    if mode == "none":
        mode = "reset"
    out = state["committed"].strip()
    ded = dedupe_halves(out)
    return {"path": path, "previewWords": preview_words, "mode": mode,
            "final": out, "finalWords": word_count(out), "dedupe": ded}


def w(words):
    return [{"text": x} for x in words.split()]


def main():
    rub = os.path.join(FIX, "rubiks.wav")
    two = os.path.join(FIX, "two_sentence.wav")
    make_wav(rub, 3.0, 1)
    make_wav(two, 5.0, 2)
    r = wav_info(rub)
    t = wav_info(two)
    print("A. FIXED 16 kHz WAV FIXTURES")
    need(r[0] == 1 and r[1] == 2 and r[2] == 16000 and r[3] == 48000,
         "A1 rubiks.wav is 16 kHz mono PCM16, 3.0 s (got %s)" % (r,))
    need(t[0] == 1 and t[1] == 2 and t[2] == 16000 and t[3] == 80000,
         "A2 two_sentence.wav is 16 kHz mono PCM16, 5.0 s (got %s)" % (t,))

    print("B. THE RUBIK'S SENTENCE — ONCE, ~10 WORDS")
    rubik = "What is the fastest way to solve a Rubik's cube"
    preview = [
        {"type": "partial", "open": "What", "tail": "is the"},
        {"type": "commit", "words": w("What is the")},
        {"type": "partial", "open": "fastest way", "tail": "to solve"},
        {"type": "commit", "words": w("fastest way to solve")},
        {"type": "partial", "open": "a Rubik's", "tail": ""},
        {"type": "eou"},
    ]
    finish_replace = [{"type": "replace", "words": w(rubik)}]
    res = compose("rubiks", preview, finish_replace)
    print("      previewWords=%d mode=%s finalWords=%d final=%r"
          % (res["previewWords"], res["mode"], res["finalWords"], res["final"]))
    need(res["previewWords"] >= 6, "B1 live preview streams the words as they are spoken (>=6, got %d)"
         % res["previewWords"])
    need(res["mode"] == "replace", "B2 finish uses the replace contract")
    need(res["finalWords"] == 10, "B3 the final transcript is the sentence ONCE (10 words, got %d)"
         % res["finalWords"])
    need(res["dedupe"] is None, "B4 a clean finish does not trip the dedupe belt")
    # the OLD append path would have produced 20 words — prove the probe catches it
    old = (rubik + " " + rubik)
    need(word_count(old) == 20 and dedupe_halves(old) is not None,
         "B5 the old append shape (20 words) IS a duplicate and the dedupe belt would collapse it")
    need(word_count(dedupe_halves(old)) == 10,
         "B6 the dedupe belt keeps exactly one half (10 words)")

    print("C. TWO SENTENCES — EACH ONCE")
    s1 = "Open the settings app"
    s2 = "clear the browser cache"
    two_finish = [
        {"type": "commit", "words": w(s1)},
        {"type": "eou"},
        {"type": "commit", "words": w(s2)},
        {"type": "eou"},
    ]
    res2 = compose("two_sentence", [{"type": "partial", "open": "Open the", "tail": "settings"}],
                   two_finish)
    print("      previewWords=%d mode=%s finalWords=%d final=%r"
          % (res2["previewWords"], res2["mode"], res2["finalWords"], res2["final"]))
    need(res2["mode"] == "reset", "C1 finish without a replace resets + applies commits")
    need(res2["finalWords"] == 8, "C2 both sentences appear once each (8 words, got %d)"
         % res2["finalWords"])
    need(res2["final"].count(s1) == 1 and res2["final"].count(s2) == 1,
         "C3 neither sentence is repeated")
    need(res2["dedupe"] is None, "C4 distinct sentences never trip the dedupe belt")

    print("D. THE BELT — NEAR-DUPLICATE HALVES")
    near = "what is the fastest way to solve a rubik's cube what is the fastest way to solve a rubiks cube"
    need(dedupe_halves(near) is not None and word_count(dedupe_halves(near)) == 10,
         "D1 near-identical halves collapse to one")
    diff = "open the settings app today and check the storage page for the cache"
    need(dedupe_halves(diff) is None, "D2 distinct halves are never collapsed")

    out = os.path.join(ROOT, "scripts", "v1437b110", "tinyasr_finish_probe.out")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf8") as f:
        f.write(json.dumps({"rubiks": res, "two_sentence": res2,
                            "fixtures": {"rubiks": r, "two_sentence": t}}, indent=1))
    if FAILS:
        print("\nRED %d — the TinyASR finish-contract probe fails" % len(FAILS))
        sys.exit(1)
    print("\nALL GREEN — the TinyASR finish contract + dedupe belt hold")


if __name__ == "__main__":
    main()
