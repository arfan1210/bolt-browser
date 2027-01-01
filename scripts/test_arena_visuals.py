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
# v1.4.37-beta80 (beta80 diet re-point): the fx reference trio moved from
# app/src/main/assets/ (APK payload) to scripts/arena_fx_reference/ — never
# loaded at runtime (LightningFx.kt draws natively), they ride the repo as
# the fidelity source-of-truth this gate pins.
bundle = read("scripts/arena_fx_reference/lightning-fx.bundle.js")
css = read("scripts/arena_fx_reference/lightning-fx.css")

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
    # Strip comments so the word "layer-list" in a comment does not trip us.
    wrapper_code = re.sub(r"<!--.*?-->", "", wrapper, flags=re.S)
    # v1.4.37-beta60 — the foreground MUST be a single valid <inset> root.
    # A <layer-list> with a bare <inset> child is schema-invalid and made
    # the launcher icon inflater throw (blank icon + launcher crash).
    need("<layer-list" not in wrapper_code,
         slug + " launcher must not use layer-list (bare <inset> child is invalid and crashes launchers)")
    need("<inset" in wrapper_code and 'android:drawable="@drawable/ic_brand_' + slug + '"' in wrapper_code,
         slug + " launcher must be an inset of the complete brand artwork")
    # root element must be <inset> (not nested inside another tag)
    need(re.search(r"<inset\b", wrapper_code) is not None,
         slug + " launcher root must be inset")
    insets = {}
    for edge in ("Left", "Top", "Right", "Bottom"):
        m = re.search(r'android:inset' + edge + r'="(\d+)dp"', wrapper)
        need(m is not None, slug + " launcher missing light inset" + edge)
        insets[edge] = int(m.group(1))
    need(all(6 <= v <= 14 for v in insets.values()),
         slug + " launcher must use a light uniform inset (6–14dp), got " + str(insets))
    need(len(set(insets.values())) == 1,
         slug + " launcher insets must be uniform on all edges, got " + str(insets))
    xml = read("app/src/main/res/mipmap-anydpi-v26/" + filename)
    need("@drawable/ic_brand_" + slug + "_launcher" in xml,
         filename + " must use its brand foreground")
    need("transparent" not in xml,
         filename + " must use a themed background, not transparent")
    # solid bg color must exist (adaptive-icon <background>, not the fg wrapper)
    need(re.search(r'<background\s+android:drawable="@color/launcher_[a-z_]+"\s*/>', xml) is not None,
         filename + " must declare a solid themed adaptive background")

for runner in ("bolt", "pika", "wizard", "frost", "neon"):
    need((ROOT / ("app/src/main/res/drawable/ic_runner_" + runner + ".xml")).is_file(),
         runner + " progress companion vector is missing")

settings = read("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
need("sizeShortcutMatrix" in settings and "setFillViewport(true)" in settings,
     "settings shortcut matrix must fill the viewport evenly and stay horizontally scrollable")
need("new LinearLayout.LayoutParams(0, -2, 1f)" in settings,
     "settings shortcut matrix columns must share width evenly (weight 1)")

studio = read("app/src/main/java/com/bolt/browser/util/StudioFx.kt")
need("studio.frost(" in lightning and "neonLight.draw(c, w, h, progress, 1f)" in lightning,
     "Frost must use the AI Studio port and Neon in-app FX must share the refracted-light design")
need("iconId >= 3 -> LinearInterpolator()" in lightning,
     "the port carries its own keyframe easing; its clock must stay linear")

need("neonLight.draw(c, w, h, seg(p, 0.13f, 0.97f)" in lightning,
     "Neon opening must use the same light-formation timing as the reverse close timeline")
need("drawWizardFarewell(c, w, h, p)" in lightning and
     "pm.getSegment(0f, pm.length * boltRemain" in lightning and
     "val logoH = short * 0.48f" in lightning and
     "0xFFFFFBEB.toInt(), 1f - 0.10f * boltOut" in lightning and
     "0xFFC47A3C.toInt()" in lightning and
     "0xFFD4A017.toInt()" in lightning,
     "Wizard closing must reverse the same logo stroke and preserve the opening wand's copper/gold artwork")
need("2320f" in studio and "2020f" in studio and "2280f" in studio,
     "Frost, Prism and snowflake timings must match the AI Studio CSS")

print("Arena visual fidelity gate: PASS")
