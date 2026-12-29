#!/usr/bin/env python3
"""build_handback_beta100.py — anchor-slices the beta100 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md with the slices embedded verbatim.

The same law as the beta99 builder: every anchor must resolve, every
slice non-empty + BOUNDED + newline-terminated, ZERO "{S_"/"{trail}"
tokens survive, the code fences balanced — or the builder exits non-zero
without writing anything. The publish-trail constants start as
PENDING-TAG values (the pre-tag build, `--allow-pending`); the records
commit carries the verified ones.

The standing S_guard slice (the beta98 construction-time clobber-guard
block) is GONE this round — its anchor block was replaced by the
seed-resolution block (§6.3d); every era gate's HAND pin is carried by
the slices that remain (S_wiring + S_head + the new S_resolution).

--report prints every slice's byte size and writes nothing."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TRAIL = {
    "source_id": "502664061",
    "source_url": "https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta100",
    "releases_id": "502664253",
    "releases_url": "https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta100",
    "asset_sha": "5e84459bfdc1c338450d8d7b159a0c02c7178234612e945170b2e1f5ead50d38",
    "asset_md5": "93d85ba07a12c70f375114bb7b9c7d52",
    "green_run": "52561967219",
    "gate_slice": "199",
    "robo_tally": "137/0/0/3",
    "head": "b4dd5280",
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
# ---- STANDING — the container-cookie laws (dead for seeding since
# beta100, pinned history: the beta92 fallback legs, the beta97 sync
# merge-write, the beta98 seal)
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
# (S_guard is GONE — its anchor block (the beta98 construction-time
# clobber guard) was replaced by the seed-resolution block; the era
# gates' HAND pins all ride the slices above + S_resolution below)
# ---- P1 THE REVERT (Tab.java)
S["S_branch"] = slice_between(TAB, "        WebView w = null;\n"
                              "        // v1.4.37-beta100 (P1) — THE OWNER'S LAW RESTORED",
                              "        if (w == null) {", "S_branch")
S["S_cm"] = slice_to_text(TAB, "        // v1.4.37-beta100 (P1) — every container reads its OWN profile",
                          "CookieManager cm = cookieManagerFor(profileId);", "S_cm")
# ---- P2 THE FILE-CLONE SEED (Tab.java)
S["S_statics"] = slice_between(TAB, "    /** the containers whose Copy-of-main open armed the seed",
                              "    private static java.util.HashMap<String, java.util.HashSet<String>> listProfileDirs(",
                              "S_statics", 5500)
S["S_seed"] = slice_between(TAB, "    static String[] seedContainerFromMain(Context c, int n,",
                           "    /** v1.4.37-beta100 (P2) — THE SNAPSHOT", "S_seed", 9500)
S["S_snap"] = slice_between(TAB, "    private static String copyCookieSnapshot(java.io.File src, java.io.File destDir) {",
                           "    public static WebView createContainerWeb(Context c, int n, boolean night) {",
                           "S_snap", 7000)
S["S_seedorder"] = slice_to_text(TAB, "            // v1.4.37-beta100 (P2) — THE FILE-CLONE SEED rides the",
                                "MutableContextWrapper wctx =", "S_seedorder")
# ---- the open + the construction resolution (BrowserActivity.java)
S["S_open"] = slice_between(BA, "            if (copyMain) {\n"
                            "                // v1.4.37-beta100 (P1+P2) — THE OWNER'S LAW: a Copy-of-main",
                            "            tm.scheduleSave();", "S_open", 9000)
S["S_resolution"] = slice_to_text(BA, "            // v1.4.37-beta40 (P6) — the first-construction moment",
                                 "containerSeedReadback(nS);", "S_resolution")
S["S_readback"] = slice_between(BA, "    protected void containerSeedReadback(final int n) {",
                               '    /** cookie NAMES per line', "S_readback")
S["S_toast"] = slice_to_text(BA, "            // v1.4.37-beta38 (P3) — THE FEATURE-BIT LINE",
                            '+ " multiprofile=" + (mp ? 1 : 0));', "S_toast", 4500)
# ---- the probes
S["S_test"] = slice_between(TF, "    /** ONE new dir between before and now",
                           "    /** a POPULATED dest jar is NEVER overwritten", "S_test")
S["S_sim"] = slice_between(SIM, "    public static void main(String[] args) {",
                           'System.out.println(fails == 0 ? "ALL GREEN"', "S_sim", 9500)


HANDBACK = r"""# HANDBACK — v1.4.37-beta100 (Round 4 HOTFIX 9: THE FILE-CLONE SEED — the owner's law restored)

versionCode 247 / "1.4.37-beta100" on wip/v1437 (main UNMOVED). Base = the
beta99 head 8344a0e0. Written by zai (the HANDS) for Qwen (the BRAINS):
this file is COMMITTED, not chatted. §3 carries anchor-sliced code from
the LIVE files (no hand-typed code, no placeholder); §4 is the evidence;
§6 is the think-first analysis (the candidates) + where the hands built
beyond the brief's letter, with evidence.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE REVERT: every container (copy AND fresh) gets its own profile again — no container ever rides the default jar | DONE | test_v1521 B1-B6; SimSeedClone leg A (a COPY container setProfile; a FRESH container setProfile; tabs.json carries NO "cic" key); the containerIsCopy flag + both restore reads are GONE from the tree |
| P1 the cookie-manager line + the static cookieManagerFor | DONE, byte-exact | test_v1521 B4/B5; test_v1506 A6 re-pointed back onto `cookieManagerFor(profileId)` |
| P2 THE FILE-CLONE SEED: register → resolve dest → clone main's DB → THEN the WebView (nothing touches the profile's CookieManager before the clone) | DONE | test_v1521 C1 (the order inside createContainerWeb); ContainerSeedTest.aNewProfileDir_resolvesByDirDiff_andClonesMainJar (a REAL byte-identical clone) |
| P2 THE DEST RESOLUTION (deterministic, two legs: the before/after dir-diff via=new-dir; the registry name→path via=registry; ambiguity → skip, never a guess) | DONE | test_v1521 C3/C4; ContainerSeedTest (the dir-diff leg, the registry leg, the ambiguous skip) |
| P2 THE GATE (dest absent, or a ZERO-ROW jar in a profile created THIS session — never a populated one) + the one-shot want + seed-once | DONE | test_v1521 C5/C2; ContainerSeedTest (aPopulatedDest_isNeverOverwritten; aZeroRowSessionDest_isReplaced; aZeroRowForeignDest_isNeverTouched; theWantIsOneShot) |
| P2 THE CLONE (the read-only cursor on the source; "" + -wal + -shm) | DONE | test_v1521 C6/C7; the revived beta93/94 copyCookieSnapshot |
| P2 FAILURE = CLEAN (any skip leaves the container EMPTY + isolated; the honest toast + diag) + the resolution block (seedSet DONE + the latch + the readback) | DONE | test_v1521 C8/D1-D4; SimSeedClone (failure=clean; the unresolved skip) |
| THE RETIREMENT: no lossy copy + merge seeding call sites remain | DONE (zero callers; the machinery stays as dead pinned history) | test_v1521 D5/D7; grep: cloneMainCookiesIntoContainer/retryContainerManagerClone have definitions only |
| FINAL GATE test_v1521 | GREEN, wired after test_v1520 | sections A-F |

## (2) THE FIELD-RECONCILIATION (the beta99 review → this round)

| Reported (the owner's beta99 field) | Verdict | The evidence that decides it |
| --- | --- | --- |
| "Copy of main" broke the isolation — no parallel different accounts | CONFIRMED — the beta99 model itself | beta99 made a copy container BE main (the default jar); this round reverts it wholesale (test_v1521 B1-B6). |
| the merge/decrypt copy still went stale (beta95-98) | REFUTED as the model — the FILE CLONE replaces it | the arc's corpses (AES decrypt, the callback form, the faithful-but-refused sync merge) are all SNAPSHOT-re-sets through the API; the seed is now the STORE itself (byte-exact file copy — ContainerSeedTest). |
| seeded logins must WORK in a NEW copy container | OPEN — the device's run decides | the file clone lands the exact bytes; the OSCrypt-key question is the one unknown (§6.4a); the readback diag + the owner's run decide it. |
| Fresh stays empty + isolated | KEPT | the fresh branch byte-exact minus the retired flag line (test_v1521 D6). |
| the beta93 search fix, the group-open toggle, the workspace restore, the settings font, the media/bg laws, the seed-once machine, the mid-flow ban | UNTOUCHED | test_v1521 F1-F3. |

## (3) THE CODE (anchor-sliced from the live files)

### 3.0 STANDING — the beta93 settings-search crash fix (UNTOUCHED this round)
```xml
{S_ids}```
```java
{S_bind}```

### 3.0b STANDING — the container-cookie laws (dead for seeding since beta100 — pinned history)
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

### 3.1 P1 — buildWeb's container branch: EVERY container takes it (the beta99 shared-jar branch is reverted)
```java
{S_branch}```

### 3.2 P1 — the cookie-manager line: every container reads its OWN profile manager (the static stays byte-exact)
```java
{S_cm}```

### 3.3 P2 — the seed's arm/withdraw/outcome statics (the one-shot want)
```java
{S_statics}```

### 3.4 P2 — THE SEED: the two-leg dest resolution, the gate, the clone (Tab.seedContainerFromMain)
```java
{S_seed}```

### 3.5 P2 — THE SNAPSHOT: the read-only cursor + the zero-row test (beta93/94's copyCookieSnapshot revived, -shm added)
```java
{S_snap}```

### 3.6 P2 — THE ORDER inside createContainerWeb: list before → getOrCreateProfile → the seed → THEN the WebView constructs
```java
{S_seedorder}```

### 3.7 THE OPEN — the copy branch arms the seed (PENDING + the latch); the fresh branch withdraws + keeps its clear
```java
{S_open}```

### 3.8 THE CONSTRUCTION RESOLUTION — the outcome resolves the seed DONE + opens the latch (the beta98 retry block is replaced)
```java
{S_resolution}```

### 3.9 THE SEED READBACK — the container's OWN manager answers what the clone left (counts only, a bounded <=2s wait for the async store load)
```java
{S_readback}```

### 3.10 The honest toasts + the jar=seeded / jar=isolated open line
```java
{S_toast}```

### 3.11 The probes — the REAL seed under Robolectric (a Chromium-shaped SQLite jar, a real dir-diff, a byte-identical clone)
```java
{S_test}```

### 3.12 The transcribed model probe (SimSeedClone.java — the owner's law, the resolution, the gate, failure=clean, THE ISOLATION PROOF)
```java
{S_sim}```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b100/)

- THE OWNER'S LAW, quoted from the brief and pinned by the round: a
  container tab is an ISOLATED cookie jar — different accounts on the
  same site in parallel. beta99's shared jar made a copy container BE
  main. The beta91-100 arc's full corpse list (lossy → decrypt → merge →
  sync-write → clobber-guard → share) leaves exactly ONE model untried:
  the byte-exact FILE copy of main's own store.
- THE PRISTINE RED: scripts/instant_load_probe_beta100.py on a pristine
  beta99 worktree (the tag) → exit 1, 20 failures naming exactly the
  beta100 law (red_probe_beta100_pristine_8344a0e0.txt).
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..{gate_slice}]
  ALL GREEN — ladder_pretag.txt), the Robolectric suite {robo_tally}
  (robo_tally.txt — beta99's 130 - 2 TabCopyFlagTest + 9
  ContainerSeedTest).
- THE BUILD: APK {local_bytes} B (HEADROOM {local_headroom} B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing:
  BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head {head}; CI run {green_run}; SOURCE release {source_id}
  ({source_url}) then RELEASES {releases_id} ({releases_url}),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta100.apk sha256
  {asset_sha} (md5 {asset_md5}); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1521 (the 193rd rung): A the version; B P1 (the flag GONE, the
  branch restored, the cm line restored, the static byte-exact,
  setProfile always); C P2 (the order, the want, the two-leg resolution,
  the honest skips, the gate, the clone shape, the zero-row test, the
  diag law, the statics); D the open + the resolution + the readback +
  the retirement; E the probes (ContainerSeedTest's nine laws, SimSeedClone
  compiled + run, the beta100 probe green); F the fence + the
  invariants.
- instant_load_probe_beta100: RED 20 on the pristine beta99 tree, GREEN
  here; every live rung's F-run invocation re-pointed onto it by
  repin_gates_1521.
- repin_gates_1521: 246/1.4.37-beta99 → 247/1.4.37-beta100 (idempotent);
  dated re-points: the eight beta99-era rung shapes onto the
  arm-the-seed law; the retry CALL pins onto absence; test_v1506 A6 back
  onto the restored cookieManagerFor line; THE PREDECESSOR RUNG
  (test_v1520) flipped wholesale onto the beta100 law; the Robolectric
  baseline label 130/0/0/3 → 137/0/0/3 on both CI copies.
- MAINTAINER.md: the beta97 record MOVED to MAINTAINER-ARCHIVE.md first
  (the brief's order); the beta100 record rides live.

## (6) THE THINK-FIRST ANALYSIS + WHERE THE HANDS BUILT BEYOND THE LETTER (with evidence)

- (6.1) THE CANDIDATES (written before the fix, per the loop law):
  (A) CHOSEN — the full revert + the construction-time file clone with
  the deterministic dir-diff (the brief's P1+P2). PROS: the owner's law
  holds by construction (setProfile for EVERY container — isolation is
  the WebView's own profile machinery); the seed is the STORE itself
  (byte-exact copy — no API round-trip, no decrypt, no attribute
  guessing: the whole beta95-98 corpse class is unreachable); the dest
  resolution is deterministic for FIRST constructions (the dir-diff —
  beta93's registry-never-flushed corpse is sidestepped); the gate makes
  the seed ONCE (a populated jar is sacred). CONS: the OSCrypt-key
  question (below); the registry leg still depends on Chromium's flush
  for re-constructions.
  (B) REFUTED — keep beta99's share + a detach button: violates the
  owner's law (while shared, the jar IS main's — no parallel different
  accounts, the exact field complaint); a detach is another copy at
  heart (the moment it detaches it holds a snapshot).
  (C) REFUTED — keep the isolated jar + merge seeding (the beta96-98
  model): the proven-stale corpse — a snapshot re-set through the API
  cannot track a rotating session (the owner's beta98 log: set=1776
  faithful, still refused).
- (6.2) THE DIAGNOSIS CONFIRMED, NOT TAKEN ON FAITH. The loop law's (a)
  read: the live beta99 code made buildWeb skip setProfile for copy tabs
  — the owner's law (the brief's own words) contradicts the code, and
  the field confirms the feature broke. The (b) confirmation: the brief
  itself orders the revert (P1 names the exact lines). No contradiction
  between the brief and the code was found on the P2 side either:
  beta94's cloneDefaultCookieDb ran INSIDE createContainerWeb between
  the registration and the WebView construction (git show
  v1.4.37-beta94:Tab.java line ~1452) — the brief's ORDER is the
  beta94 order, revived.
- (6.3) WHERE THE HANDS BUILT BEYOND THE LETTER (each with its reason):
  (a) THE mp=0 CASE — the copy open arms the seed ONLY when
  Tab.containerProfilesSupported(this); on a non-multiprofile WebView the
  seed marks DONE instead (no container construction ever consumes an
  arm there — arming PENDING would leave every first load bounded-waiting
  1500ms for a latch nobody opens). (b) THE READBACK POLL — the
  container's cookie store loads async after the WebView attaches; the
  readback polls up to 8x250ms (<=2s), stopping early once a count is
  non-zero — a bounded, honest read (an unpolled immediate read would
  name google=0 on a seeded jar and mislead the next round). (c) -shm
  COPIED TOO — beta94's snapshot copied "" + -journal + -wal; the brief
  says "" + -wal + -shm, matching beta97's CookieDb.read SIBLINGS
  proof (the -shm sibling rides readable on device) — the brief's list
  was followed. (d) S_guard DROPPED from the standing handback slices —
  its anchor block (the beta98 construction-time clobber guard) is the
  block this round REPLACED with the seed resolution; no era gate's
  HAND pin requires it (test_v1519's pins all ride S_wiring/S_head),
  and the new S_resolution slice carries the same region's law.
- (6.4) THE HONEST LIMITS (the device decides): (a) THE OSCRYPT-KEY
  QUESTION — the container profile must decrypt main's cloned blobs with
  the same key material; if the profile's key differs, the clone lands
  unreadable: the readback names it (files=N with google=0 accounts=0
  chess=0) and the container stays empty+isolated (sign-in works). (b)
  THE beta99-ERA COPY CONTAINERS — their profile dirs never held a jar
  (beta99 kept them on the default profile); after this round they
  restore EMPTY + isolated — the honest cost of un-sharing; their owners
  open a NEW Copy container. (c) THE REGISTRY FLUSH — a re-construction
  resolves its dest via pref_store; the <=3s poll covers a fresh flush;
  an unresolved registry names itself in the skip diag (never a guess).
- (6.5) THE DEAD MACHINERY STAYS ON THE TREE. The clone machine
  (cloneMainCookiesIntoContainer, CookieDb, the lossy copy, the retry,
  the jar-on-disk probe) has ZERO callers now — kept byte-exact as
  pinned standing history (the brief's fence + the gates' own pins).
- (6.6) THE ROBOLECTRIC BOUNDARY, HONESTLY SCOPED. The seed law is
  probed against the REAL Tab.seedContainerFromMain under Robolectric
  with REAL Chromium-shaped SQLite jars (the same fixture law as
  CookieDbTest) — a stronger probe than beta99's flag round-trip.
  buildWeb's branch law is pinned statically + by the Sim; asserting
  the live profile under Robolectric (WebViewCompat.getProfile on a
  shadow WebView) is not reliable — not attempted (the standing note).
- (6.7) THE SANDBOX RECYCLE between rounds ate the JDK graft (the
  system JDK is headless-trimmed). The standing recipe re-ran and this
  time grafted INTO THE PINNED LAYOUT (/home/z/jdk21/usr/lib/jvm/
  java-21-openjdk-amd64 — release.sh's JDK_DIR + every gate's _javac
  fallback) so a recycle cannot break the pinned paths again.

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ (the acceptance test): a NEW Copy-of-main
  container — the DevLog's `container open n=<N> mode=copy jar=seeded
  multiprofile=<0|1>` then `container seed clone files=<N> dir=Profile
  <K> via=new-dir|registry lock=<0|1>` (or `container seed clone
  skip=<reason>` — a skip is EMPTY + isolated, sign-in works) then
  `container seed readback google=<N> accounts=<N> chess=<N>`; Google
  AND chess.com signed in with NO re-sign-in; THE ISOLATION PROOF —
  signing into a DIFFERENT account inside the container leaves main's
  account untouched; Fresh empty; restart keeps the container's OWN
  session.
- THE OSCRYPT-KEY READ decides the next round: a seeded readback with
  google>0 means the clone decrypts (the model WORKS); files=N with
  google=0 names the key question (the next candidate: copy the
  profile's key material or seed through the store's own import).
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The dead clone machinery's wholesale retirement (a sweep of absence
  pins) — an owner-scoped cleanup round.
- The two standing owner decisions (the .so ABI set; the git-history
  purge at c8cf8a0) + the store-password question (the LEGACY password
  opens the store; the rotated offline value fails keytool).
- MAINTAINER size: the live file carries beta98 + beta99 + beta100
  records under the 60,000 B law ({maint_bytes} B at this build); the
  next round's first records edit moves beta98.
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
