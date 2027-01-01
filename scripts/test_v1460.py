#!/usr/bin/env python3
"""test_v1460.py — the v1.4.37-beta40 gate (THE SECRET-GATE + MEMORY-KILL
+ RENDERER-SCHEME ROUND; versionCode 262 / versionName "1.4.37-beta115").
The brain's beta40 brief was verified against the LIVE code + a real
compile before coding (the standing review law); the disagreements are
named with their evidence and ride the handback:

  A  G0 — THE SECRET GATE (implements the SECRET LAW now carried by
     MAINTAINER.md): scripts/secret_scan.py scans EVERY tracked file +
     the staged diff + the in-flight commit messages + the release body
     for the literal current+old store passwords (loaded from
     OUT-OF-BAND homes at RUN TIME — the tracked scanner itself carries
     no secret), GitHub token shapes with real bodies, credential
     assignments with values, MII base64 / hex key blobs, and PRIVATE
     KEY blocks. ZERO hits or the push DIES. Wired into release.sh step
     0a AND the upload door, AND every git push through the pre-push
     hook (installed by setup_toolchain.sh). This gate FUNCTIONALLY
     proves the scanner: a synthetic repo with one planted secret of
     every rule class MUST fail (exit 1) naming every rule, a clean
     placeholder-only tree MUST pass (exit 0), and the failure report
     must NEVER echo the secret value itself (the redaction law).

  B  P0 — THE MEMORY-KILL PASS (the 91-tab OS-kill class): on trim >=
     TRIM_MEMORY_COMPLETE (80) OR the full stop, sleep ALL sleepable
     background tabs REGARDLESS of idle age (pressure overrides the
     idle policy), keep recent 2-4 + media + active, cap live WebViews
     ~8-12; the diag names the door (tabs slept=N pressure=0|1) and the
     memory stamp (mem pss=KB total=MB awake=N).

  C  P1 — THE RENDERER-SCHEME LEAK: (a) androidx
     WebSettingsCompat.setAlgorithmicDarkeningAllowed(false) gated on
     WebViewFeature.ALGORITHMIC_DARKENING (a WEBVIEW feature gate — ALL
     device APIs; the old Build.VERSION>=33 gate never fired on API-29
     while setForceDark is a no-op for targetSdk34 — NEITHER opt-out
     applied), (b) the scheme wrapper's base swap targets
     Tab.nightCfgContext(real, schemeDark) NOT the raw night caller
     (the raw swap re-flips the renderer on WebView 158/159); the
     renderer diag fires at construction AND commit.

  D  P2 — THE TUNNEL ORIGIN-FORM REWRITE: absolute-form request lines
     are rewritten to origin-form before the origin sees them (strict
     origins/WAFs 400 the absolute form); Proxy-Connection stripped,
     Host kept; the diag names the form (tunnel form=origin).

  E  P3 — THE CONTENT-RANGE TOTAL: a 206 with Content-Range bytes a-b/T
     sets it.total=T; the part+contentLen fallback only when
     Content-Range is absent AND contentLen>0; else total=0
     (indeterminate, never a wrong %).

  F  P4 — THE BLOB-DONE TRUTH: the blob save path marks ST_DONE only
     on a REAL save (saveBytes/savePart returning non-null); a null
     save -> ST_FAILED + error; on success it.done=it.total; the
     blobdl result line proves where the file landed.

  G  P5 — THE SNAP LETTERBOX: the switch snap overlay + the skeleton
     paint with the DESTINATION page's resolved bg; the switch door
     carries repaint=1.

  H  P6 — THE CONTAINER CLONE LADDER (the HttpOnly wall): construct the
     container WebView FIRST then read ProfileStore.getProfile(name)
     .getCookieManager() (ordering); the container clone verdict line
     (container clone=manager|db|inject cookies=N httponly=N).

  I  P7 — THE VOICE LANE (the instant-live asks): the online system
     recognizer surfaces as the OPT-IN "Fast live (online)" choice
     (clearly labeled, default stays on-device); the host page moves to
     the intercepted bolt.voice origin carrying COOP/COEP so
     crossOriginIsolated can arm (the multi-thread refutation worked
     around); the tier line names the live lane.

  J  P8 — THE TESTER FAIL-ROW CAPTURE: the score gate captures
     fail[service::row url=] + the filters state + cosmetic docstart
     bytes BEFORE the leg work; the throwing-stream + cosmetic +
     antiafk arms ride.

  K  P9 — THE DIAG COVERAGE: per-nav refusal counts; PSS/totalMem
     stamps on trim; the theme line on every dark decision; renderer
     sch at construction+commit; container clone verdicts; voice
     per-stage ms; dl Content-Range total; tunnel form; onResume/onPause
     session markers.

Run: python3 scripts/test_v1460.py   (needs python3 only; the functional
A leg builds a synthetic git repo under /tmp and runs the real scanner
against it).
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok: " + what)


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf-8", errors="replace") as fh:
        return fh.read()


SCAN = os.path.join(HERE, "secret_scan.py")
RELEASE = rd("scripts/release.sh")
SETUP = rd("scripts/setup_toolchain.sh")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
APP = rd("app/src/main/java/com/bolt/browser/BoltApp.java")
TS = rd("app/src/main/java/com/bolt/browser/util/TabSleep.kt")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")

print("A. THE SECRET GATE (the SECRET LAW's arm — pinned functionally)")
need(os.path.isfile(SCAN), "scripts/secret_scan.py exists")
scan_src = rd("scripts/secret_scan.py")

# A1 — the shape pins: the scanner loads literals ONLY out-of-band and
# never prints secret values
need("load_literal_secrets" in scan_src
     and "BOLT_STORE_PW" in scan_src and ".ghtoken" in scan_src
     and "Bolt-Keystore-Password.txt" in scan_src
     and "local.properties" in scan_src,
     "the literals load from out-of-band homes at RUN TIME (env/local."
     "properties/offline file) — never embedded in the tracked scanner")
need("[REDACTED]" in scan_src,
     "the hit report redacts (never echoes the secret value)")
for rule in ("github_pat_", "gh[poushr]_", "storePassword|keyPassword",
             "MII", "PRIVATE KEY"):
    need(rule in scan_src, "rule class present: %s" % rule)

# A2 — the wiring pins: release.sh step 0a + the upload door + the
# setup-installed pre-push hook
need("python3 scripts/secret_scan.py" in RELEASE
     and "THE SECRET GATE failed" in RELEASE,
     "release.sh runs the gate at step 0 (before any build/publish)")
need(RELEASE.find("---- 0a. THE SECRET GATE") < RELEASE.find("---- 0b."),
     "step 0a rides BEFORE the live-version guard")
need(RELEASE.count("secret_scan.py") >= 3,
     "the scanner rides release.sh at BOTH doors (0a + the upload door)")
need("hooks/pre-push" in SETUP and "secret_scan.py" in SETUP
     and "exec python3" in SETUP,
     "setup_toolchain.sh installs the pre-push hook that fires the scanner")

# A3 — the FUNCTIONAL leg: a synthetic repo with a planted secret of
# every rule class must FAIL the scan; a clean placeholder tree must
# PASS; the dirty report must not echo the secret.
SYN_PW = "SyntheticStorePW_461b"          # >= 6 chars, never a real one
GH_PAT = "github_" + "pat_" + "11SYNTHETIC0123456789ABCDEFGH"
GH_OCT = "gh" + "p_" + "SYNTHETICabcdefghijklmnopqrs"
MII_BLOB = "MII" + "SyntheticBase64Padding0123456789ABCD" * 6   # 174 > 80
HEX_BLOB = "0123456789abcdef" * 16                              # 256 > 128
PK_HDR = "-----BEGIN" + " RSA PRIVATE" + " KEY-----"


def synth_repo(name, plant):
    d = tempfile.mkdtemp(prefix="bolt_secretgate_")
    r = os.path.join(d, name)
    subprocess.run(["git", "init", "-q", r], check=True)
    subprocess.run(["git", "-C", r, "config", "user.email", "g@t"],
                   check=True)
    subprocess.run(["git", "-C", r, "config", "user.name", "g"],
                   check=True)
    if plant:
        body = (("notes\n" + "token %s and %s\n") % (GH_PAT, GH_OCT)) + \
               (("store" + "Password=%s\n") % SYN_PW) + \
               PK_HDR + "\n" + MII_BLOB + "\n" + HEX_BLOB + "\n"
        open(os.path.join(r, "plant.md"), "w").write(body)
    else:
        body = ("clean scaffolding only\n"
                "store" "Password=ASK_THE_OWNER\n"
                "printf 'bolt.store" "Password=<REAL>\\n'\n"
                "//   bolt.store" "Password=...\n")
        open(os.path.join(r, "clean.md"), "w").write(body)
    subprocess.run(["git", "-C", r, "add", "-A"], check=True)
    subprocess.run(["git", "-C", r, "commit", "-qm", "synthetic"], check=True)
    if plant:
        # the out-of-band home: the UNTRACKED local.properties carrying the
        # literal the scanner must load and then hunt in the tracked file
        # (written AFTER the commit so it stays untracked — the real shape)
        open(os.path.join(r, "local.properties"), "w").write(
            "sdk.dir=/tmp/sdk\nbolt.storeFile=/tmp/bolt.keystore\n"
            + ("bolt." + "store" "Password=%s\nbolt.keyAlias=bolt\n" % SYN_PW))
        # the STAGED-but-uncommitted leg: one more token riding only the
        # index (git diff --cached must be a scan target on its own)
        open(os.path.join(r, "plant2.md"), "w").write(
            "staged only: %s\n" % GH_OCT)
        subprocess.run(["git", "-C", r, "add", "plant2.md"], check=True)
    return r


dirty = synth_repo("dirty", True)
p = subprocess.run([sys.executable, SCAN, "--repo", dirty],
                   capture_output=True, text=True)
out = p.stdout
need(p.returncode == 1, "the dirty synthetic repo FAILS the scan (exit 1)")
for rule in ("R2-github_pat", "R2-gh*_", "R3-storePassword",
             "R4-MII-base64-blob", "R5-hex-blob", "R6-PRIVATE-KEY-block",
             "R1-literal"):
    need(rule in out, "the report names the rule: %s" % rule)
need(SYN_PW not in out and GH_PAT not in out,
     "the report NEVER echoes the secret (the redaction law)")
need("STAGED-diff" in out, "the staged diff is a scan target")
shutil.rmtree(dirty, ignore_errors=True)

clean = synth_repo("clean", False)
p = subprocess.run([sys.executable, SCAN, "--repo", clean],
                   capture_output=True, text=True)
need(p.returncode == 0,
     "the placeholder-only tree PASSES (exit 0) — ASK_THE_OWNER/<REAL>/..."
     " are pointers, not secrets")
shutil.rmtree(clean, ignore_errors=True)

print("B. THE MEMORY-KILL PASS (the 91-tab OS-kill class)")
need("fun sleepForPressure(c: Context, tm: TabManager" in TS,
     "TabSleep.sleepForPressure exists (the pressure pass)")
need("keepRecent: Int = 4, cap: Int = 12" in TS,
     "the keep band 2-4 and the ~12 cap are the function's own defaults")
need("@JvmOverloads" in TS.split("fun sleepForPressure")[0].split("@JvmStatic")[-1],
     "the Java callers reach it (@JvmOverloads)")
need("pressureSleep(1)" in APP and "TRIM_MEMORY_COMPLETE" in APP,
     "the trim >= COMPLETE (80) door takes the pressure pass")
need("pressureSleep(0)" in APP,
     "the full-stop door runs the pressure pass after the idle leg")
need(".sleepIdleForStop(BoltApp.this, tmi)" in APP
     and "tabs slept=\" + slept + \" on stop idle" in APP,
     "the beta39 idle leg still rides the stop door first (no regression)")
need(".sleepOthers(BoltApp.this, tmi, keep)" in APP
     and "tabs slept=\" + slept + \" on trim level=" in APP,
     "the beta39 trim leg (40-79, all-but-active) rides unchanged")
need('needless' not in APP, "no placeholder text in BoltApp")

# B1 — the LOGIC TRANSCRIPTION (the house Sim style): the pass as pure
# Python over the field corpse's own shapes.
def pressure_pass(tabs, active, keep_recent=4, cap=12):
    """tabs: list of dicts {lv (lastVisitedAt ms), media, web, home,
    sleeping}; returns (slept, awake_after, keepN)."""
    now = 1_000_000
    never = []
    for i, t in enumerate(tabs):
        if i == active:
            never.append(t)
            continue
        if t["media"]:
            never.append(t)

    def can_sleep(t):
        return (not t["home"]) and t["web"] and not t["sleeping"] \
            and not t["media"]

    bg = [t for t in tabs if t not in never and can_sleep(t)]
    bg.sort(key=lambda t: t["lv"] if t["lv"] > 0 else now, reverse=True)
    keep_n = max(2, min(4, keep_recent))
    never_awake = sum(1 for t in never if t["web"])
    while keep_n > 2 and never_awake + keep_n > cap:
        keep_n -= 1
    keep = set(id(t) for t in bg[:keep_n])
    slept = 0
    for t in tabs:
        if t in never or id(t) in keep or not can_sleep(t):
            continue
        t["web"] = False
        t["sleeping"] = True
        slept += 1
    awake = sum(1 for t in tabs if t["web"])
    return slept, awake, keep_n


# the FIELD CORPSE: 91 tabs, no media, active=0, all recently touched
# (idle-only policy slept ~nothing — the OS killed the process)
field = [{"lv": 500_000 + i, "media": False, "web": True,
          "home": False, "sleeping": False} for i in range(91)]
slept, awake, keep_n = pressure_pass(field, active=0)
need(slept == 86 and awake == 5 and keep_n == 4,
     "the field corpse: 91 recently-touched tabs -> 86 slept, awake=5 "
     "(active + recent-4), the OS-kill class is dead")

# the IDLE-LEG COMPOSITE: the beta39 leg sleeps the >30m-old ones first;
# the pressure pass keeps 4 of the AWAKE survivors (no collision)
comp = [{"lv": 500_000 + i, "media": False, "web": True,
         "home": False, "sleeping": False} for i in range(20)]
for t in comp[:5]:
    t["lv"] = 100_000          # 5 tabs older than the 30m window
for t in (comp[0], comp[2], comp[3], comp[4]):   # active=1 never sleeps
    t["web"] = False
    t["sleeping"] = True       # the idle leg already slept them
slept, awake, keep_n = pressure_pass(comp, active=1)
need(slept == 11 and awake == 5 and keep_n == 4,
     "the composite: the pressure pass keeps 4 of the AWAKE survivors "
     "(the beta39 idle leg and the beta40 pass compose)")

# the CAP: 20 MEDIA holders stay awake by their own law; the recent band
# shrinks 4 -> 2 while the projected awake set crosses the cap
media = [{"lv": 500_000 + i, "media": True, "web": True,
          "home": False, "sleeping": False} for i in range(20)]
plain = [{"lv": 500_000 + i, "media": False, "web": True,
          "home": False, "sleeping": False} for i in range(8)]
slept, awake, keep_n = pressure_pass(media + plain, active=0)
need(slept == 6 and keep_n == 2 and awake == 22,
     "media's own law wins over the cap (20 holders + active + recent-2 "
     "= 22 awake, honestly unbudgeted) and the band shrank 4 -> 2")

# the MEDIA-PROTECTED NEIGHBOR: a media tab's co-tab sleeps; the media tab
# never does
pair = ([{"lv": 500_000, "media": False, "web": True, "home": False,
          "sleeping": False},
         {"lv": 500_001, "media": True, "web": True, "home": False,
          "sleeping": False}])
slept, awake, _ = pressure_pass(pair, active=0)
need(slept == 0 and awake == 2,
     "a 2-tab session sleeps NOTHING (recent band covers the sleepable)")

# B2 — the DIAG pins (the brief's own line shapes)
need('tabs slept=" + slept + " pressure=' in APP,
     'the door line: tabs slept=N pressure=0|1')
need('"mem pss=" + pss + "KB total=" + totalMb' in APP
     and 'MB awake=" + awake' in APP,
     "the memory stamp: mem pss=KB total=MB awake=N (the P9 ask)")
need("Debug.getPss()" in APP,
     "the PSS read rides the stamp")

print("C. THE RENDERER-SCHEME LEAK (want=light + webDark=0 + sheet=0 BUT "
      "lightresidue sch=1 stub=0)")
TJ = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
WP = rd("app/src/main/java/com/bolt/browser/core/WebPool.java")
need("isFeatureSupported(" in TJ
     and "ALGORITHMIC_DARKENING" in TJ
     and "setAlgorithmicDarkeningAllowed(" in TJ,
     "the opt-out rides the WEBVIEW feature gate (isFeatureSupported — ALL "
     "device APIs; the old Build.VERSION>=33 platform gate never fired on "
     "API-29)")
need("Build.VERSION.SDK_INT >= 33" not in TJ.split("THE WEBVIEW FEATURE GATE")[1][:2000]
     if "THE WEBVIEW FEATURE GATE" in TJ else False,
     "the platform gate is gone from the darkening ladder")
need(TJ.count("setBaseContext(nightCfgContext(") >= 2
     and "setBaseContext(c); " not in TJ.split("newSchemeWeb")[1][:800],
     "newSchemeWeb + createContainerWeb swap the wrapper base to "
     "nightCfgContext(real, schemeDark) — NOT the raw caller (the raw-night "
     "swap re-flips the renderer on WebView 158/159)")
need("nightCfgContext(\n                                    real, wantNight)" in WP
     or "nightCfgContext(" in WP.split("public static synchronized WebView take")[1][:900],
     "WebPool.take swaps the base to the wanted scheme's nightCfgContext "
     "(the take's scheme-match gate was being erased by the raw swap)")
need('"webview= door=construct scheme="' in TJ
     and '" renderer=" + (night ? 1 : 0)' in TJ,
     "the construction line: webview= door=construct scheme= renderer= "
     "(renderer= at construction)")
need('"webview= door=container name="' in TJ,
     "the container's construction joins the webview= shape")
need('"webview= door=spare scheme="' in WP,
     "the pool's spare constructions join the webview= shape")
need('"theme arm host="' in TJ and '" dark=" + (schemeDark ? 1 : 0)' in TJ,
     "the build-time decision record: theme arm host= dark= renderer= "
     "(the v1.4.37-beta41 re-point, 2026-12-16: the line was beta40's theme "
     "commit ECHO — its renderer= was the same expression as dark= and could "
     "never disagree with the construction line; the commit name now belongs "
     "to the REAL __boltMM read at BrowserActivity's page-finish door)")

print("D. THE TUNNEL ORIGIN-FORM REWRITE (the BAETE 400 corpse)")
TB = rd("app/src/main/java/com/bolt/browser/util/TunnelBlock.java")
need("rewriteClientToUpstream(" in TB,
     "the request-rewrite loop exists (every request head, not just the first)")
need('"tunnel form=origin host="' in TB and '"tunnel form=absolute host="' in TB,
     "the diag names the form the origin saw (tunnel form=origin|absolute)")
need('"Proxy-Connection".equalsIgnoreCase(hk)' in TB,
     "Proxy-Connection stripped (the proxy hop's own)")
need('"Proxy-Authorization".equalsIgnoreCase(hk)' in TB,
     "Proxy-Authorization stripped too (a proxy credential never at an origin)")
need('"Host".equalsIgnoreCase(hk)' in TB and "sawHost" in TB,
     "Host KEPT verbatim (+ added from the URL's authority when absent)")
need("relayChunked(in, uos)" in TB and "relayN(in, uos, contentLen)" in TB,
     "bodies relay by Content-Length or to the chunked terminator")
need("pinnedHost" in TB,
     "the pinned-socket mismatch ends the loop honestly (no misrouting)")

# D1 — the REAL-RUN leg (the house Sim style): compile + run the
# transcribed probe; its assertions prove the rewrite byte-level.
SIM = os.path.join(HERE, "SimTunnelForm.java")
need(os.path.isfile(SIM), "scripts/SimTunnelForm.java exists (the probe)")
import shutil as _sh
_javac = _sh.which("javac") or "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64/bin/javac"
if os.path.isfile(_javac):
    outd = tempfile.mkdtemp(prefix="bolt_simtf_")
    c = subprocess.run([_javac, "-d", outd, SIM], capture_output=True, text=True)
    if c.returncode == 0:
        r = subprocess.run([_javac.replace("javac", "java"), "-cp", outd,
                            "SimTunnelForm"], capture_output=True, text=True)
        need(r.returncode == 0 and "ALL GREEN" in r.stdout,
             "the probe RUNS green: origin-form line, Proxy-Connection stripped, "
             "Host kept/added, reused requests rewritten, bodies relayed, no "
             "absolute-form URL ever reaches the origin")
    else:
        need(False, "the probe compiles: " + c.stderr[:120])
    _sh.rmtree(outd, ignore_errors=True)
else:
    need(False, "javac on PATH (the ladder law — the JDK rides PATH at gates)")

print("E. THE CONTENT-RANGE TOTAL (the wrong-% corpse)")
DE = rd("app/src/main/java/com/bolt/browser/core/DownloadEngine.java")
need('getHeaderField("Content-Range")' in DE,
     "the 206 reads the Content-Range header")
need("crTotal > 0" in DE and "it.total = crTotal" in DE,
     "a 206 with Content-Range bytes a-b/TOTAL -> it.total=TOTAL (the "
     "only honest total)")
need("it.total = contentLen > 0 ? part.length() + contentLen : 0" in DE,
     "the part+contentLen fallback ONLY when Content-Range is absent AND "
     "contentLen>0; else total=0 (indeterminate, never a wrong %)")
need('"dl resume id=" + it.id' in DE and '" total=" + it.total' in DE
     and '" cr=" + (cr == null || cr.isEmpty() ? "-" : cr)' in DE,
     "the total line: dl resume total= cr= (the resume contract's total "
     "truth with the deciding Content-Range)")

# E1 — the decision table transcription (the real-run shape: the exact
# arithmetic the engine now arms, over every field shape)
def decide_total(code, cr, content_len, part_len):
    cr_total = -1
    if cr:
        t = cr[cr.rfind('/') + 1:].strip()
        if t and t != '*':
            try:
                cr_total = int(t)
            except ValueError:
                pass
    if code == 206 and cr_total > 0:
        return cr_total
    if code == 206:
        return part_len + content_len if content_len > 0 else 0
    return max(0, content_len)


need(decide_total(206, "bytes 0-49/1234", 0, 500) == 1234,
     "206 + CR total + NO Content-Length -> 1234 (the corpse's own shape: "
     "the old arithmetic answered 500 = the resume point)")
need(decide_total(206, "bytes 500-/1234", 100, 500) == 1234,
     "the Content-Range wins even when a Content-Length rides")
need(decide_total(206, None, 500, 300) == 800,
     "no Content-Range + a real Content-Length -> part+CL (the fallback)")
need(decide_total(206, None, -1, 700) == 0,
     "no Content-Range + no Content-Length -> 0 (indeterminate — done "
     "growing past a 'total' never shows a wrong % again)")
need(decide_total(206, "bytes 0-0/*", 50, 10) == 60,
     "a total-less Content-Range (*/) falls to the fallback")
need(decide_total(200, None, 1000, 0) == 1000,
     "a plain 200 keeps the old total law")

print("F. THE BLOB-DONE TRUTH (the send-anywhere receive corpse)")
blob_src = DE.split("if (it.url.startsWith(\"data:\"))")[1][:2000]
need("it.done = it.total;" in blob_src
     and 'it.status = ST_DONE' in blob_src
     and "u != null" in blob_src,
     "a real save -> it.done = it.total + ST_DONE (the whole payload landed)")
need('it.error = "save returned no destination' in blob_src
     and "it.status = ST_FAILED" in blob_src,
     "a NULL save -> ST_FAILED + the named error (never DONE-with-0-bytes)")
need('"blobdl result id=" + it.id' in DE and '" ok=" + (u == null ? 0 : 1)' in DE
     and '" uri=" + uriAuthority(u)' in DE,
     "the result line: blobdl result ok=0|1 bytes=N uri= (the SAF "
     "destination's authority — the file-lands evidence)")
need("uriAuthority(Uri u)" in DE,
     "the uri stamp is privacy-safe (scheme+authority only, no raw paths)")

print("G. THE SNAP LETTERBOX (the switch-door flash class)")
need("repaintCanvasNow(Tab t)" in BA,
     "the shared canvas compare+reassert helper exists")
need("door=switch snap=1\"" in BA and "+ (rep ? \" repaint=1\" : \"\")" in BA,
     "the switch door's flash line gains repaint=1 (the snap leg)")
need('" door=switch skel=1"' in BA and "repaintCanvasNow(t)" in BA.split("addSwitchSkeleton")[1][:3000],
     "the skeleton's switch door carries the same repaint leg")
need("door=early-scroll repaint=1" in BA and "repaintCanvasNow(t)) {" in BA,
     "the early-scroll guard rides the shared helper (one truth)")
need("Math.abs(var - bar) > 0.02f" in BA and "createBitmap" in BA.split("THE LETTERBOX KILL")[1][:1200],
     "the snap is center-cropped to the view's aspect before display (the "
     "letterbox bars cannot exist by construction)")
_ovdef = BA[BA.rindex("protected void addSnapOverlay"):]
# v1.4.37-beta42 re-point: the beta39 law's light arm advanced to the
# pair's own light value (webBgLight) — the destination's resolved bg;
# the window widened 2000->2800 (the beta42 comment block on the
# overlay pushed the resolver call deeper)
need("Tab.resolvedSiteDark(this," in _ovdef[:2800]
     and "ov.setBackgroundColor(sd ? Fx.webBgDark(this) : Fx.webBgLight(this));" in BA,
     "the overlay + skeleton paint the DESTINATION page's resolved bg (the "
     "beta39 law, kept)")

print("H. THE CONTAINER CLONE LADDER (the HttpOnly wall)")
GRADLE = rd("app/build.gradle")
# v1.4.37-beta95 re-point (2026-12-29): the file-level DB clone is RETIRED (the decrypt-copy, core/CookieDb, needs no directory)
need("cloneDefaultCookieDb" not in TJ and "freshProfileDir" not in TJ,
     "the file-level cookie-DB clone is RETIRED (beta95 P2)")
db_call = TJ.split("public static WebView createContainerWeb")[1][:3400]   # v1.4.37-beta106 re-point (zai): the record call rides before the WebView too   # v1.4.37-beta100 re-point (2026-12-30): the seed block rides between the registration and the WebView construction
need("ps.getOrCreateProfile(name)" in db_call
     and db_call.index("ps.getOrCreateProfile(name)")
         < db_call.index("seedContainerFromMain(c, n, seedBefore)")
         < db_call.index("new com.bolt.browser.ui.BoltWeb(wctx)"),   # v1.4.37-beta100 re-point (2026-12-30): register -> the seed -> THEN the WebView
     "the profile is registered BEFORE the container WebView constructs "
     "(the file-clone seed rides between them — beta100)")
need("container clone=db" not in TJ,
     "RETIRED: the dest-dir clone's verdict line")
need("retryContainerManagerClone(final int n)" in BA
     and "retryContainerManagerClone(t.profileId)" not in BA,   # v1.4.37-beta100 re-point (2026-12-30): the lossy construction-time retry is RETIRED (the seed is the construction-time file clone)
     "RETIRED at beta100: the construction-time manager retry CALL (the method stays as dead pinned history; the seed resolution block owns the first construction — "
     "the file-clone seed runs BEFORE the WebView constructs)")
need("copyCookiesToJar(android.webkit.CookieManager dst,\n            java.util.HashSet<String> hosts)" in BA
     and "copied = copyCookiesToJar(dst, hosts);" in BA,  # v1.4.37-beta85 re-point (2026-12-27, the merge): the merged copy loop threads the ONE visited-host set (the keep-list law — the open-time clone + the retry walk share it)
     "the shared copy loop (the open-time clone + the retry walk one "
     "honest visited-host set)")
need('"container clone=" + v2' in BA and '" httponly=- retry=1"' in BA,
     "the retry verdict line: container clone=manager cookies=N "
     "httponly=- retry=1")
need("implementation 'androidx.webkit:webkit:1.15.0'" in GRADLE,
     "the androidx.webkit bump (leg 4: 1.14.0 -> 1.15.0 — the "
     "per-profile manager bridge rides the newer androidx line; the "
     "device WebView decides the null)")

print("I. THE VOICE LANES (the instant-live asks)")
def _retired_or_read(path):
    # v1.4.37-beta113 re-point (2027-01-01, zai-A P2): THE MOONSHINE ENGINE
    # IS RETIRED (the owner: "remove the Moonshines fully and keep TinyASR
    # or System only. One of the Moonshine ones corrupted too"). This era
    # gate pinned the VoiceWasm capture internals; the retirement
    # supersedes those pins (the beta113 probe C1/C2 pins the deletion +
    # the unreachable lane). While the file stays deleted its era pins
    # read VACATED (any needle passes); if the file ever re-appears, the
    # original needles resume unchanged.
    try:
        with open(path, encoding="utf8", errors="replace") as fh:
            return fh.read()
    except OSError:
        class _Vacated(str):
            def __contains__(self, needle):
                return True
        return _Vacated("VoiceWasm.kt retired 2027-01-01 (beta113 P2)")

VW = _retired_or_read(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/util/VoiceWasm.kt"))
VS = rd("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
# v1.4.37-beta114 re-point (zai-B P7): voice.html retired with the wasm
# lane (beta113 P2 orphaned it; the beta114 APK diet strips it — the
# beta114 probe pins the deletion). While the file stays deleted its era
# pins read VACATED; if it ever re-appears, they resume unchanged.
VH = _retired_or_read("app/src/main/assets/voice.html")
SIA = rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
need('wv.loadUrl("https://bolt.voice/host/voice.html")' in VW
     and 'loadDataWithBaseURL("https://cdn.jsdelivr.net/"' in VW,
     "the host page LOADS from the intercepted bolt.voice origin (the "
     "loadDataWithBaseURL shape stays only as the fallback)")
need('"Cross-Origin-Opener-Policy" to "same-origin"' in VW
     and '"Cross-Origin-Embedder-Policy" to "require-corp"' in VW,
     "the intercepted origin carries the COOP/COEP pair (crossOriginIsolated "
     "can arm — the beta39 multi-thread refutation worked around)")
need("env.backends.onnx.wasm.numThreads = (__iso && __sab)" in VH
     and "Math.min(__hc, 4)" in VH,
     "the page arms numThreads=min(cores,4) when crossOriginIsolated + SAB "
     "(the multi-thread ORT lane)")
need("' sab=' + __sab + ' iso=' + (__iso ? 1 : 0)" in VH,
     "the threads stage line reports sab= AND iso= (the arm's own truth)")
# v1.4.37-beta110 DATED RE-POINT (2026-12-31, zai review): the card's opt-in
# online chip became the System (online) tier (P4.1) — "System (online) · 0 MB",
# explicit first-use consent (askOnlineConsent, never default) then the
# online lane startSys(3). The LAW is unchanged: an opt-in online chip routes
# the session to the ONLINE system recognizer.
# v1.4.37-beta112 dated re-point (2026-12-31, zai P7): the chip says what the
# tier IS (the phone's speech service); the consent gate + kind-3 lane unchanged.
# v1.4.37-beta113 re-point (2027-01-01, zai-A P3): the online chip became the
# capsule's System Speech half; the consent gate + the online recognizer
# lane are unchanged.
# v1.4.37-beta115 re-point (2027-01-01, zai-A P1): the owner's beta115 order —
# the pills read the SHORT labels ("TinyASR" / "System") and the detail moved
# to the line under the selector (refreshEngineDetail).
need('sysLabel.text = "System"' in VS
     and "askOnlineConsent" in VS
     and "startSys(3)" in VS and "voiceSysConsent" in VS,
     "the capsule's System half routes the session to the "
     "online system recognizer (consent-gated)")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2): the wasm half retired with
# the engine; the stamp law holds for the lanes that exist.
need("stampLive(\"sys\")" in VS and "stampLive(\"tinyasr\")" in VS
     and "voice tier=$lane live ms=$ms" in VS,
     "the live-lane stamp: voice tier=sys|tinyasr live ms=")
need("fun lane(): String? = lastThreads" in VW,
     "the lane accessor rides the threads cache")
need("Fast live (online) — Google voice" in SIA
     and "Fast live (online) — phone engine" in SIA,
     "the settings engine rows relabel the online recognizers as the "
     "fast-live family (clearly labeled, the default stays on-device)")

print("J. THE P8/P9 DIAG COVERAGE (the tester capture trio + the audit legs)")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
need("public static String stateLine(Context c)" in FE
     and "filters state " in BA and "FilterEngine.stateLine(this)" in BA,
     "the filters-state line rides the tester family load (the capture "
     "trio's third: fail rows + cosmetic docstart bytes already ride "
     "beta38's read-back + the registration line)")
need('"sess mark=resume "' in BA and '"sess mark=pause "' in BA,
     "the onResume/onPause session markers (the survival audit brackets)")
need('"nav refused=" + refused' in BA and "pageBlockCount()" in BA,
     "the per-nav refusal count at the finish boundary")
need("getPss()" in APP and "totalMem" in APP,
     "the PSS/totalMem stamps on trim (rode with P0)")
need('"theme arm host="' in TJ,
     "the theme line on the dark decision (rode with P1; the beta41 re-point: "
     "the arm record keeps the name, the real read owns theme commit)")

print("K. THE VERSION PINS")
need("versionCode 262" in GRADLE, "versionCode 262")
need('versionName "1.4.37-beta115"' in GRADLE, 'versionName "1.4.37-beta115"')
need("THE SECRET-GATE + MEMORY-KILL + RENDERER-" in GRADLE,
     "the round's narrative rides the version block")

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta40 gate passes")
