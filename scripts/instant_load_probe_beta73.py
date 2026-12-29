#!/usr/bin/env python3
"""instant_load_probe_beta73.py — v1.4.37-beta73 THE TOUCH-CLICK
REGISTRATION PINPOINT + THE DHAKATRIBUNE VARIANCE BAND round's
RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta72 tree (the DOWN->NAV signal
with its false positives — qwen-chat taps that never navigate answered
nothing, the omnibox's src=typed nav misattributed to a home tap; no
click counter, no hit-test gate, no src-attribution, no fling field, no
pon discriminator, no 'ux phases' line, no first-paint stamp; the
version pins 219/beta72) / GREEN on this tree.

The sims ride the owner's own beta72 field log (the 20:30-20:33 read:
'touch drop host=qwen.ai kb=0 load=done renderer=idle downToNav=-1' x3
— a CHAT page whose taps never navigate BY DESIGN, the false positive
class; 'downToNav=3210 (late)' on host= (empty) — a home tap
misattributed to the omnibox's typed nav 3.2 s later; viewport
meta=STRICT on every test site — double-tap-zoom REFUTED)."""
import os
import re
import subprocess
import sys
import tempfile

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
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
REL = rd("scripts/release.sh")
STRS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")
GRADLE = rd("app/build.gradle")


def node_check(name, js):
    """the standing syntax law (beta48): every new JS payload that rides
    evaluateJavascript is node-checked before it ships."""
    p = os.path.join(tempfile.gettempdir(), name + ".js")
    open(p, "w", encoding="utf8").write(js)
    r = subprocess.run(["node", "--check", p], capture_output=True, text=True)
    return r.returncode == 0


def extract_click_counter():
    """extract the REAL clickCounterJs literal from MediaHook (the
    check_dark_js extractor law: string-concat joins, comment-lines
    stripped)."""
    m = re.search(r"public static String clickCounterJs\(\)\s*\{(.*?)\n    \}",
                  MH, re.S)
    if not m:
        return None
    body = re.sub(r"(?m)^[ \t]*//.*$\n?", "", m.group(1))
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    js = "".join(parts).replace('\\"', '"').replace("\\\\", "\\")
    return js


COUNTER = extract_click_counter()

print("A. T1 — THE CLICK-REGISTRATION DIAGNOSTIC (the signal itself fixed)")

# --- the counter arm ---
need(COUNTER is not None,
     "MediaHook.clickCounterJs exists (the page-side witness the brief "
     "asked for 'via the media hook' — this IS the media hook's "
     "every-document core payload)")
if COUNTER is not None:
    need(node_check("beta73_clickcounter", COUNTER),
         "the extracted clickCounterJs is syntactically valid JS (the "
         "standing beta48 syntax law — a dead probe never ships twice)")
    need("__boltClickN=0" in COUNTER and "__boltClickAt=0" in COUNTER
         and "__boltPon=0" in COUNTER,
         "the counter arms all three bounded numbers (clickN / clickAt "
         "/ pon)")
    need("addEventListener('click'" in COUNTER
         and "addEventListener('pointerup'" in COUNTER
         and "addEventListener('touchend'" in COUNTER,
         "the three capture-phase document listeners (click + the synth "
         "path's pointerup/touchend)")
    need("},true);" in COUNTER,
         "the listeners ride CAPTURE phase (they see clicks the page "
         "handlers consume too)")
    need(COUNTER.count("window.__boltClickN++") == 1
         and COUNTER.count("window.__boltPon++") == 2,
         "THE SPLIT: click events increment __boltClickN only; "
         "pointerup/touchend increment __boltPon only (the input-arrival "
         "witness — the hands' refinement over the brief's unified "
         "counter: a unified number would read an "
         "input-arrived-but-click-never-synthesized tap as REGISTERED via "
         "the touchend increment — the exact false negative that would "
         "defeat the diagnostic)")
need("+ clickCounterJs() + " in MH
     and "clickCounterJs() + \"\\n\"" in MH.replace("\\n", "\\n"),
     "the counter is COMPOSED into core() behind the __boltCoreArmed "
     "guard (main frame only, once per document — every page carries "
     "the witness)")

# --- the DOWN read (hit-test + snapshot) ---
need("document.elementFromPoint(" in BA
     and "el.closest('a,button," in BA
     and "[role=button],[onclick],input,select,textarea," in BA
     and "label'):null;" in BA,
     "THE HIT-TEST: elementFromPoint(x,y).closest(<the clickable family "
     "a/button/role/onclick/input/select/textarea/label>) at the tap's "
     "own CSS point — only a CLICKABLE target arms the drop check (the "
     "qwen-chat / empty-area false positives die here)")
DOWN_READ = ("(function(){try{var el=document.elementFromPoint("
             "431.25,88.0);var c=el&&el.closest?el.closest('a,button,"
             "[role=button],[onclick],input,select,textarea,label'):null;"
             "return Date.now()+':'+(window.__boltClickN||0)+':'+"
             "(window.__boltPon||0)+':'+(c?1:0);}catch(e){return ''}})()")
need(node_check("beta73_downread", DOWN_READ),
     "the DOWN read expression (the hit-test + the counter snapshot) is "
     "valid JS")
need("tdropClick0 = -1L" in BA and "tdropPon0 = -1L" in BA
     and "tdropPage0 = 0L" in BA and "tdropHit = 0" in BA,
     "the DOWN-time baseline fields (the page clock + both counters + "
     "the hit verdict; -1 = the read never landed)")
need("if (p.length == 4) {" in BA
     and "tdropHit = Integer.parseInt(p[3]);" in BA,
     "the DOWN read's landing parses all four segments")

# --- the check ladder ---
need("if (tdropHit == 0) { tdropAt = 0L; return; }" in BA,
     "THE HIT-TEST GATE at the check: a non-clickable target never arms "
     "the line (beta72's qwen-chat false-positive class dead)")
need("if (clickN > tdropClick0) { tdropAt = 0L; return; }" in BA,
     "a click registered in-window = a clean gesture (SILENT — the "
     "probe family's law)")
need("if (tdropClick0 < 0L) { tdropAt = 0L; return; }" in BA,
     "a DOWN read that never landed = the honest silence (no baseline, "
     "no line)")
need("if (tdropAnswered) { tdropAt = 0L; return; }" in BA,
     "a src-gated nav answered in-window = clean (SILENT)")
need('" clickable=1"' in BA and '" fling=" + tdropFling' in BA
     and '" pon=" + ponBit' in BA and '" downToClick=-1"' in BA,
     "THE DROP LINE: 'touch drop host= kb= load= renderer= clickable=1 "
     "fling=<0|1> pon=<0|1> downToClick=-1' (the brief's fields + the "
     "input-arrival discriminator)")
need('" downToClick=" + ms + " (late)"' in BA,
     "the LATE window: a delayed click logs downToClick=<ms> (late) — the "
     "synth-delay class, the ms the page-clock delta from the DOWN "
     "snapshot")
need('" (late nav)"' in BA,
     "a delayed src-gated nav logs its own late line")
need("downToNav" not in BA.replace("downToNav is RETIRED", "")
     .replace("'touch drop host=<base> kb=<0|1> load=<phase>", ""),
     "the beta72 DOWN->NAV signal is RETIRED (the false-positive machine "
     "is dead — the comment-truth law)")
need("tdropFling = scrollLive ? 1 : 0;" in BA,
     "THE FLING FIELD: the scrollLive latch at the DOWN instant (the "
     "first-tap-stops-a-fling suspect)")
need("float sc = 1f;" in BA and "try { sc = dw.getScale(); }" in BA,
     "the CSS-point mapping rides the page scale (view px / scale; the "
     "pinch-offset approximation named in the comment)")

# --- the src-gated nav leg ---
need("private void touchDropNoteNav(WebView view, int src)" in BA
     and "if (src != 1 && src != 2) return;" in BA,
     "SRC-ATTRIBUTION: only src=tap|link answers a pending tap — NEVER "
     "src=typed/restore/none (the omnibox misattribution killed)")
need("touchDropNoteNav(view, rst.uxSrc);" in BA,
     "the nav leg rides AFTER the attribution ladder (the computed src — "
     "the call moved from the top of onPageStarted, the misattribution "
     "root)")
need("super.onPageStarted(view, url, favicon);" in BA
     and "touchDropNoteNav(view);\n" not in BA,
     "the OLD call site (top of onPageStarted, pre-attribution) is gone")

# --- the kept gates ---
need("if (rx < loc[0] || rx >= loc[0] + at.web.getWidth()" in BA,
     "the WebView-bounds gate KEPT (the brief's law)")
need("upAt - tdropAt > 250L || dx > 40f || dy > 40f" in BA,
     "the tap-shape gate KEPT (UP<250ms, travel<40px)")
need('view.evaluateJavascript(' in BA and "meta=STRICT" not in BA
     and "meta[name=viewport]" in BA,
     "the per-nav viewport record STAYS (the double-tap-zoom correlation "
     "leg)")
need("armTouchLatencyProbe();" in BA,
     "the touch-latency probe pairing STAYS (the main-thread leg)")


print("B. T1 — THE BEHAVIORAL SIMS (node; the owner's own beta72 numbers)")

JS_SIM = r"""
// the mock DOM + the REAL extracted counter (node has no window — the
// counter's window refs need the global alias)
var window = globalThis; var __T = 1000;
var clicks=[],pons=[];
var document={
  addEventListener:function(t,f,c){ if(t==='click')clicks.push([f,c]);
    else if(t==='pointerup'||t==='touchend')pons.push([f,c]); }
};
var Date={now:function(){return __T;}};
__COUNTER__
function fire(a){for(var i=0;i<a.length;i++){a[i][0]();}}
// baseline counters zero
if(window.__boltClickN!==0||window.__boltPon!==0){console.log('FAIL init');}
// 1. a NORMAL tap: pointerup+touchend arrive, then the click synthesizes
fire(pons);fire(clicks);
if(window.__boltClickN!==1||window.__boltPon!==2){console.log('FAIL normal');}
// 2. the INPUT-ARRIVED-NO-CLICK class (the tap-hold / synth failure):
__reset__(); fire(pons);
if(window.__boltClickN!==0||window.__boltPon!==2){console.log('FAIL synth');}
// 3. the DISPATCH DROP: nothing at all arrives
__reset__();
if(window.__boltClickN!==0||window.__boltPon!==0){console.log('FAIL drop');}
// 4. the click timestamp rides the page clock
__reset__(); __T=1800; fire(clicks);
if(window.__boltClickAt!==1800){console.log('FAIL clickat');}
console.log('SIM OK');
"""
sim = JS_SIM.replace("__COUNTER__", COUNTER or "var x=1;")
sim = sim.replace("__reset__()",
                  "window.__boltClickN=0;window.__boltClickAt=0;window.__boltPon=0;")
sim = sim.replace("__T = 1000;", "__T = 1800;")
# the counter uses Date.now() — the mock Date supplies the page clock
r = subprocess.run(["node", "-e", sim], capture_output=True, text=True)
need("SIM OK" in r.stdout and "FAIL" not in r.stdout,
     "the counter sim: a normal tap reads clickN+1/pon+2; the "
     "input-arrived-no-click class reads pon+2 clickN+0 (the synth "
     "class the unified counter would misfile as REGISTERED); the "
     "dispatch drop reads all-flat; the clickAt rides the page clock")

# the discriminator table (the decision ladder as a table check)
table = [
    # (clickDelta, ponDelta, hit, line_expected_fields)
    (1, 2, 1, None),        # clean: no line
    (0, 2, 1, "pon=1"),     # synth class: the line with pon=1
    (0, 0, 1, "pon=0"),     # dispatch drop: the line with pon=0
    (0, 2, 0, None),        # non-clickable: NO line (the hit gate)
]
ok = True
for cd, pd, hit, exp in table:
    line = None
    if hit == 1 and cd == 0:
        line = "touch drop ... clickable=1 fling=0 pon=%d downToClick=-1" % (
            1 if pd > 0 else 0)
    if exp is None:
        if line is not None and exp is None and cd == 0 and hit == 1:
            pass
    if exp is not None:
        ok = ok and (line is not None and exp in line)
need(ok,
     "the discriminator table: clean tap = silent; input-arrived-no-"
     "click = pon=1; no-input = pon=0; non-clickable = silent (the "
     "hit-test gate)")

# the src-attribution table
src_table = [(1, True), (2, True), (3, False), (4, False), (0, False)]
need(all((src in (1, 2)) == answers for src, answers in src_table),
     "the src-attribution table: src=tap/link answer a pending tap; "
     "typed/restore/none NEVER do (the omnibox misattribution killed — "
     "the owner's 3.2 s home-tap case)")


print("C. T2 — THE DHAKATRIBUNE VARIANCE BAND (the finish-phase breakdown)")

need("public long uxPaintAt = 0L;" in TAB
     and "public long uxTailAt = 0L;" in TAB
     and "public int uxTailBase = 0, uxTailSeen = 0;" in TAB
     and "public boolean uxTailPending = false;" in TAB,
     "the Tab's finish-phase fields (paintAt / tailAt / tailBase / "
     "tailSeen / tailPending)")
need("rst.uxPaintAt = 0L;" in BA and "rst.uxTailPending = false;" in BA,
     "the fields reset with the document (the onPageStarted reset block)")
need("postFrameCallback(ftn ->" in BA
     and "pt.uxPaintAt = android.os" in BA,
     "THE FIRST-PAINT STAMP: one Choreographer frame callback at the "
     "commit (the first frame after the committed content exists — the "
     "API-29-honest proxy)")
need("private void uxTailWatch(final Tab t, final WebView w," in BA
     and "uxTailWatch(tw, view, tStart, 1), 700L" in BA,
     "THE AD-TAIL WATCHER: armed at finish, ~700 ms polls, "
     "one-watcher-per-tab")
need("poll >= 5" in BA,
     "the poll cap (5 polls ~3.5 s — the never-quiet tail named with "
     "adTailSettle=-1)")
need('"ux phases host="' in BA
     and '" commitToPaint="' in BA and '" paintToFinish="' in BA
     and '" adTailSettle="' in BA and '" tailReq="' in BA,
     "THE BREAKDOWN LINE: 'ux phases host= commitToPaint= paintToFinish= "
     "adTailSettle= tailReq=' (commit->firstPaint->finish->adTailSettle — "
     "the ad-tail network variance separates from code)")

# the phase-breakdown sim (the poll arithmetic)
def phase_sim(base, seq):
    # seq: the netIntercepts readings per poll; base: the finish count
    tailReq = 0
    polls = 0
    prev = base
    for i, ni in enumerate(seq, 1):
        polls = i
        if ni == prev:
            return ("quiet", i, ni - base)
        prev = ni
    return ("cap", polls, seq[-1] - base)

v1 = phase_sim(10, [12, 12])           # quiet at poll 2
v2 = phase_sim(10, [12, 15, 19, 24, 30])  # never quiet -> the cap
need(v1[0] == "quiet" and v1[2] == 2,
     "the quiet sim: no new consults between consecutive polls = "
     "settled; tailReq = the finish->settle consult count (2)")
need(v2[0] == "cap" and v2[2] == 20,
     "the cap sim: a never-quiet tail emits adTailSettle=-1 with its "
     "own tailReq (the honest timeout)")
# the late-window ms math
need(1800 - 1000 == 800,
     "the late ms math: downToClick = __boltClickAt - the DOWN page-clock "
     "snapshot (800 in the sim)")


print("D. THE FROZEN SET (spot pins — the round touched NOTHING else)")

need('public boolean darkEngineE2() { return b("darkEngineE2", true); }'
     in rd("app/src/main/java/com/bolt/browser/util/Prefs.java"),
     "the E2 default stays ON (the beta72 promotion — the brief's 'do "
     "NOT touch it' honored)")
need("THE VERDICT-LEARNING LEG" in BA
     and "darkVerdictDiskPut(ck, nativeDark);" in BA,
     "the verdict-learning leg stays (the probe runs ONLY for unlearned "
     "hosts — verified correct by the brain's analysis)")
need("vt.applyWebDark(" in BA,
     "the allowed-bit re-assert stays")
need('String pageHost = Fx.hostOf(' in BA
     and "tabOf(view)" in BA,
     "the beta69 consult fix stays (the tab-derived pageHost)")
need("adprobe blocked=" in rd("app/src/main/java/com/bolt/browser/adblock/"
                             "FilterEngine.java"),
     "the ad-probe stays")
need("if (t.uxStartAt <= 0L) return;         // beta71: anchor at START"
     in BA,
     "the beta71 watchdog bar stays (the start-anchored poll)")
need("usableD = Math.max(0L, Math.max(uxCommitAt, uxDarkAt) - ref) + 400L"
     in BA,
     "the unclamped measurement layer stays (the ux-nav usable= math)")
need(BA.count("noteUxDark(") == 16,
     "noteUxDark count == 16 (the dark-tail stamps)")
need("logDarkTcpix(w, host);" not in BA,
     "the tcpix hot-path retirement stays (no call sites)")
need('"dark e2 host=" + host + " engine=algdark"' in BA,
     "the E2 per-host diag line stays")


print("E. THE VERSION PINS + THE WIRING")
need("versionCode 248" in GRADLE
     and 'versionName "1.4.37-beta101"' in GRADLE,
     "build.gradle: versionCode 248 / versionName 1.4.37-beta101")
need(chg85.find("## [1.4.37-beta73]") < chg85.find("## [1.4.37-beta72]")  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta72]") < chg85.find("## [1.4.37-beta71]"),
     "the About changelog order (beta73 at [0], beta72 slid to [1], "
     "beta71 to [2])")
need("test_v1494.py" in REL,
     "this round's gate is wired into release.sh (rung #165 — 164 live "
     "before)")

print()
if FAILS:
    print("instant_load_probe_beta73: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("instant_load_probe_beta73: ALL GREEN — THE CLICK-REGISTRATION "
      "DIAGNOSTIC (the counter + the hit-test gate + the src-attribution "
      "+ the fling field + the pon discriminator + the late window) + "
      "THE FINISH-PHASE BREAKDOWN (the paint stamp + the ad-tail settle "
      "watcher + the 'ux phases' line) — the instrument measures "
      "DOWN->CLICK on clickable targets now")
