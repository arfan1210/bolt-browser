#!/usr/bin/env python3
"""build_handback_beta97.py — anchor-slices the beta97 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md with the slices embedded verbatim.

The same law as the beta96 builder: every anchor must resolve, every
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
    "source_id": "502331294",
    "source_url": "https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta97",
    "releases_id": "502331531",
    "releases_url": "https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta97",
    "asset_sha": "6a934cd6c8d173dbb78dc0a3094559d5c2deee9fabd73880c94ee5d4b9ec3650",
    "asset_md5": "2588a8374da62045a559f22a030fa79a",
    "green_run": "52517035577",
    "gate_slice": "196",
    "robo_tally": "127/0/0/3",
    "head": "607adeb2",
    "local_bytes": "2,892,559",
    "local_headroom": "107,441",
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
SIM = rd("scripts/SimMerge97.java")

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
# ---- P1 the sync merge-write engine (core/CookieDb)
S["S_doc"] = slice_to_text(CD, "/** v1.4.37-beta97 (P1) — THE SYNC MERGE-WRITE.",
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
# ---- the probes (CookieDbTest's real-jar merge + the beta97 form/refusal
# probes + the transcribed Sim's chromium law + its A/B legs)
S["S_t_meta"] = slice_between(CDT, "    @Test\n    public void theMetaVersion_readsChromiumsOwnKeyColumn()",
                              "    @Test\n    public void theLine_carriesHttpOnlyDomainSameSiteSecure_fromTheColumns()",
                              "S_t_meta")
S["S_t_merge"] = slice_between(CDT, "    @Test\n    public void aRealJar_mergesMainValuesWithDbAttributes()",
                               "    @Test\n    public void theWritesGoThroughTheSyncForm", "S_t_merge")
S["S_t_forms"] = slice_between(CDT, "    @Test\n    public void theWritesGoThroughTheSyncForm_theCallbackFormIsGone()",
                               "    @Test\n    public void aRefusedWrite_countsAsFail", "S_t_forms")
S["S_sim_law"] = slice_between(SIM, "    // ---- Chromium's law, transcribed (AwCookieManager) ---------------",
                              "    // ---- the merge, transcribed from CookieDb -------------------------",
                              "S_sim_law")
S["S_sim_legs"] = slice_between(SIM, "                System.out.println(\"A. THE BETA96 CORPSE — the callback form on a Looper-less thread\");",
                                "System.out.println(fails == 0 ? \"ALL GREEN — SimMerge97\"",
                                "S_sim_legs")


HANDBACK = r"""# HANDBACK — v1.4.37-beta97 (Round 4 HOTFIX 6: THE SYNC MERGE-WRITE)

versionCode 244 / "1.4.37-beta97" on wip/v1437 (main UNMOVED). Base = the
beta96 head 2431996e. Written by zai (the HANDS) for Qwen (the BRAINS):
this file is COMMITTED, not chatted. §3 carries anchor-sliced code from
the LIVE files (no hand-typed code, no placeholder); §4 is the evidence;
§6 is the think-first analysis (the candidates) + where the hands disagree
with the brief, with evidence.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE SYNC MERGE-WRITE (core/CookieDb.copyInto): the writes ride the SYNC form dst.setCookie(url, line); the callback form + the CountDownLatch/okCount machinery are DELETED; the set-count is a READ-BACK through dst's own getCookie | DONE + probes; the device RED→GREEN is the owner's run | CookieDbTest 10/10 on a REAL SQLite jar (5 set READ-BACK-VERIFIED / 1 miss / 1 CHIPS / 1 expired / 1 plaintext; the sync-form pin: 5 sync writes, 0 callback calls; a refused write = fail; a silently-refused row = fail via the read-back; no DB = not carried; the mid-flow ban; the plain root wins) + SimMerge97 compiled + run by the rung (the beta96 corpse reproduced off-Looper: set=0 fail=4; the Looper-armed CONTROL lands 4; the sync form lands 4 off-Looper; the refused row counted) |
| P1 everything else stays (the values from main's getCookie; the DB attributes; setCookieLine; the CHIPS/expired/dup filters; the mid-flow Abort; the seed DONE resolution; the lossy fallback when the merge is not carried) | KEPT | test_v1518 B5-B11/C1-C7 (byte-exact pins from beta96); the seed line byte-exact (C5) |
| P2 the diag: the merge line's shape + the readback lane | KEPT, set now READ-BACK-VERIFIED | `container merge rows=N set=M miss=K … dbver=V` (C2); `container jar readback google=N accounts=N chess=N via=merge` (C6) |
| FINAL GATE test_v1518 | GREEN, wired after test_v1517 | sections A-F |

## (2) THE FIELD-RECONCILIATION (the beta96 review → this round)

| Reported (the owner's beta96 log) | Verdict | The evidence that decides it |
| --- | --- | --- |
| `container merge rows=2326 set=0 miss=0 unread=0 fail=1785 dbver=24 why=ok` — every read answered, every write failed; the lossy fallback ran again (via=lossy) | CONFIRMED + FIXED; the device RED→GREEN is the owner's run | The diagnosis held on every leg (§6.2): the bare clone thread has no Looper (live code); AwCookieManager's CookieCallback constructor guards `if (Looper.myLooper() == null) throw new IllegalStateException(...)` and setCookie rethrows "SetCookie must be called on a thread with a running Looper." (chromium source, quoted verbatim this round); the same log's miss=0/unread=0 (sync reads) + the fallback's 445 sync writes prove the thread itself is fine — the FORM was the only difference. SimMerge97 reproduces the corpse (A) and its Looper-armed control (B) names the Looper as the distinguishing variable. |
| Google AND chess.com not carried by the merge | FIXED by design + probes | the writes ride the sync form (CookieDbTest: 5 sync writes, 0 callback calls); the read-back counts what actually landed. |
| Fresh stays clean / a container's own session kept | KEPT | the seed gate untouched (byte-exact); an abort writes nothing. |
| the beta93 search fix, the seed-once machine, the retry, the await, the mid-flow ban | CONFIRMED; UNTOUCHED | test_v1518 C5/D2/D3. |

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

### 3.2 STANDING — locate main's DB (the PLAIN app_webview root wins over a suffixed sibling)
```java
{S_locate}```

### 3.3 STANDING — the temp copy (+ -wal + -shm), the row read, and metaVersion on Chromium's own key column
```java
{S_read}```

### 3.4 STANDING — the Set-Cookie line from the columns (Path / Domain / Secure / HttpOnly / SameSite / Expires)
```java
{S_line}```

### 3.5 STANDING — the VALUES: readValues (one https getCookie per distinct live host+path, main's own manager)
```java
{S_values}```

### 3.6 P1 — THE SYNC MERGE-WRITE + THE READ-BACK (CookieDb.copyInto; the filter loop, the sync writes, the read-back count)
```java
{S_copy}```

### 3.7 STANDING — the open-time wiring: the merge-copy first, the lossy copy when the merge is not carried (BrowserActivity.java)
```java
{S_wiring}```

### 3.8 STANDING — the readback diag (BrowserActivity.java; via=<merge|lossy|retry> rides the seed's lane)
```java
{S_readback}```

### 3.9 STANDING — createContainerWeb (Tab.java): the profile registers BEFORE the WebView; no clone call
```java
{S_create}```

### 3.10 The probes — metaVersion on the key column; the real-jar merge; the beta97 form + refusal probes
```java
{S_t_meta}```
```java
{S_t_merge}```
```java
{S_t_forms}```

### 3.11 The transcribed Sim — Chromium's CookieCallback law + the A/B/C/D legs (SimMerge97.java)
```java
{S_sim_law}```
```java
{S_sim_legs}```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b97/)

- THE DIAGNOSIS'S OWN SOURCE: Chromium's AwCookieManager.java fetched
  verbatim this round — `setCookie(String url, String value)` is
  "Synchronous version of setCookie" (setCookieSync; no CookieCallback);
  `setCookie(url, value, callback)` wraps a CookieCallback whose
  constructor throws `IllegalStateException("new CookieCallback should
  be called on a thread with a running Looper.")` when
  `Looper.myLooper() == null`, rethrown by setCookie as "SetCookie must
  be called on a thread with a running Looper."
- THE PRISTINE RED: scripts/instant_load_probe_beta97.py on a pristine
  2431996e worktree → exit 1, 8 failures naming exactly the beta97 law
  (red_probe_beta97_pristine_2431996e.txt).
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..{gate_slice}]
  ALL GREEN — ladder_final.txt), the Robolectric suite {robo_tally}
  (robo_tally.txt — beta96's 125 + 2: CookieDbTest re-cut 8 -> 10, the
  sync-form probe + the refused-row read-back probe).
- THE BUILD: APK {local_bytes} B (HEADROOM {local_headroom} B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing:
  BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head {head}; CI run {green_run}; SOURCE release {source_id}
  ({source_url}) then RELEASES {releases_id} ({releases_url}),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta97.apk sha256
  {asset_sha} (md5 {asset_md5}); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1518 (the 190th rung): A the version; B P1 (B1-B15 — the class
  law, the beta96 merge laws that stay, the SYNC write form (B12a), the
  callback/latch RETIREMENT (B12b), the read-back verification + the
  refused-row accounting (B12c/d), carried/abort, the AES symbols
  RETIRED, no logging in the class); C the wiring (the merge line's
  shape, verdict=merge, the abort path, the seed line byte-exact, the
  readback lane); D the fence + the beta95 retirements; E the probes
  (the beta96 names + the beta97 form/refusal probes, the fixture's
  chromium schema, SimMerge97 compiled + run, the beta97 probe green);
  F the invariants.
- instant_load_probe_beta97: RED 8 on the pristine beta96 tree, GREEN
  here; every live rung's F-run invocation re-pointed onto it by
  repin_gates_1518.
- repin_gates_1518: 243/1.4.37-beta96 → 244/1.4.37-beta97 (165 files;
  idempotent 0 on the second run); dated re-points: test_v1517's B12
  (the callback form + latch) onto the SYNC law + absence pins; the
  probe family onto the beta97 probe; the Robolectric baseline label
  125/0/0/3 → 127/0/0/3 on both CI copies (byte-identical,
  test_v1505 pins that).
- MAINTAINER.md: the beta94 record MOVED to MAINTAINER-ARCHIVE.md first
  (the brief's order; the live file stood at 52,313 B); the beta97
  record rides live.

## (6) THE THINK-FIRST ANALYSIS + WHERE THE HANDS DIFFER (with evidence)

- (6.1) THE CANDIDATES (written before the fix, per the loop law):
  (1) CHOSEN — the SYNC write form + a full read-back verification:
  every live row written with dst.setCookie(url, line); after the
  writes + flush, one getCookie per distinct live (host, path) through
  dst itself; k.set counts only rows the jar answers back; fail counts
  a write that threw AND a written-but-refused row. PROS: the minimal
  diff (the write block only); the device-proven form (the fallback's
  445 sync writes on the very thread); no Looper anywhere; no latch
  (the sync form blocks until the write lands — one less hang
  surface); set is VERIFIED, not presumed — the diag line and the
  fallback decision (carried() = set>0) become read-true. CONS: one
  extra read pass per distinct (host, path) (the same cost class the
  value reads already pay — miss=0/unread=0 proved them fast); the
  sync form answers no per-write boolean (the read-back replaces it).
  (2) A HandlerThread for the callback form — REJECTED: a THIRD thread
  in the clone flow (read on one, write on another, the latch bridging
  them), one Handler per write (CookieCallback constructs one per
  call), the latch await still needed — more machinery than the corpse
  it replaces, for no gain the sync form does not already give.
  (3) Posting the writes to the UI thread (ui.post) — REJECTED: 1785
  blocking setCookieSync IPCs on the main thread is jank/ANR risk, and
  the mid-flow ordering races the page loads.
- (6.2) THE DIAGNOSIS CONFIRMED, NOT TAKEN ON FAITH. The brief asked
  for confirmation before the fix; all three legs held: (a) the live
  caller thread is a bare `new Thread("bolt-cookie-clone")` — no
  Looper.prepare() anywhere in the flow; (b) the chromium source
  (fetched this round, quoted in §4) shows the CookieCallback
  constructor guard + setCookie's rethrow — the exact
  IllegalStateException the brief predicted; (c) the owner's own log is
  the controlled experiment: on the SAME thread, sync reads answered
  every row (miss=0 unread=0) and the fallback's 445 sync writes
  landed, while all 1785 callback writes failed — the FORM is the only
  variable. No contradiction found; the fix proceeded.
- (6.3) THE BRIEF'S SUGGESTED PROBE, HONESTLY SCOPED. The brief
  suggested "a Robolectric probe that calls the callback form
  off-Looper and observes the throw". Under Robolectric the CookieManager
  is a SHADOW (an in-memory map) — the Looper guard lives in the
  WebView PROVIDER (chromium's AwCookieManager), which Robolectric
  does not load, so the throw cannot be observed there. The honest
  instruments: the verbatim chromium source (§4), the owner's field
  log (the controlled experiment), and SimMerge97's TRANSCRIBED guard
  (the law modeled in plain Java, run by the rung). The Robolectric
  suite pins what it CAN see: the form used (5 sync, 0 callback) and
  the read-back counting.
- (6.4) THE fail= SEMANTICS (a reading of the brief). The brief:
  "set k.set to the number actually landed; keep k.fail for write
  exceptions". A row the jar ACCEPTS but silently REFUSES (e.g. a
  __Host- name with a path the spec forbids) throws nothing and would
  be invisible — neither set nor fail — a silent loss. zai counted it
  fail (set + fail = live, beta96's own arithmetic; the read-back
  exists precisely to catch this row class; CookieDbTest's
  aJarRefusedRow pins it). The brief's goal (never a silent loss) is
  served; the letter differs.
- (6.5) THE OWNER'S EXISTING CONTAINER IS NOT REPAIRED BY BETA97 (the
  beta96 §6.1 law rides): the seed-once jar-on-disk skip stays — the
  acceptance test is a NEW Copy-of-main container.
- (6.6) THE SWEEP CORPSE (the loop review's catch): the first run of
  repin_gates_1518 wrote test_v1517's re-pointed B12 as a multi-line
  string literal (a Python SyntaxError) and a comma that made `and`
  an argument. The loop review caught both via py_compile over EVERY
  repinned file — now part of the sweep convention (the record rides
  MAINTAINER's beta97 entry).
- (6.7) THE DEAD IMPORT: beta97 removes CookieDb's unused
  `java.nio.charset.StandardCharsets` import (a decrypt-era leftover,
  unused since beta96 deleted the crypto). No behaviour change.
- (6.8) THE MID-LOOP ABORT RACE — pre-existing, NAMED not fixed. The
  Abort check runs every 32 rows INSIDE the filter loop; a nav-commit
  detected mid-loop still breaks to the write leg with the rows already
  filtered (the immediate-abort case writes nothing — the pinned test
  covers only that). A first navigation that commits during the filter's
  ms-scale window can therefore see a partial seed written after commit
  — the exact clobber the ban exists to stop, but bounded to <32 rows of
  drift between checks. beta95/beta96 shipped this shape; the brief's
  keep-everything-else law forbids re-shaping it on this hotfix — the
  brain weighs it next round (the clean fix: a single held-check after
  the filter loop, before the writes).

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: a NEW Copy-of-main container — the DevLog's
  `container merge rows=<N> set=<M> miss=<K> … dbver=<24|…> why=ok`
  with M > 0 (READ-BACK-VERIFIED), `verdict=merge`, and the readback
  line with google/accounts/chess counts > 0 via=merge; Google AND
  chess.com signed in with no re-sign-in, still signed in after a
  restart; a Fresh container clean. The corpse to send back if not:
  the merge line — set=0 with fail=live names a write-side refusal,
  miss>0 names main's manager answering nothing.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The two standing owner decisions (the .so ABI set; the git-history
  purge at c8cf8a0) + the store-password question (the LEGACY password
  opens the store; the rotated offline value fails keytool — the
  offline backup file should be re-issued to whichever value the owner
  means).
- MAINTAINER size: the live file carries beta95 + beta96 + beta97
  records under the 60,000 B law ({maint_bytes} B at this build); the
  next round's first records edit moves beta95.
"""

out = HANDBACK
for k, v in list(S.items()) + list(TRAIL.items()) + [("maint_bytes", "{:,}".format(len(rd("MAINTAINER.md").encode("utf8"))))]:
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
