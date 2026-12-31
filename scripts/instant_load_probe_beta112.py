#!/usr/bin/env python3
"""instant_load_probe_beta112.py — v1.4.37-beta112 (SPLIT-CHROME + VOICE-TRUTH).

RED->GREEN instrument for the beta112 round. RED on the published beta111
head (tag v1.4.37-beta111 -> 83eee0d6, vc258); GREEN on the fixed tree.

qwen owns the HARD-CORE sections:
  P1 — TinyASR single utterance (additive v10 finish, stale-partial kill,
       dedupe belt on EVERY deliver door incl. the bestLiveSaid fallback).
  P7 — online voice verdict (consent + honesty; filled by qwen).
zai owns P2–P6 (voice-sheet layout, quick-search, split-entry picker, split
chrome container hide + exit cleanup, recreation trigger) — those sections
are stubbed here for zai to fill (they do not fail until zai wires them).

The P1 mirror feeds the EXACT event shape that produced the owner's
`voice tinyasr finish mode=reset commits=43 words=0` + `result=committed
src=live len=89` (the doubled sentence) and asserts ONE sentence.

Usage: instant_load_probe_beta112.py [TREE]
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    try:
        with open(os.path.join(TREE, p), encoding="utf8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def _slice(text, a, b, n=40000):
    if a not in text:
        return ""
    t = text.split(a, 1)[1]
    if b and b in t:
        t = t.split(b, 1)[0]
    return t[:n]


VS = rd("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
TK = rd("app/src/main/java/com/bolt/browser/util/TinyAsr.kt")


# --------------------------------------------------------------- the mirror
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


def parse_events(json_str):
    commits, replace, partial = [], None, ""
    eou = partial_events = 0
    try:
        arr = json.loads(json_str) if json_str else []
    except Exception:
        arr = []
    for o in arr:
        t = o.get("type", "")
        if t == "commit":
            s = words_text(o.get("words"))
            if s:
                commits.append(s)
        elif t == "replace":
            replace = words_text(o.get("words"))
        elif t == "partial":
            partial_events += 1
            op, ta = words_text(o.get("open")), words_text(o.get("tail"))
            partial = ta if not op else (op if not ta else op + " " + ta)
        elif t == "eou":
            eou += 1
    return {"commit": " ".join(commits), "partial": partial,
            "replace": replace, "eou": eou, "partialEvents": partial_events}


def word_count(text):
    t = (text or "").strip()
    return len([x for x in t.split() if x]) if t else 0


def norm_tok(s):
    return "".join(c for c in s.lower() if c.isalnum())


def dedupe_halves(text):
    """Mirror of TinyAsr.dedupeHalves (30% belt + beta112 prefix rule)."""
    t = (text or "").strip()
    if not t:
        return None
    words = [x for x in t.split() if x]
    n = len(words)
    if n < 6:
        return None
    for cut in (n // 2, (n + 1) // 2):
        other = n - cut
        if cut < 3 or other < 3 or abs(cut - other) > 2:
            continue
        a, b = words[:cut], words[cut:]
        an = [norm_tok(x) for x in a if norm_tok(x)]
        bn = [norm_tok(x) for x in b if norm_tok(x)]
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
        if (len(an) >= 4 and len(bn) >= 4
                and an[0] == bn[0] and an[1] == bn[1]
                and an[2] == bn[2] and an[3] == bn[3]
                and dp[len(bn)] * 5 <= denom * 2):
            sa, sb = " ".join(a), " ".join(b)
            return sb if len(sb) > len(sa) else sa
    return None


class LiveMirror:
    """Mirror of VoiceSearch applyTinyEvents + buildTinyLive (beta112)."""

    def __init__(self):
        self.committed = ""
        self.partial = ""

    def apply(self, ev):
        if ev["commit"].strip():
            self.committed = (self.committed + " " + ev["commit"]).strip()
        if ev["replace"] is not None:
            self.committed = ev["replace"]
        if ev["partialEvents"] > 0:
            self.partial = ev["partial"]
        elif ev["commit"].strip() or ev["replace"] is not None:
            self.partial = ""

    def live(self):
        c, p = self.committed.strip(), self.partial.strip()
        if not c:
            return p
        if not p:
            return c
        return c + " " + p


def deliver_belt(said):
    """Mirror of VoiceSearch.deliver()'s beta112 dedupe door."""
    out = (said or "").strip()
    dd = dedupe_halves(out)
    return dd if dd is not None else out


def w(words):
    return [{"text": x} for x in words.split()]


def main():
    print("P1. TINYASR SINGLE UTTERANCE (qwen) — additive v10 finish + "
          "stale-partial kill + dedupe on every deliver door")
    _fin = _slice(VS, "TinyAsr.Engine.finish(session)", "voice engine=tinyasr stream=1")
    need("val streamed = tinyCommitted.length" in _fin
         and "applyTinyEvents(ev)" in _fin
         and "tinyCommitted.setLength(0)" not in _fin,
         "P1.1 finish is ADDITIVE — no reset of the streamed commits "
         "(v10: commit appends; replace only with tinypar, never loaded)")
    need("if (ev.partialEvents > 0) {\n                tinyPartial = ev.partial" in VS,
         "P1.2 stale-partial kill — the partial is assigned unconditionally "
         "when the batch carries partial events (an empty partial clears it)")
    _del = _slice(VS, "private fun deliver(said: String, src: String)", "close()")
    need("TinyAsr.dedupeHalves(out)" in _del and '"voice dedupe fired=1 src="' in VS,
         "P1.3 the dedupe belt runs in deliver() — EVERY lane incl. the "
         "bestLiveSaid fallback")
    need("dp[bn.size] * 5 <= denom * 2" in TK and "dp[bn.size] * 10 <= denom * 3" in TK,
         "P1.4 the prefix-anchored mis-hear rule is ADDITIVE (the 30% belt kept)")
    need("fun eventShape" in TK and '" raw=" + TinyAsr.eventShape(json)' in VS,
         "P1.5 text-stripped finish event-shape diag (privacy: no transcript text)")

    print("P1-M. THE OWNER'S EXACT commits=43/words=0 SEQUENCE -> ONE sentence")
    # The sentence froze during streaming (eou head at the pause): the
    # commits carry it, an empty partial clears the live tail, finish=[].
    rubik = "What is the fastest way to solve a Rubik's cube"
    m = LiveMirror()
    m.apply(parse_events(json.dumps(
        [{"type": "partial", "open": w("What is the fastest"), "tail": w("way")}])))
    m.apply(parse_events(json.dumps(
        [{"type": "partial", "open": w("What is the fastest way to solve"),
          "tail": w("a Rubik's cube")}])))
    preview_before = m.live()
    m.apply(parse_events(json.dumps([{"type": "commit", "words": w(rubik)}])))
    m.apply(parse_events(json.dumps([{"type": "partial", "open": [], "tail": []}])))
    m.apply(parse_events(json.dumps([{"type": "eou", "at": 3.1, "p": 0.93}])))
    live_after_commit = m.live()
    streamed_chars = len(m.committed)
    # finish: nothing left open -> [] (the owner's words=0 under the reset)
    m.apply(parse_events("[]"))
    final = m.live().strip()
    final = deliver_belt(final)
    print("      streamedChars=%d previewBefore=%r liveAfterCommit=%r final=%r"
          % (streamed_chars, preview_before, live_after_commit, final))
    need(word_count(live_after_commit) == 10,
         "P1.6 the LIVE preview after the commit is ONE sentence (10 words, "
         "got %d) — never committed+stale-partial doubled" % word_count(live_after_commit))
    need(final == rubik and word_count(final) == 10,
         "P1.7 finish-empty keeps the streamed sentence ONCE (10 words, got %d)"
         % word_count(final))
    need(dedupe_halves(final) is None,
         "P1.8 a single utterance does not trip the belt")

    # The fallback path: bestLiveSaid was the doubled 89-char string; the
    # deliver() belt must collapse it even though finalText was blank.
    doubled = ("What is the fastestry to solve Ruby's cube? "
               "What is the fastestry to solve a rubbery ski?")
    need(len(doubled) == 89,
         "P1.9 the owner's delivered string is 89 chars (got %d)" % len(doubled))
    collapsed = deliver_belt(doubled)
    need(collapsed != doubled and 7 <= word_count(collapsed) <= 9,
         "P1.10 the deliver() belt collapses the doubled fallback to one "
         "half (got %d words: %r)" % (word_count(collapsed), collapsed))
    # two distinct sentences are never collapsed
    two = "open the settings app today and check the storage page for the cache"
    need(deliver_belt(two) == two,
         "P1.11 distinct sentences pass the belt untouched")

    print("P7. ONLINE VOICE VERDICT (qwen) — consent + honesty")
    # Filled by qwen after the P7 research/implementation lands.
    print("  (TODO qwen: P7 consent/honesty checks land with the P7 commit)")

    print("P2-P6. SPLIT-CHROME + SETTINGS (zai)")
    # zai owns these; stubbed so the probe is extensible without failing on
    # qwen's hard-core pass. zai wires the voice-row label width, quick-search
    # index, split-entry picker, split chrome container hide + exit cleanup,
    # and the recreation-trigger guard here.
    print("  (TODO zai: P2 voice-row width / P3 quick-search / P4 split picker "
          "/ P5 chrome container hide + exit cleanup / P6 recreation guard)")

    if FAILS:
        print("\nRED %d — the beta112 probe fails" % len(FAILS))
        sys.exit(1)
    print("\nALL GREEN — the beta112 hard-core (P1) contract holds")


if __name__ == "__main__":
    main()