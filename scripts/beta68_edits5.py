#!/usr/bin/env python3
# scripts/beta68_edits5.py — BrowserActivity.java part 4: the commit
# stamp, the finish block (consult line + poll arm), the interceptor
# entry counter, the summary keys, and every dark-mutation stamp.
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

# ---- 1. onPageCommitVisible: the commit stamp ----
sub(BA,
    """            // v1.4.31 — the perf nav commit latency (onPageStarted→commit)
            try { docCommitMs = android.os.SystemClock.uptimeMillis() - docStartMs; } catch (Throwable ignored) {}""",
    """            // v1.4.31 — the perf nav commit latency (onPageStarted→commit)
            try { docCommitMs = android.os.SystemClock.uptimeMillis() - docStartMs; } catch (Throwable ignored) {}
            // v1.4.37-beta68 (T1) — the ux-nav commit stamp (the tab's
            // own field; a missing commit reads -1 in the timeline line).
            try {
                Tab uxc = tabOf(view);
                if (uxc != null) synchronized (uxc.netTallyMon) {
                    uxc.uxCommitAt = android.os.SystemClock.uptimeMillis();
                }
            } catch (Throwable ignored) {}""")

# ---- 2. onPageFinished: the finish stamp + the consult line + the poll arm ----
sub(BA,
    """                        Diag.log(BrowserActivity.this, "net tally host="
                                + com.bolt.browser.util.Fx.baseDomain(
                                        com.bolt.browser.util.Fx.hostOf(url == null ? "" : url))
                                + " blocked=" + nb
                                + " allowed=" + na
                                + " bytesBlocked=" + (nb * 48L) + "KB(est)");
                    } catch (Throwable ignored) {}""",
    """                        Diag.log(BrowserActivity.this, "net tally host="
                                + com.bolt.browser.util.Fx.baseDomain(
                                        com.bolt.browser.util.Fx.hostOf(url == null ? "" : url))
                                + " blocked=" + nb
                                + " allowed=" + na
                                + " bytesBlocked=" + (nb * 48L) + "KB(est)");
                        // v1.4.37-beta68 (T2) — THE RAW CONSULT LINE (the
                        // 0/0-vs-bypass discriminator's own truth, beside
                        // the tally): intercepts = the RAW invocation
                        // count at the MAIN client's method ENTRY (every
                        // call, before any early return — the renderer
                        // consulted the app at all?), mainframe/sub split
                        // by isForMainFrame(); blocked/allowed ride the
                        // same tab tally above (the pairing the brief's
                        // 3-way read needs: intercepts=0 on a
                        // subresource page = the consult never fires —
                        // the SW-bypass class; intercepts>0 blocked=0 =
                        // the verdict path; intercepts>0 blocked>0 = all
                        // three work). host= is the privacy law's base
                        // domain.
                        try {
                            int ni = 0, nm = 0, nsub = 0, nb2 = 0, na2 = 0;
                            synchronized (rt.netTallyMon) {
                                ni = rt.netIntercepts; nm = rt.netMain; nsub = rt.netSub;
                                nb2 = rt.netBlocked; na2 = rt.netAllowed;
                            }
                            Diag.log(BrowserActivity.this, "net consult host="
                                    + com.bolt.browser.util.Fx.baseDomain(
                                            com.bolt.browser.util.Fx.hostOf(url == null ? "" : url))
                                    + " intercepts=" + ni
                                    + " mainframe=" + nm
                                    + " sub=" + nsub
                                    + " blocked=" + nb2 + " allowed=" + na2);
                        } catch (Throwable ignored) {}
                        // v1.4.37-beta68 (T1) — the finish stamp + the
                        // ready poll arm (the timeline emits at
                        // max(finish, last-dark) + ~400 ms; the 2 s
                        // fallback reads ready=timeout; a newer nav
                        // force-emits the supersede line at its own start).
                        try {
                            synchronized (rt.netTallyMon) {
                                rt.uxFinishAt = android.os.SystemClock.uptimeMillis();
                            }
                            uxPollReady(rt, view);
                        } catch (Throwable ignored) {}
                    } catch (Throwable ignored) {}""")

# ---- 3. shouldInterceptRequest: the RAW entry counter (T2) ----
sub(BA,
    """        public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
            try {
                Uri u = request.getUrl();""",
    """        public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
            try {
                // v1.4.37-beta68 (T2) — THE RAW CONSULT COUNTER (the
                // adblock-consult truth; additive only — counted at the
                // ENTRY, before every early return, on the IO thread
                // under the tab's own tally monitor; reset at the tab's
                // own start, emitted at its finish). intercepts=0 on a
                // subresource page names the runtime bypass (a Service
                // Worker answering fetches from its own cache — the
                // renderer never builds the request the interceptor
                // would see); intercepts>0 names the consult live and
                // the verdict/tally question the field log settles.
                try {
                    Tab ct = tabOf(view);
                    if (ct != null) synchronized (ct.netTallyMon) {
                        ct.netIntercepts++;
                        if (request.isForMainFrame()) ct.netMain++;
                        else ct.netSub++;
                    }
                } catch (Throwable ignored) {}
                Uri u = request.getUrl();""")

# ---- 4. the summary keys (uxReadyMed / uxFlashMax / uxBlockedTot) ----
sub(BA,
    """            com.bolt.browser.util.Diag.log(this,
                    com.bolt.browser.util.DiagSummary.sessionLine(kv));
            sessionStats.clear();   // the next summary covers the NEXT session
            frameSamples.clear();""",
    """            // v1.4.37-beta68 (T1) — THE REAL-IMPACT KEYS (the brief's
            // summary ask): the MEDIAN ready of the session's emitted
            // ux-nav lines (the number the owner's stopwatch actually
            // feels), the worst nav's flash count, and the session's
            // total blocked (uxFlashMax/uxBlockedTot ride sessionStats
            // at the emission; the median needs the samples).
            try {
                synchronized (uxReadyVals) {
                    if (!uxReadyVals.isEmpty()) {
                        int[] rv = new int[uxReadyVals.size()];
                        for (int i = 0; i < rv.length; i++)
                            rv[i] = uxReadyVals.get(i);
                        Integer med = com.bolt.browser.util.DiagSummary.median(rv);
                        if (med != null) kv.put("uxReadyMed", String.valueOf(med));
                    }
                }
            } catch (Throwable ignored) {}
            com.bolt.browser.util.Diag.log(this,
                    com.bolt.browser.util.DiagSummary.sessionLine(kv));
            sessionStats.clear();   // the next summary covers the NEXT session
            frameSamples.clear();
            try { synchronized (uxReadyVals) { uxReadyVals.clear(); } }
            catch (Throwable ignored) {}""")

print("PART 4-1 DONE")
