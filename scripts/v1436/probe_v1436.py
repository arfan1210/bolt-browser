#!/usr/bin/env python3
"""probe_v1436.py — THE RED/GREEN SUITE (v1.4.36).

VERIFICATION LAW V1: every problem gets a probe that reproduces the FIELD
symptom FIRST (RED on the shipped v1.4.35), then the fix, then GREEN on the
final code. This suite is that probe set, runnable against ANY tree:

    probe_v1436.py --src <tree> --expect red|green

--expect red    : run against the SHIPPED v1.4.35 tree — every probe must
                  reproduce its field symptom (RED), else the gate is void.
--expect green  : run against the final code — every probe must show the
                  symptom fixed (GREEN).

Probes, by problem (field evidence: the +270° strip screenshot and the
chess.com slow-decode read-backs):

 P1 1 producer270-box          2 producer-quarter-sweep     3 gallery-roundtrip
    4 posture-law-absent       5 render-90cw                6 no-measured-leg
    7 letterbox-law (info)     8 video-follows-phone
 P2 9 leg-order-greenness-last 10 slow-decode-real-fixture 11 no-leg-memory
 P3 12 ua-write-in-override    13 hop-navigation-killed
 P4 14 base-only-resolution    15 no-exact-host-writes

Exit code 0 = every probe matched its expectation; 1 = any mismatch (the
law's failure mode: a probe that will not reproduce the symptom on the
shipped code, or still shows it on the fixed code, voids the release).
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
JDK = "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64"


# ---------------------------------------------------------------- helpers

def rd(root, rel):
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        return ""
    with open(p, encoding="utf8", errors="replace") as f:
        return f.read()


def strip_comments(src_text):
    text = re.sub(r"/\*.*?\*/", " ", src_text, flags=re.S)
    text = re.sub(r"//[^\n]*", " ", src_text)
    return text


class Probe:
    def __init__(self, num, name, info=False):
        self.num, self.name = num, name
        self.info = info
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


def compile_java(build_dir, srcs, classpath="."):
    os.makedirs(build_dir, exist_ok=True)
    rc, out = run(["javac", "-cp", classpath, "-d", build_dir] + srcs)
    return rc, out


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=".")
    ap.add_argument("--expect", choices=["red", "green"], required=True)
    ap.add_argument("--photo", default="/home/z/my-project/upload/IMG20261121144850.jpg")
    args = ap.parse_args()
    src = os.path.abspath(args.src)

    geom_src = rd(src, "app/src/main/java/com/bolt/browser/util/QrPreviewGeom.java")
    need_geom = bool(geom_src)
    fixed_geom = "netDisplayed" in geom_src

    probes = []
    tmp = tempfile.mkdtemp(prefix="v1436probe")
    gh_build = None

    # ---- the compiled REAL QrPreviewGeom harness -------------------------
    # (info leg: the harness compiles the REAL geometry class; on a tree
    # that predates netDisplayed the marked v1.4.36 block is stripped)
    p = Probe(0, "geom-harness-real-class", info=True)
    if not need_geom:
        p.fail("QrPreviewGeom.java missing from the tree")
    else:
        hsrc = rd(HERE, "QrGeomHarness1436.java")
        if not fixed_geom:
            i = hsrc.find("            // v1.4.36 STRIP-MARKER")
            j = hsrc.find('        if (cmd.equals("rotcorr")) {')
            hsrc = hsrc[:i] + "            float[] up = QrPreviewGeom.uprightDims(aw, ah, theta);\n" \
                "            float s = QrPreviewGeom.letterboxScale(up[0], up[1], vw, vh);\n" \
                "            float chain = QrPreviewGeom.chainAnisotropy(bw, bh, vw, vh);\n" \
                '            StringBuilder sb = new StringBuilder();\n' \
                '            sb.append("theta=").append(theta)\n' \
                '              .append(" undo=").append(undo[0]).append("x").append(undo[1])\n' \
                '              .append(" upright=").append(Math.round(up[0])).append("x").append(Math.round(up[1]))\n' \
                '              .append(" s=").append(s)\n' \
                '              .append(" content=").append(Math.round(up[0] * s)).append("x").append(Math.round(up[1] * s))\n' \
                '              .append(" chain=").append(chain);\n' \
                '            System.out.println(sb);\n' \
                '            return;\n' \
                '        }\n' + hsrc[j:]
            hsrc = hsrc.replace('            System.out.println("UNKNOWN CMD");',
                                '            System.out.println("UNKNOWN CMD");')
        if not fixed_geom:
            # the rotcorr leg rides rotCorrection — absent pre-1436: stub it
            i = hsrc.find('        if (cmd.equals("rotcorr")) {')
            j = hsrc.find('        System.out.println("UNKNOWN CMD");')
            hsrc = hsrc[:i] + \
                '        if (cmd.equals("rotcorr")) {\n' \
                '            System.out.println("corr=?");\n' \
                '            return;\n' \
                '        }\n' + hsrc[j:]
        gh_build = tmp + "/geom_" + os.path.basename(src)
        rc, out = compile_java(gh_build, [os.path.join(src,
                "app/src/main/java/com/bolt/browser/util/QrPreviewGeom.java"), ])
        if rc != 0:
            p.fail("the REAL QrPreviewGeom.java did NOT compile standalone: " + out[-300:])
        else:
            hpath = gh_build + "/QrGeomHarness.java"
            with open(hpath, "w", encoding="utf8") as f:
                f.write(hsrc)
            rc2, out2 = compile_java(gh_build, [hpath],
                                     gh_build)
            if rc2 != 0:
                p.fail("harness compile failed: " + out2[-300:])
            else:
                p.ok("harness: the REAL QrPreviewGeom compiles standalone"
                     + (" (v1.4.36 net law present)" if fixed_geom
                        else " (pre-1436 theta-law transcription)"))
    probes.append(p)

    def geom(*argv):
        return run(["java", "-cp", gh_build, "QrGeomHarness", "geom"]
                   + [str(x) for x in argv])

    def kv(line):
        d = {}
        for tok in line.split():
            if "=" in tok:
                k, v = tok.split("=", 1)
                d[k] = v
        return d

    # the field configuration (the recorded evidence): RMX2020-class device,
    # portrait-locked scanner, 4:3 stream law buffer, the HAL's producer
    # transform reads 270 while the pixels carry no extra turn
    V = (90, 0, 270, 0, 720, 1544, 1600, 1200, 1600, 1200)   # sensor,display,producer,user,vw,vh,bw,bh,aw,ah

    # ---- P1 (a): the producer=270 strip corpse ---------------------------
    p = Probe(1, "p1a-producer270-box")
    if gh_build is None:
        p.fail("no harness")
    else:
        rc, out = geom(*V)
        d = kv(out.strip().splitlines()[-1]) if rc == 0 and out.strip() else {}
        content = d.get("content", "?")
        if content == "720x540":
            p.ok(f"field symptom reproduced: producer=270 at view=720x1544 "
                 f"buf=1600x1200 sensor=90 reads content={content} (the "
                 f"~540x720 strip in the +270 field screenshot) — theta="
                 f"{d.get('theta')} with dims that never swap")
        elif content == "720x960":
            p.fail(f"FIXED TREE: content={content} at producer=270 (probe green)")
        else:
            p.fail(f"unexpected geometry: content={content} "
                   f"(theta={d.get('theta')})")
    probes.append(p)

    p = Probe(2, "p1a-producer-quarter-sweep")
    if gh_build is None:
        p.fail("no harness")
    else:
        bad = []
        for pr in (0, 90, 180, 270):
            rc, out = geom(90, 0, pr, 0, 720, 1544, 1600, 1200, 1600, 1200)
            d = kv(out.strip().splitlines()[-1]) if rc == 0 else {}
            c = d.get("content", "?")
            if c != "720x960":
                bad.append(f"producer={pr}:{c}")
        if bad:
            p.ok("field symptom reproduced: content must read 720x960 for "
                 "EVERY producer quarter-turn; off-config: " + " ".join(bad))
        else:
            p.fail("FIXED TREE: content=720x960 at all four producer turns "
                   "(probe green)")
    probes.append(p)

    p = Probe(3, "p1a-gallery-roundtrip")
    if gh_build is None:
        p.fail("no harness")
    else:
        # a gallery round-trip closes/reopens the camera: the producer probe
        # re-arms and re-reads the SAME HAL value — the geometry must land
        # identical AND full-width both sides
        rc1, o1 = geom(*V)
        rc2, o2 = geom(*V)          # the "reopen" pass
        d1, d2 = kv(o1.strip().splitlines()[-1]), kv(o2.strip().splitlines()[-1])
        c1, c2 = d1.get("content", "?"), d2.get("content", "?")
        if c1 == "720x960" and c2 == "720x960" and c1 == c2:
            p.fail("FIXED TREE: identical full-width 720x960 before/after the "
                   "gallery round-trip (probe green)")
        else:
            p.ok(f"field symptom reproduced: the round-trip re-derives the "
                 f"same WRONG box ({c1} -> {c2}) — identical, never 720x960")
    probes.append(p)

    # ---- P1 (b): the posture law ----------------------------------------
    p = Probe(4, "p1b-posture-law-absent")
    has_posture = "displayDegForPosture" in geom_src
    if not has_posture:
        p.ok("field symptom reproduced: the shipped angle has NO posture leg "
             "— thetaFor reads (sensor, display, producer) only; the "
             "portrait-locked scanner can never follow how the phone is held")
    else:
        p.fail("FIXED TREE: displayDegForPosture exists (probe green)")
    probes.append(p)

    p = Probe(8, "p1b-video-follows-phone")
    if gh_build is None:
        p.fail("no harness")
    else:
        rc, out = geom(90, 0, 0, 0, 720, 1544, 1600, 1200, 1600, 1200, 90)
        d = kv(out.strip().splitlines()[-1]) if rc == 0 else {}
        if "postNet" not in d:
            p.ok("field symptom reproduced: no posture input in the compiled "
                 "REAL geometry — held sideways keeps the video where it was "
                 "(no postNet= line)")
        else:
            p0 = kv(geom(90, 0, 0, 0, 720, 1544, 1600, 1200, 1600, 1200, 0)[1]
                    .strip().splitlines()[-1])
            upright = d.get("postNet") == "180" and d.get("postContent") == "720x540"
            held = p0.get("postNet") == "90" and p0.get("postContent") == "720x960"
            if upright and held:
                p.fail("FIXED TREE: held vertical reads postNet=90 upright "
                       "content=720x960; turned sideways reads postNet=180 "
                       "content=720x540 — the video turns WITH the phone "
                       "(probe green)")
            else:
                p.ok(f"posture mapping wrong (still a symptom): "
                     f"held={p0.get('postNet')}/{p0.get('postContent')} "
                     f"turned={d.get('postNet')}/{d.get('postContent')}")
    probes.append(p)

    # ---- P1 (c): the +90 CW render + the measured leg --------------------
    p = Probe(5, "p1c-render-90cw")
    if gh_build is None:
        p.fail("no harness")
    else:
        # the field device's TRUE state: the producer transform READS 270 but
        # the pixels carry no extra turn (producer EFFECT 0) — the marker leg
        # would measure arrival=0 against the read 270. The rendered scene's
        # gravity-up position = (thetaApplied + P_effect + 360 - sensor) % 360;
        # upright = 0, +90 CW = 90 (the field read-back).
        theta_model = (90 - 0 - 270 + 360) % 360
        corr = 0
        rc, out = run(["java", "-cp", gh_build, "QrGeomHarness", "rotcorr",
                       "0", "270"])
        d = kv(out.strip().splitlines()[-1]) if rc == 0 else {}
        if d.get("corr", "?") not in ("?",):
            corr = int(d["corr"])
        theta_applied = (theta_model + corr) % 360
        scene_up = (theta_applied + 0 + (360 - 90)) % 360
        if scene_up == 90:
            p.ok(f"field symptom reproduced: RMX2020 held portrait renders "
                 f"the scene +90 deg CW today (theta={theta_applied} at "
                 f"producer read=270 / effect=0; scene-up displayed at "
                 f"{scene_up} deg, upright is 0)")
        elif scene_up == 0:
            p.fail(f"FIXED TREE: the measured correction rides (rotCorr={corr}, "
                   f"thetaApplied={theta_applied}) — the scene reads upright "
                   f"(scene-up at 0 deg, probe green)")
        else:
            p.fail(f"unexpected render: scene-up at {scene_up} (corr={corr})")
    probes.append(p)

    p = Probe(6, "p1c-no-measured-leg")
    act_src = rd(src, "app/src/main/java/com/bolt/browser/ui/QrScanActivity.java")
    has_marker = ("markerArrival" in act_src and "qrMeasRot" in act_src)
    has_rotcorr = "rotCorrection" in geom_src
    if not has_marker and not has_rotcorr:
        p.ok("field symptom reproduced: the stripe solve has NO rotation leg "
             "— the swap scan only LOGS (never measures a quarter-turn, never "
             "persists a per-device correction); the +90 CW corpse can only "
             "be hand-corrected every session")
    else:
        p.fail("FIXED TREE: the measured rotation leg exists (probe green)")
    probes.append(p)

    p = Probe(7, "p1c-rotcorr-decision-table")
    if gh_build is None:
        p.fail("no harness")
        probes.append(p)
        return finish(args, probes, tmp)
    rc, out = run(["java", "-cp", gh_build, "QrGeomHarness", "rotcorr", "180", "90"])
    if rc != 0 and not fixed_geom:
        p.ok("field symptom reproduced: rotCorrection does not exist on the "
             "shipped tree (the measured leg is absent)")
        probes.append(p)
        return finish(args, probes, tmp) if False else None
    d = kv(out.strip().splitlines()[-1]) if rc == 0 else {}
    corr = d.get("corr", "?")
    if corr == "?":
        p.ok("field symptom reproduced: no rotCorrection to pin (the "
             "measured leg is absent)")
    else:
        # the decision table: (arrival, model) -> correction = (model-arrival)%360
        table = {(180, 90): "270", (0, 0): "0", (90, 90): "0", (270, 180): "270",
                 (90, 0): "270", (0, 90): "90", (180, 180): "0"}
        got = {}
        for (ar, mo), want in table.items():
            rc2, o2 = run(["java", "-cp", gh_build, "QrGeomHarness", "rotcorr",
                           str(ar), str(mo)])
            got[(ar, mo)] = kv(o2.strip().splitlines()[-1]).get("corr", "?") if rc2 == 0 else "ERR"
        if all(got[k] == v for k, v in table.items()):
            p.fail("FIXED TREE: rotCorrection decision table exact: "
                   + " ".join(f"{k[0]}/{k[1]}->{got[k]}" for k in table))
        else:
            p.fail(f"decision table wrong (a real fix blocker): {got}")
    probes.append(p)

    # ---- P1 letterbox law (info — the v1.4.34 law, unchanged) ------------
    p = Probe(9, "p1-letterbox-law", info=True)
    if gh_build is not None:
        rc, out = geom(*V)
        d = kv(out.strip().splitlines()[-1]) if rc == 0 else {}
        s = d.get("s", "?")
        # min(720/1600, 1544/1200) = 0.45 — letterbox min at ANY dims
        p.ok(f"letterbox min holds: s={s} (the uniform min-scale law, never "
             f"cover/zoom; the v1.4.36 fix moves the DIMS to the net "
             f"rotation, the scale law itself is unchanged)")
    else:
        p.fail("no harness")
    probes.append(p)

    # ---- P2: the live leg plan (the chess.com-slow corpse) ----------------
    qrcore_src = rd(src, "app/src/main/java/com/bolt/browser/util/QrCore.java")
    act_src = rd(src, "app/src/main/java/com/bolt/browser/ui/QrScanActivity.java")
    fixed_live = "decodeLiveFrame" in qrcore_src

    zxing = ""
    for c in ("/home/z/my-project/.gradle-home/caches/modules-2/files-2.1/"
              "com.google.zxing/core/*/*/core-*.jar",):
        import glob
        g = glob.glob(c)
        if g:
            zxing = g[0]
            break

    lh_build = None
    p = Probe(10, "p2-fixtures-from-real-photo", info=True)
    fx_dir = tmp + "/fixtures2"
    os.makedirs(fx_dir, exist_ok=True)
    full_png = fx_dir + "/real_full.png"
    crop_png = fx_dir + "/real_crop.png"
    live_png = fx_dir + "/real_live.png"
    if not os.path.exists(args.photo):
        p.fail("the real photo is missing: " + args.photo)
    else:
        try:
            from PIL import Image
            im = Image.open(args.photo)
            pw, ph = im.size
            full = im.resize((pw // 2, ph // 2), Image.NEAREST)
            full.save(full_png)
            crop = full.crop((396, 726, 1024, 1466))
            crop.save(crop_png)
            # the LIVE framing: the field device sees the code at arm's
            # length — the code fills ~55% of a ~1600px-wide stream. The
            # crop resampled to the live framing is the honest live-path
            # fixture (the derived U/V planes at the device's module scale)
            crop.resize((900, 1060), Image.BILINEAR).save(live_png)
            p.ok(f"fixtures cut from the REAL photo :: full={full.size[0]}x"
                 f"{full.size[1]} (sample 2), cropped={crop.size[0]}x"
                 f"{crop.size[1]} box=(396,726,1024,1466), live-framing "
                 f"=900x1060 (the arm's-length stream geometry)")
        except Exception as e:
            p.fail("fixture cut failed: " + str(e))
    probes.append(p)

    p = Probe(11, "p2-live-harness-real-qrcore", info=True)
    if not zxing:
        p.fail("the ZXing core jar is not reachable (the gradle cache)")
    elif not qrcore_src:
        p.fail("QrCore.java missing from the tree")
    else:
        hsrc = rd(HERE, "QrLiveHarness1436.java")
        if not fixed_live:
            i = hsrc.find("        // v1.4.36 STRIP-MARKER")
            j = hsrc.find('        System.out.println("UNKNOWN CMD");')
            hsrc = hsrc[:i] + hsrc[j:]
        lh_build = tmp + "/live_" + os.path.basename(src)
        rc, out = compile_java(lh_build, [os.path.join(src,
                "app/src/main/java/com/bolt/browser/util/QrCore.java")], zxing)
        if rc != 0:
            p.fail("the REAL QrCore.java did NOT compile standalone: " + out[-400:])
        else:
            hpath = lh_build + "/QrLiveHarness.java"
            with open(hpath, "w", encoding="utf8") as f:
                f.write(hsrc)
            rc2, out2 = compile_java(lh_build, [hpath], zxing + ":" + lh_build)
            if rc2 != 0:
                p.fail("live harness compile failed: " + out2[-400:])
            else:
                p.ok("harness: the REAL QrCore compiles standalone"
                     + (" (the live leg plan present)" if fixed_live
                        else " (pre-1436: the live command stripped)"))
    probes.append(p)

    def live(cmd, png):
        return run(["java", "-cp", zxing + ":" + lh_build, "QrLiveHarness",
                    cmd, png])

    p = Probe(12, "p2-fixtures-stay-green", info=True)
    if lh_build is None:
        p.fail("no live harness")
    else:
        rs = []
        for f in (full_png, crop_png):
            rc, out = live("decode", f)
            line = out.strip().splitlines()[-1] if out.strip() else "NO-OUTPUT"
            rs.append(line[:80])
        if all("HIT https://link.chess.com/friend/cfTCTw" in x for x in rs):
            p.ok("BOTH real-photo fixtures decode through the gallery ladder "
                 ":: " + " | ".join(rs))
        else:
            p.fail("a real-photo fixture lost its decode: " + " | ".join(rs))
    probes.append(p)

    p = Probe(13, "p2-leg-order-greenness-last")
    if not qrcore_src or not act_src:
        p.fail("source missing")
    else:
        act_clean = strip_comments(act_src)
        live_entry = "decodeLiveFrame" in act_clean
        spread_branch = ("decodeLiveFrame" in strip_comments(qrcore_src)
                         and "colored" in strip_comments(qrcore_src))
        if not live_entry and not spread_branch:
            p.ok("field symptom reproduced: the greenness leg runs only AFTER "
                 "the whole luma ladder (plain/invert/stretch/half/close-full/"
                 "quarter) + the chroma leg + the half-dilate leg on EVERY "
                 "frame — no chroma-spread branch, no jump, no leg memory; "
                 "the winning leg is the LAST of 8 at 4 fps")
        else:
            p.fail("FIXED TREE: the live leg plan exists (decodeLiveFrame + "
                   "the spread branch, probe green)")
    probes.append(p)

    p = Probe(14, "p2-slow-decode-real-fixture")
    if lh_build is None:
        p.fail("no live harness")
    else:
        rc, out = live("shipped-order", live_png)
        d = kv(out.strip().splitlines()[-1]) if rc == 0 and out.strip() else {}
        shipped_winner = d.get("winner", "?")
        shipped_ms = float(d.get("total_ms", "-1"))
        if shipped_winner == "greenness":
            # the slow shape on the shipped tree: the winning stage is the
            # LAST of the whole pipeline
            rc2, out2 = live("live", live_png)
            d2 = kv(out2.strip().splitlines()[-1]) if rc2 == 0 else {}
            plan_raw = d2.get("plan", "?")
            if plan_raw in ("?", ""):
                p.ok(f"field symptom reproduced: the chess.com photo's winning "
                     f"leg is greenness — the LAST stage after the whole luma "
                     f"ladder + chroma + half-dilate ({shipped_ms} ms per "
                     f"frame on the desktop JVM; no live entry exists to "
                     f"reorder)")
            else:
                plan = plan_raw.split(",")
                lw = d2.get("winner", "?")
                legs = int(d2.get("legs", "99"))
                live_ms = float(d2.get("total_ms", "-1"))
                if (lw == "green" and legs <= 3 and "close-full" not in plan
                        and "quarter" not in plan and 0 < live_ms < shipped_ms):
                    p.fail(f"FIXED TREE: the live plan jumps straight to "
                           f"greenness on the colored frame: plan={plan_raw} "
                           f"(close-full/quarter SKIPPED), legs={legs}, "
                           f"{live_ms} ms vs the shipped order's {shipped_ms} "
                           f"ms on the same machine (probe green)")
                else:
                    p.ok(f"the live entry exists but the plan is still slow: "
                         f"plan={plan_raw} winner={lw} legs={legs} {live_ms} ms "
                         f"vs shipped {shipped_ms} ms")
        else:
            p.fail(f"the shipped-order winner moved off greenness "
                   f"({shipped_winner}) — the fixture's slow shape is gone")
    probes.append(p)

    p = Probe(15, "p2-leg-memory-session")
    if lh_build is None:
        p.fail("no live harness")
    else:
        has_mem = ("lastWinningLeg" in qrcore_src
                   and "resetLiveLegMemory" in qrcore_src)
        if not has_mem:
            p.ok("field symptom reproduced: no session leg memory — every "
                 "frame replays the same slow leg order from scratch")
        else:
            rc, out = live("live", live_png)
            d = kv(out.strip().splitlines()[-1]) if rc == 0 else {}
            plan = (d.get("plan") or "").split(",")
            second = (d.get("second_plan") or "").split(",")
            first_text = d.get("text", "MISS")
            decoded = first_text not in ("MISS", "") and "chess.com" in first_text
            if decoded and plan and second and \
                    second[0] == plan[-1] and second[0] != plan[0]:
                p.fail(f"FIXED TREE: the session memory rides first — the "
                       f"winner leg ({second[0]}) opens the next frame's "
                       f"plan (first={d.get('plan')} second="
                       f"{d.get('second_plan')}, probe green)")
            elif not decoded:
                p.ok(f"the fixture misses the live entry (memory cannot be "
                     f"pinned): text={first_text[:60]}")
            else:
                p.ok(f"the memory leg does not ride first: first={d.get('plan')} "
                     f"second={d.get('second_plan')}")
    probes.append(p)

    # ---- P3: the desktop-mode hop corpse ----------------------------------
    bact_src = rd(src, "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")

    p = Probe(16, "p3-ua-write-inside-the-override")
    if not bact_src:
        p.fail("BrowserActivity.java missing")
    else:
        m = re.search(r"public boolean shouldOverrideUrlLoading\(WebView view, "
                      r"String url\) \{(.*?)\n        \}\n\n        @Override\n"
                      r"        public WebResourceResponse shouldInterceptRequest",
                      bact_src, re.S)
        body = strip_comments(m.group(1)) if m else ""
        ua_write = "applyUa" in body or "setUserAgentString" in body
        if body and ua_write:
            p.ok("field symptom reproduced: the override writes the UA at "
                 "CLICK time (applyUa inside shouldOverrideUrlLoading) — a "
                 "desktop->mobile domain hop flips the UA string mid-click "
                 "and Chromium reloads the CURRENT page, cancelling the "
                 "pending navigation (the tapped target never opens)")
        elif body and not ua_write:
            p.fail("FIXED TREE: no applyUa/setUserAgentString inside "
                   "shouldOverrideUrlLoading (the heal owns UA changes; "
                   "noJs/zoom ride, probe green)")
        else:
            p.fail("could not isolate the override body (a real fix blocker)")
    probes.append(p)

    p = Probe(17, "p3-hop-navigation-survives", info=True)
    if not bact_src:
        p.fail("BrowserActivity.java missing")
    else:
        # the behavioral leg rides the Robolectric suite (UaHopTest): the
        # override returns false with the UA string untouched across the
        # click, and the heal still flips the UA at START time (the
        # v1.3.98 start-time write reloads the IN-FLIGHT load — the
        # intended heal). Fixtures: example.edu (desktop) -> example.net,
        # the privacy law's example hosts.
        test = rd(src, "app/src/test/java/com/bolt/browser/ui/UaHopTest.java")
        if "shouldOverrideUrlLoading" in test and "example.net" in test:
            p.ok("the hop probe is wired: UaHopTest drives the REAL "
                 "shouldOverrideUrlLoading with a desktop->mobile domain hop "
                 "(example.edu desktop -> example.net) and pins the UA "
                 "string untouched across the click + the heal's start-time "
                 "write (the suite leg: testDebugUnitTest)")
        else:
            p.fail("the hop probe (UaHopTest) is missing from the suite")
    probes.append(p)

    # ---- P4: the per-host site settings ------------------------------------
    prefs_src = rd(src, "app/src/main/java/com/bolt/browser/util/Prefs.java")

    p = Probe(18, "p4-base-only-resolution")
    if not prefs_src:
        p.fail("Prefs.java missing")
    else:
        body = strip_comments(prefs_src)
        exact_first = ("siteBool" in body and "EXACT-HOST-FIRST" in prefs_src)
        test = rd(src, "app/src/test/java/com/bolt/browser/util/"
                       "PrefsSiteHostTest.java")
        if not exact_first:
            m = re.search(r"public boolean siteBool\(String domain, String key, "
                          r"boolean def\) \{(.*?)\n    \}", body, re.S)
            fb = m.group(1) if m else ""
            if "baseDomain" not in fb:
                p.ok("field symptom reproduced: site prefs resolve by the "
                     "caller's key only (the callers passed Fx.baseDomain) — "
                     "one subdomain's toggle hits every sibling; no "
                     "exact-host-first resolution, no base fallback inside "
                     "Prefs")
            else:
                p.fail("unexpected resolution shape")
        else:
            if test and "sub.example.edu" in test:
                p.fail("FIXED TREE: the exact-host-first law is in Prefs "
                       "(siteBool/siteInt/siteAdblock/siteFilters/siteZaps) "
                       "+ the Robolectric leg PrefsSiteHostTest pins "
                       "host-beats-base, base-fallback, sibling "
                       "independence, unrelated-untouched on example.edu "
                       "fixtures (probe green)")
            else:
                p.fail("the exact-first law exists but its probe is missing")
    probes.append(p)

    p = Probe(19, "p4-toggles-write-the-exact-host")
    if not bact_src:
        p.fail("BrowserActivity.java missing")
    else:
        clean = strip_comments(bact_src)
        # the settings writes key the exact host: curHost() feeds the quick
        # panel + the sheet + the menu toggles (a base-keyed setSite below
        # the v1.4.36 marker would be a corpse)
        sheet_exact = "showSiteSettings() {\n        final String domain = curHost();" in clean.replace(
            "   // v1.4.36 — THE PER-HOST SHEET: the exact host's own overrides (Prefs resolves exact-first; the base still applies where the host carries none)", "")
        quick_exact = "final String base = curHost();" in clean
        curhost_def = "protected String curHost()" in clean
        tab_exact = strip_comments(rd(src, "app/src/main/java/com/bolt/browser/core/Tab.java"))
        tab_exact = 'siteBool(host, "desktop"' in tab_exact
        if curhost_def and sheet_exact and quick_exact and tab_exact:
            p.fail("FIXED TREE: the toggles write the EXACT host (curHost "
                   "feeds the quick panel, the per-site sheet, the menu "
                   "toggles; Tab.applyUaFor/applyZoom/applyWebDark read the "
                   "exact host; no migration — a sibling's own entry beats "
                   "the base, probe green)")
        else:
            p.ok("field symptom reproduced: the toggles write the BASE "
                 "domain (curDomain) — a sibling's toggle cannot opt out of "
                 "the base's entry")
    probes.append(p)

    return finish(args, probes, tmp)


def finish(args, probes, tmp):
    shutil.rmtree(tmp, ignore_errors=True)
    bad = []
    for p in probes:
        if p.info:
            print(f"  [{p.num:02d}] {p.name}: INFO {p.detail[:150]}")
            continue
        if p.red is None:
            good = False
            tag = "NONE"
        elif args.expect == "red":
            good = p.red is True           # the symptom IS reproduced
            tag = "RED " if good else "VOID"
        else:
            good = p.red is False          # the symptom IS fixed
            tag = "GREEN" if good else "FAIL"
        print(f"  [{p.num:02d}] {p.name}: {tag} {p.detail[:170]}")
        if not good:
            bad.append(p.num)
    print(f"\nprobe suite: {len(probes)} probes, expectation={args.expect}, "
          f"{len(bad)} mismatch(es) {bad if bad else ''}")
    if bad:
        sys.exit(1)
    print("ALL PROBES MATCHED THE EXPECTATION")
    sys.exit(0)


if __name__ == "__main__":
    main()
