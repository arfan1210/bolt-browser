#!/usr/bin/env python3
"""build_handback_beta96.py — anchor-slices the beta96 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md with the slices embedded verbatim.

The same law as the beta95 builder: every anchor must resolve, every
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
    "source_id": "502233665",
    "source_url": "https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta96",
    "releases_id": "502233732",
    "releases_url": "https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta96",
    "asset_sha": "2f6151a3bffc8196a2762cdb317bcf4dfeeba06800af2197372a7f9ab4d220a4",
    "asset_md5": "c00a7a04c7d00f146183c7ad6f413db2",
    "green_run": "52501745246",
    "gate_slice": "195",
    "robo_tally": "125/0/0/3",
    "head": "2431996e",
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
    return checked(src[a:b], label, max_bytes)


def slice_to_text(src, start, end, label, max_bytes=7000):
    """…through the END of the line that carries [end]."""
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
TJ = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
CD = rd("app/src/main/java/com/bolt/browser/core/CookieDb.java")
CDT = rd("app/src/test/java/com/bolt/browser/core/CookieDbTest.java")
SHA = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
IDS = rd("app/src/main/res/values/ids.xml")
SIM = rd("scripts/SimMerge.java")

S = {}
# ---- the standing beta93 search-crash fix (UNTOUCHED this round; it rides
# every handback from here on)
S["S_ids"] = slice_to_text(IDS, "    <!-- v1.4.37-beta93 (P1) — the settings-search pooled row",
                           "</resources>", "S_ids")
S["S_bind"] = slice_to_text(SHA, "    private void bindResultRow(int slot, Entry e) {",
                           "row.setVisibility(android.view.View.VISIBLE);\n    }", "S_bind")
# ---- the STANDING beta92 laws the FALLBACK still rides (the jar probe's
# resolver + the copy loop's __Host- / __Secure- legs; UNTOUCHED this round)
S["S_resolver"] = slice_to_text(BA, "    public static String containerProfileDirFromRegistry(",
                                'Pattern.compile("Profile [0-9]{1,9}");', "S_resolver")
S["S_loop"] = slice_between(BA, "    protected int copyCookiesToJar(android.webkit.CookieManager dst,",
                           "                    String cookies = src.getCookie(targetUrl);", "S_loop")
# ---- P1 the merge-copy engine (core/CookieDb)
S["S_doc"] = slice_to_text(CD, "/** v1.4.37-beta96 (P1) — THE MERGE-COPY.",
                           "public final class CookieDb {", "S_doc")
S["S_locate"] = slice_to_text(CD, "    /** main's Cookies DB: Default/Cookies first,",
                              "        return fallback != null ? fallback : suffixed;\n        } catch (Throwable ignored) {}\n        return null;\n    }", "S_locate")
S["S_read"] = slice_between(CD, "    /** (1) copy the DB + -wal + -shm to a private temp dir, then read every",
                            "    // ---- (3) the Set-Cookie line from the columns", "S_read")
S["S_line"] = slice_between(CD, "    /** an RFC 1123 HTTP-date",
                            "    // ---- the whole copy into a container manager", "S_line")
S["S_values"] = slice_between(CD, "    /** (B) the VALUES: one getCookie read per distinct (host, path) of the",
                              "    /** the copy + the write; returns the counts", "S_values")
S["S_copy"] = slice_between(CD, "    /** asked every 32 rows: true once the container's first navigation",
                            "\n}\n", "S_copy", 9000)
# ---- P1 wiring (BrowserActivity) + the standing readback + createContainerWeb
S["S_wiring"] = slice_to_text(BA, "                // v1.4.37-beta96 (P1) — THE MERGE-COPY is the PRIMARY carryover:",
                              'final boolean held = navDone || midFlow[0];', "S_wiring")
S["S_readback"] = slice_to_text(BA, "    /** v1.4.37-beta94 (P3) — THE READBACK DIAG",
                                "    /** cookie NAMES per line", "S_readback")
S["S_create"] = slice_between(TJ, "    public static WebView createContainerWeb(Context c, int n, boolean night) {",
                              "            MutableContextWrapper wctx =", "S_create")
# ---- the probes (CookieDbTest + the transcribed SimMerge)
S["S_t_meta"] = slice_between(CDT, "    @Test\n    public void theMetaVersion_readsChromiumsOwnKeyColumn()",
                              "    @Test\n    public void theLine_carriesHttpOnlyDomainSameSiteSecure_fromTheColumns()",
                              "S_t_meta")
S["S_t_merge"] = slice_between(CDT, "    @Test\n    public void aRealJar_mergesMainValuesWithDbAttributes()",
                               "    @Test\n    public void aRefusedWrite_countsAsFail", "S_t_merge")
S["S_sim"] = slice_to_text(SIM, '        System.out.println("B. THE LINE from the attribute columns',
                           '                "SameSite=None never rides without Secure");', "S_sim")


HANDBACK = r"""# HANDBACK — v1.4.37-beta96 (Round 4 HOTFIX 5: THE MERGE-COPY)

versionCode 243 / "1.4.37-beta96" on wip/v1437 (main UNMOVED). Base = the
beta95 head 8e8e56a0. Written by zai (the HANDS) for Qwen (the BRAINS):
this file is COMMITTED, not chatted. §3 carries anchor-sliced code from
the LIVE files (no hand-typed code, no placeholder); §4 is the evidence;
§6 is where the hands disagree with the brief, with evidence.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE MERGE-COPY (core/CookieDb.copyInto) — attributes from main's Cookies DB (plaintext columns), values from main's own CookieManager.getCookie, re-set into the container's manager as real Set-Cookie lines | DONE + probes; the device RED→GREEN is the owner's run | CookieDbTest 8/8 on a REAL SQLite jar with Chromium's own meta schema (meta key column; 5 set / 1 miss / 1 CHIPS / 1 expired / 1 plaintext; a refused write = fail; no DB = not carried; the mid-flow ban; the plain root wins) + SimMerge (compiled + run by the rung: the brief's HttpOnly + Domain=.google.com + SameSite=None + Secure row, value from a stubbed getCookie) |
| P1 the AES decrypt path DELETED | DONE | `theAesDecryptPath_isDeleted` (a reflection pin: no decryptValue / decryptWith / V10_KEY / EMPTY_KEY / CIPHER, no javax.crypto import) + test_v1517 B15 |
| P1 metaVersion reads Chromium's key column | DONE | `theMetaVersion_readsChromiumsOwnKeyColumn` (a table that ALSO carries a `name` column, as the beta95 fixture wrongly did — and still reads 0 for it, the live dbver=0 explained) |
| P2 no other behaviour change (fresh clean; seed-once skip; lossy fallback legs) | KEPT | the seed line byte-exact (test_v1517 C5); the fallback runs when the merge is not carried (C3); an abort writes nothing (C4) |
| FINAL GATE test_v1517 | GREEN, wired after test_v1516 | sections A-F |

## (2) THE FIELD-RECONCILIATION (the beta95 review → this round)

| Reported (the owner's beta95 log) | Verdict | The evidence that decides it |
| --- | --- | --- |
| `container decrypt rows=2315 set=0 fail=1775 … dbver=0` → "via=lossy", Google + chess.com mangled | FIXED by design + probes; the device RED→GREEN is the owner's run | Two independent corpses: (a) the AES decrypt opened NO row on the device (fail=1775, the peanuts/v10 recipe does not open this WebView build's blobs — NOT investigated further, the path is deleted); (b) `metaVersion()` read the column "name" (Chromium's key column is "key" — sql/meta_table.cc), so dbver read 0. Now no decrypt exists; values come from Chromium's own getCookie. `aRealJar_mergesMainValuesWithDbAttributes`. |
| the cookie count is a fraction of the jar | ADDRESSED | every live row with a value is written; `container merge rows=N set=M miss=K` names the real split on the device. |
| Fresh stays clean / a container's own session kept | KEPT | the seed gate untouched (byte-exact). |
| the beta93 search fix, the seed-once machine, the retry, the await, the mid-flow ban | CONFIRMED; UNTOUCHED | test_v1517 C5 (the seed line byte-exact), D2/D3. |

## (3) THE CODE (anchor-sliced from the live files)

### 3.0 STANDING — the beta93 settings-search crash fix (UNTOUCHED this round)
```xml
{S_ids}```
```java
{S_bind}```

### 3.0b STANDING — the beta92 laws the lossy FALLBACK still rides (BrowserActivity.java)
```java
{S_resolver}```
```java
{S_loop}```

### 3.1 P1 — the class law (CookieDb.java)
```java
{S_doc}```

### 3.2 P1 — locate main's DB (the PLAIN app_webview root wins over a suffixed sibling)
```java
{S_locate}```

### 3.3 P1 — the temp copy (+ -wal + -shm), the row read, and metaVersion on Chromium's own key column
```java
{S_read}```

### 3.4 P1 — the Set-Cookie line from the columns (Path / Domain / Secure / HttpOnly / SameSite / Expires)
```java
{S_line}```

### 3.5 P1 — the VALUES: readValues (one https getCookie per distinct live host+path, main's own manager)
```java
{S_values}```

### 3.6 P1 — the merge + the copy into the container's manager (live rows first, miss/plain split, the callback writes, the one bounded latch, the mid-flow ban)
```java
{S_copy}```

### 3.7 P1 wiring — the open-time clone: the merge-copy first, the lossy copy when the merge is not carried (BrowserActivity.java)
```java
{S_wiring}```

### 3.8 STANDING — the readback diag (BrowserActivity.java; via=<merge|lossy|retry> rides the seed's lane)
```java
{S_readback}```

### 3.9 STANDING — createContainerWeb (Tab.java): the profile registers BEFORE the WebView; no clone call
```java
{S_create}```

### 3.10 The probes — metaVersion on the key column; the real jar merge; the transcribed Sim
```java
{S_t_meta}```
```java
{S_t_merge}```
```java
{S_sim}```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b96/)

- THE PRISTINE RED: scripts/instant_load_probe_beta96.py on a pristine
  8e8e56a0 worktree → exit 1 (red_probe_beta96_pristine_8e8e56a0.txt);
  the Robolectric RED there: the beta96 CookieDbTest does not compile
  against the beta95 tree (the fixture's meta schema, readValues, the
  merge probes are new) — red_robo_pristine.txt.
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..{gate_slice}]
  ALL GREEN — ladder_final.txt), the Robolectric suite {robo_tally}
  (robo_tally.txt — the beta95 127 − 2: CookieDbTest 10 → 8 after the
  decrypt probes retired).
- THE BUILD: APK {local_bytes} B (HEADROOM
  {local_headroom} B against the 3,000,000 B target; the hard cap
  6,000,000 B). The CI-built asset is the same byte count; its sha256
  differs from the local build only by the signing timestamps. The
  signer cert pinned BEFORE signing:
  BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head {head}; CI run {green_run}; SOURCE release {source_id}
  ({source_url}) then RELEASES {releases_id} ({releases_url}),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta96.apk sha256
  {asset_sha} (md5 {asset_md5}); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1517 (the 189th rung): A the version; B P1 (B1-B15 — the key
  column, the attribute columns, the temp copy, readValues' https reads
  + putIfAbsent dup count, the 4-arg copyInto on main's manager, the
  live-rows-first filter, miss/plain, the line's attributes, the callback
  + latch, carried/abort, the AES symbols RETIRED, no logging in the
  class); C the wiring (the merge line, verdict=merge, the abort path,
  the seed line byte-exact, the readback lane); D the fence + the beta95
  retirements; E the probes (SimMerge compiled + run; the probe green);
  F the invariants.
- instant_load_probe_beta96: RED on the pristine beta95 tree, GREEN here.
- repin_gates_1517: 242/1.4.37-beta95 → 243/1.4.37-beta96 (idempotent: 0
  on the second run — a dated comment reads the same with one "#" or a
  second left by an earlier sweep); dated re-points: test_v1516's
  decrypt-law section B RETIRED to absence pins, its C/E/F pins and
  test_v1515's D3/E1/F2 + test_v1514's F1 moved onto the merge probes;
  the probe family onto the beta96 probe.
- MAINTAINER.md: the beta93 record MOVED to MAINTAINER-ARCHIVE.md first
  (the brief's order); the beta96 record rides live.

## (6) WHERE THE HANDS DISAGREE WITH THE BRIEF (with evidence)

- (6.1) THE OWNER'S EXISTING CONTAINER IS NOT REPAIRED BY BETA96. Same as
  beta95 (§6.1 there): the seed-once jar-on-disk skip is kept on purpose,
  and the owner's existing container has a jar on disk — its next
  Copy-of-main open reads "container seed skip=jar-on-disk". The merge
  reaches a NEW Copy-of-main container. The acceptance test must run on a
  NEW container, not the existing one.
- (6.2) THE READS ARE PER (host, path), NOT PER HOST. The brief says
  "per-host value map". Chromium's getCookie(url) answers the cookies that
  match that URL's path; a deep-path cookie (.example.org /account) is
  absent from the answer for https://example.org/. readValues issues one
  read per distinct live (host, path) and keys by host|name — a test
  (the deep-path row) carries it. Cost: one IPC per distinct (host, path)
  of the LIVE rows only (dead rows never cost a read — the filter runs
  first; an earlier cut read for all 2,315 rows, caught in review).
- (6.3) A NAME SEEN TWICE KEEPS THE FIRST AND COUNTS dup=N. A host-only
  and a domain cookie can share a name on one host; getCookie's answer
  does not say which row it belongs to. putIfAbsent keeps the first;
  dup=N names it on the device. Never a guess written twice.
- (6.4) THE FALLBACK IS WIDER THAN THE BRIEF. The brief: "FALLBACK: lossy
  copy only if the DB is unreadable". The code runs the lossy copy
  whenever the merge is NOT carried — the DB absent/unreadable OR set=0
  (test_v1517 C3). Reason: a merge that reads the DB and lands nothing
  (every write refused, or main's manager answering nothing) must not
  leave the container empty when the lossy copy could still carry
  something; the lossy copy never overwrites an HttpOnly cookie (Chromium
  refuses), so it cannot mangle what the merge landed — and it runs only
  when the merge landed NOTHING. An ABORTED copy writes nothing at all
  (C4, the mid-flow ban). The merge line's `set=0 miss=N unread=N why=ok`
  is still the corpse to read if the fallback fires.
- (6.5) PLAINTEXT ROWS. A row whose value column is non-empty (the
  pre-encryption era) is written with that value (plain=N) when main's
  manager does not answer it. The brief is silent on them; deleting a
  readable value would be a loss, so they ride — counted.
- (6.6) WHY THE PEANUTS RECIPE FAILED IS NOT INVESTIGATED. The brief says
  "DO NOT decrypt anymore"; zai deleted the path without spending the
  round on the key's provenance (a hardware-bound or a build-specific key
  is the open hypothesis). The question is recorded, not answered.
- (6.7) THE FIXTURE LESSON (this round's own catch). The beta95 test
  fixture created `meta` with a `name` column BECAUSE the code read one —
  a test that mirrors the bug hides the bug. The beta96 fixture carries
  Chromium's literal schema (pinned by test_v1517 E) and a test feeds the
  wrong column to prove it reads 0.
- (6.8) THE BRIEF's PROBE ROW. "is_httponly=1 + host_key=.google.com +
  samesite=0 → … SameSite=None; Secure": SameSite=None rides ONLY with
  Secure (Chromium's own law); the test row is secure=1, so the line is
  as the brief wrote it; an insecure samesite=0 row gets no SameSite
  attribute (SimMerge pins both).

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: a NEW Copy-of-main container — the DevLog's
  `container merge rows=<N> set=<M> miss=<K> … dbver=<24|…> why=ok`,
  `verdict=merge`, and the readback line with google/accounts/chess
  counts > 0 via=merge; Google AND chess.com signed in with no
  re-sign-in, still signed in after a restart; a Fresh container clean.
  The corpse to send back if not: the merge line (set/miss/unread/dup/
  why) — it names which side answered nothing.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The two standing owner decisions (the .so ABI set; the git-history
  purge at c8cf8a0) + the store-password question (the LEGACY password
  opens the store; the rotated offline value fails keytool — the offline
  backup file should be re-issued to whichever value the owner means).
- MAINTAINER size: the live file carries beta94 + beta95 + beta96 under
  the 60,000 B law (49,987 B at the record); the next round's first
  records edit moves beta94.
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
# the unknown-token check runs on the TEMPLATE, never on the built output:
# a code slice legitimately carries `{false}` (an array initializer) — the
# first form tripped on exactly that
_unknown = sorted(set(t for t in re.findall(r"\{([a-z_]+)\}", HANDBACK)
                     if t not in S and t not in TRAIL))
if _unknown:
    sys.exit("HANDBACK: unknown {token} in the template: %s" % _unknown)
fences = [l for l in out.split("\n") if l.startswith("```")]
if len(fences) % 2:
    sys.exit("HANDBACK: unbalanced code fences (%d)" % len(fences))
for l in fences:
    if l in ("```java", "```kotlin", "```xml", "```"): continue
    if l != "```":
        sys.exit("HANDBACK: malformed fence line: %r" % l)
_pending = [k for k, v in TRAIL.items() if "PENDING" in v]
if _pending and "--allow-pending" not in sys.argv:
    sys.exit("HANDBACK: PENDING trail values %s (pass --allow-pending only "
             "for the pre-tag build)" % _pending)
open(os.path.join(ROOT, "HANDBACK.md"), "w", encoding="utf8").write(out)
print("HANDBACK.md written (%d bytes, %d slices, %d fences — all placeholders filled)"
      % (len(out.encode("utf8")), len(S), len(fences)))
