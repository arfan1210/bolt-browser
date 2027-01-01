#!/usr/bin/env python3
# build_handback_beta67.py — writes HANDBACK.md from the live anchors (the
# seven-section law; beta67's round: the E2 lab-negative + the dedup).
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

BA = open(os.path.join(ROOT, 'app/src/main/java/com/bolt/browser/ui/BrowserActivity.java'), encoding='utf8').read()
WP = open(os.path.join(ROOT, 'app/src/main/java/com/bolt/browser/core/WebPool.java'), encoding='utf8').read()
TAB = open(os.path.join(ROOT, 'app/src/main/java/com/bolt/browser/core/Tab.java'), encoding='utf8').read()
FE = open(os.path.join(ROOT, 'app/src/main/java/com/bolt/browser/adblock/FilterEngine.java'), encoding='utf8').read()
SLICES = open('/tmp/hb_slices.txt', encoding='utf8').read()

def between(marker_a, marker_b):
    i = SLICES.find(marker_a)
    if i < 0: return "(missing)"
    j = SLICES.find(marker_b, i) if marker_b else len(SLICES)
    return SLICES[i:j].rstrip()

dedup_head = between("=== 3a THE DEDUP", "=== 3a-native-ARM ===")
dedup_native = between("=== 3a-native-ARM ===", "=== 3a-light-ARM ===")
dedup_light = between("=== 3a-light-ARM ===", "=== 3b THE IDLE WINDOW")
idle_win = between("=== 3b THE IDLE WINDOW", "=== 3c THE PER-TAB TALLY")
tally_tab = between("=== 3c THE PER-TAB TALLY", "=== 3d THE FAST LIGHT CORE")
tally_note = between("=== 3c note ===", "=== 3c reset ===")
tally_reset = between("=== 3c reset ===", "=== 3d THE FAST LIGHT CORE") if "=== 3c reset ===" in SLICES else ""
tally_reset = between("=== 3c reset ===", "\n=== 3d") if "=== 3c reset ===" in SLICES else "(see 3c)"
fast_core = between("=== 3d THE FAST LIGHT CORE", "=== 3d firstPaint ===")
firstpaint = between("=== 3d firstPaint ===", "=== 3d schedule-at-once ===")
sched_once = between("=== 3d schedule-at-once ===", "")

HB = """# HANDBACK.md — v1.4.37-beta67 (the brain's review channel)

ONE OWNER-BUNDLED BETA (the brain's beta67 brief, MAINTAINER c45588c —
THE EFFICIENCY ROUND; the owner's 16:35 beta66 field log: Via 32 s, Bolt
51 s — the per-page overhead is the gap, not the filter weight; the
owner: hunt the inefficiencies + the repetitions; vc214). THE LOOP LAW
(the owner's standing directive, MAINTAINER 9b5b3a4) governed the whole
round: plan first (the four targets, produced from the live tree +
MAINTAINER + the field log + the prompt), then produce, then review
cycles — the round's review cycles caught and fixed: the strings.xml
apostrophe (the compile leg caught it — the resource compiler's NPE),
the firstPaint/schedule RACE (a paint landing before the light load's
tail schedules wave 2 would have waited for the 45 s cap — closed on
BOTH halves: the latch always sets + scheduleHeavyWarm fires at once),
the sheet+walk re-assert gap (the light-confirm's walk-only re-assert
missed the sheet — the seed-guard's rare dark-doc-start skip had no
heal; the helper now carries sheet+fixes+walk), the probe's RED-tree
exit semantics (exited 0 on the pristine beta66 tree — the beta66
round's own corpse class, repeated and caught here BEFORE the ladder),
the sweep's SELF-TOUCH (repin_gates_1488 swept its own docstring — the
1444 law's never-touch-itself clause now rides the file), the pair-7
backslash-eating class (a triple-quoted pair literal parsed the \\\"
escapes away — the per-key builtinList re-point never fired until the
backslashes were doubled), the missing sweep paths (weight_probe_beta62
+ recovery_probe_beta66 + preset_probe_beta63 joined the extra list
after the ladder named them), the v1487 TAB NameError (a re-pointed pin
referenced a variable the old rung never defined), the v1398
seg-window class (the per-tab reset + the firstPaint hook rode the two
doors' heads — the UA-heal windows widen 6800->7600 + 1800->2600, the
UA heal itself unchanged), and the 18-rung cascade re-point family
(v1463-1474 + v1486's strip count 8->9; v1476-1480 + their
verdict/stability/depth probes re-pointed to the dedup markers with
dated notes). THE LAB was run FIRST on T1 and its negative decided the
headline's shape (below).

## (1) VERSION / IDs

PUBLISHED (v1.4.37-beta67, 2026-12-23): SOURCE release id 494542113 +
RELEASES release id 494542336, prerelease=true BOTH (PATCHED + verified
in-pipeline), dual-publish order SOURCE then RELEASES held; /latest
STAYS v1.4.36 (verified live in-pipeline: "LIVE OK [RELEASES /latest]:
stays on v1.4.36"); main UNMOVED — the owner's own 3db4439 rides
untouched at the remote tip (the release's main push was the verified
no-op: local main == remote main before the flow); the tag
v1.4.37-beta67 sits at the wip P2 head 3f33832 (pushed BEFORE the
release creation — the pipeline order), APK 2,672,312 B (< the
3,000,000 B law), cert bcd57eb4...8ae4 (keytool-verified with the
LEGACY store password FIRST — the THIRTEENTH straight round the legacy
value opens the store, the rotated file value stays stale; the CERT
fingerprint is the invariant), vc214 read from inside the
ANONYMOUSLY-downloaded published APK ("package: name='com.bolt.browser'
versionCode='214' versionName='1.4.37-beta67'", md5 0feaaa1e07dd... —
identical to the built artifact, byte-for-byte); secret_scan CLEAN
(tracked files + the release body — the HARD gate, in-pipeline);
downloads/ backups: Bolt-v1.4.37-beta67.apk/.zip +
bolt-wip-v1437-beta67-p1.bundle + beta67-p1-uncommitted.patch +
bolt-wip-v1437-beta67-final.bundle + beta67-full.patch. THE CHAIN:
CHANGELOG-FIRST (the beta67 entry, committed with P1) + e383402 (P1
the four targets' code + the version pins, compile leg green BEFORE the
push, APK 2,672,312 B, cert verified, vc214 read from inside the built
APK) + 3f33832 (P2 the gate/probe/sweep/rung, the TAG head) + the
MAINTAINER record + this handback. Ladder 159 rungs ALL GREEN (#159
test_v1488, counted from the run_gates extraction — 158 verified live
at round start; the one-pass transcript rides scripts/v1437b26/
ladder_159.txt: 159 PASS / 0 FAIL); the Robolectric suite 97/0/3 (the
transcript rides scripts/v1437b26/robolectric.txt; the suite initially
read 97-FAILED after the sandbox recycle — the robolectric-deps
symlink was missing with the /tmp tree, restored from
/tmp/my-project/robolectric-deps; the workerMain wipe (MAINTAINER law
6) applied as belt-and-braces; the real root was the missing local
maven repo, not the stale worker).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

THE FOUR TARGETS, each root read from the live tree before any code:

T1 — THE DARK-ENGINE OVERHEAD (the headline): the per-nav cascade for a
CACHED verdict reads straight out of runWebDarkPass (BrowserActivity
~6336-6607 pre-round): the native-dark arm armed "dark settle-armed
(500ms)" + the settle re-probe + the 2.5 s heal; the light arm called
darkLightSettleArm — the observer + THREE Java re-probes (300/800/1500)
+ the settle + darkInvertNow's own 2.5 s late-flip — per doc, per SPA
nav (the owner's log: 'theme commit host=www.google.com' 8x + the
re-arm lines). THE E2 BAKE-OFF (the brief's own ask) went LAB-FIRST:
the lab could not engage the engine family AT ALL (see (6) — the
round's headline finding), so per the brief's own law ("SWAP ONLY IF
lab+device prove clean") THE SWAP DID NOT SHIP: setAlgorithmicDarkening
Allowed stays the beta40 opt-OUT (the ONLY setter call — the v1.3.91
ONE-ENGINE law holds; the v1.3.90/91 corpses stand unrebutted on
device). THE SHIPPED FALLBACK (the brief's named fallback): the SPA
repetition-dedup — a repeat visit with a STABLE cached verdict applies
the verdict directly + ONE confirm probe; the skip list (the
300/800/1500 probes, the 500 ms settle re-arm, the 2.5 s
late-flip/heal re-arms) retired for stable hosts; the theme-watch
observer KEPT (the brief's skip list names the timers, not the
observer); the pin's settle + the first-visit probe chain + the SPA
re-decide all whole.

T2 — THE CONSTRUCTION JANK: the beta66 touch gate read as `if
(touchLive)` in WebPool.refillNow — a gate on the INSTANT of the arm,
not a real idle window (the owner's log: 'take=hit' then 'webview=
door=spare' pairs — the 1.5 s arm landed between taps; NO
'deferred=touch' lines = the gate rarely engaged in the burst). THE
FIX: lastTouchAtMs stamped on BOTH edges (DOWN + UP/CANCEL — the lift
moment counts) + the refill requires ~1200 ms of true quiet (re-arm at
exactly the remaining window).

T3 — THE 0/0 TALLY: the counters were ACTIVITY-GLOBAL ints
(netTallyBlocked/netTallyAllowed on BrowserActivity) reset by EVERY
tab's onPageStarted (BrowserActivity ~14682 pre-round) — the
rapid-switch pattern (the owner's own test) read 0/0 on every page:
each finish was preceded by the NEXT start, zeroing the shared
counters between the counts and the read. The interceptor wiring
itself READ CORRECT (the early-exit allows + the verdict sites + the
tunnel-defer all carried noteNetTally; the adult-host leg was the one
missed count — fixed). THE FIX: the counters live on Tab (keyed by
tabOf(view)), reset at the tab's OWN start, read at the tab's OWN
finish — the race dies by construction.

T4 — THE 1.2 s LAUNCH PARSE: warmAsync's beta63 law (`!fast &&
!lightWarmStarted`) routed FAST to the single FULL load (~3 MB — the
owner's 'filters ready rules=64331 ms=1179' rode the launch critical
path, up from the beta64-era ~483 ms). THE FIX: fast runs the LIGHT
stage too (the Fast-4 legs INCLUDING agmobile — the named ~480 ms
core; ONLY easylist defers via addBuiltinJob's key-aware rule) and the
heavy wave fires on FIRST-PAINT (onFirstPaint from the commit door;
the 10 s idle timer RETIRED for every tier; the 45 s cap survives as
the no-page backstop only). The firstPaint/schedule race closed on
both halves (the loop's catch — see the header). The non-Fast
LIGHT_WAVE_MAX split byte-identical (frozen beta62). The fast-truth
catalog gate untouched (catalog + custom OFF fast — the parse SET
unchanged, only the TIMING moved).

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor slicing)

3a — the dedup branch head + the arms (BrowserActivity.runWebDarkPass's
cached branch):

""" + dedup_head + """

3a-native (the native-dark arm):

""" + dedup_native + """

3a-light (the light arm):

""" + dedup_light + """

3b — the real-idle refill window (WebPool):

""" + idle_win + """

3c — the per-tab tally (Tab fields + the note + the reset):

""" + tally_tab + """

""" + tally_note + """

""" + tally_reset + """

3d — the fast light core + the firstPaint wave (FilterEngine):

""" + fast_core + """

""" + firstpaint + """

""" + sched_once + """

## (4) THE RED->GREEN PROBE OUTPUT

efficiency_probe_beta67 (scripts/efficiency_probe_beta67.py; the
transcripts ride scripts/v1437b26/probe_red.txt + probe_green.txt):

RED on the pristine beta66 tree (the tag v1.4.37-beta66; exit 1 by
design — the beta66 round's own exit-semantics corpse class, caught
BEFORE the ladder this time):

    efficiency_probe_beta67: RED confirmed — tree=/tmp/b66t (the full
    cascade per cached verdict + the global tally + the touchLive-only
    gate + the 1179 ms launch parse — the beta66 inefficiencies named
    leg by leg above)

GREEN on the beta67 tree (exit 0) — the five legs: the E2 lab record
(the verdict.json negative + NO algorithmic-darkening ON arm shipped),
the dedup pins (the markers + the skip list), the per-tab tally (the
two-tab rapid-switch sim: the OLD global shape reads 0/0 after the
concurrent start — the owner's every-page 0/0; the PER-TAB shape reads
tab A's own 2/3 — the race dies by construction), the AD-PROBE (the
real fixtures: the light core ALONE blocks doubleclick.net —
peterlowe's host-root rule, the brief's own GUARD for the parse gap;
the FULL Fast set blocks googlesyndication.com — EasyList's
display-ad core), the idle-window sim (700 ms closes the gate, 1300 ms
runs, a finger down keeps +500), the parse-timing pins (the fast light
core + the firstPaint trigger + the cap backstop + the
paint-before-schedule latch).

The E2 LAB record (scripts/efficiency_lab_beta67.py; the transcript +
verdict.json ride scripts/v1437b26/): playwright chromium-1200 =
Chromium 143.0.7499.4; the arms BASE / E1 (the REAL extracted
darkFallbackCss sheet) / E2 (the WebContentsForceDark flag family):
E1 darkened the light page (lum 248.9 -> 30.8) as designed; E2 read
rgb(255,255,255) — UNTOUCHED — under EVERY flag shape
(--enable-features=WebContentsForceDark, + --force-dark-mode,
WebContentsForceDark:simple, over real http AND data origins, headless
AND headed under a real Xvfb display). The binary carries the strings
(WebContentsForceDark, webkit.webprefs.force_dark_mode_enabled) but the
wiring is an ANDROID-WEBVIEW-ONLY code path in the modern tree.

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

The next field log should read:
- THE DEDUP AT WORK: 'dark dedup host=<h> verdict=light|native-dark
  engine=filter' once per host per session — and the CASCADE lines
  GONE for repeat hosts (no 'settle-armed', no 'watch-arm', no
  'settle-force', no 'late-flip' on a stable host's repeat docs; the
  first-visit keeps them — the verdict is born under the full frozen
  machinery). Per repeat doc: the seed (doc-start) + the observer +
  ONE confirm eval (the ~500 ms class) — the per-page overhead the
  stopwatch needed.
- THE IDLE WINDOW: 'web pool refill deferred=idle window=<ms>' once
  per burst; 'main spike=' ABSENT (its absence is the fix's own
  proof); 'touch latency=' absent on healthy pages.
- THE TALLY: 'net tally host=<base> blocked=<n> allowed=<n>
  bytesBlocked=<n>KB(est)' with REAL numbers on ad-heavy pages from
  the first ad page on (the light core covers doubleclick; the full
  set lands at firstPaint). If a page still reads blocked=0 allowed=0
  in a SINGLE-TAB session, that is the consult-path question the brief
  named — bring the log line (the probe's fixture says the rules ARE
  there; a live zero would name the runtime consult, not the set).
- THE PARSE: 'filters ready rules=12003 ms=~480 stage=light
  preset=fast' AT LAUNCH (the light core — the launch is back to the
  ~480 ms class) + 'filters heavy warm fire trigger=firstPaint' at the
  first navigation + the FULL 'filters ready rules=64331 ... el=56153'
  line at the parse's end (the beta66 shape, off the launch path).
- THE STOPWATCH: the per-nav finish line (finish= ~1-2 s was already
  Via-class; the cumulative gap was the cascade — its removal is the
  lever this round shipped); the summary fps>=55 (the beta61 envelope).
- THE KEPT LEGS: 'startup webview api=removed', 'take=hit want=light',
  the instant-seed line, the deferred restore, the preconnect.

ACCEPTANCE (the owner's RMX2020): the stopwatch closes on Via; the
dropped taps stop; the launch reads ~480 ms; the per-tab tally proves
the ads blocked in numbers; the scroll stays fps>=55; the dedup's
named trade (a wrong verdict heals one document late, never the
cascade's juggle) is the honesty line — the field log names it if it
ever bites.

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

THE HEADLINE DISAGREEMENT WITH THE BRIEF'S EXPECTATION (evidence in
hand): the brief asked for the E2 gated-native-darkening bake-off
"lab-first, swap only if lab+device prove clean" — the LAB LEG FAILED
STRUCTURALLY, not the engine: Chromium's WebContentsForceDark family
is unreachable on the desktop playwright build (the full flag matrix +
the binary-string evidence above). The desktop lab CANNOT prove
image-intactness or no-double-dark for the WebView-159 class — so the
swap's lab precondition is UNSATISFIABLE from this sandbox, and the
v1.3.90/91 field corpses (image inversion, double-dark) stand
unrebutted. Per the brief's own law the swap did not ship and the NAMED
fallback (the SPA repetition-dedup) did. IF THE BRAIN WANTS E2 BACK:
the honest protocol is a DEVICE-side leg — a debug-build toggle the
owner flips for a ten-minute read (images intact, no double-dark, no
flash on 2-3 known sites under the verdict gate), or an
Android-WebView-class CI environment. The decision record rides
MAINTAINER + this file + the lab transcript.

THE SECOND DISAGREEMENT (a reading, named): the brief's T1 fallback
said "apply directly + ONE confirm probe, skip the
300/800/1500+500+2.5s" — I kept the theme-watch JS OBSERVER (not on
the skip list, and it is the chess.com corpse's killer) and the PIN's
settle leg (byte-identical). The skip list is otherwise exact. The
flip gates keep their hysteresis at DOCUMENT rate (a lone disagreeing
confirm holds; the next document's confirm decides) — the google
juggle's own medicine, healing one document late at worst.

THE UNFORESEEN (each caught by the loop, fixed before the push):
(1) the firstPaint/schedule race (the 45 s-delay corpse class — closed
on both halves); (2) the sheet+walk re-assert gap (the seed-guard's
rare dark-doc-start skip had no heal under a walk-only confirm — the
helper now re-asserts sheet+fixes+walk, no late-flip); (3) the
Robolectric suite's 97-fail recycle state (the robolectric-deps
SYMLINK was the real root — restored from /tmp/my-project; the
workerMain wipe applied as belt-and-braces per the law); (4) the
sweep's self-touch + the backslash-eating pair class + the three
missing probe paths (the pair-review-before-pass-2 caught all three);
(5) the v1487 TAB NameError (the re-pointed pin referenced a variable
the old rung never defines); (6) the v1398 window class (the doors'
heads grew — the UA-heal windows widened with dated notes, the heal
itself unchanged); (7) the 18-rung cascade re-point family — the
biggest ladder surgery of the round (the beta56-60 rungs + their three
probes pin the retired cached-branch internals; each re-pointed to the
SURVIVING law shapes — the settle arm keeps the first-visit/capability
legs; the dedup owns the stable door — every dated note says so).

THE STANDING HONESTY NOTES: the tally's bytesBlocked= stays the 48
KB/request conservative ESTIMATE (the true bytes are unknowable without
fetching); the lab's E1 control arm inverts the image region WITHOUT
the JS walk (the CSS alone is not the engine — the walk pins the
photos; the app's full E1 carries it at the confirm leg).

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta68 (the brain's own list): THE ELEMENT PICKER (the manual-dark
  fixes' UI sibling — the site sheet's Dark fixes editor + a pick
  element flow).
- THE E2 DEVICE LEG (the bake-off's honest continuation): a
  debug-build toggle for the owner's ten-minute device read — images
  intact, no double-dark, no flash on 2-3 known sites under the verdict
  gate — BEFORE any swap talk resumes. NOT in beta68 without the
  brain's own brief.
- The diagnostics round (the standing queue) + the element picker ride
  the brain's roadmap; the switch-snap budget + the bar-inset cover
  law stay deferred (the brain's own note).
- IF the field log reads a SINGLE-TAB 0/0 tally page: pin the consult
  path live (the probe's fixture says the rules are there — a live
  zero names the runtime consult, not the set).
- IF the first ad page's subresources beat the firstPaint parse (the
  GUARD's race): the light core's host-root coverage is the named
  cover; a slow first page + a fast user is the edge — the field log
  will name it if it ever bites.
"""

open(os.path.join(ROOT, 'HANDBACK.md'), 'w', encoding='utf8').write(HB)
print("HANDBACK.md written: %d chars" % len(HB))
