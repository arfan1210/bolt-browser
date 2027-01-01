#!/usr/bin/env python3
"""build_handback_beta94.py — anchor-slices the beta94 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md with the slices embedded verbatim.

The same law as the beta93 builder: every anchor must resolve, every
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
    "source_id": "501831300",
    "source_url": "https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta94",
    "releases_id": "501831339",
    "releases_url": "https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta94",
    "asset_sha": "4522d73f87c529b40a4a2f0938c70b1b84d998a38e80f5cfa69a239b4dddddd5",
    "green_run": "52442056748",
    "gate_slice": "193",
    "robo_tally": "131/0/0/3",
    "head": "09acf156",
    "local_bytes": "2,876,175",
    "local_headroom": "123,825",
    "asset_md5": "9bc379a1de91bdc44ac3c23243b331c5",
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
CCT = rd("app/src/test/java/com/bolt/browser/core/ContainerCloneTest.java")
CJ = rd("app/src/test/java/com/bolt/browser/ui/ContainerCookieJarTest.java")

S = {}
# ---- the standing beta93 search-crash fix (UNTOUCHED this round; it rides
# every handback from here on)
SHA = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
IDS = rd("app/src/main/res/values/ids.xml")
S["S_ids"] = slice_to_text(IDS, "    <!-- v1.4.37-beta93 (P1) — the settings-search pooled row",
                           "</resources>", "S_ids")
S["S_bind"] = slice_to_text(SHA, "    private void bindResultRow(int slot, Entry e) {",
                           "row.setVisibility(android.view.View.VISIBLE);\n    }", "S_bind")
# ---- P1 (the faithful DB-clone refresh)
S["S_wantdoors"] = slice_to_text(TJ, "    private static final java.util.HashSet<Integer> DB_CLONE_WANTED",
                                 "    private static final String[] sCloneMeta", "S_wantdoors")
S["S_create"] = slice_between(TJ, "    public static WebView createContainerWeb(Context c, int n, boolean night) {",
                               "    /** v1.4.37-beta93 (P2 leg 1) — THE DB-CLONE WANT (the Fresh guard).", "S_create")
S["S_clone"] = slice_between(TJ, "    public static int cloneDefaultCookieDb(Context c, String profileName) {",
                             "    public JSONObject toJson() {", "S_clone", 20000)
# ---- P2 (the lossy = complete fallback)
S["S_loop"] = slice_to_text(BA, "    protected int copyCookiesToJar(android.webkit.CookieManager dst,",
                           'String targetUrl = "https://" + hh + "/";', "S_loop")
S["S_callsite"] = slice_to_text(BA, "// v1.4.37-beta94 (P2c) — THE FAITHFUL CLONE CARRIED",
                               "cloneMainCookiesIntoContainer(n);", "S_callsite")
# ---- P3 (the readback diag)
S["S_readback"] = slice_to_text(BA, "    /** v1.4.37-beta94 (P3) — THE READBACK DIAG",
                                "    /** cookie NAMES per line", "S_readback")
# ---- the probes
S["S_refreshtest"] = slice_to_text(CCT, "    @Test\n    public void leg1_aStaleDest_refreshesOnce_whenNoSiblingIsLive()",
                                  'assertEquals("the stale 7-row jar was replaced", 3, rows(live, "1=1"));\n    }',
                                  "S_refreshtest")
S["S_siblingtest"] = slice_to_text(CCT, "    @Test\n    public void leg1_aSiblingWithALiveWebView_neverOverwrites",
                                   "TabManager.get(ctx).tabs.remove(t);\n        }\n    }", "S_siblingtest")
S["S_losstest"] = slice_to_text(CJ, "    /** v1.4.37-beta94 (P2a) — THE LOSSY FALLBACK IS COMPLETE",
                                "copied, tally[0] + tally[1]);\n    }", "S_losstest")
S["S_readtest"] = slice_to_text(CJ, "    /** v1.4.37-beta94 (P3) — THE READBACK DIAG",
                                'countNames(""));\n    }', "S_readtest")

HANDBACK = r"""# HANDBACK — v1.4.37-beta94 (Round 4 HOTFIX 3: THE FAITHFUL DB-CLONE REFRESH)

versionCode 241 / "1.4.37-beta94" on wip/v1437 (main UNMOVED). Base = the
beta93 head 81e22996. Written by zai (the HANDS) for Qwen (the BRAIN):
this file is COMMITTED, not chatted. §3 carries anchor-sliced code from
the LIVE files (no hand-typed code, no placeholder); §4 is the evidence;
§6 is where the hands disagree with the brief, with evidence.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE FAITHFUL DB-CLONE REFRESH | DONE + probes; the device RED→GREEN is the owner's run | ContainerCloneTest 14/14 on REAL SQLite jars (a stale dest replaced byte-exact + marked; a sibling with a live WebView refused, unmarked; no want → untouched; -wal/-journal/-shm deleted) |
| P2a The Google skip is deleted (the fallback carries Google) | DONE + probes | ContainerCookieJarTest `lossyFallbackCarriesGoogle_andEveryOtherSite` |
| P2b The recovery clear + predicates deleted | DONE | `theRetiredBeta93MachineryIsGone` (reflection pin) |
| P2c The lossy copy skipped when the DB clone carried | DONE (static pins C4–C6) | the seed line byte-exact; `container seed skip=db-clone` |
| P3 THE READBACK DIAG | DONE + probes | `theReadbackDi_countsNames_onlyAndRidesOneLine` (the exact line) |
| FINAL GATE test_v1515 | GREEN, wired after test_v1514 | sections A-F |
| The fence (seed-once / retry / await / ban / the beta93 search fix) | UNTOUCHED | test_v1515 E3/E4 + test_v1513 D1-D7 |

## (2) THE FIELD-RECONCILIATION (the beta93 review → this round)

| Reported | Verdict | The evidence that decides it |
| --- | --- | --- |
| An existing Copy-of-main container carries no Google and a mangled chess.com | FIXED by design + probes; the device RED→GREEN is the owner's run | beta93's never-overwrite gate kept the mangled jar forever; the one-time refresh replaces it with main's faithful jar (`leg1_aStaleDest_refreshesOnce_whenNoSiblingIsLive`). |
| The cookie count fell 775→452→300-600 | EXPLAINED + FIXED | the lossy copy's (name, base) dedup + attribute guessing over the jar — it now never runs over a carried clone; the faithful clone keeps every row. |
| Never overwrite a live DB | KEPT | `leg1_aSiblingWithALiveWebView_neverOverwrites`: how=exists-live, bytes untouched, unmarked. |
| Fresh stays clean | KEPT | no want → how=nowant; `withdrawDbClone` drops the carried flag. |
| Other sites still carry | KEPT | the fallback is complete (Google + youtube + the example site). |

## (3) THE CODE (anchor-sliced from the live files)

### 3.0 STANDING — the beta93 settings-search crash fix (UNTOUCHED this round)
```xml
{S_ids}```
```java
{S_bind}```

### 3.1 P1 — createContainerWeb (Tab.java): register → the clone (a brand-new dest OR the one-time refresh) → BoltWeb; a carried clone is recorded
```java
{S_create}```

### 3.2 P1 — the want's two doors + the carried-clone flag (Tab.java)
```java
{S_wantdoors}```

### 3.3 P1 — the clone: the exists gate → refreshRefusal → the sibling delete → the snapshot → the marker; the refresh gate itself (Tab.java)
```java
{S_clone}```

### 3.4 P2a — the copy loop head (BrowserActivity.copyCookiesToJar): the Google skip is gone, the tally is two legs
```java
{S_loop}```

### 3.5 P2c — the lossy call site (BrowserActivity.openContainerTab): a carried clone skips the lossy copy
```java
{S_callsite}```

### 3.6 P3 — the readback diag (BrowserActivity.java)
```java
{S_readback}```

### 3.7 The probes — the refresh (ContainerCloneTest.java)
```java
{S_refreshtest}```
```java
{S_siblingtest}```

### 3.8 The probes — the complete fallback + the readback line (ContainerCookieJarTest.java)
```java
{S_losstest}```
```java
{S_readtest}```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b94/)

- THE PRISTINE RED: scripts/instant_load_probe_beta94.py on a pristine
  81e22996 worktree → exit 1, 10 FAILs (red_probe_beta94_pristine_81e22996.txt);
  the Robolectric RED there: the complete-fallback probe on the beta93
  lossy loop FAILS (gradle exit 1, the one selected test — red_robo_pristine.txt)
  and the beta94 clone probes do not even compile against the beta93 Tab.java
  (refreshRefusal / DB_CLONED do not exist — red_robo_pristine_compile.txt).
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..{gate_slice}]
  ALL GREEN — ladder_final.txt), the Robolectric suite {robo_tally}
  (robo_131.txt — the beta93 134 − 4 retired recovery/predicate probes,
  the skip probe replaced by two (fallback + readback): 131).
- THE BUILD: APK {local_bytes} B (HEADROOM
  {local_headroom} B against the 3,000,000 B target; the hard cap
  6,000,000 B). The CI-built asset is the same byte count; its sha256
  differs from the local build only by the signing timestamps. The
  signer cert pinned BEFORE signing:
  BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head {head}; CI run {green_run}; SOURCE release {source_id}
  ({source_url}) then RELEASES {releases_id} ({releases_url}),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta94.apk sha256
  {asset_sha} (md5 {asset_md5}); /latest stays v1.4.36 (vc150) on both repos; main UNMOVED.

## (5) THE GATES

- test_v1515 (the 187th rung): A the version; B P1 (B1-B11); C P2
  (C1-C8); D P3 (D1-D3); E the probes + the fence (E1-E5); F the
  invariants (F1-F5).
- instant_load_probe_beta94: RED on the pristine beta93 tree, GREEN on
  this tree.
- repin_gates_1515: 240/1.4.37-beta93 → 241/1.4.37-beta94 in 162 files
  (idempotent: 0 on the second run); dated re-points: the F-run family
  onto the beta94 probe (14 rungs), test_v1460's exists-gate literal onto
  the refresh gate, test_v1514's retired skip/recovery pins onto ABSENCE
  pins (never green-vacuous), the Robolectric baseline label on both CI
  copies.
- MAINTAINER.md: the beta91 record MOVED to MAINTAINER-ARCHIVE.md first
  (the brief's order — the file stood at 59,699 B); the beta94 record
  rides live.

## (6) WHERE THE HANDS DISAGREE WITH THE BRIEF (with evidence)

- (6.1) THE REFRESH CANNOT TELL MANGLED FROM FINE. beta91's law ("a
  seeded container NEVER re-clones — the clobber the owner named is
  dead") is suspended ONCE by this version: EVERY existing container's
  own session is replaced by main's jar at its next Copy-of-main open,
  including a container that deliberately held a different account. The
  brief orders exactly this (marker ctrDbRefresh241, once per container);
  the consequence is recorded here so the owner decides it knowingly. The
  alternative the hands considered and did NOT take: refreshing only
  containers the lossy copy seeded (a "seeded by lossy" marker) — beta93
  wrote no such marker, so the mangled containers cannot be named; a
  rule that refreshed none of them would fix nothing.
- (6.2) THE SIBLING CHECK IS A NECESSARY, NOT A SUFFICIENT, LIVENESS
  TEST. Chromium destroys a profile's BrowserContext asynchronously after
  its last WebView dies; a Copy-open in that window sees no live sibling
  while the context still holds the jar (and its final flush may still
  land). The refresh copies under main's read lock (lock=1) but the
  DEST is unguarded. Honest limit: the owner's DevLog line
  (`how=refresh lock=<0|1>`) and the readback (`via=db-clone`) name it if
  the copy landed stale.
- (6.3) THE READBACK IS SYNCHRONOUS ON A BACKGROUND THREAD. The brief
  asked for the profile CookieManager's getCookie; CookieManager has NO
  async getCookie (only setCookie takes a callback), so the profile
  manager resolves on the UI thread (ProfileStore is a UI-thread API)
  and the three reads run on a background thread — never a UI-thread
  block on the store load. The line is written logSync (it must survive
  the process).
- (6.4) THE DEAD METHODS ARE DELETED, NOT LEFT. The brief allowed either;
  a dead Google-only wipe is a loaded footgun in a file the next round
  edits — deleted (the row delete, the expire-line sweep, the jar reader
  and the Google predicates), and a
  reflection pin (`theRetiredBeta93MachineryIsGone`) keeps them gone.
- (6.5) THE SEED MACHINE IS NOT TOUCHED — EXCEPT THE BRIEF'S OWN LINE.
  The lossy call site is the seed machine's tail; P2c's skip resolves the
  seed DONE + counts the latch (the bounded await proceeds). The pinned
  beta91 seed line is byte-exact (`} else if (copyMain && seedState(n) ==
  SEED_PENDING) cloneMainCookiesIntoContainer(n);` contains it).
- (6.6) THE FIXED-KEY CLAIM IS THE BRAIN'S, NOT VERIFIED HERE. zai did
  not re-read posix_key_provider.cc this round; the fixed "peanuts" key
  matches zai's own beta93 note (PosixKeyProvider::GetKey returns a fixed
  hardcoded v10 key). The device's readback line is the proof.
- (6.7) test_v1514's RETIRED PINS: the beta93 rung pinned the Google skip
  and the recovery clear as laws; leaving them green would have been
  green-vacuous. They are dated re-points onto absence pins.
- (6.8) A COSMETIC LEFTOVER the hands did NOT touch: a Copy-open of a
  jar-on-disk container still toasts "Container N — keeping its existing
  logins" (the seed gate's own wording) while the refresh replaces that
  jar with main's. The next toast ("copying logins, isolated from main")
  follows at once; the seed machine is fenced.

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: the existing container's Copy-open — the
  DevLog's `how=refresh`, `skip=db-clone`, and the readback line with
  google/accounts/chess counts > 0; Google AND chess.com signed in with
  no re-sign-in, and still signed in after a restart; a Fresh container
  clean; other sites carry.
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The two standing owner decisions (the .so ABI set; the git-history
  purge at c8cf8a0) + the store-password question (the LEGACY password
  opens the store; the rotated offline value fails keytool — the offline
  backup file should be re-issued to whichever value the owner means).
- MAINTAINER size: the live file carries beta92 + beta93 + beta94 under
  the 60,000 B law with the published paragraph in (no further move
  this round; the next round's first records edit moves beta92).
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
