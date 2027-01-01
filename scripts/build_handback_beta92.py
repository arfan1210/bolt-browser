#!/usr/bin/env python3
"""build_handback_beta92.py — anchor-slices the beta92 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md's seven sections with the slices embedded verbatim.

THE beta91 DEFECT THIS BUILDER EXISTS TO NEVER REPEAT: build_handback_beta91
computed its twenty S_* slices and then substituted ONLY the TRAIL keys —
every "{S_...}" rode the file as a literal placeholder and each code fence
closed on the placeholder line itself. This builder:
  - substitutes EVERY key (the slices + the trail),
  - asserts every anchor resolves and every slice is non-empty,
  - asserts ZERO "{S_"/"{<trail-key>}" tokens survive,
  - asserts the code fences are BALANCED and correctly formed,
or it exits non-zero without writing anything (a handback that cannot
show its code does not ship).

The publish-trail constants live at the top — the P3 legs verify them
from the finished CI run (the PENDING-TAG values mean the pre-tag build;
the records commit carries the verified ones)."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- the publish trail (this round's own verified legs) ----
TRAIL = {
    "source_id": "500905196",
    "source_url": "https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta92",
    "releases_id": "500905245",
    "releases_url": "https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta92",
    "asset_sha": "cb3b6fa0d0235da2be3fe443cfe7ebe4cf1fbb9be62aafd324bc327eb296bfd5",
    "green_run": "52301343773",
    "gate_slice": "191",
    "robo_tally": "113/0/0/3",
    "head": "a70ac74c",
    "local_bytes": "2,876,047",
    "local_headroom": "123,953",
}


def rd(p):
    return open(os.path.join(ROOT, p), encoding="utf8", errors="replace").read()


def slice_between(src, start, end, label, max_bytes=7000):
    """the ONE slicing law: both anchors must resolve, the slice must be
    non-empty AND bounded. THE RUNAWAY SLICE (this builder's own first
    run): an end anchor with the wrong indent matched a `try {` THREE
    HUNDRED lines below the start and 20 KB of unrelated code rode §3
    green. A slice over its bound exits non-zero — widen the bound ONLY
    for a region known to be that long, in that call."""
    a = src.find(start)
    if a < 0:
        sys.exit("HANDBACK anchor not found (%s): %s" % (label, start[:70]))
    b = src.find(end, a + len(start))
    if b <= a:
        sys.exit("HANDBACK end anchor not found (%s): %s" % (label, end[:70]))
    out = src[a:b]
    if len(out.strip()) < 20:
        sys.exit("HANDBACK slice too small (%s)" % label)
    # a slice that stops mid-line would glue its closing fence to the last
    # code line — every slice is newline-terminated
    if not out.endswith("\n"):
        out += "\n"
    if len(out.encode("utf8")) > max_bytes:
        sys.exit("HANDBACK slice RUNAWAY (%s): %d bytes, bound %d — the end "
                 "anchor most likely matched far below the region"
                 % (label, len(out.encode("utf8")), max_bytes))
    return out


SHA = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
TA = rd("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
WK = rd("app/src/main/java/com/bolt/browser/util/Workspaces.kt")
WA = rd("app/src/main/java/com/bolt/browser/ui/WorkspacesActivity.kt")
TJ = rd("app/src/test/java/com/bolt/browser/ui/ContainerCookieJarTest.java")

# ---- the anchor-sliced verbatim regions (never hand-typed) ----
S = {}
# the twenty beta91 regions, re-sliced from the LIVE tree
S["S_entry_key"] = slice_between(
    SHA, "    private static class Entry {", "    private List<Entry> index;", "S_entry_key")
S["S_debounce"] = slice_between(
    SHA, "    private void setupSearch() {", "    /** rebuild the results column for a query", "S_debounce")
S["S_pool"] = slice_between(
    SHA, "    private void renderSearch(String q) {", "    private void confirmExit() {", "S_pool")
S["S_font"] = slice_between(
    SHA, "    /** v1.4.37-beta91 (P5) \u2014 THE SETTINGS-HOME FONT LAW",
    "    /** v1.3.40 \u2014 one LIST-TIER row", "S_font")
S["S_dotpaint"] = slice_between(
    TA, "    /** v1.4.37-beta91 (P2) \u2014 THE ONE DOT PAINT",
    "    }\n}\n", "S_dotpaint")
S["S_groupbind"] = slice_between(
    TA, "                if (activeInGroup) {",
    "            } else {\n                final Tab t = (Tab) items.get(pos);", "S_groupbind")
S["S_cardbind"] = slice_between(
    TA, "                applySelVisuals(ch.itemView, t);",
    "                View strip = ch.itemView.findViewById(R.id.v_strip);", "S_cardbind")
S["S_selvis"] = slice_between(
    TA, "                } else {\n                    // v1.4.37-beta91 (P2) \u2014 THE CONTAINER RIM RETIRED",
    "        @Override\n        public int getItemCount()", "S_selvis")
S["S_p3door"] = slice_between(
    TA, "    /** v1.4.37-beta91 (P3) \u2014 the P3 door's resolver",
    "    @Override\n    protected void onResume() {", "S_p3door")
S["S_space"] = slice_between(
    WK, "    class Space(", "    // ---------------------------------------------------------------- read", "S_space")
S["S_v2reader"] = slice_between(
    WK, "    private fun fromJson(o: JSONObject): Space {",
    "    private fun persist(c: Context, spaces: List<Space>) {", "S_v2reader")
S["S_livesnap"] = slice_between(
    WK, "    /** v1.4.37-beta91 (P4) \u2014 THE FULL LIVE SNAPSHOT",
    "    /** the live tab set, http pages only", "S_livesnap")
S["S_switchto"] = slice_between(
    WK, "    @JvmStatic\n    fun switchTo(c: Context, target: String,",
    "    // ---------------------------------------------------------------- misc", "S_switchto")
S["S_doswitch"] = slice_between(
    WA, "    private fun doSwitch(s: Workspaces.Space) {",
    "    /** the workspace-profile name ask", "S_doswitch")
S["S_seedstate"] = slice_between(
    BA, "    // v1.4.37-beta91 (P6) \u2014 THE SEED-ONCE LAW",
    "    /** v1.4.37-beta91 (P6) \u2014 THE ON-DISK JAR PROBE", "S_seedstate")
S["S_seedarms"] = slice_between(
    BA, "            if (copyMain) {\n                synchronized (containerWantsCopy)",
    "            tm.scheduleSave();\n            showTab(at + 1);", "S_seedarms")
S["S_clonegate"] = slice_between(
    BA, "            // v1.4.37-beta91 (P6) \u2014 SEED-ONCE: the clone fires ONLY",
    "        } catch (Throwable t) {", "S_clonegate")
S["S_condretry"] = slice_between(
    BA, "            if (t.profileId > 0) {\n                // v1.4.37-beta91 (P6) \u2014 THE CONDITIONAL RETRY",
    "            if (w.getContext() != this) {", "S_condretry")
S["S_await"] = slice_between(
    BA, "    /** v1.4.37-beta91 (P6) \u2014 SEED-BEFORE-FIRST-NAV",
    "    // v1.4.37-beta38 (P3) \u2014 containers whose per-profile CookieManager was", "S_await")
S["S_copyloop"] = slice_between(
    BA, "        android.webkit.CookieManager src = android.webkit.CookieManager.getInstance();",
    "        try { dst.flush(); }", "S_copyloop")
S["S_probechain"] = slice_between(
    BA, "final int[] probeState = {0, 1, 0, 5};",
    "            } catch (Throwable ignored) {}\n        } catch (Throwable ignored) {}\n    }", "S_probechain",
    # a GENUINELY long region (199 lines, every tester keyword inside it):
    # its own named bound, never a blanket loosening
    max_bytes=16000)
S["S_jarprobe"] = slice_between(
    BA, "    /** v1.4.37-beta91 (P6) \u2014 THE ON-DISK JAR PROBE",
    "    /** v1.4.37-beta91 (P6) \u2014 SEED-BEFORE-FIRST-NAV", "S_jarprobe",
    # the round's own P2 region (the doc + the probe + the registry
    # resolver + the jar state: ~145 lines) — its own named bound
    max_bytes=9000)
# the NEW beta92 regions
S["S_copyloop_doc"] = slice_between(
    BA, "    /** v1.4.37-beta40 (P6) / beta85 \u2014 THE SHARED COPY LOOP",
    "    protected int copyCookiesToJar(", "S_copyloop_doc")
S["S_tally"] = slice_between(
    BA, "    /** v1.4.37-beta92 (P1) \u2014 the copy loop's per-thread attr tally",
    "    // v1.4.37-beta83 \u2014 containers whose user explicitly chose", "S_tally")
S["S_clone_thread"] = slice_between(
    BA, "            new Thread(() -> {\n                int copied = 0;\n                String verdict = \"ok\";",
    "            }, \"bolt-cookie-clone\").start();", "S_clone_thread")
S["S_retry_line"] = slice_between(
    BA, "                        com.bolt.browser.util.Diag.log(this, \"container clone=\" + v2",
    "                });\n            }, \"bolt-clone-retry\").start();", "S_retry_line")
S["S_expirelaw"] = slice_between(
    BA, "                    boolean secureOnly = name.startsWith(\"__Secure-\")",
    "                        // the PLAIN twin", "S_expirelaw")
S["S_t_reaches"] = slice_between(
    TJ, "    /** the cookie spec's own domain-match",
    "    private static List<String> named(", "S_t_reaches")
S["S_t_p1"] = slice_between(
    TJ, "    /** the recording target jar:",
    "    /** the cookie spec's own domain-match", "S_t_p1_rec") + slice_between(
    TJ, "    @Test\n    public void secureCopiesLandDomainScoped_hostCopiesStayHostOnly",
    "    @Test\n    public void domainScopedCopiesReachSiblingHosts_hostOnlyDoNot", "S_t_p1_a") + slice_between(
    TJ, "    @Test\n    public void domainScopedCopiesReachSiblingHosts_hostOnlyDoNot",
    "    @Test\n    public void emptyHostsOrNullJarCopyNothing", "S_t_p1_b")
S["S_t_jar"] = slice_between(
    TJ, "    private File dataDir() {", "    private String reg1(", "S_t_jar")
S["S_t_p2"] = slice_between(
    TJ, "    @Test\n    public void registeredJarWithRows_answersTrue_viaTheRegistryNotTheId",
    "    @Test\n    public void noRegistry_answersFalse", "S_t_p2_a") + slice_between(
    TJ, "    @Test\n    public void nonProfileShapes_areRefused_evenWithRowsBehindThem",
    "    @Test\n    public void registeredJarFileMissing_answersFalse", "S_t_p2_b")

# HANDBACK_REPORT=1: print every slice's size and exit — so each bound is
# set from a LOOK at the regions, never loosened blind one failure at a time
if os.environ.get("HANDBACK_REPORT"):
    for k in sorted(S, key=lambda k: -len(S[k].encode("utf8"))):
        print("%6d B %4d lines  %s" % (len(S[k].encode("utf8")),
                                      S[k].count("\n"), k))
    sys.exit(0)

HANDBACK = """# HANDBACK.md — v1.4.37-beta92 (Round 4 HOTFIX — THE __Secure- DOMAIN-SCOPE FIX + THE JAR-ON-DISK PROBE HARDENING + THE HANDBACK §3 REPAIR — the brain's review channel)

THE ROUND (the brain's beta91 review of 2026-12-28, GitHub CI LIVE, Round 4
hotfix — ONE user-visible bug: the container cookie scope; base beta91
vc238 = the head b22759c021). THE LOOP LAW ran its full course; what its
reviews caught and fixed is listed in §6 (a silent fix is a lost lesson).
§3 is REAL anchor-sliced code again (the beta91 edition shipped twenty
UNFILLED slice placeholders — every S_ token rode the file literally,
because the builder's substitution loop only ever applied the TRAIL
keys; scripts/build_handback_beta92.py substitutes every key and
REFUSES to write while any placeholder or a malformed fence survives).

## (1) THE STATE / IDs

- versionCode 239 / "1.4.37-beta92" — THE TWELFTH GITHUB-BUILT BETA.
  THE GREEN RUN {green_run} at the tag v1.4.37-beta92 = the head
  {head}: cert pins FIRST (the keystore file hash 0eadc7c2...edec3948 +
  the keytool cert BC:D5:7E:B4...:8A:E4 + the apksigner cert on the
  final APK), GATE SLICE [1..{gate_slice}] ALL GREEN (rung #185 =
  test_v1513, wired after test_v1512; the run_gates extraction count),
  ROBOLECTRIC TALLY {robo_tally} (the 98-test baseline + the 15 new
  behaviour probes of ContainerCookieJarTest), the live-version guard,
  the secret gate CLEAN.
- THE PUBLISH: SOURCE {source_id} ({source_url}) then RELEASES
  {releases_id} ({releases_url}) — the order held, prerelease=true
  BOTH, draft=false BOTH; the asset Bolt-v1.4.37-beta92.apk, 2,876,047
  B, sha256 {asset_sha} IDENTICAL on both repos' download-backs (zai's
  independent anonymous download-backs, md5 983dfe1b... = the runner's
  own) and the signer cert PINNED on the downloaded-back APK (apksigner:
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  EXACT; aapt2: versionCode 239 / versionName 1.4.37-beta92); the CI
  gate slice [1..{gate_slice}] ALL GREEN + the Robolectric tally
  {robo_tally} are the run's own lines (the repo-verifiable trail:
  scripts/v1437b92/ci_run_{green_run}_trail.txt); /latest keeps v1.4.36
  (vc150) on BOTH; main UNMOVED (bolt-browser 3db44398; the releases
  repo's own c87a9d2a). ZERO corpse runs this round — ONE green run at
  the tag.
- THE LOCAL EVIDENCE: the local assembleRelease APK {local_bytes} B
  (headroom {local_headroom} B under the 3,000,000 B law; the hard
  6,000,000 B cap PASS) — the SAME byte count as beta91 by a
  ZIP-ALIGNMENT COINCIDENCE, verified entry by entry against the
  published beta91 asset: classes.dex GREW +891 B compressed (the
  manifest + the two baseline profiles +1 each) and the entry padding
  absorbed it (the central directory starts at the identical offset
  2,832,244 in both APKs; sha256 ed67c6fe388f7037... — a DIFFERENT
  artifact); the signer cert PINNED on the local artifact too; the
  FULL ladder 191/191 ALL GREEN + ROBOLECTRIC 113/0/0/3 on the final
  tree; the keystore file SHA-256 0eadc7c2...edec3948 EXACT; the
  LEGACY store password opens the store (the rotated offline
  Bolt-Keystore-Password.txt value FAILS keytool — verified again this
  round, the standing open question). THE PRISTINE BASELINE: the full
  ladder on the untouched beta91 tree read 190/190 (185 green in the
  first pass + 5 that need the Gradle dependency cache: the zxing /
  commonmark jar-reachability class a fresh sandbox always pays).
- THE CHAIN on wip/v1437: b22759c0 (the beta91 P3 base) -> 314ebc6e
  (P1+P2: the code + the behaviour probes) -> 74bc37ff (the P1 comment
  precision + the P3 handback) -> the final gate (rung #185 + the probe + the sweep
  + the version + the CHANGELOG + the records = a70ac74c, the tag's
  head) -> THE GREEN RUN {green_run} -> this records commit (the publish
  IDs + the trail above) — which follows the tag, as every round's does.

## (2) THE WORKING EVIDENCE

- THE RED INSTRUMENTS (two, both on the PRISTINE beta91 worktree — the
  head b22759c021; the transcript scripts/v1437b92/
  red_container_cookie_probe_beta92.txt, the counts from the
  transcript, never prose):
  (a) instant_load_probe_beta92.py — the static instrument: RED (16
      fails on a CLEAN beta91 checkout — a second worktree with an empty
      git status; 15 when the untracked RED-variant test file rides the
      worktree, because the probe's "the probes ride the tree" leg then
      reads ok) / GREEN on this tree.
  (b) ContainerCookieJarTest — the BEHAVIOUR instrument: the same
      Robolectric class, run against the beta91 CODE — 5 of 13 tests
      RED: "the __Secure-1PSID family is written ONCE ... but was:<2>"
      (the beta91 loop wrote the __Secure- family HOST-ONLY, twice);
      "the Domain-scoped __Secure- copy reaches the SIBLING subdomain"
      (it never did — the owner's symptom, reproduced); "a first-ever
      copy-open of a NEW id seeds: only the registry may resolve a dir"
      (the beta91 probe answered TRUE behind a guessed path);
      "registeredJarWithRows_answersTrue" + the suffixed-root test (the
      beta91 probe could NEVER find a real Chromium layout). On this
      tree: 15/15 GREEN.
- THE ROOT-CAUSE MAPS:
  (a) THE __Secure- SCOPE (P1): the live branch read
      `if (hostPrefix || securePrefix)` at BrowserActivity 11148 (the
      beta91 head) — every __Secure- copy host-only. __Host- REQUIRES
      host-only (Secure + Path=/ + no Domain); __Secure- requires only
      Secure. Google's __Secure-1PSID / 3PSID / 1PAPISID / 3PAPISID are
      Domain=.google.com; a host-only copy reaches one host only. THE
      TREE'S OWN OLDER RULE already had it right: expireCookies (the
      v1.3.52 machinery) splits `secureOnly` (__Secure- OR __Host-) from
      `hostOnly` (__Host- only) — the beta91 copy loop diverged from the
      repo's own law. The fix = `if (hostPrefix)`; __Secure- rides the
      EXISTING Domain=<base> leg (its Secure satisfies the prefix).
  (b) THE JAR-ON-DISK PROBE (P2): from Chromium's own source (the
      android_webview module, read at main and at the M119/M126 release
      tags): AwBrowserContextStore::CreateNewContext names a non-default
      profile's data dir `StrCat({"Profile ", NumberToString(number)})`
      — an auto-incremented creation-order counter (profile.counter,
      numbers never reused), NOT the profile name — and records name ->
      dir in the WebView registry file `<data dir>/pref_store` (the
      JsonPrefStore path since M115) under the list pref `profile.list`
      ([{"name": ..., "path": "Profile <n>"}]; entry keys "name"/"path");
      the jar is `Profile <n>/Cookies` (CookieManager::GetCookieStorePath).
      The beta91 probe guessed `bolt-container-N` under the root and
      under `Profiles/` — no Chromium layout ever looked like that, so
      the cross-restart clobber guard silently never armed (the brief's
      suspicion CONFIRMED, and stronger: the dir is NOT derivable from
      the id at all — the number is a counter). The probe's second
      defect, which the brief did not name: `file.length() > 0` never
      proved a non-empty jar — Chromium's cookie backend creates the
      Cookies SQLite file (schema and all) for a ZERO-cookie jar, so a
      Fresh container leaves a multi-KB file (AN INFERENCE this round, by
      honest label: the backend's table-init source was not fetched — the
      verified legs are SQLite's own behaviour, which the Robolectric
      fixture exercises: a zero-row schema-only file is multi-KB); fixing
      the path alone would therefore have risked the exact false positive
      the brief forbids (skipping a needed first seed). The probe now reads the registry ONLY, refuses any path
      that is not exactly "Profile <digits>" (a Default, an absolute or a
      traversing path never resolves), counts ROWS of the cookies table
      READ-ONLY, and answers FALSE on any doubt. The in-process seed-once
      leg stays the primary guard either way.
  (c) THE HANDBACK §3 PLACEHOLDERS (P3): build_handback_beta91.py's
      final loop iterated TRAIL only; the twenty S_* slices it had just
      computed were never substituted, and each fence closed on the
      placeholder line.
- THE SWEEP: repin_gates_1513 — the 238/beta91 -> 239/beta92 re-point,
  idempotent (the second run repins 0); the F-run family (test_v1512's
  own run + the nine members re-pointed at beta91) moves onto the beta92
  probe (the beta91 probe RETIRES behind it, the file stays as history);
  the dated re-points: test_v1512's G13 onto the beta92 scope law (the
  old pin had gone GREEN-VACUOUS — see §6).
- THE REVIEWS: the loop's passes over the code, the probes, the sweep,
  the records and the brief; the catches ride §6. The fresh full ladder
  re-ran on the final tree before the push.

## (3) THE FEATURE'S VERBATIM CODE (anchor-sliced from the live files — never hand-typed)

### BrowserActivity — THE SHARED COPY LOOP: the law (the doc block) (P1)
```java
{S_copyloop_doc}```

### BrowserActivity — the copy loop body (P1: only __Host- is host-only; the per-leg tally)
```java
{S_copyloop}```

### BrowserActivity — the per-thread attr tally (P1)
```java
{S_tally}```

### BrowserActivity — the open-time clone thread (the proving lines: once=1 + copy attrs) (P1)
```java
{S_clone_thread}```

### BrowserActivity — the retry leg's proving line (P1)
```java
{S_retry_line}```

### BrowserActivity — THE ON-DISK JAR PROBE + the registry resolver + the jar state (P2)
```java
{S_jarprobe}```

### BrowserActivity — expireCookies' prefix law (the tree's own older rule the copy loop now matches)
```java
{S_expirelaw}```

### ContainerCookieJarTest — the recording jar + the spec's domain-match (the probe's eyes)
```java
{S_t_reaches}```

### ContainerCookieJarTest — the P1 behaviour probes (the REAL copy loop)
```java
{S_t_p1}```

### ContainerCookieJarTest — the Chromium-shaped jar + registry fixtures
```java
{S_t_jar}```

### ContainerCookieJarTest — the P2 behaviour probes (the REAL jar probe)
```java
{S_t_p2}```

### SettingsHomeActivity — the precomputed key + the debounced watcher (beta91 P1)
```java
{S_entry_key}```

```java
{S_debounce}```

### SettingsHomeActivity — the recycled column + the font law (beta91 P1/P5)
```java
{S_pool}```

```java
{S_font}```

### TabsActivity — the ONE dot paint (beta91 P2)
```java
{S_dotpaint}```

### TabsActivity — the group-row bind (halo + dot, the rim retired) (beta91 P2)
```java
{S_groupbind}```

### TabsActivity — the card bind dot + the strip law completed (beta91 P2)
```java
{S_cardbind}```

### TabsActivity — applySelVisuals' retired rim slot (beta91 P2)
```java
{S_selvis}```

### TabsActivity — the open-my-group-first door (beta91 P3)
```java
{S_p3door}```

### Workspaces.kt — the full-fidelity Space + the v2 reader (beta91 P4)
```kotlin
{S_space}```

```kotlin
{S_v2reader}```

### Workspaces.kt — the live snapshot + the full-fidelity switch (beta91 P4)
```kotlin
{S_livesnap}```

```kotlin
{S_switchto}```

### WorkspacesActivity — the restore (groups + containers + home + active) (beta91 P4)
```kotlin
{S_doswitch}```

### BrowserActivity — the seed-once state machine (beta91 P6 — UNTOUCHED this round)
```java
{S_seedstate}```

### BrowserActivity — the open-time arms (the skip legs + the fresh discipline) (beta91 P6 — UNTOUCHED)
```java
{S_seedarms}```

### BrowserActivity — the gated clone + the conditional retry (beta91 P6)
```java
{S_clonegate}```

```java
{S_condretry}```

### BrowserActivity — the bounded seed-before-first-nav wait (beta91 P6 — UNTOUCHED)
```java
{S_await}```

### BrowserActivity — the settle-and-retry probe chain (beta91 P7)
```java
{S_probechain}```

## (4) THE PROOF INSTRUMENT

- rung #185 test_v1513 (sections A-F) wired after test_v1512 in
  release.sh; instant_load_probe_beta92 (RED 16 on the pristine beta91
  worktree — scripts/v1437b92/red_container_cookie_probe_beta92.txt);
  SimContainerJar (the house-style compile-and-run Sim: the beta92 law
  and the retired beta91 law fed the SAME input — a __Secure- copy
  Domain=<base> vs host-only; the registered jar TRUE, a schema-only
  jar FALSE, an unregistered name FALSE, the bad shapes refused);
  ContainerCookieJarTest (15 Robolectric behaviour probes over the REAL
  methods; the GREEN transcript + the RED variant ride
  scripts/v1437b92/). The beta90-91 round gates test_v1511 + test_v1512
  + test_v1460 re-ran GREEN on the fixed tree.

## (5) THE OWNER STEPS (the field read for the next log — RMX2020)

- THE CONTAINER READ (the owner's direct read; beta91 = RED, beta92 =
  GREEN): be signed in to Google in MAIN. Open "Copy of main" ->
  IMMEDIATELY open accounts.google.com or a Google sign-in site, then
  www.google.com: the session carries ACROSS the subdomains (no
  cookie-error loop). The DevLog reads "container seed once=1
  cookies=N hosts=M" then "container copy attrs domain=<N> hostonly=<M>"
  — hostonly is the SMALL count (the __Host- family only; Google's
  __Host-GAPS/GAPS class) and domain carries everything else. A
  hostonly= that swallows the __Secure- family (a big host-only count)
  names a build that is not this fix.
- THE CROSS-RESTART READ: use the container (stay signed in), kill the
  app from recents (a true process death), reopen, open "Copy of main"
  on the SAME container: the session survives and the log reads
  "container seed skip=jar-on-disk" (NOT "container seed once=1" after
  it). If instead the log reads "container jar probe=unreadable", THAT
  is the next corpse — the device's SQLite refusing Chromium's cookie
  file; "container jar probe=unregistered" means Chromium had not yet
  flushed its registry (a re-seed happens, as beta91 always did);
  "container jar probe=empty" means that container held no cookies
  (a first seed is the honest outcome).
- THE FRESH READ: "Fresh — an empty cookie jar" stays clean
  ("container seed once=1 fresh=1"), then a later "Copy of main" on
  that id seeds (the schema-only jar reads "container jar
  probe=empty" — the false positive the brief forbids, dead).

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES

- P2 — THE BRIEF'S FRAME WAS TOO NARROW (two findings):
  (1) the brief asked for "how a container id maps to its dir" and
      allowed "keep the probe conservative (return false)" if the
      mapping were not reliably resolvable. It is NOT resolvable from
      the id — Chromium's dir name is a creation-order counter — but it
      IS resolvable without the Profile API, from Chromium's own
      registry file. The fallback clause therefore did not need to
      trigger: the probe is real now, registry-driven, never a guess.
  (2) "Fix the probe to match reality" alone would have been
      UNSAFE: the brief did not name the file-length fallacy. With the
      path fixed and `length() > 0` kept, a previously-Fresh container
      (a multi-KB schema-only Cookies file) would read as a carried
      session and skip its needed first seed — exactly the false
      positive the brief calls WORSE. The criterion became row count.
- P1 — THE "MUST flow across ... youtube.com" PHRASING: the brief (and
  the first draft of my own comment) said the __Secure- copies "MUST
  flow across accounts.google.com / www.google.com / youtube.com".
  youtube.com is a DIFFERENT registrable domain: a Domain=.google.com
  cookie never reaches it by domain-match, and the copy loop only
  writes Domain=<base> for the bases in the visited-host set. What the
  fix restores is flow across the .google.com subdomains (accounts /
  www / the OAuth legs); a YouTube sign-in works through the
  accounts.google.com leg. The code comment states the precise law; the
  fix itself is exactly what the brief ordered.
- P1 — THE VACUOUS PINS: removing the securePrefix local left
  test_v1512's G13 ("the __Host-/__Secure- host-only split") and the
  retired beta91 probe's G12 GREEN — an unrelated expireCookies line
  still carries the `startsWith("__Secure-")` substring, so the "in BA"
  test could no longer see the copy loop's branch. A pin that cannot
  fail is not a pin: G13 is re-pointed dated onto the beta92 scope law.
- P3 — ROOT CAUSE OF THE PLACEHOLDERS: the beta91 builder's last loop
  was `for k, v in TRAIL.items()`; the twenty computed slices were
  never applied, and the template wrote the closing fence on the
  placeholder line. This builder substitutes every key and hard-fails
  on any survivor.
- THE SIGNING NOTE: the brief names the legacy store password's home
  as the offline "Bolt Signing Backup from ZAi" file; that file was not
  present in this sandbox's upload (only bolt.keystore + the rotated
  Bolt-Keystore-Password.txt rode it). The LEGACY value named in the
  session's own caveat opened the store; the rotated value failed
  keytool — the cert fingerprint (BC:D5:7E:B4...:8A:E4) and the keystore
  hash (0eadc7c2...edec3948) both EXACT before any signing.
- THE ENVIRONMENT (a fresh sandbox — a recipe gap, recorded):
  build.gradle wires the Aliyun Robolectric mirror ONLY when
  /home/z/my-project/robolectric-deps exists as a directory; a fresh
  sandbox does not have it, so the first testDebugUnitTest run fetched
  from Maven Central and died on HTTP 429 (all 15 probes "Failed to
  fetch maven artifact ... android-all-instrumented"). mkdir of that
  machine-local dir first, then the run fetches through the mirror.
  (MAINTAINER recipe #5 says "no manual step needed" — on a fresh
  sandbox the mkdir IS the step.) The same fresh sandbox pays the
  zxing/commonmark jar-reachability class until the first Gradle
  resolve populates the dependency cache (5 baseline gates).
- THE ROBOLECTRIC SHADOW LIMIT (so the next reader trusts the right
  thing): Robolectric 4.13's RoboCookieManager has NO notion of a
  Domain attribute — it keys a cookie by the setting URL's host and
  matches by endsWith (it even returns a subdomain's host-only cookie
  for the parent URL, which real Chromium never does). The P1 probes
  therefore assert on the LINES the real loop emits and evaluate their
  scope with the spec's own domain-match rule in the test; they do not
  read the shadow jar back. The P2 probes use a REAL SQLite file and a
  Chromium-shaped registry (no shadow involved).
- THE LOOP'S CATCHES (the round's own — each found by a review, fixed,
  and the fix re-verified):
  * a Java scoping slip (the registry read's offset declared inside its
    try — javac named it);
  * a four-state jar read whose first draft collapsed "no file" and
    "unreadable" into one reason (fixed so each reason word is real);
  * a test fixture that put a __Host- cookie on three hosts (impossible
    — host-only) in the Sim, and a name/attribute locator one character
    late (twice — the Sim, then the Robolectric test);
  * a vacuous thread-isolation assertion (both threads copied the same
    set — now the other thread copies an empty set);
  * THE BUILDER'S OWN FIRST RUN: a RUNAWAY slice — an end anchor with
    the wrong indent matched a `try {` THREE HUNDRED lines below its
    start and 20 KB of unrelated code rode §3 green; slices are BOUNDED
    now (the bound set from a report of every slice's size), and a
    slice that stops mid-line (it glued its closing fence to the last
    code line) is newline-terminated by the slicer;
  * THE SWEEP'S OWN CATCH: the dated G13 re-point's first literal lost
    the gate's backslashes — the sweep ran "idempotent" (0 on the
    second run) while applying NOTHING; caught by READING the gate
    after the sweep, never by the count alone. The same read found SIX
    rungs (test_v1506..1509, test_v1510, test_v1511) whose failure
    messages still named the beta90/beta91 instrument while running the
    current probe (the beta91 sweep had re-pointed only some wrap
    shapes) — every label shape is re-pointed now, so a failure names
    the instrument that actually ran;
  * a probe pin that quoted a comment line by its indentation (one
    character off) — pins quote the code, so the code was re-read and
    the pin written against it;
  * the P1 comment's youtube.com imprecision (above) and a dropped
    dedup sentence in the doc block (restored).
- THE HONEST LIMITS: P2's device leg is NOT device-verified here (no
  device/emulator in this sandbox): the registry layout is read from
  Chromium's source and pinned by the owner's own cache-guard line
  ("Profile 2=..." is a real directory name on the RMX2020), and the
  probe is exercised on a real SQLite file under Robolectric; what only
  the field can answer is whether the DEVICE's SQLite opens Chromium's
  cookie file read-only while WebView holds it — a "no" lands as
  "container jar probe=unreadable" and costs only the beta91 behaviour
  (re-seed), never a false skip. The copy loop still widens a HOST-ONLY
  __Secure- cookie of main to Domain=<base> in the container (the same
  treatment every ordinary name always got — unavoidable: the public
  getCookie does not expose scope). The mid-flow ban and the other
  beta91 limits (HANDBACK beta91 edition §6) stand unchanged.

## (7) THE ROADMAP

- THE STABLE v1.4.37 ROUND: the owner's two reads above (the
  cross-subdomain sign-in + the cross-restart survival); any
  "probe=unreadable" line decides the jar probe's device class; then
  the stable (the About array's first 1.4.37 entries — the STABLE-ONLY
  law's own completion; main moves at the stable merge).
- The two standing owner decisions (the .so ABI set — 81,572 B; the
  git-history purge at c8cf8a0) + the store-password rotation question
  (the LEGACY password opens the store; the rotated offline value fails
  keytool — verified again this round; the offline backup file itself
  should be re-issued to match whichever value the owner means).
- The warm-cache round; the OfflinePages batch; the next feel reads
  ride the owner's field log.
- MAINTAINER size: the beta89 record moved to the archive before the
  tag (the live file 59,589 B at the tag), and the publish trail pushed
  the live file past 60 KB again — the beta90 record moved at this
  records commit (the live file back under the 60,000 B law test_v1505
  C1 pins; beta91 + beta92 ride live, the stub lines stay). The beta91
  records note "the next round moves beta89" is thus served TWICE. A
  slice that spans TWO records (the move's first cut took beta90 AND
  beta91) was caught by reading the headings after the edit — the
  archive now carries beta89 + beta90 full records, no more.
"""

out = HANDBACK
for k, v in list(S.items()) + list(TRAIL.items()):
    out = out.replace("{" + k + "}", v)

# ---- THE SELF-CHECK: a handback that cannot show its code does not ship ----
left = re.findall(r"\{S_\w+\}", out)
if left:
    sys.exit("HANDBACK: unfilled slice placeholders: %s" % sorted(set(left)))
left = [k for k in list(S) + list(TRAIL) if "{" + k + "}" in out]
if left:
    sys.exit("HANDBACK: unfilled placeholders: %s" % left)
if re.search(r"\{[a-z_]+\}", out):
    sys.exit("HANDBACK: an unknown {token} survived")
if out.count("{S_") or "```" not in out:
    sys.exit("HANDBACK: the placeholder class is back / no fences")
fences = [l for l in out.split("\n") if l.startswith("```")]
if len(fences) % 2:
    sys.exit("HANDBACK: unbalanced code fences (%d)" % len(fences))
for l in fences:
    if l != "```java" and l != "```kotlin" and l != "```":
        sys.exit("HANDBACK: malformed fence line: %r" % l)
# THE PENDING GUARD looks at the TRAIL VALUES, never at the whole output:
# the seed state machine's SEED_PENDING constants legitimately ride the
# code slices (the first form of this guard could never have produced a
# final build — it matched the constant). A PENDING trail value is the
# pre-tag build only.
_pending = [k for k, v in TRAIL.items() if "PENDING" in v]
if _pending and "--allow-pending" not in sys.argv:
    sys.exit("HANDBACK: PENDING trail values %s (pass --allow-pending only "
             "for the pre-tag build)" % _pending)
open(os.path.join(ROOT, "HANDBACK.md"), "w", encoding="utf8").write(out)
print("HANDBACK.md written (%d bytes, %d slices, %d fences — all placeholders filled)"
      % (len(out.encode("utf8")), len(S), len(fences)))
