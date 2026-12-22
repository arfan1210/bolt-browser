#!/usr/bin/env python3
"""Arena regression checks for launcher icons, the 2x4 menu and AI Studio FX."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def read(path):
    return (ROOT / path).read_text(encoding="utf-8")

def need(ok, message):
    if not ok:
        raise SystemExit("FAIL: " + message)

compact = read("app/src/main/java/com/bolt/browser/util/CompactMenuGrid.kt")
appearance = read("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java")
lightning = read("app/src/main/java/com/bolt/browser/util/LightningFx.kt")
browser = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
icons = read("app/src/main/java/com/bolt/browser/util/AppIconSwitch.kt")
layout = read("app/src/main/res/layout/activity_browser.xml")
bundle = read("app/src/main/assets/lightning-fx.bundle.js")
css = read("app/src/main/assets/lightning-fx.css")

need("val visibleColumns = 4" in compact and "HorizontalScrollView" in compact,
     "Quick actions must use four evenly spaced columns and horizontal scrolling")
need("val columnCount = maxOf(visibleColumns, (actions.size + 1) / 2)" in compact,
     "Quick actions must retain two rows as extra columns overflow")
need("AppIconSwitch.iconResource(idx)" in appearance and "HorizontalScrollView" in appearance,
     "the app icon picker must show actual artwork in a horizontal gallery")
need("LightningFx.play" in appearance and "Mode.NEW_TAB" in appearance,
     "selecting an icon theme must play its matching full-screen animation")
need("progressRunnerResource" in icons and all("ic_runner_" + slug in icons for slug in ("bolt", "pika", "wizard", "frost", "neon")),
     "each icon theme must map to its matching progress companion")
need("iv_progress_runner" in layout and "iv_capsule_runner" in layout and "updateThemedProgressRunner" in browser,
     "both URL progress rails must carry the selected theme's animated companion")

need("Mode.TYPED_SEARCH" in lightning and "Mode.TYPED_SEARCH" in browser,
     "typed search must trigger the themed animation")
need("window.__boltFxPending" in bundle and "window.__boltFxReady=true" in bundle,
     "the first animation event must be buffered across React startup")

effects = (
    "bolt-center-glyph", "bolt-pika-track", "bolt-wand-sweep",
    "bolt-frost-icebolt", "bolt-snowflake-fall", "bolt-prism-beam",
    "bolt-prism-fan", "bolt-neon-hero",
)
for effect in effects:
    need(effect in bundle, "animation bundle missing " + effect)
    need(effect in css, "animation stylesheet missing " + effect)

launchers = {
    "bolt": "ic_launcher.xml",
    "pika": "ic_launcher_pika.xml",
    "wizard": "ic_launcher_wizard.xml",
    "frost": "ic_launcher_volt.xml",
    "neon": "ic_launcher_neon.xml",
}
import re

for slug, filename in launchers.items():
    wrapper = read("app/src/main/res/drawable/ic_brand_" + slug + "_launcher.xml")
    # v1.4.37-beta58 — full-bleed complete brand artwork (the brand PNGs are
    # full launcher icons). An inset foreground over a solid ring shrinks the
    # logo and reads as "tiny logo on a border" on device. The wrapper must
    # draw the brand art at full canvas size over a matching solid bg.
    need('android:drawable="@drawable/ic_brand_' + slug + '"' in wrapper,
         slug + " launcher must draw the complete brand artwork full-bleed")
    need('inset' not in wrapper.lower() or 'insetLeft' not in wrapper,
         slug + " launcher must not inset-shrink the brand artwork")
    need("@color/launcher_" in wrapper or "launcher_" in wrapper,
         slug + " launcher wrapper must paint a solid themed background")
    xml = read("app/src/main/res/mipmap-anydpi-v26/" + filename)
    need("@drawable/ic_brand_" + slug + "_launcher" in xml,
         filename + " must use its full-bleed brand foreground")
    need("transparent" not in xml,
         filename + " must use a themed background, not transparent")

for runner in ("bolt", "pika", "wizard", "frost", "neon"):
    need((ROOT / ("app/src/main/res/drawable/ic_runner_" + runner + ".xml")).is_file(),
         runner + " progress companion vector is missing")

settings = read("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
need("sizeShortcutMatrix" in settings and "setFillViewport(true)" in settings,
     "settings shortcut matrix must fill the viewport evenly and stay horizontally scrollable")
need("new LinearLayout.LayoutParams(0, -2, 1f)" in settings,
     "settings shortcut matrix columns must share width evenly (weight 1)")

print("Arena visual fidelity gate: PASS")
