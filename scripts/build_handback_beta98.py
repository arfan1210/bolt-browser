#!/usr/bin/env python3
"""build_handback_beta98.py — anchor-slices the beta98 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md with the slices embedded verbatim.

The same law as the beta97 builder: every anchor must resolve, every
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
    "source_id": "502415127",
    "source_url": "https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta98",
    "releases_id": "502415323",
    "releases_url": "https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta98",
    "asset_sha": "2acc1b17bb85b15b1c5ccccc5db64c9ad6ee50cf5a320de1c90f77cf9b419e44",
    "asset_md5": "198de0989311080012d4bcea0d9ffee7",
    "green_run": "52528587687",
    "gate_slice": "197",
    "robo_tally": "128/0/0/3",
    "head": "3dff16d1",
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
CJT = rd("app/src/test/java/com/bolt/browser/ui/ContainerCookieJarTest.java")
SHA = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
IDS = rd("app/src/main/res/values/ids.xml")
SIM = rd("scripts/SimRetryGuard.java")

S = {}
# ---- the standing beta93 search-crash fix (UNTOUCHED this round; it rides
# every handback from here on)
S["S_ids"] = slice_to_text(IDS, "    <!-- v1.4.37-beta93 (P1) — the settings-search pooled row",
                           "</resources>", "S_ids")
S["S_bind"] = slice_to_text(SHA, "    private void bindResultRow(int slot, Entry e) {",
                           "row.setVisibility(android.view.View.VISIBLE);\n    }", "S_bind")
# ---- the standing beta92 laws the lossy FALLBACK still rides
S["S_resolver"] = slice_to_text(BA, "    public static String containerProfileDirFromRegistry(",
                                'Pattern.compile("Profile [0-9]{1,9}");', "S_resolver")
S["S_loop"] = slice_between(BA, "    protected int copyCookiesToJar(android.webkit.CookieManager dst,",
                           "                    String cookies = src.getCookie(targetUrl);", "S_loop")
# ---- STANDING — the beta97 merge engine (UNTOUCHED this round; the fence)
CD = rd("app/src/main/java/com/bolt/browser/core/CookieDb.java")
S["S_doc"] = slice_to_text(CD, "/** v1.4.37-beta97 (P1) — THE SYNC MERGE-WRITE.",
                           "public final class CookieDb {", "S_doc")
S["S_values"] = slice_between(CD, "    /** (B) the VALUES: one getCookie read per distinct (host, path) of the",
                              "    /** the copy + the write; returns the counts", "S_values")
S["S_syncwrite"] = slice_to_text(CD, "            // the writes — v1.4.37-beta97 (P1): the SYNC form",
                                 "dst.setCookie(urlOf(r), setCookieLine(r, liveValues.get(i)));", "S_syncwrite")
# ---- P1 THE CLOBBER GUARD (BrowserActivity.java)
S["S_carriedfield"] = slice_to_text(BA, "    // v1.4.37-beta98 (P1) — the containers whose Copy-of-main jar the MERGE",
                                    "        synchronized (containerCarried) { return containerCarried.contains(n); }\n    }",
                                    "S_carriedfield")
S["S_seal"] = slice_between(BA, "                    } else if (d.carried()) {",
                            "                        // the fallback: the DB absent/unreadable, or the",
                            "S_seal")
S["S_seedok"] = slice_to_text(BA, "                // v1.4.37-beta91 (P6) — the seed resolves HERE:",
                              'boolean seedOk = !held && !"threw".equals(v2);', "S_seedok")
S["S_guard"] = slice_to_text(BA, "                // v1.4.37-beta98 (P1) — THE CLOBBER GUARD: the retry may",
                            "try { retryContainerManagerClone(t.profileId); } catch (Throwable ignored) {}", "S_guard")
S["S_head"] = slice_to_text(BA, "    protected void retryContainerManagerClone(final int n) {",
                           "if (containerCarried(n) || seedState(n) == SEED_DONE) return;", "S_head")
S["S_fresh"] = slice_to_text(BA, "                synchronized (containerWantsCopy) { containerWantsCopy.remove(n); }\n"
                                "                // v1.4.37-beta98 (P1) — a Fresh open resets the jar: the",
                            "synchronized (containerCarried) { containerCarried.remove(n); }", "S_fresh")
S["S_wiring"] = slice_to_text(BA, "                // v1.4.37-beta96 (P1) — THE MERGE-COPY is the PRIMARY carryover:",
                              'final boolean held = navDone || midFlow[0];', "S_wiring")
S["S_readback"] = slice_to_text(BA, "    /** v1.4.37-beta94 (P3) — THE READBACK DIAG",
                                "    /** cookie NAMES per line", "S_readback")
S["S_create"] = slice_between(TJ, "    public static WebView createContainerWeb(Context c, int n, boolean night) {",
                              "            MutableContextWrapper wctx =", "S_create")
# ---- the probes (the Robolectric clobber-guard + the transcribed Sim)
S["S_t_guard"] = slice_between(CJT, "    /** v1.4.37-beta98 (P1) — THE CLOBBER GUARD:",
                              "        synchronized (a.containerCookieInject) { a.containerCookieInject.remove(8); }\n    }",
                              "S_t_guard")
S["S_sim"] = slice_between(SIM, "    // ---- the state machine, transcribed from BrowserActivity ----------",
                          "    public static void main(String[] args) {", "S_sim", 9000)


HANDBACK = r"""# HANDBACK — v1.4.37-beta98 (Round 4 HOTFIX 7: THE CLOBBER GUARD — the carried jar is sealed)

versionCode 245 / "1.4.37-beta98" on wip/v1437 (main UNMOVED). Base = the
beta97 head 607adeb2. Written by zai (the HANDS) for Qwen (the BRAINS):
this file is COMMITTED, not chatted. §3 carries anchor-sliced code from
the LIVE files (no hand-typed code, no placeholder); §4 is the evidence;
§6 is the think-first analysis (the candidates) + where the hands disagree
with the brief, with evidence.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE SEED LAW RESTORED (the root cause): `seedOk = !held && !"threw".equals(v2)` — any completed copy (merge carried, fallback, even 0 cookies — the beta91 law) resolves the seed DONE; only a throw fails | DONE + probes; the device RED→GREEN is the owner's run | git archaeology (beta91's "ok"-only line + beta95/96's carried verdicts never updating it); SimRetryGuard leg A reproduces the corpse (the carried merge resolved FAILED → the retry fired over it), leg B the law |
| P1 THE CARRIED BRANCH SEALS THE JAR (seed DONE + wants retired + containerCarried set) | DONE | test_v1519 B2/B3; SimRetryGuard leg B |
| P1 the construction-time retry guard skips a carried container; retryContainerManagerClone's HEAD no-ops for carried/DONE | DONE + the Robolectric probe | ContainerCookieJarTest `theRetry_neverRuns_overACarriedOrSeededJar` (18/18: the carried no-op, the DONE no-op, AND the CONTROL — the retry still runs for the probe-failed class) |
| P1 the retry's LEGITIMATE class lives (the open-time probe failed → seed FAILED, no merge ran, empty jar) | KEPT | the control leg of the Robolectric probe + SimRetryGuard leg C |
| P2 the readback reads via=merge with set>0 when the merge carried; NO clone=manager line may follow | DONE by construction | the seed law + the two guards make the retry unreachable for a carried jar (test_v1519 B5/B7/C2) |
| P3 SECONDARY readValues dup=359 | NOT changed (not proven to mis-carry; the attribution limit — §6.5) | §6.5 |
| FINAL GATE test_v1519 | GREEN, wired after test_v1518 | sections A-F |

## (2) THE FIELD-RECONCILIATION (the beta97 review → this round)

| Reported (the owner's beta97 log) | Verdict | The evidence that decides it |
| --- | --- | --- |
| `merge rows=2104 set=1781 … verdict=merge`, then `clone=manager cookies=444 … retry=1`, readback `via=retry` | CONFIRMED + FIXED; the device RED→GREEN is the owner's run | The chain read in the live code: the seedOk line accepted only "ok" (a carried merge → seed FAILED) → the retry guard passed → copyCookiesToJar (guessed attributes) over the 1781 faithful cookies. The beta97 merge itself was CORRECT (set=1781 read-back-verified) — the clobber was the legacy retry. |
| Google/chess see mangled duplicate cookies ("problem with cookies" / "logged out") | FIXED by design | the retry never runs over a carried jar; the merge's faithful cookies are the ONLY carryover when it carries |
| the merge must be the ONLY carryover when it carries | CONFIRMED | CookieDb UNTOUCHED (test_v1519 D3); the lossy copy is the merge's open-time fallback ONLY (C3) |
| Fresh stays clean / the seed-once machine / the bounded await / the mid-flow ban / the beta93 fix | KEPT | test_v1519 B8/C4-C6/D2 |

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

### 3.0c STANDING — the beta97 merge engine, UNTOUCHED this round (CookieDb.java: the class law + the value reads + the sync write)
```java
{S_doc}```
```java
{S_values}```
```java
{S_syncwrite}```

### 3.1 P1 — the containerCarried set + its reader (BrowserActivity.java)
```java
{S_carriedfield}```

### 3.2 P1 — THE CARRIED JAR IS SEALED (the clone thread's carried branch)
```java
{S_seal}```

### 3.3 P1 — the seed law restored (the root cause; the beta91 law)
```java
{S_seedok}```

### 3.4 P1 — the construction-time retry guard (the retry may only fire for a container whose merge did NOT carry and whose seed is not DONE)
```java
{S_guard}```

### 3.5 P1 — retryContainerManagerClone's HEAD no-op (never over a carried jar)
```java
{S_head}```

### 3.6 P1 — a Fresh open lifts the carried seal (the fresh clear wipes the jar)
```java
{S_fresh}```

### 3.7 STANDING — the open-time wiring: the merge first, the lossy fallback when the merge is not carried
```java
{S_wiring}```

### 3.8 STANDING — the readback diag (via=<merge|lossy|retry> rides the seed's lane)
```java
{S_readback}```

### 3.9 STANDING — createContainerWeb (Tab.java): the profile registers BEFORE the WebView
```java
{S_create}```

### 3.10 The probes — the Robolectric clobber guard (carried no-op + DONE no-op + the CONTROL)
```java
{S_t_guard}```

### 3.11 The transcribed state machine (SimRetryGuard.java — the verdict/seed/retry machine)
```java
{S_sim}```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b98/)

- THE ROOT CAUSE'S OWN ARCHAEOLOGY: beta91 introduced `seedOk =
  "ok".equals(v2) && !navDone` with a lossy-only clone (verdict stayed
  "ok" on success); beta95 introduced the carried verdict "decrypt",
  beta96 renamed it "merge" and added "fallback-lossy" — the seedOk line
  was never updated (git show at each tag, quoted in MAINTAINER's beta98
  record).
- THE PRISTINE RED: scripts/instant_load_probe_beta98.py on a pristine
  607adeb2 worktree → exit 1, 9 failures naming exactly the beta98 law
  (red_probe_beta98_pristine_607adeb2.txt).
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..{gate_slice}]
  ALL GREEN — ladder_final.txt), the Robolectric suite {robo_tally}
  (robo_tally.txt — beta97's 127 + 1: ContainerCookieJarTest 17 -> 18,
  the clobber-guard probe with its control leg).
- THE BUILD: APK {local_bytes} B (HEADROOM {local_headroom} B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing:
  BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head {head}; CI run {green_run}; SOURCE release {source_id}
  ({source_url}) then RELEASES {releases_id} ({releases_url}),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta98.apk sha256
  {asset_sha} (md5 {asset_md5}); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1519 (the 191st rung): A the version; B P1 (the seed law, the
  seal, the containerCarried set, the construction guard, the retry head,
  the fresh lift, the retry verdict line's shape); C the diag + the fence
  (the merge line, the readback lane, the mid-flow ban, the seed line
  byte-exact, the seed-once machine); D the retirements + the beta93 fix
  + the merge untouched; E the probes (the Robolectric clobber guard,
  SimRetryGuard compiled + run, the beta98 probe green); F the
  invariants.
- instant_load_probe_beta98: RED 9 on the pristine beta97 tree, GREEN
  here; every live rung's F-run invocation re-pointed onto it by
  repin_gates_1519.
- repin_gates_1519: 244/1.4.37-beta97 → 245/1.4.37-beta98 (idempotent);
  dated re-points: test_v1516's seedOk pin onto the restored law; the
  four gates' retry-guard pins (test_v1515 E3, test_v1516 E3, test_v1517
  D3, test_v1518 D3) onto the carried-guarded shape; the probe family
  onto the beta98 probe; the Robolectric baseline label 127/0/0/3 ->
  128/0/0/3 on both CI copies; and THE KEYWORD WART RETIRED — the three
  era-record F5 pins (test_v1515, test_v1516, test_v1517) re-pointed onto
  TITLE-ANCHORED splits (THE BETA9x ROUND RECORD) so a future sweep's
  blind version flip can never move a historical split anchor onto the
  newest record again (the beta97 round's loop catch, now law).
- MAINTAINER.md: the beta95 record MOVED to MAINTAINER-ARCHIVE.md first
  (the brief's order); the beta98 record rides live.

## (6) THE THINK-FIRST ANALYSIS + WHERE THE HANDS DIFFER (with evidence)

- (6.1) THE CANDIDATES (written before the fix, per the loop law):
  (1) CHOSEN — fix the seed law (the ROOT CAUSE) + seal the carried
  branch + guard the retry (the two-layer belt-and-braces the brief
  asked for): seedOk accepts every completed copy (only a throw fails);
  the carried branch sets DONE + retires wants + sets the carried flag;
  the construction guard and the retry's own head both check carried /
  DONE. PROS: the root cause dies (the carried merge resolves DONE —
  the retry's guard never passes); the brief's P1.1/P1.2/P1.3 ride
  verbatim; the retry keeps its legitimate class; the diff is five
  small regions, all in BrowserActivity (CookieDb untouched). CONS:
  three new moving parts (the flag, the guard clause, the head no-op) —
  each pinned by its own gate section + the Robolectric probe.
  (2) REMOVE the construction-time retry call outright (the brief's
  stated preference) — REJECTED ON THE EVIDENCE: the parenthetical
  justification ("the merge's own open-time fallback already covers the
  not-carried case") is wrong for the retry's own device class — when
  the OPEN-TIME PROBE fails (dst == null), cloneMainCookiesIntoContainer
  returns BEFORE the fallback ever runs (the fallback lives inside the
  dst != null branch); the retry is the ONLY leg there (the beta40/91
  ordering law: the manager materializes only after a WebView
  attaches). Removal regresses that class to NO seed at all — logins
  silently stop carrying. See §6.2.
  (3) UPGRADE the retry to run the merge (CookieDb.copyInto) instead of
  the lossy copy — DEFERRED: every leg would carry faithful cookies,
  but it rewrites the retry's whole thread body + its pinned diag lines
  on a hotfix round; the probe-failed class is rare; the ONE-beta law.
  Roadmapped in §7.
- (6.2) THE BRIEF'S PREMISE, REFUTED WITH THE LIVE CODE (the
  critical-review law). The brief: "Prefer removing the construction-time
  lossy retry call outright (the merge's own open-time fallback already
  covers the not-carried case)". The live code: `if (dst == null) { …
  seedSet(n, SEED_FAILED); seedCountdown(n); … return; }` — the
  open-time clone RETURNS at the failed probe; the fallback runs only
  inside the dst != null branch's not-carried else. A container whose
  probe failed has NO fallback, NO merge — the retry is its only leg.
  The fix keeps the retry for exactly that class (its seed legitimately
  FAILED) and seals everything else.
- (6.3) THE ROOT CAUSE IS THE SEED LINE, NOT THE RETRY'S EXISTENCE. The
  retry's guard (wants && FAILED) was always correct — it fired because
  the seed line LIED (a carried merge reported FAILURE). Deleting the
  retry (candidate 2) would have hidden the lie and regressed the
  ordering-law class; fixing the lie (candidate 1) kills the clobber at
  its source and keeps every legitimate leg working. The two guards are
  belt-and-braces over the fixed line, as the brief's P1.2/P1.3 asked.
- (6.4) THE KEYWORD WART RETIRED (this round's sweep change). The
  beta97 round's loop catch: the sweep's blind `old_name + '")'` flip
  moved era-record F5 split anchors onto the NEWEST record, which then
  had to happen to carry the OLD keyword. The beta98 sweep re-points
  the three era pins (test_v1515/1516/1517 F5) onto TITLE-ANCHORED
  splits ("THE BETA9x ROUND RECORD") — stable under any future version
  flip.
- (6.5) THE SECONDARY (readValues' dup=359): NOT changed — the brief's
  own law ("Do not change this unless you prove it mis-carries a
  cookie"). The collision needs a host-only and a domain cookie sharing
  bare(host)|name; Chromium's getCookie answer ("SID=a; SID=b") cannot
  be attributed to either row (the public API carries no per-cookie
  identity), so re-keying by host_key cannot fix what the answer cannot
  name. dup=N names it on the device; values usually identical; NOT
  proven to mis-carry. The honest record, not a blind change.
- (6.6) THE MID-LOOP ABORT RACE (the beta97 §6.8 law rides): the Abort
  checks every 32 rows inside the filter loop — a nav-commit detected
  mid-loop still writes the rows already filtered. Pre-existing, named,
  kept per the fence law; the clean fix is one held-check before the
  writes (roadmapped).
- (6.7) THE CONTROL LAW. The Robolectric probe's third leg (the
  legitimately-FAILED container still arms the fallback through the
  retry) proves the no-op legs are the flag's doing — never a dead
  method. Never green-vacuous.
- (6.8) THE OWNER'S EXISTING CONTAINER IS NOT REPAIRED (the beta96
  §6.1 law rides): the seed-once jar-on-disk skip stays — the
  acceptance test is a NEW Copy-of-main container.

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: a NEW Copy-of-main container — the DevLog's
  `container merge rows=<N> set=<M> … verdict=merge` with M > 0, then
  `container mode=copy cookies=<M> … verdict=merge`, the readback
  `google=<N> accounts=<N> chess=<N> via=merge`, and NO "container
  clone=manager … retry=1" line after it; Google AND chess.com signed
  in with no re-sign-in, still signed in after a restart; a Fresh
  container clean. via=retry can now only name a container whose
  open-time probe failed (no merge ran).
- THE RETRY'S FAITHFUL UPGRADE (candidate 3, a future round): the
  construction-time retry could run CookieDb.copyInto instead of the
  lossy copy — every leg faithful.
- THE MID-LOOP ABORT RACE (§6.6): one held-check before the writes.
- THE STABLE v1.4.37 ROUND after the owner's read (main moves only
  there).
- The two standing owner decisions (the .so ABI set; the git-history
  purge at c8cf8a0) + the store-password question (the LEGACY password
  opens the store; the rotated offline value fails keytool).
- MAINTAINER size: the live file carries beta96 + beta97 + beta98
  records under the 60,000 B law ({maint_bytes} B at this build); the
  next round's first records edit moves beta96.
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
# the unknown-token check runs on the TEMPLATE, never on the built output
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
