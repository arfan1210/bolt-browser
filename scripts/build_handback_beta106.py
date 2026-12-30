#!/usr/bin/env python3
"""build_handback_beta104.py — anchor-slices the beta104 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and rebuilds the ONE
HANDBACK.md as the beta104 edition with the slices embedded verbatim.

Every anchor must resolve, every slice non-empty + BOUNDED + newline-
terminated, ZERO "{S_"/"{trail}" tokens survive, the code fences balanced —
or the builder exits non-zero without writing anything. The publish-trail
constants start as PENDING-TAG values (the pre-tag build, `--allow-pending`);
the records commit carries the verified ones.

--report prints every slice's byte size and writes nothing."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TRAIL = {
    "source_id": "PENDING-SOURCE-ID",
    "source_url": "https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta106",
    "releases_id": "PENDING-RELEASES-ID",
    "releases_url": "https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta106",
    "asset_sha": "PENDING-SHA",
    "asset_md5": "PENDING-MD5",
    "green_run": "PENDING-RUN",
    "gate_slice": "PENDING-SLICE",
    "robo_tally": "162/0/0/3",
    "head": "PENDING-HEAD",
    "local_bytes": "PENDING-BYTES",
    "local_headroom": "PENDING-HEADROOM",
}


def rd(p):
    return open(os.path.join(ROOT, p), encoding="utf8", errors="replace").read()


def slice_between(src, start, end, label, max_bytes=7000):
    a = src.find(start)
    if a < 0:
        sys.exit("HANDBACK anchor not found (%s): %r" % (label, start[:70]))
    b = src.find(end, a + len(start))
    if b <= a:
        sys.exit("HANDBACK end anchor not found (%s): %r" % (label, end[:70]))
    return checked(src[a:b], label, max_bytes)


def slice_to_text(src, start, end, label, max_bytes=7000):
    a = src.find(start)
    if a < 0:
        sys.exit("HANDBACK anchor not found (%s): %r" % (label, start[:70]))
    if not start.startswith(" "):
        a = src.rfind("\n", 0, a) + 1
    b = src.find(end, a + len(start))
    if b <= a:
        sys.exit("HANDBACK end anchor not found (%s): %r" % (label, end[:70]))
    b = src.find("\n", b)
    return checked(src[a:b + 1], label, max_bytes)


def checked(out, label, max_bytes):
    if len(out.strip()) < 20:
        sys.exit("HANDBACK slice too small (%s)" % label)
    if not out.endswith("\n"):
        out += "\n"
    if len(out.encode("utf8")) > max_bytes:
        sys.exit("HANDBACK slice RUNAWAY (%s): %d bytes, bound %d"
                 % (label, len(out.encode("utf8")), max_bytes))
    SIZES[label] = len(out.encode("utf8"))
    return out


SIZES = {}
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
TF = rd("app/src/test/java/com/bolt/browser/core/ContainerSeedTest.java")
SHA = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
IDS = rd("app/src/main/res/values/ids.xml")
SIM = rd("scripts/SimSeedClone.java")
DIAG = rd("app/src/main/java/com/bolt/browser/util/Diag.java")
APP = rd("app/src/main/java/com/bolt/browser/BoltApp.java")
VAULT = rd("app/src/main/java/com/bolt/browser/util/PasswordVault.kt")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
NS = rd("app/src/main/java/com/bolt/browser/util/NightScreen.kt")
SC = rd("app/src/main/java/com/bolt/browser/adblock/ShieldCompat.java")
MC = rd("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
T103 = rd("app/src/test/java/com/bolt/browser/util/CompatSafeTest.java")
VS = rd("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")

S = {}
# ---- the standing beta93 search-crash fix (UNTOUCHED this round)
S["S_ids"] = slice_to_text(IDS, "    <!-- v1.4.37-beta93 (P1) — the settings-search pooled row",
                           "</resources>", "S_ids")
S["S_bind"] = slice_to_text(SHA, "    private void bindResultRow(int slot, Entry e) {",
                           "row.setVisibility(android.view.View.VISIBLE);\n    }", "S_bind")
# ---- STANDING — the container-cookie laws (dead for seeding, pinned history)
S["S_resolver"] = slice_to_text(BA, "    public static String containerProfileDirFromRegistry(",
                                'Pattern.compile("Profile [0-9]{1,9}");', "S_resolver")
S["S_loop"] = slice_between(BA, "    protected int copyCookiesToJar(android.webkit.CookieManager dst,",
                           "                    String cookies = src.getCookie(targetUrl);", "S_loop")
CD = rd("app/src/main/java/com/bolt/browser/core/CookieDb.java")
S["S_values"] = slice_between(CD, "    /** (B) the VALUES: one getCookie read per distinct (host, path) of the",
                              "    /** the copy + the write; returns the counts", "S_values")
S["S_syncwrite"] = slice_to_text(CD, "            // the writes — v1.4.37-beta97 (P1): the SYNC form",
                                 "dst.setCookie(urlOf(r), setCookieLine(r, liveValues.get(i)));", "S_syncwrite")
S["S_wiring"] = slice_to_text(BA, "                // v1.4.37-beta96 (P1) — THE MERGE-COPY is the PRIMARY carryover:",
                              'final boolean held = navDone || midFlow[0];', "S_wiring", 9000)
S["S_head"] = slice_to_text(BA, "    protected void retryContainerManagerClone(final int n) {",
                           "if (containerCarried(n) || seedState(n) == SEED_DONE) return;", "S_head")
# ---- STANDING — the beta101 profile namespace (Tab.java)
S["S_ns"] = slice_between(TAB,
                          "    // ------------------------------------------------------------ v1.4.37-beta101 (P1)",
                          "    // v1.4.37-beta102 (P1) — THE ORPHAN SWEEP",
                          "S_ns", 24000)
S["S_cmfunc"] = slice_between(TAB, "    public static CookieManager cookieManagerFor(int n) {",
                             "    /** v1.4.37-beta83 — Clear cookies and WebStorage for container [n] so a",
                             "S_cmfunc", 4000)
S["S_cm"] = slice_to_text(TAB, "        // v1.4.37-beta100 (P1) — every container reads its OWN profile",
                          "CookieManager cm = cookieManagerFor(profileId);", "S_cm")
# ---- P1 THE ORPHAN SWEEP (Tab.java)
S["S_prune"] = slice_between(TAB,
                             "    // v1.4.37-beta102 (P1) — THE ORPHAN SWEEP",
                             "    /** v1.4.37-beta35 (P4/P8) — a context whose configuration carries the",
                             "S_prune", 24000)
# ---- P2 THE NO-WAIT DOOR (Tab.java + BrowserActivity.java)
S["S_armed"] = slice_between(TAB,
                             "    /** v1.4.37-beta102 (P2) — IS A COPY SEED STILL ARMED",
                             "    static void putSeedOutcome(int n, String[] outcome) {",
                             "S_armed", 2000)
S["S_nowait"] = slice_to_text(BA,
                              "            // v1.4.37-beta102 (P2) — THE NO-WAIT DOOR: a copy seed still",
                              "long t0 = android.os.SystemClock.uptimeMillis();",
                              "S_nowait", 2000)
# ---- STANDING — the beta101 whole-profile seed (Tab.java)
S["S_seed"] = slice_between(TAB, "    static String[] seedContainerFromMain(Context c, int n,",
                           "    /** v1.4.37-beta100 (P2) — THE SNAPSHOT", "S_seed", 12000)
S["S_snap"] = slice_between(TAB, "    private static String copyCookieSnapshot(java.io.File src, java.io.File destDir) {",
                           "    public static WebView createContainerWeb(Context c, int n, boolean night) {",
                           "S_snap", 16000)
S["S_seedorder"] = slice_to_text(TAB, "            // v1.4.37-beta100 (P2) — THE FILE-CLONE SEED rides the",
                                "MutableContextWrapper wctx =", "S_seedorder", 5000)
# ---- STANDING — the open + the construction resolution (BrowserActivity.java)
S["S_alloc"] = slice_to_text(BA, "            t.profileId = n;\n            t.isHome = true;\n"
                            "            // v1.4.37-beta101 (P1) — EVERY container open gets a BRAND-NEW",
                            "synchronized (containerCookieInject) { containerCookieInject.remove(n); }",
                            "S_alloc", 4000)
S["S_open"] = slice_between(BA, "            if (copyMain) {\n"
                            "                // v1.4.37-beta100 (P1+P2) — THE OWNER'S LAW: a Copy-of-main",
                            "            tm.scheduleSave();", "S_open", 9000)
S["S_resolution"] = slice_to_text(BA, "            // v1.4.37-beta40 (P6) — the first-construction moment",
                                 "containerSeedReadback(nS);", "S_resolution")
S["S_readback"] = slice_between(BA, "    protected void containerSeedReadback(final int n) {",
                               '    /** cookie NAMES per line', "S_readback")
# ---- the probes
S["S_test"] = slice_between(TF, "    /** v1.4.37-beta101 (P2) — the WHOLE-PROFILE seed:",
                           "    /** v1.4.37-beta102 (P1) / beta104 (A3) — THE ORPHAN SWEEP:", "S_test", 7000)
S["S_test102"] = slice_between(TF, "    /** v1.4.37-beta102 (P1) / beta104 (A3) — THE ORPHAN SWEEP:",
                              "    /** v1.4.37-beta106 (P1) — THE STORAGE RECLAMATION PROBE:",
                              "S_test102", 9000)
# ---- P1 THE API-24 SAFE FORMS (beta103)
S["S_diag"] = slice_between(DIAG, "    /** v1.4.37-beta103 (P1) — API-24-safe file read",
                            "    /** last {@code maxChars} of the log", "S_diag", 2500)
S["S_import"] = slice_between(APP, "        boolean[] failed = new boolean[1];",
                              "    private static void deleteTree(java.io.File f) {", "S_import", 6000)
S["S_vault"] = slice_between(VAULT, "            val target = encFile(c)",
                             "            unreadable = false", "S_vault", 2000)
S["S_filter"] = slice_to_text(FE, "            // v1.4.37-beta103 (P1) — API-24-safe join",
                              'return (allow ? "@@" : "") + pat + "$" + j;', "S_filter", 1500)
S["S_ba"] = slice_to_text(BA, "    protected final java.lang.ThreadLocal<int[]> containerCopyAttrs =",
                          "protected int[] initialValue() { return new int[2]; }", "S_ba", 1500)
S["S_bajoins"] = slice_to_text(BA, "                    if (!bases.isEmpty()) {",
                               'TextUtils.join(",", bases));', "S_bajoins", 900)
S["S_night"] = slice_to_text(NS, "        // v1.4.37-beta103 (P1) — API-24-safe clock",
                             "+ cal.get(java.util.Calendar.MINUTE)", "S_night", 900)
S["S_shield"] = slice_to_text(SC, "    // v1.4.37-beta103 (P1) — API-24-safe set",
                              "new ConcurrentHashMap<String, Boolean>());", "S_shield", 700)
S["S_fg"] = slice_between(MC, "            androidx.core.content.ContextCompat.startForegroundService(c, i);",
                          "\n        } catch (Throwable t) {", "S_fg", 600)
S["S_test103"] = slice_between(T103, "    /** THE DIAG TAIL PROBE", "    // end compat probes",
                               "S_test103", 3500)
S["S_sim"] = slice_between(SIM, "    public static void main(String[] args) {",
                           'System.out.println(fails == 0 ? "ALL GREEN"', "S_sim", 11000)


TM = rd("app/src/main/java/com/bolt/browser/core/TabManager.java")
WK = rd("app/src/main/java/com/bolt/browser/util/Workspaces.kt")
WA = rd("app/src/main/java/com/bolt/browser/ui/WorkspacesActivity.kt")
MANI = rd("app/src/main/AndroidManifest.xml")
WT = rd("app/src/test/java/com/bolt/browser/util/WorkspacesTabTest.java")
S["S_copybytes"] = slice_between(CD,
    "    /** v1.4.37-beta103 (P1) — API-24-safe byte copy",
    "    public static Copy read(Context c, List<Row> out) {",
    "S_copybytes", 1200)
# ---- v1.4.37-beta104 (A1/A2/A3/A4 + C1-C13 + the Fresh-on-reused-slot fix)
S["S_b104_id"] = slice_between(TAB,
    "    /** v1.4.37-beta104 (A1) — does slot [n] already have a persistent",
    "    /** v1.4.37-beta106 (P1) — THE CLOSE RECLAIM.",
    "S_b104_id", 3500)
S["S_b104_buildweb"] = slice_between(TAB,
    "        // v1.4.37-beta104 (A1/A2): resolve the tab's persistent profile name",
    "        if (profileId > 0 && !incognito && containerProfilesSupported(c)) {",
    "S_b104_buildweb", 1500)
S["S_b104_picker"] = slice_between(BA,
    "    protected int nextFreeContainerId() {",
    "    /** v1.4.37-beta36 (P9) — the container's own opener",
    "S_b104_picker", 5000)
S["S_b104_open"] = slice_between(BA,
    "    protected void openContainerTab(int n, boolean copyMain) {",
    "            // Always clear stale injection flags for this slot first.",
    "S_b104_open", 4500)
S["S_b104_toast"] = slice_between(BA,
    "            final boolean mp = Tab.containerProfilesSupported(this);\n            if (copyMain && mp && existingProfile) {",
    "            // v1.4.37-beta100 (P2) — THE LOSSY COPY",
    "S_b104_toast", 2800)
S["S_b104_tm"] = slice_between(TM,
    '                    case "cpn": {',
    "                    default: jr.skipValue();",
    "S_b104_tm", 1500)
S["S_b104_reclaim"] = slice_to_text(TAB,
    "                // v1.4.37-beta104 (A3) — THE LEGACY RECLAIM: registered",
    "                }\n            }\n        } catch (Throwable ignored) {}",
    "S_b104_reclaim", 3500)
S["S_b104_sweep"] = slice_between(TAB,
    "    /** v1.4.37-beta104 (A3) — app-start sweep",
    "    /** v1.4.37-beta35 (P4/P8) — THE SCHEME-TRUTH RESOLVER",
    "S_b104_sweep", 9000)
S["S_b104_app"] = slice_to_text(APP,
    "            // v1.4.37-beta104 (A3) — reclaim abandoned container profiles",
    "            registerActivityLifecycleCallbacks(new ActivityLifecycleCallbacks() {",
    "S_b104_app", 800)
S["S_b104_wk"] = slice_between(WK,
    "    /** v1.4.37-beta104 (A2/A4) — restore the tab's persistent container",
    "    /** the live GROUPS array, copied (the snapshot owns a stable record). */",
    "S_b104_wk", 2000)
S["S_b104_wa"] = slice_to_text(WA,
    '                if (o.has("pid")) { val pd = o.optInt("pid"); if (pd > 0) t.profileId = pd }',
    '                Workspaces.restoreTabIdentity(o, t)',
    "S_b104_wa", 900)
S["S_b104_mani"] = slice_to_text(MANI,
    '    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_DATA_SYNC" />',
    '    <uses-permission android:name="android.permission.VIBRATE" />',
    "S_b104_mani", 800)
S["S_b104_screen"] = slice_between(MC,
    "            androidx.core.content.ContextCompat.registerReceiver(this, screenRx, f,",
    "        } catch (Throwable ignored) {}",
    "S_b104_screen", 900)
S["S_b104_media"] = slice_between(MC,
    "            // v1.4.37-beta104 (C6): explicit mediaPlayback type via",
    "        } catch (Throwable ignored) { }\n    }",
    "S_b104_media", 900)
S["S_b104_alarm"] = slice_between(MC,
    "            // v1.4.37-beta104 (C8): Android 12+ exact-alarm permission gate.",
    "        } catch (Throwable t) {",
    "S_b104_alarm", 1400)
S["S_b104_noisy"] = slice_between(MC,
    "                androidx.core.content.ContextCompat.registerReceiver(this, noisy,",
    "                noisyRegistered = true;",
    "S_b104_noisy", 700)
S["S_b104_test"] = slice_between(TF,
    "    /** v1.4.37-beta104 (A1) — a slot's persisted profile identity is stable",
    "    /** v1.4.37-beta102 (P2) — seedCopyArmed reflects the one-shot copy want",
    "S_b104_test", 5500)
S["S_b104_wt"] = slice_between(WT,
    "    @Test\n    public void restoreTabIdentity_restoresHistAndContainerProfile()",
    "    // end beta104 workspace probes",
    "S_b104_wt", 1500)

VH = rd("app/src/main/assets/voice.html")
SVT = rd("app/src/test/java/com/bolt/browser/ui/SplitViewTest.java")
# ---- v1.4.37-beta105 (P1 split repair + P2 voice search commit)
S["S_b105_core"] = slice_between(BA,
    "    /** true when the split pair is mounted (guards the sweep + showTab). */",
    "    /** v1.4.37-beta34 (P4) — THE ENTER: current tab on top",
    "S_b105_core", 22000)
S["S_b105_enter"] = slice_between(BA,
    "    /** v1.4.37-beta34 (P4) — THE ENTER: current tab on top",
    "    /** v1.4.37-beta105 (P1) — the beta34 focus wrapper used to strip its",
    "S_b105_enter", 10000)
S["S_b105_exit"] = slice_between(BA,
    "    protected void exitSplitView(boolean toast) {",
    "    /**\n     * v1.3.25 — the media tab's",
    "S_b105_exit", 2200)
S["S_b105_showtab"] = slice_between(BA,
    "        if (splitOn()) {\n            // v1.4.37-beta105 (P1) — THE PAIR-INTEGRITY LAW",
    "        // v1.4.37 wip5 (P2) — the edge exclusions re-apply",
    "S_b105_showtab", 3000)
S["S_b105_voice"] = slice_between(VS,
    "        /** v1.4.37-beta105 (P1) — cancel the post-Done result timer. */",
    "        private fun stopSys() {",
    "S_b105_voice", 6000)
S["S_b105_voiceres"] = slice_between(VS,
    "                    override fun onResults(results: android.os.Bundle?) {",
    "                    override fun onReadyForSpeech(p: android.os.Bundle?) {}",
    "S_b105_voiceres", 3500)
S["S_b105_voicehtml"] = slice_between(VH,
    "// v1.4.37-beta105 (P1) — THE PIPE-BUILD LAW",
    "window.__reset = function () {",
    "S_b105_voicehtml", 2500)
S["S_b105_test"] = slice_to_text(SVT,
    "@RunWith(RobolectricTestRunner.class)",
    'assertTrue("the surviving web tab stays in the list", a.tm.tabs.contains(web));',
    "S_b105_test", 14000)
# ---- v1.4.37-beta106 (P1 reopen removal + reclaim, P2 storage, P3 cache)
CG = rd("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
DW = rd("app/src/main/java/com/bolt/browser/util/DataWipe.java")
S["S_b106_reclaim"] = slice_between(TAB,
    "    /** v1.4.37-beta106 (P1) — THE CLOSE RECLAIM.",
    "    /** v1.4.37-beta101 (P1) — allocate + persist a BRAND-NEW profile name for",
    "S_b106_reclaim", 16000)
S["S_b106_stale"] = slice_between(TAB,
    "    /** v1.4.37-beta106 (P1) — stale persisted mappings",
    "    /** prune off the UI thread (allocContainerProfileName calls this). */",
    "S_b106_stale", 12000)
S["S_b106_close"] = slice_between(TM,
    "        // v1.4.37-beta106 (P1) — THE CLOSE RECLAIM: a closed container's",
    "        // v1.3.39 TAB TRASH",
    "S_b106_close", 3000)
S["S_b106_close2"] = slice_between(TM,
    "        // v1.4.37-beta106 (P1) — reclaim NOW (off the UI thread)",
    "        synchronized (tabs) {\n            if (active >= tabs.size()) active = tabs.size() - 1;",
    "S_b106_close2", 2500)
S["S_b106_picker"] = slice_between(BA,
    "            // v1.4.37-beta106 (P1) — THE REOPEN DOOR IS RETIRED",
    "    /** v1.4.37-beta36 (P9) — the container's own opener",
    "S_b106_picker", 4000)
S["S_b106_cache"] = slice_between(CG,
    "    /** v1.4.37-beta106 (P1.2) — THE CACHE BUDGET ENFORCER.",
    "    @JvmStatic\n    @JvmOverloads\n    fun check(app: Context, startup: Boolean, web: WebView? = null) {",
    "S_b106_cache", 10000)
S["S_b106_wipe"] = slice_between(DW,
    "        // v1.4.37-beta106 (P1) — THE APP-WIDE CLEAR also wipes every",
    "        if (cache) {\n            // clearCache(true)",
    "S_b106_wipe", 2000)
S["S_b106_wipe2"] = slice_between(DW,
    "    /** v1.4.37-beta106 (P1) — the profile names of the OPEN container tabs",
    "    /**\n     * Async cache delete for the interactive clear path",
    "S_b106_wipe2", 3000)
S["S_b106_test"] = slice_between(TF,
    "    /** v1.4.37-beta106 (P1) — THE STORAGE RECLAMATION PROBE",
    "    private static void writeText(File f, String s) throws Exception {",
    "S_b106_test", 20000)

# ---- v1.4.37-beta106 EXPANDED (storage-truth + adjustable split)
ST = rd("app/src/main/java/com/bolt/browser/util/StorageTruth.kt")
SIS = rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
S["S_b106_st_break"] = slice_between(ST,
    "        fun walkWeb(base: File, dir: File, rel: String) {",
    "        } catch (_: Throwable) {}\n\n        val total =",
    "S_b106_st_break", 9000)
S["S_b106_st_reclaim"] = slice_between(ST,
    "    fun deepReclaim(ctx: Context, force: Boolean = false): LongArray {",
    "        val after = measure(app)\n        val measured",
    "S_b106_st_reclaim", 8000)
S["S_b106_st_reclaim2"] = slice_to_text(ST,
    "        val measured = Math.max(0L, before.totalBytes - after.totalBytes)",
    'Diag.log(app, after.line("deep-after"))',
    "S_b106_st_reclaim2", 2000)
S["S_b106_st_caps"] = slice_between(ST,
    "object StorageTruth {",
    "    /** brief P1.2 default thresholds (stored overrides ride Prefs) */",
    "S_b106_st_caps", 2500)
S["S_b106_st_shutdown"] = slice_to_text(ST,
    "    fun clearDerivedOnShutdown(ctx: Context): Long {",
    'Diag.log(app, "storage derivedCleared freedMB=" + mb(freed) + " items=" + deleted[0])',
    "S_b106_st_shutdown", 1500)
S["S_b106_split"] = slice_between(BA,
    "    /** v1.4.37-beta106 (P2) — the integer percent label for the split ratio. */",
    "    /** v1.4.37-beta36 (P9) — the container's own opener",
    "S_b106_split", 30000)
S["S_b106_budget_ui"] = slice_between(SIS,
    "    /** v1.4.37-beta106 (P1.2) — the Storage budget dialog",
    "    /** v1.3.82 — the Storage row's dialog:",
    "S_b106_budget_ui", 4000)
S["S_b106_test2"] = slice_between(TF,
    "    /** v1.4.37-beta106 (P1.1) — the storage breakdown names every class",
    "    private static String repeat(char ch, int n) {",
    "S_b106_test2", 14000)
S["S_b106_split_test"] = slice_between(SVT,
    "    /** v1.4.37-beta106 (P2) — the divider ratio persists, restores on the",
    "    /** v1.4.37-beta106 (P2) — a drag moves the ratio live and release",
    "S_b106_split_test", 6000)

HANDBACK = r"""# HANDBACK — v1.4.37-beta106 (Round 4 HOTFIX 15: THE STORAGE-TRUTH + ADJUSTABLE-SPLIT ROUND)

versionCode 253 / "1.4.37-beta106" on wip/v1437 (main UNMOVED). Base =
beta105 vc252 (6e384568). Written by freebuff for the next brain: this
file is COMMITTED, not chatted. §3 carries anchor-sliced code from the LIVE
files (no hand-typed code, no placeholder); §4 is the evidence; §6 is the
audit reasoning.

## (1) WHAT THE ROUND DID

| Item | State | The proof |
| --- | --- | --- |
| A1 persistent container identity: close+reopen keeps the container's own account; `cpn` persists in tabs.json + workspaces.json | DONE | test_v1525 B1-B6; ContainerSeedTest |
| A1 fix Fresh on a reused slot: Fresh never wipes a persisted identity; it routes to a brand-new slot/profile; isolate also uses a fresh slot | DONE | test_v1525 B2b; ContainerSeedTest; S_b104_picker/S_b104_open |
| A2 workspace switch restores each tab's own `cpn`; slot ids reserved across saved workspace tabs | DONE | test_v1525 B4-B6; WorkspacesTabTest |
| A3 ~43 MB legacy `bolt-container-*` profiles reclaimed; startup sweep | DONE | test_v1525 C1/C2; ContainerSeedTest |
| A4 workspace back-history restored (`hist`) on switch | DONE | test_v1525 D1; WorkspacesTabTest |
| C1-C13 Android 12-14 compat sweep | DONE | test_v1525 E (C1-C13b) |
| Honest container toasts/diag: reopened container says "reattached its own saved session" + `copy jar=reattached`; only a real first copy says "seeded from main's logins" | DONE | test_v1525 B2b |
| Standing beta93/beta100-103 laws + gates | KEPT | test_v1522..test_v1525 |
| P1 beta105 split view: web top + fresh home bottom mount; home top refused before the tab; focus via SplitPane; object-tracked pair + remount + exit detach | DONE | test_v1526 B1-B9; SplitViewTest |
| P2 beta105 voice to search: Done/Song commit Tier A words (finishSys + watchdog + no-match retry); voice.html pipe rebuild | DONE | test_v1526 C1-C6 |
| P1 beta106 reopen removed: picker offers only Copy of main / Fresh; closed tab identity cleared before undo | DONE | test_v1527 B1-B4 |
| P2 beta106 close-time reclaim: profile dir deleted off the UI thread; diag `container close n=N profile=... delete=1|0 freedBytes=...`; stale mappings swept | DONE | test_v1527 C1-C5; ContainerSeedTest.closeContainerTab_deletesProfileDir_immediately |
| P3 beta106 cache budget: 50 MB per-profile cap + 200 MB data budget; named Profile dirs walked; Close Bolt / Clear browsing data wipe non-open profiles | DONE | test_v1527 D1-D5; ContainerSeedTest cache probes |
| FINAL GATE test_v1527 | GREEN, wired after test_v1526 | sections A-F |

## (2) THE AUDIT FINDINGS

| Item | Finding | Fix |
| --- | --- | --- |
| A1 | close+reopen lost the container account (new slot/profile re-seeded) | persistent `cpn` identity reattaches the slot's own jar |
| A1 Fresh | Fresh on a reused slot wiped the saved container account | Fresh skips persisted slots, routes to a new slot/profile; clear guard `!existingProfile` |
| A2 | workspace switch could swap two containers' jars | `cpn` in tab/workspace JSON + restoreTabIdentity; reserve pids across saved workspaces |
| A3 | legacy `bolt-container-*` dirs stayed on disk (~43 MB) | prune registered legacy dirs (kept paths protected) + app-start sweep |
| A4 | workspace switch dropped back-history | snapshot captures `hist`, switch restores `histBlob` |
| C1-C13 | Android 12-14 crashes/limits (receivers, FGS type, exact alarm, PendingIntent, POST_NOTIFICATIONS, MediaStore, channels) | compat sweep + gate section E |
| Toast/diag | reused slot claimed "seeded from main's logins" | branch on existingProfile: reattached vs seeded |
| beta106 P1 | container close left reopen UI + identity reserved | reopen door removed; close clears identity + mapping |
| beta106 P2 | closed container profile dir stayed on disk | immediate reclaim + exact diag; stale mapping sweep |
| beta106 P3 | cache could outgrow per-profile/total budget; Clear/Close left closed profiles | 50 MB/200 MB budget enforcer + non-open profile wipe |

## (3) THE CODE (anchor-sliced from the live files)

### 3.0 STANDING — the beta93 settings-search crash fix + container-cookie history
```xml
{S_ids}```
```java
{S_bind}```
```java
{S_resolver}```
```java
{S_loop}```
```java
{S_values}```
```java
{S_copybytes}```
```java
{S_syncwrite}```
```java
{S_wiring}```
```java
{S_head}```

### 3.1 STANDING — the beta101 profile namespace + beta104 persistent identity
```java
{S_ns}```
```java
{S_cmfunc}```
```java
{S_cm}```
```java
{S_b104_id}```
```java
{S_b104_buildweb}```

### 3.2 STANDING — the beta102 orphan sweep + beta104 legacy reclaim
```java
{S_prune}```
```java
{S_armed}```
```java
{S_nowait}```
```java
{S_b104_reclaim}```
```java
{S_b104_sweep}```
```java
{S_b104_app}```

### 3.3 STANDING — the beta101 whole-profile seed
```java
{S_seed}```
```java
{S_snap}```
```java
{S_seedorder}```

### 3.4 A1/A2 — container open, picker, Fresh guard, honest toasts/diag
```java
{S_b104_picker}```
```java
{S_b104_open}```
```java
{S_alloc}```
```java
{S_open}```
```java
{S_b104_toast}```
```java
{S_resolution}```
```java
{S_readback}```
```java
{S_b104_tm}```

### 3.5 A4 — workspace back-history + cpn restore
```kotlin
{S_b104_wk}```
```kotlin
{S_b104_wa}```

### 3.6 C1-C13 — Android 12-14 compatibility
```xml
{S_b104_mani}```
```java
{S_b104_screen}```
```java
{S_b104_media}```
```java
{S_b104_alarm}```
```java
{S_b104_noisy}```

### 3.7 STANDING — beta103 API-24 safe forms + import keep
```java
{S_diag}```
```java
{S_import}```
```kotlin
{S_vault}```
```java
{S_filter}```
```java
{S_ba}```
```java
{S_bajoins}```
```kotlin
{S_night}```
```java
{S_shield}```
```java
{S_fg}```

### 3.8 THE PROBES
```java
{S_b104_test}```
```java
{S_b104_wt}```
```java
{S_test103}```
```java
{S_test}```
```java
{S_test102}```
```java
{S_sim}```

### 3.9 v1.4.37-beta105 — the split-view repair + the voice search commit
```java
{S_b105_showtab}```
```java
{S_b105_core}```
```java
{S_b105_enter}```
```java
{S_b105_exit}```
```kotlin
{S_b105_voice}```
```kotlin
{S_b105_voiceres}```
```html
{S_b105_voicehtml}```
```java
{S_b105_test}```

### 3.10 v1.4.37-beta106 — storage reclamation + reopen removal + cache budget
```java
{S_b106_reclaim}```
```java
{S_b106_stale}```
```java
{S_b106_close}```
```java
{S_b106_close2}```
```java
{S_b106_picker}```
```kotlin
{S_b106_cache}```
```java
{S_b106_wipe}```
```java
{S_b106_wipe2}```
```java
{S_b106_test}```
```kotlin
{S_b106_st_caps}```
```kotlin
{S_b106_st_break}```
```kotlin
{S_b106_st_reclaim}```
```kotlin
{S_b106_st_reclaim2}```
```kotlin
{S_b106_st_shutdown}```
```java
{S_b106_split}```
```java
{S_b106_budget_ui}```
```java
{S_b106_test2}```
```java
{S_b106_split_test}```

## (4) THE EVIDENCE (the publish trail rides scripts/v1437b106/)

- PRE-PUBLISH: this is the beta106 pre-tag build. The PENDING-TAG trail
  values below fill in the records commit after the GitHub workflow run.
- THE PRISTINE RED: scripts/instant_load_probe_beta106.py on the pristine
  beta105 head (6e384568) -> exit 1, RED 18, naming the beta106 laws.
- THE GREEN SIDE: the local ladder passes with the same 14 env-only
  failures (toolchain/jar/playwright paths); new rungs test_v1527 and
  test_v1528 are GREEN. The Robolectric suite {robo_tally} (beta105's 154 +
  beta106's 8 probes: 6 ContainerSeedTest incl. breakdown/deep-reclaim/
  64MB budget, 2 SplitViewTest divider drag/preset probes).
- THE BUILD: APK {local_bytes} B (HEADROOM {local_headroom} B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing: BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head {head}; CI run {green_run}; SOURCE release {source_id}
  ({source_url}) then RELEASES {releases_id} ({releases_url}),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta106.apk sha256
  {asset_sha} (md5 {asset_md5}); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1527 (the 199th rung, dated re-point): A version/changelog; B P1
  reopen removed; C P2 close-time reclaim + stale sweep; D P3 cache budget;
  E probes + fences (CI label 162/0/0/3); F standing beta104/105 laws.
- test_v1528 (the 200th rung): A version/expanded entry; B true breakdown +
  honest measured bytes; C budget on true measure + Storage budget row;
  D via=close reclaim + wipe; E deep reclaim once + caps 32/20/8/64K/4/16;
  F divider drag/presets/min120/persist/restore/diag/rotation; G probes,
  ladder wiring, CI copies byte-identical, standing gates.
- instant_load_probe_beta106: RED on the pristine beta104 tree, GREEN here.
- repin_gates_1527 (252/beta105 -> 253/beta106, CI label 162/0/0/3 on
  both byte-identical CI copies).
- HANDBACK.md REBUILT as the beta106 edition by this builder (not appended).

## (6) THE AUDIT REASONING

- (6.1) WHY PERSISTENT IDENTITY: an isolated container's value is the
  account it keeps. A beta101 profile is named per open (bolt-cv2-*); a
  reopen must reattach the SAME name instead of allocating a new empty one.
- (6.2) WHY "FRESH" GETS A NEW SLOT: a closed container's identity is
  permanent. A Fresh request on a reused slot routed to clearContainerProfile
  would wipe the saved account (the beta104 review's HIGH data-loss flaw).
  Fresh now skips any slot with a persisted identity; when all 20 slots are
  used or have saved logins it refuses with an honest toast rather than wipe.
- (6.3) HONEST DOORS: a reopened Copy container reattaches its own session;
  the toast and diag now say so ("reattached its own saved session",
  "copy jar=reattached") and only a genuine first copy claims a seed.
- (6.4) A3 legacy reclaim protects keptPaths; unreadable registries skip.
- (6.5) HONEST LIMITS: A2 stops NEW cross-workspace collisions; pre-beta104
  saves with two workspaces sharing one slot id can still collide (single
  p<n> mapping). `nextFreeContainerId` reserves saved workspace pids.
- (6.6) WHAT ELSE WAS CHECKED: navfail's refusalsIn ledger scoping remains
  optional hygiene (not changed this round); dead clone machinery stays as
  pinned history.

- (6.7) beta106: a closed container's storage is deleted immediately, so
  a closed identity is gone forever. Undo restores a plain tab (the tab's
  identity is cleared before it enters `lastClosed`). Workspaces keep
  their own saved container tabs (their `cpn`/`pid` references protect
  the mapping from the stale sweep).
- (6.8) The WebView platform has no public per-profile HTTP-cache size
  setter; the 50 MB profile cap / 200 MB total budget is enforced by
  measuring and emptying the allowlisted cache subtrees (CacheGuard).
- (6.9) Why the old budget was blind: it walked only allowlisted cache
  subtrees (167 MB) while Android Data included WebView profiles, dbs,
  files and derived data (181-185 MB). StorageTruth.measure walks every
  dataDir child (excluding top-level cache/code_cache, as Android Data
  does) and partitions it so totalMB tracks Settings within +/-5%.
- (6.10) Why beta105 close logged delete=0 via=none: the old TabManager.close
  path (6e384568 lines 788-844) never attempted deletion and the old prune
  kept mapped profiles; beta106 adds the off-UI reclaim hook (`via=close`)
  and the stale-mapping sweep. beta105's literal `storage budget
  total=167mb over=0` line was not in that commit's tree (the owner log
  came from another/in-flight build); current code no longer emits it.
- (6.11) Deep reclaim runs once per install (marker .storage_deep_253) on
  a daemon thread from BoltApp.onCreate; tests pin vault/bookmarks/history/
  tabs/workspaces/live cookies preservation. The 181-185 MB floor is mostly
  WebView profiles + local storage + derived filters/history; deep reclaim
  targets the cache-class/over-cap/orphan portion there without touching
  user data; the remaining floor is bounded by the new caps.
- (6.12) Split divider: 28 dp touch band with 3-bar drawn grip, 6 dp drag
  threshold, long-press timer -> 30/50/70 choice sheet, 120 dp min per
  pane (clamped 0.20-0.80), ratio saved on drag release/preset and restored
  on enter, re-clamped after rotation; panes keep their live tab views.

## (7) THE ROADMAP

- THE OWNER'S DEVICE ACCEPTANCE (Realme RMX2020, Android 10; run BEFORE
  publish is declared done): (1) serial 4-reading storage test — before
  test; cache cleared baseline; after 7 containers + browsing; after
  close-all + Bolt shutdown. Data must return within +/-2 MB of baseline
  and Cache <=5 MB after shutdown. (2) In logcat check each close shows
  `container close n=N profile=... delete=1 freedBytes=>0 via=close ms=...`;
  startup/SHUTDOWN/close show `storage breakdown ... totalMB=...` and
  `storage deepReclaim freedMB=... items=...`. (3) Open split, drag the
  divider to 30/70 (and long-press preset 30/50/70), exit split, reopen
  split: ratio restored (`split ratio top=... bot=... src=restore`); rotate;
  switch workspace and back: containers+groups kept. (4) Confirm vault/
  logins/tabs/bookmarks/downloads intact after upgrade deep reclaim.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The dead clone machinery's wholesale retirement — an owner-scoped
  cleanup round.
- MAINTAINER size: the live file carries beta103 + beta104 + beta105 +
  beta106 records under the 60,000 B law ({maint_bytes} B at this build).
"""


out = HANDBACK
for k, v in list(S.items()) + list(TRAIL.items()) + [("maint_bytes", "{:,}".format(len(rd("MAINTAINER.md").encode("utf8"))))]:
    out = out.replace("{" + k + "}", v)

if "--report" in sys.argv:
    for k in S:
        print("%-16s %6d B" % (k, SIZES[k]))
    print("total %d B over %d slices" % (sum(SIZES.values()), len(S)))
    sys.exit(0)
left = re.findall(r"\{S_\w+\}", out)
if left:
    sys.exit("HANDBACK: unfilled slice placeholders: %s" % sorted(set(left)))
left = [k for k in list(S) + list(TRAIL) if "{" + k + "}" in out]
if left:
    sys.exit("HANDBACK: unfilled placeholders: %s" % left)
_unknown = sorted(set(t for t in re.findall(r"\{([a-z_]+)\}", HANDBACK)
                     if t not in S and t not in TRAIL and t != "maint_bytes"))
if _unknown:
    sys.exit("HANDBACK: unknown {token} in the template: %s" % _unknown)
fences = [l for l in out.split("\n") if l.startswith("```")]
if len(fences) % 2:
    sys.exit("HANDBACK: unbalanced code fences (%d)" % len(fences))
for l in fences:
    if l in ("```java", "```kotlin", "```xml", "```html", "```"):
        continue
    if l != "```":
        sys.exit("HANDBACK: malformed fence line: %r" % l)
_pending = [k for k, v in TRAIL.items() if "PENDING" in v]
if _pending and "--allow-pending" not in sys.argv:
    sys.exit("HANDBACK: PENDING trail values %s (pass --allow-pending only "
             "for the pre-tag build)" % _pending)
open(os.path.join(ROOT, "HANDBACK.md"), "w", encoding="utf8").write(out)
print("HANDBACK.md written (%d bytes, %d slices, %d fences — all placeholders filled)"
      % (len(out.encode("utf8")), len(S), len(fences)))
