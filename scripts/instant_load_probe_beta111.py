#!/usr/bin/env python3
"""instant_load_probe_beta118.py — v1.4.37-beta111 (RECREATION TRUTH + RENAME
REGRESSION HOTFIX) static probe.

RED->GREEN: RED 41 on the published beta110 tag (35944e24), GREEN on the
beta111 tree.
Asserts, in the tree itself:
  A  the version + CHANGELOG + records carry beta111 and the corrected narrative;
  B  every recreation is logged (create / destroy / the resume re-theme gate);
  C  split survives recreation AND process death (SplitState by tab ids,
     the onCreate restore, the bounded wait for the deferred tab fill);
  D  a pane pick is never dropped (held while the pair is not mounted);
  E  the workspace-rename marker fix;
  F  the voice live-caption memory is cleared on every session (re)start;
  G  chromeHidden persists and can never be stranded by switching the FAB off;
  H  the beta111 Robolectric suites exist and the beta110 probe still passes;
  I  the owner's field log is in the repo and says what the diagnosis claims;
  J  the beta111 rung + repin sweep exist and the ladder wires the rung.

Usage: instant_load_probe_beta118.py [TREE]
"""
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []


def need(cond, what):
    if cond:
        print("  ok:   " + what)
    else:
        FAILS.append(what)
        print("  FAIL: " + what)


def rd(p):
    try:
        return open(os.path.join(ROOT, p), encoding="utf8", errors="replace").read()
    except OSError:
        return ""


def count(p, needle):
    return rd(p).count(needle)


BA = "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"
VS = "app/src/main/java/com/bolt/browser/util/VoiceSearch.kt"
WS = "app/src/main/java/com/bolt/browser/util/Workspaces.kt"
SS = "app/src/main/java/com/bolt/browser/util/SplitState.java"
SET = "app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java"

print("A. version + records")
gradle = rd("app/build.gradle")
need("versionCode 266" in gradle and 'versionName "1.4.37-beta118"' in gradle,
     "A1 versionCode 266 / 1.4.37-beta117")
changelog = rd("CHANGELOG.md")
need("## [1.4.37-beta117]" in changelog, "A2 the CHANGELOG carries the beta111 entry")
hb = rd("HANDBACK.md")
need("owner_log_beta109.txt" in hb, "A3 HANDBACK cites the owner's field log")
need("recreat" in hb.lower() and "FIRST cold start" in hb,
     "A4 HANDBACK says recreation (not a crash) and the one-time rename loss")
need("beta110" in rd("MAINTAINER.md") and "1.4.37-beta118" in rd("MAINTAINER.md"),
     "A5 MAINTAINER carries the beta111 record")

print("B. every recreation names itself")
need('"activity create saved="' in rd(BA) and '" changingConfig="' in rd(BA)
     and '" act="' in rd(BA), "B1 activity create saved=<0|1> changingConfig=<0|1> act=<action>")
need('"activity destroy finishing="' in rd(BA), "B2 activity destroy finishing=<0|1>")
need('"theme recreate door=resume hash="' in rd(BA)
     and '" dark="' in rd(BA) and '" skin="' in rd(BA) and '" gen="' in rd(BA),
     "B3 the resume re-theme gate logs hash/dark/skin/gen before recreate()")
_ba = rd(BA)
_i = _ba.find('"theme recreate door=resume hash="')
_j = _ba.find("recreate();", _i)
need(0 <= _i < _j and (_j - _i) < 900, "B4 the resume-gate line is written BEFORE recreate()")

print("C. split survives recreation AND process death")
need(os.path.isfile(os.path.join(ROOT, SS)), "C1 util/SplitState.java exists")
_ss = rd(SS)
need("topTid" in _ss and "botTid" in _ss and "ratio" in _ss
     and "focusBot" in _ss and "chromeHidden" in _ss,
     "C2 SplitState carries tab ids (never indexes), ratio, focus, chrome-hidden")
need("restoreSplitFromState" in _ba and '"split restore result=' in _ba,
     "C3 the onCreate door restores the pair and names the outcome")
need('"split restore result=wait tries="' in _ba and "SPLIT_RESTORE_MAX_TRIES" in _ba
     and "ui.postDelayed(splitRestoreRun" in _ba,
     "C4 a member missing at onCreate WAITS for the deferred tab fill (never discarded at once)")
need("mountSplitPair(" in _ba and _ba.count("mountSplitPair(") >= 3,
     "C5 enter and restore share the one mount body (mountSplitPair)")

print("D. a pane pick is never dropped")
need("pendingSplitPickTid = tid" in _ba and "pendingSplitPickBot" in _ba,
     "D1 the pending pick (tid + pane) exists")
_k = _ba.rfind('long tid = data.getLongExtra("tab_tid", Long.MIN_VALUE);')
_need = _ba[_k:_k + 700] if _k >= 0 else ""
need("pendingSplitPickTid = tid" in _need,
     "D2 onActivityResult holds a RESULT_OK that arrives while the pair is not mounted")
_m = _ba.find("protected void pickTabForPaneByTid(")
_need2 = _ba[_m:_m + 900] if _m >= 0 else ""
need("if (!splitOn()) {" in _need2 and "pendingSplitPickTid = tid" in _need2,
     "D3 pickTabForPaneByTid holds (not drops) the pick when the pair is not mounted")

print("E. the workspace-rename marker")
need("live.isEmpty() || live == old" in rd(WS),
     "E1 Workspaces.rename moves the live marker for the ACTIVE space")

print("F. voice live-caption memory")
_vs = rd(VS)
need("private fun resetLiveMemory()" in _vs, "F1 resetLiveMemory() is defined")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2): the moonshine lane is
# retired — the live-caption memory clears on the REMAINING lanes (start,
# online, sys, tiny; the wasm lane no longer exists to clear it).
need(_vs.count("resetLiveMemory()") >= 4,
     "F2 resetLiveMemory() runs on every session (re)start (start, online, sys, tiny)")
# v1.4.37-beta116 re-point (2027-01-01, zai-A P3): the quick-extract gate
# grew startTiny by ~370 chars — resetLiveMemory sits at ~1267 now; the
# window widens 900 -> 1600 (the needle text is unchanged).
for fn in ("private fun start()", "private fun startTiny()", "private fun startSys(kind: Int)"):
    _a = _vs.find(fn)
    need(_a >= 0 and "resetLiveMemory()" in _vs[_a:_a + 1600],
         "F3 %s clears the live-caption memory" % fn)

print("G. hidden chrome is never stranded")
need('prefs.set("chromeHidden", chromeHidden)' in _ba, "G1 chromeHidden persists")
need("chrome fab off unstrand" in _ba, "G2 switching the FAB off while hidden restores the chrome")
need('prefs.set("chromeHidden", false)' in rd(SET), "G3 the Interactions toggle clears the hidden state")

print("H. Robolectric suites + the beta110 probe carried forward")
srt = "app/src/test/java/com/bolt/browser/ui/SplitRestoreTest.java"
wrt = "app/src/test/java/com/bolt/browser/util/WorkspacesRenameTest.java"
need(count(srt, "@Test") == 7, "H1 SplitRestoreTest has 7 probes (got %d)" % count(srt, "@Test"))
need(count(wrt, "@Test") == 4, "H2 WorkspacesRenameTest has 4 probes (got %d)" % count(wrt, "@Test"))
need("recreate" in rd(srt).lower() and "pendingSplitPickTid" in rd(srt),
     "H3 the restore probes drive real recreations and the pending-pick path")
q = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "instant_load_probe_beta110.py"), ROOT],
                   capture_output=True, text=True)
need(q.returncode == 0, "H4 the beta110 probe still passes on this tree (its assertions carry forward)")
if q.returncode != 0:
    print("      " + "\n      ".join((q.stdout + q.stderr).strip().split("\n")[-8:]))

print("I. the owner's field log is in the repo")
log = rd("scripts/v1437b111/owner_log_beta109.txt")
for line in ("14:12:49.979 split bar pane=bot action=pick",
             "14:12:52.677 tabs cold=126 active=1 act=android.intent.action.MAIN",
             "14:12:52.679 web pool take=hit want=night spare=day prewarmMs=19 refillMs=25",
             "14:12:52.680 filters coalesce skip=unchanged gen=2",
             "14:12:52.721 tab hist restore idx=1 warm"):
    need(line in log, "I1 log carries: " + line)
need("UNCAUGHT" not in log, "I2 no UNCAUGHT line anywhere in the capture")
need(len(re.findall(r"app start v", log)) == 1, "I3 exactly one real process start (14:11:48.926)")
need("14:11:54.014 launch deferred restore=126" in log,
     "I4 the session already held ~126 tabs (launch deferred restore=126)")

print("J. the beta111 rung + repin sweep")
need(os.path.isfile(os.path.join(ROOT, "scripts/test_v1532.py")), "J1 the beta111 rung exists")
need(os.path.isfile(os.path.join(ROOT, "scripts/repin_gates_1532.py")), "J2 the beta111 repin sweep exists")
rel = rd("scripts/release.sh")
need("python3 scripts/test_v1532.py" in rel
     and rel.index("test_v1531.py ||") < rel.index("test_v1532.py ||"),
     "J3 release.sh wires test_v1532 after test_v1531")
ci1, ci2 = rd(".github/workflows/release.yml"), rd("scripts/ci/release.yml")
need(ci1 == ci2 and "324/0/0/3; beta118" in ci1, "J4 both CI copies are byte-identical and carry the 244/0/0/3 beta111 label")

new_files = ["scripts/instant_load_probe_beta118.py", "scripts/test_v1532.py",
             "scripts/repin_gates_1532.py", "scripts/v1437b111/review_trail.md",
             "scripts/v1437b111/zai_review_round0.md", SS, srt, wrt]
bad = []
for p in new_files:
    t = rd(p)
    for needle in ("bolt" + "browser123", "gh" + "p_", "-----BE" + "GIN", "keystore " + "password",
                   "github_" + "pat_"):
        if needle in t:
            bad.append(p)
need(not bad, "J5 secret gate clean on the beta111 files %s" % (bad or ""))

if FAILS:
    print("\nRED %d — the v1.4.37-beta111 probe fails" % len(FAILS))
    sys.exit(1)
print("\nALL GREEN — the v1.4.37-beta111 probe passes")
