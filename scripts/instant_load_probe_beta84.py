#!/usr/bin/env python3
"""instant_load_probe_beta84.py — v1.4.37-beta84 THE MEDIA-NOTIFICATION
FIX + #3 THE HYGIENE ROUND + #5 THE OPEN ITEMS round's RED->GREEN
instrument.

RED exit-1-BY-DESIGN on the pristine beta83 tree (the tag
v1.4.37-beta83's code tree = 61384287 / the head 4ffb5a03: NO ic_notif_*
drawables, the ?attr clobbered family still referenced by every
notification builder, setLargeIcon(artCopy()) with no logo fallback, the
version pins read 230/1.4.37-beta83, MAINTAINER.md at 709 KB with no
archive, the 107-item about_changelog array under the drifted
all-entries loop, no headroom/tally/deps lines in the workflow) / GREEN on
this tree.

The round (the task book of 2026-12-27): (A) the notification monochrome
set — the beta57 merge's ?attr/colorTint clobber (SystemUI's own theme
cannot resolve it -> blank icons that still tap) repaired under nine
DEDICATED white alpha-only drawables, every notification surface
re-pointed, the large-icon logo fallback, the accent color; (B) #3 the
version-stamp agreement; (C) #3 the MAINTAINER compression (the archive
split); (D) #3 the array trim (the ~85 KB arsc diet) + the nine-line law;
(E) the workflow lines (deps + the Robolectric tally + the headroom);
(F) the preservation + the version pins."""
import os
import re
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
WF = rd(".github/workflows/release.yml")
REL = rd("scripts/release.sh")
MAINT = rd("MAINTAINER.md")
ARCH = rdx("MAINTAINER-ARCHIVE.md")

NOTIF_ICONS = ["ic_notif_bolt", "ic_notif_play", "ic_notif_pause",
               "ic_notif_prev", "ic_notif_next", "ic_notif_close",
               "ic_notif_download", "ic_notif_script", "ic_notif_expand"]


def icon_xml(name):
    return rdx("app/src/main/res/drawable/%s.xml" % name)


print("== A. THE NOTIFICATION MONOCHROME SET ==")
for n in NOTIF_ICONS:
    x = icon_xml(n)
    body = re.sub(r"<!--.*?-->", "", x, flags=re.S) if x else ""
    need(x != "" and 'fillColor="#FFFFFFFF"' in body
         and "?attr" not in body and "strokeColor" not in body,
         "A1 %s.xml — white alpha-only, never ?attr (the SystemUI law)" % n)
need(".setSmallIcon(R.drawable.ic_notif_bolt)" in MCS
     and ".setSmallIcon(R.drawable.ic_notif_bolt)" in MW,
     "A2 the media + watchdog smallIcons ride the white Bolt mark")
need("R.drawable.ic_notif_prev" in MCS
     and "R.drawable.ic_notif_pause" in MCS
     and "R.drawable.ic_notif_play" in MCS
     and "R.drawable.ic_notif_next" in MCS
     and "R.drawable.ic_notif_close" in MCS,
     "A3 the four media actions ride the set")
need("R.drawable.ic_notif_download" in EN
     and "R.drawable.ic_notif_close" in EN,
     "A4 the download notifications ride the set")
need("R.drawable.ic_notif_script" in BA
     and "R.drawable.ic_notif_expand" in PIP,
     "A5 the userscript + PiP RemoteAction ride the set")
need(".setColor(com.bolt.browser.util.Fx.accent(this))" in MCS,
     "A6 the accent color rides the media notification")
need("private Bitmap boltLogo()" in MCS
     and ".setLargeIcon(art != null ? art : boltLogo())" in MCS,
     "A7 the logo fallback: no artwork -> the full-color Bolt brand logo "
     "(freshly decoded per post — the API-29 no-art case the owner saw)")
need("R.drawable.ic_notify_media" not in MCS + MW
     and "R.drawable.ic_ntf_" not in MCS,
     "A8 the clobbered family no longer feeds any media notification")

print("== B. THE VERSION-STAMP AGREEMENT ==")
need("versionCode 231" in GRADLE and 'versionName "1.4.37-beta84"' in GRADLE,
     "B1 build.gradle 231 / 1.4.37-beta84 (the source of truth)")
need(CHG.startswith("# Changelog\n\n## [1.4.37-beta84]"),
     "B2 the CHANGELOG top mirrors it")
m = re.search(r'<string-array name="about_changelog">(.*?)</string-array>',
              STRS, re.S)
arr = re.findall(r"<item>(.*?)</item>", m.group(1), re.S)
need(arr and arr[0].startswith("1.4.37-beta84|"),
     "B3 the About array's [0] mirrors it")
need("packageManager.getPackageInfo(packageName, 0)" in AB,
     "B4 the About chip derives from the installed package (no drift)")
need('"app start v" + vn' in BOLTAPP
     and "com.bolt.browser.BuildConfig.VERSION_CODE" in BOLTAPP,
     "B5 the app-start diag derives from PackageManager + BuildConfig")

print("== C. THE MAINTAINER COMPRESSION (the archive split) ==")
need(len(MAINT.encode("utf8")) < 60000,
     "C1 the live reference under 60 KB (was 709,654 B)")
need(ARCH != "" and len(ARCH.encode("utf8")) > 600000,
     "C2 the archive carries the full pre-CI history verbatim")
need("## THE SECRET LAW" in MAINT and "## THE LOOP LAW" in MAINT
     and "## Anti-recycle / sandbox-wipe protection" in MAINT
     and "## THE PRESERVATION LIST" in MAINT
     and "## THE SIZE-HEADROOM AUDIT" in MAINT,
     "C3 the laws + the standing sections stay accessible live")

print("== D. THE ARRAY DIET + THE NINE-LINE LAW ==")
need(len(arr) == 90 and arr[0].startswith("1.4.37-beta84|")
     and arr[63].startswith("1.4.19|"),
     "D1 the 90-item shape (the era pin zone at [63..73])")
need("for (e in entries.take(9))" in AB,
     "D2 the About section shows the newest nine (the v1.4.1 design "
     "restored)")
need("<item>1.4.37-beta64|" not in STRS
     and "<item>1.4.35|" not in STRS,
     "D3 the 18 unpinned entries left the pool (the 28,783 B diet; the "
     "contiguous trim was refuted — the array is a pinned history "
     "structure)")

print("== E. THE WORKFLOW LINES ==")
need("playwright==1.57.0 pillow cryptography" in WF,
     "E1 the dual-python dep set pinned (playwright + pillow + cryptography)")
need('print("ROBOLECTRIC TALLY: tests=%d failures=%d errors=%d skipped=%d"' in WF,
     "E2 the Robolectric counts line rides the build log")
need('echo "APK HEADROOM: ${HEADROOM} B left under the 3,000,000 B law"' in WF,
     "E3 the headroom line rides the size step")
need(WF == rd("scripts/ci/release.yml"),
     "E4 the two workflow copies stay byte-identical")

print("== F. THE PRESERVATION + THE PINS ==")
need("object PressFx" in rdx("app/src/main/java/com/bolt/browser/util/PressFx.kt")
     and "object BatchBar" in rdx("app/src/main/java/com/bolt/browser/util/BatchBar.kt"),
     "F1 the beta83 press + batch laws ride")
need("protected View shieldPillHeader(long all, String saved)" in BA,
     "F2 the beta82 shield pill rides")
need("www.youtube.com -> m.youtube.com" in BA,
     "F3 the YT mobile rewrite rides")
need("while (a.length() > 200)" not in EN,
     "F4 the download cap stays retired")

print()
if FAILS:
    print("FAILURES: %d" % len(FAILS))
    sys.exit(1)
print("v1.4.37-beta84 media-notification + hygiene + open-items probe: PASS")
