#!/usr/bin/env python3
"""build_handback_beta101.py — anchor-slices the beta101 feature regions out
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
    "source_id": "502819667",
    "source_url": "https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta101",
    "releases_id": "502819785",
    "releases_url": "https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta101",
    "asset_sha": "32fe194abc2e4f7f4fe6fee6c1038f7d38e0598f531c308b0906abd71e6485fe",
    "asset_md5": "6940416eaa1164c928a9d62192bf2eb4",
    "green_run": "52581256215",
    "gate_slice": "200",
    "robo_tally": "140/0/0/3",
    "head": "5ec553ef",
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
# ---- P1 THE NEW PROFILE NAMESPACE (Tab.java)
S["S_ns"] = slice_between(TAB,
                          "    // ------------------------------------------------------------ v1.4.37-beta101 (P1)",
                          "    /** v1.4.37-beta35 (P4/P8) — a context whose configuration carries the",
                          "S_ns", 8000)
S["S_cmfunc"] = slice_between(TAB, "    public static CookieManager cookieManagerFor(int n) {",
                             "    /** v1.4.37-beta83 — Clear cookies and WebStorage for container [n] so a",
                             "S_cmfunc", 4000)
S["S_cm"] = slice_to_text(TAB, "        // v1.4.37-beta100 (P1) — every container reads its OWN profile",
                          "CookieManager cm = cookieManagerFor(profileId);", "S_cm")
S["S_branch"] = slice_between(TAB, "        WebView w = null;\n"
                              "        // v1.4.37-beta100 (P1) — THE OWNER'S LAW RESTORED",
                              "        if (w == null) {", "S_branch")
# ---- P2 THE WHOLE-PROFILE SEED (Tab.java)
S["S_seed"] = slice_between(TAB, "    static String[] seedContainerFromMain(Context c, int n,",
                           "    /** v1.4.37-beta100 (P2) — THE SNAPSHOT", "S_seed", 9500)
S["S_snap"] = slice_between(TAB, "    private static String copyCookieSnapshot(java.io.File src, java.io.File destDir) {",
                           "    public static WebView createContainerWeb(Context c, int n, boolean night) {",
                           "S_snap", 16000)
S["S_seedorder"] = slice_to_text(TAB, "            // v1.4.37-beta100 (P2) — THE FILE-CLONE SEED rides the",
                                "MutableContextWrapper wctx =", "S_seedorder", 5000)
# ---- the open + the construction resolution (BrowserActivity.java)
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
                           "    private static void writeText(File f, String s) throws Exception {",
                           "S_test", 7000)
S["S_sim"] = slice_between(SIM, "    public static void main(String[] args) {",
                           'System.out.println(fails == 0 ? "ALL GREEN"', "S_sim", 11000)


HANDBACK = r"""# HANDBACK — v1.4.37-beta101 (Round 4 HOTFIX 10: THE WHOLE-PROFILE SEED + THE NEW PROFILE NAMESPACE)

versionCode 248 / "1.4.37-beta101" on wip/v1437 (main UNMOVED). Base = the
beta100 head effddce4. Written by freebuff for the next brain: this file is
COMMITTED, not chatted. §3 carries anchor-sliced code from the LIVE files
(no hand-typed code, no placeholder); §4 is the evidence; §6 is the
think-first analysis + where the hands built beyond the brief's letter.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE NEW PROFILE NAMESPACE: every container open (Copy AND Fresh) allocates a brand-new WebView profile name `bolt-cv2-<slot>-<gen>`, persisted per slot (commit) | DONE | test_v1522 B1-B3; ContainerSeedTest.containerProfileNames_areNewNamespace_uniqueAndPersisted + unmappedSlot_allocatesANewNamespaceProfile |
| P1 the mapped resolver: cookieManagerFor + clearContainerProfile + createContainerWeb use the slot's mapped name (legacy fallback line stays byte-exact) | DONE | test_v1522 B4-B6; ContainerSeedTest (alloc → name resolution) |
| P1 the opens allocate before arming/clearing (isolateLoginNow + openContainerTab) | DONE | test_v1522 D1/D2; S_alloc |
| P1 legacy `bolt-container-<n>` jars are never reused; a restored legacy tab lazily allocates a clean new profile | DONE | test_v1522 B3/B6; ContainerSeedTest.unmappedSlot_allocatesANewNamespaceProfile |
| P2 THE WHOLE-PROFILE SEED: main's Cookies DB (+ -wal + -shm, read-only cursor) AND the storage trees Local Storage / Session Storage / IndexedDB / databases / Service Worker / blob_storage / shared_proto_db | DONE | test_v1522 C1-C3; ContainerSeedTest.wholeProfileSeed_copiesStorageDirsBesideCookies |
| P2 bounded + clean: 4000 files, 24 MB/dir, 48 MB total, LOCK/LOG/LOG.old skipped, classic streams; failure deletes the partial seed (deleteSeedCopy) | DONE | test_v1522 C3/C5; S_snap |
| P2 the gate + the order + the one-shot want stay byte-exact | DONE | test_v1522 C6/C7; the 9 old ContainerSeedTest laws still green |
| THE DIAG: `container seed clone files=<N> dir=Profile <K> via=new-dir lock=<0|1> store=<N>` | DONE | test_v1522 C4 |
| FINAL GATE test_v1522 | GREEN, wired after test_v1521 | sections A-F |

## (2) THE FIELD-RECONCILIATION (the owner's beta100 log → this round)

| Reported (beta100 log) | Verdict | The evidence that decides it |
| --- | --- | --- |
| `container open n=2 mode=copy jar=seeded multiprofile=1` → `container seed clone skip=unresolved` | CONFIRMED — reused slot's old profile | the open reused "bolt-container-2" whose "Profile <n>" dir pre-existed → dir-diff saw no new dir; pref_store is lazy-flushed → no registry entry. |
| `webview= door=container name=bolt-container-2` → `container seed readback google=35 accounts=42 chess=55` with Google "problem with your cookies" + chess.com logged out | CONFIRMED — the tab attached to the poisoned half-filled jar (beta95-98) AND a Cookies-only copy cannot carry a session that binds to DOM storage / IndexedDB | the whole beta95-98 chain (decrypt, callback, sync merge, faithful merge) proved any API-level copy is a lossy re-set; the store-level copy of Cookies + storage is the only faithful path; every new open now gets a BRAND-NEW profile (never the poison). |
| sign-ins must carry over from main with NO re-sign-in | FIXED by construction | P2 copies main's whole login state BEFORE the WebView attaches to a brand-new profile dir (S_seed + S_snap). |
| parallel accounts must stay isolated (account A in main, account B in a container) | KEPT | every container setProfile's its own profile (unchanged from beta100); main's profile is never modified by the seed (read-only copy). |
| Fresh stays empty + isolated | KEPT | fresh branch byte-exact (withdraw + clear). |
| startup/restore of legacy container tabs | CHANGED INTENTIONALLY | a legacy tab with no beta101 mapping lazily allocates a clean new profile (previously: attached the poisoned legacy jar). Its owner re-signs in once — or opens a new Copy container and gets main's logins. |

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

### 3.1 P1 — THE NEW PROFILE NAMESPACE (Tab.java: alloc → persist → resolve)
```java
{S_ns}```
```java
{S_cmfunc}```
```java
{S_cm}```
```java
{S_branch}```

### 3.2 P2 — THE WHOLE-PROFILE SEED (Tab.java: the seed, the snapshot + the storage legs)
```java
{S_seed}```
```java
{S_snap}```
```java
{S_seedorder}```

### 3.3 THE OPEN (BrowserActivity.java: alloc before arm/clear) + THE RESOLUTION + THE READBACK
```java
{S_alloc}```
```java
{S_open}```
```java
{S_resolution}```
```java
{S_readback}```

### 3.4 The probes — the REAL seed under Robolectric (whole-profile copy + profile naming)
```java
{S_test}```

### 3.5 The transcribed model probe (SimSeedClone.java — new namespace, whole-profile copy, the gate, the isolation proof)
```java
{S_sim}```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b101/)

- THE PRISTINE RED: scripts/instant_load_probe_beta101.py on the pristine
  beta100 tree (effddce4) → exit 1, naming exactly the beta101 laws.
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..{gate_slice}]
  ALL GREEN — ladder_pretag.txt), the Robolectric suite {robo_tally}
  (robo_tally.txt — beta100's 137 + 3 ContainerSeedTest).
- THE BUILD: APK {local_bytes} B (HEADROOM {local_headroom} B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing: BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head {head}; CI run {green_run}; SOURCE release {source_id}
  ({source_url}) then RELEASES {releases_id} ({releases_url}),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta101.apk sha256
  {asset_sha} (md5 {asset_md5}); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1522 (the 194th rung): A the version; B P1 (alloc, commit, name
  resolution, clear/create use the mapped name, legacy fallback line
  intact); C P2 (copyProfileStorage + the 7 storage dirs, the caps + LOCK
  skip, the 6-element outcome + store= diag, deleteSeedCopy, the order,
  the gate + one-shot); D the opens allocate + the mapped readback; E the
  probes (ContainerSeedTest 3 new laws, SimSeedClone compiled + run, the
  beta101 probe green); F the fence + invariants.
- instant_load_probe_beta101: RED on the pristine beta100 tree, GREEN here;
  every live rung's F-run invocation re-pointed onto it by repin_gates_1522.
- repin_gates_1522: 247/1.4.37-beta100 → 248/1.4.37-beta101 (idempotent);
  the F-run probe re-points; the Robolectric baseline label 137/0/0/3 →
  140/0/0/3 on both CI copies (byte-identical, test_v1505 pins it).
- MAINTAINER.md: the beta98 record MOVED to MAINTAINER-ARCHIVE.md first;
  the beta101 record rides live (file stays < 60,000 B).

## (6) THE THINK-FIRST ANALYSIS + WHERE THE HANDS BUILT BEYOND THE LETTER

- (6.1) ROOT CAUSE, FROM THE CODE + THE LOG (not taken on faith): the
  beta100 log's `skip=unresolved` can only happen when the dir-diff finds
  no new "Profile <n>" dir AND the registry lookup misses. The profile
  name was the slot-literal "bolt-container-2" (reused from earlier
  betas) → its dir already existed → dir-diff empty; pref_store writes
  lazily (OnLoseForeground) → registry empty in-session. So the seed
  skipped and the WebView attached to whatever half-copied jar beta95-98
  had left in that profile (readback google=35 accounts=42 chess=55 — the
  partial snapshot, not main's store). Even when the seed DOES run, a
  Cookies-only copy cannot log Google/chess back in: both bind the session
  to DOM storage/IndexedDB, and partitioned (CHIPS) cookies only survive a
  store-level copy.
- (6.2) WHY A NEW NAME, NOT A RESET: (a) dir-diff is the only
  deterministic resolution that needs no Chromium registry flush; a
  brand-new profile name GUARANTEES a brand-new dir synchronously
  (AwBrowserContext::PrepareNewContext). (b) Legacy jars are the poison;
  reusing them re-imports the beta95-100 damage. (c) A restored legacy
  tab lazily allocates a clean profile — an honest empty jar, sign-in
  works immediately.
- (6.3) WHERE THE HANDS BUILT BEYOND THE LETTER: (a) the slot-name map
  is mirrored in a static CONTAINER_PROFILE_NAMES map so cookieManagerFor
  (int) — whose signature and legacy `ps.getOrCreateProfile("bolt-container-" + n)`
  line are gate-pinned — resolves the mapped name with zero call-site
  churn. (b) containerSeedReadback resolves the MAPPED name (otherwise
  the readback would force-create the legacy profile and report zeros);
  the dead containerJarReadback keeps the legacy line byte-exact for the
  pins. (c) copyProfileStorage skips LOCK/LOG/LOG.old and refuses a dir
  over the cap WHOLE (a half-copied LevelDB is worse than none); symlinks
  are read through File.isFile (no link following logic on API 24). (d)
  the seed outcome array widened to 6 (store-files) and the diag gained
  `store=<N>`; the old 5 fields + their log shape are untouched.
- (6.4) THE HONEST LIMITS (the device decides): (a) the storage copy is a
  point-in-time snapshot taken before the container's first attach; sites
  that keep session state only in memory (no persistence) will ask for a
  fresh sign-in — nothing can avoid that. (b) A freshly copied Local
  Storage LevelDB while main's WebView is alive is a hot copy; Chromium
  replays its log and recovers, but a corrupted copy would leave that
  container site logged out (never main — read-only copy). (c) If main's
  Cookies DB is in WAL mode with a hot -wal, the snapshot copies Cookies
  + -wal + -shm together (already the beta100 law). (d) The seed copies
  only the 7 listed storage dirs; other per-profile state (e.g. Network
  Persistent State, GPUCache) is intentionally NOT copied.
- (6.5) THE DEAD MACHINERY STAYS ON THE TREE (cloneMainCookiesIntoContainer,
  CookieDb, the lossy copy, retryContainerManagerClone, containerJarReadback)
  — zero callers, pinned standing history.
- (6.6) THE ROBOLECTRIC BOUNDARY: the seed law runs against the REAL
  Tab.seedContainerFromMain under Robolectric with REAL Chromium-shaped
  SQLite jars + real storage dirs on disk; the new-name persistence is
  probed against the real SharedPreferences; buildWeb's name resolution
  is pinned statically + by the Sim.

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ (the acceptance test): a NEW Copy-of-main
  container — the DevLog should read `container open n=<N> mode=copy
  jar=seeded multiprofile=1` → `container seed clone files=<N> dir=Profile
  <K> via=new-dir lock=<0|1> store=<N>` (NEVER skip=unresolved on a new
  open) → `container seed readback google=<N> accounts=<N> chess=<N>` with
  google/accounts/chess NON-ZERO and Google + chess.com signed in with NO
  re-sign-in; then the isolation proof (account B inside the container,
  main stays A, both survive refresh + restart).
- If the readback is still zero: the readback names it; next candidate is
  main's per-profile key material (OSCrypt) — not attempted here.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The dead clone machinery's wholesale retirement — an owner-scoped
  cleanup round.
- MAINTAINER size: the live file carries beta99 + beta100 + beta101
  records under the 60,000 B law ({maint_bytes} B at this build); the next
  round's first records edit moves beta99.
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
