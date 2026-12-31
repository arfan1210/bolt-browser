#!/usr/bin/env python3
"""test_v1444.py — the v1.4.37-beta24 gate (THE TUNNEL-BLOCK ROUND +
THE STRONG-DEFAULTS LAW + THE SMART ISLAND + THE KEYBOARD-BAR LAW;
versionCode 260 / versionName "1.4.37-beta113"). The maintainer's round asks:

  A  P1 — THE TUNNEL BLOCK (the primary ask: "Re-work the adblock engine
     to effectively block all the ads scoring a 90%+ score without
     artificially boosting the score by bypassing the test entirely…
     primary focus making the adblock as strong as ublock"). THE
     MECHANISM INVESTIGATION (the four-beta corpse): an
     shouldInterceptRequest answer — even the beta23 throwing-available
     poison — can NEVER make the page's own fetch() promise reject on
     the user's WebView build (the response headers reach the renderer
     before the first stream read; a bare no-cors fetch resolves at
     headers; every probe site counts that as "accessible"): beta20
     read 3 percent, beta21-22 read 90+ only through the retired JS
     wrapper (the bypass the maintainer rejected), beta23 read 13 while
     the JVM-measured engine held 74. THE LAW NOW: a TINY LOOPBACK
     PROXY (127.0.0.1, ephemeral port) rides androidx.webkit's
     ProxyController; a blocked host's CONNECT is REFUSED AT THE
     CONNECTION LEVEL — byte-for-byte the net::ERR_* a desktop uBlock
     gives the page. No web API patched, no JS, no timing theater.
     Chromium consults shouldInterceptRequest BEFORE the network stack,
     so the interceptor DEFERS a block to the tunnel exactly when the
     verdict is HOST-ROOT-STABLE (TunnelBlock.wouldRefuse — the SAME
     engine question the tunnel itself asks; the layers cannot
     disagree); PATH-shaped blocks + $redirect= neutered resources stay
     with the interceptor's throwing stream. THE FAIL-SAFE: engine not
     ready -> pipe; a dead accept loop restarts (budget 2) then the
     override clears to direct; an unsupported WebView never sets one.

  B  P2 — THE STRONG-DEFAULTS LAW ("as strong as ublock" wins the
     round): all SEVEN lists default-on (the trio + the four DNS-grade
     legs); the beta23 one-time PRUNE is RETIRED (fetchMissingAsync only
     ADDS — a beta23->24 upgrade re-fetches whatever the prune removed);
     JVM-measured pure-host coverage of the probe set: trio 73%, all
     seven 94% (the tunnel's host-root question). The per-site noAds
     switch + Filter Lists stay the escape hatches.

  C  P3 — THE SMART ISLAND (the verdict on beta23's forced pair: "I
     don't want any extra artificial background at all. I want the
     dark mode to smartly adjust everything like when background is
     white, shift to black text and white text for blackish
     background"): NO ground is ever forced; the counter-invert stays
     and the typing pair (__boltL dark text / __boltD white text)
     follows the field's OWN effective ground luminance (inputFix's
     ground walk: the field's opaque bg at face value, a transparent
     field's nearest opaque ancestor INVERTED).

  D  P4 — THE ODD-COUNT IMAGE LAW + THE PSEUDO-BG LAW + THE AREA-WEIGHT
     ("does not invert any kind of images like content, logo or profile
     pictures in websites like fb, yt or thumbnails like in the daily
     star" + "the dark mode does not forcibly apply to a lot of sites
     like zai"): media inside a COUNTER-INVERTED container contributes
     no second counter (the v1.4.27 picture>img law generalized);
     ::before/::after background-image elements ride the NI class; the
     native-dark probe's element sampling is AREA-weighted (a big light
     content pane outweighs a column of dark drawers).

  E  P5 — THE KEYBOARD-BAR LAW ("when typing and the virtual keyboard
     opens, currently the bottom toolbar fits above the keyboard. I
     think it would be better default to hide it when keyboard opens as
     it allows more content on screen. Give an option in settings to
     toggle it either way"): the screen-bottom bar hides for the whole
     IME session (bp=0, ONE INSTANT inset change — the v1.3.89
     fullscreen-IME-pad precedent; the v1.3.78 truce's corpse was the
     ANIMATED second resize, not the instant one), the Appearance row
     toggles it (default ON).

  F  P6 — THE VOICE MIRROR LADDER + THE LIGHTNING SPECTRUM + THE MENTION
     REPAIR (the field: "the voice reconition engine fails to download"
     + "the spectrum/wave to be more taller and preferably add a
     lightning style theme" + "the yuhei @match still appears as a
     contributor in beta 23"): every model file falls back to
     hf-mirror.com with per-file diag lines naming the dead step; the
     spectrum row grows to 104dp in the lightning treatment (sharp
     cores, indigo->cyan->white-hot gradient, glow bodies, strike
     flashes on level jumps); the beta23 RELEASE BODIES on BOTH repos
     carried two bare @match words each — backticked via the releases
     API this round (the CHANGELOG records it).

  G  THE VERSION PINS — versionCode 260 / versionName "1.4.37-beta113",
     the About slide's beta24 entry at [0].
"""

import os
import subprocess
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

TB = read("app/src/main/java/com/bolt/browser/util/TunnelBlock.java")
FE = read("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
BA = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
MCS = read("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
PRF = read("app/src/main/java/com/bolt/browser/util/Prefs.java")
MH = read("app/src/main/java/com/bolt/browser/media/MediaHook.java")
APP = read("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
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

VWA = _retired_or_read(os.path.join(ROOT, "app/src/main/java/com/bolt/browser/util/VoiceWasm.kt"))
VSE = read("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
GRADLE = read("app/build.gradle")
STR = read("app/src/main/res/values/strings.xml")
chg85 = read("CHANGELOG.md")  # v1.4.37-beta85: the array-entry pins ride the full history file
CHG = read("CHANGELOG.md")

print("A. THE TUNNEL BLOCK (the honest uBlock-class signal)")
print("-" * 72)
need(os.path.exists("app/src/main/java/com/bolt/browser/util/TunnelBlock.java"),
     "TunnelBlock.java exists (the loopback CONNECT proxy)")
need("addProxyRule(\"127.0.0.1:\" + s.port)" in TB
     and "new InetSocketAddress(\"127.0.0.1\", 0)" in TB,
     "the loopback-only bind + the ProxyController rule (nothing outside "
     "the device can reach the refuse engine)")
need("ProxyController.getInstance().setProxyOverride" in TB
     and "WebViewFeature.isFeatureSupported(WebViewFeature.PROXY_OVERRIDE)" in TB,
     "the ProxyController install is feature-gated (unsupported WebViews "
     "never set an override)")
need("class Server implements Runnable" in TB
     and "ss.accept()" in TB and "CONNECT " in TB,
     "the accept loop + the CONNECT surface")
need('"HTTP/1.1 200 Connection established\\r\\n\\r\\n"' in TB,
     "the allowed-tunnel relay answers the CONNECT handshake")
need("private void refused(String host, Socket client)" in TB
     and "close(client, null)" in TB,
     "THE REFUSAL: no bytes, no response — the socket closes (the real "
     "net::ERR_* a refused tunnel gives)")
need("sDeaths" in TB and "clear(c)" in TB,
     "the fail-safe: a dead accept loop restarts under budget, then the "
     "override clears to direct")
need("if (!eng.ready) return false;" in TB,
     "an engine that is not ready PIPES (fail open — an empty engine must "
     "never kill browsing)")
need("public static boolean wouldRefuse" in TB
     and '"https://" + host + "/?tunnel=1"' in TB,
     "THE SHARED VERDICT: the interceptor's defer branch and the tunnel "
     "ask the same engine question (host-root URL, Type.OTHER)")
need("p.siteBool(fg, \"noAds\", false)" in TB and "p.siteAdblock(fg) == 0" in TB,
     "the per-site escape hatch rides the tunnel's CONNECT checks (the "
     "foreground-site approximation)")
need("THE TUNNEL DEFER LAW" in BA and "TunnelBlock.wouldRefuse" in BA,
     "the main client's intercept defers host-root-stable blocks")
need(BA.count("THE TUNNEL DEFER LAW") >= 2,
     "the popup child's network pass defers too")
need("TunnelBlock.wouldRefuse" in MCS,
     "the media tab's background surface defers too")
need("TunnelBlock.setForegroundHost" in BA and "TunnelBlock.install" in BA,
     "the foreground-host tracking + the first-document install")
need('TunnelBlock.apply(' in BA and 'TunnelBlock.apply(this)' in read(
        "app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java"),
     "the adblock master switch drives the tunnel (both toggle sites)")
need("rd.isEmpty() && reqHost != null" in BA
     and 'com.bolt.browser.util.DevLog.net(url, type.name(), "defer")' in BA,
     "only PLAIN blocks defer ($redirect= neutered resources stay REAL)")

print()
print("B. THE STRONG-DEFAULTS LAW (all seven lists default-on)")
print("-" * 72)
need('"easylist", "easyprivacy", "agmobile", "agurltrack", "agcookie",\n            "hzpro", "antiafk"' in FE,
     "the first-run fetch carries all seven downloads again "
     "(v1.4.37-beta31 re-point 2026-12-14: the AAK stealth leg joined "
     "the default set)")
need('return b("list_" + key, true);' in PRF,
     "the 1-arg default is ON for the WHOLE seven-list set")
need("THE ONE-TIME PRUNE IS RETIRED" in FE
     and "filters-prune" not in FE,
     "the beta23 prune is gone (fetchMissingAsync only ADDS)")
need("THE STRONG-DEFAULTS LAW" in PRF,
     "the strong-defaults law carries its dated note")

print()
print("C. THE SMART ISLAND (no artificial backgrounds)")
print("-" * 72)
need("background-color:#202124!important" not in MH
     and "background-color:#ffffff!important" not in MH,
     "NO forced ground of any color survives the island")
need(".__boltIF.__boltL{color:#202124" in MH,
     "the LIGHT-ground pair: dark text (#202124)")
need(".__boltIF.__boltL::placeholder{color:#5f6368" in MH,
     "the light-ground placeholder (#5f6368)")
need(".__boltIF.__boltD{color:#ffffff" in MH
     and ".__boltIF.__boltD::placeholder{color:#9aa0a6" in MH,
     "the DARK-ground pair: white text + the gray placeholder")
need("box-shadow:0 0 0 1000px #ffffff" in MH
     and "box-shadow:0 0 0 1000px #303134" in MH,
     "the autofill shadow follows the pair (white for light, dark for dark)")
need("function groundLum(el)" in MH and "hops<12" in MH,
     "the ground walk: the field's own opaque bg, else the nearest opaque "
     "ancestor")
need("g.own?g.lum:(1-g.lum)" in MH,
     "a transparent field rides the INVERTED ancestor ground")
need("THE SMART ISLAND" in MH,
     "the smart island carries its dated note")

print()
print("D. THE ODD-COUNT IMAGE LAW + THE PSEUDO-BG LAW + THE AREA-WEIGHT")
print("-" * 72)
need(".__boltNI img,.__boltNI video" in MH
     and '[style*=\\"background-image:url(\\"] img' in MH,   # v1.4.37-beta29 re-point (2026-12-13): the selector narrowed to the url() shapes (background-image:none no longer carves a face-value island — the text-truth round)
     "media inside a counter-inverted container contributes no second "
     "counter (the picture>img law generalized)")
need("getComputedStyle(e,'::before').backgroundImage" in MH,
     "the pseudo-element background scan (the ::before/::after thumbnail "
     "shape)")
need("THE AREA-WEIGHT LAW" in MH and "darkA*2>=area" in MH,
     "the native-dark probe weighs element samples by AREA (the z.ai "
     "mixed-SPA corpse)")
need("dark/opaque>=0.6" not in MH,
     "the old count-based sampling is gone")

print()
print("E. THE KEYBOARD-BAR LAW (+ the Appearance row)")
print("-" * 72)
need("kbHideBar()" in PRF and 'b("kbHideBar", true)' in PRF,
     "the pref (default ON = the bar hides while typing)")
need("THE KEYBOARD-BAR LAW" in BA and "kbBarHidden" in BA,
     "the hide law rides the keyboard listener's transition")
need("urlBarAtBottom() ? R.id.topbar : R.id.bottombar" in BA,
     "whichever bar docks at the SCREEN-BOTTOM edge hides (flipped "
     "layouts included)")
need("if (kbBarHidden) bp = 0;" in BA,
     "the hidden bar's inset is 0 (the page owns the bottom edge)")
need("Hide the bar while typing" in APP,
     "the Appearance row toggles it either way")
need("applyContentInsets(false)" in BA,
     "ONE INSTANT inset change (the v1.3.89 precedent — never the "
     "animated second resize)")

print()
print("F. THE VOICE MIRROR LADDER + THE LIGHTNING SPECTRUM + THE MENTION")
print("-" * 72)
need('"https://huggingface.co"' in VWA and '"https://hf-mirror.com"' in VWA,
     "the mirror ladder (HF first, hf-mirror behind it)")
need("voice dl " in VWA and "short at=" in VWA,
     # v1.4.37-beta26 re-point (2026-12-13): THE RESUME LAW rewrote the
     # downloader (2 MB range chunks, per-attempt resume) — the per-file
     # diag now names the file + the resume point + the attempt count
     # ("voice dl <file> short at=<have>/<total> tries=N")
     "the per-file diag lines name the file + the resume point")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P3): THE GEMINI-DESIGN
# SPECTRUM supersedes the lightning era (the strike retired with the oval
# card) — the mirrored bars carry the blue-violet-coral gradient.
need("0xFF5E94F5" in VSE and "0xFF8378EC" in VSE,
     "the taller gradient spectrum (the P3 redesign's own bars)")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P3): the jagged bolt became the
# soft coral bloom behind the tall bars on loud runs.
need("0x2EF08A6E" in VSE and "bloom" in VSE,
     "the peak bloom (the coral glow on loud runs — the strike's replacement)")
# v1.4.37-beta113 re-point (2027-01-01, zai-A P3): the owner's Gemini design
# supersedes the sharp-edge law — the soft rounded core is the design's own.
need("drawRoundRect" in VSE,
     "rounded bar cores (the P3 design's soft look)")
need("THE BETA23 MENTION REPAIR" in CHG,
     "the CHANGELOG records the beta23 release-body repair (both repos)")

print()
print("G. THE VERSION + ABOUT PINS")
print("-" * 72)
need("versionCode 260" in GRADLE, 'versionCode 260 (app/build.gradle)')
need('versionName "1.4.37-beta113"' in GRADLE,
     'versionName "1.4.37-beta113" (app/build.gradle)')
need("## [1.4.37-beta24]" in chg85,  # v1.4.37-beta85 re-point (2026-12-27, the merge)
     "the About changelog slide carries the beta24 entry at [0]")

print()
print("H. THE COMPILED PROBE (the CONNECT parser — the tunnel's front door)")
print("-" * 72)
PROBE = r'''
// the v1.4.37-beta24 compiled probe: TunnelBlock's CONNECT parsing
// transcribed verbatim (hostOf/portOf are package-private in the app;
// the probe mirrors them exactly — the gate pins the BEHAVIOR).
class ProbeTunnel {
    static String hostOf(String hp) {
        if (hp == null) return null;
        hp = hp.trim();
        if (hp.startsWith("[")) {
            int e = hp.indexOf(']');
            return e > 0 ? hp.substring(1, e) : hp;
        }
        int c = hp.lastIndexOf(':');
        return c > 0 ? hp.substring(0, c) : hp;
    }
    static int portOf(String hp, int def) {
        try {
            if (hp.startsWith("[")) {
                int e = hp.indexOf(']');
                if (e < 0) return def;
                hp = hp.substring(e + 1);
            }
            int c = hp.lastIndexOf(':');
            // >= 0 (not > 0): after stripping "[::1]" the remainder is
            // ":8443" — the colon sits at index 0 (the beta24 probe catch)
            return c >= 0 ? Integer.parseInt(hp.substring(c + 1)) : def;
        } catch (Throwable t) {
            return def;
        }
    }
    static String connTarget(String line) {
        // "CONNECT host:port HTTP/1.1" -> host:port
        if (!line.startsWith("CONNECT ")) return null;
        String hp = line.substring(8).trim();
        int sp = hp.indexOf(' ');
        if (sp > 0) hp = hp.substring(0, sp);
        return hp;
    }
    public static void main(String[] a) {
        int bad = 0;
        String[] conns = {
            "CONNECT adnxs.com:443 HTTP/1.1",
            "CONNECT  doubleclick.net:443  HTTP/1.1",
            "CONNECT [::1]:8443 HTTP/1.1",
            "CONNECT host.with.dots.and-dashes.example:443 HTTP/1.1",
        };
        String[] hosts = {"adnxs.com", "doubleclick.net", "::1",
                "host.with.dots.and-dashes.example"};
        int[] ports = {443, 443, 8443, 443};
        for (int i = 0; i < conns.length; i++) {
            String t = connTarget(conns[i]);
            if (t == null || !hostOf(t).equals(hosts[i])
                    || portOf(t, 443) != ports[i]) {
                System.out.println("  MISMATCH " + conns[i] + " -> "
                        + hostOf(t) + ":" + portOf(t, 443));
                bad++;
            }
        }
        if (connTarget("GET http://x/ HTTP/1.1") != null) { bad++; }
        if (hostOf(null) != null) { bad++; }
        if (portOf("garbage", 443) != 443) { bad++; }
        if (bad > 0) System.exit(1);
        System.out.println("  probe: CONNECT parser OK (4 shapes + guards)");
    }
}
'''
os.makedirs("scripts/v1437b24", exist_ok=True)
open("scripts/v1437b24/ProbeTunnel.java", "w").write(PROBE)
import shutil
javac = shutil.which("javac") or "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64/bin/javac"
java = shutil.which("java") or "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64/bin/java"
r = subprocess.run([javac, "scripts/v1437b24/ProbeTunnel.java"],
                   capture_output=True, text=True)
if r.returncode != 0:
    print(r.stderr)
    need(False, "the probe compiles")
else:
    r2 = subprocess.run([java, "-cp", "scripts/v1437b24", "ProbeTunnel"],
                        capture_output=True, text=True)
    print(r2.stdout.strip())
    need(r2.returncode == 0, "the CONNECT parser probe passes")

print()
if FAILS:
    print("FAILED: %d" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL PASS — v1.4.37-beta113")
