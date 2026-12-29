#!/usr/bin/env python3
"""build_handback_beta95.py — anchor-slices the beta95 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md with the slices embedded verbatim.

The same law as the beta94 builder: every anchor must resolve, every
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
    "source_id": "501974616",
    "source_url": "https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta95",
    "releases_id": "501974672",
    "releases_url": "https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta95",
    "asset_sha": "d67e33fe9eba8e07caf9d827d53d7e413f0aeea52b0975362f7e8c30fc3ea688",
    "asset_md5": "6c6d3347aa16336100a57537d9ccca13",
    "green_run": "52464789397",
    "gate_slice": "194",
    "robo_tally": "127/0/0/3",
    "head": "e46194f0",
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
SIM = rd("scripts/SimDecrypt.java")

S = {}
# ---- the standing beta93 search-crash fix (UNTOUCHED this round; it rides
# every handback from here on)
S["S_ids"] = slice_to_text(IDS, "    <!-- v1.4.37-beta93 (P1) — the settings-search pooled row",
                           "</resources>", "S_ids")
S["S_bind"] = slice_to_text(SHA, "    private void bindResultRow(int slot, Entry e) {",
                           "row.setVisibility(android.view.View.VISIBLE);\n    }", "S_bind")
# ---- the STANDING beta92 laws the fallback still rides (the jar probe's
# resolver + the copy loop's __Host- / __Secure- legs; UNTOUCHED this round)
S["S_resolver"] = slice_to_text(BA, "    public static String containerProfileDirFromRegistry(",
                                'Pattern.compile("Profile [0-9]{1,9}");', "S_resolver")
S["S_loop"] = slice_between(BA, "    protected int copyCookiesToJar(android.webkit.CookieManager dst,",
                           "                    String cookies = src.getCookie(targetUrl);", "S_loop")
# ---- P1 the decrypt-copy engine
S["S_keys"] = slice_between(CD, "    // ---- upstream constants (each asserted by CookieDbTest) ------------",
                            "    /** one cookie row of Chromium's Cookies table", "S_keys")
S["S_locate"] = slice_to_text(CD, "    /** main's Cookies DB: Default/Cookies first,",
                              "        return fallback != null ? fallback : suffixed;\n        } catch (Throwable ignored) {}\n        return null;\n    }", "S_locate")
S["S_read"] = slice_between(CD, "    /** (1) copy the DB + -wal + -shm to a private temp dir, then read every",
                              "    static int metaVersion(SQLiteDatabase db) {", "S_read")
S["S_decrypt"] = slice_between(CD, "    /** the unpadded plaintext bytes; null when they do not decrypt */",
                               "    // ---- (3) the Set-Cookie line from the columns", "S_decrypt")
S["S_line"] = slice_between(CD, "    /** an RFC 1123 HTTP-date",
                            "    // ---- the whole copy into a container manager", "S_line")
S["S_copy"] = slice_between(CD, "    /** asked every 32 rows: true once the container's first navigation",
                            "\n}\n", "S_copy", 9000)
# ---- P1 wiring + P3 (BrowserActivity)
S["S_wiring"] = slice_to_text(BA, "                // v1.4.37-beta95 (P1) — THE FAITHFUL DECRYPT-COPY is the",
                              'final boolean held = navDone || midFlow[0];', "S_wiring")
S["S_readback"] = slice_to_text(BA, "    /** v1.4.37-beta94 (P3) — THE READBACK DIAG",
                                "    /** cookie NAMES per line", "S_readback")
S["S_create"] = slice_between(TJ, "    public static WebView createContainerWeb(Context c, int n, boolean night) {",
                              "            MutableContextWrapper wctx =", "S_create")
# ---- the probes
S["S_roundtrip"] = slice_to_text(CDT, "    @Test\n    public void theV10Blob_roundTrips_withTheHashPrefixVerifiedAndSkipped()",
                                 "        assertEquals(\"the empty-key fallback decrypts too\"", "S_roundtrip")
S["S_jartest"] = slice_to_text(CDT, "    @Test\n    public void aRealEncryptedJar_readsDecryptsAndCopies()",
                                "        assertTrue(d.carried());", "S_jartest")
S["S_sim"] = slice_to_text(SIM, "        System.out.println(\"B. THE ROUND TRIP",
                           "        need(decryptValue(notag, host, 24) == null, \"a missing v10 tag answers null\");", "S_sim")

HANDBACK = r"""# HANDBACK — v1.4.37-beta95 (Round 4 HOTFIX 4: THE FAITHFUL DECRYPT-COPY)

versionCode 242 / "1.4.37-beta95" on wip/v1437 (main UNMOVED). Base = the
beta94 head 01671bf5. Written by zai (the HANDS) for Qwen (the BRAIN):
this file is COMMITTED, not chatted. §3 carries anchor-sliced code from
the LIVE files (no hand-typed code, no placeholder); §4 is the evidence;
§6 is where the hands disagree with the brief, with evidence.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE FAITHFUL DECRYPT-COPY (core/CookieDb) | DONE + probes; the device RED→GREEN is the owner's run | CookieDbTest 10/10 on a REAL SQLite jar the test ENCRYPTS ITSELF with Chromium's constants (3 set / 1 wrong-key fail / 1 expired / 1 CHIPS; v24 + v23; the key derivation = upstream's literal bytes; the mid-flow ban; no DB → not carried) + SimDecrypt (compiled + run by the rung) |
| P2 THE FRAGILE PATHS RETIRED | DONE | `theFileLevelClone_isRetired` (a reflection pin) + the absence pins of test_v1460/v1514/v1515 (dated re-points) |
| P3 THE READBACK DIAG | DONE | `via=<decrypt|lossy>` on the readback line + `container decrypt rows= set= fail= … dbver=` |
| FINAL GATE test_v1516 | GREEN, wired after test_v1515 | sections A-F |
| The fence (seed-once / retry / await / mid-flow ban / the beta93 search fix) | UNTOUCHED | test_v1516 C5/E2/E3; the mid-flow ban now stops the decrypt-copy too |

## (2) THE FIELD-RECONCILIATION (the beta94 review → this round)

| Reported | Verdict | The evidence that decides it |
| --- | --- | --- |
| "container jar readback … via=lossy", no "container clone=db" line; Google + chess.com mangled | FIXED by design + probes; the device RED→GREEN is the owner's run | The dest-dir clone could not resolve on the device, so the lossy copy ran. The decrypt-copy needs no directory: `aRealEncryptedJar_readsDecryptsAndCopies`, `theKeyDerivation_matchesUpstreamsLiteralBytes`, SimDecrypt. |
| the cookie count is a fraction of the jar | ADDRESSED | the decrypt-copy carries every live row; `container decrypt rows=N` names the real count on the device. |
| Fresh stays clean / a container's own session kept | KEPT | the seed gate untouched (byte-exact). |
| the beta93 search fix, the seed-once machine, the retry, the await, the mid-flow ban | CONFIRMED; UNTOUCHED | test_v1516 E2/E3. |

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

### 3.1 P1 — the upstream constants + the key derivation (CookieDb.java)
```java
{S_keys}```

### 3.2 P1 — locate main's DB (reliable: Default/Cookies, then the root Cookies)
```java
{S_locate}```

### 3.3 P1 — the temp copy (+ -wal + -shm) and the row read
```java
{S_read}```

### 3.4 P1 — the decrypt: the v10 blob, the PKCS strip, the SHA256(host_key) prefix verified on the RAW bytes, the empty-key fallback
```java
{S_decrypt}```

### 3.5 P1 — the Set-Cookie line from the columns (Path / Domain / Secure / HttpOnly / SameSite / Expires)
```java
{S_line}```

### 3.6 P1 — the copy into the container's manager (the skips, the callback writes, the one bounded latch, the mid-flow ban)
```java
{S_copy}```

### 3.7 P1 wiring — the open-time clone: the decrypt-copy first, the lossy copy last (BrowserActivity.java)
```java
{S_wiring}```

### 3.8 P3 — the readback diag (BrowserActivity.java; via rides the seed's lane)
```java
{S_readback}```

### 3.9 P2 — createContainerWeb (Tab.java): the profile registers BEFORE the WebView; no clone call
```java
{S_create}```

### 3.10 The probes — the round trip, the real encrypted jar, the transcribed Sim
```java
{S_roundtrip}```
```java
{S_jartest}```
```java
{S_sim}```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b95/)

- THE PRISTINE RED: scripts/instant_load_probe_beta95.py on a pristine
  01671bf5 worktree → exit 1 (red_probe_beta95_pristine_01671bf5.txt);
  the Robolectric RED there: the beta95 CookieDbTest does not even compile
  against the beta94 tree (core/CookieDb does not exist) —
  red_robo_pristine.txt.
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..{gate_slice}]
  ALL GREEN — ladder_final.txt), the Robolectric suite {robo_tally}
  (robo_tally.txt — the beta94 131 − the retired ContainerCloneTest 14 +
  CookieDbTest 10).
- THE BUILD: APK {local_bytes} B (HEADROOM
  {local_headroom} B against the 3,000,000 B target; the hard cap
  6,000,000 B). The CI-built asset is the same byte count; its sha256
  differs from the local build only by the signing timestamps. The
  signer cert pinned BEFORE signing:
  BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head {head}; CI run {green_run}; SOURCE release {source_id}
  ({source_url}) then RELEASES {releases_id} ({releases_url}),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta95.apk sha256
  {asset_sha} (md5 {asset_md5}); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1516 (the 188th rung): A the version; B P1 (B1-B14, the upstream
  laws read in the source); C the wiring + the readback (C1-C6); D the
  retirements (D1-D3); E the probes + the fence (E1-E5 — E4 compiles and
  runs SimDecrypt); F the invariants (F1-F5).
- instant_load_probe_beta95: RED on the pristine beta94 tree, GREEN here.
- repin_gates_1516: 241/1.4.37-beta94 → 242/1.4.37-beta95 (idempotent: 0
  on the second run); dated re-points: the F-run family onto the beta95
  probe, and THE RETIRED CLONE pinned as law by THREE older rungs
  (test_v1460's four beta40-era pins, test_v1514's section C, test_v1515's
  section B) → ABSENCE pins + the surviving law (the profile registers
  BEFORE the WebView; the beta92 jar probe's resolver stays in
  BrowserActivity); their ContainerCloneTest reads moved onto CookieDbTest.
- MAINTAINER.md: the beta92 record MOVED to MAINTAINER-ARCHIVE.md first
  (the brief's order — the file stood at 58,573 B); the beta95 record
  rides live.

## (6) WHERE THE HANDS DISAGREE WITH THE BRIEF (with evidence)

- (6.1) THE OWNER'S EXISTING MANGLED CONTAINER IS NOT REPAIRED BY BETA95.
  The brief keeps the seed-once jar-on-disk skip on purpose ("a
  container's OWN session is never re-copied after its first seed") — and
  the owner's existing container HAS a jar on disk (the mangled one), so
  its next Copy-of-main open reads "container seed skip=jar-on-disk" and
  nothing is written into it. The fix reaches a NEW Copy-of-main
  container; the old one only after a Fresh clear + an app restart (the
  jar-on-disk probe counts ROWS, an emptied jar is not "on disk").
  beta94's one-time refresh was the only mechanism that ever repaired an
  EXISTING container, and the brief retires it with the clone. zai
  followed the brief and flags the consequence: the acceptance test must
  run on a NEW container, not container 2.
- (6.2) CHIPS ROWS ARE SKIPPED, NOT WRITTEN WITH A BARE "Partitioned".
  The brief's line shape ends in "[Partitioned if top_frame_site_key
  non-empty]" — but the app cannot pass the partition KEY, so such a
  write lands in the wrong partition or is refused. Rows with a non-empty
  top_frame_site_key are counted (chips=N) and skipped. Google's auth
  family is not partitioned.
- (6.3) THE HASH PREFIX IS COMPARED ON RAW BYTES. The brief: "verify they
  equal SHA256(host_key)". zai's first cut decoded the plaintext to a
  String BEFORE comparing — a SHA-256 digest is never valid UTF-8 text,
  the decode mangled it, and zai's own round-trip test failed. The
  compare is on bytes, the value decodes after the prefix is skipped.
- (6.4) setCookie(url, line) RETURNS VOID. The brief's "cm.setCookie(url,
  line)" cannot answer a verdict; the boolean exists only on the callback
  form. The copy issues the callback form and ONE bounded latch (15 s)
  answers every verdict — set=M / fail=K are real counts, not guesses.
- (6.5) THE TEMP COPY OPENS READWRITE (it is ours). The brief: "open the
  copy READONLY". A WAL database needs its wal-index; when the copied
  -shm does not match the copied -wal SQLite rebuilds it — which needs
  write access to the temp copy. The ORIGINAL is only ever touched by the
  copy + a read-only cursor.
- (6.6) "…AND THE RECOVERY CLEAR": the brief lists it among the paths to
  remove; it was already deleted in beta94 (a reflection pin keeps it
  gone). No action was possible.
- (6.7) THE LIVE-WAL COPY RACE. Copying a live WAL database (main's, held
  open by Chromium) can race Chromium's own checkpoint: a torn copy
  answers why=unreadable (then the lossy fallback) — counted, named,
  never silent.
- (6.8) THE HttpOnly HONOUR is the brain's reading (cookie_manager.cc,
  MakeAllInclusive). zai verified the key / IV / padding / v24 prefix
  constants in Chromium's source this round, not the WebView setCookie
  path; the readback (`via=decrypt`, google>0) + a Google sign-in that
  STICKS is the device proof.
- (6.10) THE ROOT ORDER. listFiles() answers the WebView roots in no
  guaranteed order; a suffixed sibling (the incognito root) carries its
  own Default/Cookies. The locator now prefers the PLAIN app_webview root
  (main's own) over any suffixed sibling whatever the order — the loop
  review's catch, with a test (mainsPlainRoot_winsOverASuffixedSibling).
- (6.9) THE SWEEP'S OWN FIRST CUTS (three, all caught before any push):
  a replacer that ended a pin at the first `"\n` — an escape inside a
  LATER literal — broke test_v1514 (restored from git); the fix ends at
  the need()'s own closing paren. The first form also warned on EVERY
  file; the re-points run on their target files only. One replacement
  lacked its trailing newline and glued two pins. Lesson: after a sweep,
  parse-check every touched rung (ast.parse) — the count alone lies.
  (a8863013 also captured a non-compiling intermediate of the abort path;
  P1b completed it before the tag.)

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: a NEW Copy-of-main container — the DevLog's
  `container decrypt rows=<~800> … why=ok`, `verdict=decrypt`, and the
  readback line with google/accounts/chess counts > 0 via=decrypt; Google
  AND chess.com signed in with no re-sign-in, still signed in after a
  restart; a Fresh container clean.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The two standing owner decisions (the .so ABI set; the git-history
  purge at c8cf8a0) + the store-password question (the LEGACY password
  opens the store; the rotated offline value fails keytool — the offline
  backup file should be re-issued to whichever value the owner means).
- MAINTAINER size: the live file carries beta93 + beta94 + beta95 under
  the 60,000 B law with the published paragraph in (51,000 B at the
  record + the paragraph — no further move this round; the next round's
  first records edit moves beta93).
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
