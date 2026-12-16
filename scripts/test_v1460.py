#!/usr/bin/env python3
"""test_v1460.py — the v1.4.37-beta40 gate (THE SECRET-GATE + MEMORY-KILL
+ RENDERER-SCHEME ROUND; versionCode 187 / versionName "1.4.37-beta40").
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

print()
if FAILS:
    print("FAILURES (%d):" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL GREEN — the v1.4.37-beta40 gate passes (section A so far)")
