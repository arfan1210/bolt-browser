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
    "source_id": "503839873",
    "source_url": "https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta105",
    "releases_id": "503839927",
    "releases_url": "https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta105",
    "asset_sha": "dac86d2acef1037ef93af29258592c031fb5d302f41657a4b767ccec2b55be2a",
    "asset_md5": "833505bed8d7d7c692520f731c9874b8",
    "green_run": "52740071364",
    "gate_slice": "204",
    "robo_tally": "175/0/0/3",
    "head": "fd96df76",
    "local_bytes": "2,892,723",
    "local_headroom": "107,277",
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
                          "S_ns", 12000)
S["S_cmfunc"] = slice_between(TAB, "    public static CookieManager cookieManagerFor(int n) {",
                             "    /** v1.4.37-beta83 — Clear cookies and WebStorage for container [n] so a",
                             "S_cmfunc", 4000)
S["S_cm"] = slice_to_text(TAB, "        // v1.4.37-beta100 (P1) — every container reads its OWN profile",
                          "CookieManager cm = cookieManagerFor(profileId);", "S_cm")
# ---- P1 THE ORPHAN SWEEP (Tab.java)
S["S_prune"] = slice_between(TAB,
                             "    // v1.4.37-beta102 (P1) — THE ORPHAN SWEEP",
                             # v1.4.37-beta105 integration (zai): the close-law block now
                             # sits between the sweep and the beta35 resolver — end here
                             "    // ------------------------------------------------------------ v1.4.37-beta105 (P2)",
                             "S_prune", 16000)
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
                              "    private static void writeText(File f, String s) throws Exception {",
                              "S_test102", 11000)   # v1.4.37-beta105 integration (zai): the mapped-kept probe grew its saved-tab reference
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
    "    /** v1.4.37-beta101 (P1) — allocate + persist a BRAND-NEW profile name for",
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
    # v1.4.37-beta105 integration (zai): the honest-toast comment grew the re-wording note
    "            final boolean mp = Tab.containerProfilesSupported(this);\n            // v1.4.37-beta104 (integration, the honest-toast law), re-worded",
    "            // v1.4.37-beta100 (P2) — THE LOSSY COPY",
    "S_b104_toast", 3800)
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
    # v1.4.37-beta105 integration (zai): the close-law block follows the sweep now
    "    // ------------------------------------------------------------ v1.4.37-beta105 (P2)",
    "S_b104_sweep", 1500)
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
CG = rd("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
DW = rd("app/src/main/java/com/bolt/browser/util/DataWipe.java")
RCT = rd("app/src/test/java/com/bolt/browser/core/ContainerReclaimTest.java")
CBT = rd("app/src/test/java/com/bolt/browser/util/CacheBudgetTest.java")

# v1.4.37-beta105 integration (zai) — THE CLOSE LAW / THE REFERENCE SWEEP / THE CACHE BUDGET
S["S_b105_close"] = slice_between(TM, "public void close(int idx) {", "public Tab reopenLast()",
    "S_b105_close", 7500)
S["S_b105_undo"] = slice_between(TM, "public Tab reopenLast()", "public void move(int from, int to)",
    "S_b105_undo", 4000)
S["S_b105_reclaim"] = slice_between(TAB, "public static void reclaimContainerProfile(",
    "public static long[] reclaimOrphanContainerProfiles(", "S_b105_reclaim", 7000)
S["S_b105_forget"] = slice_between(TAB, "public static void forgetContainerProfile(",
    "public static java.util.HashSet<String> liveTabProfileNames()", "S_b105_forget", 1400)
S["S_b105_refs"] = slice_between(TAB, "public static java.util.HashSet<String> savedContainerProfileRefs(",
    "private static void collectTabRef(", "S_b105_refs", 4000)
S["S_b105_kept"] = slice_between(TAB, "java.util.HashSet<Integer> legacySlots = new java.util.HashSet<>();",
    "java.io.File[] kids = dataRoot.listFiles();", "S_b105_kept", 2800)
S["S_b105_wsa"] = slice_between(WA, "THE CLOSE LAW's one exception", "var homeKept = 0", "S_b105_wsa", 900)
S["S_b105_cgwalk"] = slice_between(CG, "private fun profileDirs(root: File)", "private fun openProfiles(",
    "S_b105_cgwalk", 1100)
S["S_b105_cgbudget"] = slice_between(CG, "private fun budgetPass(", "/** every allowlisted cache directory",
    "S_b105_cgbudget", 5000)
S["S_b105_dw"] = slice_between(DW, "THE APP-WIDE CLEAR, container edition", "if (wCache) {", "S_b105_dw", 2600)
S["S_b105_test_close"] = slice_between(RCT, "public void closingAContainerTab_reclaimsItsProfileAtOnce()",
    "private void assertNullMapping", "S_b105_test_close", 2600)
S["S_b105_test_budget"] = slice_between(CBT, "public void tenContainers_openedBrowsedClosed_stayUnderBudget()",
    "/** the mid-session pass is rate-limited", "S_b105_test_budget", 1700)
S["S_b105_test_midsession"] = slice_between(CBT, "/** MID-SESSION over budget with REFERENCED",
    "/** the EXIT sweep", "S_b105_test_midsession", 2000)
# ---- v1.4.37-beta105 (P1 split repair + P2 voice search commit)
S["S_b105_core"] = slice_between(BA,
    "    /** true when the split pair is mounted (guards the sweep + showTab). */",
    "    /** v1.4.37-beta34 (P4) — THE ENTER: current tab on top",
    "S_b105_core", 12000)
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
    "S_b105_test", 7000)

HANDBACK = r"""# HANDBACK — v1.4.37-beta105 (Round 4 HOTFIX 14: THE SPLIT-VIEW REPAIR + THE VOICE SEARCH COMMIT + THE STORAGE RECLAMATION + CLEANUP ROUND)

versionCode 252 / "1.4.37-beta105" on wip/v1437 (main UNMOVED). Base =
the PUBLISHED beta104 vc251 (54210e11) + freebuff's beta105 split/voice
commit 6e384568 (a true 3-way merge, fe4fdc28). §3.0-3.9 and the split/voice
rows are freebuff's work, reviewed and verified by zai (compiles;
SplitViewTest 4/4; the reviewer's notes in §6.13). §3.10 and the close-law
rows are zai's integration round (the owner's storage-reclamation brief).
This file is COMMITTED, not chatted. §3 carries anchor-sliced code from the
LIVE files (no hand-typed code, no placeholder); §4 is the evidence; §6 is
the audit reasoning.

## (1) WHAT THE ROUND DID

| Item | State | The proof |
| --- | --- | --- |
| A1 persistent container identity: `cpn` persists in tabs.json + workspaces.json (a SAVED tab keeps its jar) — the "close keeps the identity" half is RETIRED by the beta105 close law below | DONE / RETIRED IN PART | test_v1525 B1-B6; ContainerSeedTest |
| A1 fix Fresh on a reused slot: Fresh never wipes a persisted identity; it routes to a brand-new slot/profile; isolate also uses a fresh slot | DONE | test_v1525 B2b; ContainerSeedTest; S_b104_picker/S_b104_open |
| A2 workspace switch restores each tab's own `cpn`; slot ids reserved across saved workspace tabs | DONE | test_v1525 B4-B6; WorkspacesTabTest |
| A3 ~43 MB legacy `bolt-container-*` profiles reclaimed; startup sweep | DONE | test_v1525 C1/C2; ContainerSeedTest |
| A4 workspace back-history restored (`hist`) on switch | DONE | test_v1525 D1; WorkspacesTabTest |
| C1-C13 Android 12-14 compat sweep | DONE | test_v1525 E (C1-C13b) |
| Honest container toasts/diag: a Copy on a slot that already holds an identity says "joined an existing container's session" + `copy jar=reattached`; only a real first copy says "seeded from main's logins" | DONE (re-worded beta105: no "reopen" vocabulary) | test_v1525 B2c; probe E14 |
| Standing beta93/beta100-103 laws + gates | KEPT | test_v1522..test_v1525 |
| P1 beta105 split view: web top + fresh home bottom mount; home top refused before the tab; focus via SplitPane; object-tracked pair + remount + exit detach | DONE | test_v1526 B1-B9; SplitViewTest |
| P2 beta105 voice to search: Done/Song commit Tier A words (finishSys + watchdog + no-match retry); voice.html pipe rebuild | DONE | test_v1526 C1-C6 |
| FINAL GATE test_v1525 | GREEN (standing), wired after test_v1524 | sections A-F |
| **THE CLOSE LAW (zai, beta105 P2)**: a container tab's close reclaims its WebView profile dir AT ONCE (measure -> ProfileStore.deleteProfile on the UI thread -> bounded wait -> direct tree delete), frees its slot + mapping, logs `container close n=N profile=<name> delete=1\|0 freedBytes=<bytes> via=api\|tree\|none ms=<n>` | DONE | probe E3-E13; ContainerReclaimTest 12/12 |
| THE ONE EXCEPTION — the workspace switch closes its (already saved) tabs with keepIdentity=true; nothing is undoable across a switch | DONE | probe E5/E8; ContainerIdentityTest |
| THE UNDO LAW: undo restores the tab on a BRAND-NEW empty jar (honest toast), never the deleted name | DONE | probe E9; ContainerReclaimTest |
| THE REFERENCE SWEEP: a profile is kept iff a LIVE tab, a SAVED tab (tabs.json / workspaces.json `cpn`) or a legacy pid-only tab names it; stale mappings leave with their orphans (name-guarded); an unreadable session keeps everything — this reclaims the beta104-era dormant jars on first launch | DONE | probe F1-F5; ContainerReclaimTest + ContainerIdentityTest |
| THE CACHE BUDGET: CacheGuard walks every `Profile <n>` (Default-only was the gap); the 200 MB app-data pass (orphans whole, not-open caches emptied, open caches via the API, an honest line + toast when site data alone exceeds) | DONE | probe G1-G3; CacheBudgetTest 5/5 |
| CLOSE BOLT = the app-wide clear: orphans reclaimed synchronously; the checklist's cookies/storage reach every container jar | DONE | probe G4-G5; DataWipe slice |
| FINAL GATE test_v1526 (sections G = the integration) | GREEN, wired after test_v1525 | sections A-G |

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
| **THE SWITCH TRAP (zai)** | the workspace switch empties the live list through the SAME `tm.close()` the X uses (WorkspacesActivity.kt) — a naive "reclaim on close" would have wiped every saved workspace container, the feature the owner verified | `close(idx, keepIdentity)`; the switch is the one keep caller (probe E8) |
| THE SHARED SLOT (zai) | two tabs ride one profile; the first close must not drop the mapping | the live-tab check precedes the forget (probe E12; a bug in the first draft, caught by the probe) |
| THE UNDO RACE (zai) | the reclaim thread may still be deleting when undo re-inserts the tab | undo allocates a brand-new name; the forget is name-guarded |
| THE LIVE LIST (zai) | a workspace-restored container is not cached until its first build and not on disk until the debounced save — a sweep in that window saw it unreferenced | the kept set includes `liveTabProfileNames()` (TabManager.peek) |
| CACHEGUARD DEFAULT-ONLY (zai) | every walk was `listOf(File(root,"Default"), root)`: a container's caches and site data were invisible to every budget, the startup sweep, the exit sweep and the breakdown | `profileDirs(root)` (probe G1) |
| THE CHECKLIST'S BLIND SPOT (zai) | "clear cookies/storage on exit" wiped the default jar only; container logins survived an exit that promised they would not | `Tab.wipeContainerJars` (probe G4) |
| THE WEBKIT API (zai) | `ProfileStore.getAllProfiles()` does not exist on androidx.webkit 1.15 — it is `getAllProfileNames()` / `deleteProfile(String)` (javap-verified) | registry-driven jar wipe (probe G5) |
| THE DEAD CEILING (zai) | a 50 MB per-profile pass can never fire: the shared 24/40 MB budget is stricter — decoration | removed; documented (probe G3) |
| TEST SINGLETONS (zai) | under Robolectric `TabManager.instance`, Tab's name cache and `Diag.APPCTX` outlive every test's Application — probes reclaim into a dead dir and read an empty tail | per-test reflection reset in both probe classes (the beta104 flake's sibling) |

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

### 3.10 v1.4.37-beta105 integration (zai) — THE CLOSE LAW, THE REFERENCE SWEEP, THE CACHE BUDGET
TabManager.close — the keep-identity mode, the reclaim call, the undo law:
```java
{S_b105_close}```
```java
{S_b105_undo}```
the workspace switch — the ONE keep caller:
```kotlin
{S_b105_wsa}```
Tab.reclaimContainerProfile (the job) + the name-guarded forget:
```java
{S_b105_reclaim}```
```java
{S_b105_forget}```
the reference-based sweep — the saved-reference reader + the kept set:
```java
{S_b105_refs}```
```java
{S_b105_kept}```
CacheGuard — every profile + the 200 MB budget pass; Close Bolt (DataWipe):
```kotlin
{S_b105_cgwalk}```
```kotlin
{S_b105_cgbudget}```
```java
{S_b105_dw}```
the probes (the storage probe; the brief's ten-container acceptance):
```java
{S_b105_test_close}```
```java
{S_b105_test_budget}```
the mid-session budget eviction (the probe that caught the inverted filter):
```java
{S_b105_test_midsession}```

## (4) THE EVIDENCE (the publish trail rides scripts/v1437b105/)

- THE PUBLISH (the records commit): the trail below is the verified one —
  the run's own log rides scripts/v1437b105/release_run.txt; the APK was
  downloaded back ANONYMOUSLY from both repos and compared byte for byte.
- THE PRISTINE RED (static): scripts/instant_load_probe_beta105.py on the
  pristine PUBLISHED beta104 tree (54210e11) -> RED 40
  (scripts/v1437b105/red_probe_beta105_pristine_beta104_54210e11.txt); on
  freebuff's split/voice tree (6e384568) -> RED 27 = exactly this
  integration's laws E1-H4 (red_probe_beta105_freebuff_6e384568.txt).
- THE PRISTINE RED (behavioural): the round's Robolectric probes
  (ContainerReclaimTest 12 + CacheBudgetTest 5) run UNCHANGED on a pristine
  beta104 worktree -> 11 of 17 RED, every probe that encodes a new law
  (the six that pass are the keeps-laws beta104 satisfied by keeping
  everything) — red_robolectric_beta105_pristine_beta104.txt.
- THE GREEN SIDE: the probe GREEN (42 checks); the full ladder on this tree
  (GATE SLICE [1..{gate_slice}] ALL GREEN), the Robolectric suite
  {robo_tally} (beta104's 151 + freebuff's 4 SplitViewTest + zai's 19:
  ContainerReclaimTest 12, ContainerIdentityTest 2, CacheBudgetTest 5).
- THE BUILD: APK {local_bytes} B (HEADROOM {local_headroom} B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing: BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head {head}; CI run {green_run}; SOURCE release {source_id}
  ({source_url}) then RELEASES {releases_id} ({releases_url}),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta105.apk sha256
  {asset_sha} (md5 {asset_md5}); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1526 (the 198th rung): A version/changelog; B P1 split repair;
  C P2 voice search commit + pipe rebuild; D behavioral probes + probe;
  E fences; F standing beta104 laws untouched (F2 re-pointed to the
  PUBLISHED guard form); G the integration — the probe GREEN + the peek.
- instant_load_probe_beta105: A-D freebuff's, E-H the integration (the
  close law, the reference sweep, the cache budget, the probes); RED on
  both pristine trees, GREEN here.
- repin_gates_1526 (251/beta104 -> 252/beta105); the CI label
  {robo_tally} on both byte-identical CI copies (freebuff's own tree said
  154 — it never ran the suite; the measured merge baseline was 155).
- ContainerSeedTest's beta102 mapped-kept probe RE-POINTED to a saved tab
  (the reference law changed what "kept" means — dated in the test).
- HANDBACK.md REBUILT as the beta105 edition by this builder (not appended).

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
- (6.7) WHY A KEEP-IDENTITY MODE (zai): "close = identity gone" is right for
  the X, the swipe, close-others and close-all — and WRONG for the one
  caller that closes tabs it has just saved: the workspace switch
  (WorkspacesActivity writes the space's record through switchTo, THEN
  empties the live list through tm.close). A single close path with one
  explicit exception beats two near-identical close implementations; the
  exception is provably the only one (probe E8 counts the callers).
- (6.8) WHY IMMEDIATE-AND-ASYNC: the reclaim starts at close (not at the
  next open), but the directory work runs on its own thread — a 48 MB
  profile is hundreds of files, and the UI thread had just paid
  WebView.destroy(). The ProfileStore call rides the main thread because
  androidx.webkit's ProfileStore is a @UiThread API (the beta85 law); a
  bounded 1.5 s wait on the post, a 2 s head start for the API's own
  removal, then the direct tree delete. Target "gone within 5 s" holds
  with margin (the probe's own reclaim completed in ~0 ms; the real device
  number rides the line's ms=).
- (6.9) WHY UNDO GETS A FRESH JAR: the profile is already gone when the
  snackbar shows. Rebuilding the tab on the deleted name would silently
  create an empty profile under a dead label; worse, undo arriving while
  the reclaim thread still runs would race it. A brand-new name is the only
  state that is always correct; the toast says the logins are gone.
- (6.10) WHY REFERENCE-BASED: beta104 kept every profile a p<n> mapping
  named — correct while identities were permanent, and exactly what let a
  closed container's jar live forever (the owner's storage gap). The only
  things that may keep a profile are things that can still USE it: a live
  tab, a saved tab's cpn, a legacy pid-only tab's slot. tabs.json and
  workspaces.json are written atomically (temp + fsync + rename), so the
  sweep never reads a torn file; a file that exists but will not parse keeps
  everything — the sweep never deletes on a guess.
- (6.11) THE PER-PROFILE CEILING WAS REMOVED: the brief asked "50 MB per
  profile (or less)". A dedicated pass was written and then deleted: with
  the shared budget at 24/40 MB for ALL profiles together, a 50 MB
  per-profile ceiling can never fire first. The shared budget is the "or
  less"; shipping the dead pass would have been decoration (probe G3).
- (6.12) WHAT THE BUDGET WILL NOT DO: site data (IndexedDB, Local Storage,
  service-worker registrations) of live or saved containers is the user's;
  over 200 MB on site data alone the line says so (over=1 overAfter=1) and
  one toast advises closing unused containers — nothing of the user's is
  deleted. The deep-clean-on-close diet (default ON, the standing law) now
  reaches container profiles like Default; cookies are kept there too.
- (6.13) FREEBUFF'S SPLIT/VOICE WORK, REVIEWED: WebViews are
  PressFx.reserve()d at creation, so the removed pane reserve calls were
  redundant and the deleted setOnTouchListener(null) wrapper was the real
  bug (it wiped the WebView's house touch recorder); the ordinary showTab
  pass detaches a pane-parented WebView before re-attaching, so
  remountSplitFor is safe; showTab(idx, false) in the remount re-stamps
  lastVisitedAt like every deliberate switch. Verified by reading + the 4
  SplitViewTest probes — NOT on a device this round.

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: close a container tab -> within 5 s the line
  `container close n=… delete=1 freedBytes=… via=api` and Android Settings'
  storage figure drops; a workspace switch -> `delete=0 … kept=1` lines and
  every container still logged in on the way back; undo -> the fresh-jar
  toast; the first launch -> `container profiles prune removed=<n>` names
  the beta104-era jars reclaimed; `storage budget total=… over=0` at start;
  split view + voice search on-device (Robolectric-only this round).
- A "forget this container" action is no longer needed for storage (a close
  frees the slot); a "close without deleting" door would be the only
  reason to add one.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The dead clone machinery's wholesale retirement — an owner-scoped
  cleanup round.
- MAINTAINER size: the live file carries beta102 + beta103 + beta104
  records under the 60,000 B law ({maint_bytes} B at this build); the next
  round's first records edit moves beta102.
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
