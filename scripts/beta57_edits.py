#!/usr/bin/env python3
# v1.4.37-beta57 — THE PRE-THEME-RACE EDITS (exact-anchor, count==1 each).
# The brain's beta57 brief (MAINTAINER 9015b0f): at the commit door, do NOT
# force/strip on the instant paint — the ~500 ms SETTLE re-probe decides
# (paint dark -> strip + native-dark verdict; paint light -> force-apply +
# light verdict); the beta56 immediate cache-override RETIRED (it raced the
# JS theme -> the chess.com double-invert BRIGHT corpse); the 2.5 s heal
# stays as backstop. MediaHook.darkIsNowJs (the settle verdict function)
# is UNTOUCHED this round.
import sys
REPO = '/home/z/my-project/bolt-browser'
BA = REPO + '/app/src/main/java/com/bolt/browser/ui/BrowserActivity.java'

def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8').write(s)
def rep(s, old, new, what, n=1):
    c = s.count(old)
    if c != n:
        print('ANCHOR FAIL (%d!=%d): %s' % (c, n, what)); sys.exit(1)
    return s.replace(old, new)

b = rd(BA)

# ---- E1 the settle head: the door schedules the ~500 ms re-probe, the
# ---- immediate beta56 re-probe + the native-site strip line retire.
E1_OLD = '''                if (cached) {
                    // v1.4.37-beta56 (b) — THE COMMIT RE-PROBE (the brain's
                    // beta56 brief; the owner's 12-20 Play Store corpse: the
                    // cached native-dark verdict — earned by the DESKTOP-UA
                    // render — was applied BLIND to the LIGHT mobile render:
                    // strip -> WHITE for 2.5 s, then the heal oscillation).
                    // THE LAW: the cache is a SEED-GATE HINT, never the
                    // commit decision — the commit PAINT decision re-probes
                    // darkIsNowJs at the door itself. Paint DARK -> the
                    // strip-not-clear law below (a paint-dark document keeps
                    // its scheme) + the 2.5 s heal still guards the
                    // late-settling paint; paint LIGHT -> FORCE-APPLY now
                    // and the verdict heals to light in BOTH stores
                    // (memory + disk) with the cache-override breadcrumb.
                    final WebView rw = view;
                    final String rhost = host, rbase = base, rck = ck;
                    view.evaluateJavascript(MediaHook.darkIsNowJs(), rr -> {
                        try {
                            boolean paintDark = "1".equals(
                                    rr == null ? "0" : rr.replace("\\"", ""));
                            if (paintDark) {
                                // v1.4.37-beta43 (P3) — the strip-not-clear
                                // law (see the native-site branch above): a
                                // cached-AND-paint-dark verdict rides the
                                // same scheme discipline.
                                rw.evaluateJavascript(MediaHook.darkStripJs(), null);
                                logDarkVp(rw, "dark native-site " + rhost
                                                + " isDarkNow=1");
'''
E1_NEW = '''                if (cached) {
                    // v1.4.37-beta57 — THE SETTLE RE-PROBE (the brain's
                    // beta57 brief, MAINTAINER 9015b0f; the owner's 12-20
                    // 09:51 chess.com corpse: the site applies its dark theme
                    // via JS AFTER the commit probe — at the commit instant
                    // the grounds AND the viewport paint are still LIGHT (the
                    // log's own g=lt), so beta56's grounds-veto never fires
                    // and its IMMEDIATE cache-override force-applied on the
                    // PRE-THEME light; when the theme lands the page sits
                    // dark UNDER Bolt's sheet = DOUBLE-INVERT = BRIGHT
                    // (chess.com; the Play Store oscillates the same race).
                    // THE LAW: the commit door NEVER forces or strips on the
                    // instant paint — the paint decision SETTLES: a ~500 ms
                    // re-probe (darkIsNowJs — the grounds-aware veto +
                    // capability family, the settle verdict function,
                    // unchanged) decides THEN: paint dark -> strip
                    // (native-dark) + the verdict written native-dark in
                    // BOTH stores; paint light -> force-apply + the verdict
                    // healed light in BOTH stores. A JS theme gets its
                    // half-second to land (chess.com -> dark -> strip, never
                    // bright) without the 2.5 s white wait (the Play Store
                    // mobile still light at settle -> force). Later commits
                    // of a settled-native-dark host STILL settle — the same
                    // re-probe catches a theme-off. The 2.5 s cache-heal
                    // stays as the backstop inside the paint-dark leg; the
                    // reverse direction keeps its late-flip inside
                    // darkInvertNow.
                    final WebView rw = view;
                    final String rhost = host, rbase = base, rck = ck;
                    com.bolt.browser.util.Diag.log(getApplicationContext(),
                            "dark settle-armed " + rhost + " (500ms)");
                    ui.postDelayed(() -> {
                        try {
                            if (tabOf(rw) == null) return;
                            Tab ta = activeTab();
                            if (ta != null && rw == ta.web && customView != null) return;
                            // v1.4.37-beta31 (P3) — THE LIVE-STATE GUARD: the
                            // settle fires ~500 ms after it was armed; the
                            // dark state is re-read AT FIRE TIME — an armed
                            // leg never outruns the user's hand.
                            if (!siteDarkNow(rhost)) return;
                            rw.evaluateJavascript(MediaHook.darkIsNowJs(), rr -> {
                        try {
                            boolean paintDark = "1".equals(
                                    rr == null ? "0" : rr.replace("\\"", ""));
                            if (paintDark) {
                                // v1.4.37-beta43 (P3) — the strip-not-clear
                                // law (see the native-site branch above): a
                                // settled-AND-paint-dark verdict rides the
                                // same scheme discipline.
                                rw.evaluateJavascript(MediaHook.darkStripJs(), null);
                                logDarkVp(rw, "dark settle-strip " + rhost
                                                + " isDarkNow=1");
                                // v1.4.37-beta57 — ONCE SETTLED NATIVE-DARK
                                // the verdict is WRITTEN native-dark in BOTH
                                // stores (the settle's own confirm; a later
                                // commit still runs its settle to catch a
                                // theme-off, but the seed gate never seeds a
                                // settled-native-dark host).
                                synchronized (darkVerdictCache) {
                                    darkVerdictCache.put(rck, true);
                                }
                                darkVerdictDiskPut(rck, true);
'''
b = rep(b, E1_OLD, E1_NEW, 'E1 the settle head')

# ---- E2 the settle-force leg + the door's own close: the beta56
# ---- cache-override leg (immediate force) RETIRES into the settle's
# ---- paint-light leg; the postDelayed(500) closes at the door.
E2_OLD = '''                            } else {
                                // v1.4.37-beta56 — THE CACHE-OVERRIDE LEG:
                                // the CURRENT PAINT is LIGHT under a cached
                                // native-dark verdict (the Play Store mobile
                                // class: the desktop render poisoned the
                                // verdict) — force-apply the inversion NOW
                                // and heal the verdict to light in BOTH
                                // stores so the next document's seed gate
                                // arms honestly.
                                synchronized (darkVerdictCache) {
                                    darkVerdictCache.put(rck, false);
                                }
                                darkVerdictDiskPut(rck, false);
                                darkInvertNow(rw, rhost);
                                com.bolt.browser.util.Diag.log(getApplicationContext(),
                                        "dark cache-override " + rhost
                                                + " (paint light) isDarkNow=0");
                                logDarkVp(rw, "dark cache-override " + rhost);
                            }
                        } catch (Throwable ignored) {}
                    });
'''
E2_NEW = '''                            } else {
                                // v1.4.37-beta57 — THE SETTLE-FORCE LEG (the
                                // beta56 cache-override RETIRED from the
                                // door — the immediate force raced the
                                // theme): the paint still reads LIGHT at the
                                // settle under the cached native-dark
                                // verdict (the Play Store mobile class: the
                                // desktop render poisoned the verdict, and
                                // no theme lands) — force-apply the
                                // inversion NOW and heal the verdict to
                                // light in BOTH stores so the next
                                // document's seed gate arms honestly; a
                                // theme landing AFTER the settle keeps its
                                // late-flip backstop inside darkInvertNow.
                                synchronized (darkVerdictCache) {
                                    darkVerdictCache.put(rck, false);
                                }
                                darkVerdictDiskPut(rck, false);
                                darkInvertNow(rw, rhost);
                                com.bolt.browser.util.Diag.log(getApplicationContext(),
                                        "dark settle-force " + rhost
                                                + " (paint light) isDarkNow=0");
                                logDarkVp(rw, "dark settle-force " + rhost);
                            }
                        } catch (Throwable ignored) {}
                    });
                        } catch (Throwable ignored) {}
                    }, 500);
'''
b = rep(b, E2_OLD, E2_NEW, 'E2 settle-force leg + door close')

wr(BA, b)
print('BrowserActivity edited OK (the settle re-probe)')
