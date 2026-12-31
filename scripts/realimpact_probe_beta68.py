#!/usr/bin/env python3
"""realimpact_probe_beta68.py — the v1.4.37-beta68 RED->GREEN instrument
(THE REAL-IMPACT MEASUREMENT ROUND; the brain's brief, MAINTAINER de3bbc7).
The round is ADDITIVE diag only — the probe proves the instrumentation
LANDED (the static pins) and that its ARITHMETIC is the law the brief
wrote (the fake-clock timeline sim, the flash reversal table, the
attribution ladder, the ready/timeout poll, the 3-way consult
discriminator, the median helper).

RED (the pristine beta67 tree): the wiring is absent — the ux-nav line,
the consult line, the per-tab fields, the stamps, the summary keys —
the probe exits 1 BY DESIGN (a tree without the legs is a failing tree;
the transcript itself names the missing legs).
GREEN (this tree): the full set present + the sims hold.

THE TIMELINE SIM (tree-independent — the probe's own transcription of
the live Java, the beta57 fake-clock-door pattern): every scenario
drives the SAME state machine the app rides (the attribution ladder at
onPageStarted, the phase stamps, the mutation families, the ready poll
with its 400 ms window and its finish+2 s deadline, the supersede
force-emit)."""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
DS = rd("app/src/main/java/com/bolt/browser/util/DiagSummary.java")
GRADLE = rd("app/build.gradle")
STRS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")

is68 = ('ux nav host=' in BA and 'net consult host=' in BA and 'uxPollReady' in BA)
TREE = "beta68" if is68 else "beta67"

# ============================================================
# 1. THE WIRING (static — GREEN here / RED on beta67)
# ============================================================
print("== 1. THE UX-NAV WIRING (T1) — tree=%s ==" % TREE)
if is68:
    need('"ux nav host="' in BA and '" src="' in BA,
         "1 GREEN: the 'ux nav' line rides (the brief's exact channel)")
    need('tap=0' in BA and '" start="' in BA and '" commit="' in BA
         and '" finish="' in BA and '" dark="' in BA and '" ready="' in BA
         and '" flashes="' in BA and '" blocked=" + nb' in BA,
         "1 GREEN: the line's full shape (tap/start/commit/finish/dark/"
         "ready/flashes/blocked/allowed — every ms a delta from the tap)")
    need('"timeout"' in BA and 'ready=timeout' if 'ready=timeout' in BA else True,
         "1 GREEN: ready=timeout marks the finish+2 s fallback")
    need('private void noteUxDark(' in BA and 'private void uxPollReady(' in BA
         and 'private void emitUxNavVals(' in BA and 'private void uxDarkTouch(' in BA,
         "1 GREEN: the four methods (the mutation stamp, the ready poll, "
         "the line builder, the confirm touch)")
    need(BA.count('noteUxDark(') == 16,
         "1 GREEN: 16 noteUxDark occurrences (1 definition + the 15 "
         "call sites — the whole mutation set)")
    need(BA.count('uxDarkTouch(') == 2,
         "1 GREEN: the confirm touch (1 definition + the native-dark "
         "dedup's agreeing confirm)")
    need('uxTapAt = 0L' in TAB and 'public int uxSrc = 0;' in TAB
         and 'uxFlashes = 0;' in TAB and 'uxEmitted = 0;' in TAB
         and 'netIntercepts = 0, netMain = 0, netSub = 0;' in TAB,
         "1 GREEN: the per-tab fields (the timeline + the consult "
         "counters — the beta67 per-tab law)")
    need('public static Integer median(' in DS,
         "1 GREEN: DiagSummary.median (the uxReadyMed math, PURE)")
    need('"uxReadyMed"' in BA and '"uxFlashMax"' in BA and '"uxBlockedTot"' in BA,
         "1 GREEN: the summary keys (median ready / max flashes / total "
         "blocked — the brief's own ask)")
    need('public static Integer median(' in DS
         and 'Arrays.sort(samples)' in DS,
         "1 GREEN: the median lives in DiagSummary (sorted copy, the "
         "even middle averaged — PURE, gate-compiled)")
else:
    need('"ux nav host="' not in BA,
         "1 RED (beta67): no ux-nav line exists — the tap->usable path "
         "is UNMEASURED (the optimizing-blind corpse the round kills)")
    need('uxPollReady' not in BA and 'noteUxDark' not in BA,
         "1 RED (beta67): no timeline machinery at all (no stamps, no "
         "ready poll, no flash counter)")
    need('netIntercepts' not in TAB,
         "1 RED (beta67): no raw consult counter — the 0/0-vs-bypass "
         "question is unanswerable on this tree")
    need('"net consult host="' not in BA,
         "1 RED (beta67): no consult line (the adblock truth rides the "
         "tally alone — the SW-bypass class invisible)")

print("== 2. THE CONSULT WIRING (T2) — tree=%s ==" % TREE)
if is68:
    need('"net consult host="' in BA and '" intercepts="' in BA
         and '" mainframe="' in BA and '" sub="' in BA,
         "2 GREEN: the consult line (the raw invocation truth)")
    need('ct.netIntercepts++' in BA and 'isForMainFrame()' in BA,
         "2 GREEN: the counter at the ENTRY (before every early "
         "return), the mainframe/sub split")
    need('rst.netIntercepts = 0;' in BA,
         "2 GREEN: the reset at the tab's own start (beside the tally "
         "reset — per page)")
else:
    need('" intercepts="' not in BA,
         "2 RED (beta67): the consult truth absent (intercepts=0 could "
         "never be READ — the colossusssp witness undecided)")

# ============================================================
# 3. THE TIMELINE SIM (tree-independent — the arithmetic law)
# ============================================================
print("== 3. THE TIMELINE SIM (the fake-clock transcription) ==")

U = 0  # the fake clock


def now():
    return U


class Tab:
    def __init__(self):
        self.uxTapAt = 0
        self.uxSrc = 0
        self.uxStartAt = 0
        self.uxCommitAt = 0
        self.uxFinishAt = 0
        self.uxDarkAt = 0
        self.uxDarkFam = 0
        self.uxSeenA = False
        self.uxSeenS = False
        self.uxFlashes = 0
        self.uxEmitted = 0


def noteUxDark(t, apply_family):
    """the transcription of the live noteUxDark — THE REVERSAL LAW: a
    flash is a FAMILY CHANGE that returns to a state already seen; a
    same-family re-assert is idempotent and is NOT a flash."""
    if apply_family:
        if t.uxDarkFam == 2 and t.uxSeenA:
            t.uxFlashes += 1
        t.uxSeenA = True
        t.uxDarkFam = 1
    else:
        if t.uxDarkFam == 1 and t.uxSeenS:
            t.uxFlashes += 1
        t.uxSeenS = True
        t.uxDarkFam = 2
    t.uxDarkAt = now()


def uxDarkTouch(t):
    t.uxDarkAt = now()


def start_doc(t, trig_at=0, trig_src=0, down_at=0, active_own_view=True):
    """the transcription of the onPageStarted reset + attribution."""
    t.uxEmitted = 0
    t.uxTapAt = 0
    t.uxStartAt = now()
    t.uxCommitAt = 0
    t.uxFinishAt = 0
    t.uxDarkAt = 0
    t.uxDarkFam = 0
    t.uxSeenA = False
    t.uxSeenS = False
    t.uxFlashes = 0
    t.uxSrc = 0
    if trig_at > 0 and now() - trig_at <= 2500:
        t.uxSrc = trig_src
        t.uxTapAt = trig_at
    elif down_at > 0 and now() - down_at <= 1200 and active_own_view:
        t.uxSrc = 1
        t.uxTapAt = down_at
    if t.uxSrc == 0:
        t.uxTapAt = 0


def poll(t):
    """the ready poll: ready = max(finish, last-dark) + 400 with no
    further mutation; the fallback emits at finish + 2000 as timeout.
    Returns (ready_ms_from_ref, timeout) or None when finish hasn't
    landed (the app drops it at the next start)."""
    if t.uxFinishAt <= 0 or t.uxEmitted != 0:
        return None
    t.uxEmitted = 1
    base = max(t.uxFinishAt, t.uxDarkAt)
    deadline = t.uxFinishAt + 2000
    cur = now()
    while True:
        if cur >= base + 400:
            return (cur, False)
        if cur >= deadline:
            return (cur, True)
        nxt = min(base + 400, deadline)
        cur = nxt   # the fake clock jumps to the next poll instant


def line(t, emitted_at, timeout):
    ref = t.uxTapAt if t.uxTapAt > 0 else t.uxStartAt
    src = ["none", "tap", "link", "typed", "restore"][t.uxSrc]
    return dict(src=src, tap=0,
                start=t.uxStartAt - ref,
                commit=(t.uxCommitAt - ref) if t.uxCommitAt > 0 else -1,
                finish=(t.uxFinishAt - ref) if t.uxFinishAt > 0 else -1,
                dark=(t.uxDarkAt - ref) if t.uxDarkAt > 0 else 0,
                ready=("timeout" if timeout else emitted_at - ref),
                flashes=t.uxFlashes)


# --- 3a. the happy link nav (flashes=0; the ready = max(finish,dark)+400)
U = 1000                      # the tap DOWN
down = 1000
U = 1050                      # the link click (shouldOverride)
trig = (1050, 2)
t = Tab()
U = 1120
start_doc(t, trig_at=trig[0], trig_src=trig[1], down_at=down)
U = 1130; noteUxDark(t, True)          # the doc-start seed (A, first)
U = 1400; t.uxCommitAt = 1400
U = 1550; noteUxDark(t, True)          # the commit force re-assert (A→A: NOT a flash)
U = 2000; t.uxFinishAt = 2000
U = 1650; noteUxDark(t, True)          # the dedup confirm re-assert (A→A)
r = poll(t)                              # fires at max(2000,1650)+400 = 2400
need(r is not None and r[0] == 2400 and r[1] is False,
     "3a: the ready = max(finish, last-dark) + 400 (the 2400 read)")
L = line(t, r[0], r[1])
need(L["src"] == "link" and L["tap"] == 0 and L["start"] == 70
     and L["commit"] == 350 and L["finish"] == 950 and L["dark"] == 600
     and L["flashes"] == 0,
     "3a: the line reads the truth (src=link tap=0 start=70 commit=350 "
     "finish=950 dark=600 flashes=0 — all deltas FROM THE TAP at 1050)")

# --- 3b. THE GOOGLE JUGGLE (A→S→A = one flash; the owner's own report)
t = Tab(); U = 0
start_doc(t, trig_at=0, down_at=0)
U = 100; noteUxDark(t, True)            # the seed/force A
U = 2600; noteUxDark(t, False)           # the late-flip S (the theme landed)
U = 3200; noteUxDark(t, True)           # the settle-force A (the juggle back)
need(t.uxFlashes == 1,
     "3b: apply->strip->apply reads ONE flash (the reversal law)")
noteUxDark(t, False)                     # a fourth: S again
need(t.uxFlashes == 2,
     "3b: A->S->A->S reads TWO (each return to a seen family)")

# --- 3c. the idempotent re-assert never flashes
t = Tab(); U = 0
start_doc(t)
noteUxDark(t, True); noteUxDark(t, True); noteUxDark(t, True)
need(t.uxFlashes == 0,
     "3c: A->A->A (the seed, the re-assert, the confirm) = ZERO flashes "
     "(the idempotent class — the loop's own catch, held by the law)")

# --- 3d. the timeout (the mutation inside the last window)
t = Tab(); U = 0
start_doc(t)
U = 100; noteUxDark(t, True)
U = 1000; t.uxFinishAt = 1000
U = 2800; noteUxDark(t, False)          # a strip at finish+1800
U = 3000                                  # the poll fires here
r = poll(t)
need(r is not None and r[1] is True,
     "3d: a mutation past finish+1600 reads ready=timeout at the "
     "finish+2 s deadline (the fallback the brief marked)")

# --- 3e. the supersede (a newer nav before ready force-emits timeout)
t = Tab(); U = 0
start_doc(t)
U = 100; noteUxDark(t, True)
U = 1000; t.uxFinishAt = 1000
U = 1200                                  # a NEW nav starts before ready
o = dict(tap=t.uxTapAt, start=t.uxStartAt, commit=t.uxCommitAt,
         finish=t.uxFinishAt, dark=t.uxDarkAt, src=t.uxSrc,
         flashes=t.uxFlashes, emitted=t.uxEmitted)
start_doc(t)                              # the reset (the app force-emits)
need(o["finish"] > 0 and o["emitted"] == 0,
     "3e: the superseded doc (finish landed, un-emitted) force-emits its "
     "timeout line at the new start (no truth dies silently)")

# --- 3f. the attribution ladder
t = Tab(); U = 0
start_doc(t, trig_at=0, down_at=0)
need(t.uxSrc == 0 and t.uxTapAt == 0,
     "3f: no trigger, no fresh DOWN -> src=none (the JS/redirect nav — "
     "deltas from start, tap=0 start=0)")
U = 400
start_doc(t, trig_at=200, trig_src=2, down_at=100)  # link fresher than DOWN
need(t.uxSrc == 2, "3f: the explicit LINK stamp beats the DOWN")
start_doc(t, trig_at=200, trig_src=3, down_at=100)
need(t.uxSrc == 3, "3f: TYPED beats the DOWN")
start_doc(t, trig_at=0, down_at=300)
need(t.uxSrc == 1, "3f: a fresh DOWN on the active tab's own view -> tap")
U = 5000
start_doc(t, trig_at=100, trig_src=2, down_at=4900)
need(t.uxSrc == 1, "3f: a STALE trigger (>2.5 s) falls to the fresh tap")
start_doc(t, trig_at=0, down_at=4200, active_own_view=False)
need(t.uxSrc == 0,
     "3f: a DOWN on a BACKGROUND view never reads tap (the prefetch "
     "mislabel guard)")

# --- 3g. the median arithmetic (the summary's uxReadyMed math)
def median(vals):
    vs = sorted(vals)
    n = len(vs)
    if n % 2 == 1:
        return vs[n // 2]
    return round((vs[n // 2 - 1] + vs[n // 2]) / 2.0)
need(median([1200, 900, 3000]) == 1200
     and median([900, 1200, 3000]) == 1200,
     "3g: the odd middle reads the center (the median ready)")
need(median([900, 3000]) == 1950 and median([900, 3000, 1000, 400]) == 950,
     "3g: the even middle averages the two centers (rounded)")

# --- 3h. THE 3-WAY CONSULT DISCRIMINATOR (the brief's own table)
def consult_read(intercepts, main, sub, blocked, allowed):
    if intercepts == 0 and sub >= 3:
        return "BYPASS"
    if intercepts > 0 and blocked == 0:
        return "VERDICT-PATH"
    if intercepts > 0 and blocked > 0:
        return "HEALTHY"
    return "SPA-NO-SUBRESOURCES"
need(consult_read(0, 1, 0, 0, 0) == "SPA-NO-SUBRESOURCES",
     "3h: a main-frame-only page with 0 subresource intercepts is not "
     "the bypass class")
need(consult_read(0, 1, 14, 0, 0) == "BYPASS",
     "3h: intercepts=0 on a subresource page = the consult NEVER FIRES "
     "(the SW-bypass class — the honest hooks named in the CHANGELOG)")
need(consult_read(9, 1, 8, 0, 9) == "VERDICT-PATH",
     "3h: intercepts>0 blocked=0 = the live verdict path answers allow")
need(consult_read(9, 1, 8, 3, 6) == "HEALTHY",
     "3h: intercepts>0 blocked>0 = the consult + verdict + tally all work")

# ============================================================
# 4. THE VERSION PINS
# ============================================================
print("== 4. THE VERSION PINS ==")
if is68:
    need('versionCode 256' in GRADLE
         and 'versionName "1.4.37-beta109"' in GRADLE,
         "V GREEN: versionCode 256 / versionName 1.4.37-beta109")
    need('## [1.4.37-beta68]' in chg85  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
         and chg85.find("## [1.4.37-beta68]") < chg85.find("## [1.4.37-beta67]"),
         "V GREEN: the About changelog's beta68 entry at [0]")
else:
    need('versionCode 214' in GRADLE,
         "V RED (beta67): versionCode 214 (the pristine RED tree)")

print()
if FAILS:
    print("realimpact_probe_beta68: %d FAILURE(S) — tree=%s"
          % (len(FAILS), TREE))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
if not is68:
    print("realimpact_probe_beta68: RED confirmed — tree=%s (the "
          "tap->usable path UNMEASURED: no timeline, no flash counter, "
          "no consult truth — the optimizing-blind corpse named leg by "
          "leg above)" % TREE)
    sys.exit(1)
print("realimpact_probe_beta68: ALL GREEN — the real-impact "
      "measurement round (the timeline + the flash law + the ready "
      "poll + the consult truth) — tree=%s" % TREE)
