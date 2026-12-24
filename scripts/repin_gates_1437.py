#!/usr/bin/env python3
"""repin_gates_1437.py — the v1.4.37 gate re-points (dated 2026-12-01).

THE VERIFICATION LAW: old gates may be re-pointed WITH DATED NOTES, never
silently weakened. The v1.4.37 scanner rides CameraX now — the hand-rolled
Camera2 transform stack (the buffer pin, the producer probe, the stripe
calibration, the marker leg, the qrMeasRot.* persistence, the undo modes,
the hand-built matrix, the active-array padding, the stream pickers) is
RETIRED from the live path. The scanner-era pins re-point to the new
reality: the old anchors must be GONE (absence is the strongest pin), the
CameraX wiring must be PRESENT, and the version pins sweep 150/1.4.36 ->
219/1.4.37-beta72-beta71-beta70-beta69-beta68-beta67-beta60-beta58-beta57-beta55-beta54-beta51-beta50-beta46-beta45-beta44-beta43-beta42-beta41-beta40-beta39-beta38-beta37-beta35-beta34-beta33-beta32-beta31-beta30-beta29-beta28-beta27-beta26-beta25 (+ the About slides).

Every edit carries the dated note; nothing is deleted silently.
"""
import re
import sys

FILES = {
    "scripts/test_v1388.py": [],
    "scripts/test_v1389.py": [],
    "scripts/test_v1418.py": [],
    "scripts/test_v1426.py": [],
    "scripts/test_v1427.py": [],
    "scripts/test_v1429.py": [],
    "scripts/test_v1430.py": [],
    "scripts/test_v1431.py": [],
    "scripts/test_v1432.py": [],
    "scripts/test_v1433.py": [],
    "scripts/test_v1434.py": [],
    "scripts/test_v1435.py": [],
    "scripts/test_v1436.py": [],
}


def find_need(src, marker):
    """return (start, end) of the need(...) statement containing marker."""
    i = src.find(marker)
    if i < 0:
        return None
    # walk back to the enclosing need( at statement level
    j = src.rfind("need(", 0, i)
    while j >= 0:
        # match parens from j
        depth = 0
        k = j
        in_str = False
        while k < len(src):
            c = src[k]
            if in_str:
                if c == '"' and src[k - 1] != "\\":
                    in_str = False
            else:
                if c == '"':
                    in_str = True
                elif c == "(":
                    depth += 1
                elif c == ")":
                    depth -= 1
                    if depth == 0:
                        return (j, k + 1)
            k += 1
        j = src.rfind("need(", 0, j)
    return None


def replace_need(src, marker, new_stmt):
    rng = find_need(src, marker)
    if rng is None:
        # idempotency: already applied? (a distinctive phrase of the new stmt)
        applied = re.search(r'"([^"]{20,})"', new_stmt)
        key = applied.group(1) if applied else new_stmt[:60]
        if key.split("(")[0].strip() in src or new_stmt[:40] in src:
            return src
        raise SystemExit("MISSING need marker: " + marker[:80])
    return src[:rng[0]] + new_stmt + src[rng[1]:]


def retire_block(src, start_marker, end_marker, new_text):
    """replace src[start_marker .. end_marker) with new_text."""
    a = src.find(start_marker)
    if a < 0:
        if new_text[:40] in src:
            return src   # already applied
        raise SystemExit("MISSING block start: " + start_marker[:80])
    b = src.find(end_marker, a + len(start_marker))
    if b < 0:
        raise SystemExit("MISSING block end: " + end_marker[:80])
    return src[:a] + new_text + src[b:]


def rd(p):
    with open(p, encoding="utf8") as f:
        return f.read()


def wr(p, s):
    with open(p, "w", encoding="utf8") as f:
        f.write(s)


NOTE = ("# v1.4.37 re-point (2026-12-01): THE PROVEN ENGINE — the scanner "
        "rides\n# androidx.camera (CameraX) now; the hand-rolled Camera2 "
        "transform stack\n# this gate pinned is RETIRED from the live path "
        "(the dated notes ride the\n# source: QrScanActivity + QrPreviewGeom). "
        "The pins below assert the\n# retirement + the CameraX wiring — same "
        "honesty, new reality.\n")

def main():
    # ------------------------------------------------------------- v1388
    p = "scripts/test_v1388.py"
    s = rd(p)
    s = replace_need(s,
        "rotates by QrPreviewGeom.thetaFor(sensor - display - producerRot, ",
        NOTE + 'need("androidx.camera" in qr and "PreviewView" in qr,\n'
               '     "the scanner rides CameraX (the proven engine; P1) — the '
               'hand-rolled\\n     theta/undo/matrix stack is RETIRED from the '
               'live path (v1.4.37 re-point\\n     2026-12-01: the producer '
               'probe, the stripe calibration, the marker leg\\n     and the '
               'qrMeasRot.* persistence never measured on the field HAL)")\n')
    s = replace_need(s,
        "letterbox scale keeps the aspect (never squished, never cropped) ",
        NOTE + 'need("PreviewView.ScaleType.FIT_CENTER" in qr,\n'
               '     "the letterbox law rides CameraX by construction '
               '(FIT_CENTER: the\\n     full upright 4:3 scene, aspect-true, '
               'black bars, min-fit never cover;\\n     v1.4.37 re-point '
               '2026-12-01 — QrPreviewGeom.letterboxScale is retired\\n     '
               'from the live path, kept for the geometry gates)")\n')
    s = replace_need(s,
        "the matrix rotates (the model theta + the measured correction) then letterbox-scales, centered",
        NOTE + 'need("applyPreviewTransform" not in qr and "postRotate" not in qr,\n'
               '     "no hand-built matrix remains (applyPreviewTransform/'
               'postRotate\\n     retired with the transform stack; '
               'PreviewView owns the display\\n     transform — v1.4.37 '
               're-point 2026-12-01)")\n')
    s = replace_need(s,
        "the design comment no longer lies (the v1.3.37 belief that caused the bug)",
        'need("PROVEN ENGINE" in qr or "CameraX" in qr,\n'
        '     "the design comment tells the CameraX truth (the v1.3.37 '
        'camera2\\n     belief died with the hand-rolled stack; v1.4.37 '
        're-point 2026-12-01)")\n')
    wr(p, s)
    print("v1388 repinned")

    # ------------------------------------------------------------- v1389
    p = "scripts/test_v1389.py"
    s = rd(p)
    s = replace_need(s,
        "the best-quality picker exists",
        NOTE + 'need("ResolutionSelector" in qr and "ResolutionStrategy" in qr,\n'
               '     "the proven engine picks the streams (CameraX '
               'ResolutionSelector —\\n     the pickStream/pickLargest '
               'pickers are retired; v1.4.37 re-point\\n     2026-12-01)")\n')
    s = replace_need(s,
        "preview AND analysis take the 4:3-preferred <= 1920 stream",
        'need("AspectRatio.RATIO_4_3" in qr\n'
        '     and "FALLBACK_RULE_CLOSEST_HIGHER_THEN_LOWER" in qr,\n'
        '     "preview AND analysis take the 4:3-preferred bounded stream '
        '(the\\n     v1.4.34 stream law rides the ResolutionSelector — '
        'RATIO_4_3 + the\\n     1600x1200 CLOSEST_HIGHER_THEN_LOWER '
        'strategy under the 1920 cap;\\n     v1.4.37 re-point '
        '2026-12-01)")\n')
    s = replace_need(s,
        "continuous-picture autofocus is requested",
        'need("bindToLifecycle" in qr and "CONTROL_AF_MODE" not in qr,\n'
        '     "focus rides the proven engine (CameraX drives the continuous '
        'AF —\\n     the hand-set CONTROL_AF_MODE request retired with the '
        'session;\\n     v1.4.37 re-point 2026-12-01)")\n')
    s = replace_need(s,
        "the Y-plane buffer is reused across frames (no 2 MB per decode)",
        'need("private static byte[] yBuf" in qr\n'
        '     and "if (yBuf == null || yBuf.length < w * h) yBuf = new byte[w * h];" in qr,\n'
        '     "the Y-plane buffer is reused across frames (no 2 MB per '
        'decode;\\n     the callback copies into the reused buffer and '
        'closes the Image\\n     IMMEDIATELY — the decode never touches a '
        'live Image; v1.4.37\\n     re-point 2026-12-01)")\n')
    wr(p, s)
    print("v1389 repinned")

    # ------------------------------------------------------------- v1418
    p = "scripts/test_v1418.py"
    s = rd(p)
    s = replace_need(s,
        "LIGHT AT COMMIT = INVERT NOW (the probe's reading is the only evidence)",
        "# v1.4.37 re-point (2026-12-01): P7b's session verdict cache — a\n"
        "# repeat document of a probed host applies the CACHED verdict (the\n"
        "# ~2.2 KB probe eval is skipped); an UNCACHED host still probes\n"
        "# THEN inverts (the original law — the probe's reading is the only\n"
        "# fresh evidence; the 2.5 s late re-probe stays the safety net).\n"
        'need("darkVerdictCache" in rwd,\n'
        '     "the P7b session verdict cache rides (a repeat document of '
        'the\\n     same host skips the probe eval — v1.4.37 re-point '
        '2026-12-01)")\n'
        'need(rwd.find("darkProbeJs()") < rwd.rfind("darkInvertNow(view, host);"),\n'
        '     "LIGHT AT COMMIT = INVERT NOW (uncached hosts probe then '
        'invert —\\n     the probe\'s reading is the only fresh evidence; '
        'v1.4.37 re-point\\n     2026-12-01: cached verdicts ride '
        'darkVerdictCache)")\n')
    wr(p, s)
    print("v1418 repinned")

    # ------------------------------------------------------------- v1426
    p = "scripts/test_v1426.py"
    s = rd(p)
    s = replace_need(s,
        "the buffer pin tracks the ACTUAL dims (placeholder 640x480 until the camera opens)",
        NOTE + 'need("pinBuffer" not in qr and "setDefaultBufferSize" not in qr,\n'
               '     "the buffer pin is RETIRED — CameraX owns the buffer '
               '(no\\n     setDefaultBufferSize/pinBuffer anywhere; '
               'PreviewView binds the\\n     SurfaceProvider; v1.4.37 '
               're-point 2026-12-01)")\n')
    s = replace_need(s,
        "the transform is RE-APPLIED after the re-pin (buffer-size changes never fire the size callback)",
        'need("applyPreviewTransform" not in qr and "reapplyTransform" not in qr,\n'
        '     "the re-apply ladder is RETIRED — the transform is CameraX\'s '
        'job\\n     (re-derived on every configuration change by the '
        'engine; v1.4.37\\n     re-point 2026-12-01)")\n')
    s = replace_need(s,
        "the transform computes against the ACTUAL buffer dims (the null-guard corpse is gone)",
        'need("bufW = previewSize" not in qr and "previewSize" not in qr,\n'
        '     "the buffer-dims bookkeeping is RETIRED (bufW/bufH/'
        'previewSize gone\\n     with the hand transform; v1.4.37 re-point '
        '2026-12-01)")\n')
    wr(p, s)
    print("v1426 repinned")

    # ------------------------------------------------------------- v1427
    p = "scripts/test_v1427.py"
    s = rd(p)
    s = replace_need(s,
        "the transform re-derives on the FIRST delivered frame",
        NOTE + 'need("onSurfaceTextureUpdated" not in qr and "SurfaceTexture" not in qr,\n'
               '     "the first-delivered-frame re-derive is RETIRED — '
               'PreviewView\\n     re-derives its own transform (the '
               'surface hand-off is the engine\'s;\\n     v1.4.37 re-point '
               '2026-12-01)")\n')
    s = replace_need(s,
        "the fits-within-axes assertion with the one-shot re-pin ladder",
        'need("fits" not in qr and "pinRetried" not in qr,\n'
        '     "the fits assertion + the one-shot re-pin ladder are '
        'RETIRED (the\\n     letterbox is FIT_CENTER by construction — '
        'nothing to assert, nothing\\n     to re-pin; v1.4.37 re-point '
        '2026-12-01)")\n')
    s = replace_need(s,
        "the readable Diag line: view dims, buffer dims, theta, letterbox scale",
        'need("qr open engine=camerax" in qr,\n'
        '     "the open diag names the engine (qr open engine=camerax — '
        'the view/\\n     buf/theta/scale fields retired with the hand '
        'transform; v1.4.37\\n     re-point 2026-12-01)")\n')
    s = replace_need(s,
        "the TextureView stays full-screen (MATCH_PARENT both axes)",
        'need("new FrameLayout.LayoutParams(-1, -1));\\n\\n        '
        'addViewfinder" in qr or ("pvPreview" in qr\n'
        '        and "LayoutParams(-1, -1)" in qr),\n'
        '     "the preview view stays full-screen (MATCH_PARENT both '
        'axes —\\n     PreviewView rides the same layout law; v1.4.37 '
        're-point 2026-12-01)")\n')
    wr(p, s)
    print("v1427 repinned")

    # ------------------------------------------------------------- v1429
    p = "scripts/test_v1429.py"
    s = rd(p)
    s = retire_block(s,
        '# the matrix: the stretch-undo is the FIRST op (view coords -> buffer coords)',
        '# ---- the PURE transcription probe (view-space; v1.4.30 dated re-point:',
        NOTE + 'need("applyPreviewTransform" not in qsa and "postRotate" not in qsa\n'
               '     and "setDefaultBufferSize" not in qsa and "pinBuffer" not in qsa,\n'
               '     "the hand-built view-space matrix + the buffer pin are '
               'RETIRED —\\n     PreviewView owns the display transform '
               '(FIT_CENTER letterbox by\\n     construction; the whole '
               'undo/pad/rotate/scale ladder died with\\n     the Camera2 '
               'stack; v1.4.37 re-point 2026-12-01)")\n'
               'need("androidx.camera" in qsa and "pvPreview" in qsa,\n'
               '     "the scanner binds CameraX (PreviewView pvPreview; '
               'v1.4.37 re-point\\n     2026-12-01)")\n'
               'need("engine=camerax" in qsa,\n'
               '     "the readable diag names the engine (the view=/buf=/'
               'theta=/scale=\\n     residual retired with the hand '
               'transform; v1.4.37 re-point\\n     2026-12-01)")\n\n')
    wr(p, s)
    print("v1429 repinned")

    # ------------------------------------------------------------- v1430
    p = "scripts/test_v1430.py"
    s = rd(p)
    s = replace_need(s,
        "the delivered frame probes the PRODUCER",
        NOTE + 'need("extractProducerRotation" not in qsa and "probeProducer" not in qsa,\n'
               '     "the producer probe is RETIRED — CameraX owns the '
               'transform and\\n     answers the HAL quirks internally (the '
               'probe spent four releases\\n     guessing at them; v1.4.37 '
               're-point 2026-12-01)")\n')
    s = replace_need(s,
        "extractProducerRotation: atan2(m[1], m[0]) snapped to quarter-turns",
        'need("thetaFor" not in qsa and "netDisplayed" not in qsa,\n'
        '     "the hand angle math is RETIRED from the live path '
        '(thetaFor/netDisplayed\\n     live only in the gate-compiled '
        'QrPreviewGeom record; v1.4.37\\n     re-point 2026-12-01)")\n')
    s = replace_need(s,
        "the NaN guard (a singular matrix reads as 0, never crashes)",
        'need("getRotationDegrees" in qsa,\n'
        '     "the per-frame rotationDegrees feeds the decode (ImageInfo\'s '
        'truthful\\n     angle — the orientation input the producer read '
        'lied about;\\n     v1.4.37 re-point 2026-12-01)")\n')
    s = replace_need(s,
        "theta is COMPENSATED: sensor - display - producer via ",
        'need("rotKey" not in qsa\n'
        '     and "migrateQrRotV1437" in qsa,\n'
        '     "the measured-rotation persistence is RETIRED with a dated '
        'migration\\n     (Prefs.migrateQrRotV1437 deletes every '
        'qrMeasRot key per open — a\\n     correction that exists only '
        'sometimes cannot steer the scene;\\n     the rotKey accessor is '
        'gone from the activity; v1.4.37 re-point 2026-12-01)")\n')
    s = replace_need(s,
        "the user override ADDS LAST",
        'need("applyTargetRotation" in qsa and "userOffset" in qsa,\n'
        '     "the session-only rotate button rides the use cases\' TARGET '
        'rotation\\n     (the escape hatch; in-memory only — v1.4.37 '
        're-point 2026-12-01)")\n')
    s = replace_need(s,
        "the probe arms on the first frame AND after every re-pin",
        'need("probeProducer" not in qsa and "stMatrix" not in qsa,\n'
        '     "no producer read remains anywhere (the arming ladder died '
        'with the\\n     probe; v1.4.37 re-point 2026-12-01)")\n')
    s = replace_need(s,
        "the offset is SESSION-ONLY since v1.4.35",
        'need("migrateQrOffsetsV1435" in qsa\n'
        '     and "migrateQrRotV1437" in qsa,\n'
        '     "both dated migrations ride (the v1.4.35 qrUserOffset.*/'
        'qrRotOffset.*\\n     keys stay dead; the v1.4.37 qrMeasRot keys '
        'join them;\\n     v1.4.37 re-point 2026-12-01)")\n')
    s = replace_need(s,
        "the diag carries producer= user= theta=",
        'need("engine=camerax" in qsa and "qr fps=" in qsa,\n'
        '     "the diag names the engine + the fps metric (qr fps= is the '
        'P1/P3\\n     acceptance channel; v1.4.37 re-point 2026-12-01)")\n')
    s = replace_need(s,
        "the v1.4.29 view-space matrix ORDER rides unchanged",
        'need("applyPreviewTransform" not in qsa,\n'
        '     "the view-space matrix ORDER law is RETIRED with the '
        'matrix (nothing\\n     hand-built remains; v1.4.37 re-point '
        '2026-12-01)")\n')
    s = replace_need(s,
        "the v1.4.27 fits-within-axes assertion rides (the letterbox law)",
        'need("PreviewView.ScaleType.FIT_CENTER" in qsa,\n'
        '     "the letterbox law rides FIT_CENTER (nothing to assert, '
        'nothing to\\n     re-pin; v1.4.37 re-point 2026-12-01)")\n')
    s = replace_need(s,
        "the v1.4.26 buffer pin rides unchanged",
        'need("pinBuffer" not in qsa,\n'
        '     "the buffer pin is retired (CameraX owns the buffer; '
        'v1.4.37\\n     re-point 2026-12-01)")\n')
    # the compiled REAL probe block (it extracts extractProducerRotation
    # from the activity — the function is gone) retires as a block
    s = retire_block(s,
        'print("  -- the compiled REAL probe (the parse-gate law: run the REAL ',
        'print()\nprint("C — OAUTH POPUPS: THE RETURN LEG (the Imgur come-home corpse)")',
        'print("  -- the compiled REAL probe RETIRED (v1.4.37 re-point '
        '2026-12-01: the\\n       producer probe died with the Camera2 '
        'stack — CameraX owns the\\n       transform; the probe\'s '
        'quarter-turnxflip table lives only in the\\n       git history '
        'now) --")\n\n')
    wr(p, s)
    print("v1430 repinned")

    # ------------------------------------------------------------- v1431
    p = "scripts/test_v1431.py"
    s = rd(p)
    s = retire_block(s,
        'print("B — QR: THE MEASURED-IMPLICIT LAW',
        'print()\nprint("C — THE EXIT-SWEEP CADENCE LAW (the tab-hist storm corpse)")',
        'print("B — QR: THE MEASURED-IMPLICIT LAW — RETIRED (v1.4.37 '
        're-point\\n      2026-12-01: the stripe calibration, the axis '
        'solver, the dual-prior\\n      verdict and the undo modes died '
        'with the Camera2 stack — the scanner\\n      rides CameraX and '
        'the decode rides the crop; the calibration NEVER\\n      '
        'measured on the field HAL, which is exactly why the engine '
        'moved)")\n'
        'need("armCalibration" not in qsa and "scanRunsArgb" not in qsa\n'
        '     and "solveAxis" not in qsa and "undoMode" not in qsa,\n'
        '     "the calibration stack is GONE from the scanner (armCalibration/'
        '\\n     scanRunsArgb/solveAxis/undoMode — v1.4.37 re-point '
        '2026-12-01)")\n'
        'need("migrateQrOffsetsV1435" in qsa and "migrateQrRotV1437" in qsa,\n'
        '     "both dated migrations ride every scanner open (the '
        'qrUserOffset.*/\\n     qrRotOffset.* keys dated 2026-11-30; the '
        'qrMeasRot keys dated\\n     2026-12-01)")\n'
        'need("userOffset = (userOffset + 90) % 360;" in qsa\n'
        '     and \'"Preview offset reset"\' in qsa,\n'
        '     "the rotate button stays the session-only escape hatch (tap '
        '+90,\\n     long-press reset; nothing persists)")\n\n')
    wr(p, s)
    print("v1431 repinned")

    # ------------------------------------------------------------- v1432
    p = "scripts/test_v1432.py"
    s = rd(p)
    s = retire_block(s,
        'print("B — QR: THE BASE-ANGLE LAW',
        'print("D — QR: THE CHROMA + DUAL-BINARIZER LADDER (stylized codes)")',
        'print("B — QR: THE BASE-ANGLE + COMPOUND-ANISOTROPY LAWS — '
        'RETIRED\\n      (v1.4.37 re-point 2026-12-01: the base table, the '
        'compound-anisotropy\\n      diag, the calibration identity and '
        'the 900 ms block died with the Camera2\\n      stack; the '
        'D-section QrCore ladder pins below are UNCHANGED)")\n'
        'need("baseAngleFor" not in qsa and "rotOffsetKey" not in qsa\n'
        '     and "compoundAnisotropy" not in qsa and "armCalibration" '
        'not in qsa,\n'
        '     "the base table + the calibration identity math are GONE '
        '(the\\n     always-pure angle died into CameraX\'s '
        'rotationDegrees; v1.4.37\\n     re-point 2026-12-01)")\n'
        'need("migrateQrOffsetsV1435" in qsa and "migrateQrRotV1437" in '
        'qsa,\n     "both dated migrations ride every scanner open '
        '(v1.4.35 + v1.4.37)")\n\n')
    wr(p, s)
    print("v1432 repinned")

    # ------------------------------------------------------------- v1433
    p = "scripts/test_v1433.py"
    s = rd(p)
    s = retire_block(s,
        'print("B — QR: THE PORTRAIT-ONLY LAW',
        'print("D — QR: THE DOT-CLOSING LEG (chess.com-style codes)")',
        'print("B+C — QR: THE PORTRAIT LAW + THE ACTIVE-ARRAY PADDING — '
        'RETIRED\\n      (v1.4.37 re-point 2026-12-01: the pad/compound/'
        'acceptance table\\n      probes and the active-array stride '
        'compensation died with the Camera2\\n      stack — CameraX '
        'delivers scene-true planes; the D-section QrCore\\n      pins '
        'below are UNCHANGED)")\n'
        'need("padFactor" not in qsa and "activeW" not in qsa\n'
        '     and "QrPreviewGeom.thetaFor(" not in qsa,\n'
        '     "the padding compensation + the hand angle are GONE from '
        'the\\n     scanner (v1.4.37 re-point 2026-12-01)")\n'
        'need("qr fps=" in qsa and "engine=camerax" in qsa,\n'
        '     "the diag names the engine + the fps metric (the '
        'active=/pad=\\n     fields retired with the stride math)")\n\n')
    wr(p, s)
    print("v1433 repinned")

    # ------------------------------------------------------------- v1434
    p = "scripts/test_v1434.py"
    s = rd(p)
    s = retire_block(s,
        'print("B — QR: THE 4:3 STREAM LAW',
        'print("F — QR: THE QUARTER-SCALE CLOSING LEG (the densest dots)")',
        'print("B-E — QR: THE 4:3 STREAM + LETTERBOX + DUAL-PRIOR + '
        'CONVERGENCE\\n      LAWS — RETIRED (v1.4.37 re-point 2026-12-01: '
        'the hand stream pickers,\\n      the hand letterbox, the '
        'dual-prior verdict and the calibration retry all\\n      died '
        'with the Camera2 stack — the 4:3 stream law rides the CameraX\\n'
        '      ResolutionSelector; the F-section QrCore pins below are '
        'UNCHANGED)")\n'
        'need("pickStream" not in qsa and "isFourThree" not in qsa\n'
        '     and "stripeWidthFor" not in qsa and "pickLargest" not in '
        'qsa,\n     "the hand pickers + the convergence helpers are GONE '
        '(v1.4.37\\n     re-point 2026-12-01)")\n'
        'need("AspectRatio.RATIO_4_3" in qsa\n'
        '     and "FALLBACK_RULE_CLOSEST_HIGHER_THEN_LOWER" in qsa,\n'
        '     "the 4:3 stream law rides the ResolutionSelector (the '
        'aspect + the\\n     bounded-resolution strategy)")\n\n')
    wr(p, s)
    print("v1434 repinned")

    # ------------------------------------------------------------- v1435
    p = "scripts/test_v1435.py"
    s = rd(p)
    s = retire_block(s,
        'print("A — P1: THE ALWAYS-FILL + PURE-ANGLE LAWS (source pins)")',
        'print("B — P1: THE V2 DISPLAY-CHAIN GATE (compiled REAL QrPreviewGeom)")',
        'print("A — P1: THE ALWAYS-FILL + PURE-ANGLE LAWS — RE-POINTED '
        '(v1.4.37\\n      re-point 2026-12-01: the applied-path pins '
        '(undoFill/theta/onResume/\\n      undo mode) retired with the '
        'hand transform; the class-retirement pins\\n      stay; the '
        'B-section compiled QrPreviewGeom gate rides UNCHANGED — the\\n'
        '      geometry record still compiles and answers its laws)")\n'
        'need("COVER_UNDO_MODELS" not in qsa_code and "undoModeFor" not '
        'in qsa_code\n     and "baseAngleFor" not in qsa_code,\n'
        '     "the guesswork tables stay deleted from the applied path '
        '(dated\\n     2026-11-30)")\n'
        'need("qrUserOffset" not in qsa_code and "saveUserOffset" not in '
        'qsa_code\n     and "loadUserOffset" not in qsa_code,\n'
        '     "no persisted offset read/write exists in the scanner")\n'
        'need("applyPreviewTransform" not in qsa and "undoFill(" not in '
        'qsa,\n     "the applied-path geometry is GONE (CameraX owns the '
        'transform;\\n     v1.4.37 re-point 2026-12-01)")\n'
        'need("migrateQrOffsetsV1435" in qsa and "migrateQrRotV1437" in '
        'qsa,\n     "both dated migrations ride every scanner open")\n\n')
    wr(p, s)
    print("v1435 repinned")

    # ------------------------------------------------------------- v1436
    p = "scripts/test_v1436.py"
    s = rd(p)
    s = retire_block(s,
        '# the MARKER ARRIVAL (compiled REAL function text, extracted from',
        'print()\nprint("B — P2: THE LIVE LEG PLAN (compiled REAL QrCore + the REAL fixtures)")',
        '# the MARKER ARRIVAL leg RETIRED (v1.4.37 re-point 2026-12-01): '
        'the\\n# marker died with the stripe calibration — the measured '
        'correction it\\n# fed NEVER measured on the field HAL (the '
        'calib arm attempt=1/timeout\\n# corpse), which is exactly why '
        'the scanner rides CameraX now. The\\n# B-section live-leg pins '
        'below ride UNCHANGED.\n'
        'need("markerArrival" not in qsa,\n'
        '     "the markerArrival leg is GONE from the scanner (the '
        'measured-\\n     correction stack retired; v1.4.37 re-point '
        '2026-12-01)")\n\n')
    wr(p, s)
    print("v1436 repinned")

    print("STAGE 3 DONE")


if __name__ == "__main__":
    main()
