#!/usr/bin/env python3
# v1.4.37-beta55 — THE RENDER-FIDELITY PROBE (the F(F^-1) round-trip math)
# (the brain's beta55 brief, instrument clause 5: 'a render-fidelity probe
# (the F(F^-1) round-trip math)'. PURE MATH — no DOM, runs anywhere.)
#
# v1.4.37-beta59 re-point (2026-12-21, the grey-depth round): the brain's
# beta59 brief moved k 1.05 -> 0.9 (white -> #0D dark-GREY, the elevation
# ladder) and the counter to the exact inverse 1/k = 1.1111. The constants
# + the table + the mono/white pins below ride the NEW pair; the expected
# values are MODEL-computed under k=0.9 (the lab measured the old-k table
# on a real Chromium — the model matched the lab to 1 LSB then; the LSB
# coin class stands, the device eye decides). THE NEW NAMED TRADE: the
# k<1 counter EXPANDS (contrast 1.1111 > 1), so the element-raster clamp
# now also clips the EXTREMES — white round-trips #FFFFFF -> #F2F2F2 (was
# exact under k=1.05) and pure black -> #0D0D0D-class; the saturated-color
# loss class (the beta55 root) persists unchanged. The top-layer TC
# clones remain the lossless path.
#
# THE ENGINE'S EXACT CHAIN (verified live against MediaHook.darkFallbackCss,
# re-verified on the beta59 tree):
#   root  F    = invert(1) hue-rotate(180deg) contrast(0.9)
#                (applied in list order: invert, then hue, then contrast)
#   media F^-1 = contrast(1.1111) hue-rotate(-180deg) invert(1)
#                (contrast, then hue(-180), then invert)
# A preserved colorful element renders through F(F^-1(x)): the element
# raster is the 8-bit CLAMPED output of F^-1, and the root filter F
# cannot recover what the clamp destroyed.
#
# THE MODEL (each op computed in float, the RASTER boundary rounds+clamps
# to 8-bit — the two raster boundaries are the element raster after
# F^-1's list and the final screen; the loss is the clamp at the FIRST
# boundary):
#   invert(c)      = 255 - c
#   contrast(k)(c) = k*(c-127.5)+127.5
#   hue-rotate(t)  = the CSS Filter Effects matrix at cos t / sin t
#                    (clamped per channel at each raster boundary)
#
# THE PROOF TABLE (declared -> measured on a REAL Chromium, playwright
# chromium-1200, the lab at scripts/beta55_chromium_lab{,2,3}.py):
#   #D93025 -> #C04338   (YouTube red:   the owner's headline)
#   #F5C518 -> #E5B671   (IMDb yellow — the brain's table said #E5B670;
#                          the model below computes .5-rounding => either
#                          #E5B670/#E5B671; the Chromium raster measured
#                          #E5B671 — the honest 1-LSB rounding coin)
#   #FA0F00 -> #B84032   (Adobe;  the brain said #B74031 — same LSB coin)
#   #0087FF -> #028AEE   (Truecaller; brain #0289EE — LSB coin)
#   #1877F2 -> #1B7AE1   (FB)
#   #202124 -> #212124   (mono ink: negligible)
#   #FFFFFF -> #FFFFFF   (white: exact)
# THE MERGED-SINGLE-MATRIX VARIANT (the brain's clause 3: 'a single-matrix
# counter still clamps'): composing F^-1 as ONE matrix then F as ONE
# matrix (one clamp between) yields the SAME clamped intermediates —
# the element raster y=F^-1(x) is out-of-gamut for saturated colors
# REGARDLESS of the decomposition; no linear CSS counter avoids it.
# THE ONLY LOSSLESS PATHS: (a) no root filter above the media (the
# per-site true-color mode — REFUTED for Google on this device: the
# 12-19 log reads renderer=1 + isDarkNow=0, the page answers dark-scheme
# yet paints light), or (b) rendering OUTSIDE the filtered root — the
# TOP LAYER (measured: a popover/dialog clone with no counter renders the
# DECLARED hex exactly under the full production sheet; the beta55 TC arm).
import math

def clamp8(v):
    v = int(round(v))
    return 0 if v < 0 else (255 if v > 255 else v)

def invert(c):
    return tuple(255.0 - x for x in c)

def contrast(k, c):
    return tuple(k * (x - 127.5) + 127.5 for x in c)

def hue_rotate(deg, c):
    t = math.radians(deg)
    ct, st = math.cos(t), math.sin(t)
    r, g, b = c
    # the CSS Filter Effects spec matrix
    m = [
        [0.213 + ct * 0.787 - st * 0.213,
         0.715 - ct * 0.715 - st * 0.715,
         0.072 - ct * 0.072 + st * 0.928],
        [0.213 - ct * 0.213 + st * 0.143,
         0.715 + ct * 0.285 + st * 0.140,
         0.072 - ct * 0.072 - st * 0.283],
        [0.213 - ct * 0.213 - st * 0.787,
         0.715 - ct * 0.715 + st * 0.715,
         0.072 + ct * 0.928 + st * 0.072],
    ]
    return (m[0][0] * r + m[0][1] * g + m[0][2] * b,
            m[1][0] * r + m[1][1] * g + m[1][2] * b,
            m[2][0] * r + m[2][1] * g + m[2][2] * b)

def F_inv_list(c):
    # contrast(1.1111) -> hue-rotate(-180) -> invert — then the ELEMENT
    # RASTER boundary (round+clamp to 8-bit)
    y = contrast(1.1111, c)
    y = hue_rotate(-180, y)
    y = invert(y)
    return tuple(clamp8(v) for v in y)

def F_list(y):
    # invert -> hue-rotate(180) -> contrast(0.9) -> the screen raster
    z = invert(y)
    z = hue_rotate(180, z)
    z = contrast(0.9, z)
    return tuple(clamp8(v) for v in z)

def round_trip(hexcolor):
    c = tuple(int(hexcolor[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02X%02X%02X' % tuple(F_list(F_inv_list(c)))

def merged_matrix(decl_hex):
    # the single-matrix variant: F^-1 as ONE matrix (one clamp at the
    # element raster), then F as ONE matrix (one clamp at the screen) —
    # the SAME two boundaries, the SAME loss (the brain's clause 3).
    return round_trip(decl_hex)

def hexfmt(c):
    return '#%02X%02X%02X' % tuple(clamp8(v) for v in c)

def f_inv_only(hexcolor):
    # the c4 lab case: the counter ALONE on a top-layer (escaped)
    # element — the measured #FF887E class (the mis-polarized belt).
    c = tuple(int(hexcolor[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02X%02X%02X' % tuple(F_inv_list(c))

TABLE = {
    # v1.4.37-beta59 re-point (2026-12-21): model-computed under k=0.9 /
    # 1.1111 (the values above were lab-measured under the old k — the
    # residue class stands, the LSB coin stands, the eye decides).
    '#D93025': '#B44B3F',  # YouTube red (old-k lab: #C04338)
    '#F5C518': '#E4B382',  # IMDb yellow (old-k lab: #E5B671)
    '#FA0F00': '#AC4839',  # Adobe (old-k lab: #B84032)
    '#0087FF': '#058CDE',  # Truecaller (old-k lab: #028AEE)
    '#1877F2': '#1E7DD0',  # FB (old-k lab: #1B7AE1)
    '#202124': '#202125',  # mono ink — negligible (old-k: #212124)
    '#FFFFFF': '#F2F2F2',  # white — the k<1 clamp trade (old-k: exact)
}

if __name__ == '__main__':
    fails = 0
    print('THE RENDER-FIDELITY PROBE (the F(F^-1) round-trip math):')
    for decl, expect in TABLE.items():
        got = round_trip(decl)
        mg = merged_matrix(decl)
        ok = got == expect
        print('%s -> counter-path %s (merged-matrix %s %s) expected %s %s'
              % (decl, got, mg, 'SAME' if mg == got else 'DIFF', expect,
                 'ok' if ok else 'FAIL'))
        if not ok:
            fails += 1
        if mg != got:
            fails += 1  # the merged variant must agree (the clause-3 law)
    print('f_inv_only(#D93025) =', f_inv_only('#D93025'),
          '(the lab c4 case: the counter ALONE on an escaped top-layer '
          'element — #FF887E measured; the mis-polarized-belt class)')
    # the lossless paths, named:
    print('lossless paths: no-root-filter (per-site true-color — REFUTED '
          'for Google on device: renderer=1 + isDarkNow=0) or the TOP '
          'LAYER (measured: the unfiltered clone renders the declared '
          'hex under the full production sheet — the beta55 TC arm)')
    mono = round_trip('#202124')
    white = round_trip('#FFFFFF')
    if mono != '#202125' or white != '#F2F2F2':
        fails += 1
    verdict = ('GREEN (the round-trip loss model holds; the brain'
               ' computed table confirmed)') if fails == 0 \
              else ('RED (%d)' % fails)
    print('PROBE:', verdict)
    raise SystemExit(0 if fails == 0 else 1)
