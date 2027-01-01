#!/usr/bin/env python3
# beta58_edits.py — THE EXACT-ANCHOR EDIT SCRIPT (the anti-recycle
# evidence): THE APPLIED-DARK-THEME CONSULT (the brain's beta58 brief,
# MAINTAINER 966a39f). ONE code edit in MediaHook.darkIsNowJs: the
# capability family (computed color-scheme:dark + the six html theme
# attrs + the bare dark attr + the html dark class) MOVES from AFTER
# the viewport light-veto to BEFORE it — between the dw-win and the
# veto. An applied dark theme outranks a light CONTENT island (the
# chess.com board); the blocks move WHOLE (one attrs list; the old
# post-veto copies retired); the meta theme-color stays AFTER the veto
# (the anonymous-github class is meta-only). The door, the preseed and
# the TC arm are byte-untouched. Plus the DATED RE-POINTS the fix
# legitimately flips: dark_verdict_probe_beta56/57 Part A case
# 'veto-before-family guard' ('0'->'1' — it IS the chess.com shape),
# test_v1466 + test_v1476's family-order pins, test_v1477's Part A
# label. Idempotent: every anchor verified before splicing; a second
# run reports already-applied and exits 0.
import sys

MH = "app/src/main/java/com/bolt/browser/media/MediaHook.java"
P56 = "scripts/dark_verdict_probe_beta56.py"
P57 = "scripts/dark_verdict_probe_beta57.py"
G66 = "scripts/test_v1466.py"
G76 = "scripts/test_v1476.py"
G77 = "scripts/test_v1477.py"

failures = []


def check(cond, what):
    if not cond:
        failures.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def replace_exact(text, old, new, path, what):
    if old not in text:
        if new in text:
            check(True, what + " — ALREADY APPLIED (idempotent pass)")
            return text
        check(False, what + " — ANCHOR NOT FOUND in " + path)
        return text
    if text.count(old) != 1:
        check(False, what + " — anchor not unique in " + path)
        return text
    check(True, what)
    return text.replace(old, new)


# ---------------- 1. THE FIX: the family moves before the veto ----------------
text = open(MH, encoding="utf8").read()
i0 = text.find("public static String darkIsNowJs()")
i1 = text.find("\n    }", i0)
check(i0 > 0 and i1 > i0, "darkIsNowJs located")
body = text[i0:i1]
lines = body.split("\n")


def find_line(starts, frm=0):
    for k in range(frm, len(lines)):
        if lines[k].startswith(starts):
            return k
    return -1


# idempotence: if the ladder is ALREADY the beta58 shape, the splice is done
_b = body
ALREADY = (_b.find("if(dw>=4&&dw>lw)return '1';") > 0
           and _b.find("colorScheme||''") > _b.find("if(dw>=4&&dw>lw)return '1';")
           and _b.find("if(lw>=4&&lw>dw){") > _b.find("colorScheme||''")
           and _b.find("meta[name=") > _b.find("if(lw>=4&&lw>dw){")
           and _b.count("var attrs=[") == 1)
if ALREADY:
    check(True, "darkIsNowJs is ALREADY the beta58 ladder (idempotent pass)")
    i_dw = i_veto = i_fam2c = i_fam2j1 = i_fam2j2 = i_metac = i_fam4c = i_fam4j = i_ret = -2
else:
    i_dw = find_line('                + "if(dw>=4&&dw>lw)return \'1\';"')
i_veto = find_line("                // v1.4.37-beta56 — THE GROUNDS-AWARE VETO")
i_fam2c = find_line("                // (2) color-scheme: dark, first token")
i_fam2j1 = find_line('                + "try{var sch=getComputedStyle')
i_fam2j2 = find_line("                + \"if(/^\\\\s*dark\\\\b/i.test(sch))return '1';}catch(x){}\"")
i_metac = find_line("                // (3) meta theme-color")
i_fam4c = find_line("                // (4) theme attributes on html")
i_fam4j = find_line('                + "try{var h=document.documentElement;"')
i_ret = find_line("                + \"return '0';}catch(e){return '0'}})()\";")
if not ALREADY:
    check(all(x >= 0 for x in (i_dw, i_veto, i_fam2c, i_fam2j1, i_fam2j2,
                               i_metac, i_fam4c, i_fam4j, i_ret)),
          "all ladder anchors found (dw-win, veto, (2), (3) meta, (4), final return)")
    check(i_dw < i_veto < i_fam2c < i_fam2j1 < i_metac < i_fam4c < i_fam4j < i_ret,
          "the live ladder order is the beta57 shape (veto BEFORE the family)")

BETA58_COMMENT = """                // v1.4.37-beta58 — THE APPLIED-DARK-THEME CONSULT (the
                // brain's beta58 brief, MAINTAINER 966a39f; the owner's
                // 12-21 13:40 beta57 log: chess.com reads cache-light, so
                // the settle never armed and the force-hold re-probe kept
                // reading the veto below — the bright board covered the
                // viewport, the wrapper theme left the html/body grounds
                // light (g=lt), and the light-veto returned '0' BEFORE
                // the applied-theme family ever ran: the site's own dark
                // was INVISIBLE to the verdict and Bolt's sheet sat over
                // it = DOUBLE-INVERT = BRIGHT. THE LAW: the applied-theme
                // family (the computed color-scheme:dark token, the html
                // theme attrs, the bare dark attr, the html dark class)
                // rides BEFORE the viewport light-veto — an APPLIED dark
                // theme outranks a light CONTENT island (the board) ->
                // native-dark, in BOTH cache paths (the verdict function
                // is what every door reads). The dw branch above still
                // wins first (a dark viewport never needs the family —
                // the youtube guard); the veto below still guards the
                // NO-applied-theme light page (cricinfo's color-scheme
                // reads light, no dark attrs); the meta stays AFTER the
                // veto (the meta-only anonymous-github class). The blocks
                // moved WHOLE — one attrs list, the old post-veto copies
                // retired, no family drift."""

ATTRS_COMMENT = """                // the html theme-attr consult (moved with the family —
                // the same six attrs the seed guard and the SPA probe
                // read: the doors speak the SAME family, now also in the
                // same order relative to their own vetoes)"""

if ALREADY:
    # verify the LIVE ladder carries the beta58 post-conditions directly
    nbody = body
else:
    new_lines = (lines[:i_dw + 1]
                 + BETA58_COMMENT.split("\n")
                 + [lines[i_fam2j1], lines[i_fam2j2]]
                 + ATTRS_COMMENT.split("\n")
                 + lines[i_fam4j:i_ret]
                 + lines[i_veto:i_fam2c]
                 + lines[i_metac:i_fam4c]
                 + lines[i_ret:])
    new_body = "\n".join(new_lines)
    new_text = text[:i0] + new_body + text[i1:]
    # post-conditions on the SPLICED text
    n_method = new_text.find("public static String darkIsNowJs()")
    n_end = new_text.find("\n    }", n_method)
    nbody = new_text[n_method:n_end]
vp_i = nbody.find("window.__boltDkVp='d'+dw+'l'+lw+'x'+xw+'g'+gd;")
dw_i = nbody.find("if(dw>=4&&dw>lw)return '1';")
fam_i = nbody.find("colorScheme||''")
attrs_i = nbody.find("var attrs=['data-theme'")
veto_i = nbody.find("if(lw>=4&&lw>dw){")
meta_i = nbody.find("meta[name=")
check(0 < vp_i < dw_i < fam_i < veto_i < meta_i,
      "the spliced ladder is the beta58 shape (vp-diag -> dw-win -> family -> veto -> meta)")
check(nbody.count("var attrs=[") == 1,
      "exactly ONE attrs list in the spliced verdict function (moved, not duplicated)")
check("if(gd==='dk')return '1';" in nbody and "return '0';}" in nbody,
      "the grounds-aware veto rides unchanged below the family")
check("if(h.hasAttribute(" in nbody[:veto_i] and "(h.className||'')" in nbody[:veto_i],
      "the dark attr + the dark class consults ride in the pre-veto family")
if not ALREADY:
    open(MH, "w", encoding="utf8").write(new_text)
    print("  -> MediaHook.darkIsNowJs spliced (the family moved before the veto)")

# ---------------- 2. THE DATED RE-POINTS (the flip is the law itself) ----------------

# 2a. dark_verdict_probe_beta56.py — the 'veto-before-family guard' case
t56 = open(P56, encoding="utf8").read()
OLD56 = """    # the TDS/anonymous-github guard: light grounds + light viewport with
    # DARK ATTRS — the veto still fires BEFORE the capability family
    dict(name='veto-before-family guard: light grounds + light viewport + dark attrs stays LIGHT',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   bodyCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   attrs=dict(**{'data-color-scheme': 'dark', 'theme': 'dark'})),
         hitBg='rgb(255, 255, 255)', want='0', wantVp='d0l8x0glt'),"""
NEW56 = """    # v1.4.37-beta58 re-point (2026-12-21, MAINTAINER 966a39f): the
    # applied-theme family now rides BEFORE the light-veto — an applied
    # dark theme outranks a light content island (the chess.com cache-
    # light corpse this round fixes) — so this shape FLIPS '0'->'1' by
    # law. The TDS/anonymous-github guard itself is meta-only and keeps
    # its own shape in the beta58 probe (the meta stays AFTER the veto).
    dict(name='applied-theme guard (beta58 re-point): light grounds + light viewport + dark attrs reads NATIVE-DARK',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   bodyCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   attrs=dict(**{'data-color-scheme': 'dark', 'theme': 'dark'})),
         hitBg='rgb(255, 255, 255)', want='1', wantVp='d0l8x0glt'),"""
t56 = replace_exact(t56, OLD56, NEW56, P56,
                    "beta56 probe: the attrs guard case re-pointed '0'->'1' (dated)")
open(P56, "w", encoding="utf8").write(t56)

# 2b. dark_verdict_probe_beta57.py — the same case + the frozen-set header
t57 = open(P57, encoding="utf8").read()
OLD57 = """    dict(name='veto-before-family guard: light grounds + light viewport + dark attrs stays LIGHT',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   bodyCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   attrs=dict(**{'data-color-scheme': 'dark', 'theme': 'dark'})),
         hitBg='rgb(255, 255, 255)', want='0', wantVp='d0l8x0glt'),"""
NEW57 = """    dict(name='applied-theme guard (beta58 re-point): light grounds + light viewport + dark attrs reads NATIVE-DARK',
         opts=dict(htmlCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   bodyCs=dict(backgroundColor='rgb(255, 255, 255)'),
                   attrs=dict(**{'data-color-scheme': 'dark', 'theme': 'dark'})),
         hitBg='rgb(255, 255, 255)', want='1', wantVp='d0l8x0glt'),"""
t57 = replace_exact(t57, OLD57, NEW57, P57,
                    "beta57 probe: the attrs guard case re-pointed '0'->'1' (dated)")
OLDH = """    # the frozen beta56 verdict set — the settle verdict function is
    # UNCHANGED (the chess.com island, the light-grounds guards, the
    # youtube dw branch, the transparent-grounds veto)."""
NEWH = """    # the frozen beta56 verdict set — UNCHANGED through beta57; the
    # v1.4.37-beta58 re-point (2026-12-21, MAINTAINER 966a39f): the
    # applied-theme family moved BEFORE the light-veto, so the attrs
    # guard case below FLIPS '0'->'1' by law (the chess.com shape)."""
t57 = replace_exact(t57, OLDH, NEWH, P57,
                    "beta57 probe: the frozen-set header noted the beta58 re-point (dated)")
open(P57, "w", encoding="utf8").write(t57)

# 2c. test_v1466 — the family-order pin flips
t66 = open(G66, encoding="utf8").read()
OLD66 = """need(probe.find("if(lw>=4&&lw>dw){")  # v1.4.37-beta56 re-point (2026-12-20): the veto is the grounds-aware branch now
        < probe.find("colorScheme||''"),
    "THE VETO: a LIGHT visible majority silences the capability family "
    "BEFORE the color-scheme read (presence never overrides paint — the "
    "cricinfo/anonymous-github class; the beta48 lw veto)")"""
NEW66 = """need(probe.find("if(lw>=4&&lw>dw){")  # v1.4.37-beta58 re-point (2026-12-21, MAINTAINER 966a39f): the applied-theme family now rides BEFORE the light-veto (an applied dark theme outranks a light content island — the chess.com cache-light corpse); the meta read stays after the veto below
        > probe.find("colorScheme||''"),
    "THE APPLIED-THEME FAMILY: the capability family speaks BEFORE the "
    "light-veto now (the beta58 law — the chess.com wrapper theme is "
    "native-dark over a light board; the meta-only cricinfo/anonymous-"
    "github class keeps its veto through the meta-after order below)")"""
t66 = replace_exact(t66, OLD66, NEW66, G66,
                    "test_v1466: the family-order pin re-pointed (dated)")
open(G66, "w", encoding="utf8").write(t66)

# 2d. test_v1476 — the family-order pin flips
t76 = open(G76, encoding="utf8").read()
OLD76 = """need(probe.find("if(lw>=4&&lw>dw){") < probe.find("colorScheme||''")
     < probe.find("meta[name="),
     "the veto still fires BEFORE the capability family (presence never overrides paint — the beta46 law)")"""
NEW76 = """need(probe.find("if(lw>=4&&lw>dw){")  # v1.4.37-beta58 re-point (2026-12-21): the applied-theme family rides BEFORE the light-veto (the beta58 law, MAINTAINER 966a39f); the meta stays after the veto
        > probe.find("colorScheme||''") < probe.find("meta[name="),
     "THE APPLIED-THEME FAMILY rides BEFORE the light-veto and BEFORE the meta (an applied dark theme "
     "outranks a light content island — the chess.com cache-light corpse; the meta-only guards keep "
     "the veto through the meta-after order)")"""
t76 = replace_exact(t76, OLD76, NEW76, G76,
                    "test_v1476: the family-order pin re-pointed (dated)")
open(G76, "w", encoding="utf8").write(t76)

# 2e. test_v1477 — the Part A label notes the family re-order
t77 = open(G77, encoding="utf8").read()
OLD77 = 'print("A. THE SETTLE VERDICT FUNCTION (darkIsNowJs — byte-untouched, the frozen beta56 set)")'
NEW77 = 'print("A. THE SETTLE VERDICT FUNCTION (darkIsNowJs — the beta58 family re-order; the frozen set)")  # v1.4.37-beta58 (2026-12-21): the applied-theme family moved before the light-veto; the door itself is untouched this round'
t77 = replace_exact(t77, OLD77, NEW77, G77,
                    "test_v1477: the Part A label notes the beta58 family re-order (dated)")
open(G77, "w", encoding="utf8").write(t77)

# 2f. THE WINDOW WIDEN (the first run's own catch): the beta58 comment
# block grew darkIsNowJs to 8397 bytes and pushed the veto + the meta
# read past the gates' 8000-byte seg windows (the meta at 8166 — the
# beta57 round's own 9000->16000 precedent class: a comment block grew
# the region past the old edge). Dated widen on the two gates whose
# pins reach the meta block.
t66 = open(G66, encoding="utf8").read()
OLD66W = 'probe = seg(MH, "public static String darkIsNowJs()", 8000)  # v1.4.37-beta56 re-point: +900 (the grounds segment)'
NEW66W = 'probe = seg(MH, "public static String darkIsNowJs()", 16000)  # v1.4.37-beta58 re-point (2026-12-21): +8000 (the family move grew the method to 8397 B; the meta read sits at 8166 — the beta57 widen precedent)'
t66 = replace_exact(t66, OLD66W, NEW66W, G66,
                    "test_v1466: the darkIsNowJs seg window widened 8000->16000 (dated)")
open(G66, "w", encoding="utf8").write(t66)

t76 = open(G76, encoding="utf8").read()
OLD76W = 'probe = seg(MH, "public static String darkIsNowJs()", 8000)'
NEW76W = 'probe = seg(MH, "public static String darkIsNowJs()", 16000)  # v1.4.37-beta58 re-point (2026-12-21): the family move grew the method past the 8000 B edge (the beta57 widen precedent)'
t76 = replace_exact(t76, OLD76W, NEW76W, G76,
                    "test_v1476: the darkIsNowJs seg window widened 8000->16000 (dated)")
open(G76, "w", encoding="utf8").write(t76)

# 2g. dark_fs_probe_beta48.py — the A4 veto case (the third and last
# flip the law carries: light grounds + light viewport + a dark attr is
# EXACTLY the chess.com shape beta58 fixes — the pre-veto family now
# answers native-dark). Dated re-point, same treatment as 2a/2b.
P48 = "scripts/dark_fs_probe_beta48.py"
t48 = open(P48, encoding="utf8").read()
OLD48 = """  // A4 — THE VETO: light page with dark attrs stays LIGHT
  run('veto: light page with dark attrs stays LIGHT (presence never overrides paint)',
    { htmlCs: { backgroundColor: 'rgb(255, 255, 255)' },
      bodyCs: { backgroundColor: 'rgb(255, 255, 255)' },
      attrs: { 'data-color-scheme': 'dark' },
      hits: {} },
    '0');"""
NEW48 = """  // A4 — v1.4.37-beta58 re-point (2026-12-21, MAINTAINER 966a39f): the
  // applied-theme family now rides BEFORE the light-veto (an applied dark
  // theme outranks a light content island — the chess.com shape this
  // round fixes), so this case FLIPS '0'->'1' BY LAW. The beta48 VETO
  // itself lives on in the meta-only class (the dark meta over light
  // grounds stays vetoed — the beta58 probe's guard).
  run('applied-theme (beta58 re-point): light page with dark attrs reads NATIVE-DARK',
    { htmlCs: { backgroundColor: 'rgb(255, 255, 255)' },
      bodyCs: { backgroundColor: 'rgb(255, 255, 255)' },
      attrs: { 'data-color-scheme': 'dark' },
      hits: {} },
    '1');"""
t48 = replace_exact(t48, OLD48, NEW48, P48,
                    "beta48 fs probe: the A4 attrs case re-pointed '0'->'1' (dated)")
open(P48, "w", encoding="utf8").write(t48)

print()
if failures:
    print("EDIT FAILURES (%d):" % len(failures))
    for f in failures:
        print("  - " + f)
    sys.exit(1)
print("beta58_edits: ALL APPLIED")
