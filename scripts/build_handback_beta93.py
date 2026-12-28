#!/usr/bin/env python3
"""build_handback_beta93.py — anchor-slices the beta93 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md with the slices embedded verbatim.

The same law as the beta92 builder: every anchor must resolve, every
slice non-empty + BOUNDED + newline-terminated, ZERO "{S_"/"{trail}"
tokens survive, the code fences balanced — or the builder exits non-zero
without writing anything. THE PENDING GUARD reads the TRAIL VALUES only
(the seed machine's SEED_PENDING constants legitimately ride the code
slices). The publish-trail constants start as PENDING-TAG values (the
pre-tag build, `--allow-pending`); the records commit carries the
verified ones.

--report prints every slice's byte size and writes nothing."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- the publish trail (this round's own verified legs) ----
TRAIL = {
    "source_id": "501214979",
    "source_url": "https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta93",
    "releases_id": "501215044",
    "releases_url": "https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta93",
    "asset_sha": "677b12b6ed31c330420f284c23f2d299a8a23518f43760066f6955004c88651b",
    "green_run": "52344395279",
    "gate_slice": "192",
    "robo_tally": "134/0/0/3",
    "head": "470934a2",
    "local_bytes": "2,892,563",
    "local_headroom": "107,437",
}


def rd(p):
    return open(os.path.join(ROOT, p), encoding="utf8", errors="replace").read()


def slice_between(src, start, end, label, max_bytes=7000):
    """both anchors resolve; the slice is non-empty AND bounded (a slice
    over its bound is a RUNAWAY — an end anchor matched far below)."""
    a = src.find(start)
    if a < 0:
        sys.exit("HANDBACK anchor not found (%s): %r" % (label, start[:70]))
    b = src.find(end, a + len(start))
    if b <= a:
        sys.exit("HANDBACK end anchor not found (%s): %r" % (label, end[:70]))
    out = src[a:b]
    return checked(out, label, max_bytes)


def slice_to_text(src, start, end, label, max_bytes=7000):
    """…through the END of the line that carries [end]."""
    a = src.find(start)
    if a < 0:
        sys.exit("HANDBACK anchor not found (%s): %r" % (label, start[:70]))
    # an anchor given WITHOUT its indent starts on its own line
    if not start.startswith(" "):
        a = src.rfind("\n", 0, a) + 1
    b = src.find(end, a + len(start))
    if b <= a:
        sys.exit("HANDBACK end anchor not found (%s): %r" % (label, end[:70]))
    b = src.find("\n", b)
    out = src[a:b + 1]
    return checked(out, label, max_bytes)


def slice_lines(src, anchor, n, label, max_bytes=7000):
    """[anchor] line + the next [n] lines."""
    a = src.find(anchor)
    if a < 0:
        sys.exit("HANDBACK anchor not found (%s): %r" % (label, anchor[:70]))
    out = "\n".join(src[a:].split("\n")[:n + 1]) + "\n"
    return checked(out, label, max_bytes)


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
SHA = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
IDS = rd("app/src/main/res/values/ids.xml")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TJ = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
SSPT = rd("app/src/test/java/com/bolt/browser/ui/SettingsSearchPoolTest.java")
CCT = rd("app/src/test/java/com/bolt/browser/core/ContainerCloneTest.java")
CJ = rd("app/src/test/java/com/bolt/browser/ui/ContainerCookieJarTest.java")

S = {}
# ---- P1 (the settings-search crash)
S["S_ids"] = slice_to_text(IDS, "    <!-- v1.4.37-beta93 (P1) — the settings-search pooled row",
                           "</resources>", "S_ids")
S["S_bind"] = slice_to_text(SHA, "    private void bindResultRow(int slot, Entry e) {",
                           "row.setVisibility(android.view.View.VISIBLE);\n    }", "S_bind")
S["S_p1test"] = slice_to_text(SSPT, "    @Test\n    public void firstPooledBindDoesNotThrow",
                              "    }\n\n    @Test\n    public void thePooledRowKeysAreApplicationIds",
                              "S_p1test")
# ---- P2 leg 2 (the lossy copy skips Google)
S["S_skip"] = slice_to_text(BA, "// v1.4.37-beta93 (P2 leg 2) — THE LOSSY COPY SKIPS GOOGLE:",
                           "                }", "S_skip")
S["S_skipline"] = slice_to_text(BA, "// v1.4.37-beta92 (P1) — the proving line: __Host-",
                                'google-skipped=1 hosts=" + gN);', "S_skipline")
S["S_gskiptest"] = slice_to_text(CJ, "    /** v1.4.37-beta93 (P2 leg 2) — THE LOSSY COPY SKIPS GOOGLE. Google's",
                                 "assertEquals(0, tally[1]);\n    }", "S_gskiptest")
# ---- P2 leg 1 (the registry-aware clone)
S["S_resolver"] = slice_to_text(BA, "    public static String containerProfileDirFromRegistry(",
                                'Pattern.compile("Profile [0-9]{1,9}");', "S_resolver")
S["S_wantdoors"] = slice_to_text(TJ, "    private static final java.util.HashSet<Integer> DB_CLONE_WANTED",
                                 "    private static final String[] sCloneMeta", "S_wantdoors")
S["S_create"] = slice_between(TJ, "    public static WebView createContainerWeb(Context c, int n, boolean night) {",
                              "    /** v1.4.37-beta93 (P2 leg 1) — THE DB-CLONE WANT (the Fresh guard).", "S_create")
S["S_clone"] = slice_between(TJ, "    public static int cloneDefaultCookieDb(Context c, String profileName) {",
                             "    /** v1.4.37-beta93 (P2 leg 3) — THE RECOVERY CLEAR, version-gated + ONCE",
                             "S_clone", 14000)
S["S_arm"] = slice_lines(BA, "synchronized (containerWantsCopy) { containerWantsCopy.add(n); }", 4, "S_arm")
S["S_withdraw"] = slice_lines(BA, "synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }", 4,
                              "S_withdraw")
# ---- P2 leg 3 (the recovery clear)
S["S_recovery"] = slice_between(TJ, "    /** v1.4.37-beta93 (P2 leg 3) — THE RECOVERY CLEAR, version-gated + ONCE",
                                "    public JSONObject toJson() {", "S_recovery", 16000)
S["S_clonetest"] = slice_to_text(CCT, "    @Test\n    public void leg1_freshProfileDir_clonesTheDefaultJar_there() throws Exception {",
                                'assertEquals("1", m[2]);', "S_clonetest")
S["S_dbclear_test"] = slice_to_text(CCT, "    @Test\n    public void leg3_theDbClear_deletesOnlyTheGoogleRows()",
                                    "rows(jar, Tab.GOOGLE_ROW_WHERE));\n    }", "S_dbclear_test")

HANDBACK = r"""# HANDBACK — v1.4.37-beta93 (Round 4 HOTFIX 2: THE SETTINGS-SEARCH CRASH + THE GOOGLE CONTAINER FIX)

versionCode 240 / "1.4.37-beta93" on wip/v1437 (main UNMOVED). Base = the
beta92 head a1575978. Written by zai (the HANDS) for Qwen (the BRAIN):
this file is COMMITTED, not chatted. §3 carries anchor-sliced code from
the LIVE files (no hand-typed code, no placeholder); §4 is the evidence;
§6 is where the hands disagree with the brief, with evidence.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE SETTINGS-SEARCH CRASH | PROVEN FIXED | Root cause: framework-id keyed tags (android.R.id.icon/title/text1) are refused by View.setTag (package byte 0x01 ≠ 0x7f). Three application ids now; SettingsSearchPoolTest 2/2 |
| P2 leg 1 THE REGISTRY-AWARE DB CLONE | DONE + probes | ContainerCloneTest: 9 leg-1 tests on REAL SQLite jars (of 18 in the class) |
| P2 leg 2 THE LOSSY COPY SKIPS GOOGLE | DONE + probes | ContainerCookieJarTest 16/16 (the new Google-skip probe: only the example.com line is emitted; tally google=4) |
| P2 leg 3 THE RECOVERY CLEAR | DONE, MECHANISM CHANGED (§6.1) + probes | ContainerCloneTest: 7 leg-3 + 2 predicate tests (18/18 total); the sweep proven by its emitted lines |
| FINAL GATE test_v1514 | GREEN, wired after test_v1513 | sections A-G |
| The beta92 fence (seed-once / retry / await / ban) | UNTOUCHED | test_v1513 D1-D7 + test_v1514 G7 |

## (2) THE FIELD-RECONCILIATION (the beta92 review → this round)

| Reported | Verdict | The evidence that decides it |
| --- | --- | --- |
| Settings search crashes on the first keystroke | PROVEN FIXED | The create leg itself called row.setTag(android.R.id.icon, …) — the crash fires on the FIRST result row (the first keystroke), not only on a pooled rebind. SettingsSearchPoolTest drives the real bindResultRow: create + rebind + tag read-back; the framework ids are shown throwing. |
| Google sign-in in a Copy-of-main container fails / does not stick | FIXED by design + probes; the DEVICE RED→GREEN is the owner's run | Two mechanisms (§6.1): beta92's clone was INERT (name-derived dirs no Chromium reads) and the lossy loop's guessed Google copies were all the container had; and the brief's CookieManager clear could never remove HttpOnly auth cookies. Now: registry-resolved clone + Google skipped by the lossy loop + a row delete on the jar before its WebView loads it. |
| Other sites still carry over | KEPT | ContainerCookieJarTest 16/16 (the beta92 domain-scope probes unchanged). |
| B/C/D/E of the beta92 field review | CONFIRMED on the owner's RMX2020 | Untouched; pinned. |

## (3) THE CODE (anchor-sliced from the live files)

### 3.1 P1 — the three application ids (res/values/ids.xml)
```xml
{S_ids}```

### 3.2 P1 — bindResultRow (SettingsHomeActivity.java): setTag and getTag agree
```java
{S_bind}```

### 3.3 P1 — the Robolectric probe (SettingsSearchPoolTest.java)
```java
{S_p1test}```

### 3.4 P2 leg 2 — the lossy copy skips Google (BrowserActivity.copyCookiesToJar)
```java
{S_skip}```
The proving lines at the open-time clone caller (the retry leg repeats them):
```java
{S_skipline}```
The probe (ContainerCookieJarTest.java):
```java
{S_gskiptest}```

### 3.5 P2 leg 1 — the registry resolver (BrowserActivity.java, now public; beta92's body unchanged)
```java
{S_resolver}```

### 3.6 P2 leg 1 — the want's two doors (Tab.java): a Copy-of-main open arms it, a Fresh open withdraws it, one-shot
```java
{S_wantdoors}```
The call sites (BrowserActivity.openContainerTab):
```java
{S_arm}```
```java
{S_withdraw}```

### 3.7 P2 leg 1 + leg 3 — createContainerWeb (Tab.java): register → clone → the row delete → BoltWeb → the sweep
```java
{S_create}```

### 3.8 P2 leg 1 — the clone (Tab.java): the fresh-dir rule, the read-locked snapshot, the never-overwrite gate
```java
{S_clone}```

### 3.9 P2 leg 3 — the recovery clear (Tab.java): googleRecoveryDb / deleteGoogleRows / googleRecoverySweep / the sweep / the exact-row read
```java
{S_recovery}```

### 3.10 The Robolectric probes on REAL SQLite jars (ContainerCloneTest.java — two of sixteen)
```java
{S_clonetest}```
```java
{S_dbclear_test}```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b93/)

- THE PRISTINE RED: scripts/instant_load_probe_beta93.py on a pristine
  a1575978 worktree → exit 1, 12 FAILs (red_probe_beta93_pristine_a1575978.txt);
  the Robolectric RED there: SettingsSearchPoolRedTest (the first bind
  THROWS IllegalArgumentException on beta92) + the Google-skip probe on the
  beta92 loop (the Google lines ARE emitted) — red_robo_pristine.txt;
  the clone/recovery probes against the pristine Tab.java do not even
  compile (the methods are new) — red_robo_passB.txt.
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..192] ALL
  GREEN — ladder_192.txt), the Robolectric suite 134 tests / 0 failures /
  0 errors / 3 skipped (robo_134.txt — the 113 baseline + 21 behaviour
  probes: +2 P1, +18 clone/recovery, +1 Google-skip).
- THE BUILD: APK {local_bytes} B (HEADROOM
  {local_headroom} B against the 3,000,000 B target; the hard cap
  6,000,000 B). The CI-built asset is the same byte count; its sha256
  differs from the local build only by the signing timestamps. The
  signer cert pinned BEFORE signing:
  BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head {head}; CI run {green_run}; GATE SLICE 1..{gate_slice};
  ROBOLECTRIC TALLY {robo_tally}; SOURCE release {source_id} ({source_url})
  then RELEASES {releases_id} ({releases_url}), prerelease=true BOTH; the
  asset Bolt-v1.4.37-beta93.apk sha256 {asset_sha}; /latest stays v1.4.36
  (vc150) on both repos; main UNMOVED.

## (5) THE GATES

- test_v1514 (the 186th rung): A the version; B P1 (B1-B6); C leg 1
  (C1-C9); D leg 2 (D1-D7); E leg 3 (E1-E8); F the probes + the round's
  probe (F1-F3); G the invariants + the fence's head (G1-G7).
- instant_load_probe_beta93: RED on the pristine beta92 tree (12 FAILs),
  GREEN on this tree.
- repin_gates_1514: 239/1.4.37-beta92 → 240/1.4.37-beta93 in 162 files
  (idempotent: 0 on the second run); dated re-points: the F-run family
  onto the beta93 probe (13 rungs), test_v1460's exists-gate literal onto
  the beta93 block, the 240s band join in test_v1390, the Robolectric
  baseline label 113/0/0/3 → 132/0/0/3 on both CI copies.

## (6) WHERE THE HANDS DISAGREE WITH THE BRIEF (with evidence)

- (6.1) THE RECOVERY CLEAR'S MECHANISM (P2 leg 3). The brief: "clear
  Google auth cookies in containers … pref marker". Riding the
  CookieManager, that could never work for the family that matters:
  Google's auth cookies (SID/HSID/SSID/__Secure-1PSID/3PSID/…) are
  HttpOnly, and Chromium REFUSES an app setCookie over an HttpOnly
  cookie — upstream cookie_monster.cc, MaybeDeleteEquivalentCookieAndUpdateStatus:
  `if (skip_httponly && cur_existing_cookie->IsHttpOnly()) …
  EXCLUDE_OVERWRITE_HTTP_ONLY` (CookieMonster::SetCanonicalCookie logs
  "not clobbering httponly cookie"). An expire-line sweep removes only
  non-HttpOnly cookies. THE BETTER WAY: the clear is a ROW DELETE
  (deleteGoogleRows) on the container's own Cookies DB, run BEFORE its
  WebView constructs (the jar is not loaded yet); the CookieManager
  sweep stays as the non-HttpOnly belt. Honest limit: a Chromium context
  that already holds that container's jar in MEMORY keeps its HttpOnly
  cookies until the process restarts (the rows on disk are gone; the next
  load is clean). Also: the Robolectric cookie shadow does NOT delete on
  an expire line at all (a scratch probe: `C read=__Secure-1PSID=` — it
  stores the expired cookie and returns it), so the sweep is proven by
  the lines it EMITS (a recorder manager), never by a shadow deletion.
- (6.2) THE CLONE'S WANT GATE. The brief's clone ran on every
  Copy-of-main open; a FRESH open never clones, but beta92's Fresh branch
  clears the jar asynchronously and the cleared jar's file appears
  LATE — an ungated clone could land main's cookies in a Fresh
  container. The clone is armed by the copy branch alone
  (allowDbClone), withdrawn by the Fresh branch, and one-shot
  (test: theWantIsOneShot_andAFreshOpenNeverClones).
- (6.3) THE FRESH-DIR RULE. The brief: "resolve the real Profile <N> dir
  from pref_store". The registry CANNOT resolve a brand-new profile
  synchronously: Chromium's ImportantFileWriter commits pref_store ~1 s
  late (kDefaultCommitInterval = 1 s on Android). The clone therefore
  takes the registry for an existing profile, else exactly ONE fresh
  unregistered "Profile <n>" dir numbered counter+1 — never a wait, a
  sleep, or a guess; ambiguous (two fresh dirs), stale (an old
  unregistered dir), or number-mismatched → unresolved, no clone.
- (6.4) THE NEVER-OVERWRITE GATE is a block (it tags how=exists), so
  test_v1460's literal `"dest.exists()) continue;"` no longer matched —
  a DATED re-point in repin_gates_1514 (the law unchanged: a live
  Chromium DB is never overwritten).
- (6.5) -shm IS NOT COPIED: SQLite rebuilds the wal-index from the -wal
  file; a cloned -shm is at best useless and at worst a corrupt index.
- (6.6) "drops HttpOnly" (the beta92 handback's phrase) means the
  ATTRIBUTE is lost (the public getCookie returns HttpOnly cookies too,
  so the copies exist but are no longer HttpOnly) — which is why the
  lossy loop must not carry Google at all.
- (6.7) THE GOOGLE ROW PATTERN also matches registrable hosts whose FIRST
  label is google (e.g. a hypothetical google.<other-tld-2>.com) — a
  one-time deletion of those rows inside a CONTAINER jar only; recorded
  as the known edge of not shipping a public-suffix list.
- (6.8) The brief placed the clear AFTER the profile is live; phase A
  (the row delete) must run BEFORE the WebView constructs, or the jar
  is already loaded — the brief's createContainerWeb placement for the
  clone was right, the clear's was not.
- (6.9) THE LOOP REVIEW'S TWO CATCHES in zai's own first cut (fixed
  before the tag, each with a test): the sweep fell back to the DEFAULT
  profile's CookieManager when the container's own was unavailable — it
  could have expired Google cookies in the user's MAIN jar (now: no
  profile manager → no sweep; the row delete did the work); and the
  Google skip keyed on Fx.baseDomain alone, which keeps a two-part suffix
  only when its list knows it (google.com.bd is listed, google.com.pe is
  not → "com.pe"), so such ccTLD hosts could still ride the lossy copy —
  a host-level predicate (isGoogleAuthHost) rides the skip now, and the
  deleted rows' hosts ride the sweep.

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: the settings search (no crash, rows rebind);
  Copy-of-main → Google sign-in completes and STICKS across a restart;
  a Fresh container starts signed-out; other sites carry over; the
  DevLog lines of §(4)'s diagnostics (counts and reason words only).
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The two standing owner decisions (the .so ABI set; the git-history
  purge at c8cf8a0) + the store-password question (the LEGACY password
  opens the store; the rotated offline value fails keytool — the offline
  backup file should be re-issued to whichever value the owner means).
- MAINTAINER size: 59,699 B with the published paragraph — under the
  60,000 B law with the beta91 + beta92 + beta93 records all LIVE (no
  archive move this round; 301 B of headroom, so the next round's first
  records edit moves beta91).
"""

out = HANDBACK
for k, v in list(S.items()) + list(TRAIL.items()):
    out = out.replace("{" + k + "}", v)

# ---- THE SELF-CHECK ----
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
if re.search(r"\{[a-z_]+\}", out):
    sys.exit("HANDBACK: an unknown {token} survived")
fences = [l for l in out.split("\n") if l.startswith("```")]
if len(fences) % 2:
    sys.exit("HANDBACK: unbalanced code fences (%d)" % len(fences))
for l in fences:
    if l not in ("```java", "```kotlin", "```xml", "```"):
        sys.exit("HANDBACK: malformed fence line: %r" % l)
_pending = [k for k, v in TRAIL.items() if "PENDING" in v]
if _pending and "--allow-pending" not in sys.argv:
    sys.exit("HANDBACK: PENDING trail values %s (pass --allow-pending only "
             "for the pre-tag build)" % _pending)
open(os.path.join(ROOT, "HANDBACK.md"), "w", encoding="utf8").write(out)
print("HANDBACK.md written (%d bytes, %d slices, %d fences — all placeholders filled)"
      % (len(out.encode("utf8")), len(S), len(fences)))
