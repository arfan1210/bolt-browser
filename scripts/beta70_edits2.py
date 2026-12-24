#!/usr/bin/env python3
"""beta70_edits2.py — the Appearance E2 row + the About changelog entry
+ the strings for the debug toggle (the round's UI half)."""
import sys

ROOT = "/home/z/my-project/bolt-browser/"


def edit(path, old, new, count=1, name=""):
    p = ROOT + path
    src = open(p, encoding="utf8").read()
    n = src.count(old)
    if n != count:
        print(f"ANCHOR {n} != {count} [{name}] in {path}")
        sys.exit(1)
    open(p, "w", encoding="utf8").write(src.replace(old, new, count))
    print(f"ok  [{name}] {path}")


# ---- T3: the Appearance row (a DEBUG row in the Darken websites section)
edit("app/src/main/java/com/bolt/browser/ui/AppearanceActivity.java",
     """        list.addView(exRow);

        // ---- Font size ----""",
     """        list.addView(exRow);
        // v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG TOGGLE (the dark-engine
        // bake-off's device half; a DEBUG row, default OFF): when ON, the
        // native Chromium darkener owns the web paint for every
        // resolved-dark site whose learned verdict is not native-dark
        // (the E1 filter cascade stands down — zero JS, zero settle
        // tail — the per-page overhead the bake-off named). The owner
        // flips it for a ten-minute read: images intact, no double-dark,
        // no flash, fps>=55 — the desktop lab cannot engage
        // WebContentsForceDark (Android-WebView-only), so the device is
        // the only honest proof. OFF keeps the filter engine
        // (byte-identical E1); a flip live-sweeps the tabs (webGen).
        LinearLayout e2Row = rowWithSwitch("Native dark engine (device test)",
                "A ten-minute device test of the native darkening engine. "
                + "Off (default): the current filter engine. On: Chromium "
                + "darkens pages itself — testing whether it is faster and "
                + "smoother. Watch images, double-darkening and flashes, "
                + "then report",
                prefs.darkEngineE2(),
                on -> {
                    prefs.set("darkEngineE2", on);
                    try {
                        com.bolt.browser.util.Diag.log(this,
                                "dark e2 toggle on=" + (on ? 1 : 0));
                    } catch (Throwable ignored) {}
                    // the LIVE channel: the resume sweep strips E1's paint
                    // + re-asserts the allowed bit + re-arms the payloads
                    Fx.webGen++;
                });
        list.addView(e2Row);

        // ---- Font size ----""",
     1, "appearance-e2-row")

# ---- the About changelog entry lands at [0]
edit("app/src/main/res/values/strings.xml",
     """        <!-- v1.4.37-beta69 lands at [0]; the real 1.4.37 keeps its slide -->""",
     """        <!-- v1.4.37-beta70 lands at [0]; the real 1.4.37 keeps its slide -->
        <item>1.4.37-beta70|The instant-load round: the loading bar now finishes when the page is actually usable — the moment content first becomes visible and the dark treatment has settled — instead of waiting for every last advertisement and tracker to finish downloading in the background. Sites that felt ready in a second but kept \"loading\" for several more now show a completed bar at that first moment (a frozen strip and the stop button carry the quiet \"still loading\" signal until the true end). The ad blocker also gained a self-check that proves blocking is genuinely live after every filter refresh, and a device-test switch appears in Appearance: it hands the dark-mode work to the browser engine\\'s own native darkening for a ten-minute trial — testing whether it is smoother than Bolt\\'s current filter approach. Please report how it looks.</item>
        <!-- v1.4.37-beta69 lands at [1]; the real 1.4.37 keeps its slide -->""",
     1, "strings-about-entry")

print("beta70_edits2 done")
