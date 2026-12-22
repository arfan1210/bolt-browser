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
bundle = read("app/src/main/assets/lightning-fx.bundle.js")
css = read("app/src/main/assets/lightning-fx.css")

need("val visibleColumns = 4" in compact and "HorizontalScrollView" in compact,
     "Quick actions must use four evenly spaced columns and horizontal scrolling")
need("val columnCount = maxOf(visibleColumns, (actions.size + 1) / 2)" in compact,
     "Quick actions must retain two rows as extra columns overflow")
need("AppIconSwitch.iconResource(idx)" in appearance and "HorizontalScrollView" in appearance,
     "the app icon picker must show actual artwork in a horizontal gallery")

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
for slug, filename in launchers.items():
    wrapper = read("app/src/main/res/drawable/ic_brand_" + slug + "_launcher.xml")
    for edge in ("Left", "Top", "Right", "Bottom"):
        need('android:inset' + edge + '="21dp"' in wrapper,
             slug + " launcher foreground must respect the adaptive safe zone")
    xml = read("app/src/main/res/mipmap-anydpi-v26/" + filename)
    need("@drawable/ic_brand_" + slug + "_launcher" in xml,
         filename + " must use its inset foreground")

print("Arena visual fidelity gate: PASS")
