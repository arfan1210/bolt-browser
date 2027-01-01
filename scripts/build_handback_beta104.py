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
    "source_id": "503643063",
    "source_url": "https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta104",
    "releases_id": "503643109",
    "releases_url": "https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta104",
    "asset_sha": "861f76ce3fc90715c4984d0f204f2748d7a9ec9b8e38404215f4d30616c4a7e1",
    "asset_md5": "e1e2af95c5f17867a4555970966a1f4e",
    "green_run": "52711854229",
    "gate_slice": "203",
    "robo_tally": "151/0/0/3",
    "head": "54210e11",
    "local_bytes": "2,876,171",
    "local_headroom": "123,829",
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
                             "    /** v1.4.37-beta35 (P4/P8) — a context whose configuration carries the",
                             "S_prune", 12000)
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
    "    /** v1.4.37-beta101 (P1) — allocate + persist a BRAND-NEW profile name for",
    "S_b104_id", 3500)
S["S_b104_buildweb"] = slice_between(TAB,
    "        // v1.4.37-beta104 (A1/A2): resolve the tab's persistent profile name",
    "        if (profileId > 0 && !incognito && containerProfilesSupported(c)) {",
    "S_b104_buildweb", 1500)
S["S_b104_picker"] = slice_between(BA,
    "    protected int nextFreeContainerId() {",
    "    /** v1.4.37-beta36 (P9) — the container's own opener",
    "S_b104_picker", 7500)
S["S_b104_open"] = slice_between(BA,
    "    protected void openContainerTab(int n, boolean copyMain) {",
    "            // Always clear stale injection flags for this slot first.",
    "S_b104_open", 7500)
S["S_b104_toast"] = slice_between(BA,
    "            final boolean mp = Tab.containerProfilesSupported(this);\n            // v1.4.37-beta104 (integration, the honest-toast law)",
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
    "    /** v1.4.37-beta35 (P4/P8) — THE SCHEME-TRUTH RESOLVER",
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
    "    public static void cancelWatchdog(Context c) {",
    "S_b104_alarm", 3200)
S["S_b104_noisy"] = slice_between(MC,
    "                androidx.core.content.ContextCompat.registerReceiver(this, noisy,",
    "                noisyRegistered = true;",
    "S_b104_noisy", 700)
S["S_b104_test"] = slice_between(TF,
    "    /** v1.4.37-beta104 (A1) — a slot's persisted profile identity is stable",
    "    /** v1.4.37-beta102 (P2) — seedCopyArmed reflects the one-shot copy want",
    "S_b104_test", 5500)
S["S_b104_test_fix"] = slice_between(TF,
    "    /** joins every live \"bolt-profile-prune\" thread",
    "    private static void deleteRecursively(File f) {",
    "S_b104_test_fix", 2500)
S["S_b104_scan"] = slice_between(TF,
    "    /** v1.4.37-beta104 (integration) — THE FRESH-SLOT SCAN's own laws",
    "    /** v1.4.37-beta104 (A2) — the container profile name rides Tab.toJson",
    "S_b104_scan", 4500)
S["S_b104_wt"] = slice_between(WT,
    "    @Test\n    public void restoreTabIdentity_restoresHistAndContainerProfile()",
    "    // end beta104 workspace probes",
    "S_b104_wt", 1500)

HANDBACK = r"""# HANDBACK — v1.4.37-beta104 (Round 4 HOTFIX 13: A1–A4 + ANDROID 12–14 COMPAT + THE FRESH-SLOT GUARD)

versionCode 251 / "1.4.37-beta104" on wip/v1437 (main UNMOVED). Base =
beta103 vc250 (ca41b8f1, the records head). The A1–A4 + compat work is
freebuff's (its superseding PR #4 branch — rebased on wip/v1437, without
the tag-bootstrap workflow); this edition was audited, completed,
built, tested and integrated by zai for the next brain (Qwen). The file
is COMMITTED, not chatted. §3 carries anchor-sliced code from the LIVE
files (no hand-typed code, no placeholder); §4 is the evidence; §6 is
the audit reasoning (including where the brief's picture of freebuff's
work differed from the repo).

## (1) WHAT THE ROUND DID

| Item | State | The proof |
| --- | --- | --- |
| A1 persistent container identity: close+reopen keeps the container's own account; `cpn` persists in tabs.json + workspaces.json | DONE (freebuff) | test_v1525 B1-B6; ContainerSeedTest |
| A2 workspace switch restores each tab's own `cpn`; slot ids reserved across saved workspace tabs | DONE (freebuff) | test_v1525 B4-B6; WorkspacesTabTest |
| A3 ~43 MB legacy `bolt-container-*` profiles reclaimed; startup sweep | DONE (freebuff); the prune probes made deterministic (zai) | test_v1525 C1/C2; ContainerSeedTest (joined sweep) |
| A4 workspace back-history restored (`hist`) on switch | DONE (freebuff) | test_v1525 D1; WorkspacesTabTest |
| C1-C13 Android 12-14 compat sweep | DONE (freebuff); the watchdog fallback corrected (zai) | test_v1525 E (C1-C13b) |
| **SAFETY FIX 1 (HIGH, data loss) — the Fresh-slot guard**: a "Fresh" open on a slot that holds a saved identity never clears it; it reroutes to the first slot with no open/saved tab AND no persisted identity, logging `container fresh reroute n=<old> -> m=<new> identity=kept`; a full table refuses with an honest toast. The reroute runs before the tab (and every lambda capturing the slot) exists; the target is re-verified; the slot-scan fallback REFUSES instead of guessing | DONE | probe G1-G4/G8; test_v1525 B2b/B2e-B2i; S_b104_open; ContainerSeedTest.freshContainerSlot_skipsReservedAndPersisted_refusesWhenFull |
| **SAFETY FIX 2 (honest-toast law)**: a Copy on a saved identity merely reattaches — the toast now branches `reopened: its own session is intact` vs `isolated, seeded from main's logins`; the open diag carries `copy=1|0 reattach=1|0` | DONE | probe G5/G6; test_v1525 B2c/B2c2; S_b104_toast |
| THE COHERENT PICKER (audit finding): freebuff's two-way "Reopen / New" sheet on a saved slot made "Copy of main" unreachable the moment the first container was closed (identities are permanent; the picker targets the lowest free slot). A saved slot now offers Reopen / Copy of main (a new container) / Fresh (a new container) | DONE | probe G7; test_v1525 B5b/B5c; S_b104_picker |
| THE WATCHDOG FALLBACK (audit finding): the no-exact-alarm-grant fallback was plain `set()` — Doze-deferred for hours, breaking the watchdog's own allow-while-idle law, and it is the LIVE path on Android 14 fresh installs. Now `setAndAllowWhileIdle` (no grant needed) at both fallback sites | DONE | probe G9; test_v1525 C8; S_b104_alarm |
| THE FLAKY PRUNE PROBE (audit finding): freebuff's tree ran 150/1/0/3 in a full-suite run — the app-start sweep thread raced `legacyContainerProfiles_areReclaimedOnSweep`'s fixture. The probes now join the sweep before writing a fixture (the root cause, not a weakened assertion) | DONE | 2x full-suite 151/0/0/3; probe G10; test_v1525 F1a |
| Standing beta93/beta100-103 laws + gates | KEPT | test_v1522..test_v1525 |
| FINAL GATE test_v1525 | GREEN, wired after test_v1524 | sections A-F |

## (2) THE AUDIT FINDINGS

| Item | Finding | Fix |
| --- | --- | --- |
| A1 | close+reopen lost the container account (new slot/profile re-seeded) | persistent `cpn` identity reattaches the slot's own jar |
| A1 Fresh | Fresh on a reused slot wiped the saved container account (CONFIRMED on the PR #3 head: probe B2b RED) | Fresh skips persisted slots, routes to a new slot/profile; clear guard `!existingProfile`; the reroute diag + a re-verified target + the refusing fallback (zai) |
| A2 | workspace switch could swap two containers' jars | `cpn` in tab/workspace JSON + restoreTabIdentity; reserve pids across saved workspaces |
| A3 | legacy `bolt-container-*` dirs stayed on disk (~43 MB) | prune registered legacy dirs (kept paths protected) + app-start sweep |
| A4 | workspace switch dropped back-history | snapshot captures `hist`, switch restores `histBlob` |
| C1-C13 | Android 12-14 crashes/limits (receivers, FGS type, exact alarm, PendingIntent, POST_NOTIFICATIONS, MediaStore, channels) | compat sweep + gate section E |
| Toast/diag | reused slot claimed "seeded from main's logins" | branch on existingProfile: reopened vs seeded (the brief's wording) + `copy=`/`reattach=` fields |
| Picker | a saved slot offered only Reopen / New (Fresh) — "Copy of main" unreachable after the first container closed | three honest choices; an explicit "new container" choice reroutes BOTH kinds (zai) |
| Slot fallback | `nextContainerId(skipPersisted)` fell back to the lowest merely-unused slot — a slot that may hold a saved identity — and the reroute assumed its target clean | the fallback REFUSES (21); the reroute re-verifies the target (zai) |
| Watchdog | the exact-alarm fallback used `set()` (Doze-deferred) where the design is allow-while-idle | `setAndAllowWhileIdle` at both fallback sites (zai) |
| Robolectric | 150/1/0/3 as delivered: the startup sweep raced a prune probe's fixture | the probes join the sweep first; +1 fresh-slot scan probe → 151/0/0/3 (zai) |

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
{S_b104_test_fix}```
```java
{S_b104_scan}```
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

## (4) THE EVIDENCE (the publish trail rides scripts/v1437b104/)

- THE TRAIL: verified after the GitHub workflow run (the records commit;
  the machine-readable copy is scripts/v1437b104/publish_meta.json, the
  job log is release_run.txt). The pre-tag build of this file carried
  PENDING-TAG values here — the standing convention.
- THE PRISTINE RED (scripts/instant_load_probe_beta104.py, section G = the
  integration round's laws): RED 11 on the pristine freebuff PR #3 head
  269b53c9 (the commit the brief audited — B2b names the data-loss flaw
  itself: a Fresh open wipes a saved identity; G3/G4: no range guard, no
  reroute; red_probe_beta104_pristine_269b53c9.txt) AND RED 8 on the
  pristine freebuff PR #4 head 0a700ccb (freebuff's own reroute + toast:
  exactly the eight laws this round adds — no reroute diag, the brief's
  toast wording absent, the two-way picker, the guessing fallback, the
  Doze-deferred watchdog fallback, the un-joined sweep;
  red_probe_beta104_pristine_0a700ccb.txt).
- THE GREEN SIDE: the full ladder on this tree (GATE SLICE [1..{gate_slice}]
  ALL GREEN), the Robolectric suite {robo_tally} run TWICE (beta103's 146
  + 4 beta104 probes + 1 fresh-slot scan probe; the delivered tree was
  150/1/0/3 in a full-suite run before the sweep-join).
- THE BUILD: APK {local_bytes} B (HEADROOM {local_headroom} B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing: BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head {head}; CI run {green_run}; SOURCE release {source_id}
  ({source_url}) then RELEASES {releases_id} ({releases_url}),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta104.apk sha256
  {asset_sha} (md5 {asset_md5}); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1525 (the 197th rung): A version/changelog; B A1/A2 persistent
  identity + the Fresh-slot guard (the reroute diag, the re-verified
  target, the refusing fallback, the coherent picker, the honest toast +
  the copy=/reattach= fields); C A3 legacy reclaim; D A4 workspace hist;
  E C1-C13 compat sweep (the watchdog's allow-while-idle fallback); F
  probes + fence + invariants. Two of freebuff's pins were dated-re-pointed
  (the toast wording, the generalizing guard expression) — each gained
  assertions, none was weakened.
- instant_load_probe_beta104: section G added (the two safety fixes + the
  audit findings); RED 11 on the PR #3 head, RED 8 on the PR #4 head,
  GREEN here.
- The Robolectric baseline label on both byte-identical CI copies:
  150/0/0/3 → 151/0/0/3 (the fresh-slot scan probe).
- THE FULL LADDER: freebuff ran single gates only — its tree failed SIX of
  203 rungs (verified on a pristine 0a700ccb worktree). Fixed at the root:
  `repin_gates_1525` lacked the versionName equality-pin shape every
  earlier sweep carried (test_v1389 moved its code to 251 and kept
  beta103; the shape restored, re-run, idempotent 0); test_v1514 G5 was
  split on the bare version string the blind sweeps move onto the newest
  record (re-pointed TITLE-ANCHORED — the beta98 F5 law); test_screen S7
  (the no-new-permissions law) caught SCHEDULE_EXACT_ALARM — re-pointed
  with its justification (C8: the watchdog's exact alarm; a timing
  permission only; Android 14 withholds it and the watchdog falls back to
  setAndAllowWhileIdle); the beta101-103 gates' F8 label pins moved with
  the tally. Every re-point dated; none weakened.
- HANDBACK.md REBUILT as the ONE beta104 edition by this builder (not
  appended).

## (6) THE AUDIT REASONING

- (6.1) WHY PERSISTENT IDENTITY: an isolated container's value is the
  account it keeps. A beta101 profile is named per open (bolt-cv2-*); a
  reopen must reattach the SAME name instead of allocating a new empty one.
- (6.2) WHY "FRESH" GETS A NEW SLOT: a closed container's identity is
  permanent. A Fresh request on a reused slot routed to clearContainerProfile
  would wipe the saved account (the beta104 review's HIGH data-loss flaw —
  confirmed on the PR #3 head by the probe's B2b).
  Fresh now skips any slot with a persisted identity; when all 20 slots are
  used or have saved logins it refuses with an honest toast rather than wipe.
- (6.3) HONEST DOORS: a reopened Copy container reattaches its own session;
  the toast and diag now say so (the brief's wording,
  "reopened: its own session is intact"; `copy jar=reattached`;
  `copy=1 reattach=1`) and only a genuine first copy claims a seed.
- (6.4) A3 legacy reclaim protects keptPaths; unreadable registries skip.
- (6.5) HONEST LIMITS: A2 stops NEW cross-workspace collisions; pre-beta104
  saves with two workspaces sharing one slot id can still collide (single
  p<n> mapping). `nextFreeContainerId` reserves saved workspace pids.
- (6.6) WHAT ELSE WAS CHECKED: navfail's refusalsIn ledger scoping remains
  optional hygiene (not changed this round); dead clone machinery stays as
  pinned history.
- (6.7) WHERE THE BRIEF DIFFERED FROM THE REPO (reality wins): the brief
  audited freebuff's PR #3 head 269b53c9 (on the ci/mktag-b103 bootstrap
  commit) and asked for the two safety fixes from scratch. The repo held a
  NEWER freebuff branch — `freebuff/…-wip`, PR #4, "supersedes PR #3" —
  the same beta104 commit rebased directly on wip/v1437's ca41b8f1 plus a
  compile-fix commit, already WITHOUT the tag-bootstrap workflow, and
  already carrying freebuff's own Fresh-reroute + reattach toast. It had
  never been compiled or test-run ("no JDK in this workspace"). This round
  integrated THAT branch (a clean fast-forward: no bootstrap commit, no
  bootstrap file), then compiled it (OK), ran it (150/1/0/3 — the flaky
  prune probe), and closed the remaining gaps against the brief's specs:
  the reroute diag, the toast wording + diag fields, the honest full-table
  toast (closing a tab frees nothing — a slot's identity is permanent), and
  the findings below.
- (6.8) THE PICKER: the brief's "picker stays coherent" — read against
  real slots it is more than coherence. With permanent identities and the
  picker always targeting the lowest free slot, ANY two-way sheet on a
  saved slot (freebuff's "Reopen / New", or the brief's own Copy=reattach /
  Fresh=reroute model) makes "Copy of main" unreachable after the very
  first container is closed. Three honest choices fix it; the explicit
  "new container" choice routes Copy and Fresh alike to a brand-new slot.
- (6.9) THE REFUSING FALLBACK: `nextContainerId(skipPersisted)` caught a
  throw from the scan and fell through to "lowest merely-unused" — a slot
  that may hold a dormant container's saved identity; the reroute then set
  `existingProfile = false` on assumption, `allocContainerProfileName`
  would overwrite p<n>, the identity would orphan and the next sweep would
  DELETE its jar. Unreachable today (the scan cannot throw), but it is the
  exact shape of the owner's no-data-loss law, so the fallback refuses (21)
  and the reroute re-verifies its target.
- (6.10) THE WATCHDOG FALLBACK: `armWatchdog`'s own doc says the alarm must
  survive the process while the device idles (AllowWhileIdle). Plain
  `set()` is deferred for hours in Doze; `setAndAllowWhileIdle` needs no
  exact-alarm grant (only the exact forms do) and keeps the wake. At
  targetSdk 34 on Android 14 the grant is withheld from fresh installs, so
  this fallback is the live path.
- (6.11) THE FLAKY PROBE, FIXED AT THE ROOT: BoltApp.onCreate starts the
  A3 sweep on a daemon thread; under Robolectric that thread runs in EVERY
  test's app and can reclaim a prune probe's fixture before the probe's
  own direct call (which then counts 0). The probes join any live sweep
  before writing a fixture — the assertion is unchanged, the race is gone.

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: close+reopen a container keeps its login; a
  Fresh (or "new container") never wipes a closed container (the DevLog
  carries `container fresh reroute n=… -> m=… identity=kept`); "Copy of
  main" stays reachable from the picker after a container is closed;
  workspace switches keep each container's jar and back-history; Android
  12-14 media/watchdog work.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- A "forget this container" action: identities are permanent, so after 20
  saved containers no new one can be created — the next round's design item.
- The dead clone machinery's wholesale retirement — an owner-scoped
  cleanup round.
- MAINTAINER size: the live file carries the beta10x records under the
  60,000 B law ({maint_bytes} B at this build).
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
    if l in ("```java", "```kotlin", "```xml", "```"):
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
