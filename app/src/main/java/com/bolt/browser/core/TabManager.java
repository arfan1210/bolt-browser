package com.bolt.browser.core;

import android.content.Context;
import android.os.Handler;
import android.os.Looper;

import com.bolt.browser.util.Fx;
import com.bolt.browser.util.Prefs;

import org.json.JSONArray;
import org.json.JSONObject;

import java.util.ArrayList;
import java.util.List;

/** Tab list + groups, per-process (incognito process has its own instance). */
public class TabManager {
    public static boolean INCOGNITO = false; // set per process

    /**
     * v1.4.37-beta15 (P7) — THE TABS-BOARD ENTRANCE FLAG (the maintainer's
     * field report: "the new tab animation only shows when opening new tab
     * using shortcut, not with the new tab button in tabs"): the tab
     * board's own new-tab doors (the dock's + pill, the card menu's New
     * tab row, the group sheet's New tab in group) create the tab and
     * finish() straight back to the browser — the tab exists, but no door
     * ever fired the entrance. The doors set this flag on the SHARED
     * per-process instance; BrowserActivity.onResume consumes it and plays
     * the same NEW_TAB bolt the shortcut owns. Volatile: set on the board's
     * UI thread, read+cleared on the browser's (same thread in practice —
     * the guard is belt only).
     */
    public volatile boolean pendingNewTabFx = false;

    private static TabManager instance;
    // v1.4.9 — THE THREAD LAW: this list is MUTATED on the UI thread
    // (open/close/drag) and READ from service threads (MediaControlService:
    // media ownership + the phoenix resurrection; Workspaces/TabSleep
    // utilities) — a plain ArrayList let a reader's iterator race a UI
    // mutation into ConcurrentModificationException, and the indexed
    // readers raced size() against get(). It is a synchronizedList now,
    // and every ITERATION — here and in the service readers — holds the
    // list's monitor: that is the documented contract of
    // Collections.synchronizedList (single calls are atomic; iteration
    // is safe ONLY under synchronized(list)).
    public final List<Tab> tabs = java.util.Collections.synchronizedList(new ArrayList<>());
    public int active = -1;
    private final Prefs prefs;
    private final android.content.Context appCtx;   // v1.3.39 (tab trash)

    // v1.3.18: debounced persistence. Structural mutations used to be the ONLY
    // save points (close/move/group), and BrowserActivity.onDestroy() was the
    // last resort — but onDestroy is NOT guaranteed when the user swipes the
    // app from recents or an OEM killer terminates the process, so anything
    // created since the last structural change (new tabs, navigation, title
    // updates) was silently lost: "open 2 new tabs, clear recents, reopen →
    // only the old tabs". Now every mutation schedules a ~600 ms debounced
    // write, and BrowserActivity.onStop() (which ALWAYS runs when the app goes
    // background, unlike onDestroy) flushes synchronously — the on-disk state
    // is at worst one second stale, no matter how the process dies.
    private final Handler saveH = new Handler(Looper.getMainLooper());
    private final Runnable saveRun = this::save;

    /** Debounced save — call on every tab-list/tab-content mutation. Multiple
     *  calls within 600 ms collapse into one disk write.
     *  v1.4.37-beta65 (leg D) — THE PARTIAL-LIST LAW: a save armed while
     *  the deferred background restore is still filling NEVER writes —
     *  the list momentarily holds only the active tab, and a flush of
     *  that snapshot would overwrite tabs.json with ONE tab (the whole
     *  background session gone). The flag holds the save; the fill's
     *  merge re-arms it once the list is whole. */
    public void scheduleSave() {
        if (INCOGNITO) return;
        if (bgRestorePending) { bgSaveHeld = true; return; }
        saveH.removeCallbacks(saveRun);
        saveH.postDelayed(saveRun, 600);
    }

    /** Immediate save — cancels any pending debounce and writes now. Call from
     *  activity onStop(): the process may be killed at any moment after the app
     *  leaves the foreground, and this is the last guaranteed hook.
     *  v1.4.37-beta17 (P5): the SYNC path — the write happens on the calling
     *  thread before this returns (the backgrounding process cannot die
     *  between the post and the write).
     *  v1.4.37-beta65 (leg D): a backgrounding mid-fill FIRST completes the
     *  deferred restore synchronously on this (main) thread — the ~200 ms
     *  parse once, against the certainty of writing a one-tab session. */
    public void flushSave() {
        if (INCOGNITO) return;
        try { completeBgRestoreNow(); } catch (Throwable ignored) {}
        saveH.removeCallbacks(saveRun);
        save(true);
    }

    // ------------------------------------------------------------ v1.4.37-beta65 (leg D)
    // THE DEFERRED ONCREATE RESTORE (the owner's 116-tab launch diet: the
    // beta4-era split still paid the FULL metadata stream on main —
    // restore=94 ms for 116 tabs at onCreate). THE LAW: the launch critical
    // path restores ONLY the active tab synchronously (its metadata + its
    // hist blob — the phoenix law holds, the first restoreHist decodes
    // exactly as before); the BACKGROUND tabs' metadata + blobs parse
    // OFF-MAIN and merge once the fill lands (behind the first paint — the
    // main thread never waits for them). THE SAVE GATE: no write can ever
    // reach tabs.json while the list is partial (scheduleSave holds the
    // debounce; flushSave completes the fill synchronously first). THE
    // NAMED TRADES: (a) the tab drawer/count read the partial list if
    // opened inside the <300 ms fill window (they pop complete when the
    // merge lands); (b) a tab created inside the window rides after the
    // merged list (order shift, nothing lost — the save gate held the
    // disk whole throughout). THE DIAG: 'launch deferred restore=<n>
    // blobs=<n> ms=<n>' names the fill when it lands.
    /** true while the deferred background restore is still filling. */
    private volatile boolean bgRestorePending = false;
    /** a save armed inside the fill window (the merge re-arms it). */
    private volatile boolean bgSaveHeld = false;
    private final Object bgRestoreLock = new Object();
    private String bgStaged;
    private int bgAIdx = -1;

    /** arm the deferred fill (constructor's staged path, aIdx >= 0 only —
     *  a missing active index keeps the old full synchronous stream). */
    private void armDeferredRestore(String staged, int aIdx) {
        bgStaged = staged;
        bgAIdx = aIdx;
        bgRestorePending = true;
        Thread fill = new Thread(() -> {
            long f0 = android.os.SystemClock.uptimeMillis();
            java.util.List<Tab> parsed = null;
            int nBlobs = 0;
            try {
                // metadata pass (ALL entries, no blobs — the live active
                // tab already carries its blob from the main pass)
                parsed = parseTabsMetadata(
                        new java.io.StringReader(staged), -1);
                // the blob pass (the beta4 lazy-fill body, now INSIDE the
                // deferred fill — one off-main thread owns both passes)
                if (parsed != null && !parsed.isEmpty()) {
                    android.util.JsonReader jr = new android.util.JsonReader(
                            new java.io.StringReader(staged));
                    jr.beginArray();
                    int i = 0;
                    while (jr.hasNext()) {
                        String hist = null;
                        jr.beginObject();
                        while (jr.hasNext()) {
                            String name = jr.nextName();
                            if ("hist".equals(name) && i != aIdx) {
                                hist = jr.nextString();
                            } else {
                                jr.skipValue();
                            }
                        }
                        jr.endObject();
                        if (hist != null && hist.length() <= 131072
                                && i < parsed.size() && parsed.get(i) != null
                                && parsed.get(i).histBlob == null) {
                            parsed.get(i).histBlob = hist;
                            nBlobs++;
                        }
                        i++;
                    }
                    jr.endArray();
                    jr.close();
                }
            } catch (Throwable ignored) {}
            final java.util.List<Tab> fp = parsed;
            final int fb = nBlobs;
            final long ms = android.os.SystemClock.uptimeMillis() - f0;
            // the perf line's blobs=/blobN= legs read these when they land
            // after the fill (an honest -1 reads earlier — the deferred
            // line carries the real numbers itself)
            try {
                blobFillMs = ms;
                blobFillN = fb;
            } catch (Throwable ignored) {}
            try {
                new Handler(Looper.getMainLooper()).post(() ->
                        postBgRestore(fp, fb, ms));
            } catch (Throwable ignored) {}
        }, "bolt-restore-fill");
        fill.setPriority(Thread.NORM_PRIORITY - 1);
        fill.start();
    }

    /** v1.4.37-beta66 — THE POSTED MERGE'S TOUCH GATE (the dropped-touch
     *  fix): the fill's arrival re-arms +300 ms while the pane reports
     *  an ACTIVE gesture (WebPool's shared latch) — the splice never
     *  lands mid-gesture. The flush path (completeBgRestoreNow) does NOT
     *  route here: a backgrounding process must complete the fill
     *  synchronously before its onStop returns (the process-death law —
     *  and a touch cannot be live while the app is leaving). Re-posts
     *  are bounded only by the gesture's own lifetime; bgRestorePending
     *  stays true throughout (the save gate holds exactly as before). */
    private void postBgRestore(java.util.List<Tab> parsed, int blobs, long ms) {
        try {
            if (com.bolt.browser.core.WebPool.isTouchActive()) {
                new Handler(Looper.getMainLooper()).postDelayed(() ->
                        postBgRestore(parsed, blobs, ms), 300L);
                return;
            }
        } catch (Throwable ignored) {}
        applyBgRestore(parsed, blobs, ms);
    }

    /** the merge (MAIN thread only — the posted fill and the synchronous
     *  flush completion both land here; the bgRestorePending guard makes
     *  the second arrival a no-op). Splices the parsed entries around the
     *  LIVE active tab (the activity already holds its object — a fresh
     *  active object would drop its in-flight state), keeps any tab
     *  created inside the window, lifts the tid sequence past every
     *  restored id, and logs the fill's own diag line. A failed fill parse
     *  (parsed=null) falls back to the synchronous main-thread parse; if
     *  THAT fails too, the save stays HELD (the disk keeps the whole last
     *  session — the partial list never reaches tabs.json). */
    private void applyBgRestore(java.util.List<Tab> parsed, int blobs, long ms) {
        // v1.4.37-beta66 — THE SPLICE'S SPIKE LINE (the dropped-touch
        //  diagnosis): the whole merge body is measured; a block longer
        //  than two frames (>32 ms) logs 'main spike=<ms> src=restore'.
        //  THE CHUNK HONESTY: the splice's shared mutation is ONE atomic
        //  swap (clear+addAll under the tabs monitor, O(n) object moves —
        //  the 117-entry field case measures in single-digit ms); the
        //  merge-build above it is pure computation over already-parsed
        //  objects. Chunking the ATOMIC swap would publish a neither-old-
        //  nor-new tabs state mid-splice (the partial-list save gate the
        //  beta65 law exists to protect) — so the measurement + the gate
        //  above are the honest implementation of the chunk ask, and the
        //  spike line names any residual cost the next field log reads.
        final long spliceT0 = android.os.SystemClock.uptimeMillis();
        synchronized (bgRestoreLock) {
            if (!bgRestorePending) return;
            java.util.List<Tab> use = parsed;
            if (use == null || use.isEmpty()) {
                // the fill's parse failed — the synchronous re-parse on main
                try {
                    use = parseTabsMetadata(
                            new java.io.StringReader(bgStaged), bgAIdx);
                } catch (Throwable ignored) { use = null; }
            }
            if (use == null || use.isEmpty()) {
                // terminal: no parse of the staged text works — the list
                // stays [active] and the save stays HELD (the disk keeps
                // the whole last session; nothing partial ever writes)
                bgRestorePending = false;
                bgSaveHeld = true;
                try {
                    com.bolt.browser.util.Diag.log(appCtx,
                            "launch deferred restore FAILED parse save=held");
                } catch (Throwable ignored) {}
                return;
            }
            try {
                Tab live = null;
                synchronized (tabs) {
                    if (active >= 0 && active < tabs.size()) live = tabs.get(active);
                }
                long liveTid = live == null ? -1L : live.tid;
                java.util.List<Tab> merged = new ArrayList<>();
                long maxTid = 0L;
                int slot = -1;
                for (Tab t : use) {
                    if (t == null) continue;
                    if (t.tid > maxTid) maxTid = t.tid;
                    if (live != null && liveTid > 0 && t.tid == liveTid) {
                        merged.add(live);   // the LIVE object keeps its slot
                        slot = merged.size() - 1;
                    } else {
                        merged.add(t);
                    }
                }
                if (live != null && slot < 0) { merged.add(live); slot = merged.size() - 1; }
                // tabs created inside the fill window (new tids) ride after
                synchronized (tabs) {
                    for (int i = 0; i < tabs.size(); i++) {
                        Tab t = tabs.get(i);
                        if (t == null || t == live) continue;
                        boolean known = false;
                        for (Tab p : merged) {
                            if (p != null && p.tid == t.tid) { known = true; break; }
                        }
                        if (!known) merged.add(t);
                    }
                }
                synchronized (tabs) {
                    tabs.clear();
                    tabs.addAll(merged);
                }
                if (slot >= 0) active = slot;
                if (maxTid > 0) Tab.bumpTidSeq(maxTid);
                bgRestorePending = false;
                try {
                    com.bolt.browser.util.Diag.log(appCtx, "launch deferred restore="
                            + merged.size() + " blobs=" + blobs + " ms=" + ms);
                } catch (Throwable ignored) {}
            } catch (Throwable t) {
                // the splice itself failed (an OOM-class event): the same
                // terminal as the parse failure — the save stays held
                bgRestorePending = false;
                bgSaveHeld = true;
                try {
                    com.bolt.browser.util.Diag.log(appCtx,
                            "launch deferred restore FAILED merge save=held");
                } catch (Throwable ignored) {}
                return;
            }
            if (bgSaveHeld) {
                bgSaveHeld = false;
                scheduleSave();
            }
        }
        try {
            final long spliceMs = android.os.SystemClock.uptimeMillis() - spliceT0;
            if (spliceMs > 32L) {
                com.bolt.browser.util.Diag.log(appCtx,
                        "main spike=" + spliceMs + " src=restore");
            }
        } catch (Throwable ignored) {}
    }

    /** the flushSave completion leg: the remaining fill runs SYNCHRONOUSLY
     *  on the calling (main) thread — a backgrounding mid-fill must never
     *  write a partial session, and it must not DEADLINE either (the
     *  backgrounding process may die the moment onStop returns). */
    private void completeBgRestoreNow() {
        if (!bgRestorePending || bgStaged == null) return;
        long t0 = android.os.SystemClock.uptimeMillis();
        java.util.List<Tab> parsed = null;
        try {
            parsed = parseTabsMetadata(
                    new java.io.StringReader(bgStaged), bgAIdx);
        } catch (Throwable ignored) {}
        applyBgRestore(parsed, 0,
                android.os.SystemClock.uptimeMillis() - t0);
    }

    private TabManager(Context c) {
        appCtx = c.getApplicationContext();
        prefs = Prefs.get(c);
        long maxTid = 0L;   // v1.4.8: lift the tid sequence past every
        if (!INCOGNITO && prefs.restoreTabs()) {
            // v1.4.37-beta4 (P7) — THE LAUNCH-LAW RESTORE. THE CORPSE: the
            // whole tabs.json (73 tabs x up-to-128 KB hist blobs) read +
            // JSON-parsed + every blob STRING MATERIALIZED on the MAIN
            // thread at onCreate (perf launch ms=1930). THE SPLIT: the
            // staged text reads OFF-main from BoltApp.onCreate; the main
            // pass STREAMS metadata (org.json JsonReader, skipValue per
            // hist — the ACTIVE tab keeps its synchronous blob so the
            // first restore never degrades) and the blobs fill LAZILY
            // off-main (each blob stays a string until restoreHist needs
            // it — the decode timing is unchanged). The legacy
            // Fx.readJsonArray path is the fallback for anything the
            // streaming pass cannot parse.
            // v1.4.37-beta65 (leg D) — THE DEFERRED MAIN PASS: when the
            // active index is KNOWN (the normal staged restore), the main
            // pass parses ONLY the active entry (its metadata + its blob —
            // the phoenix law; ~1-5 ms against the 94 ms the full stream
            // cost the owner's 116-tab launch) and armDeferredRestore owns
            // the background tabs' metadata + blobs off-main, merging
            // behind the first paint (see the leg-D block above). The
            // tid sequence is lifted from the staged text's own "tid":
            // numbers (a cheap scan — a tab created inside the fill
            // window must never collide with a background id).
            long t0 = android.os.SystemClock.uptimeMillis();
            int aIdx = -1;
            String staged = null;
            boolean fromStaged = false;
            try {
                try {
                    warmLatch.await(2000, java.util.concurrent.TimeUnit.MILLISECONDS);
                } catch (Throwable ignored) {}
                aIdx = parseActiveIdx(stagedActive);
                staged = stagedTabs;
                java.util.List<Tab> activeOnly = null;
                if (staged != null && staged.length() > 0 && aIdx >= 0) {
                    // the active-only pass (the leg-D fast path)
                    try {
                        activeOnly = parseTabsMetadata(
                                new java.io.StringReader(staged), aIdx, true);
                    } catch (Throwable ignored) { activeOnly = null; }
                }
                if (activeOnly != null && !activeOnly.isEmpty()) {
                    tabs.addAll(activeOnly);
                    fromStaged = true;
                    // lift the tid sequence from the staged text's own ids
                    // (the fill's merge bumps again — idempotent, monotonic)
                    try {
                        java.util.regex.Matcher tm = java.util.regex.Pattern
                                .compile("\"tid\":(\\d+)").matcher(staged);
                        while (tm.find()) {
                            try {
                                long v = Long.parseLong(tm.group(1));
                                if (v > maxTid) maxTid = v;
                            } catch (Throwable ignored) {}
                        }
                    } catch (Throwable ignored) {}
                    try { armDeferredRestore(staged, aIdx); } catch (Throwable ignored) {}
                } else if (staged != null && staged.length() > 0) {
                    try {
                        java.util.List<Tab> parsed =
                                parseTabsMetadata(new java.io.StringReader(staged), aIdx);
                        if (!parsed.isEmpty()) {
                            tabs.addAll(parsed);
                            fromStaged = true;
                        }
                    } catch (Throwable pe) {
                        tabs.clear();   // the streaming pass failed — the legacy path owns it
                    }
                }
                if (!fromStaged) {
                    JSONArray a = Fx.readJsonArray(File_(c, "tabs.json"));
                    for (int i = 0; i < a.length(); i++) {   // restored id (Tab.bumpTidSeq)
                        JSONObject o = a.optJSONObject(i);
                        if (o == null) continue;
                        Tab t = tabFromJson(o, aIdx == i);
                        if (t.tid > maxTid) maxTid = t.tid;
                        tabs.add(t);
                    }
                } else {
                    for (Tab t : tabs) if (t.tid > maxTid) maxTid = t.tid;
                }
                if (aIdx >= 0 && aIdx < tabs.size()) active = aIdx;
            } catch (Throwable ignored) {}
            if (!fromStaged) {
                try {
                    String ai = Fx.readText(File_(c, "tabs_active.json"));
                    int aIdx2 = ai == null ? -1 : Integer.parseInt(ai.trim());
                    if (aIdx2 >= 0 && aIdx2 < tabs.size()) active = aIdx2;
                } catch (Throwable ignored) {}
            }
            restoreMs = android.os.SystemClock.uptimeMillis() - t0;
            if (fromStaged && staged != null && !bgRestorePending) {
                // v1.4.37-beta4 (P7) — THE LAZY BLOB FILL (off-main): every
                // non-active tab's hist string lands in its Tab as the
                // background pass reaches it; the blob stays a string
                // until Tab.restoreHist decodes it (the timing unchanged).
                final String st = staged;
                final int skipIdx = aIdx;
                final java.util.List<Tab> tabRefs = new ArrayList<>(tabs);
                Thread blobThread = new Thread(() -> {
                    long b0 = android.os.SystemClock.uptimeMillis();
                    int n = 0;
                    try {
                        android.util.JsonReader jr = new android.util.JsonReader(
                                new java.io.StringReader(st));
                        jr.beginArray();
                        int i = 0;
                        while (jr.hasNext()) {
                            String hist = null;
                            jr.beginObject();
                            while (jr.hasNext()) {
                                String name = jr.nextName();
                                if ("hist".equals(name) && i != skipIdx) {
                                    hist = jr.nextString();
                                } else {
                                    jr.skipValue();
                                }
                            }
                            jr.endObject();
                            if (hist != null && hist.length() <= 131072
                                    && i < tabRefs.size()) {
                                Tab t = tabRefs.get(i);
                                if (t != null && t.histBlob == null) {
                                    t.histBlob = hist;
                                    n++;
                                }
                            }
                            i++;
                        }
                        jr.endArray();
                        jr.close();
                    } catch (Throwable ignored) {}
                    blobFillMs = android.os.SystemClock.uptimeMillis() - b0;
                    blobFillN = n;
                }, "bolt-hist-fill");
                blobThread.setPriority(Thread.NORM_PRIORITY - 1);
                blobThread.start();
            }
        }
        if (tabs.isEmpty()) tabs.add(new Tab());
        if (active < 0) active = tabs.size() - 1;
        if (maxTid > 0) Tab.bumpTidSeq(maxTid);   // v1.4.8: identity continuity
    }

    /** v1.4.37-beta4 (P7) — the restore's launch-law numbers (the perf
     *  launch breakdown diag). */
    public static volatile long restoreMs = -1;
    public static volatile long blobFillMs = -1;
    public static volatile int blobFillN = 0;

    /** one Tab from its legacy JSONObject form (the fallback path's
     *  row — the streaming parser shares the field semantics). */
    private static Tab tabFromJson(JSONObject o, boolean isActive) {
        Tab t = new Tab();
        // v1.4.8: keep the persisted tab id (the anchor keys reference it);
        // legacy saves without one keep the constructor's fresh assignment
        long rtid = o.optLong("tid", 0L);
        if (rtid > 0) t.tid = rtid;
        t.isHome = o.optBoolean("home", true);
        t.url = o.optString("url", "");
        t.title = o.optString("title", "");
        t.groupId = o.optLong("group", 0);
        // v1.3.31: sort keys ("ca" = created, "lv" = last visited);
        // legacy saves carry neither and keep 0 (list order breaks ties)
        t.createdAt = o.optLong("ca", 0L);
        t.lastVisitedAt = o.optLong("lv", 0L);
        // v1.3.88 — DOWNLOAD-STRAND HEAL (see the streaming parser)
        String dlu = o.optString("dlu", "");
        String dlf = o.optString("dlf", "");
        if (!dlu.isEmpty() && !dlf.isEmpty() && dlu.equals(t.url)) {
            t.url = dlf;
        }
        // v1.4.21 — the cold-start half of BACK-HISTORY SURVIVAL (the
        // active tab keeps its synchronous blob — the P7 law)
        String hb = o.optString("hist", null);
        if (hb != null && hb.length() <= 131072 && isActive) t.histBlob = hb;
        // v1.4.37-beta2 (P9) — the spawned-child relationship rides
        // tabs.json (a restored child still knows its opener + spawn)
        long op = o.optLong("op", 0L);
        if (op > 0) t.openerTid = op;
        t.spawnedWithUrl = o.optBoolean("sw", false);
        // v1.4.37-beta34 (P6) — the container id rides tabs.json (the
        // profile itself persists in the WebView's data dir)
        int pid = o.optInt("pid", 0);
        if (pid > 0) t.profileId = pid;
        // v1.4.37-beta104 (A1/A2) — persistent container profile identity
        String cpn = o.optString("cpn", "");
        if (cpn.startsWith(Tab.CONTAINER_PROFILE_PREFIX) && cpn.length() <= 128) {
            t.containerProfile = cpn;
        }
        healBlankHome(t);
        return t;
    }

    /** v1.4.37-beta86 (P0-5) — THE BLANK-HOME RESTORE HEAL (the owner's
     *  beta85 field read: "blank home tabs turning about:blank after
     *  restart"): a saved entry that claims to be a WEB tab at about:blank
     *  (or an empty url) is not a real browsing tab — it is the phoenix
     *  corpse (a headless media web's index went stale across the
     *  deferred-restore splice and its about:blank page-start PERSISTED
     *  into whatever home tab sat at that position; the write path itself
     *  is fixed at the service this round). Tabs.json entries saved by the
     *  pre-fix builds heal HERE: the tab returns to the home view (its
     *  shortcuts + wallpaper + everything the owner lost), url empty —
     *  the exact "restore the home view properly on restore/restart" ask.
     *  A REAL web tab never holds url=about:blank (navigations always
     *  carry a real http(s) URL; about:blank is only ever a headless
     *  give-up load), so the heal cannot swallow a genuine page. */
    private static void healBlankHome(Tab t) {
        try {
            if (t == null || t.isHome) return;
            String u = t.url == null ? "" : t.url.trim();
            if (u.isEmpty() || "about:blank".equals(u)) {
                t.isHome = true;
                t.url = "";
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta4 (P7) — THE STREAMING METADATA PASS: the whole file
     *  tokenized on the fly; every "hist" value SKIPPED (skipValue scans
     *  the string without materializing it) except the ACTIVE tab's —
     *  73 blobs never copy on main. The dl-strand heal + the tid/child
     *  laws ride unchanged. Throws on any structural surprise (the
     *  legacy path owns the file then). */
    private static java.util.List<Tab> parseTabsMetadata(java.io.Reader r,
            int activeIdx) throws Exception {
        return parseTabsMetadata(r, activeIdx, false);
    }

    /** v1.4.37-beta65 (leg D) — the 3-arg form: activeOnly=true parses
     *  ONLY the activeIdx entry (the whole-object skipValue for every
     *  other entry — the ~1-5 ms main pass of the deferred restore); the
     *  2-arg form (the full stream) is byte-identical to the beta4 body. */
    private static java.util.List<Tab> parseTabsMetadata(java.io.Reader r,
            int activeIdx, boolean activeOnly) throws Exception {
        java.util.List<Tab> out = new ArrayList<>();
        android.util.JsonReader jr = new android.util.JsonReader(r);
        jr.setLenient(true);
        jr.beginArray();
        int i = 0;
        while (jr.hasNext()) {
            if (activeOnly && i != activeIdx) {
                // the deferred main pass: everything but the active entry
                // skips at the object level (no field reads, no copies)
                jr.skipValue();
                i++;
                continue;
            }
            Tab t = new Tab();
            String dlu = "", dlf = "";
            jr.beginObject();
            while (jr.hasNext()) {
                String name = jr.nextName();
                switch (name) {
                    case "tid": {
                        long rtid = jr.nextLong();
                        if (rtid > 0) t.tid = rtid;
                        break;
                    }
                    case "home": t.isHome = jr.nextBoolean(); break;
                    case "url": t.url = jr.nextString(); break;
                    case "title": t.title = jr.nextString(); break;
                    case "group": t.groupId = jr.nextLong(); break;
                    case "ca": t.createdAt = jr.nextLong(); break;
                    case "lv": t.lastVisitedAt = jr.nextLong(); break;
                    case "dlu": dlu = jr.nextString(); break;
                    case "dlf": dlf = jr.nextString(); break;
                    case "hist":
                        if (i == activeIdx) {
                            String hb = jr.nextString();
                            if (hb.length() <= 131072) t.histBlob = hb;
                        } else {
                            jr.skipValue();   // the launch law: no blob copies on main
                        }
                        break;
                    case "op": {
                        long op = jr.nextLong();
                        if (op > 0) t.openerTid = op;
                        break;
                    }
                    case "sw": t.spawnedWithUrl = jr.nextBoolean(); break;
                    case "pid": {
                        // v1.4.37-beta34 (P6) — the container id rides the
                        // streaming pass too
                        int p = jr.nextInt();
                        if (p > 0) t.profileId = p;
                        break;
                    }
                    case "cpn": {
                        // v1.4.37-beta104 (A1/A2) — persistent profile identity
                        String cp = jr.nextString();
                        if (cp.startsWith(Tab.CONTAINER_PROFILE_PREFIX)
                                && cp.length() <= 128) {
                            t.containerProfile = cp;
                        }
                        break;
                    }
                    default: jr.skipValue();
                }
            }
            jr.endObject();
            if (!dlu.isEmpty() && !dlf.isEmpty() && dlu.equals(t.url)) {
                t.url = dlf;   // v1.3.88 — the download-strand heal
            }
            healBlankHome(t);   // beta86 P0-5: the phoenix's about:blank corpse heals to home
            out.add(t);
            i++;
        }
        jr.endArray();
        jr.close();
        return out;
    }

    private static int parseActiveIdx(String s) {
        try {
            if (s == null) return -1;
            int v = Integer.parseInt(s.trim());
            return v >= 0 ? v : -1;
        } catch (Throwable t) {
            return -1;
        }
    }

    // ------------------------------------------------------ v1.4.37-beta4 (P7) the warm staging
    //
    // BoltApp.onCreate posts tabs.json's READ on a worker BEFORE the
    // browser activity exists; by the time the activity's onCreate
    // reaches TabManager.get() the text is staged and the main thread
    // only STREAMS metadata. The synchronous fallback (a staging miss)
    // reads on main but still skips every non-active blob.

    private static volatile String stagedTabs = null;
    private static volatile String stagedActive = null;
    private static final java.util.concurrent.CountDownLatch warmLatch =
            new java.util.concurrent.CountDownLatch(1);

    /** stage tabs.json's TEXT off-main (called from BoltApp.onCreate;
     *  the constructor awaits the latch briefly). */
    public static void warmAsync(Context c) {
        if (INCOGNITO) {
            warmLatch.countDown();
            return;
        }
        Thread tw = new Thread(() -> {
            try {
                stagedActive = Fx.readText(File_(c, "tabs_active.json"));
                stagedTabs = Fx.readText(File_(c, "tabs.json"));
            } catch (Throwable ignored) {}
            warmLatch.countDown();
        }, "bolt-tabs-warm");
        tw.setPriority(Thread.NORM_PRIORITY);
        tw.start();
    }

    private static java.io.File File_(Context c, String n) {
        return new java.io.File(c.getFilesDir(), n);
    }

    public static synchronized TabManager get(Context c) {
        if (instance == null) instance = new TabManager(c.getApplicationContext());
        return instance;
    }

    /** v1.4.37-beta105 (P2) — the live manager WITHOUT constructing one (a
     *  background sweep may ask who is live; it must never build the
     *  manager on its own thread). */
    public static TabManager peek() {
        return instance;
    }

    public Tab current() {
        synchronized (tabs) {
            if (tabs.isEmpty()) {
                tabs.add(new Tab());
                active = 0;
            }
            if (active < 0 || active >= tabs.size()) active = tabs.size() - 1;
            return tabs.get(active);
        }
    }

    public Tab addTab(Tab t) {
        synchronized (tabs) {
            tabs.add(t);
            active = tabs.size() - 1;
        }
        scheduleSave();
        return t;
    }

    public Tab newTabAt(int pos) {
        Tab t = new Tab();
        synchronized (tabs) {
            tabs.add(Math.max(0, Math.min(tabs.size(), pos)), t);
        }
        scheduleSave();
        return t;
    }

    /**
     * v1.4.37-beta12 (P5) — THE GROUP-SEEDED HOME TAB (one memory, every
     * door): a fresh home tab seeded INTO the folder (the id set BEFORE
     * the save — the one-memory law) and landed right AFTER the folder's
     * LAST member, made ACTIVE (the v1.4.37-beta10 P4 newTabInGroup law;
     * the browser-side long-press shortcut rides this now, default ON).
     */
    public Tab addTabInGroup(long gid) {
        Tab n = new Tab();
        synchronized (tabs) {
            n.groupId = gid;
            int insertAt = tabs.size();
            for (int i = tabs.size() - 1; i >= 0; i--) {
                if (tabs.get(i).groupId == gid) { insertAt = i + 1; break; }
            }
            tabs.add(insertAt, n);
            active = tabs.indexOf(n);
        }
        save();
        return n;
    }

    /**
     * v1.4.37-beta12 (P5) — THE DUPLICATE LAW (one memory, every door):
     * the quick settings' Duplicate tile AND the switcher's per-card
     * duplicate BOTH ride this handler. When [joinGroup] is on AND the
     * source is a folder member, the copy is seeded with the folder id
     * BEFORE the save and lands right AFTER the folder's LAST member
     * (the reading-order law); otherwise it lands right beside its
     * source as a loose tab (the historical behavior). The copy becomes
     * the ACTIVE tab; the save commits once.
     */
    public Tab duplicate(Tab src, boolean joinGroup) {
        if (src == null) return null;
        Tab n = new Tab();
        n.isHome = src.isHome;
        n.url = src.url;
        n.title = src.title;
        synchronized (tabs) {
            if (joinGroup && src.groupId != 0) {
                n.groupId = src.groupId;
                int insertAt = tabs.size();
                for (int i = tabs.size() - 1; i >= 0; i--) {
                    if (tabs.get(i).groupId == src.groupId) { insertAt = i + 1; break; }
                }
                tabs.add(insertAt, n);
            } else {
                int idx = tabs.indexOf(src);
                tabs.add(idx >= 0 ? idx + 1 : tabs.size(), n);
            }
            active = tabs.indexOf(n);
        }
        save();
        return n;
    }

    public void close(int idx) {
        close(idx, false);
    }

    /** v1.4.37-beta105 (P2) — THE CLOSE LAW. [keepIdentity] = true for the
     *  ONE caller that closes tabs which are not being closed for good: the
     *  workspace switch (WorkspacesActivity saves the live tree into the
     *  space's record FIRST, then empties the live list through here — those
     *  tabs keep their container identities). Every other close — the X, the
     *  swipe, close-others, close-group, the session "replace" restore — is
     *  final: a container tab's profile is reclaimed AT ONCE
     *  (Tab.reclaimContainerProfile: the dir gone, the slot freed, the
     *  `container close …` diag line). */
    public void close(int idx, boolean keepIdentity) {
        Tab t;
        // v1.4.37-beta21 (P4, serial audit) — THE ACTIVE-SAME-OBJECT LAW
        // (close edition): closing a tab BEFORE the active one shifts
        // every later tab left, but the old clamp only bounded `active` —
        // it never re-resolved it, so the user's current tab silently
        // became the one AFTER it (swipe away tab 2 while on tab 5 -> the
        // old tab 6 opened on return). The file's own reResolveActive —
        // honored by every move path since v1.4.5 — now rides close too.
        Tab wasActive = null;
        synchronized (tabs) {
            if (idx < 0 || idx >= tabs.size()) return;
            if (active >= 0 && active < tabs.size()) wasActive = tabs.get(active);
            t = tabs.remove(idx);
        }
        // v1.3.39 TAB TRASH (menu-3 #7, default on): the closed tab drops
        // into the 7-day bin before its WebView dies.
        // v1.4.37-beta17 (P5): the write rides the trash's own IO thread —
        // one read+prune+write per entry, OFF the UI thread.
        try { com.bolt.browser.util.TabTrash.onClose(appCtx, t); } catch (Throwable ignored) {}
        // v1.4.37-beta18 (P3) — THE GROUP-RESIDUE SWEEP (the maintainer's
        // report: "close tabs does not delete the tab groups"): the
        // closed tab was its folder's LAST member -> the folder is deleted
        // with it (a deliberately-CREATED empty folder survives — it never
        // carried the closed tab's id)
        if (t.groupId != 0) {
            java.util.List<Tab> one = new java.util.ArrayList<>(1);
            one.add(t);
            pruneGroupsOf(one);
        }
        // v1.3.36 — remember the closed tab for UNDO (the snackbar's
        // action): the WebView is destroyed below, so reopening re-builds it
        // from the tab's url (exactly like a process-death restore).
        if (keepIdentity) {
            // v1.4.37-beta105 (P2) — a saved-space close is NOT a user close:
            // nothing is undoable across a workspace switch (an undo here
            // would re-insert another space's tab into the new one — and,
            // under the close law, re-identify its container over that
            // space's own slot mapping).
            lastClosed = null;
            lastClosedAt = -1;
        } else {
            lastClosed = t;
            lastClosedAt = idx;
            lastClosedTime = android.os.SystemClock.elapsedRealtime();
        }
        if (t.web != null) {
            // the media service must drop this tab as its playback target
            // before the WebView dies, or its notification would linger in
            // "playing" state with nothing left to control (v1.3.13)
            try { com.bolt.browser.media.MediaControlService.onTabGone(null, idx); }
            catch (Throwable ignored) {}
            t.web.stopLoading();
            t.web.loadUrl("about:blank");
            // v1.3.19: background tabs are detached (and crashed tabs may have
            // no parent at all) — the unguarded cast+call NPE'd exactly there
            if (t.web.getParent() instanceof android.view.ViewGroup)
                ((android.view.ViewGroup) t.web.getParent()).removeView(t.web);
            t.web.destroy();
        }
        // v1.4.37-beta105 (P2) — THE CLOSE LAW: the WebView is dead above, so
        // the profile may go now. A saved-space close keeps its identity
        // (logged, so a field log can tell the two apart).
        try {
            if (t.profileId > 0 && t.containerProfile != null
                    && t.containerProfile.startsWith(Tab.CONTAINER_PROFILE_PREFIX)) {
                if (keepIdentity) {
                    com.bolt.browser.util.Diag.log(appCtx, "container close n=" + t.profileId
                            + " profile=" + t.containerProfile
                            + " delete=0 freedBytes=0 kept=1");
                } else {
                    Tab.reclaimContainerProfile(appCtx, t.profileId,
                            t.containerProfile, "close");
                }
            }
        } catch (Throwable ignored) {}
        synchronized (tabs) {
            if (active >= tabs.size()) active = tabs.size() - 1;
            if (active < 0) active = 0;
            reResolveActive(wasActive);
        }
        save();
    }

    // ---------------- v1.3.36 undo-close ----------------

    /** the most recently closed tab (kept for the undo snackbar; the
     *  WebView is already destroyed — reopen rebuilds it from t.url). */
    public Tab lastClosed;
    /** the list index the closed tab had (reinsertion point). */
    public int lastClosedAt = -1;
    /** elapsed-realtime of the close; undo is offered for ~8 s only. */
    public long lastClosedTime;

    /** true when the undo snackbar still has something valid to restore. */
    public boolean undoAvailable() {
        return lastClosed != null && !tabs.contains(lastClosed)
                && android.os.SystemClock.elapsedRealtime() - lastClosedTime < 8000L;
    }

    /** re-insert the last closed tab at its old position and return it
     *  (null when nothing undoable is pending). */
    public Tab reopenLast() {
        if (!undoAvailable()) return null;
        Tab t = lastClosed;
        // the destroyed WebView must never be reused — null it so showTab
        // builds a fresh one and reloads the page
        t.web = null;
        t.homeView = null;
        // v1.4.37-beta105 (P2) — THE CLOSE LAW, UNDO EDITION: the closed
        // container's profile was reclaimed at close (it may still be mid-
        // delete on the reclaim thread), so the restored tab NEVER rides the
        // old name — it gets a BRAND-NEW, empty identity on its slot (the
        // honest toast says the logins are gone). When another tab took the
        // slot meanwhile, the restored tab joins that container instead
        // (the shared-slot law) — a slot's mapping is never clobbered.
        boolean freshJar = false;
        try {
            if (t.profileId > 0 && t.containerProfile != null
                    && t.containerProfile.startsWith(Tab.CONTAINER_PROFILE_PREFIX)) {
                int others = 0;
                synchronized (tabs) {
                    for (Tab o : tabs) {
                        if (o != null && o != t && o.profileId == t.profileId) others++;
                    }
                }
                // (a cv2 name is re-identified whatever this WebView build
                // supports — the name is the tab's identity; on a build
                // without MULTI_PROFILE nothing reads it, but a deleted
                // name is never re-ridden either)
                if (others == 0) {
                    String fresh = Tab.allocContainerProfileName(appCtx, t.profileId);
                    if (fresh != null && fresh.startsWith(Tab.CONTAINER_PROFILE_PREFIX)) {
                        t.containerProfile = fresh;
                        freshJar = true;
                    }
                } else if (others > 0) {
                    String cur = Tab.containerProfileName(appCtx, t.profileId);
                    if (cur != null && cur.startsWith(Tab.CONTAINER_PROFILE_PREFIX)) {
                        t.containerProfile = cur;
                    }
                }
            }
        } catch (Throwable ignored) {}
        int at;
        synchronized (tabs) {
            at = Math.max(0, Math.min(tabs.size(), lastClosedAt));
            tabs.add(at, t);
            active = at;
        }
        lastClosed = null;
        lastClosedAt = -1;
        scheduleSave();
        if (freshJar) {
            try {
                com.bolt.browser.util.Diag.log(appCtx, "container undo n=" + t.profileId
                        + " profile=" + t.containerProfile + " jar=fresh");
                com.bolt.browser.util.Fx.toast(appCtx, "Container " + t.profileId
                        + " restored — closed containers lose their logins;"
                        + " this one starts with a fresh cookie jar");
            } catch (Throwable ignored) {}
        }
        return t;
    }

    public void move(int from, int to) {
        synchronized (tabs) {
            if (from < 0 || from >= tabs.size() || to < 0 || to >= tabs.size() || from == to) return;
            Tab wasActive = (active >= 0 && active < tabs.size()) ? tabs.get(active) : null;
            Tab t = tabs.remove(from);
            tabs.add(to, t);
            reResolveActive(wasActive);   // v1.4.5: same tab stays active
        }
        save();
    }

    public void save() {
        // v1.4.37-beta17 (P5) — THE OFF-MAIN SAVE LAW: the corpse was the
        // whole save riding the UI thread — a 77-tab session serialized
        // ~1MB of JSON and took a full write+fd.sync() per debounced
        // navigation save, per drag-commit and per tab close ON MAIN (the
        // "sites feel sluggish while loading" field read). THE SPLIT: the
        // ONE WebView-owned step (the awake tabs' saveState capture — the
        // UI thread owns WebView methods, the v1.4.21 law) stays on main;
        // the serialize + atomic write + fsync rides the single-thread
        // tabs-io executor (last-submitted snapshot lands last — one
        // writer, ordered, no torn tabs.json). flushSave() (onStop — the
        // process may die right after) keeps the SYNCHRONOUS path.
        save(false);
    }

    /** [sync] writes inline on the CALLING thread (onStop's flushSave —
     *  the one caller that must not return before the bytes are on disk). */
    private void save(boolean sync) {
        if (INCOGNITO) return; // never persist incognito tabs
        try {
            boolean onMain = android.os.Looper.myLooper() == android.os.Looper.getMainLooper();
            if (onMain) {
                synchronized (tabs) {
                    for (Tab t : tabs) {
                        // v1.4.21 — BACK-HISTORY SURVIVAL: an AWAKE tab
                        // refreshes its saveState capture NOW (a sleeping
                        // tab's was captured at its sleep) so tabs.json
                        // always carries a FRESH history blob.
                        if (t.web != null && !t.isHome) {
                            try { t.saveHist(t.web); } catch (Throwable ignored) {}
                        }
                    }
                }
            }
            if (sync || !onMain) {
                saveIo();
            } else {
                IO_EXEC.execute(this::saveIo);
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta106 (P1.5) — THE SESSION'S HISTORY-BLOB TOTAL: the
     *  saved "hist" strings together stay <= 4 MB. Over it, the LEAST
     *  recently visited tab's blob leaves the FILE first (oldest first —
     * the live tab keeps its in-memory history; its restore degrades to a
     *  plain load of the current URL, the standing fat-history law). */
    public static final long HIST_TOTAL_CAP = 4L * 1024 * 1024;

    public static void capHistBlobs(JSONArray a) {
        try {
            long total = 0L;
            for (int i = 0; i < a.length(); i++) {
                JSONObject o = a.optJSONObject(i);
                if (o == null) continue;
                String h = o.optString("hist", "");
                total += h.length();
            }
            while (total > HIST_TOTAL_CAP) {
                int victim = -1;
                long oldest = Long.MAX_VALUE;
                for (int i = 0; i < a.length(); i++) {
                    JSONObject o = a.optJSONObject(i);
                    if (o == null || !o.has("hist")) continue;
                    long at = o.optLong("lv", o.optLong("ca", 0L));
                    if (at < oldest) { oldest = at; victim = i; }
                }
                if (victim < 0) break;
                JSONObject o = a.optJSONObject(victim);
                total -= o.optString("hist", "").length();
                o.remove("hist");
            }
        } catch (Throwable ignored) {}
    }

    /** the serialize + write itself — pure Java + file IO, safe on any
     *  thread (the tabs monitor owns the list read; the WebView was
     *  never touched here). */
    private void saveIo() {
        try {
            JSONArray a = new JSONArray();
            synchronized (tabs) {
                // v1.3.18: persist EVERY tab — including pure home/new-tab
                // pages (the "open 2 new tabs, close via recents, reopen →
                // tabs gone" corpse; a freshly opened tab IS a home tab).
                for (Tab t : tabs) {
                    JSONObject o = t.toJson();
                    // v1.3.27: playing-media tabs persist a YouTube resume point
                    try { o.put("url", resumeUrl(t)); } catch (Throwable ignored) {}
                    a.put(o);
                }
                capHistBlobs(a);
            }
            Fx.writeJsonArray(new java.io.File(prefs.filesDir(), "tabs.json"), a);
            // v1.4.37-beta21 (P4, serial audit) — the active index rides
            // the tabs monitor now: it is written under the same lock the
            // UI thread writes it with (the old unlocked read on the
            // tabs-io thread could persist a stale index and restore the
            // wrong current tab on relaunch).
            int activeSnapshot;
            synchronized (tabs) {
                activeSnapshot = active;
            }
            Fx.writeText(new java.io.File(prefs.filesDir(), "tabs_active.json"),
                    String.valueOf(activeSnapshot));
        } catch (Throwable ignored) {}
    }

    /** the single tabs-io writer (ordered writes, one fsync at a time —
     *  never on the UI thread since v1.4.37-beta17). */
    private static final java.util.concurrent.ExecutorService IO_EXEC =
            java.util.concurrent.Executors.newSingleThreadExecutor(r -> {
                Thread t = new Thread(r, "tabs-io");
                t.setDaemon(true);
                return t;
            });

    /** v1.3.31 — the tabs the SWITCHER shows, in the user's chosen sort.
     *  tm.tabs order stays the real (manual/drag) order — the sort is purely
     *  presentational, so dragging still edits the underlying list.
     *  0 = manual (list order), 1 = newest opened first, 2 = last visited
     *  first. Stable sort with the list index as the final tiebreaker so
     *  legacy tabs (timestamp 0) keep their relative order. */
    public List<Tab> sortedForDisplay(int sortMode) {
        synchronized (tabs) {
        List<Tab> out = new ArrayList<>(tabs);
        if (sortMode == 1 || sortMode == 2) {
            final boolean byVisit = sortMode == 2;
            java.util.Collections.sort(out, (a, b) -> {
                long ta = byVisit ? a.lastVisitedAt : a.createdAt;
                long tb = byVisit ? b.lastVisitedAt : b.createdAt;
                if (ta != tb) return ta > tb ? -1 : 1;      // DESC: newest first
                return Integer.compare(tabs.indexOf(a), tabs.indexOf(b));
            });
        }
        return out;
        }
    }

    /** v1.3.27 — the URL a tab persists: for a tab holding media (playing OR
     *  paused) on a YouTube watch URL with a known position, the last
     *  reported position is folded in as &t=<sec>s (replacing any existing
     *  t=/start= param). A process or renderer death mid-video then restores
     *  the tab to approximately the moment playback stopped instead of
     *  restarting the video — and instead of the SPA-stale home page that
     *  doUpdateVisitedHistory already fixed. Harmless everywhere else: the
     *  live t.url is never modified, only the persisted copy.
     *  v1.3.30: made public static — the media service writes the same
     *  resume URL into the playback heartbeat mark so the phoenix
     *  (auto-resume after a process kill) can reload the exact same spot. */
    public static String resumeUrl(Tab t) {
        String u = t.url;
        if (u == null) return "";
        try {
            // v1.3.87 — THE DOWNLOAD-PAGE SWAP: a tab left stranded on a
            // download URL (the field report: "after downloading and
            // reclosing bolt, the download tab sits in the blank download
            // only page and I cannot go back to the releases page") must
            // never RESTORE onto that dead entry — the rebuilt WebView has
            // a single-item history, so back falls out of the tab to the
            // browser home. The in-session repair usually fixes the live
            // tab before any save; this swap covers the race where the
            // process died first.
            if (t.dlUrl != null && t.dlUrl.equals(u)
                    && t.dlFromUrl != null && !t.dlFromUrl.isEmpty()) {
                return t.dlFromUrl;
            }
            if ((t.mediaPlaying || t.holdsMedia) && t.mediaPosSec > 3
                    && u.contains("youtube.com/watch")) {
                String stripped = java.util.regex.Pattern
                        .compile("([?&])(t|start)=([^&#]*)").matcher(u)
                        .replaceAll("");
                if (stripped.endsWith("?") || stripped.endsWith("&")) {
                    stripped = stripped.substring(0, stripped.length() - 1);
                }
                int sec = (int) t.mediaPosSec;
                return stripped + (stripped.contains("?") ? "&" : "?")
                        + "t=" + sec + "s";
            }
        } catch (Throwable ignored) {}
        return u;
    }

    public void closeAll() {
        // v1.4.9: one consistent snapshot under the list monitor, then the
        // teardown runs OUTSIDE it (WebView.destroy() must never hold the
        // lock a media reader needs on its own thread)
        List<Tab> snapshot;
        int n;
        synchronized (tabs) {
            snapshot = new ArrayList<>(tabs);
            n = tabs.size();
        }
        // v1.3.39: everything the sweep closes lands in the trash bin too.
        // v1.4.37-beta17 (P5) — THE BATCH LAW: the old per-tab loop did a
        // full read+prune+fsync'd write PER closed tab on the UI thread (N
        // full IO cycles while the user watches) — the sweep now hands the
        // whole snapshot to ONE batch write (still off-main, TabTrash's
        // own single writer).
        try { com.bolt.browser.util.TabTrash.onCloseBatch(appCtx, snapshot); } catch (Throwable ignored) {}
        for (int i = n - 1; i >= 0; i--) {
            try { com.bolt.browser.media.MediaControlService.onTabGone(null, i); }
            catch (Throwable ignored) {}
        }
        for (Tab t : snapshot) {
            if (t.web != null) {
                try {
                    t.web.stopLoading();
                    ((android.view.ViewGroup) t.web.getParent()).removeView(t.web);
                    t.web.destroy();
                } catch (Throwable ignored) {}
            }
        }
        synchronized (tabs) {
            tabs.clear();
            active = -1;
        }
        // v1.4.37-beta105 (P2) — THE CLOSE LAW, close-all edition: every
        // container tab in the snapshot is closed for good (the trash keeps
        // URLs only) → every profile is reclaimed at once. The list is
        // emptied FIRST (a reclaim job asks who is still live; a sibling
        // tab still listed would read as "shared" and keep the profile),
        // and one job rides each distinct name.
        java.util.LinkedHashMap<String, Integer> gone = new java.util.LinkedHashMap<>();
        for (Tab t : snapshot) {
            if (t.profileId > 0 && t.containerProfile != null
                    && t.containerProfile.startsWith(Tab.CONTAINER_PROFILE_PREFIX)) {
                gone.put(t.containerProfile, t.profileId);
            }
        }
        for (java.util.Map.Entry<String, Integer> e : gone.entrySet()) {
            Tab.reclaimContainerProfile(appCtx, e.getValue(), e.getKey(), "close-all");
        }
        // v1.4.37-beta18 (P3) — THE GROUP-RESIDUE SWEEP (the maintainer's
        // report: "close tabs does not delete the tab groups"): every
        // folder that HAD members in the closed snapshot is deleted with
        // them (a deliberately-created empty folder — the drag target —
        // survives; it carried no member). Without this the board kept
        // listing orphaned folder rows over an empty board.
        pruneGroupsOf(snapshot);
        save();
    }

    /**
     * v1.4.37-beta18 (P3) — THE GROUP-RESIDUE SWEEP: after a close pass,
     * delete every folder whose members ALL died in the pass. THE LAW:
     * a folder's id enters the candidate set only via a CLOSED tab's
     * groupId — a deliberately-created EMPTY folder (the drag target the
     * user made from New group) never carries a member, so it never
     * enters the set and always survives; a folder with ANY live member
     * is spared by the live-membership check. The user's report ("close
     * tabs does not delete the tab groups") named the residue: folders
     * floating over an empty board after close-all / close-others.
     */
    public void pruneGroupsOf(List<Tab> closed) {
        try {
            if (closed == null || closed.isEmpty()) return;
            java.util.HashSet<Long> gids = new java.util.HashSet<>();
            synchronized (tabs) {
                for (Tab t : closed) if (t != null && t.groupId != 0) gids.add(t.groupId);
                if (gids.isEmpty()) return;
                // any live member keeps its folder
                for (Tab t : tabs) gids.remove(t.groupId);
            }
            for (long gid : gids) {
                try { prefs.deleteGroup(gid); } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
    }

    // ---- groups ----
    public List<JSONObject> groups() {
        List<JSONObject> out = new ArrayList<>();
        JSONArray g = prefs.groups();
        for (int i = 0; i < g.length(); i++) {
            JSONObject o = g.optJSONObject(i);
            if (o != null) out.add(o);
        }
        return out;
    }

    public void assignGroup(int tabIndex, long groupId) {
        synchronized (tabs) {
            if (tabIndex >= 0 && tabIndex < tabs.size()) {
                tabs.get(tabIndex).groupId = groupId;
            } else {
                return;
            }
        }
        save();
    }

    public List<Tab> tabsOfGroup(long gid) {
        List<Tab> out = new ArrayList<>();
        synchronized (tabs) {
            for (Tab t : tabs) if (t.groupId == gid) out.add(t);
        }
        return out;
    }

    /** v1.4.0 — THE ORPHAN HEAL: any tab whose groupId points at a group
     *  that no longer exists is INVISIBLE in the switcher (a grouped tab
     *  renders only under its group row) while the toolbar count still
     *  includes it — the exact state the v1.3.100 report described ("I
     *  don't see the folders, but the folder count in the toolbar did not
     *  go down"): the pre-v1.4.0 moveGroup REPLACED a neighbour group
     *  (Android's JSONArray.put(int,·) sets, never inserts), orphaning its
     *  tabs. This sweep resets such tabs to ungrouped so they come back,
     *  and runs once per switcher open. Returns the healed count (logged,
     *  and toasted when > 0 so the recovery is never silent). */
    public int healGroups() {
        try {
            // v1.4.5 — first the DUPLICATE-ID heal: a folder id appearing
            // twice renders on-top (the array lists both rows) but
            // VANISHES in follow-order (the walk emits the first match
            // only) — the "a group disappears when I change modes" shape.
            // The dedupe keeps the first row per id; members are shared.
            int healed = prefs.dedupeGroups();
            JSONArray g = prefs.groups();
            java.util.HashSet<Long> live = new java.util.HashSet<>();
            for (int i = 0; i < g.length(); i++) {
                JSONObject o = g.optJSONObject(i);
                if (o != null) live.add(o.optLong("id"));
            }
            synchronized (tabs) {
                for (Tab t : tabs) {
                    if (t.groupId != 0 && !live.contains(t.groupId)) {
                        t.groupId = 0;
                        healed++;
                    }
                }
            }
            if (healed > 0) save();
            return healed;
        } catch (Throwable t) {
            return 0;
        }
    }

    // ---- v1.4.3 — ONE MEMORY, TWO VIEWS (the placement law, rewritten) ----
    // The v1.4.0 report asked for "no separate memory" between the two group
    // placements; v1.4.1 answered with syncGroupPlacement() — a reconciliation
    // that rebuilt one ordering from the other at every toggle. That kept
    // each SINGLE switch visually continuous but was still TWO memories
    // (the groups array for on-top, tm.tabs for in-order), and the v1.4.3
    // probe proved the corpse: the round trip in-order -> on-top -> in-order
    // rebuilt tm.tabs as [group blocks]+[loose], DESTROYING the interleaved
    // arrangement — "the tab folders move itself by changing modes".
    //
    // THE LAW NOW: tm.tabs is the ONE ordering memory. Both placements are
    // pure VIEWS of it — "on top" renders the folder rows (in first-member
    // order) above the loose tabs; "in order" anchors each folder row at its
    // first member's slot. The group drag block-moves members
    // (moveGroupRelative) in BOTH placements, and re-sorts the groups array
    // to first-member order only so any other reader of the array agrees
    // with the rendered truth.
    //
    // v1.4.5 — THE PROJECTION LAW (the v1.4.4 report: "Tab groups don't
    // stay in the top when I switch from tab groups on top to follow tab
    // order. I want the behavior to be that the tabs and the groups stay in
    // position as it is in the groups on top positions and then let me drag
    // everything manually"). The on-top render is a PROJECTION of tm.tabs
    // (folders lifted to the top, loose tabs below), so a pure view change
    // onto the raw memory lands each folder at its FIRST MEMBER's slot —
    // mid-list, not at the top: the arrangement the user was LOOKING at
    // jumped, and folders that anchored far down read as "disappeared".
    // THE FIX: switching on-top -> follow MATERIALIZES the on-top visual
    // into tm.tabs (materializeOnTopOrder) — the follow render then draws
    // the IDENTICAL arrangement, and every rearrangement from there is a
    // plain drag on the one memory. Follow -> on-top stays a pure view
    // change (the user's law: "always top does what it does now" — folders
    // pin to the top, data untouched).

    /** v1.4.5 — keep the ACTIVE TAB the same OBJECT across a reorder of
     *  tm.tabs. `active` is a POSITIONAL index into the list; every
     *  block-move that rewrites the list must re-resolve it, or the tab
     *  the user was browsing silently becomes a different one the moment
     *  the switcher closes without a tap (showTab(tm.active) in
     *  syncFromTabManager). Call with the tab object captured BEFORE the
     *  list is rewritten. */
    private void reResolveActive(Tab was) {
        if (was == null) return;
        synchronized (tabs) {
            int at = tabs.indexOf(was);
            if (at >= 0) active = at;
        }
    }

    /** the groups reordered by their FIRST MEMBER's position in tm.tabs
     *  (the order BOTH placements render their folder rows in).
     *  v1.4.7 — THE MEMBERED-SLOT MERGE (the "moving one group moves
     *  another empty one" report): the old body sorted with MAX_VALUE for
     *  memberless folders, stomping every EMPTY folder to the array's END
     *  on every membered move — in the on-top render an empty folder
     *  could never keep its place between two membered ones. Each empty
     *  folder now carries its own position: p(E) = the number of MEMBERED
     *  folders before it in the CURRENT array (its inter-folder slot).
     *  The merge emits: empties with p=0 (array order), M'_1, empties
     *  with p=1, M'_2, ..., M'_k, empties with p=k — membered folders
     *  re-sorted by first member as always, but every empty folder stays
     *  between the SAME membered neighbours it sat between, so only the
     *  folder the user actually holds ever moves. (The follow-order
     *  render additionally honours each empty's explicit "slot" field —
     *  see rebuildItems; this merge is the array/on-top memory.) */
    public List<JSONObject> groupsInFirstMemberOrder() {
        synchronized (tabs) {
        List<JSONObject> all = groups();
        java.util.HashMap<Long, Integer> firstAt = new java.util.HashMap<>();
        for (int i = 0; i < tabs.size(); i++) {
            long gid = tabs.get(i).groupId;
            if (gid != 0 && !firstAt.containsKey(gid)) firstAt.put(gid, i);
        }
        // membered (has members right now), re-sorted by first member — stable
        List<JSONObject> membered = new ArrayList<>();
        List<JSONObject> empties = new ArrayList<>();
        for (JSONObject g : all) {
            if (g != null && firstAt.containsKey(g.optLong("id"))) membered.add(g);
            else if (g != null) empties.add(g);
        }
        final java.util.HashMap<Long, Integer> fa = firstAt;
        java.util.Collections.sort(membered, (a, b) ->
                Integer.compare(fa.getOrDefault(a.optLong("id"), Integer.MAX_VALUE),
                        fa.getOrDefault(b.optLong("id"), Integer.MAX_VALUE)));
        if (empties.isEmpty()) return membered;   // the old fast path
        // p(E) = # membered folders before E in the OLD array
        int[] p = new int[empties.size()];
        for (int i = 0, m = 0; i < all.size(); i++) {
            JSONObject g = all.get(i);
            if (g == null) continue;
            if (firstAt.containsKey(g.optLong("id"))) { m++; continue; }
            int e = empties.indexOf(g);
            if (e >= 0) p[e] = m;
        }
        // emit: p=0 empties, M'_1, p=1 empties, M'_2, ..., M'_k, p=k empties
        List<JSONObject> out = new ArrayList<>(all.size());
        for (int j = 0; j <= membered.size(); j++) {
            for (int e = 0; e < empties.size(); e++)
                if (p[e] == j) out.add(empties.get(e));
            if (j < membered.size()) out.add(membered.get(j));
        }
        return out;
        }
    }

    /** v1.4.5 — THE PLACEMENT MATERIALIZE (the projection law's writer):
     *  rewrite tm.tabs into exactly the arrangement the ON-TOP placement
     *  was showing — every folder's member BLOCK (in first-member order,
     *  members in their current order), then the loose tabs (in their
     *  current order). Called when the user switches groups-on-top ->
     *  follow-tab-order, so the follow render (which anchors each folder
     *  row at its first member) draws the IDENTICAL grid the user just
     *  saw: folders stay at the top, nothing jumps, nothing reads as
     *  vanished — and from there every drag reorders the one memory.
     *  Lossless by construction: same multiset of tabs (size + identity
     *  check), the active tab survives as the same OBJECT, and the
     *  memberless folders (whose blocks are empty) stay in the groups
     *  array untouched — the follow render lands them right after the
     *  last folder row (v1.4.6), so even they keep their on-top spot.
     *  v1.4.7 — THE SLOT RE-PIN: an empty folder's follow-order position
     *  is its anchor pair (the two rows it sits between — see
     *  followRowOrder, v1.4.8); the switch must re-pin every empty's
     *  anchors to its neighbours in the ON-TOP folder block (folder rows
     *  render 0..m-1 there), so the post-materialize follow render
     *  reproduces the on-top visual for the empties too — and a later
     *  membered drag can never drag them along (only the one the user
     *  holds ever moves). */
    public boolean materializeOnTopOrder() {
        try {
            synchronized (tabs) {
            Tab wasActive = (active >= 0 && active < tabs.size()) ? tabs.get(active) : null;
            List<JSONObject> order = groupsInFirstMemberOrder();
            List<Tab> out = new ArrayList<>(tabs.size());
            for (JSONObject g : order) {
                out.addAll(tabsOfGroup(g.optLong("id")));
            }
            for (Tab t : tabs) if (t.groupId == 0) out.add(t);
            if (out.size() != tabs.size()) return false;   // never a partial rewrite
            java.util.HashSet<Tab> before = new java.util.HashSet<>(tabs);
            for (Tab t : out) if (!before.remove(t)) return false;  // a stranger appeared
            if (!before.isEmpty()) return false;           // a tab went missing
            tabs.clear();
            tabs.addAll(out);
            reResolveActive(wasActive);
            // v1.4.8 — re-pin every empty folder's ANCHOR pair to its
            // on-top folder-block neighbours (membered folders keep
            // deriving from tm.tabs; the anchor pair is the empty-folder
            // memory — it replaces the v1.4.7 absolute "slot", which any
            // later insert/close above it silently shifted)
            List<Object> topRows = new ArrayList<>(order.size());
            for (JSONObject g : order) topRows.add(g);
            for (Tab t : tabs) if (t.groupId == 0) topRows.add(t);
            for (int i = 0; i < topRows.size(); i++) {
                Object o = topRows.get(i);
                if (!(o instanceof JSONObject)) continue;
                JSONObject g = (JSONObject) o;
                if (!tabsOfGroup(g.optLong("id")).isEmpty()) continue;   // membered
                prefs.setGroupAnchor(g.optLong("id"),
                        i > 0 ? rowKeyOf(topRows.get(i - 1)) : "",
                        i < topRows.size() - 1 ? rowKeyOf(topRows.get(i + 1)) : "");
            }
            }
            save();
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    // ------------------------------------------------------------------
    // v1.4.8 — THE ANCHOR LAW (the follow-order empty-folder position
    // memory). The v1.4.7 report: "one empty tab group does not settle
    // where I leave it — it settles one tab before or after the position
    // I left it at; it also does not let other tabs sit right next to it
    // and pushes the incoming tabs one position off; the groups feel like
    // they follow a vertical preference." THE CORPSE: the v1.4.7 "slot"
    // was an ABSOLUTE ROW INDEX — (a) written from an adapter position
    // that still contained the dragged empty at its OLD row (no live
    // shuffle: onMove returns false), so the drop landed one off whenever
    // the empty sat above the target; (b) never adjusted when rows were
    // inserted/removed above it, so a tab dropped right before an empty
    // did not shift the empty's slot and the two read as pushing each
    // other off; (c) tabs dropped BESIDE an empty folder's row were a
    // silent no-op (tabsOfGroup was empty, so no anchor tab resolved).
    // THE LAW: a row's position memory must be RELATIVE — the pair of
    // rows it sits BETWEEN ("ap" the row above, "an" the row below;
    // keys "t<tid>" a loose tab row, "g<gid>" a folder row, "" the list
    // edge). Rows can come and go, be dragged anywhere: the empty stays
    // between whatever ends up around it, and only ITS OWN drop (or the
    // placement materialize / last-member capture / the refreshes below)
    // ever rewrites it.
    // ------------------------------------------------------------------

    /** the row key of a follow-order row: "t<tid>" a tab, "g<gid>" a
     *  folder. Anchors are written with THESE keys (a membered tab's key
     *  resolves to its FOLDER row — see rowKeyIndex). */
    public static String rowKeyOf(Object row) {
        if (row instanceof Tab) return "t" + ((Tab) row).tid;
        if (row instanceof JSONObject) return "g" + ((JSONObject) row).optLong("id");
        return "";
    }

    /** the live tab with the given tid (anchor resolution), or null. */
    public Tab tabByTid(long tid) {
        synchronized (tabs) {
            for (Tab t : tabs) if (t.tid == tid) return t;
        }
        return null;
    }

    /** the row index a key points at in [rows], or -1: "t<tid>" — the
     *  tab's own row when loose, its FOLDER row when it is a member (the
     *  folder row is where that tab renders); "g<gid>" — that folder's
     *  row (membered or an already-placed empty). */
    private int rowKeyIndex(List<Object> rows, String key) {
        if (key == null || key.length() < 2) return -1;
        try {
            if (key.charAt(0) == 't') {
                Tab t = tabByTid(Long.parseLong(key.substring(1)));
                if (t == null) return -1;
                if (t.groupId != 0) return folderRowIndex(rows, t.groupId);
                for (int i = 0; i < rows.size(); i++) if (rows.get(i) == t) return i;
                return -1;
            }
            if (key.charAt(0) == 'g') {
                return folderRowIndex(rows, Long.parseLong(key.substring(1)));
            }
        } catch (Throwable ignored) {}
        return -1;
    }

    private int folderRowIndex(List<Object> rows, long gid) {
        for (int i = 0; i < rows.size(); i++) {
            Object o = rows.get(i);
            if (o instanceof JSONObject && ((JSONObject) o).optLong("id") == gid) return i;
        }
        return -1;
    }

    /** where an anchored empty [g] inserts into [rows]: before its "an"
     *  row when that resolves, else after its "ap" row; both sides empty
     *  ("","") = pinned to the very top; -1 when neither side resolves
     *  (dangling keys — the row they pointed at is gone) OR when a side
     *  references a REAL empty folder whose row is not placed yet — the
     *  pass loop must land THAT one first, or two empties anchored before
     *  the same row land in REVERSE (the chain-order corpse: E1 pinned
     *  after E2's row rendered BEFORE E2 because E1's own "an" resolved
     *  first and the ap dependency was never consulted). */
    private int anchorRowIn(List<Object> rows, JSONObject g) {
        try {
            String an = g.optString("an", ""), ap = g.optString("ap", "");
            if (g.has("ap") && g.has("an") && an.isEmpty() && ap.isEmpty()) return 0;
            if (pendingEmptyKey(rows, an) || pendingEmptyKey(rows, ap)) return -1;
            if (!an.isEmpty()) {
                int r = rowKeyIndex(rows, an);
                if (r >= 0) return r;                     // before the row below
            }
            if (!ap.isEmpty()) {
                int r = rowKeyIndex(rows, ap);
                if (r >= 0) return r + 1;                 // after the row above
            }
        } catch (Throwable ignored) {}
        return -1;
    }

    /** the key references a group that EXISTS but has no row in [rows]
     *  yet — a pending empty this pass loop will place later (a membered
     *  folder always has its row already; a dead id is simply dangling and
     *  never blocks its partner side). */
    private boolean pendingEmptyKey(List<Object> rows, String key) {
        try {
            if (key == null || key.length() < 2 || key.charAt(0) != 'g') return false;
            long gid = Long.parseLong(key.substring(1));
            if (gid == 0 || folderRowIndex(rows, gid) >= 0) return false;
            for (JSONObject gg : groups())
                if (gg != null && gg.optLong("id") == gid)
                    return tabsOfGroup(gid).isEmpty();   // pending empty: wait
        } catch (Throwable ignored) {}
        return false;
    }

    /** v1.4.8 — THE FOLLOW-ORDER ROW MODEL: the one true order of the
     *  follow placement — membered folder rows at their first member,
     *  loose tabs in tm.tabs order, then the memberless folders at their
     *  own anchor-pinned spots (a chain of empties anchored to other
     *  empties resolves in passes; anchorless empties keep the v1.4.6
     *  convention — right after the last folder row, the top when none —
     *  unless [includeAnchorless] is false, which serves the
     *  normalization sweep placing them per their legacy slot). */
    public List<Object> followRowOrder() { return followRowOrder(true); }

    public List<Object> followRowOrder(boolean includeAnchorless) {
        synchronized (tabs) {
        List<Object> out = new ArrayList<>(tabs.size() + 4);
        java.util.HashSet<Long> emitted = new java.util.HashSet<>();
        List<JSONObject> grp = groups();
        for (Tab t : tabs) {
            if (t.groupId != 0 && !emitted.contains(t.groupId)) {
                for (JSONObject g : grp) {
                    if (g != null && g.optLong("id") == t.groupId) { out.add(g); break; }
                }
                emitted.add(t.groupId);
            }
            if (t.groupId == 0) out.add(t);
        }
        List<JSONObject> anchored = new ArrayList<>();
        List<JSONObject> leftover = new ArrayList<>();
        for (JSONObject g : grp) {
            if (g == null || emitted.contains(g.optLong("id"))) continue;
            if (g.has("ap") || g.has("an")) anchored.add(g);
            else leftover.add(g);
        }
        if (!anchored.isEmpty()) {
            // passes: an empty anchored to another empty's row resolves
            // once that one lands (deterministic: guard = empties + 1)
            List<JSONObject> pending = new ArrayList<>(anchored);
            boolean progress = true;
            int guard = pending.size() + 1;
            while (!pending.isEmpty() && progress && guard-- > 0) {
                progress = false;
                for (java.util.Iterator<JSONObject> it = pending.iterator(); it.hasNext(); ) {
                    JSONObject g = it.next();
                    int at = anchorRowIn(out, g);
                    if (at >= 0) {
                        out.add(Math.min(at, out.size()), g);
                        it.remove();
                        progress = true;
                    }
                }
            }
            leftover.addAll(pending);   // dangling keys -> the convention below
        }
        if (includeAnchorless && !leftover.isEmpty()) {
            int lastFolderRow = -1;   // v1.4.6 convention for anchorless empties
            for (int i = 0; i < out.size(); i++)
                if (out.get(i) instanceof JSONObject) lastFolderRow = i;
            int putAt = lastFolderRow >= 0 ? lastFolderRow + 1 : 0;
            for (JSONObject g : leftover) out.add(putAt++, g);
        }
        return out;
        }
    }

    /** v1.4.8 — THE ANCHOR REFRESH: when a row an empty is anchored to
     *  CLOSES, JOINS a folder, or is DRAGGED elsewhere ("only the one I
     *  hold moves" — the empty must never travel with it), re-anchor that
     *  side to the row's PRE-CHANGE neighbour, so the empty keeps its
     *  spot and slides only as its immediate neighbours vanish. Call
     *  BEFORE the mutation (it reads the pre-change row order). */
    public void refreshAnchorsAround(String movedKey) {
        try {
            if (movedKey == null || movedKey.length() < 2) return;
            List<Object> rows = followRowOrder();
            int at = rowKeyIndex(rows, movedKey);
            if (at < 0) return;
            String prevK = at > 0 ? rowKeyOf(rows.get(at - 1)) : "";
            String nextK = at < rows.size() - 1 ? rowKeyOf(rows.get(at + 1)) : "";
            for (JSONObject g : groups()) {
                if (g == null) continue;
                long gid = g.optLong("id");
                if (gid == 0 || !tabsOfGroup(gid).isEmpty()) continue;   // membered
                if (!g.has("ap") && !g.has("an")) continue;               // anchorless
                String ap = g.optString("ap", ""), an = g.optString("an", "");
                if (movedKey.equals(ap) || movedKey.equals(an)) {
                    prefs.setGroupAnchor(gid,
                            movedKey.equals(ap) ? prevK : ap,
                            movedKey.equals(an) ? nextK : an);
                }
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.8 — THE LAST-MEMBER CAPTURE: call BEFORE the close that
     *  empties group [gid] — pins the folder row's CURRENT neighbours as
     *  its anchors, so the about-to-be-empty folder keeps the exact spot
     *  its row occupied instead of falling to the anchorless convention. */
    public void captureGroupRowAnchors(long gid) {
        try {
            if (gid == 0) return;
            List<Tab> members = tabsOfGroup(gid);
            if (members.size() != 1) return;   // not about to go empty
            List<Object> rows = followRowOrder();
            int at = folderRowIndex(rows, gid);
            if (at < 0) return;
            prefs.setGroupAnchor(gid,
                    at > 0 ? rowKeyOf(rows.get(at - 1)) : "",
                    at < rows.size() - 1 ? rowKeyOf(rows.get(at + 1)) : "");
        } catch (Throwable ignored) {}
    }

    /** v1.4.9 — THE RENDER-NEIGHBOUR LAW: the empty's VISIBLE neighbour in
     *  the follow render, as a row key — the row a beside-the-empty landing
     *  resolves through. THE (2,2) TELEPORT CORPSE: the empty's stored
     *  "an"/"ap" can be STALE while the empty renders mid-list through its
     *  other side — a bare "" written back when the empty WAS the last row
     *  (new tabs opening below never refresh it), or a dangling key whose
     *  row closed through an unrefreshed path; the v1.4.8 landing resolved
     *  through the STORED key and its null-fallback was the LIST EDGE
     *  (lastRowAnchorTab / firstRowAnchorTab), so a group dropped to the
     *  right of such an empty teleported to the very bottom of the tabs
     *  list (the field report's "2,2th element"), dragging the empty down
     *  with it. The RENDER is the truth the user sees — the landing AND the
     *  re-anchor write both resolve through it, so a stale key can never
     *  send a drop to the wrong end of the list.
     *  [skipKey] the row key of a DEPARTING row (the dragged group's row,
     *  still in tm.tabs at call time) — walked past, never returned: the
     *  kept-side neighbour must be a row that SURVIVES the landing. Returns
     *  "" at the render's edge (a genuine first/last-row empty), null when
     *  the empty itself is not in the render. */
    public String renderNeighbourKeyOfEmpty(long gid, boolean below, String skipKey) {
        try {
            if (gid == 0) return null;
            List<Object> rows = followRowOrder();
            int at = folderRowIndex(rows, gid);
            if (at < 0) return null;
            int n = at + (below ? 1 : -1);
            while (n >= 0 && n < rows.size()) {
                String k = rowKeyOf(rows.get(n));
                if (skipKey == null || skipKey.length() < 2 || !k.equals(skipKey)) return k;
                n += below ? 1 : -1;   // the departing row: keep walking outward
            }
            return "";                 // walked off the end: the render's edge
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.8 — THE NORMALIZATION SWEEP (the "maybe disappeared tab groups
     *  in some earlier version is causing interference?" heal): every
     *  memberless group gets an explicit anchor pair pinned at its CURRENT
     *  follow-order position — a v1.4.7 "slot" is honoured (the quiet
     *  upgrade: nothing moves on the day of the update), a slotless empty
     *  pins at the v1.4.6 convention spot — and membered groups drop any
     *  stale position memory. Idempotent: a steady state writes nothing,
     *  so it runs after every render for free. From that moment on,
     *  NOTHING derives its position — no invisible row can push another. */
    public void normalizeEmptyAnchors() {
        try {
            // membered groups never read anchors; clear any stale ones
            List<JSONObject> grp = groups();
            for (JSONObject g : grp) {
                if (g == null) continue;
                long gid = g.optLong("id");
                if (gid == 0) continue;
                if (!tabsOfGroup(gid).isEmpty()) {
                    if (g.has("ap") || g.has("an") || g.has("slot")) prefs.clearGroupPos(gid);
                }
            }
            List<JSONObject> naked = new ArrayList<>();   // anchorless empties
            for (JSONObject g : grp) {
                if (g == null) continue;
                long gid = g.optLong("id");
                if (gid == 0 || !tabsOfGroup(gid).isEmpty()) continue;
                if (!g.has("ap") && !g.has("an")) naked.add(g);
            }
            if (naked.isEmpty()) return;
            // place them exactly as the v1.4.7 render did (legacy slots
            // first: DESC slot, DESC array pos — the old tie law; then the
            // slotless convention), pinning each at its landing spot
            List<Object> rows = followRowOrder(false);
            final java.util.HashMap<JSONObject, Integer> ai = new java.util.HashMap<>();
            for (int i = 0; i < grp.size(); i++) ai.put(grp.get(i), i);
            java.util.Collections.sort(naked, (a, b) -> {
                int sa = a.optInt("slot", -1), sb = b.optInt("slot", -1);
                if (sa != sb) return Integer.compare(sb, sa);   // slot DESC
                return Integer.compare(ai.getOrDefault(b, 0), ai.getOrDefault(a, 0));
            });
            int lastFolderRow = -1;
            for (int i = 0; i < rows.size(); i++)
                if (rows.get(i) instanceof JSONObject) lastFolderRow = i;
            int conv = lastFolderRow >= 0 ? lastFolderRow + 1 : 0;
            for (JSONObject g : naked) {
                int slot = g.optInt("slot", -1);
                int at = slot >= 0 ? Math.min(slot, rows.size()) : conv;
                rows.add(at, g);
                prefs.setGroupAnchor(g.optLong("id"),
                        at > 0 ? rowKeyOf(rows.get(at - 1)) : "",
                        at < rows.size() - 1 ? rowKeyOf(rows.get(at + 1)) : "");
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.8 — THE REVERSE SYNC: switching follow -> on-top writes the
     *  follow render's folder-row order into the groups ARRAY (the on-top
     *  memory), so the pinned view opens on the SAME arrangement — the
     *  two-memory counterpart of materializeOnTopOrder. (v1.4.5's
     *  projection law ran one way only; an empty dragged in the follow
     *  view never reached the array, so the on-top view could open on a
     *  different arrangement than the one the user just left.) */
    public boolean syncGroupsArrayToFollowOrder() {
        try {
            List<Object> rows = followRowOrder();
            List<JSONObject> order = new ArrayList<>();
            for (Object o : rows) if (o instanceof JSONObject) order.add((JSONObject) o);
            if (order.size() != groups().size()) return false;   // never partial
            prefs.reorderGroups(order);
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.7 — MOVE AN EMPTY FOLDER (the "fix so that only the one I hold
     *  moves" half: dragging an empty folder was a silent no-op —
     *  moveGroupRelative needs members — and membered drags re-derived
     *  the empties' positions, so they rode along). The dragged folder's
     *  new position lands relative to [anchorId] (a folder row) in the
     *  GROUPS ARRAY (the on-top memory: the membered-slot merge keeps an
     *  empty between the membered neighbours its array position encodes).
     *  Also writes the follow-order "slot" hint so a placement switch
     * carries the drop. Returns true when the array changed. */
    public boolean moveEmptyGroupBeside(long gid, long anchorId, boolean after) {
        try {
            if (gid == 0 || anchorId == 0 || gid == anchorId) return false;
            List<JSONObject> all = groups();
            JSONObject drag = null, anchor = null;
            for (JSONObject g : all) {
                if (g == null) continue;
                long id = g.optLong("id");
                if (id == gid) drag = g;
                else if (id == anchorId) anchor = g;
            }
            if (drag == null || anchor == null) return false;
            if (!tabsOfGroup(gid).isEmpty()) return false;   // membered folders use moveGroupRelative
            // rebuild without the dragged folder, then re-insert it
            // before/after the anchor (a TRUE java-List insert — the AOSP
            // JSONArray.put(int,·) replaces, never inserts)
            java.util.ArrayList<JSONObject> list = new java.util.ArrayList<>(all.size());
            for (JSONObject g : all) if (g != null && g != drag) list.add(g);
            int at = list.indexOf(anchor);
            if (at < 0) return false;
            list.add(after ? at + 1 : at, drag);
            prefs.reorderGroups(list);
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.1 — THE GROUP DRAG UNDER BOTH PLACEMENTS (v1.4.3: now the only
     *  group-move path): block-move group [gid]'s MEMBER TABS so the folder
     *  row lands before/after the anchor. The anchor BOUNDARY rule (the
     *  "never between members" law): when the anchor tab belongs to another
     *  group, the block lands before that group's FIRST member or after its
     *  LAST member — a folder row can never be dropped INTO the middle of
     *  another folder's members; beside a loose tab, the block lands
     *  directly before/after that tab. The groups array is then re-sorted
     *  to first-member order so every reader of the array agrees with
     *  tm.tabs (the one memory). Returns true when anything moved. */
    public boolean moveGroupRelative(long gid, Tab anchor, boolean after) {
        try {
            synchronized (tabs) {
            if (anchor == null || gid == 0 || anchor.groupId == gid) return false;
            List<Tab> members = tabsOfGroup(gid);
            if (members.isEmpty()) return false;
            Tab wasActive = (active >= 0 && active < tabs.size()) ? tabs.get(active) : null;
            // resolve the boundary tab: a grouped anchor clamps to its
            // group's outer member on the side we're landing
            Tab boundary = anchor;
            if (anchor.groupId != 0) {
                List<Tab> host = tabsOfGroup(anchor.groupId);
                if (host.isEmpty()) return false;
                boundary = after ? host.get(host.size() - 1) : host.get(0);
            }
            java.util.HashSet<Tab> moving = new java.util.HashSet<>(members);
            List<Tab> rest = new ArrayList<>(tabs.size() - members.size());
            for (Tab t : tabs) if (!moving.contains(t)) rest.add(t);
            int at = rest.indexOf(boundary);
            if (at < 0) return false;
            int insert = after ? at + 1 : at;
            rest.addAll(insert, members);
            tabs.clear();
            tabs.addAll(rest);
            reResolveActive(wasActive);   // v1.4.5: same tab stays active
            // keep the groups array in first-member order: every reader of
            // the array sees the SAME arrangement tm.tabs renders
            prefs.reorderGroups(groupsInFirstMemberOrder());
            }
            save();
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.4 — THE IN-GROUP REORDER (the report: "make the tabs inside the
     *  tab group already to be rearranged inside the group too by
     *  dragging"). Reorders group [gid]'s members among THEMSELVES: member
     *  [from] moves to member position [to] (both are indices in the
     *  member list, tm.tabs order — [to] doubles as the insertion index in
     *  the without-dragged list, the moveSpeeddial convention). The block
     *  lands back at the row's RENDER ANCHOR (the original FIRST member's
     *  slot — the position both placements draw the folder row at), so the
     *  reorder is invisible outside the folder: loose tabs and other
     *  folders keep their positions, and members that had drifted apart
     *  (a join never compacts) naturally re-gather into the block. The
     *  one-memory law holds: tm.tabs is the only thing touched (plus the
     *  groups-array re-sort every writer maintains). */
    public boolean reorderGroupMember(long gid, int from, int to) {
        try {
            synchronized (tabs) {
            List<Tab> members = tabsOfGroup(gid);
            int n = members.size();
            if (gid == 0 || n < 2 || from < 0 || from >= n
                    || to < 0 || to >= n || from == to) return false;
            int anchor = tabs.indexOf(members.get(0));   // the row's render slot
            if (anchor < 0) return false;
            Tab wasActive = (active >= 0 && active < tabs.size()) ? tabs.get(active) : null;
            List<Tab> perm = new ArrayList<>(members);
            perm.add(to, perm.remove(from));
            java.util.HashSet<Tab> moving = new java.util.HashSet<>(members);
            List<Tab> rest = new ArrayList<>(tabs.size() - n);
            for (Tab t : tabs) if (!moving.contains(t)) rest.add(t);
            rest.addAll(Math.min(anchor, rest.size()), perm);
            tabs.clear();
            tabs.addAll(rest);
            reResolveActive(wasActive);   // v1.4.5: same tab stays active
            prefs.reorderGroups(groupsInFirstMemberOrder());
            }
            save();
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.4 — LAND A LOOSE TAB BESIDE A FOLDER BLOCK (the report: "in the
     *  follow tabs order, tabs are not still manually adjustable" — a drop
     *  next to a folder row was a silent no-op, and in that placement
     *  folders interleave the grid, so HALF the drop targets did nothing).
     *  The dragged LOOSE tab lands immediately before the folder's first
     *  member or after its last member — the never-between-members law,
     *  exactly like a folder drag's boundary. Returns true when it moved. */
    public boolean moveTabBesideGroup(Tab dragged, long gid, boolean after) {
        try {
            synchronized (tabs) {
            if (dragged == null || gid == 0 || dragged.groupId != 0) return false;
            List<Tab> host = tabsOfGroup(gid);
            if (host.isEmpty()) return false;
            Tab boundary = after ? host.get(host.size() - 1) : host.get(0);
            Tab wasActive = (active >= 0 && active < tabs.size()) ? tabs.get(active) : null;
            tabs.remove(dragged);
            int bi = tabs.indexOf(boundary);
            if (bi < 0) {                     // boundary vanished mid-gesture
                tabs.add(dragged);            // abort: re-append, never lose the tab
                return false;
            }
            tabs.add(after ? bi + 1 : bi, dragged);
            reResolveActive(wasActive);   // v1.4.5: same tab stays active
            }
            save();
            return true;
        } catch (Throwable t) {
            return false;
        }
    }
}
