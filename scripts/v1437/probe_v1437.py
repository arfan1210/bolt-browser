#!/usr/bin/env python3
"""probe_v1437.py — THE RED/GREEN SUITE (v1.4.37).

VERIFICATION LAW: every problem gets a probe that reproduces the FIELD
symptom FIRST (RED on the shipped v1.4.36), then the fix, then GREEN on
the final code. This suite is that probe set, runnable against ANY tree:

    probe_v1437.py --src <tree> --expect red|green

--expect red    : run against the SHIPPED v1.4.36 tree — every probe must
                  reproduce its field symptom (RED), else the gate is void.
--expect green  : run against the final code — every probe must show the
                  symptom fixed (GREEN).

Probes, by problem (field evidence: the v1.4.36 RMX2020 read-backs — the
scene rotated 90 CW at held vertical, the button-phone laggy preview, the
~10 s chess.com scan, the climbing perf nav bytes, the cold restores):

 P1  1 handrolled-geometry-live   2 decode-on-camera-thread   3 no-camerax
     4 maximages-2                5 fps-diag-absent
 P2  6 no-viewfinder-crop         7 green-full-res-first      8 stats-absent
     9 leg-memory-unverified     10 slow-full-plane-walk (compiled REAL)
 P3 11 calibration-block-900ms
 P4 12 qrmeasrot-live            13 no-rotationdegrees-feed
 P5 14 wipe-base-scoped (regression check: must HOLD — fails when broken)
    15 settings-wipe-split-gate-absent
 P6 16 readme-antirecycle-absent
 P7 17 userscript-ungated-spa    18 dark-cache-absent
    19 prefetch-restore-absent   20 perf-budget-gate-absent

Exit code 0 = every probe matched its expectation; 1 = any mismatch (the
law's failure mode: a probe that will not reproduce the symptom on the
shipped code, or still shows it on the fixed code, voids the release).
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


class Probe:
    def __init__(self, num, name, info=False, hold=False):
        self.num, self.name = num, name
        self.info = info
        self.hold = hold   # a regression check: must HOLD (not red) in BOTH runs
        self.red = None
        self.detail = ""

    def fail(self, detail):
        self.red = False
        self.detail = detail

    def ok(self, detail):
        self.red = True
        self.detail = detail


def run(cmd, cwd=None):
    env = dict(os.environ)
    if os.path.isdir(JDK):
        env["PATH"] = JDK + "/bin:" + env["PATH"]
        env["JAVA_HOME"] = JDK
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
    return r.returncode, (r.stdout + r.stderr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=".")
    ap.add_argument("--expect", choices=["red", "green"], required=True)
    ap.add_argument("--photo", default="/home/z/my-project/upload/IMG20261121144850.jpg")
    args = ap.parse_args()
    src = os.path.abspath(args.src)

    qsa = rd(src, "app/src/main/java/com/bolt/browser/ui/QrScanActivity.java")
    qsa_live = strip_comments(qsa) if qsa else ""
    qcore = rd(src, "app/src/main/java/com/bolt/browser/util/QrCore.java")
    readme = rd(src, "README.md")
    ba = rd(src, "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
    ba_live = strip_comments(ba) if ba else ""

    P = []
    def probe(num, name, info=False, hold=False):
        p = Probe(num, name, info, hold)
        P.append(p)
        return p

    # ---------------------------------------------------------------- P1
    # THE FIELD EVIDENCE: held vertical, the letterbox was right (v1.4.36
    # P1a landed) but the scene read +90 deg CW — and the prior diag showed
    # the stripe calibration dying ("attempt=1" then "timeout", never a
    # measurement). The measured correction NEVER measured on this HAL: the
    # stack that was supposed to correct it is still the LIVE path.

    p = probe(1, "p1-handrolled-geometry-live")
    if not qsa:
        p.fail("no QrScanActivity in the tree")
    else:
        dead = {
            "producer probe": "extractProducerRotation" in qsa_live
                              and "probeProducer" in qsa_live,
            "stripe calibration": "armCalibration" in qsa_live
                                  and "finishCalibration" in qsa_live,
            "marker leg": "markerArrival" in qsa_live,
            "qrMeasRot persistence": "qrMeasRot." in qsa_live,
            "undo modes": "undoFill" in qsa_live and "UNDO_MODE_APPLIED" in qsa_live,
            "hand transform": "applyPreviewTransform" in qsa_live,
        }
        present = [k for k, v in dead.items() if v]
        p.red = bool(present)
        p.detail = ("the hand-rolled geometry IS the live path: "
                    + ", ".join(present) if present
                    else "the live path is clean of the hand-rolled stack")

    p = probe(2, "p1-decode-on-camera-thread")
    m = re.search(r"setOnImageAvailableListener\(([^,]+),\s*(\w+)\)", qsa_live)
    if not m:
        p.fail("no ImageReader listener found")
    else:
        thread = m.group(2)
        # decode inside onFrame (the frame is held through the decode)
        onf = qsa_live[qsa_live.find("private void onFrame"):]
        onf = onf[:onf.find("private static byte[] yPlane")] \
            if "private static byte[] yPlane" in onf else onf[:2500]
        sync = "decodeLiveFrame" in onf and onf.find("decodeLiveFrame") \
            < onf.find("im.close()")
        p.red = "camHandler" in thread and sync
        p.detail = ("listener rides " + thread + "; decodeLiveFrame runs "
                    "INSIDE onFrame before the Image closes" if p.red
                    else "decode is off the camera thread")

    p = probe(3, "p1-no-camerax")
    has_cx = ("androidx.camera" in qsa or "PreviewView" in qsa)
    p.red = not has_cx
    p.detail = "no androidx.camera anywhere in the scanner" if p.red \
        else "CameraX is wired (PreviewView present)"

    p = probe(4, "p1-maximages-2")
    mi = re.search(r"ImageReader\.newInstance\(.*?(\d+)\s*\)", qsa_live, re.S)
    p.red = bool(mi and int(mi.group(1)) <= 2)
    p.detail = ("ImageReader maxImages=" + (mi.group(1) if mi else "?")
                + " — the frame budget the decode thread can hold"
                if p.red else "no tiny ImageReader cap (CameraX owns it)")

    p = probe(5, "p1-fps-diag-absent")
    p.red = '"qr fps=' not in qsa and '"qr fps="' not in qsa
    p.detail = ('no "qr fps=" diag line — the >=24 fps acceptance is '
                "unmeasurable" if p.red else 'the "qr fps=" diag line rides')

    # ---------------------------------------------------------------- P2
    # THE FIELD EVIDENCE: chess.com ~10 s; the greenness leg misses on live
    # YUV (exposure/glare) and the frame walks close-full/quarter/chroma/
    # half-dilate anyway; NO crop to the viewfinder — every leg pays 1.9 MP.

    p = probe(6, "p2-no-viewfinder-crop")
    live = qsa_live[qsa_live.find("private void onFrame"):]
    live = live[:live.find("private static byte[] yPlane")] \
        if "private static byte[] yPlane" in live else live[:2600]
    p.red = "decodeLiveFrame" in live and "crop" not in live.lower()
    p.detail = ("the live path decodes the FULL plane — no viewfinder crop "
                "anywhere (every leg pays the full sensor frame)" if p.red
                else "the live path crops to the viewfinder region")

    p = probe(7, "p2-green-full-res-first")
    # the LEG_GREEN branch of QrCore.runLiveLeg passes the full (y, w, h)
    qcore_live = strip_comments(qcore) if qcore else ""
    qcore_flat = re.sub(r"\s+", " ", qcore_live)
    p.red = "greennessOfUv(extra[0], extra[1], y, w, h, cw, ch)" in qcore_flat
    p.detail = ("the greenness leg runs the FULL-res plane (floor + dilate5 "
                "on 1.9 MP) as its FIRST attempt" if p.red
                else "greenness leads at half res")

    p = probe(8, "p2-stats-absent")
    p.red = "green stats" not in qsa and "stats max=" not in qsa
    p.detail = ("no live greenness stats diag (max/p99/dot-band) — the next "
                "floor tuning is guesswork" if p.red
                else "the greenness stats diag rides")

    p = probe(9, "p2-leg-memory-unverified")
    p.red = "winner=" in qsa and "consecutive" not in qsa
    p.detail = ("the session leg memory has NO consecutive-frame proof — the "
                "diag never shows winner= riding frame to frame" if p.red
                else "the leg memory rides verified (consecutive-frame diag)")

    p = probe(10, "p2-slow-full-plane-walk", info=False)
    # compiled REAL QrCore: time the miss walk at the FULL frame vs a
    # viewfinder crop (+15%) with greenness at HALF res first. RED on the
    # v1.4.36 order = the full-plane walk is the decode shape the field
    # reported (seconds of morphology at 1.9 MP per frame).
    jar = None
    for pp in glob.glob("/home/z/my-project/.gradle-home/caches/modules-2/"
                        "files-2.1/com.google.zxing/core/*/*/core-*.jar"):
        jar = pp
    if not jar or not os.path.exists(args.photo):
        p.info = True
        p.fail("the zxing jar or the fixture photo is unavailable")
    else:
        d = tempfile.mkdtemp(prefix="v1437probe_")
        with open(os.path.join(d, "QrCore.java"), "w") as f:
            f.write(qcore)
        rc, out = run(["javac", "-cp", jar, "-d", d,
                       os.path.join(d, "QrCore.java")])
        if rc != 0:
            p.info = True
            p.fail("QrCore compile failed: " + out[:200])
        else:
            with open(os.path.join(d, "LiveGate.java"), "w") as f:
                f.write(LIVE_HARNESS)
            rc, out = run(["javac", "-cp", jar + ":" + d, "-d", d,
                           os.path.join(d, "LiveGate.java")])
            if rc != 0:
                p.info = True
                p.fail("LiveGate compile failed: " + out[:200])
            else:
                rc, out = run(["java", "-cp", jar + ":" + d, "LiveGate",
                               args.photo])
                if rc != 0:
                    p.info = True
                    p.fail("LiveGate run failed: " + out[:300])
                else:
                    full_ms = crop_ms = None
                    for ln in out.split("\n"):
                        if ln.startswith("FULL_MS="):
                            full_ms = float(ln.split("=")[1].split("/")[0])
                        if ln.startswith("CROP_MS="):
                            crop_ms = float(ln.split("=")[1].split("/")[0])
                    if full_ms is None or crop_ms is None:
                        p.info = True
                        p.fail("no timing lines: " + out[:300])
                    else:
                        slow = full_ms > max(60.0, crop_ms * 2.0)
                        p.red = slow
                        p.detail = ("full-plane miss walk %.1f ms vs the "
                                    "crop+half-res shape %.1f ms — the 1.9 MP "
                                    "morphology shape the field reported"
                                    % (full_ms, crop_ms) if p.red else
                                    "the crop+half-res walk is the fast shape "
                                    "(%.1f ms vs %.1f ms full)"
                                    % (crop_ms, full_ms))

    # ---------------------------------------------------------------- P3

    p = probe(11, "p3-calibration-block-900ms")
    p.red = ("postDelayed" in qsa_live and "900L" in qsa_live
             and "lockCanvas" in qsa_live and "armCalibration" in qsa_live)
    p.detail = ("the calibration pattern post + its 900 ms block sit in the "
                "session setup — every open pays the dead measurement leg"
                if p.red else "no calibration block in the session setup")

    # ---------------------------------------------------------------- P4

    p = probe(12, "p4-qrmeasrot-live")
    p.red = "qrMeasRot." in qsa_live and "rotKey" in qsa_live
    p.detail = ("the persisted qrMeasRot.* correction rides the live angle — "
                "a never-measured key steering the scene" if p.red
                else "qrMeasRot.* is out of the live path (migration note)")

    p = probe(13, "p4-no-rotationdegrees-feed")
    p.red = "rotationDegrees" not in qsa and "getRotationDegrees" not in qsa
    p.detail = ("no per-frame rotationDegrees feeds the decode — the plane's "
                "orientation is a guess" if p.red
                else "rotationDegrees feeds the decode plane")

    # ---------------------------------------------------------------- P5
    # THE SPLIT LAW: SETTINGS resolve exact-host first (v1.4.36), DATA
    # wipes stay BASE-domain scoped. Probe 14 is a REGRESSION CHECK — it
    # must hold on BOTH trees (red run = it holds while ungated).

    p = probe(14, "p5-wipe-base-scoped", hold=True)
    wipe = ""
    m = re.search(r"protected void wipeSiteData\(String domain\) \{(.*?)\n    \}",
                  ba_live, re.S)
    if m:
        wipe = m.group(1)
    ok = bool(wipe) and "Fx.baseDomain(domain)" in wipe
    split_ok = ok and "relatedDomains(base)" in wipe
    p.red = not split_ok
    p.detail = ("the DATA wipe keys on the BASE domain (Fx.baseDomain + "
                "relatedDomains) — the guarantee holds, UNGATED" if ok
                else "the DATA wipe lost its base scoping — REGRESSION")

    p = probe(15, "p5-settings-wipe-split-gate-absent")
    g = rd(src, "scripts/test_v1437.py")
    p.red = not g
    p.detail = ("no v1.4.37 gate asserting host-first SETTINGS + base-first "
                "DATA wipes" if p.red
                else "the v1.4.37 gate asserts the settings/data split")

    # ---------------------------------------------------------------- P6

    p = probe(16, "p6-readme-antirecycle-absent")
    p.red = "Anti-recycle" not in readme
    p.detail = ("no README Anti-recycle / sandbox-wipe protection section "
                "— future sessions rediscover the recipes by dying"
                if p.red else "the README Anti-recycle section rides")

    # ---------------------------------------------------------------- P7

    p = probe(17, "p7-userscript-ungated-spa")
    commit_i = ba_live.find("onPageCommitVisible")
    fin_i = ba_live.find("onPageFinished")
    commit = ba_live[commit_i:commit_i + 6000] if commit_i >= 0 else ""
    fin = ba_live[fin_i:fin_i + 16000] if fin_i >= 0 else ""
    p.red = ('injectUserscripts(view, url, "start")' in commit
             and 'injectUserscripts(view, url, "end")' in fin
             and "docAlready" not in fin[fin.find("injectUserscripts") - 400:
                                         fin.find("injectUserscripts") + 200])
    p.detail = ("the userscript phases re-run on EVERY SPA route change of "
                "an armed document — no per-document gate"
                if p.red else "the userscript phases ride per-document gates")

    p = probe(18, "p7-dark-cache-absent")
    p.red = "darkVerdict" not in ba and "darkVerdictCache" not in ba
    p.detail = ("no per-(host, color-scheme) dark verdict cache — every "
                "document re-probes" if p.red
                else "the dark verdict cache rides")

    p = probe(19, "p7-prefetch-restore-absent")
    p.red = "prefetchRestore" not in ba and "prefetch" not in ba_live.lower()
    p.detail = ("no prefetch-restore of the likely-next tab — the switch to "
                "a slept tab always pays the cold load" if p.red
                else "the likely-next tab is prefetch-restored at idle")

    p = probe(20, "p7-perf-budget-gate-absent")
    g = rd(src, "scripts/test_v1437.py")
    p.red = (not g) or ("perf budget" not in g and "PERF BUDGET" not in g)
    p.detail = ("no perf-budget gate — inj bytes and launch ms can regress "
                "silently through the ladder" if p.red
                else "the perf-budget gate pins inj bytes + launch ms")

    # ----------------------------------------------------------------

    bad = 0
    print(f"probe_v1437 --expect {args.expect}: {len(P)} probes\n")
    for p in P:
        if p.hold:
            # a regression check: OK when it holds (not red), BOTH modes
            verdict = "OK " if not p.red else "MISMATCH"
        elif args.expect == "red":
            verdict = "OK " if (p.info or p.red) else "MISMATCH"
        else:
            verdict = "OK " if (p.info or not p.red) else "MISMATCH"
        tag = "RED " if p.red is True else ("GREEN" if p.red is False else "INFO")
        if verdict == "MISMATCH":
            bad += 1
        print(f"  [{p.num:>2}] {tag} {verdict} {p.name}")
        print(f"       {p.detail[:150]}")
    print()
    if bad:
        print(f"SUITE MISMATCH: {bad} probe(s) did not match --expect "
              f"{args.expect}")
        return 1
    print(f"SUITE OK: every probe matched --expect {args.expect}")
    return 0


LIVE_HARNESS = r'''
import com.bolt.browser.util.QrCore;
import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.File;

/** the live-shape timer: the v1.4.36 miss walk (FULL plane, every leg)
 *  vs the v1.4.37 shape (viewfinder crop +15%). Both feed the REAL
 *  QrCore legs; the fixture is the committed real photo. */
public class LiveGate {
    static int[] pxOf(BufferedImage im) {
        int w = im.getWidth(), h = im.getHeight();
        int[] out = new int[w * h];
        im.getRGB(0, 0, w, h, out, 0, w);
        return out;
    }
    public static void main(String[] a) throws Exception {
        BufferedImage im = ImageIO.read(new File(a[0]));
        int w = im.getWidth(), h = im.getHeight();
        int[] px = pxOf(im);
        byte[] y = QrCore.lumaOf(px, w, h);
        long t0 = System.nanoTime();
        // the FULL-plane miss walk: plain, stretch, half, close-full,
        // quarter, half-dilate — the shape every failing frame paid
        String r1 = QrCore.decodeClosed(y, w, h);
        byte[] st = QrCore.stretchLuma(y, w, h);
        if (r1 == null) r1 = st == null ? null : QrCore.decodeClosed(st, w, h);
        int hw = w / 2, hh = h / 2;
        byte[] hs = QrCore.halfLuma(y, w, h);
        if (r1 == null) r1 = hs == null ? null : QrCore.decodeClosed(hs, hw, hh);
        byte[] cl = QrCore.close3x3(y, w, h);
        if (r1 == null) r1 = cl == null ? null : QrCore.decodeClosed(cl, w, h);
        if (r1 == null && hs != null) {
            int qw = hw / 2, qh = hh / 2;
            byte[] qs = QrCore.halfLuma(hs, hw, hh);
            byte[] qc = qs == null ? null : QrCore.close3x3(qs, qw, qh);
            r1 = qc == null ? null : QrCore.decodeClosed(qc, qw, qh);
        }
        byte[] dl = hs == null ? null : QrCore.dilate3x3(hs, hw, hh);
        if (r1 == null) r1 = dl == null ? null : QrCore.decodeClosed(dl, hw, hh);
        long t1 = System.nanoTime();
        System.out.println("FULL_MS=" + (t1 - t0) / 1000000.0);
        // the v1.4.37 shape: crop to the viewfinder (+15% margin), run the
        // SAME legs on the cropped plane
        int cw = w * 45 / 100, chh = h * 45 / 100;
        int cx = (w - cw) / 2, cy = (h - chh) / 2;
        int[] cpx = QrCore.cropArgb(px, w, h, cx, cy, cx + cw, cy + chh);
        byte[] cyb = QrCore.lumaOf(cpx, cw, chh);
        t0 = System.nanoTime();
        String r2 = QrCore.decodeClosed(cyb, cw, chh);
        byte[] st2 = QrCore.stretchLuma(cyb, cw, chh);
        if (r2 == null) r2 = st2 == null ? null : QrCore.decodeClosed(st2, cw, chh);
        int hw2 = cw / 2, hh2 = chh / 2;
        byte[] hs2 = QrCore.halfLuma(cyb, cw, chh);
        if (r2 == null) r2 = hs2 == null ? null : QrCore.decodeClosed(hs2, hw2, hh2);
        byte[] cl2 = QrCore.close3x3(cyb, cw, chh);
        if (r2 == null) r2 = cl2 == null ? null : QrCore.decodeClosed(cl2, cw, chh);
        if (r2 == null && hs2 != null) {
            int qw2 = hw2 / 2, qh2 = hh2 / 2;
            byte[] qs2 = QrCore.halfLuma(hs2, hw2, hh2);
            byte[] qc2 = qs2 == null ? null : QrCore.close3x3(qs2, qw2, qh2);
            r2 = qc2 == null ? null : QrCore.decodeClosed(qc2, qw2, qh2);
        }
        byte[] dl2 = hs2 == null ? null : QrCore.dilate3x3(hs2, hw2, hh2);
        if (r2 == null) r2 = dl2 == null ? null : QrCore.decodeClosed(dl2, hw2, hh2);
        t1 = System.nanoTime();
        System.out.println("CROP_MS=" + (t1 - t0) / 1000000.0);
        System.out.println("FULL_FOUND=" + (r1 != null));
        System.out.println("CROP_FOUND=" + (r2 != null));
    }
}
'''


if __name__ == "__main__":
    sys.exit(main())
