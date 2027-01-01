#!/usr/bin/env python3
"""beta79_edits2.py — beta79_edits.py's tail (the follow-through after the
Appearance anchor's own assert catch: the class name is LightningFx.Sfx,
not Lightning.Sfx — the anti-recycle convention naming its own find). The
remaining blocks: the Appearance toggle (corrected anchor) + the version
pins + the About entry + the CHANGELOG section + the release.sh wiring."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLIED = []


def edit(path, old, new, tag):
    p = os.path.join(ROOT, path)
    src = open(p, encoding="utf8").read()
    n = src.count(old)
    if n != 1:
        print("ANCHOR FAIL [%s] %s: count=%d (expected 1)" % (tag, path, n))
        i = src.find(old[:60])
        print("  context: %r" % src[max(0, i - 80):i + 200] if i >= 0 else "  (anchor head not found)")
        sys.exit(1)
    open(p, "w", encoding="utf8").write(src.replace(old, new))
    APPLIED.append("%s @ %s" % (tag, path))
    print("  landed [%s] %s" % (tag, path))


AP = "app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java"
GRADLE = "app/build.gradle"
STRS = "app/src/main/res/values/strings.xml"
CH = "CHANGELOG.md"
REL = "scripts/release.sh"

# ---------------- 1. the Appearance toggle (the corrected anchor) ----------------
edit(AP,
     """        list.addView(rowWithSwitch("Lightning sound effects",
                "Ultra-low-volume synthesized feedback with the lightning animations (silent in DND)",
                com.bolt.browser.util.LightningFx.Sfx.enabled(this),
                on -> prefs.set("uiSounds", on)));
""",
     """        list.addView(rowWithSwitch("Lightning sound effects",
                "Ultra-low-volume synthesized feedback with the lightning animations (silent in DND)",
                com.bolt.browser.util.LightningFx.Sfx.enabled(this),
                on -> prefs.set("uiSounds", on)));
        // v1.4.37-beta79 (T2) — THE DIAGNOSTIC DIET's own switch: the
        // field-log round's instrument toggle (default OFF — the release
        // runs lean; ON re-arms the per-tap / per-nav measurement the
        // DevLog field reads ride: the touch-drop checks, the latency
        // probe, the frame sampler, the tail watcher, the loadslow
        // read). The functional legs (the dark probe, the media hook,
        // the keyboard-open repair) never rode the gate.
        list.addView(rowWithSwitch("Field diagnostics",
                "Measurement instrumentation for field-log rounds (tap checks, timing polls, frame sampling) — off for a leaner, faster release",
                prefs.diagInstrument(),
                on -> prefs.set("diagInstrument", on)));
""",
     "Appearance toggle row")

# ---------------- 2. the version pins ----------------
edit(GRADLE,
     """        versionCode 225
        versionName "1.4.37-beta78"
""",
     """        versionCode 226
        versionName "1.4.37-beta79"
""",
     "gradle version pins")

# ---------------- 3. the About entry at [0] ----------------
edit(STRS,
     """        <!-- v1.4.37-beta77 lands at [0]; the real 1.4.37 keeps its slide -->
        <item>1.4.37-beta78|Ad blocking was too aggressive last time: it cut real content.""",
     """        <!-- v1.4.37-beta79 lands at [0]; the real 1.4.37 keeps its slide -->
        <item>1.4.37-beta79|The progress bar ran twice on pages that keep loading content in the background after the page was already usable: the bar completed, then the background content\\'s progress re-lit it at a low width and it filled again. A completed bar now stays hidden for that page — one bar per page; the next navigation shows it normally. The heavy debugging instruments that pinpointed earlier issues (per-tap checks, per-page timing polls, per-request measurements) now default off for a leaner release build — a Field diagnostics toggle in Appearance turns them back on when a field log is needed. Requests whose host provably matches no filter rule now skip the full filter-verdict work entirely, cutting per-request overhead on clean content. Please re-run the Speedometer 3.1 test — the score should rise toward the browser\\'s real capability — and report how it looks.</item>
        <!-- v1.4.37-beta77 lands at [0]; the real 1.4.37 keeps its slide -->
        <item>1.4.37-beta78|Ad blocking was too aggressive last time: it cut real content.""",
     "About beta79 entry")

# ---------------- 4. the CHANGELOG section (FIRST) ----------------
edit(CH,
     """# Changelog

## [1.4.37-beta78] — 2026-12-25 (THE CONTENT-CUT REVERT + THE CONTENT-INTEGRITY PROBE — the beta76 ad-network over-block reverted: the cricinfo stories MUST load; the b64 guard fixed: the site-break probe verifies the ACTUAL content)""",
     """# Changelog

## [1.4.37-beta79] — 2026-12-25 (THE FINAL PERF ROUND: THE DOUBLE-BAR uxBarAt GUARD + THE DIAGNOSTIC DIET + THE CONSULT FAST-PATH — the last performance round, give-your-all)

versionCode 226 / "1.4.37-beta79". ONE beta (the brain's beta79 brief at
MAINTAINER aaf81bf — the FINAL perf round; the owner's beta78 field log:
scores 15.14 / 15.62 / 16.35; the content-cut FIXED — 'ux tail
host=cricinfo.com top=usestoryteller.com:sub:allowed x29 ... x11', the
stories load; the two remaining reports: "the double loading of the
progress bar still happens several times" + "Speedometer 3.1 score was a
measly 3.18"; the owner: "this will be the last performance round for
now so give your all").

FIELD-RECONCILIATION (the beta78 read): THE CONTENT-CUT FIXED (the
beta78 revert worked — the stories load; the honest trade: the finish
rides the stories' own tails now); THE DOUBLE BAR STILL (the content-cut
retry class is gone, but a SECOND progression remains: the subresource
re-show after the bar's usable completion); SPEEDOMETER 3.18 (the
systemic drag — the always-on instrumentation + the per-request consult
overhead; the renderer priority already correct: visible tab IMPORTANT
+ waive=false).

T1 — THE DOUBLE-BAR ROOT FIX (the anchored uxBarAt gap): the bar
completes at USABLE (completeLoadBar sets uxBarAt + hides), but the
page's CONTINUED subresource loading keeps firing sub-100
onProgressChanged ticks — the show site gated ONLY !(uxBarHop &&
barVisualHidden()) (the beta75/77 hop laws), never the COMPLETED bar —
so the ticks re-showed the strip at its low subresource width: the
owner's second progression, "several times". THE COMPLETED-BAR GUARD:
both show sites (the progress door + the start door, belt-and-braces)
skip the re-show/resize when the tab's uxBarAt != 0 — a completed bar
stays hidden until the next onPageStarted resets uxBarAt=0 (the next
fresh navigation shows it normally). The hop monotonic law (beta77)
stays for the in-flight hop. Behavioral probe: after the bar completes
at usable, a burst of sub-100 progress ticks does NOT re-show it (RED
on pristine beta78 — the bar re-shows / GREEN here).

T2 — THE DIAGNOSTIC DIET (the systemic Speedometer lever): the
beta70-78 measurement subsystems found their bugs, but their always-on
cost taxes every tap/nav/request on the 3 GB Helio G70. Prefs
diagInstrument() (default FALSE in release; an Appearance "Field
diagnostics" toggle for field-log rounds) now gates the
PURE-DIAGNOSTIC legs: the touch-drop ~800 ms check + the ~2400 ms
late window (the drop/input/synth LINES), the DOWN->first-frame
latency probe (a Choreographer post per DOWN), the per-gesture frame
sampler (tswipe + edgeNav + the scroll latch + the idle re-post), the
ad-tail settle watcher (the ~700 ms x5 polls), and the loadslow
resource-timing read (the per-finish evaluateJavascript). THE
FUNCTIONAL LEGS STAY (the named hands' split, on the record): the E2
dark verdict probe, the cosmetic injection, the media hook (+ its
click-counter arm — the beta74 keyboard-open repair's own safety
reads the counters; a counter-less repair would double-deliver), the
userscripts, the load-bar usable poll (uxPollBar) — and the beta74
KEYBOARD-OPEN CLICK GUARD itself: the __boltTD anchor read rides ONLY
the anchored class (the keyboard open at the DOWN) or a field round;
a kb=0 tap never pays a page-side readtrip in the lean release. The
cheap diag LINES (ux nav / load bar / net consult) stay. The release
runs LEAN. Measure the Speedometer delta — the field ask re-runs 3.1;
the win is claimed only if the score rises.

T3 — THE CONSULT FAST-PATH (the per-request overhead): in
shouldInterceptRequest, a request whose host is PROVABLY rule-free
returns null BEFORE the full verdict lookup + the loadslow ring
tracking + the DevLog ring write. THE SOUNDNESS FINDING (the hands'
correction of the brief's letter, on the record): a HOST-ONLY
pre-filter would be UNSOUND in the generic-rule world — a /path/
pattern rule can match ANY host — so FilterEngine.fastAllow re-runs
the engine's OWN probe legs (the AhoCorasick scan + the catch-all
regexes + the block bucket's host chain) and answers "provably
clean" only when ALL miss; a possible-match falls through to the full
verdict (THE BLOCK DECISION NEVER CHANGES). The owner's per-site
custom rules always fall through (their own priority surface). The
consult diet counters (consultNs/consultN/consultFast — atomics, never
the tally monitor) ride the timed region; the 'net consult' line at
finish gains avgNs= + fast= (the fast path must CUT the avg — the
proving line the field log reads).

THE FROZEN SET UNTOUCHED: the E2-default verdict-gate, the beta78
content-integrity revert (usestoryteller allowed — the stories load),
the beta77 monotonic hop bar + the mobile rewrite, the beta75
edgeNav observe-on-DOWN + the preconnect, the watchdog bar, the
ad-probe, the loadslow measure itself (gated for release, live on
field rounds), the renderer priority (already correct — no change),
the unclamped measurement layer. THE GATES: test_v1500 rung #171
(170 live before; counted from the run_gates extraction);
instant_load_probe_beta79 RED on the pristine beta78 worktree / GREEN
here (the transcript scripts/v1437b38/); repin_gates_1500 sweep
225->226; the FULL ladder + Robolectric + release.sh exit 0.

## [1.4.37-beta78] — 2026-12-25 (THE CONTENT-CUT REVERT + THE CONTENT-INTEGRITY PROBE — the beta76 ad-network over-block reverted: the cricinfo stories MUST load; the b64 guard fixed: the site-break probe verifies the ACTUAL content)""",
     "CHANGELOG beta79 section")

# ---------------- 5. the release.sh rung #171 wiring ----------------
edit(REL,
     """python3 scripts/test_v1499.py || { echo "ERROR: beta78 gate failed"; exit 1; }
mark gates
""",
     """python3 scripts/test_v1499.py || { echo "ERROR: beta78 gate failed"; exit 1; }
# v1.4.37-beta79 (rung #171 — 170 live before, counted from the run_gates
# extraction): THE FINAL PERF ROUND — T1 the COMPLETED-BAR guard (both bar
# show sites skip the re-show/resize when the tab's uxBarAt != 0 — the
# subresource re-show after the usable completion is dead; the next
# onPageStarted resets and shows normally) + T2 the DIAGNOSTIC DIET
# (Prefs diagInstrument default FALSE + the Appearance "Field diagnostics"
# toggle; the pure-diagnostic legs gated: the ~800/2400 ms touch-drop
# re-checks + the latency probe + the frame sampler + the tail watcher +
# the loadslow read; the functional legs stay: the E2 dark probe, the
# cosmetic injection, the media hook + click-counter arm, the userscripts,
# the load-bar usable poll, the beta74 keyboard-open repair — the DOWN
# read rides the anchored class only) + T3 the CONSULT FAST-PATH
# (FilterEngine.fastAllow — the engine's own probe legs re-run; a
# provably-clean host returns null before the verdict + the ring writes;
# the block decision never changes; the consult diet counters +
# the net-consult line's avgNs=/fast= read) + the frozen set (the E2
# default + the beta78 content-integrity revert + the monotonic hop bar +
# the mobile rewrite + the edgeNav observe-on-DOWN + the preconnect + the
# watchdog bar + the ad-probe + the unclamped measurement layer) + the
# version pins 226/1.4.37-beta79 + the About order + the RED transcript
# (scripts/v1437b38/) + the probe run.
python3 scripts/test_v1500.py || { echo "ERROR: beta79 gate failed"; exit 1; }
mark gates
""",
     "release.sh rung 171 wiring")

print()
print("beta79_edits2: %d blocks landed:" % len(APPLIED))
for a in APPLIED:
    print("  - " + a)
