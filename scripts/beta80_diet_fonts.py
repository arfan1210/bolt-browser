#!/usr/bin/env python3
"""beta80 THE SIZE DIET (fonts) — subset the 7 UI TTFs to the app's text set.

The arena visual merge shipped full-coverage JetBrains Mono (115 KB/weight) +
Plus Jakarta Sans (96 KB/weight) — 732 KB in res/font against the 3,000,000 B
APK law. The app UI paints English text + typographic punctuation; page
content renders in WebViews with system fonts. Subset each TTF to:

  U+0020-007E  Basic Latin (all UI text)
  U+00A0-00FF  Latin-1 Supplement (degree, ×, ·, accented fallbacks)
  U+2010-2027  dashes, quotes, bullets, ellipsis, dagger
  U+20A0-20BF  currency signs (taka/rupee/euro class)
  U+2190-2195  arrows

Layout features: KERNING ONLY (pass 2 — JetBrains Mono's programming
ligatures (calt: => != etc.) ride ~40% of the glyph set and are not UI
text; a URL/field face must render the literal characters). Name tables
kept (Typeface resolution); hinting kept (small-size rendering). A missing
glyph falls back to the system font — the font pipeline's filenames and
res/font XMLs are untouched. Runs in-place, idempotent from either the
arena originals or any earlier subset pass.
"""
import sys
import shutil
from pathlib import Path

from fontTools import subset

FONT_DIR = Path(__file__).resolve().parents[1] / "app/src/main/res/font"

UNICODES = (
    "U+0020-007E,"
    "U+00A0-00FF,"
    "U+2010-2027,"
    "U+20A0-20BF,"
    "U+2190-2195"
)

FONTS = [
    "jetbrains_mono_400.ttf",
    "jetbrains_mono_500.ttf",
    "jetbrains_mono_600.ttf",
    "plus_jakarta_sans_400.ttf",
    "plus_jakarta_sans_500.ttf",
    "plus_jakarta_sans_600.ttf",
    "plus_jakarta_sans_700.ttf",
]

OPTS = subset.Options()
OPTS.layout_features = ["kern"]  # pass 2: drop the calt/liga ligature glyph set
OPTS.name_IDs = ["*"]           # keep family/style names (Typeface resolution)
OPTS.name_languages = ["*"]
OPTS.glyph_names = True
OPTS.notdef_outline = True
OPTS.recalc_bounds = True
OPTS.drop_tables = []           # keep hinting tables (fpgm/prep/cvt)

total_before = total_after = 0
for name in FONTS:
    src = FONT_DIR / name
    if not src.is_file():
        sys.exit(f"FAIL: missing font file {src}")
    before = src.stat().st_size
    backup = FONT_DIR / (name + ".bak")
    shutil.copyfile(src, backup)
    subset.main(
        [
            str(src),
            f"--output-file={backup}",
            f"--unicodes={UNICODES}",
            "--layout-features=kern",
            "--name-IDs=*",
            "--name-languages=*",
            "--glyph-names",
            "--notdef-outline",
            "--recalc-bounds",
        ]
    )
    after = backup.stat().st_size
    shutil.copyfile(backup, src)
    backup.unlink()
    total_before += before
    total_after += after
    print(f"{name}: {before:,} -> {after:,} B (-{before - after:,})")

print(f"TOTAL: {total_before:,} -> {total_after:,} B (saved {total_before - total_after:,} B)")
assert total_after < 260_000, "the subset must land the fonts under ~260KB total"
print("font diet GREEN")
