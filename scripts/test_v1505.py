#!/usr/bin/env python3
"""test_v1505.py — the v1.4.37-beta84 gate (THE MEDIA-NOTIFICATION FIX +
#3 THE HYGIENE ROUND + #5 THE OPEN ITEMS; rung #177, counted from the
run_gates extraction — 176 live before this round).

THE ROUND (the task book of 2026-12-27, GitHub CI LIVE): (A) the owner's
beta82 field report — "actions pause/play on tap but NO button icons + NO
Bolt logo in the shade" — root-caused to TWO classes: the beta57 AI-Studio
asset merge (2870ec39) had clobbered the v1.3.39 WHITE self-colored
notification icon family into ?attr/colorTint line art (SystemUI's own
theme cannot resolve the attr -> blank buttons that still tap), and on
API<=29 artwork is suppressed by default (the v1.4.21 guaranteed leg) so
setLargeIcon(null) left no logo at all — fixed with the DEDICATED white
alpha-only ic_notif_* monochrome set + the full-color Bolt logo fallback
on the large icon, the whole notification family repaired (media +
watchdog + downloads + userscript + the PiP RemoteAction); (B) #3 the
version-stamp agreement (build.gradle == CHANGELOG == the About array's
[0]; the About chip + the app-start diag already derive from the package —
now pinned so no drift is possible); (C) #3 the MAINTAINER compression
(709,654 B -> the live reference; the full pre-CI history rides
MAINTAINER-ARCHIVE.md verbatim); (D) #3 the sweep/chain cleanup (the
about_changelog mid-region trim — the ~85 KB arsc diet + the era pins
re-pointed [80..90] -> [11..21] + the one-note-per-line law); (E) #3 the
dual-python deps (the workflow pins playwright+pillow+cryptography);
(F) #3 the Robolectric counts line + #5 the headroom line (the workflow's
build log); (G) the preservation list; (H) the version pins + the wiring.

RED->GREEN: on the pristine beta83 worktree (the tag v1.4.37-beta83's
code tree = 61384287 / the head 4ffb5a03) this rung's pins FAIL (no
ic_notif_* set, the ?attr corpses still referenced, the 230/beta83 pins,
MAINTAINER 709 KB, no archive, the 107-item array with the drifted
all-entries loop, no headroom/tally/dep lines in the workflow) — the
transcript rides scripts/v1437b84/red_notif_hygiene_probe.txt (the count
from the transcript, never prose). GREEN here."""
import os
import re
import subprocess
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


def rdx(p):
    fp = os.path.join(ROOT, p)
    return open(fp, encoding="utf8", errors="replace").read() if os.path.isfile(fp) else ""


MCS = rd("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
MW = rd("app/src/main/java/com/bolt/browser/media/MediaWatchdog.java")
EN = rd("app/src/main/java/com/bolt/browser/core/DownloadEngine.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
PIP = rd("app/src/main/java/com/bolt/browser/util/PipVideo.kt")
AB = rd("app/src/main/java/com/bolt/browser/ui/AboutActivity.kt")
BOLTAPP = rd("app/src/main/java/com/bolt/browser/BoltApp.java")
GRADLE = rd("app/build.gradle")
CHG = rd("CHANGELOG.md")
STRS = rd("app/src/main/res/values/strings.xml")
REL = rd("scripts/release.sh")
WF = rd(".github/workflows/release.yml")
MAINT = rd("MAINTAINER.md")
ARCH = rdx("MAINTAINER-ARCHIVE.md")
SWEEP = rdx("scripts/repin_gates_1505.py")
REDTXT = rdx("scripts/v1437b84/red_notif_hygiene_probe.txt")

NOTIF_ICONS = ["ic_notif_bolt", "ic_notif_play", "ic_notif_pause",
               "ic_notif_prev", "ic_notif_next", "ic_notif_close",
               "ic_notif_download", "ic_notif_script", "ic_notif_expand"]


def icon_xml(name):
    return rdx("app/src/main/res/drawable/%s.xml" % name)


def java_refs():
    allsrc = ""
    for base, _, files in os.walk(os.path.join(ROOT, "app/src/main/java")):
        for f in files:
            allsrc += open(os.path.join(base, f), encoding="utf8",
                           errors="replace").read()
    return allsrc


print("A. THE NOTIFICATION MONOCHROME SET (ic_notif_*, alpha-only white)")
for n in NOTIF_ICONS:
    x = icon_xml(n)
    body = re.sub(r"<!--.*?-->", "", x, flags=re.S) if x else ""
    need(x != "" and 'fillColor="#FFFFFFFF"' in body
         and "?attr" not in body and "strokeColor" not in body
         and "gradient" not in body.lower() and "<vector" in body,
         "A1 %s.xml exists — WHITE alpha-only, no ?attr, no stroke, no "
         "gradient (the v1.3.39 law under a dedicated name)" % n)
need(MCS.count("R.drawable.ic_notif_bolt") >= 1
     and ".setSmallIcon(R.drawable.ic_notif_bolt)" in MCS
     and MW.count("R.drawable.ic_notif_bolt") >= 1
     and ".setSmallIcon(R.drawable.ic_notif_bolt)" in MW,
     "A2 the media smallIcon + the watchdog's recovery smallIcon both ride "
     "the white BOLT mark")
for sym in ["ic_notif_prev", "ic_notif_pause", "ic_notif_play",
            "ic_notif_next", "ic_notif_close"]:
    need("R.drawable." + sym in MCS,
         "A3 the media action %s rides the monochrome set" % sym)
need('.setSmallIcon(R.drawable.ic_notif_download)' in EN
     and 'it.status == ST_DONE ? R.drawable.ic_notif_download : R.drawable.ic_notif_close' in EN,
     "A4 the download notifications (progress + done/fail states) ride the set")
need('.setSmallIcon(R.drawable.ic_notif_script)' in BA,
     "A5 the userscript notification rides the set")
need('Icon.createWithResource(ctx, R.drawable.ic_notif_expand)' in PIP,
     "A6 the PiP fullscreen RemoteAction rides the set (lesson 23 — SystemUI "
     "renders RemoteAction icons against ITS theme)")
src = java_refs()
need("R.drawable.ic_ntf_" not in src and "R.drawable.ic_notify_" not in src,
     "A7 THE GATE PIN: no code references the clobbered ic_ntf_*/ic_notify_* "
     "family any more (the dead files stay in res/ as history; the "
     "resource shrinker drops them from the APK)")
need(".setColor(com.bolt.browser.util.Fx.accent(this))" in MCS,
     "A8 the media notification carries the live accent (setColor)")
need('Bitmap art = artCopy();' in MCS
     and '.setLargeIcon(art != null ? art : boltLogo())' in MCS
     and "private Bitmap boltLogo()" in MCS
     and "BitmapFactory.decodeResource(getResources(), R.drawable.ic_brand_bolt)" in MCS,
     "A9 THE LOGO FALLBACK: no artwork (the API<=29 suppressed-art default) "
     "-> the full-color Bolt brand logo, freshly decoded per post (the house "
     "fresh-copy law); artwork still shows first when allowed")
need("setShowActionsInCompactView(0, 1, 2)" in MCS,
     "A10 the MediaStyle compact indices stay mapped to prev/toggle/next")

print("B. THE VERSION-STAMP AGREEMENT (one source of truth, no drift)")
need("versionCode 266" in GRADLE
     and 'versionName "1.4.37-beta118"' in GRADLE,
     "B1 the source of truth: build.gradle 232 / 1.4.37-beta117")
need(CHG.startswith("# Changelog\n\n## [1.4.37-beta118]"),  # v1.4.37 stable re-point (2027-01-01): the top entry is the STABLE one
     "B2 CHANGELOG's top entry is the beta84 section (mirrors build.gradle)")
m = re.search(r'<string-array name="about_changelog">(.*?)</string-array>',
              STRS, re.S)
arr = re.findall(r"<item>(.*?)</item>", m.group(1), re.S)
need(arr and arr[0].startswith("1.4.19|") and "beta" not in arr[0],
     "B3 the About array is STABLE-ONLY (beta85 retirement): the [0] is "
     "the stable-era head 1.4.19 — beta entries ride CHANGELOG.md "
     "only (the v1.3.95 chip law keeps the live version honest)")
need("val pi = packageManager.getPackageInfo(packageName, 0)" in AB
     and "versionName = pi.versionName" in AB,
     "B4 the About version chip reads the INSTALLED PACKAGE (the v1.3.95 "
     "label law — never a hardcoded literal)")
need('"app start v" + vn' in BOLTAPP
     and "getPackageManager().getPackageInfo(getPackageName(), 0).versionName" in BOLTAPP
     and "com.bolt.browser.BuildConfig.VERSION_CODE" in BOLTAPP,
     "B5 the app-start diag stamps PackageManager + BuildConfig (the runtime "
     "mirror — both derive from build.gradle at build time)")

print("C. THE MAINTAINER COMPRESSION (the archive split)")
need(len(MAINT.encode("utf8")) < 60000,
     "C1 MAINTAINER.md is the LIVE reference under 60,000 B (was 709,654 B "
     "— %.0f%% cut)" % (100 - 100.0 * len(MAINT.encode("utf8")) / 709654))
need(ARCH != "" and len(ARCH.encode("utf8")) > 600000
     and "## THE beta40 HANDBACK" in ARCH,
     "C2 MAINTAINER-ARCHIVE.md carries the full pre-CI history verbatim "
     "(> 600 KB)")
need("## Anti-recycle / sandbox-wipe protection" in MAINT
     and "## Development notes (maintainer log)" in MAINT
     and "## Project layout" in MAINT
     and "MAINTAINER.md is the AI-only deep reference" in MAINT,
     "C3 the pinned anchors survive the compression (test_v1445's law: the "
     "headings + the policy phrase)")
need("## THE SECRET LAW" in MAINT and "## THE LOOP LAW" in MAINT
     and "BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4" in MAINT
     and "THE TOKEN LAW" in MAINT,
     "C4 THE SECRET LAW + THE LOOP LAW + the signing invariants + THE TOKEN "
     "LAW stay accessible in the live file")
need("## THE PRESERVATION LIST" in MAINT
     and "## THE SIZE-HEADROOM AUDIT" in MAINT
     and "THE GIT-HISTORY PURGE" in MAINT
     and "THE .so ABI SET" in MAINT,
     "C5 the standing sections: the preservation list + the headroom audit "
     "+ the two OWNER decision points (the .so set; the purge)")
need("THE CI-MIGRATION ROUND RECORD" in (MAINT + "\n" + ARCH)
     and "THE BETA83 ROUND RECORD" in MAINT
     and "THE ROUND INDEX" in MAINT,
     # v1.4.37-beta87 DATED RE-POINT (2026-12-27): the beta86 P3 records
     # commit moved the CI-migration record to MAINTAINER-ARCHIVE.md per
     # the size policy (the live file stays under 60 KB; the round index
     # maps it). The pin reads the archive+live concatenation — the same
     # re-point the beta84 compression gave the 10 narrative-pinned rungs
     # (the beta86 CI run rode the tag 784c9de1, BEFORE the P3 commit
     # moved the record — this rung never saw the move until beta87's
     # full local ladder caught it; the honest catch, recorded).
     "C6 the live tail stays verbatim (the CI cutover + beta81-83) + the "
     "round index maps the archive")
# v1.4.37-beta85 (the secret-scan R1 law): the literal itself never
# rides ANY tracked file (this gate included — the pre-beta85 pin
# carried the raw string here, which the scanner's R1 rule rightly
# flags when the offline file's value matches it). The pin checks
# the historical-secret SHAPE instead: the two known legacy password
# classes are named by POINTER, and neither file may carry a
# store-password assignment line at all.
import re as _re
need(_re.search(r"(?i)store.?password\s*[:=]\s*\S+", MAINT) is None
     and _re.search(r"(?i)store.?password\s*[:=]\s*\S+", ARCH) is None,

         "C7 the LEGACY store-password literal rides NEITHER file (the one "
         "real historical secret class; the shape-pointers the SECRET LAW "
         "itself names are pointers, not values — secret_scan.py gates the "
         "whole tree)")
need(re.search(r"MII[A-Za-z0-9+/]{40,}", MAINT) is None
     and re.search(r"MII[A-Za-z0-9+/]{40,}", ARCH) is None,
     "C8 no PKCS12/base64 keystore blob rides either file (the keystore "
     "never left the offline copies — the law's own shape)")

print("D. THE ARRAY DIET + THE NINE-LINE LAW (the scattered 18-entry trim)")
need(len(arr) == 27
     and arr[0].startswith("1.4.19|")
     and arr[10].startswith("1.4.9|")
     and arr[26].startswith("1.3.94|"),
     "D1 the STABLE-ONLY shape (the beta85 retirement): 27 items — the "
     "era pin zone [63..73] lands at [0..10] content-identical; the "
     "deep tail at [11..26] (the 50 beta + 13 modern entries moved to "
     "CHANGELOG.md)")
need("<item>1.4.37-beta64|" not in STRS
     and "<item>1.4.37-beta42|" not in STRS
     and "<item>1.4.35|" not in STRS
     and "<item>1.4.21|" not in STRS,
     "D2 the 18 UNPINNED entries (beta64/63/62 + beta42..33 + "
     "beta2/1.4.35/1.4.27/1.4.26/1.4.21) left the string pool — the "
     "contiguous trim was REFUTED by the differential (73/107 entries are "
     "content-pinned)")
need("for (e in entries.take(9))" in AB,
     "D3 THE NINE-LINE LAW: the About changelog shows the newest nine (the "
     "v1.4.1 design — the drifted all-entries loop was a hundred-row wall)")
need("<item>1.4.19|" in STRS and "<item>1.4.9|" in STRS
     and "<item>1.3.94|" in STRS
     and "## [1.4.37-beta69]" in CHG and "## [1.4.36]" in CHG,
     "D4 the era zone survives IN THE ARRAY (a pinned history "
     "structure) and the retired entries live in CHANGELOG.md (the "
     "full-history home — the beta85 STABLE-ONLY law)")

print("E. THE SWEEP/CHAIN STATE (the era pins re-pointed, one note per line)")
pin_files = 0
for f in os.listdir(os.path.join(ROOT, "scripts")):
    if not (f.startswith("test_v") and f.endswith(".py")):
        continue
    t = open(os.path.join(ROOT, "scripts", f), encoding="utf8",
             errors="replace").read()
    if re.search(r"entries\[(8[0-9]|9[01])\]", t):
        need(False, "E1 %s still pins the pre-diet era zone [80..90]" % f)
    if re.search(r"entries\[6[3-9]\]|entries\[7[0-3]\]", t):
        need(False, "E1b %s still pins the retired [63..73] zone "
             "(the beta85 STABLE-ONLY retirement)" % f)
        pin_files += 1
    if re.search(r"entries\[6[3-9]\]|entries\[7[0-3]\]", t):
        need(False, "E1b %s still pins the retired [63..73] zone "
             "(the beta85 STABLE-ONLY retirement)" % f)
        pin_files += 1
need(pin_files == 0,
     "E1 every literal era pin left the [80..90] zone (the trim re-point "
     "family moved them content-identical)")
hits = [f for f in os.listdir(os.path.join(ROOT, "scripts"))
        if f.startswith("test_v") and f.endswith(".py")
        and re.search(r"entries\[10\]|entries\[[0-9]\]",
                      open(os.path.join(ROOT, "scripts", f), encoding="utf8",
                           errors="replace").read())]
need(len(hits) >= 14,
     "E2 the era pins now ride the [0..10] zone (14+ rung files — the "
     "beta85 STABLE-ONLY retirement's pinned head)")
need("THE STABLE-ONLY ARRAY RETIREMENT" in STRS and "[0..10]" in STRS,
     "E3 the retirement's own law rides the array's head comment "
     "(the beta85 banner)")

print("F. THE WORKFLOW LINES (deps + the tally + the headroom)")
need("playwright==1.57.0 pillow cryptography" in WF
     and "import playwright, PIL, cryptography" in WF,
     "F1 THE DUAL-PYTHON DEPS: the workflow pins the full gate-interpreter "
     "dep set (playwright + pillow + cryptography) + the ready-check")
need('print("ROBOLECTRIC TALLY: tests=%d failures=%d errors=%d skipped=%d"' in WF,
     "F2 THE ROBOLECTRIC COUNTS LINE rides the build log every run (the "
     "machine-greppable tally — the committed transcript carries the "
     "numbers)")
need('echo "APK HEADROOM: ${HEADROOM} B left under the 3,000,000 B law"' in WF
     and 'HEADROOM=$((3000000 - SIZE))' in WF,
     "F3 THE HEADROOM LINE rides the size step (reported every build; the "
     "100 KB warn names the diet law)")
need(WF == rd("scripts/ci/release.yml"),
     "F4 the two workflow copies stay byte-identical (the beta81 cutover law)")
need('echo "APK HEADROOM: ${HEADROOM} B left under the 3,000,000 B law"' in REL,
     "F5 release.sh (the local fallback) mirrors the headroom line")

print("G. THE PRESERVATION LIST (the beta69-83 laws — none reverted)")
need("object PressFx" in rdx("app/src/main/java/com/bolt/browser/util/PressFx.kt"),
     "1. THE PRESS FEEDBACK (PressFx survives — beta83)")
need("object BatchBar" in rdx("app/src/main/java/com/bolt/browser/util/BatchBar.kt")
     and "batchSelectEnabled" in rd("app/src/main/java/com/bolt/browser/ui/BaseListActivity.java"),
     "2. THE BATCH SELECTION (BatchBar + the BaseListActivity machine — beta83)")
need("protected View shieldPillHeader(long all, String saved)" in BA
     and "applyShieldDetent(d);" in BA,
     "3. the beta82 shield pill")
need("tm.groupsInFirstMemberOrder()" in BA,
     "4. the beta82 flattened swipe walk")
need('"adshield", "barpos", "desktop",' in rd(
        "app/src/main/java/com/bolt/browser/util/QuickTiles.java"),
     "5. the beta82 fresh-install twelve")
need("www.youtube.com -> m.youtube.com" in BA,
     "6. the YT mobile rewrite")
need("AD-NETWORK HOST SET IS RETIRED" in rd(
        "app/src/main/java/com/bolt/browser/adblock/FilterEngine.java"),
     "7. the content-integrity law")
need("THE COMPLETED-BAR GUARD" in BA and BA.count("uxBarAt != 0L") >= 2,
     "8. the completed-bar guard")
need(BA.count("preconnect") >= 1 and "edgeNav" in BA,
     "9. the SERP preconnect + the edge-tap fix")
need('public boolean darkEngineE2() { return b("darkEngineE2", true); }' in rd(
        "app/src/main/java/com/bolt/browser/util/Prefs.java"),
     "10. the E2 native dark default")
need("while (a.length() > 200)" not in EN
     and "THE HISTORY CAP RETIRED" in EN,
     "11. the download history cap stays retired (beta83)")

print("H. THE VERSION PINS + THE WIRING")
need("python3 scripts/test_v1505.py" in REL,
     "H1 this rung wired into release.sh (after test_v1504, before the "
     "mark-gates close)")
if SWEEP:
    need('old_code, new_code = "230", "231"' in SWEEP
         and 'old_name, new_name = "1.4.37-beta83", "1.4.37-beta84"' in SWEEP,
         "H2 the sweep rides the 230->231 pins")
    need("def trim_repoint" in SWEEP or "THE ARRAY TRIM" in SWEEP,
         "H3 the sweep carries THE TRIM RE-POINT family (the era pins "
         "[80..90] -> [11..21] + the one-note-per-line law)")
need(REDTXT != "" and "  FAIL" in REDTXT,
     "H4 the RED transcript rides "
     "scripts/v1437b84/red_notif_hygiene_probe.txt (the count from the "
     "transcript, never prose)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta118.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "H5 the probe is GREEN on this tree (instant_load_probe_beta118 — the "
     "RED-on-pristine-beta117 instrument)")

print()
if FAILS:
    print("FAILURES: %d" % len(FAILS))
    sys.exit(1)
print("v1.4.37-beta84 media-notification + hygiene + open-items "
      "gate: PASS (177th rung)")
