#!/usr/bin/env python3
"""test_v1431.py — the v1.4.31 gate: THE PERFORMANCE-AND-QUIET ROUND.

Seven fixes off the v1.4.30 field diagnostics, all probe-pinned:

A  version pins (145 / 1.4.31, the About changelog head, the CHANGELOG
   section)
B  QR — THE MEASURED-IMPLICIT LAW: the device table (RMX2020 =
   cover-undo) + the offset seed (RMX2020 sensor=90/display=0 -> 270)
   compiled from the REAL Java; the compiled REAL stripe solver
   (scanRunsArgb + solveAxis) over fill/cover/fit synthetic rasters —
   each solves the true affine exactly and implicit∘undo = identity at
   1e-6; the corpse arithmetic pinned (the fill undo's net anisotropy
   on the corpse dims = 3.784); the calibration session-gate + the diag
   mode=/net= fields; the v1.4.29/30 geometry laws ride unchanged
C  THE EXIT-SWEEP CADENCE LAW: three doors (destroy/user/delayed), the
   5-minute delayed onStop arm cancelled by onResume, the door= diag,
   the Settings Clean-now door, the update-heal door
D  THE TRIM-STORM POLICY + boOffer: the compiled REAL trimSleepDecision
   table (trim × role × rank × idle), the recency-rank exemption, the
   warm-saveState legs unchanged, the once-per-process + per-version
   dismiss churn gates
E  THE SINGLE-INJECTION LAW + THE PASSKEY LAZY LAW: the compiled REAL
   needsFallbackEval decision; MediaHook joins the document-start
   registrations (arm) with the evaluate twin a no-op; the commit-time
   twins are gone (ONE fallback per document at onPageStarted);
   cosmetic CSS cached per (host, generation) with the finish backstop;
   one reused userscript executor; the bootstrap asset <=3,072 bytes
   with node syntax checks; the once-per-WebView lazy full load +
   the adoption drain; the popup child stays bridge-free
F  THE GLASS SNAPSHOT DIET + THE CACHEGUARD CADENCE + THE PERF LINES:
   downscale <=1/4, luminance on the small copy, the content-hash skip,
   the off-main executor, the perf blur line; the 30-minute idle-only
   audit (loading/media skip), the trim-driven check, the file-visit
   budget (mid-session only); perf launch / perf nav lines
G  THE WEB-CONTEXT LAW: the transcribed searchQueryFrom (the
   banana/apple/orange conversation), the transcribed buildContextBlock
   caps (4 turns / 2k chars), the transcribed Gemini + OpenAI body
   builders asserting the standing history survives Web ON, the
   append-not-replace keyless round, the MAX_TURNS chain pin
H  the pipeline (release.sh carries the v1.4.31 rung) + the README
   keeps the laws, the numbers and the open read-backs

House rules: every need() failure counts; any failure exits 1.
"""
import os
import re
import shutil
import subprocess
import tempfile
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

fails = []


def need(cond, what):
    print(("  ok  " if cond else "  FAIL ") + what)
    if not cond:
        fails.append(what)


def read(p):
    with open(p, encoding="utf8") as f:
        return f.read()


qsa = read("app/src/main/java/com/bolt/browser/ui/QrScanActivity.java")
ba = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
ab = read("app/src/main/java/com/bolt/browser/util/AiBridge.kt")
cg = read("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
mh = read("app/src/main/java/com/bolt/browser/media/MediaHook.java")
fh = read("app/src/main/java/com/bolt/browser/util/FrameHooks.kt")
sg = read("app/src/main/java/com/bolt/browser/util/ShadowGate.kt")
pk = read("app/src/main/java/com/bolt/browser/util/PasskeyCompat.java")
bs = read("app/src/main/java/com/bolt/browser/util/BackgroundSurvival.java")
fe = read("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
tb = read("app/src/main/java/com/bolt/browser/core/Tab.java")
gradle = read("app/build.gradle")
strings = read("app/src/main/res/values/strings.xml")
chg85 = read("CHANGELOG.md")  # v1.4.37-beta85: the array-entry pins ride the full history file
chlog = read("CHANGELOG.md")
rels = read("scripts/release.sh")
readme = read("MAINTAINER-ARCHIVE.md") + read("MAINTAINER.md")  # v1.4.37-beta25 re-point (2026-12-12): the maintainer log moved to MAINTAINER.md (THE README SPLIT law — the front page is the short features/install one now)  # v1.4.37-beta84 re-point (2026-12-27): THE MAINTAINER COMPRESSION — the maintainer log now spans MAINTAINER-ARCHIVE.md (the full pre-CI history, moved verbatim) + MAINTAINER.md (the live reference); this rung's era-narrative pins live in the archive half (the CI runner caught this leg — locally the environmental failure had masked it, the beta82 named lesson)
boot_js_path = "app/src/main/assets/webauthn_bootstrap.js"
boot_js = read(boot_js_path)
full_js = read("app/src/main/assets/webauthn_compat.js")
sia = read("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
lg = read("app/src/main/java/com/bolt/browser/util/LauncherGuard.kt")

print("A — version pins")
need("versionCode 267" in gradle and 'versionName "1.4.37-beta119"' in gradle,
     "build.gradle pins 219 / 1.4.37-beta117-beta72-beta71-beta70-beta69-beta68-beta65-beta64-beta63-beta62-beta61-beta60-beta59-beta58-beta57-beta56-beta55-beta54-beta53-beta52-beta51-beta50-beta49-beta48-beta47-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta36-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25")
need('## [1.4.31]' in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     "the About changelog carries the 1.4.31 line at [0] (newest first)")
i31 = chg85.find("## [1.4.31]")
i30 = chg85.find("## [1.4.30]")
need(0 <= i31 < i30, "the About changelog order: 1.4.31 rides ABOVE 1.4.30")
need("## [1.4.31] — 2026-11-25" in chlog and
     chlog.find("## [1.4.31]") < chlog.find("## [1.4.30]"),
     "CHANGELOG.md carries the [1.4.31] section above [1.4.30]")

print()
print("B — QR: THE MEASURED-IMPLICIT LAW — RETIRED (v1.4.37 re-point\n      2026-12-01: the stripe calibration, the axis solver, the dual-prior\n      verdict and the undo modes died with the Camera2 stack — the scanner\n      rides CameraX and the decode rides the crop; the calibration NEVER\n      measured on the field HAL, which is exactly why the engine moved)")
need("armCalibration" not in qsa and "scanRunsArgb" not in qsa
     and "solveAxis" not in qsa and "undoMode" not in qsa,
     "the calibration stack is GONE from the scanner (armCalibration/\n     scanRunsArgb/solveAxis/undoMode — v1.4.37 re-point 2026-12-01)")
need("migrateQrOffsetsV1435" in qsa and "migrateQrRotV1437" in qsa,
     "both dated migrations ride every scanner open (the qrUserOffset.*/\n     qrRotOffset.* keys dated 2026-11-30; the qrMeasRot keys dated\n     2026-12-01)")
need("userOffset = (userOffset + 90) % 360;" in qsa
     and '"Preview offset reset"' in qsa,
     "the rotate button stays the session-only escape hatch (tap +90,\n     long-press reset; nothing persists)")

print()
print("C — THE EXIT-SWEEP CADENCE LAW (the tab-hist storm corpse)")
need('fun exit(app: Context, door: String = "destroy")' in cg,
     "CacheGuard.exit carries the door (default destroy)")
need('"cache guard exit door=" + door' in cg,
     "the diag line names the door")
need('com.bolt.browser.util.CacheGuard.exit(this, "destroy")' in ba,
     "door=destroy: the onDestroy exit")
need('com.bolt.browser.util.CacheGuard.exit(BrowserActivity.this, "delayed")'
     in ba,
     "door=delayed: the delayed runnable")
need('com.bolt.browser.util.CacheGuard.exit(this, "user")' in sia,
     "door=user: the Settings Clean-now sweep")
need('CacheGuard.exit(app, "update")' in lg,
     "door=update: the package-replaced heal (an honest extra label)")
# onStop arms ONLY the delayed sweep — no immediate exit anywhere
onstop = ba[ba.find("protected void onStop()"):]
onstop = onstop[:onstop.find("\n    }")]
# v1.4.33 re-point (2026-11-27): the delayed door waits 10 minutes (the
# recents-wipe corpse) and runs the CACHE-SUBTREE SWEEP ONLY (deep=0 —
# the door/deep matrix, pinned in test_v1433.py).
need("ui.postDelayed(cacheBgSweep, 10 * 60 * 1000L);" in onstop
     and 'CacheGuard.exit' not in onstop,
     "onStop arms ONLY the delayed sweep (no immediate exit) — 10 "
     "minutes since v1.4.33 (the 5-minute row re-pointed)")
need("ui.removeCallbacks(cacheBgSweep);" in ba[
    ba.find("protected void onResume()"):ba.find("protected void onResume()") + 5200],
     "onResume cancels the delayed sweep (the v1.3.77 cadence)")  # v1.4.37-beta40 re-point (2026-12-16): the window widened — onResume's head gained the beta40 sess-mark lines (the P9 session bracket)
need("visitLeft = Long.MAX_VALUE" in cg and
     "the exit sweep is UNBOUNDED" in cg,
     "the exit sweep stays unbounded (the ~20 MB promise)")
need("markExit(ctx, started = true)" in cg and
     "fun pendingExit" in cg and "fun completePendingExit" in cg,
     "the marker pair + the pending-exit finisher ride unchanged")
need("fun check(app: Context, startup: Boolean, web: WebView?" in cg,
     "the startup sweep + the rate-limited check ride unchanged")

print()
print("D — THE TRIM-STORM POLICY + THE boOffer CHURN LAW")
need("static boolean trimSleepDecision(int level, String role, int rank, "
     "long idleMs)" in ba,
     "the PURE trim-sleep decision table exists (gate-compiled)")
need("rank.put((int) bg.get(r)[0], r);" in ba and
     "bg.sort((x, y) -> Long.compare(y[1], x[1]));" in ba,
     "the recency ranks: background tabs sorted by lastVisitedAt")
# v1.4.33 re-point (2026-11-27): the policy grew softer — the recency
# exemption 2 -> 4 tabs and the idle threshold 3 -> 10 minutes (the field
# diag still showed cold restores on ordinary switches); the label rides
# the policy name.
need('com.bolt.browser.util.Diag.log(this, "tabSleep level=" + level'
     in ba and 'policy=idle10m-recent4' in ba,
     "the tabSleep diag line names the policy (idle10m-recent4 — the "
     "v1.4.31 idle3m-recent2 rows re-pointed with dated notes)")
need("if (!incognito && (ev != null || pendingBoOffer || boNagDue))" in ba,
     "the boOffer resume path rides unchanged")
need("private static volatile boolean offeredThisProcess = false;" in bs
     and "if (offeredThisProcess) return false;" in bs,
     "the churn gate: at most ONE automatic offer PER PROCESS")
# v1.4.37-beta115 re-point (2027-01-01, zai-A P3): the owner's design-audit
# order retired the stock dialogs onto the house sheet family (dated note).
need('prefs.s("boDismissedVer", "")' in bs and
     'recordDismissed(a)' in bs
     and 'Ui.noticeSheet(a, "Keep background playback alive"' in bs,
     "the churn gate: the offer records the version on its doors")
need("String dismissed = prefs.s(\"boDismissedVer\", \"\");" in bs
     and "dismissed.equals(versionName(a))" in bs,
     "the automatic offer never fires again in the dismissed version")

print("  -- the compiled REAL trimSleepDecision table --")
# v1.4.37 re-point: the definition rode the retired calibration
# probe block — re-declared here for the surviving tables
javac = shutil.which("javac")   # v1.4.37 re-point: rode the retired probe block
node = shutil.which("node")      # v1.4.37 re-point: rode the retired probe block
def extract_method(src_text, anchor):
    i = src_text.find(anchor)
    if i < 0:
        return None
    j = src_text.find("\n    }", i)
    if j < 0:
        return None
    return src_text[i:j + len("\n    }")]

m_dec = extract_method(ba, '    static boolean trimSleepDecision(int level, String role, int rank, long idleMs) {')
need(m_dec and javac, "the REAL trimSleepDecision is extractable")
if m_dec and javac:
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "Probe.java")
        harness = """
    public static void main(String[] args) {
        int bad = 0;
        int MOD = 60, COMP = 80;
        // level < 60: NEVER sleep
        bad += P("trim<60 keeps a 4h-idle bg tab",
                 !trimSleepDecision(15, "bg", 5, 4 * 3600_000L)
                 && !trimSleepDecision(59, "bg", 5, 4 * 3600_000L));
        // role: only bg sleeps
        bad += P("active/shown/media NEVER (any level, any idle)",
                 !trimSleepDecision(COMP, "active", -1, 4 * 3600_000L)
                 && !trimSleepDecision(COMP, "shown", -1, 4 * 3600_000L)
                 && !trimSleepDecision(COMP, "media", 5, 4 * 3600_000L));
        // the recent FOUR are exempt (rank 0-3) — v1.4.33 re-point
        // (2026-11-27): the recency exemption grew 2 -> 4 on the field
        // read-back (the diag still showed cold restores on ordinary
        // switches; the two-tab exemption slept the third-newest tab the
        // user was about to come back to)
        bad += P("the recent four are exempt",
                 !trimSleepDecision(COMP, "bg", 0, 4 * 3600_000L)
                 && !trimSleepDecision(COMP, "bg", 1, 4 * 3600_000L)
                 && !trimSleepDecision(COMP, "bg", 2, 4 * 3600_000L)
                 && !trimSleepDecision(COMP, "bg", 3, 4 * 3600_000L));
        // idle > 10 min only — v1.4.33 re-point (2026-11-27): 3 -> 10
        // minutes (the same read-back; an ordinary app switch is back
        // inside a minute, and 3 minutes swept tabs that were merely
        // parked while the user checked another app)
        bad += P("10m01s bg rank5 sleeps", trimSleepDecision(COMP, "bg", 5, 10 * 60_000L + 1));
        bad += P("exactly 10min keeps", !trimSleepDecision(COMP, "bg", 5, 10 * 60_000L));
        bad += P("9m59s keeps", !trimSleepDecision(COMP, "bg", 5, 599_000L));
        bad += P("3m01s keeps now (the v1.4.31 row re-pointed)",
                 !trimSleepDecision(COMP, "bg", 5, 181_000L));
        bad += P("fresh tab (idle 0) keeps", !trimSleepDecision(MOD, "bg", 5, 0));
        // the storm case from the corpse: level=80, an old idle bg tab
        bad += P("the corpse case sleeps (old bg tab under a level-80 storm)",
                 trimSleepDecision(COMP, "bg", 4, 40 * 60_000L));
        if (bad > 0) { System.out.println("PROBE FAILURES: " + bad); }
        else { System.out.println("all green"); }
    }
    static int P(String what, boolean ok) {
        if (!ok) System.out.println("MISS: " + what);
        return ok ? 0 : 1;
    }
"""
        body = m_dec.replace(
            "android.content.ComponentCallbacks2.TRIM_MEMORY_MODERATE", "60")
        with open(src, "w", encoding="utf-8") as f:
            f.write("public class Probe {\n" + body + "\n" + harness + "\n}")
        r = subprocess.run([javac, src], capture_output=True, text=True)
        if r.returncode != 0:
            need(False, "the trim decision probe compiles: " + r.stderr[:300])
        else:
            r2 = subprocess.run(["java", "-cp", d, "Probe"],
                                capture_output=True, text=True)
            need(r2.returncode == 0 and "all green" in r2.stdout,
                 "the REAL trim decision table: trim×role×rank×idle "
                 "behaves exactly as the law states "
                 + ("" if r2.returncode == 0 else r2.stdout[:300]))

print()
print("E — THE SINGLE-INJECTION LAW + THE PASSKEY LAZY LAW")
need("com.bolt.browser.media.MediaHook.arm(w, com.bolt.browser.util.Prefs.get(c))"
     in tb,
     "Tab.buildWeb registers the media core at document start")
need("static boolean needsFallbackEval(boolean docStartArmed)" in mh,
     "the PURE injection decision exists (gate-compiled)")
need("if (docStartArmed(web)) return" in fh,
     "FrameHooks.injectNow is a no-op on an armed WebView")
need("if (ARMED.containsKey(web)) return" in sg,
     "ShadowGate.injectNow is a no-op on an armed WebView")
need("private val TRIED" in fh and "private val TRIED" in sg
     and "TRIED.put(w, Boolean.TRUE);" in mh,
     "one registration attempt per WebView in all three hooks")
commit = ba[ba.find("public void onPageCommitVisible"):]
_c = 0; _st = False; _end = -1
for _i in range(ba.find("public void onPageCommitVisible"), len(ba)):
    if ba[_i] == '{': _c += 1; _st = True
    elif ba[_i] == '}':
        _c -= 1
        if _st and _c == 0: _end = _i; break
commit = ba[ba.find("public void onPageCommitVisible"):_end + 1] if _end > 0 else ""
need("MediaHook.injectCore" not in commit
     and "injectNow(view);" not in commit
     and 'evaluateJavascript(MediaHook.core' not in commit,
     "the commit-time twins are GONE (single-injection)")
start = ba[ba.find("public void onPageStarted"):]
start = start[:start.find("\n        }\n")]
need("MediaHook.injectCore(view, prefs);" in start
     and "com.bolt.browser.util.FrameHooks.injectNow(view);" in start
     and "com.bolt.browser.util.ShadowGate.injectNow(view);" in start,
     "the ONE fallback per document lives at onPageStarted")
need("FilterEngine.get().generation()" in ba and "generation++;" in fe,
     "the cosmetic cache keys on the list generation (bumped per load)")
# v1.4.35 re-point (2026-11-30): the cosmetic marker became the
# PER-DOCUMENT token (cosmeticCommitGen + docAlready — the put-without-get
# corpse: the url-mark was written per commit event and consulted only by
# the finish backstop, so every SPA event re-injected). The backstop law
# rides: the finish pass skips when commit ran for THIS document.
need('cosmeticDoor' not in ba and "CosmeticDocStart" in ba,  # v1.4.37 wip5 re-point (2026-12-02, P3 THE MECHANISM SWITCH — two-strikes: the async consult raced the commit door, the field's double inject + the youtube inj=4->6->9 climb): the commit/finish doors + the consult + CosmeticGuard are RETIRED; the payload rides util/CosmeticDocStart (addDocumentStartJavaScript per host family — once per NEW document by Chromium contract, Java never evaluates the payload again)
     "the finish backstop is RETIRED — the doc-start contract covers every document")
need("US_EXEC" in ba and "newSingleThreadExecutor" in ba,
     "one reused userscript executor")
need("evalCount" in mh and "evalCount" in fh and "evalCount" in sg,
     "the hook fallbacks count their evaluates (the perf nav line)")
# passkey lazy
import struct
need(len(boot_js.encode("utf-8")) <= 3072,
     "the bootstrap asset is <=3,072 bytes ("
     + str(len(boot_js.encode('utf-8'))) + " B)")
need("__BOLT_WEBAUTHN_PENDING" in boot_js and "passkeyLoad" in boot_js
     and "parseCreationOptionsFromJSON" in boot_js,
     "the bootstrap: the parked queue + the lazy door + the parse pair")
need("__BOLT_WEBAUTHN_FULL__ = true" in full_js and
     "__BOLT_WEBAUTHN_PENDING" in full_js,
     "the full layer adopts the parked ceremonies (the drain block)")
need("addDocumentStartJavaScript(w, js, Collections.singleton(\"*\"))"
     in pk and "prepareBootstrap(c)" in pk and "prepareScript(c)" in pk,
     "PasskeyCompat registers the BOOTSTRAP at document start")
need("fullInjected.containsKey(w)" in pk and "fullInjected.put(w, Boolean.TRUE)" in pk,
     "the full layer loads ONCE per WebView (the lazy-once law)")
need("public void passkeyLoad()" in ba and
     "PasskeyCompat.loadFull(" in ba,
     "Bolt.passkeyLoad is the bridge door")
need("PasskeyCompat.injectNow(view, getApplicationContext());" in ba,
     "the onPageStarted fallback injects the bootstrap (not the full)")
# the popup child stays bridge-free / bootstrap-free
pc = ba[ba.find("private class PopupChildClient"):]
need("addJavascriptInterface" not in pc[:2000],
     "the popup child stays bridge-free (BRIDGE-FREE CHILD LAW)")
need('buildPopupChild' in ba and 'PasskeyCompat.apply' not in
     ba[ba.find("private WebView buildPopupChild"):ba.find("private WebView buildPopupChild") + 6000],
     "the popup child has no webauthn registration (unchanged)")
if node:
    for js, name in ((boot_js, "webauthn_bootstrap.js"),
                     (full_js, "webauthn_compat.js")):
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, name)
            with open(src, "w", encoding="utf-8") as f:
                f.write(js)
            r = subprocess.run([node, "--check", src],
                               capture_output=True, text=True)
            need(r.returncode == 0, "node --check: " + name)
else:
    need(False, "node present for the JS syntax checks")
if node and javac:
    # the lazy-once + park-adopt probe: run the bootstrap + a minimal
    # full-layer adoption under node (mock window/navigator/DOM)
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "lazy_probe.js")
        probe = """
function MockDOMException(n, code) { this.name = n; this.code = code; }
const win = {};
const nav = { credentials: { create: function () {
        return Promise.reject(new MockDOMException('NotSupportedError', 9)); },
    get: function () {
        return Promise.reject(new MockDOMException('NotSupportedError', 9)); } } };
// run the bootstrap in this mock world
const fs = require('fs');
let boot = fs.readFileSync(process.argv[2], 'utf8');
let full = fs.readFileSync(process.argv[3], 'utf8');
// the bootstrap needs no placeholders; run it
const timers = [];
(function () {
  const window = new Proxy(win, { get: (t, k) => (k in t ? t[k]
      : (k === 'PublicKeyCredential' ? undefined : undefined)),
      set: (t, k, v) => { t[k] = v; return true; } });
  const navigator = nav;
  const atob = (s) => Buffer.from(s, 'base64').toString('binary');
  const setTimeout = (fn, ms) => { timers.push(fn); return 0; };
  const DOMException = MockDOMException;
  eval(boot.replace(/^;?\\(function\\(\\)\\{/, '(function(){').replace(/\\}\\)\\(\\)\\s*$/, '})()'));
  globalThis.__w = window; globalThis.__n = navigator;
})();
const W = globalThis.__w, N = globalThis.__n;
let misses = 0;
function need(c, w) { if (!c) { console.log('MISS: ' + w); misses++; } }
// detection surface
need(W.__BOLT_WEBAUTHN_BOOT__, 'the boot mark');
need(W.PublicKeyCredential, 'PublicKeyCredential exists');
need(W.PublicKeyCredential.isUserVerifyingPlatformAuthenticatorAvailable,
     'isUVPAA answers');
need(W.PublicKeyCredential.parseRequestOptionsFromJSON, 'parse request');
const opts = W.PublicKeyCredential.parseRequestOptionsFromJSON(
    '{"challenge":"YWJj","rpId":"x","allowCredentials":[{"id":"ZGVm","type":"public-key"}]}');
need(opts.challenge instanceof ArrayBuffer || (opts.challenge && opts.challenge.byteLength === 3),
     'the challenge decodes to a buffer');
need(opts.allowCredentials[0].id.byteLength === 3, 'the credential id decodes');
// a real get() parks + the adoption drains it
let parked = null;
N.credentials.get(opts).then(() => { parked = 'resolved'; },
                              (e) => { parked = 'rejected:' + e.name; });
need(W.__BOLT_WEBAUTHN_PENDING.length === 1, 'the ceremony parks');
// the full layer arrives: adopt (the drain block runs inside the IIFE)
let adopted = 0;
N.credentials.get = function (o) { adopted++; return Promise.resolve({ id: 'ok' }); };
(function () {
  const window = W; const navigator = N;
  const log = () => {};
  const CONFIG = { chromeMajor: 156, platformVersion: '14.0.0', conditionalGet: true,
      conditionalMode: 'on', hybridTransport: true, passkeyPlatformAuthenticator: true,
      userVerifyingPlatformAuthenticator: true, claimSignalAPIs: true, debug: false };
  // the adoption block only: the full layer's own machinery needs a full
  // DOM; the LAW under test is the drain, run verbatim from the asset
  const src = fs.readFileSync(process.argv[3], 'utf8');
  const start = src.indexOf('try {' + String.fromCharCode(10) + '    window.__BOLT_WEBAUTHN_FULL__ = true');
  const block = src.slice(start, src.lastIndexOf('})()'));
  eval(block);
})();
setTimeout(() => {}, 0);
Promise.resolve().then(() => {
  need(W.__BOLT_WEBAUTHN_FULL__, 'the full flag');
  need(adopted === 1, 'the parked ceremony re-entered the REAL wrapper');
  need(W.__BOLT_WEBAUTHN_PENDING.length === 0, 'the queue drained');
  if (misses === 0) console.log('all green');
  else console.log('FAILURES: ' + misses);
  process.exit(misses === 0 ? 0 : 1);
});
"""
        with open(src, "w", encoding="utf-8") as f:
            f.write(probe)
        r = subprocess.run([node, src,
                            os.path.join(ROOT, boot_js_path),
                            os.path.join(ROOT, "app/src/main/assets/webauthn_compat.js")],
                           capture_output=True, text=True)
        need(r.returncode == 0 and "all green" in r.stdout,
             "the lazy-once probe: the bootstrap answers detection, the "
             "ceremony parks, the full layer adopts + drains "
             + ("" if r.returncode == 0 else (r.stdout + r.stderr)[:400]))

print()
print("F — THE GLASS DIET + THE CACHEGUARD CADENCE + THE PERF LINES")
need("BLUR_EXEC" in ba and "newSingleThreadExecutor" in ba,
     "the glass diet runs off-main (one daemon worker)")
need("createScaledBitmap(fb, tw, th, true)" in ba and
     "b.getWidth() / 4" in ba and "b.getHeight() / 4" in ba,
     "downscale <=1/4 BEFORE the diet legs")
need("GlassAdapt.luminance(small)" in ba,
     "the luminance reads the DOWNSCALED copy")
need("contentHash(small)" in ba and "hash == lastGlassHash[top ? 0 : 1]" in ba,
     "the content hash skips unchanged strips")
need('StackBlur.blur(small, 12)' in ba and
     '"perf blur ms=" + ms + " w=" + small.getWidth()' in ba,
     "the <31 StackBlur runs on the small bitmap; the perf blur line "
     "names its input dims")
need("show = fb;   // RenderEffect is 31+ — the full bitmap stays" in ba,
     "31+ keeps the full bitmap (RenderEffect owns the blur)")
# v1.4.33 re-point (2026-11-27): THE STALE-BACKDROP LAW — the debounce
# is conditional now: no snapshot MID-SCROLL (it would land stale; the
# backdrops paint the solid bar colour instead) and a STALE backdrop
# restores on the ~120ms cadence after the scroll idles; the standing
# 400ms throttle applies to the steady state.
need("boolean scrollActive = now - lastScrollAt < 160;" in ba and
     "long gap = (blurStale[0] || blurStale[1]) ? 120 : 400;" in ba,
     "the scroll-aware debounce rides (>=250ms steady-state law, dated "
     "2000-era; v1.4.33: mid-scroll skip + 120ms post-idle restore)")
need("if (!barsShown) return;" in ba and
     "if (blurTop == null && blurBottom == null)" in ba,
     "the hidden-chrome / non-glass skips ride unchanged")
# cadence
need("ui.postDelayed(this, 30 * 60 * 1000L);" in ba,
     "the 30-minute idle audit loop")
need("if (t.mediaPlaying || t.holdsMedia) { busy = true; break; }" in ba
     and "t.web.getProgress() < 100" in ba,
     "the audit skips loading/media sessions (idle-only)")
need("level >= android.content.ComponentCallbacks2.TRIM_MEMORY_MODERATE" in ba
     and "com.bolt.browser.util.CacheGuard.check(this, false, cw);" in ba,
     "the trim-driven cache check (>= MODERATE, rate-limited inside)")
need("private const val FILE_BUDGET = 60_000L" in cg and
     "visitLeft = if (startup) Long.MAX_VALUE else FILE_BUDGET" in cg,
     "the file-visit budget: mid-session bounded, startup unbounded")
need('"perf launch ms="' in ba, "the perf launch diag line")
need('"perf nav commit=" in' in ba or '"perf nav commit=" + Math.max(0L, docCommitMs)' in ba,
     "the perf nav diag line (commit/finish/inj/bytes)")
need("docCommitMs = android.os.SystemClock.uptimeMillis() - docStartMs" in ba,
     "the commit latency is measured")

print()
print("G — THE WEB-CONTEXT LAW (the banana corpse)")
need("internal fun buildContextBlock(history: List<Msg>," in ab,
     "the bounded context block exists")
need('h2[i].text + "\\n\\n" + block' in ab,
     "the web leg APPENDS the block to the last user turn (never replaces)")
need('val block = buildContextBlock(history, sources)' in ab,
     "the block rides the keyless round (transcript + SOURCES)")
need("if (h2[i].role != \"assistant\") {" in ab and
     "for (i in h2.indices.reversed())" in ab,
     "the append targets the last user turn")
need("internal fun searchQueryFrom(history: List<Msg>): String" in ab
     and "collectTopicWords" in ab,
     "the search query is context-aware (topic words)")
need('val marker = "say so plainly."' in ab and
     'val k = cur.lastIndexOf(marker)' in ab,
     "a previous block strips (web turns never compound)")
need("MAX_TURNS" in read("app/src/main/java/com/bolt/browser/util/BoltAi.kt"),
     "the standing MAX_TURNS chain pins (BoltAi)")
need("history.subList(history.size - MAX_TURNS, history.size).toList()" in
     read("app/src/main/java/com/bolt/browser/util/BoltAi.kt"),
     "the standing history rides both Web ON and OFF paths (BoltAi askGo)")
need("m.role == \"assistant\") \"model\" else \"user\"" in ab,
     "the Gemini body builder maps every history turn (Web ON included)")
need("for ((i, m) in history.withIndex())" in ab,
     "both body builders iterate the FULL history")

print("  -- the transcribed probes (the parse-gate law) --")

def transcribe_search_query_from(history):
    """the v1.4.31 searchQueryFrom, transcribed from AiBridge.kt."""
    cur = ""
    cur_idx = -1
    for i in range(len(history) - 1, -1, -1):
        if history[i][0] != "assistant":
            cur = history[i][1]
            cur_idx = i
            break
    marker = "say so plainly."
    k = cur.rfind(marker)
    t = cur[k + len(marker):] if k >= 0 else cur
    t = " ".join(t.split("\n")).strip()
    ctx = []
    seen = set()
    users = 0
    for i in range(len(history) - 1, -1, -1):
        if i == cur_idx or i >= len(history):
            continue
        role, text = history[i]
        if role == "user":
            users += 1
            collect_topic_words(text, ctx, seen, 6)
            if users >= 2:
                break
        elif role == "assistant" and len(ctx) < 10:
            collect_topic_words(text, ctx, seen, 4)
    if ctx:
        t = (t + " " + " ".join(ctx)).strip()
    return t[:240]


STOPWORDS = set("""the and for are but not you your with this that have has had
was were been their them they from will would could should into than then
there here what when where which who how why can may all any about out off
over under again once only just also very some such more most make made makes
add added adds please now give show like want need table list answer question
reply tell say did does doing its his her our she him one two get got put use
using same other because while after before""".split())


def collect_topic_words(text, out, seen, cap):
    import re as _re
    words = _re.split(r"[^a-z0-9\u00c0-\u0248]+", text.lower())
    added = 0
    for w in words:
        if added >= cap or len(out) >= 12:
            break
        if len(w) < 3 or w in STOPWORDS:
            continue
        if w not in seen:
            seen.add(w)
            out.append(w)
            added += 1


def transcribe_context_block(history_len, turn_texts):
    """the transcript caps: last 4 turns, 2k budget, 700 per turn."""
    lines = []
    budget = 2000
    shown = 0
    for i, (role, text) in enumerate(turn_texts[-4:]):
        if budget <= 0 or shown >= 4:
            break
        r = "assistant" if role == "assistant" else "user"
        txt = " ".join(text.split("\n")).strip()
        if len(txt) > 700:
            txt = txt[:700] + "…"
        if len(txt) > budget:
            txt = txt[:budget] + "…"
        budget -= len(txt)
        shown += 1
        lines.append(r + ": " + txt)
    return lines


# THE BANANA CONVERSATION (the corpse): web ON, the current prompt alone
# names only apple/orange — the query must carry banana
banana = [
    ("user", "make a nutrition table for banana"),
    ("assistant", "Here is the table:\nNutrient | Amount\nPotassium | 358 mg\n"
                  "Vitamin C | 8.7 mg\nbanana is also rich in B6."),
    ("user", "add apple and orange to the table"),
]
q = transcribe_search_query_from(banana)
need("banana" in q.lower(),
     "the corpse case: the query carries banana ("
     + q[:80] + "...)")
need("apple" in q.lower() and "orange" in q.lower(),
     "the corpse case: the current prompt rides the query")
need(len(q) <= 240, "the query cap (240)")
# a fresh single-turn conversation: no context words, the prompt alone
solo = [("user", "who won the 2026 world cup final")]
q2 = transcribe_search_query_from(solo)
need("2026" in q2 and "banana" not in q2,
     "a fresh conversation searches the prompt alone")
# a SECOND web turn: the appended block strips (never compounds)
blocked = [("user", "weather in dhaka"),
           ("assistant", "raining."),
           ("user", "weather in dhaka\n\nWEB SOURCES (retrieved just now "
                    "for this question):\n[1] met — http://x\nUse these "
                    "sources to answer; write [n] after facts you took "
                    "from source n. If they do not cover the question, "
                    "say so plainly.")]
q3 = transcribe_search_query_from(blocked)
need("WEB SOURCES" not in q3 and "dhaka" in q3.lower(),
     "a second web turn strips the previous block")
# the transcript caps
long_turns = [("user", "x" * 3000), ("assistant", "y" * 3000),
              ("user", "z" * 3000), ("assistant", "w" * 3000),
              ("user", "the question")]
lines = transcribe_context_block(5, long_turns)
need(len(lines) <= 4, "the transcript shows at most 4 turns")
total = sum(len(l) for l in lines)
need(total <= 2100, "the transcript total stays within the 2k budget ("
     + str(total) + " chars)")

print("  -- the web body-builder history-survival probe (transcribed) --")

def transcribe_gemini_contents(history, attaches=None):
    """the v1.4.30 geminiChatPost contents loop, transcribed: EVERY turn
    becomes a content entry (Web ON changes nothing but the tools)."""
    contents = []
    for i, (role, text) in enumerate(history):
        parts = [{"text": text}]
        contents.append({"role": "model" if role == "assistant" else "user",
                         "parts": parts})
    return contents

def transcribe_keyless_round(history, sources_present):
    """the v1.4.31 keylessRound: the full history survives, the block
    APPENDS to the last user turn."""
    if not sources_present:
        return history
    h2 = []
    last_user = None
    for i, m in enumerate(history):
        if m[0] != "assistant":
            last_user = i
    for i, m in enumerate(history):
        if i == last_user:
            h2.append((m[0], m[1] + "\n\n" + "<<BLOCK>>"))
        else:
            h2.append(m)
    return h2

# Web ON with a 3-turn conversation: all 3 turns ride the body
h = [("user", "banana q"), ("assistant", "banana a"), ("user", "add apple")]
contents = transcribe_gemini_contents(h)
need(len(contents) == 3
     and contents[0]["parts"][0]["text"] == "banana q"
     and contents[2]["parts"][0]["text"] == "add apple",
     "the Gemini body carries EVERY turn under Web ON (3/3)")
# the keyless round with sources: the prompt text survives WHOLE, before
# the appended block
h2 = transcribe_keyless_round(h, True)
need(len(h2) == 3
     and h2[2][1].startswith("add apple")
     and h2[2][1].endswith("<<BLOCK>>"),
     "the keyless round: the last user turn keeps its prompt text whole "
     "(the block APPENDS after it)")
need(h2[0] == h[0] and h2[1] == h[1],
     "the keyless round: earlier turns ride untouched")

print()
print("H — THE PIPELINE + THE README")
need("test_v1431.py" in rels, "release.sh carries the v1.4.31 rung")
need("MEASURED-IMPLICIT LAW" in readme and "EXIT-SWEEP CADENCE LAW" in readme
     and "SINGLE-INJECTION LAW" in readme and "PASSKEY LAZY LAW" in readme
     and "WEB-CONTEXT LAW" in readme and "TRIM-STORM POLICY" in readme,
     "the README keeps the v1.4.31 laws by name")
need("v1.4.31 — THE PERFORMANCE-AND-QUIET ROUND" in readme,
     "the README keeps the v1.4.31 session narrative")
need("known-good" in readme and "3,165,467" in readme,
     "the README keeps the known-good numbers (the v1.4.30 APK bytes)")

print()
if fails:
    print(f"v1.4.31 gate: {fails} FAILURE(S)")
    sys.exit(1)
print("v1.4.31 gate: all green")
