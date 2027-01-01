package com.bolt.browser;

import android.app.Activity;
import android.app.Application;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.webkit.WebView;

import java.io.BufferedReader;
import java.io.FileReader;

public class BoltApp extends Application {
    public static final String CH_MEDIA = "media";
    public static final String CH_DL = "downloads";
    /** v1.3.28 — recovery notices from the alarm watchdog (one heads-up when
     *  the OS/OEM killer stops Bolt while playing; silent afterwards). */
    public static final String CH_ALERT = "playback_alerts";

    // v1.3.15: app-visibility tracking for the media service. Counting STARTED
    // activities (not resumed ones) means full-screen in-app screens (Settings,
    // the tab switcher) do NOT read as "backgrounded" — only the last activity
    // really stopping does. The engage signal is debounced 700 ms as a backstop
    // (v1.3.16: the primary focus take is now immediate — see
    // MediaControlService.markBackgrounded) so a fast activity recreate can
    // never take background audio focus spuriously.
    // Static + volatile so the media service can read app visibility without
    // holding an Application reference (v1.3.16: a service created while the
    // app is already backgrounded — zombie restart — initializes its own
    // background state from here).
    private static volatile int startedActivities = 0;
    /** v1.3.24: the resumed activity of this process — the passkey
     *  authenticator's consent dialog needs a live window token; WebViews
     *  survive activity recreation, so the context they were built with is
     *  NOT a reliable dialog owner (this tracker always is). */
    private static volatile android.app.Activity resumedActivity = null;
    private final Handler appH = new Handler(Looper.getMainLooper());
    private final Runnable bgEngage = () ->
            com.bolt.browser.media.MediaControlService.onAppBackground();

    /** v1.3.16: true while at least one activity of THIS process is started. */
    public static boolean isAppForeground() { return startedActivities > 0; }

    /** v1.4.19 — true when the :incognito process could NOT secure its own
     *  WebView data directory (suffix raced a provider load and threw).
     *  Tab.buildWeb reads this and refuses to construct a WebView against
     *  the directory the MAIN process owns — the graceful degradation
     *  instead of the AwDataDirLock crash loop (the diag.log corpse). */
    public static volatile boolean incognitoSuffixFailed = false;

    /** v1.3.24: the currently resumed activity (null while backgrounded /
     *  in the incognito process — which has no callbacks and no passkeys). */
    public static android.app.Activity currentActivity() {
        android.app.Activity a = resumedActivity;
        if (a == null || a.isFinishing()) return null;
        if (android.os.Build.VERSION.SDK_INT >= 17 && a.isDestroyed()) return null;
        return a;
    }

    @Override
    protected void attachBaseContext(android.content.Context base) {
        super.attachBaseContext(base);
        // v1.3.94 — THE STAGED-IMPORT APPLY. Runs before ContentProviders,
        // before onCreate, before ANY file-backed singleton (Prefs,
        // TabManager, the speed-dial store) constructs — so the imported
        // files are on disk BEFORE anything loads them, and no stale
        // in-memory state can clobber them (the v1.3.93 import wrote
        // straight into filesDir under the live process and lost).
        try { applyStagedImport(); } catch (Throwable ignored) {}
    }

    /** v1.3.94 — apply filesDir/.bolt-import/ into filesDir, then remove
     * the tree. Idempotent: a crash mid-apply leaves the remaining files
     * staged and the next start finishes the job (each file overwrites). */
    private void applyStagedImport() {
        // main process only — the :incognito process shares filesDir and a
        // parallel apply would race the moves (and the import UI never
        // runs there anyway)
        if (processName().endsWith(":incognito")) return;
        java.io.File base = getFilesDir();
        java.io.File staging = new java.io.File(base, ".bolt-import");
        java.io.File[] top = staging.listFiles();
        if (top == null || top.length == 0) return;
        boolean[] failed = new boolean[1];
        int n = moveTree(staging, base, 0, failed);
        // v1.4.37-beta103 (P1) — only remove the staging tree when every
        // file moved: a refused move stays staged for the next start (the
        // old unconditional deleteTree dropped unmoved files — import data
        // loss).
        if (!failed[0]) deleteTree(staging);
        try {
            com.bolt.browser.util.Diag.logSync(this, failed[0]
                    ? "import applied " + n + " files (some stayed staged)"
                    : "import applied " + n + " files");
        } catch (Throwable ignored) {}
    }

    private static int moveTree(java.io.File srcDir, java.io.File dstDir, int n,
            boolean[] failed) {
        java.io.File[] fs = srcDir.listFiles();
        if (fs == null) return n;
        for (java.io.File f : fs) {
            if (f.isDirectory()) {
                n = moveTree(f, new java.io.File(dstDir, f.getName()), n, failed);
                try { f.delete(); } catch (Throwable ignored) {}
            } else {
                try {
                    java.io.File dst = new java.io.File(dstDir, f.getName());
                    dst.getParentFile().mkdirs();
                    if (dst.isDirectory()) { failed[0] = true; continue; }   // never trade a dir for a file
                    if (moveFileReplace(f, dst)) n++;
                    else failed[0] = true;
                } catch (Throwable ignored) { failed[0] = true; }
            }
        }
        return n;
    }

    /** v1.4.37-beta103 (P1) — API-24-safe move-over: renameTo first (same
     *  filesystem -> atomic overwrite), classic-stream copy fallback.
     *  the nio Files API is API 26+ (minSdk is 24: the old import
     *  failed on Android 7.x; only the caller's source delete remains). */
    private static boolean moveFileReplace(java.io.File src, java.io.File dst) {
        try {
            if (src.renameTo(dst)) return true;
        } catch (Throwable ignored) {}
        java.io.FileInputStream in = null;
        java.io.FileOutputStream out = null;
        try {
            in = new java.io.FileInputStream(src);
            out = new java.io.FileOutputStream(dst);
            byte[] buf = new byte[16384];
            int r;
            while ((r = in.read(buf)) > 0) out.write(buf, 0, r);
            try { out.getFD().sync(); } catch (Throwable ignored) {}
            try { out.close(); } catch (Throwable ignored) {}
            out = null;
            try { in.close(); } catch (Throwable ignored) {}
            in = null;
            return true;
        } catch (Throwable t) {
            try { dst.delete(); } catch (Throwable ignored) {}
            return false;
        } finally {
            if (out != null) { try { out.close(); } catch (Throwable ignored) {} }
            if (in != null) { try { in.close(); } catch (Throwable ignored) {} }
        }
    }

    private static void deleteTree(java.io.File f) {
        if (f == null || !f.exists()) return;
        java.io.File[] ch = f.listFiles();
        if (ch != null) for (java.io.File c : ch) deleteTree(c);
        try { f.delete(); } catch (Throwable ignored) {}
    }

    @Override
    public void onCreate() {
        super.onCreate();
        com.bolt.browser.util.Ui.init(this);
        String pn = processName();
        // v1.4.37-beta109 (P4.1) — enforce the 1 MB favicon cap on EVERY
        // launch (it used to fire only on the close-Bolt path, which is why
        // the owner's log still read favicons=2416kb).
        if (!pn.endsWith(":incognito")) {
            try {
                new Thread(() -> {
                    try { com.bolt.browser.util.FaviconStore.sweepOverBudget(getApplicationContext()); }
                    catch (Throwable ignored) {}
                }, "favicon-sweep").start();
            } catch (Throwable ignored) {}
        }
        // v1.4.19 — THE SUFFIX-FIRST LAW (the incognito crash-loop corpse,
        // root-caused from the user's diag.log: "Using WebView from more
        // than one process at once with the same data directory" on a
        // Realme RMX2020 / SDK 29, four pids cycling app-start -> crash,
        // each crash falling back to the NORMAL tabs menu). The OLD order
        // ran the "app start" Diag block FIRST — and that block calls
        // WebViewCompat.getCurrentWebViewPackage +
        // WebAuthnHelper.isPasskeySupportAvailable (WebViewFeature.
        // isFeatureSupported), BOTH of which LOAD THE WEBVIEW PROVIDER.
        // Once the provider is loaded, setDataDirectorySuffix throws
        // IllegalStateException, which the old `catch (Throwable ignored)`
        // SWALLOWED — so :incognito kept the DEFAULT data dir and every
        // WebView construction collided with the main process's
        // AwDataDirLock. The suffix must be the FIRST WebView-related
        // action in this process, before ANY WebViewFeature/WebViewCompat/
        // WebAuthnHelper call, before UserscriptEngine.init, before the
        // WebPool prewarm — and a failure is NEVER silent again: it logs
        // to Diag and sets the flag Tab.buildWeb reads to refuse WebView
        // construction against the shared dir (a graceful error beats a
        // crash loop).
        if (pn.endsWith(":incognito")) {
            try {
                WebView.setDataDirectorySuffix("boltinc");
                incognitoSuffixFailed = false;
                try {
                    com.bolt.browser.util.Diag.logSync(this,
                            "incognito data-dir suffix boltinc applied FIRST");
                } catch (Throwable ignored) {}
                // v1.4.37-beta17 (P4) — THE INCOGNITO COLD-START WIPE: the
                // exit-door and onDestroy wipes never run when the OS kills
                // the process (swipe-from-recents, an OEM reaper, a crash) —
                // so the NEXT incognito session silently reused the previous
                // one's cookies and localStorage from the suffixed data dir.
                // THE LAW: the FIRST thing the :incognito process does after
                // arming its own data dir is WIPE IT — cookies, web storage,
                // http auth — before any WebView is built or page loads. A
                // cleanly-exited session wipes twice (harmless); a killed one
                // finally stops leaking. The provider loads HERE for the
                // first time in this process, safely AFTER the suffix is set.
                try {
                    new Thread(() -> {
                        try {
                            android.webkit.CookieManager cm =
                                    android.webkit.CookieManager.getInstance();
                            cm.removeAllCookies(null);
                            cm.removeSessionCookies(null);
                            cm.flush();
                            android.webkit.WebStorage.getInstance().deleteAllData();
                            try {
                                android.webkit.WebViewDatabase
                                        .getInstance(getApplicationContext())
                                        .clearHttpAuthUsernamePassword();
                            } catch (Throwable ignored) {}
                            com.bolt.browser.util.Diag.logSync(getApplicationContext(),
                                    "incognito cold-start wipe done");
                        } catch (Throwable ignored) {}
                    }, "incognito-wipe").start();
                } catch (Throwable ignored) {}
            } catch (Throwable t) {
                incognitoSuffixFailed = true;
                try {
                    com.bolt.browser.util.Diag.logSync(this,
                            "incognito data-dir suffix FAILED cls="
                                    + t.getClass().getName() + " msg="
                                    + (t.getMessage() == null ? "" : t.getMessage()));
                } catch (Throwable ignored) {}
            }
        }
        // v1.3.20: persist every uncaught exception BEFORE the process dies —
        // field crash reports without a logcat capture were pure guesswork
        // through v1.3.19. The log is copied out via Bolt.copyDiag() from the
        // crash-notice page (or any page: Bolt bridge is registered on every
        // WebView). Chained to the previous handler so system crash handling
        // (dialog, process death) proceeds exactly as before.
        final Thread.UncaughtExceptionHandler prev =
                Thread.getDefaultUncaughtExceptionHandler();
        Thread.setDefaultUncaughtExceptionHandler((t, e) -> {
            // v1.4.37-beta110 (P1.1) — THE SMALL PRIVACY-SAFE RECORD FIRST:
            // class + thread + top 12 frames to files/crash/last.txt (no
            // message, no URLs/cookies/tokens) and the "crash caught" line,
            // BEFORE the heavier full-stack diag write below.
            try { com.bolt.browser.util.CrashLog.write(BoltApp.this, t, e); }
            catch (Throwable ignored) {}
            try {
                com.bolt.browser.util.Diag.logSync(BoltApp.this,
                        "UNCAUGHT " + (t == null ? "?" : t.getName()) + ": " + e);
                java.io.StringWriter sw = new java.io.StringWriter();
                e.printStackTrace(new java.io.PrintWriter(sw));
                com.bolt.browser.util.Diag.logSync(BoltApp.this, sw.toString());
            } catch (Throwable ignored) {}
            if (prev != null) prev.uncaughtException(t, e);
        });
        // v1.4.37-beta66 (ROOT 1) — THE startUpWebView REVERT (the
        // regression-recovery round). beta65's leg-B call raced the
        // provider: this call sat between the :incognito suffix block
        // above and the "app start" Diag block below, but THAT Diag
        // block calls WebViewCompat.getCurrentWebViewPackage +
        // WebAuthnHelper.isPasskeySupportAvailable — BOTH load the
        // provider ON THE MAIN THREAD — so the off-thread init was
        // defeated and RACED (the owner's 12:09 field log: startup
        // webview ms=1200 + the launch contention + the dropped touches;
        // Via 32 s / Bolt 71 s — the beta64-era baseline was Via 29 s /
        // Bolt 38 s). THE LAW: the call is GONE and the androidx.webkit
        // dependency is back at 1.15.0 (the bump was needed only for this
        // API); the WebPool prewarm below carries the cold start exactly
        // as beta64 — the one damper that never regressed. The line below
        // is the revert's own evidence (once per process), so the next
        // field log reads api=removed, not api=1 ms=1200.
        try {
            com.bolt.browser.util.Diag.logSync(this, "startup webview api=removed");
        } catch (Throwable ignored) {}
        try {
            String vn = "";
            try { vn = getPackageManager().getPackageInfo(getPackageName(), 0).versionName; }
            catch (Throwable ignored) {}
            // v1.3.21: the two facts every crash report was missing — which
            // Android System WebView build is on the device (renderer crashes
            // and the WebAuthn feature gate are both WebView-version facts)
            // and whether the WebAuthn/passkey engine is available at all.
            String wv = "";
            try {
                android.content.pm.PackageInfo wp =
                        androidx.webkit.WebViewCompat.getCurrentWebViewPackage(this);
                if (wp != null && wp.versionName != null) wv = " webview=" + wp.versionName;
            } catch (Throwable ignored) {}
            String wa = "";
            try {
                wa = " webauthn=" + (com.bolt.browser.util.WebAuthnHelper
                        .isPasskeySupportAvailable() ? "supported" : "UNSUPPORTED");
            } catch (Throwable ignored) {}
            com.bolt.browser.util.Diag.logSync(this,
                    "app start v" + vn
                            + " vc=" + com.bolt.browser.BuildConfig.VERSION_CODE
                            + " proc=" + pn
                            + " os=" + android.os.Build.VERSION.RELEASE
                            + "/sdk" + android.os.Build.VERSION.SDK_INT
                            + " dev=" + android.os.Build.MODEL
                            + wv + wa);
        } catch (Throwable ignored) {}
        // v1.4.37-beta110 (P1.1) — THE NEXT-LAUNCH CRASH READ: the previous
        // process died with a record -> name it (sig + top frame) and arm
        // the pending flag so the browser logs the crash-restore line and
        // Storage's crash class counts the record. Main process only.
        if (!pn.endsWith(":incognito")) {
            try {
                String[] last = com.bolt.browser.util.CrashLog.peekLast(this);
                if (last != null) {
                    com.bolt.browser.util.CrashLog.clearLast(this);
                    com.bolt.browser.util.CrashLog.setPending(true);
                    com.bolt.browser.util.Diag.logSync(this,
                            "crash last=" + last[0] + " top=" + last[1]);
                }
            } catch (Throwable ignored) {}
        }
        // v1.4.37-beta39 (P1) — THE STALE-PIN MIGRATION (the theme round's
        // root-cause leg: the field's device carried want=night +
        // renderer=1 stub=0 on light sites = a webDark=true pin the user
        // never explicitly chose — the pre-marker era's residue). Runs once
        // per device (webDarkMigrated), BEFORE any tab resolves a theme;
        // when it clears, the evidence line says so and the live tabs sweep
        // on the browser's own resume channel (webGen).
        try {
            if (com.bolt.browser.util.Prefs.get(this).migrateStaleWebDark()) {
                com.bolt.browser.util.Diag.logSync(this,
                        "theme migrate webDark cleared stale=1");
            }
        } catch (Throwable ignored) {}
        // (the suffix block that used to live here moved to the TOP of
        // onCreate — see the v1.4.19 suffix-first law above; this spot ran
        // too late, after the Diag block had already loaded the provider)
        // userscript engine: capture the app context early so GM storage reads
        // (gmValues/wrap) work before the first GM_xmlhttpRequest
        com.bolt.browser.scripts.UserscriptEngine.init(this);
        // v1.4.13 — THE WEBVIEW PRE-WARM (see core/WebPool.java): a spare,
        // never-attached WebView constructed 250 ms from now. Posted, not
        // inline: onCreate must not pay the ~300 ms constructor on the cold
        // start's critical path — the spare builds while the first frame is
        // already on screen, and every LATER new tab (and any activity that
        // races past the 250 ms mark) takes it instead of paying the stutter.
        // Runs in BOTH processes: the incognito suffix above was set earlier
        // in this same onCreate, synchronously, so the spare can only ever
        // land in the right data directory.
        // v1.4.37-beta4 (P7) — THE IDLE PREWARM: the FIXED +250 ms post
        // could land INSIDE the launch window under trim/CPU contention
        // (the field's prewarmMs=2223 main-thread block). The
        // construction now rides the main queue's IDLE moment (after the
        // first frame) and WebPool.prewarm SKIPS when a trim >= MODERATE
        // landed <2 s ago (worst case logged, skipped under contention).
        // An external door's synchronous prewarm (the beta3 P8 law) is
        // unchanged — the cost moves, it never doubles.
        appH.postDelayed(() -> {
            try {
                android.os.Looper.myQueue().addIdleHandler(
                        new android.os.MessageQueue.IdleHandler() {
                    @Override public boolean queueIdle() {
                        try { com.bolt.browser.core.WebPool.prewarm(BoltApp.this); }
                        catch (Throwable ignored) {}
                        return false;
                    }
                });
            } catch (Throwable ignored) {
                // a queue that refuses the idle handler keeps the honest
                // old shape (the prewarm posts directly)
                try { com.bolt.browser.core.WebPool.prewarm(BoltApp.this); }
                catch (Throwable ignored2) {}
            }
        }, 250L);
        // v1.4.37-beta4 (P7) — THE LAUNCH STAGING: tabs.json (73 tabs x
        // up-to-128 KB hist blobs) reads OFF-main while the activity
        // launches; the TabManager constructor streams METADATA on main
        // (skipValue per hist — the active tab keeps its synchronous
        // blob) and the blobs fill lazily off-main.
        try { com.bolt.browser.core.TabManager.warmAsync(this); }
        catch (Throwable ignored) {}
        // v1.4.37-beta28 (P1) — THE PROCESS-START WARM (the field report:
        // "the adblocks take a while to load, when I started the test
        // first time… the score was below 10% initially and then reached
        // 61% by end"). THE CORPSE: FilterEngine.warmAsync only ever ran
        // in BrowserActivity.onCreate — the ~660k-rule parse started only
        // after the whole activity UI had built, so the FIRST navigation
        // (home, a restored tab, an external link) raced the parse and
        // every request of the first seconds pipled through an unready
        // engine. THE LAW: the warm (the parse thread + the first-run
        // fetch) starts here, at the process start, the moment the app
        // object exists — the engine's ready line lands whole seconds
        // earlier (see the filters ready rules=N ms=N diag). The
        // BrowserActivity warm call stays (idempotent — the same thread
        // name, the fetch latch; the second warm is a no-op parse if the
        // first already finished, a re-parse only if lists landed since).
        try { com.bolt.browser.adblock.FilterEngine.warmAsync(this); }
        catch (Throwable ignored) {}
        // v1.4.37-beta28 (P1) — THE 72h AUTO-UPDATE (the list-drift law:
        // the field's lists age between manual "Update all" taps, and the
        // score drifts with them — the bars re-measured over today's lists
        // read a point or two above the field's aged copies). At most one
        // attempt per day, only lists older than 72h, guard-checked and
        // atomic exactly like Update all, unmetered networks only (the
        // voice-metered law's shape), and every landing re-warms the
        // engine through the side-build (no allow-window).
        try { com.bolt.browser.adblock.FilterEngine.autoUpdateAsync(this); }
        catch (Throwable ignored) {}
        // v1.3.48 — NIGHT SCREEN EVERYWHERE: one amber veil per activity
        // window (the v1.3.39 filter only tinted the browser's fl_root —
        // the "not in the tabs, not in the settings" field report).
        // Registered OUTSIDE the process check: the incognito process keeps
        // its own night prefs and gets the same mechanics. Recolors on every
        // resume so pref changes + the schedule re-evaluate immediately.
        registerActivityLifecycleCallbacks(new ActivityLifecycleCallbacks() {
            // v1.3.51 — INSTANT RE-SKIN (field: "make all changes appear
            // instant — appearance, workspace etc. All."): per-activity
            // theme stamps. A skin/mode/accent change made anywhere (the
            // Appearance picker, the quick panel's theme chip) re-themes
            // EVERY screen the moment it arrives — previously only the
            // browser recreated (its own themeHash check) and Appearance
            // itself; every other live screen (settings home, deep settings,
            // tabs switcher, workspaces, bookmarks…) kept the OLD skin until
            // the OS happened to rebuild it. Weak keys: a destroyed activity
            // never delays collection. Main-thread only (lifecycle
            // callbacks), no synchronization needed.
            private final java.util.WeakHashMap<Activity, int[]> themeSeen =
                    new java.util.WeakHashMap<>();

            @Override public void onActivityResumed(Activity a) {
                try { com.bolt.browser.util.NightScreen.apply(a); } catch (Throwable ignored) {}
                try {
                    // The BROWSER family runs its own richer recreate check
                    // (themeHash + skinGen, incl. layout changes like the
                    // address-bar position) — never double-recreate it. The
                    // camera scanner and the credential gate keep their
                    // continuous sessions; the skin is irrelevant there.
                    if (!(a instanceof com.bolt.browser.ui.BrowserActivity)
                            && !(a instanceof com.bolt.browser.ui.QrScanActivity)
                            && !(a instanceof com.bolt.browser.ui.LockActivity)) {
                        int stamp = com.bolt.browser.util.Fx.themeStamp(a);
                        int[] seen = themeSeen.get(a);
                        if (seen == null) themeSeen.put(a, new int[]{stamp});
                        else if (seen[0] != stamp) {
                            seen[0] = stamp;
                            a.recreate();   // re-theme NOW, before the user sees a stale frame
                        }
                    }
                } catch (Throwable ignored) {}
            }
            @Override public void onActivityDestroyed(Activity a) {
                try { com.bolt.browser.util.NightScreen.cleanup(a); } catch (Throwable ignored) {}
            }
            @Override public void onActivityCreated(Activity a, Bundle b) { }
            @Override public void onActivityStarted(Activity a) { }
            @Override public void onActivityPaused(Activity a) { }
            @Override public void onActivityStopped(Activity a) { }
            @Override public void onActivitySaveInstanceState(Activity a, Bundle b) { }
        });
        // storage hygiene (v1.3.12): purge orphaned/stale download part files
        // on every start — failed-download residue lives in the CACHE dir and
        // must never accumulate. Off the main thread; static on purpose so it
        // never constructs the download engine (no foreground services on a
        // cold start).
        if (!pn.endsWith(":incognito")) {
            // v1.3.27: turn a leftover media heartbeat into kill evidence
            // (MediaControlService.checkPrevDeath) BEFORE any UI runs —
            // BrowserActivity.onResume then reads lastDeathEvidence to offer
            // the background-survival dialog right after a killed session
            // ("music died while I read a PDF" finally leaves evidence).
            try {
                com.bolt.browser.media.MediaControlService.checkPrevDeath(this);
            } catch (Throwable ignored) {}
            // v1.4.37-beta104 (A3) — reclaim abandoned container profiles
            // (including the legacy bolt-container-* corpses) off the UI thread.
            try { com.bolt.browser.core.Tab.sweepContainerProfiles(this); }
            catch (Throwable ignored) {}
            registerActivityLifecycleCallbacks(new ActivityLifecycleCallbacks() {
                @Override public void onActivityStarted(Activity a) {
                    if (++startedActivities == 1) {
                        appH.removeCallbacks(bgEngage);
                        com.bolt.browser.media.MediaControlService.onAppForeground();
                        // v1.4.37-beta17 (P5): the skipped background pool
                        // refill re-arms on the foreground return
                        try { com.bolt.browser.core.WebPool.onForeground(); }
                        catch (Throwable ignored) {}
                    }
                }
                @Override public void onActivityStopped(Activity a) {
                    if (--startedActivities == 0) {
                        // immediate mark (timestamps the transition for the
                        // resume-guard's pause discrimination; v1.3.16: also
                        // takes background audio focus IMMEDIATELY — the engine
                        // decides within milliseconds whether backgrounded media
                        // may keep playing, and a 700 ms-late focus take meant a
                        // forced pause that the guard only reversed ~1 s later,
                        // i.e. the audible "slight pause" on leaving the app)...
                        com.bolt.browser.media.MediaControlService.onAppBackgrounding();
                        // ...debounced backstop engage (no-op if already engaged)
                        appH.postDelayed(bgEngage, 700);
                        // v1.4.37-beta39 (P0) — THE FLUSH DOOR + THE STOP-SLEEP
                        // LEG: the app left the foreground ENTIRELY (no activity
                        // of ours visible — in-app screens never land here, so
                        // Settings etc. never triggers this). Two laws ride:
                        // (a) Diag.flush() persists the buffered lines BEFORE
                        // the OS can kill the process (the log-survival law's
                        // lifecycle half); (b) background tabs idle past the
                        // user's own sleepAfter window (default 30 min) sleep
                        // NOW — a backgrounded Bolt holding live renderers is
                        // the top of the OEM kill list (the 92-tab process-kill
                        // class), and sleeping per the user's own policy costs
                        // nothing they did not already choose. Media tabs stay
                        // awake (TabSleep.canSleep's own law).
                        try { com.bolt.browser.util.Diag.flush(BoltApp.this); }
                        catch (Throwable ignored) {}
                        try {
                            com.bolt.browser.core.TabManager tmi =
                                    com.bolt.browser.core.TabManager.get(BoltApp.this);
                            int slept = com.bolt.browser.util.TabSleep
                                    .sleepIdleForStop(BoltApp.this, tmi);
                            if (slept > 0) {
                                com.bolt.browser.util.Diag.log(BoltApp.this,
                                        "tabs slept=" + slept + " on stop idle");
                            }
                        } catch (Throwable ignored) {}
                        // v1.4.37-beta40 (P0) — THE PRESSURE LEG (the full
                        // stop is the ONE reliable pre-kill door: the field's
                        // corpse had NO trim callback before lmkd shot the
                        // process — only this door fired, and its idle-only
                        // policy left ~85/91 WebViews resident). The idle leg
                        // above ran first (the beta39 law); the pressure pass
                        // now completes the survival move over its survivors:
                        // sleep every remaining sleepable tab REGARDLESS of
                        // idle age, keep recent 2-4 + media + active, cap the
                        // live WebViews ~12 (tabs slept=N pressure=0 + the
                        // mem pss= total= awake= stamp).
                        pressureSleep(0);
                    }
                }
                @Override public void onActivityCreated(Activity a, Bundle b) { }
                @Override public void onActivityResumed(Activity a) {
                    resumedActivity = a;   // v1.3.24: passkey consent dialog owner
                }
                @Override public void onActivityPaused(Activity a) {
                    if (resumedActivity == a) resumedActivity = null;
                }
                @Override public void onActivitySaveInstanceState(Activity a, Bundle b) { }
                @Override public void onActivityDestroyed(Activity a) { }
            });
            new Thread(() -> {
                try { com.bolt.browser.core.DownloadEngine.purgeStaleParts(BoltApp.this); }
                catch (Throwable ignored) {}
            }, "bolt-purge").start();
            // v1.3.82 — THE LAUNCHER GUARD: PackageManager component-enabled
            // state is PERSISTENT DEVICE STATE (it outlives process death,
            // force-stop AND updates). The v1.3.81 update removed the old
            // colorway aliases while the main activity carried a survived
            // explicit DISABLE — zero launcher components, the app invisible
            // and un-openable. Every process start now verifies the launcher
            // face and self-heals (stranded -> default bolt + pref reset).
            // The MY_PACKAGE_REPLACED receiver covers the can't-launch case.
            new Thread(() -> {
                try { com.bolt.browser.util.LauncherGuard.heal(BoltApp.this); }
                catch (Throwable ignored) {}
            }, "bolt-launcher-guard").start();
        }
        // make Android/data/com.bolt.browser exist (it never did: nothing ever
        // touched the external files dir). NOTE for users: on Android 11+ the
        // system hides Android/data from file managers regardless; the app's
        // real private data lives in /data/data/com.bolt.browser (root only),
        // and downloads/saved pages go to the folders picked in Settings.
        try { getExternalFilesDir(null); } catch (Throwable ignored) {}
        if (Build.VERSION.SDK_INT >= 26) {
            NotificationManager nm = getSystemService(NotificationManager.class);
            NotificationChannel ch = new NotificationChannel(CH_MEDIA,
                    getString(R.string.notification_channel_media),
                    NotificationManager.IMPORTANCE_LOW); // silent, stays in shade
            ch.setShowBadge(false);
            nm.createNotificationChannel(ch);
            NotificationChannel dl = new NotificationChannel(CH_DL,
                    getString(R.string.notification_channel_downloads),
                    NotificationManager.IMPORTANCE_LOW);
            dl.setShowBadge(false);
            nm.createNotificationChannel(dl);
            // v1.3.28: the watchdog's "Playback interrupted — tap to resume"
            // notice; DEFAULT importance so it heads-ups once and never rings
            // again (auto-cancel, no ongoing posts on this channel).
            NotificationChannel al = new NotificationChannel(CH_ALERT,
                    getString(R.string.notification_channel_alert),
                    NotificationManager.IMPORTANCE_DEFAULT);
            al.setShowBadge(false);
            nm.createNotificationChannel(al);
        }
    }

    /** v1.4.37-beta2 (P2) — the pool's trim hook: a MODERATE+ trim cancels
     *  the pending WebPool refill (a trim storm must never GROW the pool —
     *  the trim law's shape applied to the stutter damper).
     *  v1.4.37-beta39 (P0) — THE TRIM-SLEEP LEG: a trim at level >=
     *  TRIM_MEMORY_BACKGROUND (40 — the process is on the LRU kill list;
     *  UI_HIDDEN=20, the every-backgrounding noise, is deliberately
     *  EXCLUDED) sleeps every sleepable background tab NOW (media tabs
     *  stay awake — canSleep's own law; the active tab keeps its
     *  renderer). A backgrounded Bolt holding 92 live renderers is the
     *  top of the OEM kill list — releasing them under OS pressure is
     *  the survival move; the diag line names the level and the count.
     *  Main-thread: onTrimMemory delivers on the main thread — the
     *  view-detach law holds.
     *  v1.4.37-beta40 (P0) — THE PRESSURE DOOR: a trim at level >=
     *  TRIM_MEMORY_COMPLETE (80 — the system is BEGINNING to kill
     *  backgrounded processes; the field log had level=80 fire with the
     *  process still dying later) now takes the PRESSURE PASS instead:
     *  sleep all sleepable tabs REGARDLESS of idle age, keep recent 2-4
     *  + media + active, cap the live WebViews ~12 (TabSleep.
     *  sleepForPressure) — the beta39 40-79 leg (all-but-active) rides
     *  unchanged BELOW it. The diag pair names the door (tabs slept=N
     *  pressure=1) and stamps the memory state (mem pss=KB total=MB
     *  awake=N — the P9 stamp on trim). */
    @Override
    public void onTrimMemory(int level) {
        super.onTrimMemory(level);
        try { com.bolt.browser.core.WebPool.onTrim(level); } catch (Throwable ignored) {}
        // v1.4.37-beta4 (P7) — the trim clock the idle prewarm reads:
        // a trim >= MODERATE inside the last 2 s suspends the prewarm
        // (the field's prewarmMs=2223 main-thread block under trim
        // contention)
        if (level >= TRIM_MEMORY_MODERATE) {
            lastTrimAtMs = android.os.SystemClock.elapsedRealtime();
        }
        if (level >= TRIM_MEMORY_COMPLETE) {
            // v1.4.37-beta40 (P0) — the pressure door (keep recent 2-4 +
            // media + active, cap ~12 — the 91-tab OS-kill class)
            pressureSleep(1);
        } else if (level >= TRIM_MEMORY_BACKGROUND) {
            try {
                com.bolt.browser.core.TabManager tmi =
                        com.bolt.browser.core.TabManager.get(BoltApp.this);
                int keep = Math.max(0, tmi.active);
                int slept = com.bolt.browser.util.TabSleep
                        .sleepOthers(BoltApp.this, tmi, keep);
                if (slept > 0) {
                    com.bolt.browser.util.Diag.log(BoltApp.this,
                            "tabs slept=" + slept + " on trim level=" + level);
                }
            } catch (Throwable ignored) {}
        }
    }

    /** v1.4.37-beta40 (P0) — THE PRESSURE PASS + ITS MEMORY STAMP. Runs on
     *  the trim >= TRIM_MEMORY_COMPLETE door (pressure=1) and after the
     *  full-stop idle leg (pressure=0). The pass itself lives in
     *  TabSleep.sleepForPressure; this wrapper owns the DIAG pair the
     *  brief ordered: the door line (tabs slept=N pressure=) fires even
     *  when nothing was sleepable (a level-80 trim over an already-slept
     *  tab set is itself evidence), and the memory stamp (mem pss=KB
     *  total=MB awake=N — the PSS/totalMem ask) names the process's own
     *  footprint at the pressure moment so the NEXT field log can score
     *  the cap's honesty (awake= should sit <= 12 unless media-heavy). */
    private void pressureSleep(int pressure) {
        try {
            com.bolt.browser.core.TabManager tmi =
                    com.bolt.browser.core.TabManager.get(BoltApp.this);
            int slept = com.bolt.browser.util.TabSleep
                    .sleepForPressure(BoltApp.this, tmi);
            try {
                com.bolt.browser.util.Diag.log(BoltApp.this,
                        "tabs slept=" + slept + " pressure=" + pressure);
            } catch (Throwable ignored) {}
            try {
                long pss = android.os.Debug.getPss();   // KB (the process's own)
                long totalMb = 0L;
                try {
                    android.app.ActivityManager.MemoryInfo mi =
                            new android.app.ActivityManager.MemoryInfo();
                    android.app.ActivityManager am =
                            getSystemService(android.app.ActivityManager.class);
                    if (am != null) { am.getMemoryInfo(mi); totalMb = mi.totalMem >> 20; }
                } catch (Throwable ignored) {}
                int awake = 0;
                synchronized (tmi.tabs) {
                    for (com.bolt.browser.core.Tab t : tmi.tabs) {
                        if (t != null && t.web != null) awake++;
                    }
                }
                com.bolt.browser.util.Diag.log(BoltApp.this,
                        "mem pss=" + pss + "KB total=" + totalMb
                                + "MB awake=" + awake);
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta4 (P7) — the last trim >= MODERATE (elapsedRealtime). */
    public static volatile long lastTrimAtMs = -1L;

    static String processName() {
        if (Build.VERSION.SDK_INT >= 28) return Application.getProcessName();
        try {
            BufferedReader r = new BufferedReader(new FileReader("/proc/self/cmdline"));
            String s = r.readLine();
            r.close();
            return s == null ? "" : s.trim();
        } catch (Throwable e) {
            return "";
        }
    }
}
