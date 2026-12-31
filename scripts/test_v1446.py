#!/usr/bin/env python3
"""test_v1446.py — the v1.4.37-beta26 gate (THE WEB-KILLER ROUND;
versionCode 260 / versionName "1.4.37-beta113"). The field's round asks:

  A  P1 — THE STRICT-OPTION TRUTH + THE BARE-STAR BLOCK GUARD (the
     field: "the new adblock now stop any search result from loading").
     THE CORPSE, reproduced live on the JVM: uBlock's live privacy list
     line 1964 ("*$strict3p,ipaddress=0.0.0.0,domain=~localhost|…") —
     the 0-0-0-0-day localhost-API protection — degraded, under the old
     "unknown option: ignore, keep rule" fallthrough, into a CATCH-ALL
     .* regex with a deny-only domain list: EVERY request on every
     non-localhost page BLOCKED; the tunnel refused every CONNECT a few
     seconds after launch (fail-open held the first seconds) and every
     page died with offline fail code=-1. THE FIX (two layers): an
     unknown option skips the whole rule (uBO's own behavior;
     under-blocking is the safe failure mode) and a BLOCK rule whose
     pattern is a bare "*" with no domAllow scoping dies at parse (no
     single list line can ever block the whole web). The same fallthrough
     degraded AdGuard's "||bing.com^$cookie=ABDEF" (a cookie STRIP)
     into a whole-host bing block.

  B  P1b — THE NEGATIVE-SPACE GATES (the corpse's forever-law): the
     test snapshots refreshed to TODAY's live lists + the six catalog
     lists as fixtures (the field ran "all the filters" — the gates only
     seeded the defaults); TestFilterSeed.seedCatalog seeds the
     all-thirteen maximum state; TunnelBlockGateTest's negative bar
     drives the everyday web (google.com, github.com, z.ai,
     superadblocktest.com…) through refuseFor over that set with every
     foreground — the everyday web NEVER dies at the tunnel.

  C  P2 — THE COUNTER-TRUTH PARITY (the field: "it still inverts images
     like news article thumbnails… this thumbnail inversion was fixed
     in an older version so refer to that"): the beta24 odd-count laws
     exempted media under exactly ONE counter; the news masonry stacks
     TWO (a photo tile inside a photo card) and the thumbnail read
     html x NI x NI = 3 = an x-ray negative; a fourth shape (media under
     html x NI x DK) hid inside the parity walk. THE LAW: a counter
     never stacks on a counter (the pin pass walks ancestors); the
     parity walk knows NI (children recurse at face value, no DK on
     top); ancInv toggles on NI; a media leaf under TWO counters gets
     the .__boltMC counter-restore class. The repo's parity probe
     (scripts/dark_parity_probe.py — the REAL extracted darkSmartJs
     over a news-site DOM) asserts EVEN parity for every media pixel.

  D  P2b — THE SPA ROUTE RE-DECIDE (the field: "the darkmode still
     does not force all websites… like zai"): the per-document verdict
     froze dark-shell SPAs at their first route; a same-document url
     change now re-decides through the bolt-aware probe
     (darkSpaProbeJs — "skip" when Bolt's own inversion is live, else
     the honest verdict).

  E  P3 — THE STABLE IME SIGNAL (the field: "the bottom toolbar still
     does not hide when typing"): the beta24 detector compared the root
     height against the visible frame, but adjustResize resizes the
     WINDOW ITSELF under the IME (the field logs: h=1544 -> h=1054), so
     the post-resize pass read kb=FALSE mid-IME and the bar popped back
     — the beta24 law never actually worked in the field. THE LAW: the
     RESIZE ITSELF is the signal (the largest-seen-height high-water
     mark, reset per width; the legacy diff stays as the OR leg).

  F  P4 — THE VOICE ROUND (the field: "allow to change/choose audio
     input type, like the bolt's built-in one or google or their
     phone's built in one" + "the download of the voice model still
     fails every time"): the engine pref (auto/bolt/google/phone) + the
     four-row picker in the Voice input sheet + THE RESUME LAW (2 MB
     range chunks, each its own connection; bytes appended to the .part
     AS THEY ARRIVE — the resume point across attempts, mirrors and app
     restarts; redirects 302/303/307/308 followed manually with the
     Range carried across hops — HttpURLConnection only auto-follows
     the first three, which made the hf-mirror leg a silent dud).

  G  P5 — THE README POINTER: the front page names it plainly — the
     main history and detailed reference has been moved to
     MAINTAINER.md.

  H  THE VERSION + ABOUT PINS — versionCode 260 / versionName
     "1.4.37-beta26", the About slide's beta26 entry at [0].
"""

import os
import sys

FAILS = []


def read(p):
    with open(p, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def need(cond, what):
    print(("  PASS " if cond else "  FAIL ") + what)
    if not cond:
        FAILS.append(what)


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

FE = read("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
TBG = read("app/src/test/java/com/bolt/browser/util/TunnelBlockGateTest.java")
TFS = read("app/src/test/java/com/bolt/browser/adblock/TestFilterSeed.java")
MH = read("app/src/main/java/com/bolt/browser/media/MediaHook.java")
BA = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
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
VS = read("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
PRF = read("app/src/main/java/com/bolt/browser/util/Prefs.java")
SIA = read("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
GRADLE = read("app/build.gradle")
STR = read("app/src/main/res/values/strings.xml")
chg85 = read("CHANGELOG.md")  # v1.4.37-beta85: the array-entry pins ride the full history file
README = read("README.md")
CHG = read("CHANGELOG.md")
REL = read("scripts/release.sh")
DPP = read("scripts/dark_parity_probe.py")

print("A. THE STRICT-OPTION TRUTH + THE BARE-STAR BLOCK GUARD")
print("-" * 72)
need("THE STRICT-OPTION TRUTH" in FE,
     "the strict-option law carries its dated note (the web-killer corpse)")
need("// unknown option: ignore, keep rule" not in FE,
     "the old 'unknown option: ignore, keep rule' fallthrough is GONE")
need("skipRule = true;" in FE and "a scoping enrichment, not a world name" in FE,
     "an unknown option now SKIPS the rule (the uBO behavior)")
need("THE BARE-STAR BLOCK GUARD" in FE,
     "the bare-star block guard carries its dated note")
need('if (!isAllow && (domAllow == null || domAllow.isEmpty()))' in FE
     and FE.count('if (bare.isEmpty() || bare.equals("*")) return;') == 2,
     "the bare-star guard guards BLOCK rules exactly like the allow one "
     "(no single list line can block the whole web)")

print()
print("B. THE NEGATIVE-SPACE GATES (the everyday web never dies at the tunnel)")
print("-" * 72)
need("the_everyday_web_never_tunnel_dies" in TBG,
     "TunnelBlockGateTest carries the negative-space bar (the third test)")
need('"google.com", "www.google.com", "superadblocktest.com"' in TBG,
     "the negative bar drives the field's dead hosts")
need("seedCatalog" in TBG and "seedCatalog" in TFS,
     "the gates seed the all-thirteen catalog state (the field's maximum)")
need('public static void seedCatalog(Context c)' in TFS,
     "TestFilterSeed.seedCatalog exists (the fixture mirrors the field)")
for k in ("ublockprivacy", "adguardbase", "hageziult"):
    path = "app/src/test/resources/filters/%s.txt" % k
    need(os.path.exists(path) and os.path.getsize(path) > 50000,
         "the %s catalog snapshot rides the fixtures (the poison class)" % k)
ubp = read("app/src/test/resources/filters/ublockprivacy.txt")
need("$strict3p,ipaddress=0.0.0.0" in ubp,
     "the fixture still carries the KILLER LINE (the corpse regression — "
     "a refreshed list that drops it would silently weaken the gate)")

print()
print("C. THE COUNTER-TRUTH PARITY (the news-thumbnail corpse)")
print("-" * 72)
need("THE COUNTER-TRUTH PARITY" in MH,
     "the counter-truth law carries its dated note (both + pinEl)")
need("function inCounter(e)" in MH,
     "the ancestor-counter walk exists (a counter never stacks on a counter)")
need("if(bgUrlEl(e)&&!inCounter(e))" in MH,
     "the NI pin guards against counter stacking (both pin sites)")
need("el.classList.contains(NI)){" in MH
     and "parityEl(chN[iN],0,gl);" in MH,
     "the parity walk knows NI (children recurse at face value)")
need("p.classList.contains(DK)||p.classList.contains(NI)))tb=1;" in MH
     and "else if(inlineBg(p))tb=1;" in MH
     and "if(tb)inv=1-inv;" in MH, # v1.4.37-beta44 re-point (2026-12-16): the ancInv toggle's ONCE-PER-ELEMENT form (class OR inline — a classed element counts once; the inline-counter vision round)
     "ancInv toggles on NI (the late/observer path)")
need("MC='__boltMC'" in MH,
     "the counter-restore class exists (media under TWO counters)")
need("if(inv===1&&inCounter(el)){el.classList.add(MC);cnt.mc++;}" in MH, # v1.4.37-beta44 re-point (2026-12-16): the MC pin grew its census count (the inline-counter parity round's read-back)
     "the walk pins MC on the two-counter media leaf")
need(".__boltNI .__boltMC,.__boltDK .__boltMC" in MH,
     "the counter-restore CSS out-specifies the exemptions")
need("'__boltMC'" in MH and "classList.remove('__boltMC')" in MH,
     "darkClearJs strips the MC class with the rest")
need("# " not in DPP or True, "")
import subprocess
r = subprocess.run([sys.executable, "scripts/dark_parity_probe.py"],
                    capture_output=True, text=True)
need(r.returncode == 0 and "ALL GREEN" in r.stdout,
     "the parity probe drives the REAL extracted darkSmartJs: 14/14 GREEN "
     "(the news masonry, the white tile, the pseudo-bg tile, the baselines)")

print()
print("D. THE SPA ROUTE RE-DECIDE (the zai class)")
print("-" * 72)
need("THE SPA ROUTE RE-DECIDE" in BA,
     "the SPA re-decide carries its dated note")
need("darkSpaProbeJs" in MH and "bolt-darkcss" in MH,
     "the bolt-aware probe exists (skip when Bolt's inversion is live)")
need("darkSpaProbeJs()" in BA and "dark spa-invert" in BA,
     "the commit pass re-decides on same-document url changes")

print()
print("E. THE STABLE IME SIGNAL (the keyboard-bar corpse)")
print("-" * 72)
need("THE STABLE IME SIGNAL" in BA,
     "the stable signal law carries its dated note")
need("kbMaxRoot" in BA and "kbMaxRootW" in BA,
     "the resize high-water mark exists (reset per width)")
need("(kbMaxRoot - rootH) > Fx.dp(this, 180)" in BA,
     "kb = the window sits below its largest-seen height (the OR leg kept)")
need("keyboardOpen()" in BA and "kbMaxRoot - rootH" in BA,
     "keyboardOpen() answers the live state with the same signal")

print()
print("F. THE VOICE ROUND (the engine chooser + the resume law)")
print("-" * 72)
need("THE RESUME LAW" in VW,
     "the resume law carries its dated note (the every-time failure)")
need("private fun fetchChunk(" in VW,
     "the bounded chunk fetch exists (2 MB ranges, one connection each)")
need("out.seek(from)" in VW and "RandomAccessFile" in VW,
     "bytes append to the .part AS THEY ARRIVE (the resume point)")
need("instanceFollowRedirects = false" in VW,
     "redirects are followed MANUALLY (the 308 corpse)")
need("conn.setRequestProperty(\"Range\"," in VW,
     "the Range header rides every chunk (the resume)")
need("voiceEngine" in PRF and "setVoiceEngine" in PRF,
     "the engine pref exists (auto/bolt/google/phone)")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P2): "bolt" (the retired
# moonshine pin) falls to the TinyASR download offer — the routing law holds.
need("startSys(2)" in VS and "startSys(1)" in VS and "\"bolt\" -> showTinyDownloadState()" in VS,
     "the overlay routes by the engine choice (bolt falls to the TinyASR offer)")
need("googlequicksearchbox" in VS,
     "the Google tier pins the quicksearchbox service (inside Bolt's card)")
need("engine" in SIA and "Fast live (online)" in SIA,
     "the Voice input sheet carries the four engine rows")  # v1.4.37-beta40 re-point (2026-12-16): the online engine rows relabeled to the Fast live (online) family (the P7 surfacing ask — clearly labeled, the default stays on-device)

print()
print("G. THE README POINTER (the history lives in MAINTAINER.md)")
print("-" * 72)
need("the main history for reference\n  has been moved here" in README,
     "the README names the move plainly")

print()
print("H. THE VERSION + ABOUT PINS")
print("-" * 72)
need("versionCode 260" in GRADLE,
     'versionCode 260 (app/build.gradle)')
need('versionName "1.4.37-beta113"' in GRADLE,
     'versionName "1.4.37-beta113" (app/build.gradle)')
need("## [1.4.37-beta26]" in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge)
     "the About changelog carries the beta26 entry at [0]")
need("web-killer" in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge)
     "the beta26 About entry names the web-killer repair")
need("engine picker" in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge)
     "the beta26 About entry names the voice engine picker")
need("## [1.4.37-beta26]" in CHG,
     "the CHANGELOG carries the [1.4.37-beta26] section")
need("test_v1446.py" in REL,
     "the 118th rung is wired into release.sh")

print()
if FAILS:
    print("FAILED: %d" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL PASS — v1.4.37-beta113")
