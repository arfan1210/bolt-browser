#!/usr/bin/env python3
# v1.4.37-beta56 — THE VERDICT-MARGINS EDITS (exact-anchor, count==1 each).
import re, sys
REPO = '/home/z/my-project/bolt-browser'
MH = REPO + '/app/src/main/java/com/bolt/browser/media/MediaHook.java'
BA = REPO + '/app/src/main/java/com/bolt/browser/ui/BrowserActivity.java'

def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8').write(s)
def rep(s, old, new, what, n=1):
    c = s.count(old)
    if c != n:
        print('ANCHOR FAIL (%d!=%d): %s' % (c, n, what)); sys.exit(1)
    return s.replace(old, new)

# ---- E1 darkIsNowJs: the grounds segment + the grounds-aware veto ----
m = rd(MH)
E1_OLD = '''                + "try{window.__boltDkVp='d'+dw+'l'+lw+'x'+xw;}catch(e){}"
                + "if(dw>=4&&dw>lw)return '1';"
                // THE VETO: a LIGHT visible majority silences the whole
                // capability family — presence never overrides paint
                // (the beta46 law, carried to the rendered viewport)
                + "if(lw>=4&&lw>dw)return '0';"
'''
E1_NEW = '''                // v1.4.37-beta56 — THE GROUNDS SEGMENT (the brain's beta56
                // brief): the vp diag carries g=dk|lt|tr — the PAGE GROUNDS
                // the bodyBg read above already computes (html-FIRST: the
                // CSS canvas law — an opaque html background IS the page
                // ground; a transparent html falls to the body's; the brief
                // said body-first, the canvas order is the one that cannot
                // false-dark a white-html/dark-body-panel page — the
                // disagreement rides HANDBACK §6) — so the light-veto
                // below can consult it: a LIGHT viewport over DARK grounds
                // is a light CONTENT island, not a light page.
                + "var gd='tr';"
                + "if(bodyBg!==null)gd=(bodyBg<0.16?'dk':'lt');"
                + "try{window.__boltDkVp='d'+dw+'l'+lw+'x'+xw+'g'+gd;}catch(e){}"
                + "if(dw>=4&&dw>lw)return '1';"
                // v1.4.37-beta56 — THE GROUNDS-AWARE VETO: a LIGHT visible
                // majority over DARK grounds is a light CONTENT ISLAND (the
                // chess.com corpse: the bright board is legitimate content
                // on a native-dark page — the beta48 veto force-inverted the
                // native-dark UI to BRIGHT). Dark grounds -> '1' (the page
                // is native-dark; Bolt never force-inverts it). Light or
                // transparent grounds keep the veto — presence never
                // overrides paint (the beta46/cricinfo law).
                + "if(lw>=4&&lw>dw){"
                + "if(gd==='dk')return '1';"
                + "return '0';}"
'''
m = rep(m, E1_OLD, E1_NEW, 'E1 grounds-aware veto')
wr(MH, m)
print('MediaHook edited OK')

# ---- E2 BrowserActivity: the commit-door re-probe ----
b = rd(BA)
E2_OLD = '''                if (cached) {
                    // v1.4.37-beta43 (P3) — the strip-not-clear law (see the
                    // native-site branch above): a cached native-dark
                    // verdict rides the same scheme discipline.
                    view.evaluateJavascript(MediaHook.darkStripJs(), null);
                    // v1.4.37-beta20 (P4) — THE CACHE HEAL (the field
                    // report: "sometimes [dark mode] does not
                    // activate/apply properly"). THE CORPSE: a probe that
                    // once read native-dark (a dark splash, a themed SPA
                    // that later served its light page) cached TRUE forever
                    // — every later light visit of that host sat un-inverted
                    // in dark mode, with no path back. THE LAW: the cached
                    // native-dark branch gets its OWN 2.5 s re-probe — a
                    // page that reads LIGHT under a verdict that said dark
                    // was a WRONG verdict: invert now and heal the cache
                    // entry so the next document is honest again. The
                    // reverse direction (inversion -> native dark) keeps
                    // its existing late-flip inside darkInvertNow.
                    final WebView fw = view;
                    final String fhost = host, fbase = base;
                    ui.postDelayed(() -> {'''
E2_NEW = '''                if (cached) {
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
                            boolean nowDark = "1".equals(
                                    rr == null ? "0" : rr.replace("\\"", ""));
                            if (nowDark) {
                                // v1.4.37-beta43 (P3) — the strip-not-clear
                                // law (see the native-site branch above): a
                                // cached-AND-paint-dark verdict rides the
                                // same scheme discipline.
                                rw.evaluateJavascript(MediaHook.darkStripJs(), null);
                                logDarkVp(rw, "dark native-site " + rhost
                                                + " isDarkNow=1");
                                // v1.4.37-beta20 (P4) — THE CACHE HEAL (the
                                // field report: "sometimes [dark mode] does
                                // not activate/apply properly"). THE CORPSE:
                                // a probe that once read native-dark (a dark
                                // splash, a themed SPA that later served its
                                // light page) cached TRUE forever — every
                                // later light visit of that host sat
                                // un-inverted in dark mode, with no path
                                // back. THE LAW: the paint-dark leg keeps its
                                // OWN 2.5 s re-probe — a page that reads
                                // LIGHT under a verdict that said dark was a
                                // WRONG verdict: invert now and heal the
                                // cache entry so the next document is honest
                                // again. The reverse direction (inversion ->
                                // native dark) keeps its existing late-flip
                                // inside darkInvertNow.
                                final WebView fw = rw;
                                final String fhost = rhost, fbase = rbase;
                                ui.postDelayed(() -> {'''
b = rep(b, E2_OLD, E2_NEW, 'E2 commit re-probe head')

# close the now-dark leg + the cache-override leg: replace the tail of the heal block
E2B_OLD = '''                    }, 2500);
                } else {
                    darkInvertNow(view, host);
                }
                return;
            }
'''
E2B_NEW = '''                    }, 2500);
                            } else {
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
                } else {
                    darkInvertNow(view, host);
                }
                return;
            }
'''
b = rep(b, E2B_OLD, E2B_NEW, 'E2b override leg tail')
wr(BA, b)
print('BrowserActivity edited OK')
