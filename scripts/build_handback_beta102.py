#!/usr/bin/env python3
"""build_handback_beta102.py — anchor-slices the beta102 feature regions out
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
    "source_id": "502883107",
    "source_url": "https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta102",
    "releases_id": "502883203",
    "releases_url": "https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta102",
    "asset_sha": "e9c423185e2fab961651c34c4700c772ca406265833d937583c5400a7983a841",
    "asset_md5": "385fd60504dddd15569675f1c15c986a",
    "green_run": "52590867456",
    "gate_slice": "201",
    "robo_tally": "143/0/0/3",
    "head": "d252b23b",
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
S["S_sim"] = slice_between(SIM, "    public static void main(String[] args) {",
                           'System.out.println(fails == 0 ? "ALL GREEN"', "S_sim", 11000)


HANDBACK = r"""# HANDBACK — v1.4.37-beta102 (Round 4 HOTFIX 11: THE ORPHAN SWEEP + THE NO-WAIT DOOR)

versionCode 249 / "1.4.37-beta102" on wip/v1437 (main UNMOVED). Base = the
beta101 head 5ec553ef. Written by freebuff for the next brain: this file is
COMMITTED, not chatted. §3 carries anchor-sliced code from the LIVE files
(no hand-typed code, no placeholder); §4 is the evidence; §6 is the
think-first analysis.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE ORPHAN SWEEP: `Tab.pruneContainerProfiles(Context)` deletes registered `bolt-cv2-*` profile dirs that no slot maps (kept = persisted p<n> + the in-memory cache) | DONE | test_v1523 B1-B6; ContainerSeedTest.orphanedContainerProfiles_arePruned_mappedOnesKept |
| P1 bounded + off the UI thread: 32 deletions/sweep, daemon thread from allocContainerProfileName, diag `container profiles prune removed=<N>` | DONE | test_v1523 B5/B6; S_prune |
| P1 never a guess: unregistered dirs, legacy `bolt-container-*`, foreign names, Default, mapped profiles untouched; a bad/missing registry skips that root | DONE | test_v1523 B3/B4; ContainerSeedTest.prune_skipsUnreadableRegistry_neverDeletes |
| P2 THE NO-WAIT DOOR: `Tab.seedCopyArmed(n)` + `awaitContainerSeed` returns at once while the copy seed is still ARMED (its clone lands synchronously in buildWeb before the WebView + first load); the opens (`openContainerTab` + `isolateLoginNow`) keep allocating before arming | DONE | test_v1523 C1-C3; ContainerSeedTest.seedCopyArmed_tracksTheOneShotWant |
| THE FENCE: the 1500 ms latch, the fresh-clear wait, the seed-once machine, the beta101 namespace + whole-profile seed, the standing dead machinery | KEPT | test_v1523 C4/F1/F2; the beta101 rungs stay green |
| FINAL GATE test_v1523 | GREEN, wired after test_v1522 | sections A-F |

## (2) THE FIELD-RECONCILIATION (the owner's beta101 log → this round)

| Observed (beta101 log) | Verdict | The evidence that decides it |
| --- | --- | --- |
| `container seed clone files=20 dir=Profile 6 via=new-dir lock=1 store=19` + `webview= door=container name=bolt-cv2-2-my9182sv-1` | FIXED (beta101) | the new namespace + whole-profile seed resolved via=new-dir; readback google=17 accounts=24 chess=30; Google/chess.com/z.ai logins carry over and stay isolated — the owner: "Everything seems to work fine." |
| `container seed wait=1501 state=cap` before the clone | CONFIRMED — a dead wait | the copy seed is armed at open and runs synchronously inside createContainerWeb (buildWeb); the door-1 wait could only burn the full cap → P2 skips it while armed. |
| every open leaves the previous profile dir on disk (a seeded copy up to ~48 MB) | CONFIRMED (code read) | allocContainerProfileName persists a new name and the old one is never reused or deleted → P1 sweeps registered orphans. |
| `captcha seen host=chess.com`, `ready=timeout`, `trimMemory level=15` | NOT OUR BUGS | site anti-bot check; slow site load; the normal Android memory signal (no tab lost). |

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

### 3.2 P1 — THE ORPHAN SWEEP (Tab.java: pruneContainerProfiles + scheduleContainerPrune)
```java
{S_prune}```

### 3.3 P2 — THE NO-WAIT DOOR (Tab.java + BrowserActivity.java)
```java
{S_armed}```
```java
{S_nowait}```

### 3.4 STANDING — the beta101 whole-profile seed (Tab.java: the seed, the snapshot + the storage legs)
```java
{S_seed}```
```java
{S_snap}```
```java
{S_seedorder}```

### 3.5 STANDING — the open, the resolution, the readback (BrowserActivity.java)
```java
{S_alloc}```
```java
{S_open}```
```java
{S_resolution}```
```java
{S_readback}```

### 3.6 The probes — the REAL sweep + the armed flag under Robolectric
```java
{S_test102}```

### 3.7 The beta101 probes (standing)
```java
{S_test}```

### 3.8 The transcribed model probe (SimSeedClone.java — standing)
```java
{S_sim}```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b102/)

- THE PRISTINE RED: scripts/instant_load_probe_beta102.py on the pristine
  beta101 tree (5ec553ef) → exit 1, naming exactly the beta102 laws.
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..{gate_slice}]
  ALL GREEN — ladder_pretag.txt), the Robolectric suite {robo_tally}
  (robo_tally.txt — beta101's 140 + 3 ContainerSeedTest).
- THE BUILD: APK {local_bytes} B (HEADROOM {local_headroom} B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing: BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head {head}; CI run {green_run}; SOURCE release {source_id}
  ({source_url}) then RELEASES {releases_id} ({releases_url}),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta102.apk sha256
  {asset_sha} (md5 {asset_md5}); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1523 (the 195th rung): A the version; B P1 (pruneContainerProfiles,
  scheduleContainerPrune + its alloc hook, the kept-set filter, the
  namespace + path gates, deleteTree + diag, the 32 cap); C P2
  (seedCopyArmed + the no-wait line before l.await, the latch + diag kept);
  D the probes (ContainerSeedTest 3 new laws, no fixture shadows); E the
  beta102 probe green; F the fence + invariants.
- instant_load_probe_beta102: RED on the pristine beta101 tree, GREEN here;
  every live rung's invocation re-pointed onto it by repin_gates_1523.
- repin_gates_1523: 248/1.4.37-beta101 → 249/1.4.37-beta102 (idempotent);
  the probe re-points; the Robolectric baseline label 140/0/0/3 → 143/0/0/3
  on both CI copies (byte-identical).
- MAINTAINER.md: the beta99 record MOVED to MAINTAINER-ARCHIVE.md first;
  the beta102 record rides live (file stays < 60,000 B).

## (6) THE THINK-FIRST ANALYSIS

- (6.1) WHY THE SWEEP READS THE REGISTRY: Chromium's name→dir map lives in
  `<webview root>/pref_store` (profile.list, JSON). Deleting a dir by
  guessing the profile-name → dir mapping is impossible (the counter dir
  number is creation order). So the sweep deletes only dirs the registry
  names, only in our `bolt-cv2-` namespace, only when no slot maps the
  name. The registry itself is NOT rewritten (Chromium holds it in memory
  and rewrites it at flush — an edit would be undone); a stale entry whose
  dir is gone is harmless: the name is unique and never requested again.
- (6.2) WHY THE KEPT SET IS prefs + memory: after a restart the in-memory
  map is empty until a slot is touched; the persisted `p<n>` values are the
  durable truth. Both are read, so a restored container tab's profile is
  never swept.
- (6.3) WHY THE NO-WAIT DOOR IS SAFE: the copy seed's only runner is
  `createContainerWeb` (synchronous inside buildWeb — register → clone →
  THEN the WebView + first load); while the one-shot want is still in
  SEED_WANT no WebView exists to navigate, so the wait can never do useful
  work. The wait line itself stays: the fresh clear is asynchronous, and
  the latch still bounds it. A seed already consumed reads false → no
  change.
- (6.4) THE HONEST LIMITS: (a) the sweep cannot delete profiles Chromium
  registered whose dir name shape differs (refused — never a guess); (b)
  legacy `bolt-container-*` dirs are untouched (small and no longer used;
  retiring them is a separate cleanup); (c) a fresh orphan from the current
  open is removed by the next open's sweep (the new name is mapped/kept);
  (d) the registry is not rewritten (see 6.1).
- (6.5) THE DEAD MACHINERY STAYS ON THE TREE (pinned standing history).
- (6.6) THE ROBOLECTRIC BOUNDARY: the sweep runs against REAL dirs + a REAL
  pref_store JSON + the real SharedPreferences; the armed flag is probed
  through the real statics. The UI-thread skip itself is pinned statically
  (the line before l.await).

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: open a Copy container → no `container seed wait=`
  line before the clone (the clone follows the open promptly), logins carry
  over; after several container opens, DevLog shows `container profiles
  prune removed=<N>` and the app storage does not grow without bound.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The dead clone machinery's wholesale retirement — an owner-scoped
  cleanup round.
- MAINTAINER size: the live file carries beta100 + beta101 + beta102
  records under the 60,000 B law ({maint_bytes} B at this build); the next
  round's first records edit moves beta100.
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
