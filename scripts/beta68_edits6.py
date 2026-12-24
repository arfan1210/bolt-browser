#!/usr/bin/env python3
# scripts/beta68_edits6.py — BrowserActivity.java part 5: EVERY
# dark-mutation stamp (noteUxDark calls at the state-changing sites;
# the arming legs deliberately do NOT stamp). ADDITIVE only.
import sys

def sub(path, old, new, count=1):
    with open(path, 'r', encoding='utf-8') as f:
        s = f.read()
    n = s.count(old)
    if n < count:
        print("ANCHOR-MISS in %s (%d found, need %d): %r" % (path, n, count, old[:70]))
        sys.exit(1)
    s = s.replace(old, new, count)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(s)
    print("ok %s (%d hits)" % (path, n))

BA = "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"
STAMP = "noteUxDark"

# ---- APPLY family (the sheet goes on) ----

# A1. darkInvertNow — the force machine itself (covers force-apply, settle-force,
# dedup-force, spa-invert, the toggle/sweep doors' force arms)
sub(BA,
    """            w.evaluateJavascript(MediaHook.cssInjectOnce(
                    "bolt-darkcss", MediaHook.darkFallbackCss()), null);""",
    """            noteUxDark(w, true);   // v1.4.37-beta68 (T1): the APPLY mutation
            w.evaluateJavascript(MediaHook.cssInjectOnce(
                    "bolt-darkcss", MediaHook.darkFallbackCss()), null);""")

# A2. the doc-start seed (buildCosmeticPayload's seed branch)
sub(BA,
    """                    if (dkCached == null || !dkCached || darkPinnedForce(host)) {
                        // v1.4.37-beta31 (P2) — the host's MANUAL DARK FIX
                        // sheet rides the preseed too (both sheets land
                        // before first paint on a known-light host).""",
    """                    if (dkCached == null || !dkCached || darkPinnedForce(host)) {
                        noteUxDark(view, true);   // v1.4.37-beta68 (T1): the doc-start SEED (an APPLY)
                        // v1.4.37-beta31 (P2) — the host's MANUAL DARK FIX
                        // sheet rides the preseed too (both sheets land
                        // before first paint on a known-light host).""")

# A3. the dedup light-arm's ~500ms confirm re-assert (the sheet+walk)
sub(BA,
    """                                        darkReadHyst(lck2, false);
                                        darkSheetWalkReassert(lw2, lhost2);""",
    """                                        darkReadHyst(lck2, false);
                                        darkSheetWalkReassert(lw2, lhost2);
                                        noteUxDark(lw2, true);   // v1.4.37-beta68 (T1): the CONFIRM re-assert (an APPLY)""")

# A4. the fs door's restore half (the sheet re-lands)
sub(BA,
    """            w.evaluateJavascript(
                    MediaHook.darkFsRestoreJs(fixCss), null);
            w.evaluateJavascript(MediaHook.darkSmartJs(), null);
            com.bolt.browser.util.Diag.log(this, "fs dark restore " + host);""",
    """            noteUxDark(w, true);   // v1.4.37-beta68 (T1): the fs RESTORE (an APPLY)
            w.evaluateJavascript(
                    MediaHook.darkFsRestoreJs(fixCss), null);
            w.evaluateJavascript(MediaHook.darkSmartJs(), null);
            com.bolt.browser.util.Diag.log(this, "fs dark restore " + host);""")

# ---- STRIP family (the sheet goes off) ----

# S1. the theme-watch's strip (the site's own theme lands)
sub(BA,
    """                        if (themeDark) {
                            rw.evaluateJavascript(MediaHook.darkStripJs(), null);""",
    """                        if (themeDark) {
                            rw.evaluateJavascript(MediaHook.darkStripJs(), null);
                            noteUxDark(rw, false);   // v1.4.37-beta68 (T1): the theme-watch STRIP""")

# S2. the settle-strip (darkLightSettleArm's dark leg)
sub(BA,
    """                                    lw.evaluateJavascript(
                                            MediaHook.darkStripJs(), null);
                                    logDarkVp(lw, "dark settle-strip "
                                            + lhost + " isDarkNow=1");""",
    """                                    lw.evaluateJavascript(
                                            MediaHook.darkStripJs(), null);
                                    noteUxDark(lw, false);   // v1.4.37-beta68 (T1): the settle STRIP
                                    logDarkVp(lw, "dark settle-strip "
                                            + lhost + " isDarkNow=1");""")

# S3. the late-flip heal arm (two consecutive darks — the cw site)
sub(BA,
    """                                                        cw.evaluateJavascript(
                                                                MediaHook.darkStripJs(),
                                                                null);""",
    """                                                        cw.evaluateJavascript(
                                                                MediaHook.darkStripJs(),
                                                                null);
                                                        noteUxDark(cw, false);   // v1.4.37-beta68 (T1): the heal's late-flip STRIP""")

# S4. the late-flip main arm (darkInvertNow's 2.5s re-probe — the w site)
sub(BA,
    """                                w.evaluateJavascript(
                                        MediaHook.darkStripJs(), null);
                                // v1.4.37-beta44 (FIX A) — THE LATE-FLIP""",
    """                                w.evaluateJavascript(
                                        MediaHook.darkStripJs(), null);
                                noteUxDark(w, false);   // v1.4.37-beta68 (T1): the late-flip STRIP
                                // v1.4.37-beta44 (FIX A) — THE LATE-FLIP""")

# S5. darkApplyOrHold's native-apply arm (the strip-hold)
sub(BA,
    """                        // the strip-not-clear law (beta43): a resolved-dark
                        // native site pulls Bolt's own paint, never the
                        // page's scheme.
                        w.evaluateJavascript(
                                MediaHook.darkStripJs(), null);""",
    """                        // the strip-not-clear law (beta43): a resolved-dark
                        // native site pulls Bolt's own paint, never the
                        // page's scheme.
                        w.evaluateJavascript(
                                MediaHook.darkStripJs(), null);
                        noteUxDark(w, false);   // v1.4.37-beta68 (T1): the native-apply STRIP""")

# S6. the SPA re-decide's native arm
sub(BA,
    """                                    view.evaluateJavascript(
                                            MediaHook.darkStripJs(), null);
                                    com.bolt.browser.util.Diag.log(
                                            getApplicationContext(),
                                            "dark spa-native " + sHost);""",
    """                                    view.evaluateJavascript(
                                            MediaHook.darkStripJs(), null);
                                    noteUxDark(view, false);   // v1.4.37-beta68 (T1): the spa-native STRIP
                                    com.bolt.browser.util.Diag.log(
                                            getApplicationContext(),
                                            "dark spa-native " + sHost);""")

# S7. the dedup native-dark direct strip
sub(BA,
    """                    try {
                        view.evaluateJavascript(MediaHook.darkStripJs(), null);
                    } catch (Throwable ignored) {}
                    ui.postDelayed(() -> {""",
    """                    try {
                        view.evaluateJavascript(MediaHook.darkStripJs(), null);
                    } catch (Throwable ignored) {}
                    noteUxDark(view, false);   // v1.4.37-beta68 (T1): the dedup native-dark STRIP
                    ui.postDelayed(() -> {""")

# S8. the dedup light-arm's confirm — the SECOND dark (dedup-strip)
sub(BA,
    """                                            lw2.evaluateJavascript(
                                                    MediaHook.darkStripJs(), null);
                                            synchronized (darkVerdictCache) {
                                                darkVerdictCache.put(lck2, true);
                                            }""",
    """                                            lw2.evaluateJavascript(
                                                    MediaHook.darkStripJs(), null);
                                            noteUxDark(lw2, false);   // v1.4.37-beta68 (T1): the dedup-strip
                                            synchronized (darkVerdictCache) {
                                                darkVerdictCache.put(lck2, true);
                                            }""")

# S9. the native-site strip (the commit door's no-cache probe)
sub(BA,
    """                        view.evaluateJavascript(
                                MediaHook.darkStripJs(), null);
                        logDarkVp(view, "dark native-site " + host
                                        + " isDarkNow=1");""",
    """                        view.evaluateJavascript(
                                MediaHook.darkStripJs(), null);
                        noteUxDark(view, false);   // v1.4.37-beta68 (T1): the native-site STRIP
                        logDarkVp(view, "dark native-site " + host
                                        + " isDarkNow=1");""")

# S10. the site-sheet's dark OFF clear
sub(BA,
    """                    view.evaluateJavascript(MediaHook.darkClearJs(), null);
                } catch (Throwable ignored) {}
                return;""",
    """                    view.evaluateJavascript(MediaHook.darkClearJs(), null);
                    noteUxDark(view, false);   // v1.4.37-beta68 (T1): the site dark-OFF clear (a STRIP)
                } catch (Throwable ignored) {}
                return;""")

# S11. the fs door's strip half (a real strip — the had-sheet arm)
sub(BA,
    """                    if ("1".equals(had)) {
                        fsDarkWeb = w;
                        fsDarkHost = host;
                        com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                "fs dark strip " + host);
                    }""",
    """                    if ("1".equals(had)) {
                        fsDarkWeb = w;
                        fsDarkHost = host;
                        noteUxDark(w, false);   // v1.4.37-beta68 (T1): the fs STRIP
                        com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                "fs dark strip " + host);
                    }""")

print("PART 5 DONE")
