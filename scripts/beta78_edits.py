#!/usr/bin/env python3
"""beta78_edits.py — THE CONTENT-CUT REVERT's exact-anchor edit script
(the anti-recycle evidence convention: every block asserts its own
count == 1 BEFORE the replace; a failing assert names its region and
refuses to land). v1.4.37-beta78 (T1): the beta76 ad-network machinery
RETIRED WHOLE + the version pins 225/1.4.37-beta78 + the About entry."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLIED = []


def edit(path, old, new, tag):
    p = os.path.join(ROOT, path)
    src = open(p, encoding="utf8").read()
    n = src.count(old)
    if n != 1:
        print("ANCHOR FAIL [%s] %s: count=%d (expected 1)" % (tag, path, n))
        i = src.find(old[:60])
        print("  context: %r" % src[max(0, i - 80):i + 200] if i >= 0 else "  (anchor head not found)")
        sys.exit(1)
    open(p, "w", encoding="utf8").write(src.replace(old, new))
    APPLIED.append("%s @ %s" % (tag, path))
    print("  landed [%s] %s" % (tag, path))


FE = "app/src/main/java/com/bolt/browser/adblock/FilterEngine.java"
BA = "app/src/main/java/com/bolt/browser/ui/BrowserActivity.java"
TAB = "app/src/main/java/com/bolt/browser/core/Tab.java"
GRADLE = "app/build.gradle"
STRS = "app/src/main/res/values/strings.xml"

# ---------------- 1. FilterEngine: THE ENGINE LEG RETIRED ----------------
edit(FE,
     """        // v1.4.37-beta76 (T2) — THE AD-NETWORK SET's engine leg (the
        // last-resort block, placed AFTER every allow — the conservative
        // order the b64 site-break lesson demands: the per-site custom
        // rules, the engine's own allow bucket and the AhoCorasick allow
        // hits ALL still beat this set). The interceptor's own consult
        // gate (the BrowserActivity site, non-main-frame only — it can see
        // isForMainFrame, this engine view cannot) carries the primary
        // block incl. the ad IFRAME documents; this leg keeps the
        // engine's own answer coherent for every other caller.
        if (isAdNetworkHost(reqHost)) return true;
        return matchBucket(block, u, reqHost, pageHost, type, third);""",
     """        // v1.4.37-beta78 (T1) — THE ADNET REVERT: the beta76 engine leg is
        // RETIRED with the curated set (the over-block cut CONTENT —
        // usestoryteller.com IS cricinfo's stories widget, and the beta76
        // 'cricinfo beats Via' win was ARTIFICIAL because the stories did
        // not load — the b64 lesson repeated, the SEVENTH brain
        // self-correction). The standard lists' own verdict is the
        // engine's whole answer again.
        return matchBucket(block, u, reqHost, pageHost, type, third);""",
     "FE engine leg")

# ---------------- 2. FilterEngine: THE ADNET SECTION RETIRED ----------------
edit(FE,
     """    // ------------------------------------------------------------------ adnet

    /** v1.4.37-beta76 (T2) — THE AD-NETWORK HOST SET (the brain's beta76
     *  brief: the cricinfo field log — usestoryteller.com x42 ALLOWED
     *  requests holding the tail, the ad-network class Via's fuller
     *  filter set blocks and Bolt's Fast preset misses). A CURATED,
     *  EVIDENCE-CHECKED host-root set: every member is a genuine ad /
     *  content-recommendation network VERIFIED MISSED at host-root by the
     *  Fast preset's own live lists (fetched + checked 2026-12-25:
     *  easylist — 0 storyteller rules, zergnet only the /zerg.js loader
     *  path, plista only two paths, engageya only the loader path, nativo
     *  nothing anywhere; agmobile + agurltrack — 0 for every member;
     *  EasyPrivacy's single usestoryteller rule is the recordActivity
     *  beacon PATH — the widget's other legs pass — and EasyPrivacy does
     *  not ride Fast anyway). Host-root semantics: ANY subdomain matches
     *  via the base-domain derivation. THE CONTENT-CDN LAW (the b64
     *  fast-truth lesson): the page's OWN content CDNs NEVER enter this
     *  set — alicdn.com, githubassets.com, hscicdn.com, gstatic are
     *  content, not ads; only unambiguous ad networks ride. The set is
     *  the DATA-GATED lever: the 'ux loadslow' line names any hanger it
     *  still misses, and the next round's field log decides the
     *  additions (never blind). The escape hatches stay whole: the master
     *  adblock switch, the per-site noAds allowlist and the site
     *  disabled state all pass BEFORE the consult gate; the engine's own
     *  allow rules beat this set (the engine leg rides after every
     *  allow). The site-break probe (instant_load_probe_beta76) gates the
     *  coverage. */
    private static final java.util.HashSet<String> ADNET_HOSTS =
            new java.util.HashSet<>(java.util.Arrays.asList(
                    "usestoryteller.com",   // the field-proven x42 (cricinfo's related-stories widget)
                    "zergnet.com",          // native-ad/content-rec network (EasyList covers only the loader path)
                    "plista.com",           // content-rec network (EasyList covers only two paths)
                    "nativo.com", "nativo.net",  // native-ad network (0 coverage in every Fast list)
                    "engageya.com"));       // content-rec widget network (EasyList covers only the loader)

    /** v1.4.37-beta76 (T2) — is this host an AD-NETWORK host (host-root:
     *  the base domain or any subdomain of a set member)? Static + pure:
     *  callable from any thread, no engine state needed (the set is a
     *  constant — unlike the engine's parsed rules it cannot be shadowed
     *  by a list load, so the coverage is live from the first request). */
    public static boolean isAdNetworkHost(String host) {
        if (host == null || host.isEmpty()) return false;
        String base = Fx.baseDomain(host);
        return !base.isEmpty() && ADNET_HOSTS.contains(base);
    }
""",
     """    // ------------------------------------------------------------------ adnet

    // v1.4.37-beta78 (T1) — THE AD-NETWORK HOST SET IS RETIRED (the beta76
    // ADNET_HOSTS + isAdNetworkHost + every consult leg reverted): the set
    // over-blocked CONTENT — usestoryteller.com IS the cricinfo stories
    // widget the owner reads ("the stories in cricinfo did not load at all
    // with adblock on"); zergnet/plista/engageya are the same
    // content-recommendation class and nativo is native-ad/content-shaped —
    // blocking them cut the page's own content widgets (the b64
    // site-break lesson repeated). THE CONTENT-INTEGRITY LAW: the standard
    // EasyList/EasyPrivacy block the unambiguous ad/tracker hosts; a
    // CONTENT widget is NEVER blocked — instant_load_probe_beta78 gates
    // every future ad-network addition (an addition that cuts a content
    // widget fails the probe and dies).
""",
     "FE adnet section")

# ---------------- 3. BrowserActivity: THE CONSULT GATE RETIRED ----------------
edit(BA,
     """                // v1.4.37-beta76 (T2) — THE AD-NETWORK COVERAGE (the perf
                // lever the beta75 field log named: cricinfo's
                // usestoryteller.com x42 ALLOWED requests held the tail —
                // the ad-network class Via's fuller filter set blocks and
                // the Fast preset's lists miss at host-root; the curated
                // set is FilterEngine.ADNET_HOSTS, evidence-checked against
                // the live lists 2026-12-25). NON-MAIN-FRAME only — the
                // DOCUMENT law holds (a navigation TO an ad host is the
                // user's own, never blocked here; the ad IFRAME documents
                // and every subresource on these hosts DO get the poison —
                // the beta23 failed-request law: the resource FAILS
                // instantly, ERR_CONTENT_DECODING_FAILED, and the load
                // event does not WAIT on it — THE HANGING-RESOURCE FIX for
                // the known networks). The escapes above stay whole:
                // adblock off / per-site noAds / site disabled all pass
                // before this gate. THE CONTENT-CDN LAW: the set never
                // contains the page's own CDNs (alicdn/githubassets/
                // hscicdn) — the site-break probe gates the coverage.
                FilterEngine.Type adnetType = inferType(request);
                if (!request.isForMainFrame()
                        && com.bolt.browser.adblock.FilterEngine
                                .isAdNetworkHost(reqHost)) {
                    noteNetTally(view, true, Fx.baseDomain(u.getHost()), false);
                    com.bolt.browser.util.DevLog.net(url, adnetType.name(), "block");
                    com.bolt.browser.util.VoltStats.noteBlocked(BrowserActivity.this);
                    notePageBlock(reqHost, adnetType, "");
                    return FilterEngine.blockedResponse();
                }

""",
     """                // v1.4.37-beta78 (T1) — THE ADNET CONSULT GATE IS RETIRED
                // (the beta76 over-block): the curated host-root set cut
                // CONTENT — usestoryteller.com IS the cricinfo stories
                // widget ("the stories in cricinfo did not load at all
                // with adblock on"), and the beta76 'cricinfo beats Via'
                // win was ARTIFICIAL (the stories did not load, so the
                // page finished faster — the b64 site-break lesson
                // repeated). The standard lists' own verdict rides below
                // alone; the escapes above stay whole (adblock off /
                // per-site noAds / site disabled). THE CONTENT-INTEGRITY
                // LAW: a content widget is NEVER blocked —
                // instant_load_probe_beta78 gates every future ad-network
                // addition.

""",
     "BA consult gate")

# ---------------- 4. BrowserActivity: THE GRACE FLIP RETIRED ----------------
edit(BA,
     """                // v1.4.37-beta76 (T1b) — THE LOAD-EVENT GRACE (the bounded
                // hanging-resource candidate, data-gated): after the page
                // is USABLE (the first-paint stamp) + the grace window and
                // the document is STILL LOADING, a KNOWN-AD request (the
                // ADNET set — the ad-network hosts the Fast preset's own
                // lists miss; never the page's own CDN) that consults NOW
                // gets the block — the ad tail can no longer EXTEND the
                // load window (each blocked leg fails instantly and the
                // load event stops waiting on it). THE HONEST LIMIT (named
                // for the record): an IN-FLIGHT request cannot be failed
                // from Java — the Android WebView API has no per-request
                // cancellation for null-returning interceptor consults (the
                // beta74 handback's own visibility finding) — so a hang
                // already in flight rides its own timeout; the 'ux
                // loadslow' line NAMES it and the NEXT round's data
                // decides (the brief's own law: the fix rides from the
                // loadslow data). NO stopLoading() — the b65 lesson (it
                // cuts the page's own lazy content). The grace carries the
                // ADNET gate's own backstop shape: the always-on gate above
                // already blocks these hosts at consult time, so this leg
                // holds the classifier the next round's data widens —
                // never blind.
                if (rd == null && !request.isForMainFrame()
                        && uxGraceOpen(consultTab)) {
                    if (com.bolt.browser.adblock.FilterEngine
                            .isAdNetworkHost(reqHost)) {
                        rd = "";
                        try { uxGraceNote(consultTab,
                                Fx.baseDomain(u.getHost())); } catch (Throwable ignored) {}
                    }
                }
""",
     """                // v1.4.37-beta78 (T1) — the beta76 load-event GRACE flip is
                // RETIRED with the ADNET revert: its classifier WAS the
                // over-blocked set, and the beta76 handback's own
                // dormant-analysis had already named it "no residual
                // yield" (the always-on gate answered every consult the
                // grace could ever see). The 'ux loadslow' MEASURE below
                // the surface stays — the honest instrument that names any
                // REAL hanger; only its block half died with the
                // over-block.
""",
     "BA grace flip")

# ---------------- 5. BrowserActivity: THE CONSTANTS (grace window out) ----------------
edit(BA,
     """    // the grace window (usable + this, still loading — the window in which
    // a known-ad consult gets the block so the ad tail cannot extend the
    // load event's wait) and the hang threshold (a single load-time
    // resource slower than this is a load-event WAITER — the hanging=
    // field names it; the Dhakatribune 20 s class, a 3 s+ single resource
    // on a still-loading page is a hanger for this field's purpose).
    private static final long UX_LOAD_GRACE_MS = 6000L;
    private static final long UX_HANG_MS = 3000L;""",
     """    // the hang threshold (a single load-time resource slower than this is
    // a load-event WAITER — the hanging= field names it; the Dhakatribune
    // 20 s class, a 3 s+ single resource on a still-loading page is a
    // hanger for this field's purpose). v1.4.37-beta78 (T1): the grace
    // window (UX_LOAD_GRACE_MS + uxGraceOpen/uxGraceNote + Tab.uxGraceNoted)
    // is RETIRED with the ADNET revert — the grace leg's classifier WAS
    // the over-blocked set itself.
    private static final long UX_HANG_MS = 3000L;""",
     "BA constants")

# ---------------- 6. BrowserActivity: THE GRACE METHODS RETIRED ----------------
edit(BA,
     """    /** v1.4.37-beta76 (T1b) — THE LOAD-EVENT GRACE window: is the tab's
     *  document past its USABLE point (the first-paint stamp) by the grace
     *  and STILL LOADING (no finish yet)? The window in which a KNOWN-AD
     *  consult gets the block so the ad tail cannot extend the load
     *  window (see the consult site's own comment for the honest
     *  in-flight limit). IO-thread safe (the tab's own tally monitor; the
     *  ux fields are UI-thread-stamped reads). */
    private boolean uxGraceOpen(Tab t) {
        try {
            if (t == null) return false;
            synchronized (t.netTallyMon) {
                return t.uxPaintAt > 0L && t.uxFinishAt <= 0L
                        && android.os.SystemClock.uptimeMillis()
                                - t.uxPaintAt >= UX_LOAD_GRACE_MS;
            }
        } catch (Throwable th) {
            return false;
        }
    }

    /** v1.4.37-beta76 (T1b) — the grace's own diag line (bounded: once
     *  per host per document — the noted set clears at the nav reset
     *  with the ring; capped at 32 hosts): 'ux grace block host=<base>' —
     *  the field log pairs it with the finish delta (the 'ux phases'
     *  paintToFinish) + the loadslow line. Base domains only — the
     *  no-secret-diag law. */
    private void uxGraceNote(Tab t, String base) {
        try {
            if (t == null || base == null || base.isEmpty()) return;
            boolean fire = false;
            synchronized (t.netTallyMon) {
                if (!t.uxGraceNoted.contains(base)) {
                    if (t.uxGraceNoted.size() >= 32) return;   // the bounded law
                    t.uxGraceNoted.add(base);
                    fire = true;
                }
            }
            if (fire) {
                com.bolt.browser.util.Diag.log(BrowserActivity.this,
                        "ux grace block host=" + base);
            }
        } catch (Throwable ignored) {}
    }

""",
     """    // v1.4.37-beta78 (T1) — the beta76 grace window helpers (uxGraceOpen
    // + uxGraceNote) are RETIRED with the ADNET revert (the grace's
    // classifier WAS the over-blocked set — see the UX_HANG_MS note above
    // for the full tombstone; the loadslow MEASURE stays).

""",
     "BA grace methods")

# ---------------- 7. BrowserActivity: THE NAV-RESET CLEAR RETIRED ----------------
edit(BA,
     """                        rst.netTailRing.clear();
                        // v1.4.37-beta76 (T1b) — the grace's noted-host
                        // set resets with the ring (the diag line's
                        // once-per-host guard is per-document).
                        rst.uxGraceNoted.clear();
""",
     """                        rst.netTailRing.clear();
""",
     "BA nav-reset clear")

# ---------------- 8. Tab.java: THE NOTED-SET FIELD RETIRED ----------------
edit(TAB,
     """    /** v1.4.37-beta76 (T1b) — THE LOAD-EVENT GRACE's own noted-host set
     *  (the diag line's once-per-host-per-document guard, bounded at 32;
     *  cleared with the ring at the nav reset). Base domains only — the
     *  no-secret-diag law. */
    public final java.util.HashSet<String> uxGraceNoted = new java.util.HashSet<>();
    """,
     "",
     "Tab noted-set field")

# ---------------- 9. build.gradle: THE VERSION PINS ----------------
edit(GRADLE,
     "        versionCode 224\n        versionName \"1.4.37-beta77\"",
     "        versionCode 225\n        versionName \"1.4.37-beta78\"",
     "gradle version pins")

# ---------------- 10. strings.xml: THE ABOUT ENTRY AT [0] ----------------
edit(STRS,
     "        <item>1.4.37-beta77|Tapping a Google search result",
     "        <item>1.4.37-beta78|Ad blocking was too aggressive last time: it cut real content. The related-stories sections on cricinfo (and the same class of story and recommendation widgets elsewhere) did not load at all with blocking on, which also made those pages look like they loaded twice while you waited on content that was never coming. Those content widgets are no longer force-blocked: the standard filter lists still block plain ads and trackers, but story and recommendation widgets now load with blocking on. A new content-integrity check now guards every future block-list addition so a page\\'s actual content is never cut again. The honest trade: pages that carry those widgets may take a little longer to finish, because their content actually loads now. Please report how it looks.</item>\n        <item>1.4.37-beta77|Tapping a Google search result",
     "About beta78 entry")

print()
print("beta78_edits: %d blocks landed:" % len(APPLIED))
for a in APPLIED:
    print("  - " + a)
