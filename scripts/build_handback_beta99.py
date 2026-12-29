#!/usr/bin/env python3
"""build_handback_beta99.py — anchor-slices the beta99 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md with the slices embedded verbatim.

The same law as the beta98 builder: every anchor must resolve, every
slice non-empty + BOUNDED + newline-terminated, ZERO "{S_"/"{trail}"
tokens survive, the code fences balanced — or the builder exits non-zero
without writing anything. The publish-trail constants start as
PENDING-TAG values (the pre-tag build, `--allow-pending`); the records
commit carries the verified ones.

--report prints every slice's byte size and writes nothing."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TRAIL = {
    "source_id": "502549810",
    "source_url": "https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta99",
    "releases_id": "502550000",
    "releases_url": "https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta99",
    "asset_sha": "6b82053ae1fa1cf19eb66ddc350eb67a4cd940b5be0de4fae997fdfabe8c1871",
    "asset_md5": "7e23208e17d9d740eb9176928733a042",
    "green_run": "52546428494",
    "gate_slice": "198",
    "robo_tally": "130/0/0/3",
    "head": "f45a0d27",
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
TM = rd("app/src/main/java/com/bolt/browser/core/TabManager.java")
TF = rd("app/src/test/java/com/bolt/browser/core/TabCopyFlagTest.java")
SHA = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
IDS = rd("app/src/main/res/values/ids.xml")
SIM = rd("scripts/SimCopyShare.java")

S = {}
# ---- the standing beta93 search-crash fix (UNTOUCHED this round)
S["S_ids"] = slice_to_text(IDS, "    <!-- v1.4.37-beta93 (P1) — the settings-search pooled row",
                           "</resources>", "S_ids")
S["S_bind"] = slice_to_text(SHA, "    private void bindResultRow(int slot, Entry e) {",
                           "row.setVisibility(android.view.View.VISIBLE);\n    }", "S_bind")
# ---- STANDING — the container-cookie laws (dead for copy mode, pinned
# history: the beta92 fallback legs, the beta97 sync merge-write, the
# beta98 clobber guard)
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
S["S_guard"] = slice_to_text(BA, "                // v1.4.37-beta98 (P1) — THE CLOBBER GUARD: the retry may",
                            "try { retryContainerManagerClone(t.profileId); } catch (Throwable ignored) {}", "S_guard")
S["S_head"] = slice_to_text(BA, "    protected void retryContainerManagerClone(final int n) {",
                           "if (containerCarried(n) || seedState(n) == SEED_DONE) return;", "S_head")
# ---- P1 THE SHARED JAR (Tab.java + TabManager.java)
S["S_field"] = slice_to_text(TAB, "    /** v1.4.37-beta99 (P1) — TRUE when this tab is a COPY-OF-MAIN",
                             "    public boolean containerIsCopy = false;", "S_field")
S["S_branch"] = slice_between(TAB, "        WebView w = null;\n"
                              "        // v1.4.37-beta99 (P1) — A COPY-OF-MAIN CONTAINER SHARES MAIN'S LIVE",
                              "        if (w == null) {", "S_branch")
S["S_cm"] = slice_to_text(TAB, "        // v1.4.37-beta99 (P1) — a copy container reads main's jar",
                          ": cookieManagerFor(profileId);", "S_cm")
S["S_tojson"] = slice_to_text(TAB, "            // v1.4.37-beta99 (P1) — the copy-container flag persists",
                             'o.put("cic", true);', "S_tojson")
S["S_restore1"] = slice_to_text(TM, "        // v1.4.37-beta99 (P1) — the copy-container flag rides tabs.json",
                                't.containerIsCopy = o.optBoolean("cic", false);', "S_restore1")
S["S_restore2"] = slice_to_text(TM, "                    // v1.4.37-beta99 (P1) — the copy-container flag rides",
                                'case "cic": t.containerIsCopy = jr.nextBoolean(); break;', "S_restore2")
# ---- P1 the copy open (BrowserActivity.java)
S["S_open"] = slice_between(BA, "            if (copyMain) {\n"
                             "                // v1.4.37-beta99 (P1) — A COPY CONTAINER SHARES MAIN'S LIVE",
                             "                if (!shared) {", "S_open")
S["S_toast"] = slice_to_text(BA, "            // v1.4.37-beta38 (P3) — THE FEATURE-BIT LINE",
                             "seed rides the fresh clear).", "S_toast")
S["S_dot"] = slice_to_text(BA, "            final boolean mp = Tab.containerProfilesSupported(this);",
                           "multiprofile=\" + (mp ? 1 : 0));", "S_dot")
# ---- the probes
S["S_t_flag"] = slice_between(TF, "    @Test\n    public void aCopyContainerFlag_roundTripsThroughJson()",
                              "    @Test\n    public void aFreshContainer_savesNoFlag", "S_t_flag")
S["S_sim"] = slice_between(SIM, "        System.out.println(\"A. THE MODEL — a snapshot goes stale; the share stays live\");",
                           "System.out.println(fails == 0 ? \"ALL GREEN — SimCopyShare\"",
                           "S_sim", 9000)


HANDBACK = r"""# HANDBACK — v1.4.37-beta99 (Round 4 HOTFIX 8: THE SHARED JAR — a Copy-of-main container shares main's LIVE cookie jar)

versionCode 246 / "1.4.37-beta99" on wip/v1437 (main UNMOVED). Base = the
beta98 head e7ef7f31. Written by zai (the HANDS) for Qwen (the BRAINS):
this file is COMMITTED, not chatted. §3 carries anchor-sliced code from
the LIVE files (no hand-typed code, no placeholder); §4 is the evidence;
§6 is the think-first analysis (the candidates) + where the hands differ
with the brief, with evidence.

## (1) WHAT THE ROUND DID

| P-item | State | The proof |
| --- | --- | --- |
| P1 THE MODEL CHANGE: a Copy-of-main container shares main's LIVE jar (the default profile — no setProfile) instead of snapshot-copying | DONE + probes; the device RED→GREEN is the owner's run | Tab's own profileId doc ("0 = the default profile (the ordinary cookie jar every tab shares)") + buildWeb's default path; SimCopyShare leg A (the frozen copy holds the STALE token after main's jar rotates; the share reads the live one by construction) |
| P1 Tab.containerIsCopy + the buildWeb branch + the cookie-manager line | DONE | test_v1520 B1-B3; SimCopyShare leg B (the copy tab never setProfile; a Fresh tab still does; the copy's manager is the DEFAULT one; no profile API needed) |
| P1 the flag persists through restart + workspace switch ("cic", BOTH restore paths) | DONE + the REAL round-trip probe | TabCopyFlagTest (Tab.toJson + the REAL TabManager.tabFromJson: the flag survives; a Fresh container saves no flag; an ordinary tab restores ordinary) |
| P1 the copy-time bookkeeping retires (seed DONE; no clone call; no wants producer — the construction retry can never arm) | DONE | test_v1520 C1-C7; SimCopyShare leg D |
| P2 no cookie copying remains for copy mode; Fresh unchanged (isolated, clean) | DONE | the fresh branch byte-exact (C4); createContainerWeb byte-exact (D2); the clone machinery stays on the tree, dead for copy mode (C5-C7, D4) |
| FINAL GATE test_v1520 | GREEN, wired after test_v1519 | sections A-F |

## (2) THE FIELD-RECONCILIATION (the beta98 review → this round)

| Reported (the owner's beta98 log) | Verdict | The evidence that decides it |
| --- | --- | --- |
| `merge rows=2104 set=1776 … verdict=merge`, no clobber — Google/chess STILL reject | CONFIRMED + FIXED by the model change; the device RED→GREEN is the owner's run | The beta97/98 fixes worked (set=1776 read-back-verified, real attributes, no retry) — the SNAPSHOT model is the corpse. The share eliminates the class: no copy, no staleness. |
| Fresh stays clean / a second account isolates | KEPT | the fresh branch byte-exact (setProfile + the clear + the seed discipline). |
| the dot / group strip still show | KEPT | profileId > 0 in BOTH branches (TabsActivity's dot keys off it — untouched). |
| the beta93 fix, the group-open toggle, the workspace restore, the settings font, the media/bg laws | UNTOUCHED | test_v1520 D1-D4. |

## (3) THE CODE (anchor-sliced from the live files)

### 3.0 STANDING — the beta93 settings-search crash fix (UNTOUCHED this round)
```xml
{S_ids}```
```java
{S_bind}```

### 3.0b STANDING — the container-cookie laws (dead for copy mode since beta99 — pinned history)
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
{S_guard}```
```java
{S_head}```

### 3.1 P1 — the containerIsCopy field (Tab.java; the beta91-98 history in its doc)
```java
{S_field}```

### 3.2 P1 — buildWeb's branch: a copy container skips the container branch (the default construction IS main's live jar)
```java
{S_branch}```

### 3.3 P1 — the cookie-manager line: copy → the DEFAULT manager; Fresh → its profile manager (the static stays byte-exact)
```java
{S_cm}```

### 3.4 P1 — toJson persists the flag ("cic")
```java
{S_tojson}```

### 3.5 P1 — the JSONObject restore leg reads the flag
```java
{S_restore1}```

### 3.6 P1 — the streaming restore leg reads the flag (the cold-start path)
```java
{S_restore2}```

### 3.7 P1 — the copy open: the flag set, the bookkeeping retired, the seed DONE (BrowserActivity.java)
```java
{S_open}```

### 3.8 P1 — the honest toasts + the jar=shared / jar=isolated open line + the clone-call retirement
```java
{S_toast}```
```java
{S_dot}```

### 3.9 The probes — the persistence round-trip (the REAL Tab.toJson + the REAL TabManager restore)
```java
{S_t_flag}```

### 3.10 The transcribed model probe (SimCopyShare.java — the stale-snapshot vs live-share law, the branch law, the persistence, the retirement)
```java
{S_sim}```

## (4) THE EVIDENCE (the repo-verifiable trail rides scripts/v1437b99/)

- THE ARCHITECTURE'S OWN LAW, quoted from the live tree: Tab's profileId
  doc — "0 = the default profile (the ordinary cookie jar every tab
  shares)" — a container WebView built without setProfile shares main's
  jar by construction. The beta91-98 arc (lossy → decrypt → merge →
  sync-write → clobber guard) fixed every COPYING defect; the beta98
  field log (set=1776 faithful, still rejected) proves the MODEL is the
  corpse.
- THE PRISTINE RED: scripts/instant_load_probe_beta99.py on a pristine
  e7ef7f31 worktree → exit 1, 11 failures naming exactly the beta99 law
  (red_probe_beta99_pristine_3dff16d1.txt).
- THE GREEN SIDE: the FULL ladder on this tree (GATE SLICE [1..{gate_slice}]
  ALL GREEN — ladder_pretag.txt), the Robolectric suite {robo_tally}
  (robo_tally.txt — beta98's 128 + 2: TabCopyFlagTest).
- THE BUILD: APK {local_bytes} B (HEADROOM {local_headroom} B against the
  3,000,000 B target; the hard cap 6,000,000 B). The signer cert pinned
  BEFORE signing:
  BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4.
- THE PUBLISH: head {head}; CI run {green_run}; SOURCE release {source_id}
  ({source_url}) then RELEASES {releases_id} ({releases_url}),
  prerelease=true BOTH; the asset Bolt-v1.4.37-beta99.apk sha256
  {asset_sha} (md5 {asset_md5}); /latest stays v1.4.36 (vc150) on both
  repos; main UNMOVED.

## (5) THE GATES

- test_v1520 (the 192nd rung): A the version; B P1 (the field, the
  buildWeb branch, the cookie-manager line, the "cic" persistence in
  both restore paths, the byte-exact static cookieManagerFor); C the
  copy open (the retirement, the diag law, the honest toast, the
  standing machinery pinned as dead history); D the fence; E the probes
  (the Robolectric round-trip, SimCopyShare compiled + run, the beta99
  probe green); F the invariants.
- instant_load_probe_beta99: RED 11 on the pristine beta98 tree, GREEN
  here; every live rung's F-run invocation re-pointed onto it by
  repin_gates_1520.
- repin_gates_1520: 245/1.4.37-beta98 → 246/1.4.37-beta99 (idempotent);
  dated re-points: the retired copy-clone seed line (8 gates + the
  beta98 probe) onto absence pins + the shared-jar law; the seed-once
  skip legs (test_v1512 G2/G3 + test_v1513 C1/D3) onto absence pins;
  test_v1506's cookieManagerFor call-site pin onto the copy-branch law;
  the probe family onto the beta99 probe; the Robolectric baseline
  label 128/0/0/3 → 130/0/0/3 on both CI copies.
- MAINTAINER.md: the beta96 record MOVED to MAINTAINER-ARCHIVE.md first
  (the brief's order); the beta99 record rides live.

## (6) THE THINK-FIRST ANALYSIS + WHERE THE HANDS DIFFER (with evidence)

- (6.1) THE CANDIDATES (written before the fix, per the loop law):
  (1) CHOSEN — the per-tab share flag (the brief's P1):
  Tab.containerIsCopy; buildWeb skips the container branch for copy tabs
  (the default-profile construction — the same path main tabs ride —
  IS main's jar); the cookie-manager line resolves the default manager;
  the flag persists ("cic"). PROS: the live jar by construction — the
  staleness class dies entirely (no copy, no race, no rotation lag); the
  smallest diff that implements the model; the dot/grouping untouched
  (profileId > 0 in both branches); copy mode now works on every WebView
  build (no profile API needed). CONS: a copy container is NOT isolated
  (any site there reads/writes main's cookies) — WHICH IS THE REQUESTED
  MODEL ("Copy of main = keep my logins"); recorded plainly.
  (2) OVERLOAD THE PROFILE ID (negative ids = copy) — REJECTED: pid is
  the persisted grouping/dot key; overloading its sign touches every
  consumer for no gain; the brief names the per-tab boolean.
  (3) KEEP PROFILES + CONTINUOUS RE-SYNC (re-run the merge periodically
  or at each page load) — REJECTED: the beta91-98 history IS that class
  (a rotating session cannot be tracked by copies — the races and the
  staleness are the corpse; the beta98 log proves even a perfect
  snapshot fails).
- (6.2) THE DIAGNOSIS CONFIRMED, NOT TAKEN ON FAITH. The loop law's (a)
  read: Tab.buildWeb's default path (the WebPool take / plain
  construction) is the same path MAIN tabs ride — the profileId doc's
  own words ("the ordinary cookie jar every tab shares") confirm the
  share is by construction. The (b) confirmation: the beta98 log's
  set=1776 with real attributes and NO clobber is the strongest possible
  evidence that the copying was finally CORRECT — and still rejected;
  the corpse is the model. No contradiction found; the architectural
  change proceeded.
- (6.3) THE STATIC cookieManagerFor STAYS BYTE-EXACT (a reading of the
  brief's P1.4). The brief suggested cookieManagerFor might take the
  tab/flag or resolve via the tab list; the live code has exactly ONE
  caller (buildWeb), so the flag-aware resolution rides the call site
  (a ternary) and the pinned static keeps its shape — no signature
  change, no tab-list lookup machinery, nothing for the other gates to
  re-pin beyond the one call-site pin (test_v1506).
- (6.4) THE HONEST LIMIT — PRE-beta99 SAVES. A save with profileId>0 and
  no "cic" (the owner's EXISTING copy containers) keeps its era's
  behavior: isolated profile + its stale copied jar. The flag cannot be
  inferred retroactively (a Fresh container's save is shaped the same);
  a NEW Copy-of-main container is the acceptance test. SimCopyShare's
  legacy leg pins the reading.
- (6.5) THE DEAD MACHINERY STAYS ON THE TREE. The clone machine
  (cloneMainCookiesIntoContainer, CookieDb, the lossy copy, the
  retry, the jar-on-disk probe) is now unreachable for copy mode — kept
  byte-exact as pinned standing history (the brief's fence + the
  gates' own pins), not deleted: deleting ~8 gates' worth of pins on a
  hotfix round is churn without a behavioral gain. A future round may
  retire it wholesale with a sweep of absence pins.
- (6.6) THE ROBOLECTRIC BOUNDARY, HONESTLY SCOPED. The persistence law
  is probed against the REAL Tab.toJson + the REAL TabManager restore
  (reflection on the private tabFromJson — the established precedent).
  buildWeb's branch law is pinned statically + by the Sim; asserting
  the live profile under Robolectric (WebViewCompat.getProfile on a
  shadow WebView) is not reliable — not attempted.
- (6.7) THE MID-LOOP ABORT RACE + THE dup=359 LIMIT (the beta97/98
  §6-law records) are now MOOT for copy mode (nothing copies) — they
  live on only in the dead machinery's history.

## (7) THE ROADMAP

- THE OWNER'S DEVICE READ: a NEW Copy-of-main container — the DevLog's
  `container open n=<N> mode=copy jar=shared multiprofile=<0|1>` (and NO
  merge/clone/readback lines after it), Google AND chess.com signed in
  with NO re-sign-in, STILL signed in after a restart (the flag
  persists) and after main rotates a token (any main-tab Google
  activity); the container dot still shows; a Fresh container clean and
  isolated (a second account works there).
- THE STABLE v1.4.37 ROUND after that read (main moves only there).
- The dead clone machinery's wholesale retirement (a sweep of absence
  pins) — an owner-scoped cleanup round.
- The two standing owner decisions (the .so ABI set; the git-history
  purge at c8cf8a0) + the store-password question (the LEGACY password
  opens the store; the rotated offline value fails keytool).
- MAINTAINER size: the live file carries beta97 + beta98 + beta99
  records under the 60,000 B law ({maint_bytes} B at this build); the
  next round's first records edit moves beta97.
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
