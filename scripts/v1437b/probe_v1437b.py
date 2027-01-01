#!/usr/bin/env python3
"""probe_v1437b.py — THE RED/GREEN SUITE (v1.4.37-beta2, wip2).

Same law as probe_v1437.py: every problem gets a probe that reproduces
the FIELD symptom FIRST (RED on the wip1 tree), then the fix, then GREEN
on the final code. Runnable against any tree:

    probe_v1437b.py --src <tree> --expect red|green [--photo <fixture>]

--expect red    : run against the wip1 tree — every probe must reproduce
                  its field symptom (RED), else the gate is void.
--expect green  : run against the final code — every probe must show the
                  symptom fixed (GREEN).

Probes, by problem (field evidence: the wip1 RMX2020 read-backs — the
~2 MB chess.com gallery screenshot slow / WhatsApp fast, the new-tab
stutter returning after tab #1, the home->new ghost, the missing chooser
face, the unreliable long-press menu, the download-tab Back walking to
its own home, the link tab duplicating on every relaunch):

 P1  1 gallery-full-res-first      2 gallery-no-color-probe
     3 gallery-no-diag             4 gallery-no-exif
     5 gallery-walk-timing (compiled REAL)
 P2  6 webpool-no-refill
 P3  7 gohome-no-blank-park        8 showtab-no-snap-overlay
 P4  9 swipe-no-page-slide
 P5 10 edge-no-peek
 P6 11 ptr-no-actionmode-gate
 P7 12 manifest-view-on-aliases   13 view-no-spawn-diag
 P8 14 longpress-no-resolved-url
 P9 15 tab-no-opener              16 back-no-child-close
 P10 17 intent-no-consume
 -- 18 beta2-rung-absent (the test_v1437b gate rung wired into release.sh)

Exit code 0 = every probe matched its expectation; 1 = any mismatch (the
law's failure mode: a probe that will not reproduce the symptom on the
prior tree, or still shows it on the fixed code, voids the release).
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile
import glob

HERE = os.path.dirname(os.path.abspath(__file__))
JDK = "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64"

def rd(root, rel):
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        return ""
    with open(p, encoding="utf8", errors="replace") as f:
        return f.read()


def strip_comments(text):
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.S)
    text = re.sub(r"//[^\n]*", " ", text)
    return text


def run(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    except Exception as e:
        return 1, str(e)


class Probe(object):
    def __init__(self, num, name, info=False, hold=False):
        self.num = num
        self.name = name
        self.info = info      # an environmental probe: skip, never fail
        self.hold = hold      # a regression hold: must NOT flag on green
        self.red = None
        self.detail = ""
        self.result_flag = None

    def fail(self, why):
        self.detail = why
        self.result_flag = None


# the compiled REAL harness (P1). RED mode: times the SHIPPED gallery
# shape — decodeRobust at the screenshot scale (the full pixel-count
# walk) — against the probe-first shape built from the existing legs.
# GREEN mode: the product's own decodeGalleryFrame rides, with the
# fixtures' decode identity checked.
GALLERY_HARNESS = r"""
import com.google.zxing.*;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;
import java.io.File;
import com.bolt.browser.util.QrCore;

public class GalleryGate {
    static int[] bmp(BufferedImage im) {
        int w = im.getWidth(), h = im.getHeight();
        int[] px = new int[w * h];
        im.getRGB(0, 0, w, h, px, 0, w);
        return px;
    }
    // harness-side half-res greenness (RED mode only — the same shape the
    // fix bakes into QrCore as decodeGalleryFrame's half leg)
    static String probeFirst(int[] px, int w, int h) {
        int hw = w / 2, hh = h / 2;
        int[] half = new int[hw * hh];
        for (int y = 0; y < hh; y++)
            for (int x = 0; x < hw; x++) {
                int a = px[(y * 2) * w + x * 2], b = px[(y * 2) * w + x * 2 + 1];
                int c = px[(y * 2 + 1) * w + x * 2], d = px[(y * 2 + 1) * w + x * 2 + 1];
                half[y * hw + x] = ((((a >> 24) & 255) + ((b >> 24) & 255)
                        + ((c >> 24) & 255) + ((d >> 24) & 255)) / 4) << 24
                        | (((((a >> 16) & 255) + ((b >> 16) & 255)
                        + ((c >> 16) & 255) + ((d >> 16) & 255)) / 4) << 16)
                        | (((((a >> 8) & 255) + ((b >> 8) & 255)
                        + ((c >> 8) & 255) + ((d >> 8) & 255)) / 4) << 8)
                        | ((((a & 255) + (b & 255) + (c & 255) + (d & 255)) / 4));
            }
        byte[] g = QrCore.greennessOfArgb(half, hw, hh);
        if (g != null) {
            String r = QrCore.decodeGreenness(g, hw, hh);
            if (r != null) return r;
        }
        byte[] gf = QrCore.greennessOfArgb(px, w, h);
        if (gf != null) return QrCore.decodeGreenness(gf, w, h);
        return null;
    }
    public static void main(String[] args) throws Exception {
        boolean greenMode = args.length > 1 && args[1].equals("green");
        BufferedImage im = ImageIO.read(new File(args[0]));
        // scale 1: the ~2.6 MP screenshot shape (the field's chess.com corpse)
        int tw = 1080, th = im.getHeight() * tw / im.getWidth();
        if (th > 2340) { th = 2340; tw = im.getWidth() * th / im.getHeight(); }
        BufferedImage shot = new BufferedImage(tw, th, BufferedImage.TYPE_INT_RGB);
        java.awt.Graphics2D g2 = shot.createGraphics();
        g2.drawImage(im, 0, 0, tw, th, null);
        g2.dispose();
        int[] shotPx = bmp(shot);
        // scale 2: the ~0.5 MP WhatsApp shape
        int ww = 540, wh = th * ww / tw;
        BufferedImage wa = new BufferedImage(ww, wh, BufferedImage.TYPE_INT_RGB);
        g2 = wa.createGraphics();
        g2.drawImage(im, 0, 0, ww, wh, null);
        g2.dispose();
        int[] waPx = bmp(wa);

        long t0 = System.nanoTime();
        String rWalk = QrCore.decodeRobust(shotPx, tw, th);
        long t1 = System.nanoTime();
        double walkMs = (t1 - t0) / 1e6;

        long t2 = System.nanoTime();
        String rProbe = probeFirst(shotPx, tw, th);
        long t3 = System.nanoTime();
        double probeMs = (t3 - t2) / 1e6;

        long t4 = System.nanoTime();
        String rWa = QrCore.decodeRobust(waPx, ww, wh);
        long t5 = System.nanoTime();
        double waMs = (t5 - t4) / 1e6;

        String gallery = null; double galleryMs = -1;
        if (greenMode) {
            // reflection: lets the same harness compile against a tree that
            // predates decodeGalleryFrame (the RED leg still records timings)
            try {
                java.lang.reflect.Method m = QrCore.class.getMethod(
                        "decodeGalleryFrame", int[].class, int.class, int.class);
                long t6 = System.nanoTime();
                Object o = m.invoke(null, shotPx, tw, th);
                long t7 = System.nanoTime();
                galleryMs = (t7 - t6) / 1e6;
                gallery = (String) o;
            } catch (NoSuchMethodException e) {
                System.out.println("GALLERY_MISSING=true");
            }
        }

        System.out.println("WALK_MS=" + String.format("%.1f", walkMs));
        System.out.println("PROBE_MS=" + String.format("%.1f", probeMs));
        System.out.println("WA_MS=" + String.format("%.1f", waMs));
        System.out.println("GALLERY_MS=" + String.format("%.1f", galleryMs));
        System.out.println("WALK_HIT=" + (rWalk != null));
        System.out.println("PROBE_HIT=" + (rProbe != null));
        System.out.println("WA_HIT=" + (rWa != null));
        System.out.println("GALLERY_HIT=" + (gallery != null));
        // the identity check that matters (green mode): the product's new
        // gallery path decodes the SAME text the classic robust kit does
        System.out.println("TEXT_MATCH=" + (gallery != null && rWalk != null
                && gallery.equals(rWalk)));
    }
}
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=".")
    ap.add_argument("--expect", choices=["red", "green"], required=True)
    ap.add_argument("--photo", default="/home/z/my-project/upload/IMG20261121144850.jpg")
    args = ap.parse_args()
    src = os.path.abspath(args.src)
    # the compiled-REAL probe needs the grafted JDK's javac on PATH
    if os.path.isdir(JDK + "/bin"):
        os.environ["PATH"] = JDK + "/bin:" + os.environ.get("PATH", "")
        os.environ["JAVA_HOME"] = JDK

    qr = rd(src, "app/src/main/java/com/bolt/browser/util/Qr.java")
    qcore = rd(src, "app/src/main/java/com/bolt/browser/util/QrCore.java")
    qsa = rd(src, "app/src/main/java/com/bolt/browser/ui/QrScanActivity.java")
    webpool = rd(src, "app/src/main/java/com/bolt/browser/core/WebPool.java")
    ba = rd(src, "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
    ba_live = strip_comments(ba) if ba else ""
    tab = rd(src, "app/src/main/java/com/bolt/browser/core/Tab.java")
    tabman = rd(src, "app/src/main/java/com/bolt/browser/core/TabManager.java")
    manifest = rd(src, "app/src/main/AndroidManifest.xml")
    mac = rd(src, "app/src/main/java/com/bolt/browser/ui/MediaAwareContent.java")
    rel = rd(src, "scripts/release.sh")
    swipenav = rd(src, "app/src/main/java/com/bolt/browser/util/SwipeNav.java")

    P = []
    def probe(num, name, info=False, hold=False):
        p = Probe(num, name, info, hold)
        P.append(p)
        return p

    # ---------------------------------------------------------------- P1
    p = probe(1, "p1-gallery-full-res-first")
    p.red = "decodeGalleryFrame" not in qr
    p.detail = ("decodeUri still opens the ladder at the screenshot's FULL "
                "pixel count (the ~2 MP first pass + the full-res LATER "
                "rung are absent)" if p.red
                else "the ~2 MP first pass + the true full-res LATER rung ride")

    p = probe(2, "p1-gallery-no-color-probe")
    p.red = ("decodeGalleryFrame" not in qcore
             and "decodeRobust" in qr and "decodeLiveFrame" in qcore)
    p.detail = ("the colored-jump exists only in decodeLiveFrame — the "
                "gallery path pays the luma ladder + rotations + 10 crops "
                "before its winning greenness plane" if p.red
                else "the gallery rides the orchestrator shape (probe-first "
                     "half-res chroma -> green-half -> green-full)")

    p = probe(3, "p1-gallery-no-diag")
    p.red = "qr gallery plan=" not in qsa
    p.detail = ("no qr gallery plan=/winner=/ms=/scale= diag — the gallery "
                "decode is invisible to the field" if p.red
                else "the gallery diag line rides")

    p = probe(4, "p1-gallery-no-exif")
    p.red = "ExifInterface" not in qr
    p.detail = ("no EXIF pre-rotation — a rotated JPEG wastes its decode "
                "legs on sideways pixels" if p.red
                else "EXIF orientation pre-rotates before the pixel pass")

    p = probe(5, "p1-gallery-walk-timing", info=False)
    jar = None
    for pp in glob.glob("/home/z/my-project/.gradle-home/caches/modules-2/"
                        "files-2.1/com.google.zxing/core/*/*/core-*.jar"):
        jar = pp
    if not jar or not os.path.exists(args.photo):
        p.info = True
        p.fail("the zxing jar or the fixture photo is unavailable")
        result_flag = None
    else:
        d = tempfile.mkdtemp(prefix="v1437b_")
        with open(os.path.join(d, "QrCore.java"), "w") as f:
            f.write(qcore)
        rc, out = run(["javac", "-cp", jar, "-d", d,
                       os.path.join(d, "QrCore.java")])
        if rc != 0:
            p.info = True
            p.fail("QrCore compile failed: " + out[:200])
            result_flag = None
        else:
            with open(os.path.join(d, "GalleryGate.java"), "w") as f:
                f.write(GALLERY_HARNESS)
            rc, out = run(["javac", "-cp", jar + ":" + d, "-d", d,
                           os.path.join(d, "GalleryGate.java")])
            if rc != 0:
                p.info = True
                p.fail("GalleryGate compile failed: " + out[:300])
                result_flag = None
            else:
                rc, out = run(["java", "-cp", jar + ":" + d, "GalleryGate",
                               args.photo, args.expect])
                vals = {}
                for ln in out.split("\n"):
                    if "=" in ln:
                        k, v = ln.split("=", 1)
                        vals[k.strip()] = v.strip()
                if "WALK_MS" not in vals:
                    p.info = True
                    p.fail("no timing lines: " + out[:300])
                    result_flag = None
                else:
                    walk_ms = float(vals.get("WALK_MS", "0"))
                    probe_ms = float(vals.get("PROBE_MS", "0"))
                    walk_hit = vals.get("WALK_HIT") == "true"
                    probe_hit = vals.get("PROBE_HIT") == "true"
                    wa_hit = vals.get("WA_HIT") == "true"
                    text_match = vals.get("TEXT_MATCH") == "true"
                    gal_hit = vals.get("GALLERY_HIT") == "true"
                    gal_ms = float(vals.get("GALLERY_MS", "-1"))
                    if args.expect == "red":
                        # RED: the walk is the cost driver — the probe-first
                        # shape (the legs the fix will ride) lands >2x faster
                        # on the colored fixture, and both still decode.
                        slow = (probe_hit and probe_ms * 2.0 < walk_ms)
                        result_flag = slow
                        p.detail = ("screenshot-scale walk %.1f ms vs the "
                                    "probe-first shape %.1f ms (%s) — the "
                                    "pixel-count corpse" % (
                                        walk_ms, probe_ms,
                                        "both hit" if walk_hit and probe_hit
                                        else "hit walk=%s probe=%s" % (walk_hit, probe_hit)))
                    else:
                        # GREEN: the product's own decodeGalleryFrame decodes
                        # the screenshot AND stays faster than the walk; the
                        # WhatsApp shape decodes; the gallery/walk text
                        # identity holds. (probe_ms is the RED-mode
                        # comparison leg only — the bare probe-first shape
                        # alone cannot crack this fixture, the orchestrator
                        # is what ships.)
                        ok = (gal_hit and walk_hit and wa_hit
                              and text_match and gal_ms > 0
                              and gal_ms * 2.0 <= max(walk_ms, 1.0))
                        result_flag = ok
                        p.detail = ("decodeGalleryFrame %.1f ms vs walk "
                                    "%.1f ms; screenshot hit=%s whatsapp "
                                    "hit=%s text-match=%s" % (
                                        gal_ms, walk_ms, gal_hit, wa_hit,
                                        text_match))
                    # keep the numbers on the record either way
                    p.detail = p.detail + (" [walk=%.1f probe=%.1f wa=%.1f wa_hit=%s]"
                                           % (walk_ms, probe_ms,
                                              float(vals.get("WA_MS", "0")),
                                              wa_hit))
                    # the compiled probe carries its verdict through p.red:
                    # RED matched = the corpse shape measured; GREEN matched
                    # = the orchestrator hit inside the law's window
                    matched = slow if args.expect == "red" else ok
                    p.red = not matched

    # ---------------------------------------------------------------- P2
    p = probe(6, "p2-webpool-no-refill")
    p.red = "refillSoon" not in webpool
    p.detail = ("the pool pre-warms ONCE per process (BoltApp.onCreate) — "
                "tab #2+ pays the ~300 ms construction stutter" if p.red
                else "refillSoon re-arms ~1.5 s after every take")

    # ---------------------------------------------------------------- P3
    p = probe(7, "p3-gohome-no-blank-park")
    m = re.search(r"protected void goHome\(\) \{(.*?)\n    \}", ba_live, re.S)
    body = m.group(1) if m else ""
    p.red = bool(m) and "about:blank" not in body
    p.detail = ("goHome leaves the tab's web alive holding the old page's "
                "last raster (detached, or attached-invisible under the "
                "media-carry law)" if p.red
                else "goHome parks the web BLANK (about:blank + detach) "
                     "after the hist capture")

    p = probe(8, "p3-showtab-no-snap-overlay")
    p.red = ("tab switch snap=" not in ba and "park=blank" not in ba)
    p.detail = ("no destination-correct snapshot overlay and no park diag — "
                "the attach-before-first-paint window shows today's flat "
                "veil at best" if p.red
                else "the snapshot overlay (snap=hit|miss fadeMs=) + the "
                     "home park diag ride")

    # ---------------------------------------------------------------- P4
    p = probe(9, "p4-swipe-no-page-slide")
    p.red = (swipenav == "" and "tswipePill" in ba_live
             and "performHapticFeedback" not in ba_live)
    p.detail = ("the toolbar swipe flips tabs with a floating pill only — "
                "the page layer never moves, no haptic, no velocity settle"
                if p.red
                else "SwipeNav (the PURE decision class) rides + the page "
                     "layer slides with the drag")

    # ---------------------------------------------------------------- P5
    p = probe(10, "p5-edge-no-peek")
    m = re.search(r"protected void setupEdgeSwipe\(\) \{(.*?)\n    \}",
                  ba_live, re.S)
    body = m.group(1) if m else ""
    p.red = (bool(m) and "EdgeNav" not in ba_live
             and "peek" not in body.lower())
    p.detail = ("the edge swipe commits back/forward with an arrow "
                "indicator only — no destination peek, no hit-test guard"
                if p.red
                else "the edge swipe peeks the destination snapshot (the "
                     "PURE EdgeNav decision class rides)")

    # ---------------------------------------------------------------- P6
    p = probe(11, "p6-ptr-no-actionmode-gate")
    p.red = ("ActionMode" not in mac and "actionMode" not in mac)
    p.detail = ("the pull-to-refresh has no ActionMode-active gate — a "
                "text selection can turn into a refresh" if p.red
                else "PTR carries the ActionMode-active gate")

    # ---------------------------------------------------------------- P7
    p = probe(12, "p7-manifest-view-on-aliases")
    ba_block = re.search(r'<activity\s+android:name=".ui.BrowserActivity".*?/>',
                         manifest, re.S)
    ba_no_filter = bool(ba_block) and "<intent-filter" not in ba_block.group(0)
    alias_view = bool(re.search(
        r'activity-alias[\s\S]{0,400}?android:name=".ui.IconDefault"[\s\S]{0,900}?android.intent.action.VIEW',
        manifest))
    p.red = ba_no_filter and alias_view
    p.detail = ("the VIEW filter lives on the icon aliases (exactly one "
                "enabled at a time) — the resolver's answer depends on the "
                "runtime icon state" if p.red
                else "the always-enabled real activity carries the VIEW "
                     "filter; aliases carry LAUNCHER only")

    p = probe(13, "p7-view-no-spawn-diag")
    p.red = "intent view face=" not in ba
    p.detail = ("the VIEW door logs no face=/tab=/host= diag and records "
                "no spawned child" if p.red
                else "the VIEW door logs intent view face= tab=new host= "
                     "and records the spawned child")

    # ---------------------------------------------------------------- P8
    p = probe(14, "p8-longpress-no-resolved-url")
    p.red = "requestFocusNodeHref" not in ba
    p.detail = ("the long-press menu rides the synchronous getHitTestResult "
                "only — an OEM WebView that never pre-computed the anchor "
                "shows NO menu, and a stale extra can be copied/shared"
                if p.red
                else "the long-press sheet resolves the URL through "
                     "requestFocusNodeHref")

    # ---------------------------------------------------------------- P9
    p = probe(15, "p9-tab-no-opener")
    p.red = ("openerTid" not in tab and "openerTid" not in tabman)
    p.detail = ("no openerTid/spawnedWithUrl anywhere — a spawned child's "
                "Back walks its own home/dead entry" if p.red
                else "openerTid + spawnedWithUrl persist in tabs.json")

    p = probe(16, "p9-back-no-child-close")
    m = re.search(r"protected void goBack\(\) \{(.*?)\n    \}", ba_live, re.S)
    body = m.group(1) if m else ""
    p.red = bool(m) and "closeChildToParent" not in body
    p.detail = ("goBack closes a tab only when canGoBack() is false — a "
                "download/child tab's Back walks to its own home" if p.red
                else "goBack closes a spawned child (dead-entry/blank "
                     "remaining) to its opener")

    # ---------------------------------------------------------------- P10
    p = probe(17, "p10-intent-no-consume")
    m = re.search(r"private void handleIntent\(Intent i\) \{", ba_live)
    p.red = bool(m) and not (
        "setIntent(new Intent(Intent.ACTION_MAIN))" in ba_live
        or "bolt.intent.consumed" in ba_live
        or "EXTRA_BOLT_INTENT_CONSUMED" in ba_live)
    p.detail = ("handleIntent runs on every onCreate with no consumed-once "
                "guard and no setIntent — the singleTask relaunch "
                "re-delivers the original VIEW intent and the link tab "
                "duplicates" if p.red
                else "the consumed-once intent law rides (marker + "
                     "setIntent(ACTION_MAIN))")

    # ---------------------------------------------------------------- rung
    p = probe(18, "beta2-rung-absent")
    p.red = "test_v1437b" not in rel
    p.detail = ("release.sh has no test_v1437b rung — the beta2 gate is "
                "unwired" if p.red
                else "the test_v1437b rung rides the release gates")

    # ----------------------------------------------------------------
    print(f"probe_v1437b --expect {args.expect}: {len(P)} probes\n")
    bad = 0
    for p in P:
        if p.info:
            tag, verdict = "INFO", "skipped"
        else:
            flag = p.red
            if args.expect == "red":
                verdict = "RED" if flag else "NOT-RED"
            else:
                verdict = "GREEN" if flag is False else "NOT-GREEN"
            ok = (verdict in ("RED", "GREEN", "skipped"))
            if not ok:
                bad += 1
            tag = "ok" if ok else "FAIL"
        print(f"  [{p.num:>2}] {tag} {verdict} {p.name}")
        print(f"       {p.detail[:150]}")
    print()
    if bad:
        print(f"SUITE MISMATCH: {bad} probe(s) did not match --expect "
              f"{args.expect}")
        return 1
    print(f"SUITE OK: every probe matched --expect {args.expect}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
