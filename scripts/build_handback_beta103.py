#!/usr/bin/env python3
"""build_handback_beta103.py — anchor-slices the beta102 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md with the slices embedded verbatim.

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
    "source_id": "503321677",
    "source_url": "https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta103",
    "releases_id": "503321703",
    "releases_url": "https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta103",
    "asset_sha": "d38b083d49ff0b24e2902f0810b0817b6b3c66fd922ba0f8cca826ce8cd66e28",
    "asset_md5": "9bcd1ae073c3266a5b034ff77d66021e",
    "green_run": "52661629344",
    "gate_slice": "202",
    "robo_tally": "146/0/0/3",
    "head": "990d2059b83346998517ae1fb515f991d664b892",
    "local_bytes": "2,876,127",
    "local_headroom": "123,873",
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
                          "S_ns", 8000)
S["S_cmfunc"] = slice_between(TAB, "    public static CookieManager cookieManagerFor(int n) {",
                             "    /** v1.4.37-beta83 — Clear cookies and WebStorage for container [n] so a",
                             "S_cmfunc", 4000)
S["S_cm"] = slice_to_text(TAB, "        // v1.4.37-beta100 (P1) — every container reads its OWN profile",
                          "CookieManager cm = cookieManagerFor(profileId);", "S_cm")
# ---- P1 THE ORPHAN SWEEP (Tab.java)
S["S_prune"] = slice_between(TAB,
                             "    // v1.4.37-beta102 (P1) — THE ORPHAN SWEEP",
                             "    /** v1.4.37-beta35 (P4/P8) — a context whose configuration carries the",
                             "S_prune", 7000)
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
                           "    /** v1.4.37-beta100 (P2) — THE SNAPSHOT", "S_seed", 9500)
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
                           "    /** v1.4.37-beta102 (P1) — THE ORPHAN SWEEP:", "S_test", 7000)
S["S_test102"] = slice_between(TF, "    /** v1.4.37-beta102 (P1) — THE ORPHAN SWEEP:",
                              "    private static void writeText(File f, String s) throws Exception {",
                              "S_test102", 6000)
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


HANDBACK = r"""# HANDBACK — v1.4.37-beta103 (Round 4 HOTFIX 12: THE API-24 SAFE ROUND + THE IMPORT KEEP)

versionCode 250 / "1.4.37-beta103" on wip/v1437 (main UNMOVED). Base = the
beta102 head d252b23b. Written by freebuff for the next brain: this file is
COMMITTED, not chatted. §3 carries anchor-sliced code from the LIVE files
(no hand-typed code, no placeholder); §4 is the evidence; §6 is the audit
reasoning.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE API-24 SAFE FORMS: every live API-26+ library call replaced (Diag.readFileBytes, BoltApp.moveFileReplace, CookieDb.copyBytes, PasswordVault renameTo, FilterEngine join loop, BrowserActivity TextUtils.join + anonymous ThreadLocal, NightScreen Calendar, ShieldCompat newSetFromMap, ContextCompat.startForegroundService) | DONE | test_v1524 B1-B9 + D1 repo-wide sweep; CompatSafeTest |
| P1 Diag hardening: the rotate marker respects a refused rename; APPCTX is null-safe | DONE | test_v1524 B1/B1b; S_diag |
| P2 THE IMPORT KEEP: a refused backup-import file stays staged; staging is deleted only on full success; diag names "(some stayed staged)" | DONE | test_v1524 C1/C2; S_import |
| THE FENCE: the beta101/beta102 container laws, the seed-once machine, the search fix, the standing dead machinery | KEPT | test_v1524 F1/F2; the beta101/beta102 rungs stay green |
| FINAL GATE test_v1524 | GREEN, wired after test_v1523 | sections A-F |

## (2) THE AUDIT FINDINGS (minSdk 24, no core library desugaring)

| Where | API-26+ call | Effect on Android 7.0/7.1 | Fix |
| --- | --- | --- | --- |
| Diag.tail / lastSessionSummary | java.nio.file.Files.readAllBytes | copied diagnostics log came back EMPTY | readFileBytes (classic streams) |
| BoltApp.applyStagedImport | java.nio.file.Files.move | backup import apply threw; files lost | moveFileReplace (renameTo + stream fallback) |
| PasswordVault.writeAll | java.nio.file.Files.move (+ AtomicMoveNotSupportedException) | every password save failed | tmp.renameTo(target) + stream fallback |
| CookieDb.read | java.nio.file.Files.copy | jar copy leg failed | copyBytes |
| FilterEngine.canonRule | String.join | $badfilter canon threw (caught -> empty key, prune broken) | StringBuilder join loop |
| BrowserActivity specPreconnectSerp diag | String.join | diag line lost (caught) | TextUtils.join |
| BrowserActivity containerCopyAttrs | ThreadLocal.withInitial | field init threw on class load | anonymous ThreadLocal.initialValue |
| NightScreen.scheduled | java.time.LocalTime | night schedule threw | java.util.Calendar |
| ShieldCompat CAPTCHA_PAGES | ConcurrentHashMap.newKeySet | set init threw | Collections.newSetFromMap |
| MediaWatchdog + MediaControlService | bare startForegroundService | NoSuchMethodError caught; phoenix fell back | ContextCompat.startForegroundService |
| BoltApp.applyStagedImport | (always deleteTree(staging)) | a refused/skipped file was silently dropped | keep refused files staged; diag "(some stayed staged)" |

## (3) THE CODE (anchor-sliced from the live files)

### 3.0 STANDING — the beta93 settings-search crash fix (UNTOUCHED this round)
```xml
{S_ids}```
```java
{S_bind}```

### 3.0b STANDING — the container-cookie laws (dead for seeding — pinned history)
```java
{S_resolver}```
```java
{S_loop}```
```java
{S_values}```
```java
{S_syncwrite}```
```java
{S_wiring}```
```java
{S_head}```

### 3.1 STANDING — the beta101 profile namespace (Tab.java)
```java
{S_ns}```
```java
{S_cmfunc}```
```java
{S_cm}```

### 3.2 STANDING — the beta102 orphan sweep + no-wait door
```java
{S_prune}```
```java
{S_armed}```
```java
{S_nowait}```

### 3.3 STANDING — the beta101 whole-profile seed (Tab.java)
```java
{S_seed}```
```java
{S_snap}```
```java
{S_seedorder}```

### 3.4 STANDING — openContainerTab: the open, the resolution, the readback (BrowserActivity.java)
```java
{S_alloc}```
```java
{S_open}```
```java
{S_resolution}```
```java
{S_readback}```

### 3.5 P1 — THE API-24 SAFE FORMS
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

### 3.6 P2 — THE IMPORT KEEP (BoltApp.applyStagedImport + moveTree + moveFileReplace, sliced in S_import above)

### 3.7 The probes — CompatSafeTest + the standing seed probes + the model probe
```java
{S_test103}```
```java
{S_test}```
```java
{S_test102}```
```java
{S_sim}```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b103/)

- THE PRISTINE RED: scripts/instant_load_probe_beta103.py on the pristine
  beta102 tree (d252b23b) → exit 1, naming exactly the beta103 laws.
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..{gate_slice}]
  ALL GREEN — ladder_pretag.txt), the Robolectric suite {robo_tally}
  (robo_tally.txt — beta102's 143 + 3 CompatSafeTest).
- THE BUILD: APK {local_bytes} B (HEADROOM {local_headroom} B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing: BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head {head}; CI run {green_run}; SOURCE release {source_id}
  ({source_url}) then RELEASES {releases_id} ({releases_url}),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta103.apk sha256
  {asset_sha} (md5 {asset_md5}); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1524 (the 196th rung): A the version; B P1 per-file pins; C P2 the
  import keep; D the repo-wide sweep for API-26+ library calls in live
  (non-comment) code; E CompatSafeTest + the beta103 probe green; F the
  fence + invariants.
- instant_load_probe_beta103: RED on the pristine beta102 tree, GREEN here;
  every live rung's invocation re-pointed onto it by repin_gates_1524.
- repin_gates_1524 (171 files, idempotent 0): 249/1.4.37-beta102 →
  250/1.4.37-beta103; the probe re-points; the beta103 dated pin re-points
  (test_v1391 vault + test_v1394 import Files.move → renameTo/moveFileReplace;
  test_v1496 String.join → TextUtils.join); the Robolectric baseline label
  146/0/0/3 on both CI copies (byte-identical).
- MAINTAINER.md: the beta100 record MOVED to MAINTAINER-ARCHIVE.md first;
  the beta103 record rides live (file stays < 60,000 B).

## (6) THE AUDIT REASONING

- (6.1) WHY THIS ROUND EXISTS: minSdk is 24 (Android 7.0/7.1) and the build
  has no coreLibraryDesugaring, so java.time / java.nio.file / String.join /
  ThreadLocal.withInitial / ConcurrentHashMap.newKeySet are NOT available on
  API 24-25 — they throw NoSuchMethodError / NoSuchClassDefFoundError at
  runtime. Most call sites sit inside catch-all blocks, so the field symptom
  is silence (an empty log copy, a failed vault save), not a crash page.
- (6.2) THE REPLACEMENT CHOICES: classic streams for file copies/reads;
  renameTo first (atomic on the same filesystem, Android's rename(2)
  overwrites) with a stream fallback; Calendar for minute-of-day;
  Collections.newSetFromMap for the concurrent set; anonymous ThreadLocal
  subclass for initialValue; ContextCompat.startForegroundService for the
  pre-26 startService path.
- (6.3) THE IMPORT KEEP: the old apply always wiped the staging tree after
  the moves, so a file whose move failed or was refused (target is a
  directory) vanished. The new moveTree sets a failed flag; staging stays
  for the next start; the diag line says "(some stayed staged)".
- (6.4) THE HONEST LIMITS: (a) the Robolectric probes run on sdk 34 (the
  cached android-all jar), so the API-24 proof is the static repo-wide
  sweep + the replacement shapes, not an Android 7 emulator run; (b) a
  stray String.join/String.format in test/gate scripts is irrelevant (they
  run on the desktop JVM); (c) legacy dead code paths not reachable from
  the app were still swept (CookieDb) for consistency.
- (6.5) THE DEAD MACHINERY STAYS ON THE TREE (pinned standing history).
- (6.6) WHAT ELSE WAS CHECKED AND LEFT ALONE: the Diag rotate/flush design,
  TabManager save coalescing, the download part sweep, CacheGuard budgets,
  FileProvider/download paths, POST_NOTIFICATIONS request, the WebView
  pool/trim laws — no defect found this pass.

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: normal daily use — containers still carry logins
  and stay isolated; on Android 7.x the night schedule works, the password
  vault saves, the copied diagnostics log is not empty, and a backup import
  never drops a file.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The dead clone machinery's wholesale retirement — an owner-scoped
  cleanup round.
- MAINTAINER size: the live file carries beta101 + beta102 + beta103
  records under the 60,000 B law ({maint_bytes} B at this build); the next
  round's first records edit moves beta101.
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
