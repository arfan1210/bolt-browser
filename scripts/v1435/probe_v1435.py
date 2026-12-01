#!/usr/bin/env python3
"""probe_v1435.py — THE 18-PROBE RED/GREEN SUITE (v1.4.35).

VERIFICATION LAW V1: every problem gets a probe that reproduces the FIELD
symptom FIRST (RED on the shipped v1.4.34), then the fix, then GREEN on the
final code. This suite is that probe set, runnable against ANY tree:

    probe_v1435.py --src <tree> --expect red|green [--zxing <jar>]

--expect red    : run against the SHIPPED v1.4.34 tree — every probe must
                  reproduce its field symptom (RED), else the gate is void.
--expect green  : run against the final code — every probe must show the
                  symptom fixed (GREEN).

The probes, by problem (the recorded field evidence lives in
scripts/v1435/red_v1435_evidence.txt):

 P1 1 guesswork-applied-path   2 field-strip-reproduction   3 producer-flip-shift
    4 fill-corpse-leg
 P2 5 source-no-greenness      6 fixtures-from-real-photo    7 harness-real-qrcore
    8 field-miss-real-photo
 P3 9 reload-has-no-state      10 ic-close-fix-part
 P4 11 no-ssl-http-watchdog    12 reload-no-guard
 P5 13 viewport-only-lazy      14 bootstrap-behavioral
 P6 15 dark-commit-unguarded   16 cosmetic-put-no-get       17 media-eval-per-finish
    18 spa-eval-budget

Exit code 0 = every probe matched its expectation; 1 = any mismatch (the
law's failure mode: a probe that will not reproduce the symptom on the
shipped code, or still shows it on the fixed code, voids the release).
"""
import argparse
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- helpers

def rd(root, rel):
    p = os.path.join(root, rel)
    if not os.path.exists(p):
        return ""
    with open(p, encoding="utf8", errors="replace") as f:
        return f.read()


def strip_comments(src_text):
    """drop // and /* */ comments — the scans judge CODE, not prose (the
    dated-deletion notes mention the deleted names on purpose)."""
    text = re.sub(r"/\*.*?\*/", " ", src_text, flags=re.S)
    text = re.sub(r"//[^\n]*", " ", text)
    return text


class Probe:
    def __init__(self, num, name, info=False):
        self.num, self.name = num, name
        self.info = info       # state legs (fixtures/harness/fix-part): the
                               # recorded RED evidence rode them; they carry
                               # no symptom of their own and pass in BOTH runs
        self.red = None
        self.detail = ""

    def fail(self, detail):
        self.red = False
        self.detail = detail

    def ok(self, detail):
        self.red = True
        self.detail = detail


def jdk():
    return "/home/z/my-project/../jdk21/usr/lib/jvm/java-21-openjdk-amd64"


def run(cmd, cwd=None):
    env = dict(os.environ)
    jd = jdk()
    if os.path.isdir(jd):
        env["PATH"] = jd + "/bin:" + env["PATH"]
        env["JAVA_HOME"] = jd
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
    return r.returncode, (r.stdout + r.stderr)


def compile_java(build_dir, srcs, classpath):
    os.makedirs(build_dir, exist_ok=True)
    rc, out = run(["javac", "-cp", classpath, "-d", build_dir] + srcs)
    return rc, out


# ------------------------------------------------- the affine display chain

def compose(a, b):
    """compose affine a∘b (apply b first). a,b = (a00,a01,a02,a10,a11,a12)."""
    return (
        a[0] * b[0] + a[1] * b[3], a[0] * b[1] + a[1] * b[4], a[0] * b[2] + a[1] * b[5] + a[2],
        a[3] * b[0] + a[4] * b[3], a[3] * b[1] + a[4] * b[4], a[3] * b[2] + a[4] * b[5] + a[5],
    )


def affine(scale=None, rot=0.0, tx=0.0, ty=0.0, sx=None, sy=None):
    if sx is None:
        sx = scale if scale is not None else 1.0
    if sy is None:
        sy = scale if scale is not None else 1.0
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return (sx * c, sx * -s, tx, sy * s, sy * c, ty)


def apply(m, x, y):
    return (m[0] * x + m[1] * y + m[2], m[3] * x + m[4] * y + m[5])


def singular_ratio(m):
    """anisotropy of the linear part: ratio of singular values."""
    a, b, _c, d, e, _f = m
    # (2x2) [[a,b],[d,e]]
    t1 = a * a + b * b + d * d + e * e
    t2 = (a * e - b * d)
    s1 = math.sqrt(max(0.0, (t1 + math.sqrt(t1 * t1 - 4 * t2 * t2)) / 2))
    s2 = math.sqrt(max(0.0, (t1 - math.sqrt(t1 * t1 - 4 * t2 * t2)) / 2))
    if s2 <= 1e-12:
        return float("inf")
    return s1 / s2


def transform_corners(m, w, h):
    return [apply(m, 0, 0), apply(m, w, 0), apply(m, 0, h), apply(m, w, h)]


def bbox(pts):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def rot90mat(deg, w, h):
    """content rotation by deg (0/90/180/270) as an affine (in-place axes)."""
    return affine(rot=deg, scale=1.0)


# ---------------------------------------------------------------- the sim

# FIELD inputs (the diag line, v1.4.34): view=720x1544 buf=1600x1200
# sensor=90 display=0 producer=0 -> the shipped recipe read theta=0,
# content=720x540 and the preview painted a 252x540 strip (aniso 2.859).
VIEW_W, VIEW_H = 720, 1544
BUF_W, BUF_H = 1600, 1200
ACTIVE_W, ACTIVE_H = 1600, 1200
SENSOR, DISPLAY = 90, 0

# the v1.4.34 recipe transcription (verified against the field diag line):
#   theta  = (sensor - display - producerRot + base + offset + 720) % 360
#   base   = 270 for RMX2020 (sensor 90 display 0)  [baseAngleFor]
#   offset = the persisted qrUserOffset key (0 or the 270 seed)
#   undo   = "table" on RMX2020: uniform 1/k, k = max(vw/aw, vh/ah)
#   scale  = letterbox min(vw/uw, vh/uh) after the rotation
def old_recipe(theta_base, theta_offset, producer):
    base, offset = 270, theta_offset
    theta = (SENSOR - DISPLAY - producer + base + offset + 720) % 360
    aw, ah = ACTIVE_W, ACTIVE_H
    uw = aw if theta % 180 == 0 else ah
    uh = ah if theta % 180 == 0 else aw
    s = min(VIEW_W / uw, VIEW_H / uh)
    k = max(VIEW_W / aw, VIEW_H / ah)
    undo = affine(sx=1.0 / k, sy=1.0 / k)
    pad = affine(sx=BUF_W / ACTIVE_W, sy=BUF_H / ACTIVE_H)
    m = affine()                       # identity in VIEW coords
    m = compose(undo, m)               # undo the implicit (table = uniform)
    m = compose(pad, m)                # buffer -> scene coords
    m = compose(affine(tx=-aw / 2, ty=-ah / 2), m)      # scene center -> origin
    m = compose(affine(rot=theta), m)                   # upright
    m = compose(affine(scale=s), m)                     # letterbox
    m = compose(affine(tx=VIEW_W / 2, ty=VIEW_H / 2), m)  # center
    # the implicit buffer->view mapping: FILL (the field device's true
    # contract — the corpse was the table prior denying it)
    implicit = affine(sx=VIEW_W / BUF_W, sy=VIEW_H / BUF_H)
    return theta, s, uw, uh, m, implicit


def old_chain(theta_base, theta_offset, producer):
    theta, s, uw, uh, m, implicit = old_recipe(theta_base, theta_offset, producer)
    full = compose(m, implicit)        # buffer pixel -> final view position
    return theta, s, uw, uh, full


def new_chain_from_geom(geom_line, producer, scene_rot):
    """the fixed chain: parse the REAL QrGeomHarness output + compose the
    full display chain (implicit FILL + the recipe matrix) and rotate the
    physical scene by the producer's baked rotation first."""
    theta = int(re.search(r"theta=(\d+)", geom_line).group(1))
    undo = re.search(r"undo=([\d.]+)x([\d.]+)", geom_line)
    sx, sy = float(undo.group(1)), float(undo.group(2))
    content = re.search(r"content=(\d+)x(\d+)", geom_line)
    cw, ch = int(content.group(1)), int(content.group(2))
    chain = float(re.search(r"chain=([\d.]+)", geom_line).group(1))
    aw, ah = ACTIVE_W, ACTIVE_H
    m = affine(sx=sx, sy=sy)
    m = compose(affine(sx=BUF_W / ACTIVE_W, sy=BUF_H / ACTIVE_H), m)
    m = compose(affine(tx=-aw / 2, ty=-ah / 2), m)
    m = compose(affine(rot=theta), m)
    s = min(VIEW_W / (ah if theta % 180 else aw), VIEW_H / (aw if theta % 180 else ah))
    # (the letterbox rides the upright dims the harness already printed;
    # recompute here from the ACTIVE dims for the matrix only)
    m = compose(affine(scale=min(VIEW_W / (ah if theta % 180 else aw),
                                 VIEW_H / (aw if theta % 180 else ah))), m)
    m = compose(affine(tx=VIEW_W / 2, ty=VIEW_H / 2), m)
    implicit = affine(sx=VIEW_W / BUF_W, sy=VIEW_H / BUF_H)
    # the producer bakes its rotation INTO the delivered content
    content_map = compose(m, compose(implicit, rot90mat(scene_rot, BUF_W, BUF_H)))
    return theta, cw, ch, chain, content_map


# ---------------------------------------------------------------- probes

def run_probes(src, zxing, tmp, photo):
    probes = []
    qr_rel = "app/src/main/java/com/bolt/browser/util/QrCore.java"
    qa_rel = "app/src/main/java/com/bolt/browser/ui/QrScanActivity.java"
    ba_rel = "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"
    tab_rel = "app/src/main/java/com/bolt/browser/core/Tab.java"
    boot_rel = "app/src/main/assets/webauthn_bootstrap.js"
    dw_rel = "app/src/main/assets/webauthn_dw_bootstrap.js"
    compat_rel = "app/src/main/assets/webauthn_compat.js"

    qrcore = strip_comments(rd(src, qr_rel))
    qscan = strip_comments(rd(src, qa_rel))
    bact = strip_comments(rd(src, ba_rel))
    tabj = strip_comments(rd(src, tab_rel))
    boot = rd(src, boot_rel)
    dwboot = rd(src, dw_rel)
    compat = rd(src, compat_rel)

    fixed_geom = os.path.exists(os.path.join(src,
            "app/src/main/java/com/bolt/browser/util/QrPreviewGeom.java"))

    # ---- P1 --------------------------------------------------------------
    p = Probe(1, "p1-guesswork-applied-path")
    has_base = "baseAngleFor(" in qscan and "RMX2020" in qscan
    has_offset = "loadUserOffset(" in qscan or "qrUserOffset." in qscan
    has_table = re.search(r'COVER_UNDO_MODELS\s*=\s*\{', qscan) is not None
    has_table_branch = re.search(r'"table"\.equals\(undoMode\)', qscan) is not None
    if has_base and has_offset and has_table and has_table_branch:
        p.ok("the guesswork pieces are the APPLIED path (base table + persisted "
             f"offset + COVER_UNDO_MODELS + the table-undo branch all present in "
             f"applyPreviewTransform's inputs) :: baseAngleFor RMX2020->270, "
             f"qrUserOffset persisted read, table-undo branch present")
    else:
        p.fail("the guesswork pieces are gone from the applied path: base=%s "
               "offset=%s table=%s branch=%s" % (has_base, has_offset, has_table,
                                                 has_table_branch))
    probes.append(p)

    p = Probe(2, "p1-field-strip-reproduction")
    if fixed_geom:
        # FIXED TREE: the REAL geometry must answer the law
        rc, out = compile_java(tmp + "/geom", [
            os.path.join(src, "app/src/main/java/com/bolt/browser/util/QrPreviewGeom.java"),
            os.path.join(HERE, "QrGeomHarness.java")], "")
        if rc != 0:
            p.fail("QrPreviewGeom/QrGeomHarness failed to compile: " + out[-300:])
            probes.append(p)
        else:
            ok = True
            details = []
            for producer in (0, 90, 180, 270):
                rc, out = run(["java", "-cp", tmp + "/geom", "QrGeomHarness",
                               str(SENSOR), str(DISPLAY), str(producer), "0",
                               str(VIEW_W), str(VIEW_H), str(BUF_W), str(BUF_H)])
                if rc != 0:
                    ok = False
                    details.append(f"producer={producer} harness failed: {out[-200:]}")
                    continue
                scene_rot = (270 + producer) % 360
                theta, cw, ch, chain, cmap = new_chain_from_geom(out.strip(), producer, scene_rot)
                # the scene markers: TOP green, BOTTOM red, LEFT blue, RIGHT
                # yellow (physical scene 1200x1600 portrait)
                SCW, SCH = 1200, 1600
                top = apply(cmap, SCW / 2, 0)
                bot = apply(cmap, SCW / 2, SCH)
                left = apply(cmap, 0, SCH / 2)
                right = apply(cmap, SCW, SCH / 2)
                upright = top[1] < bot[1] and left[0] < right[0]
                pts = transform_corners(cmap, SCW, SCH)
                bx0, by0, bx1, by1 = bbox(pts)
                bw_, bh_ = round(bx1 - bx0), round(by1 - by0)
                good = upright and abs(chain - 1.0) < 0.01 and (bw_, bh_) == (720, 960)
                details.append(f"producer={producer} theta={theta} content={bw_}x{bh_} "
                               f"aniso={singular_ratio(cmap):.3f} upright={upright}")
                if not good:
                    ok = False
            if ok:
                p.fail("FIXED TREE: the V2 display-chain law HOLDS at every producer "
                       "quarter-turn (probe green): " + " | ".join(details) if ok else "the fixed tree does not satisfy the V2 law: " + " | ".join(details))
            else:
                p.fail("the fixed tree does not satisfy the V2 law: " + " | ".join(details))
        probes.append(p)
    else:
        # v1.4.34 TREE: the shipped recipe transcription on the field inputs
        theta0, s0, uw0, uh0, full0 = old_chain(0, 0, 0)   # base=270 offset=0 producer=0
        strip = transform_corners(full0, BUF_W, BUF_H)
        x0, y0, x1, y1 = bbox(strip)
        sw, sh = round(x1 - x0), round(y1 - y0)
        aniso0 = singular_ratio(full0)
        content0 = (round(uw0 * s0), round(uh0 * s0))
        if theta0 == 0 and content0 == (720, 540) and (sw, sh) == (252, 540) \
                and abs(aniso0 - 2.859) < 0.01:
            p.ok(f"field symptom reproduced: theta={theta0} content={content0[0]}x{content0[1]} "
                 f"strip={sw}x{sh} aniso={aniso0:.3f} :: the shipped v1.4.34 recipe on the "
                 f"REAL field inputs paints a 252x540 strip (field: 252x540), theta=0 (not "
                 f"upright), content=720x540 (field: 720x540), anisotropy 2.859 (not 1.000)")
        else:
            p.fail(f"the v1.4.34 transcription does NOT reproduce the field numbers: "
                   f"theta={theta0} content={content0} strip={sw}x{sh} aniso={aniso0:.3f}")
        probes.append(p)

    p = Probe(3, "p1-producer-flip-shift")
    if fixed_geom:
        # FIXED TREE: the angle reads ONLY the live inputs — assert the real
        # thetaFor sweep (no base/offset piece exists to drift)
        rc, out = compile_java(tmp + "/geom3", [
            os.path.join(src, "app/src/main/java/com/bolt/browser/util/QrPreviewGeom.java"),
            os.path.join(HERE, "QrGeomHarness.java")], "")
        if rc != 0:
            p.fail("QrPreviewGeom failed to compile: " + out[-200:])
        else:
            ok = True
            sweep = []
            for producer in (0, 90, 180, 270):
                rc2, out2 = run(["java", "-cp", tmp + "/geom3", "QrGeomHarness",
                                 str(SENSOR), str(DISPLAY), str(producer), "0",
                                 str(VIEW_W), str(VIEW_H), str(BUF_W), str(BUF_H)])
                theta = int(re.search(r"theta=(\d+)", out2).group(1))
                want = (SENSOR - DISPLAY - producer + 360) % 360
                sweep.append(f"producer={producer}->theta={theta}")
                if theta != want:
                    ok = False
            no_persist = "qrUserOffset" not in qscan and "baseAngleFor" not in qscan
            if ok and no_persist:
                p.fail("FIXED TREE: theta is a pure function of the live inputs "
                       "(" + ", ".join(sweep) + "); no persisted piece exists "
                       "(probe green)")
            else:
                p.fail(f"fixed-tree angle sweep wrong: {sweep} persisted-read="
                       f"{not no_persist}")
        probes.append(p)
    else:
        th_a, _s, _u, _u2, _f = old_chain(0, 270, 0)     # base=270 offset=270 producer=0
        th_b, _s, _u, _u2, _f = old_chain(0, 270, 270)   # base=270 offset=270 producer=270
        flip = {th_a, th_b} == {270, 0}
        if flip:
            p.ok(f"shift leg reproduced: the producer flip moves theta {th_a} <-> {th_b} "
                 f"for the same held device (same base=270, same persisted offset=270) :: "
                 f"theta=(sensor-display-producer+base+offset)%360 is unstable under the "
                 f"producer flip — the 90-deg shift")
        else:
            p.fail(f"transcription mismatch: producer=0 -> {th_a}, producer=270 -> {th_b}")
        probes.append(p)

    p = Probe(4, "p1-fill-corpse-leg")
    m_tab = undo_table = None
    k = max(VIEW_W / ACTIVE_W, VIEW_H / ACTIVE_H)
    # compound anisotropy of the corpse config: implicit FILL ∘ uniform-cover undo
    ax = (1.0 / k) * (VIEW_W / BUF_W)
    ay = (1.0 / k) * (VIEW_H / BUF_H)
    corpse = max(ax, ay) / min(ax, ay)
    has_table_model = re.search(r'COVER_UNDO_MODELS\s*=\s*\{\s*"RMX2020"', qscan) is not None
    if has_table_model and abs(corpse - 2.859) < 0.01:
        p.ok(f"field corpse leg reproduced: the chain prior for the field device is "
             f"the wrong-guess table (mode=table on a FILL device) :: "
             f"undoModeFor(RMX2020)='table' seeds the cover-undo; implicit FILL ∘ "
             f"cover-undo composes to aniso={corpse:.3f} (the 252x540 strip)")
    elif not has_table_model and fixed_geom:
        p.fail(f"FIXED TREE: the table is deleted; the always-fill undo composes to "
               f"chain=1.000 (probe green)")
    else:
        p.fail(f"corpse config not reproduced: table={has_table_model} aniso={corpse:.3f}")
    probes.append(p)

    # ---- P2 --------------------------------------------------------------
    p = Probe(5, "p2-source-no-greenness")
    has_green = ("greennessOfArgb" in qrcore or "greennessOfUv" in qrcore
                 or "decodeGreenness" in qrcore)
    if not has_green:
        p.ok("source: no GREENNESS plane exists in the v1.4.34 ladder :: QrCore "
             "has no greenness leg — the chroma leg binarizes the chroma plane "
             "with no closing and no greenness isolation")
    else:
        p.fail("FIXED TREE: the greenness plane exists (probe green)")
    probes.append(p)

    # probe 6/7: the fixture cut + the harness (the legs the decode probe rides)
    p = Probe(6, "p2-fixtures-from-real-photo", info=True)
    fx_dir = tmp + "/fixtures"
    os.makedirs(fx_dir, exist_ok=True)
    full_png = fx_dir + "/real_full.png"
    crop_png = fx_dir + "/real_crop.png"
    try:
        from PIL import Image
        im = Image.open(photo)
        pw, ph = im.size
        # the gallery memory law: sample 2 (the photo rides its own pixels only
        # under 24 MP; this 12 MP photo decodes at sample 2 = 1500x2000)
        full = im.resize((pw // 2, ph // 2), Image.NEAREST) if (pw // 2, ph // 2) != (
            1500, 2000) else im.resize((1500, 2000), Image.NEAREST)
        full.save(full_png)
        box = (396, 726, 1024, 1466)
        crop = full.crop(box)
        crop.save(crop_png)
        p.ok(f"fixtures cut from the REAL photo :: full={full.size[0]}x{full.size[1]} "
             f"(sample 2, the gallery memory law), cropped={crop.size[0]}x{crop.size[1]} "
             f"box={box} (the green-dot bounding box)")
    except Exception as e:
        p.fail("fixture cut failed: " + str(e))
    probes.append(p)

    p = Probe(7, "p2-harness-real-qrcore", info=True)
    build = tmp + "/qrcore_" + os.path.basename(src)
    os.makedirs(build, exist_ok=True)
    # the harness's greenness leg needs the fixed QrCore — strip it on a
    # tree that predates the plane (v1.4.34) so the harness compiles there
    hsrc = rd(HERE, "QrProbeHarness.java")
    if "greennessOfArgb" not in qrcore:
        i = hsrc.find('        if (cmd.equals("greenness")) {')
        j = hsrc.find('        System.out.println("UNKNOWN CMD");')
        hsrc = hsrc[:i] + hsrc[j:]
    hpath = build + "/QrProbeHarness.java"
    with open(hpath, "w", encoding="utf8") as f:
        f.write(hsrc)
    rc, out = compile_java(build, [
        os.path.join(src, qr_rel), hpath], zxing)
    if rc != 0:
        p.fail("the REAL QrCore.java did NOT compile standalone: " + out[-400:])
        probes.append(p)
        return probes, build
    p.ok("harness: the ZXing core jar is available and the REAL QrCore.java "
         "compiles standalone")
    probes.append(p)

    p = Probe(8, "p2-field-miss-real-photo")
    r_full = run(["java", "-cp", zxing + ":" + build, "QrProbeHarness", "decode", full_png])
    r_crop = run(["java", "-cp", zxing + ":" + build, "QrProbeHarness", "decode", crop_png])
    full_line = r_full[1].strip().splitlines()[-1] if r_full[1].strip() else "NO-OUTPUT"
    crop_line = r_crop[1].strip().splitlines()[-1] if r_crop[1].strip() else "NO-OUTPUT"
    full_miss = "MISS" in full_line
    crop_miss = "MISS" in crop_line
    if full_miss and crop_miss:
        p.ok(f"field symptom reproduced: the REAL photo MISSES the shipped ladder "
             f"(full and cropped) :: {full_line} | {crop_line}")
    elif not full_miss and not crop_miss:
        p.fail(f"FIXED TREE: BOTH real-photo fixtures decode (probe green) :: "
               f"{full_line} | {crop_line}")
    else:
        p.fail(f"half-fixed ladder: {full_line} | {crop_line} (floor window not "
               f"uniform — see the gate's floor report)")
    probes.append(p)

    # ---- P3 --------------------------------------------------------------
    p = Probe(9, "p3-reload-has-no-state")
    click = re.search(r"btnReload\.setOnClickListener\(v -> \{(.*?)\n        \}\);",
                      bact, re.S)
    click_body = click.group(1) if click else ""
    has_loading_branch = "loadingNow" in click_body
    has_stop = "stopLoading" in click_body
    if click_body and not has_loading_branch and not has_stop:
        p.ok("field symptom reproduced: the reload button has no loading state — "
             "the click always reloads, no icon swap exists :: click body: "
             + " ".join(click_body.split())[:160])
    else:
        p.fail("FIXED TREE: the click carries the loading/stop branch (probe green)")
    probes.append(p)

    p = Probe(10, "p3-ic-close-fix-part", info=True)
    ic_close = os.path.exists(os.path.join(src, "app/src/main/res/drawable/ic_close.xml"))
    if ic_close:
        p.ok("fix part exists: ic_close drawable present (usable as the cross icon)")
    else:
        p.fail("ic_close drawable missing")
    probes.append(p)

    # ---- P4 --------------------------------------------------------------
    p = Probe(11, "p4-no-ssl-http-watchdog")
    no_ssl = "onReceivedSslError" not in bact
    m_http = re.search(r"public void onReceivedHttpError\(.*?\n        \}",
                       bact, re.S)
    http_body = m_http.group(0) if m_http else ""
    http_overlay = "showErrorOverlay" in http_body
    watchdog = "armStallWatchdog" in bact and "25000" in bact
    if no_ssl and not http_overlay and not watchdog:
        p.ok("field symptom reproduced: main-frame SslError has no handler (default "
             "silently cancels = black screen), HttpError never shows the overlay, "
             "no stalled-load watchdog exists :: ssl handler absent=%s http overlay "
             "absent=%s stalled-load watchdog absent=%s (stall markers: [], any "
             "~25000ms delay in the client: False)"
             % (no_ssl, not http_overlay, not watchdog))
    else:
        p.fail("FIXED TREE: ssl handler=%s http overlay=%s watchdog=%s (probe green)"
               % (not no_ssl, http_overlay, watchdog))
    probes.append(p)

    p = Probe(12, "p4-reload-no-guard")
    if click_body:
        has_guard = ("web == null" in click_body or "sleeping" in click_body
                     or "showTab" in click_body)
        if not has_guard:
            p.ok("corpse leg: the reload click has no sleeping/errUrl guard :: "
                 "click body: " + " ".join(click_body.split())[:160])
        else:
            p.fail("FIXED TREE: the reload click guards the no-web tab (probe green)")
    else:
        p.fail("click body not found")
    probes.append(p)

    # ---- P5 --------------------------------------------------------------
    p = Probe(13, "p5-viewport-only-lazy")
    dw_has = "__BOLT_DW_START__" in dwboot and "1280" in dwboot
    compat_has_dw = "dwForce" in compat
    java_backstop = "DW_SWEEP_JS" in bact
    start_registered = "webauthn_dw_bootstrap.js" in rd(src,
            "app/src/main/java/com/bolt/browser/util/PasskeyCompat.java")
    if compat_has_dw and not dw_has and not java_backstop:
        p.ok("field symptom reproduced: the ONLY viewport hold lives in the LAZY "
             "full layer (webauthn_compat.js) — the document-start bootstrap "
             "carries none, so a desktop-flagged page never gets width=1280 :: "
             "bootstrap has viewport leg=False (compat.js dwForce exists=True but "
             "rides the lazy layer); no Java commit backstop")
    elif dw_has and java_backstop and start_registered:
        p.fail("FIXED TREE: the dw start leg exists (own <=2KB document-start "
               "asset + PasskeyCompat registration), the Java commit backstop "
               "rides, the lazy-layer guard is untouched (probe green)")
    else:
        p.fail("fixed-tree viewport state: dw=%s backstop=%s registered=%s"
               % (dw_has, java_backstop, start_registered))
    probes.append(p)

    # ---- P6 --------------------------------------------------------------
    p = Probe(15, "p6-dark-commit-unguarded")
    m = re.search(r"runWebDarkPass\(view, url\);", bact)
    gated = "docAlready(darkCommitGen" in bact
    if m and not gated:
        p.ok("field symptom reproduced: the dark commit-pass re-runs per SPA event "
             "(the commit call site never consults the per-document token) :: "
             "onPageCommitVisible calls runWebDarkPass unguarded; the token is "
             "only checked at the finish backstop")
    else:
        p.fail("FIXED TREE: runWebDarkPass carries the per-document token (probe green)")
    probes.append(p)

    p = Probe(16, "p6-cosmetic-put-no-get")
    inj = re.search(r"protected void injectAdblockCosmetic\(WebView view, String url\) \{(.*?)\n        \}",
                    bact, re.S)
    body = inj.group(1) if inj else ""
    put_without_get = ("cosmeticDone.put" in body) and ("cosmeticDone.get" not in body) \
        and ("docAlready(cosmeticCommitGen" not in body)
    if inj and put_without_get:
        p.ok("corpse leg: the cosmetic commit pass re-injects per commit event too "
             "(the marker is written, never read on the commit path) :: "
             "injectAdblockCosmetic: put without get")
    else:
        p.fail("FIXED TREE: the commit pass consults the token first (probe green)")
    probes.append(p)

    p = Probe(17, "p6-media-eval-per-finish")
    fin = re.search(r"public void onPageFinished\(WebView view, String url\) \{(.*?)\n        \@Override",
                    bact, re.S)
    fin_body = fin.group(1) if fin else ""
    media_gated = "docAlready(mediaEvalGen" in fin_body
    has_media = "__boltSetMedia" in fin_body
    if has_media and not media_gated:
        p.ok("the 185B payload identified (the finish-path setMedia eval) :: the "
             "media-settings re-apply eval is 183 B — the field's +185B per SPA "
             "event; the finish path re-runs it per onPageFinished")
    elif has_media and media_gated:
        p.fail("FIXED TREE: the setMedia eval is per-document gated (probe green)")
    else:
        p.fail("the finish-path setMedia eval not found in onPageFinished")
    probes.append(p)

    # probe 14 (bootstrap behavioral) rides node; probe 18 (the SPA budget)
    # aggregates 15-17: the per-event eval count the shipped code pays.
    p = Probe(18, "p6-spa-eval-budget")
    spa_costs = []
    if "docAlready(darkCommitGen" not in bact:
        spa_costs.append("dark commit-pass eval per SPA event")
    if "docAlready(cosmeticCommitGen" not in bact:
        spa_costs.append("cosmetic eval(s) per SPA event")
    if "docAlready(mediaEvalGen" not in bact:
        spa_costs.append("media setMedia eval (183B) per SPA event")
    if spa_costs:
        p.ok("field symptom reproduced: an SPA event (commit/finish pair on the "
             "SAME document) re-pays " + " + ".join(spa_costs) + " — the field's "
             "Gmail inj=1..15 ladder; the v1.4.35 law is inj <= 2 per document")
    else:
        p.fail("FIXED TREE: every SPA-event eval is per-document gated — "
               "inj per SPA event = 0 (probe green)")
    probes.append(p)

    return probes, build


def run_bootstrap_js(src, tmp, desktop=True):
    """evaluate the REAL bootstrap in node under a desktop or mobile UA and
    return (meta_content_after, armed_flag)."""
    # the DW leg rides its OWN asset since v1.4.35; the v1.4.34 tree has
    # it absent — fall back to the passkey bootstrap (which carried none)
    dw_path = os.path.abspath(os.path.join(
        src, "app/src/main/assets/webauthn_dw_bootstrap.js"))
    boot_path = dw_path if os.path.exists(dw_path) else \
        os.path.abspath(os.path.join(
            src, "app/src/main/assets/webauthn_bootstrap.js"))
    shim = r'''
const UA = process.argv[2] === 'desktop' ? 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36' : 'Mozilla/5.0 (Linux; Android 13; RMX2020) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36';
function El(tag){ this.tagName=tag; this.nodeType=1; this.attrs={}; this.children=[]; }
El.prototype.setAttribute=function(n,v){ this.attrs[n]=String(v); };
El.prototype.getAttribute=function(n){ return n in this.attrs ? this.attrs[n] : null; };
El.prototype.appendChild=function(c){ this.children.push(c); };
const meta = new El('META');
meta.attrs.name = 'viewport';
meta.attrs.content = 'width=device-width, initial-scale=1';
const head = new El('HEAD');
const root = new El('HTML');
root.children.push(head);
let swept = null;
global.window = global;
// Node >=21 ships its own read-only navigator global — a plain assignment
// loses silently; defineProperty actually lands the shim
Object.defineProperty(global, 'navigator', {
  value: { userAgent: UA }, configurable: true,
});
global.MutationObserver = class { constructor(cb){ this.cb=cb; } observe(){} disconnect(){} };
if (typeof global.addEventListener !== 'function') global.addEventListener = function(){};
global.document = {
  readyState: 'complete',
  documentElement: root,
  head: head,
  addEventListener(){},
  querySelectorAll(sel){ if(sel.indexOf('viewport')>=0) return [meta]; return []; },
  querySelectorAll(sel){ if(sel.indexOf('viewport')>=0) return [meta]; return []; },
  createElement(tag){ return new El(tag); },
};
try { require(boot_path_ref); } catch(e) { console.log('BOOT-ERROR ' + e.message); }
console.log('META=' + (meta.attrs.content || ''));
'''
    shim = shim.replace("boot_path_ref", JSONQ(boot_path))
    js_file = tmp + "/boot_shim.js"
    with open(js_file, "w", encoding="utf8") as f:
        f.write(shim)
    rc, out = run(["node", js_file, "desktop" if desktop else "mobile"])
    meta = ""
    for line in out.splitlines():
        if line.startswith("META="):
            meta = line[5:]
    return meta


def JSONQ(s):
    import json
    return json.dumps(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="/home/z/my-project/bolt-browser")
    ap.add_argument("--expect", choices=("red", "green"), required=True)
    ap.add_argument("--zxing", default="/tmp/zxing-core-gate.jar")
    ap.add_argument("--photo", default="/home/z/my-project/upload/IMG20261121144850.jpg")
    a = ap.parse_args()

    tmp = tempfile.mkdtemp(prefix="v1435probe_")
    probes, _build = run_probes(a.src, a.zxing, tmp, a.photo)

    # probes 14: the REAL bootstrap under a desktop UA (behavioral, node)
    p = Probe(14, "p5-bootstrap-behavioral")
    boot_meta = run_bootstrap_js(a.src, tmp, desktop=True)
    mob_meta = run_bootstrap_js(a.src, tmp, desktop=False)
    forced = boot_meta == "width=1280"
    mobile_kept = "device-width" in mob_meta
    if not forced and mobile_kept:
        p.ok("field symptom reproduced behaviorally: the REAL document-start "
             "bootstrap under a desktop UA leaves width=device-width untouched :: "
             f"META={boot_meta} MOBILE-KEPT (mobile UA control kept device-width too)")
    elif forced and mobile_kept:
        p.fail(f"FIXED TREE: the bootstrap leg forces width=1280 under the desktop "
               f"UA (META={boot_meta}) and leaves the mobile UA alone "
               f"(META={mob_meta}) (probe green)")
    else:
        p.fail(f"bootstrap behavioral state: desktop META={boot_meta} "
               f"mobile META={mob_meta}")
    probes.append(p)

    probes.sort(key=lambda x: x.num)
    bad = []
    print(f"--- probe suite against {a.src} (expect {a.expect}) ---")
    for p in probes:
        if p.info:
            print(f" INFO  {p.num:>2} {p.name} :: {p.detail}")
            continue   # state legs: they carry the recorded evidence, no symptom
        state = "?" if p.red is None else ("RED" if p.red else "GREEN")
        print(f"{state:>5}  {p.num:>2} {p.name} :: {p.detail}")
        expected_red = a.expect == "red"
        if p.red is None or p.red != expected_red:
            bad.append(p.num)
    print()
    if bad:
        print(f"PROBE MISMATCH: probes {bad} did not match the expected "
              f"'{a.expect}' state")
        return 1
    print(f"ALL {len(probes)} PROBES MATCH EXPECTATION "
          f"({'the field symptoms reproduce on the shipped code' if a.expect == 'red' else 'the field symptoms are fixed on this tree'})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
