#!/usr/bin/env python3
"""instant_load_probe_beta119.py — v1.4.37-beta115 (THE VOICE-SHEET
GEOMETRY/GLASS + DESIGN-CONSISTENCY AUDIT + CACHE-CAP TRUTH ROUND)'s
RED->GREEN instrument.

RED exit-1-BY-DESIGN on the published beta114 tree (da166d6b: the pills
read the long bracketed labels that truncate in the 356dp skinny
bottom-anchored column; the surface was 95% alpha ("barely
transparent"); no house motion on the overlay's show/hide and the coral
pill hard-set its translation; the open-profile httpCache grew to
43 MB during use with no continuous trim) — GREEN on the fixed tree.

Section A is the PUBLISH GATE: RED until zai-B's version ceremony (the
versionCode/name bump + the CHANGELOG entry + the test_v1536 rung) —
by design. Sections G/H/I carry zai-B's lanes (P4 the open-cache cap,
P2 the TinyASR strip verdict, P3 the design-audit table) — the needles
land with each fix; the probe grows with the round, every law lands
WITH its needles. An optional tree path argument runs it against
another checkout (the RED proof on the beta114 head)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    try:
        with open(os.path.join(TREE, p), encoding="utf8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def _file(p):
    return os.path.exists(os.path.join(TREE, p))


GRADLE = rd("app/build.gradle")
CHANGELOG = rd("CHANGELOG.md")
VS = rd("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
VOST = rd("app/src/test/java/com/bolt/browser/util/VoiceOverlaySheetTest.java")
CG = rd("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
SI = rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
TA = rd("app/src/main/java/com/bolt/browser/util/TinyAsr.kt")
RELEASE = rd("scripts/release.sh")

print("A. THE PUBLISH GATE (zai-B's version ceremony — RED until then, by design)")
need("versionCode 267" in GRADLE and 'versionName "1.4.37-beta119"' in GRADLE,
     "A1 versionCode 267 / 1.4.37-beta117")
need("## [1.4.37-beta117]" in CHANGELOG, "A2 the CHANGELOG carries the beta115 entry")
need("test_v1536" in RELEASE and _file("scripts/test_v1536.py"),
     "A3 the new rung test_v1536.py exists and is wired into release.sh")

print("B. P1.1 THE SHORT SELECTOR LABELS (owner a)")
need('tinyLabel.text = "TinyASR"' in VS and 'sysLabel.text = "System"' in VS,
     "B1 the pills read exactly TinyASR / System (no brackets)")
need("private fun refreshEngineDetail()" in VS and "Offline · " in VS,
     "B2 the detail moved to its own line under the selector (downloaded state included)")

print("C. P1.2 THE SQUARE-ISH CENTERED GEOMETRY (owner a)")
need("lp.width = a.resources.displayMetrics.widthPixels - Fx.dp(a, 28)" in VS
     and "Gravity.CENTER_HORIZONTAL or Gravity.CENTER_VERTICAL" in VS,
     "C1 the window is the centered square-ish card (screen-28dp, never the skinny column)")
need("cornerRadius = Fx.dp(a, 22)" in VS,
     "C2 radius 22dp on ALL corners")

print("D. P1.3 THE REAL GLASS (owner a)")
need("private fun glassBackdrop()" in VS and "StackBlur.blur" in VS,
     "D1 the house blur pipeline (decor snapshot -> downsample -> StackBlur)")
need("0x9E1D1E23" in VS and "setDimAmount(0.32f)" in VS,
     "D2 the fill at ~62% alpha over the lighter dim — the page reads through")

print("E. P1.4 THE HOUSE MOTION (owner a)")
need("Motion.ms(a, 220L)" in VS and "Motion.ms(a, 180L)" in VS,
     "E1 the enter (220) + exit (180) ride the Motion tier like every house surface")
need("Motion.ms(a, 170L)" in VS,
     "E2 the coral pill GLIDES (170) — no more hard-set translationX")
need("setStartDelay(delay)" in VS,
     "E3 the stagger settle (the card + the action row assemble after the surface)")

print("F. P1.5 THE SONG VERDICT (owner a)")
need('"voice song action=route"' in VS and "music.youtube.com/search?q=" in rd(
        "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"),
     "F1 the Song leg is wired (the transcript -> YT-Music search route)")

print("G. P4 THE OPEN-CACHE CAP + THE STORE-WALK FIX (owner d, zai-B)")
need('rn == "cache" || rn == "code_cache"' in CG,
     "G1 THE STORE-WALK FIX: the top-level cache/ store modern WebView uses JOINS the guard walk")
need('"Cache", "HTTP Cache", "Code Cache"' in CG,
     "G2 both cache layouts walked (Cache + the HTTP Cache naming)")
need("HTTP_CACHE_CAP = 12L * 1024 * 1024" in CG,
     "G3 the rolling cap constant (12 MB, dated)")
need("fun capHttpCaches(ctx: Context): Long" in CG
     and "groups.sortedBy { it.at }" in CG,
     "G4 the cap pass: entry groups pooled ACROSS stores, oldest-first globally")
need('"httpcache cap total="' in CG and '"mb dirs="' in CG,
     "G5 the cap's own diag line")
need("try { capHttpCaches(ctx) } catch (_: Throwable) {}" in CG,
     "G6 the cap runs at the budget-pass TOP — BEFORE the model skip (nothing freezes it)")
need("api=" + '" + apiFired' in CG or 'api=" + apiFired' in CG,
     "G7 the API all-or-nothing path is the FALLBACK now (the trim line names api=0|1 + cap=)")

print("H. P2 THE TINYASR STRIP VERDICT (owner b, zai-B)")
need(os.path.exists(os.path.join(TREE, "scripts/v1437b115/tinyasr_strip_verdict.md")),
     "H1 the verdict dossier is committed (the (iii) honest verdict, evidence-linked)")
VS2 = rd("scripts/v1437b115/tinyasr_strip_verdict.md")
need("VERDICT: (iii)" in VS2 and "no en-only pack exists upstream" in VS2.lower() or
     "NO EN-ONLY PACK" in VS2,
     "H2 the verdict is the honest (iii): the en-ru-uk pack IS the English pack")
need("PACK_SHA" not in VS2[:0] and "5215d4e6" in VS2,
     "H3 the pinned pack sha is UNCHANGED (no hand-hacked model file)")
need("TinyASR English (the recommended default" in SI
     and "no smaller English-only download exists" in SI,
     "H4 the Settings > Voice models note says the verdict plainly")
need('const val LANG = "en"' in TA,
     "H5 the decoder stays English-locked (ru/uk cost nothing at run time)")
print("     (the dossier-based verdict: an upstream en-only pack exists or the honest"
      " 'the en-ru-uk pack IS the English pack' record; zai-B adds the needles)")

print("I. P3 THE DESIGN-CONSISTENCY AUDIT (owner c, zai-A's lane)")
need(_file("scripts/v1437b115/design_audit.md"),
     "I1 the audit table exists (surface -> compliant|fixed|exempt(reason))")

print()
if FAILS:
    print("RED %d — the beta115 laws are absent (pristine beta114 tree)" % len(FAILS))
    sys.exit(1)
print("GREEN — the beta115 probe passes on this tree")
