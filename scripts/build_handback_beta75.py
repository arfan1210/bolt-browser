#!/usr/bin/env python3
"""build_handback_beta75.py — compose HANDBACK.md for the v1.4.37-beta75
round with the verbatim code ANCHOR-SLICED from the live files (the
beta50 law: hand-typed code sections retired; the review channel
carries readable code extracted from the tree itself)."""
BA = open("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java",
          encoding="utf8").read()
TAB = open("app/src/main/java/com/bolt/browser/core/Tab.java",
           encoding="utf8").read()


def slice_between(src, start, end, include_end=False):
    i = src.find(start)
    assert i >= 0, "anchor missing: %r" % start[:60]
    j = src.find(end, i + len(start))
    assert j >= 0, "end anchor missing: %r" % end[:60]
    return src[i:j + (len(end) if include_end else 0)]


# ---- T1a: the plain overlay (the consumption retired) ----
plain_overlay = slice_between(
    BA,
    "            edgeNavView = new View(this);",
    "            int idx = flRoot.indexOfChild(flContent) + 1;",
    include_end=True)

# ---- T1b: the observer fields ----
obs_fields = slice_between(
    BA,
    "    // v1.4.37-beta75 (T1) — THE EDGE-NAV OBSERVER's own gesture state",
    "    private boolean enHorizontal = false, enLeftEdge = false;",
    include_end=True)

# ---- T1c: the observer + the z-faithful hit test ----
observer = slice_between(
    BA,
    "    /** v1.4.37-beta75 (T1) — THE EDGE-NAV OBSERVE-ON-DOWN leg:",
    "    /** the exclusion request for both edge bands",
    include_end=False)

# ---- T1d: the dispatch observer block ----
dispatch = slice_between(
    BA,
    "            // v1.4.37-beta75 (T1) — THE EDGE-NAV OBSERVE-ON-DOWN /",
    "        } catch (Throwable ignored) {}\n        return super.dispatchTouchEvent(e);",
    include_end=True)

# ---- T2a: the Tab field ----
hopfield = slice_between(
    TAB,
    "    /** v1.4.37-beta75 (T2) — THE REDIRECT-BAR CONSOLIDATION's own flag:",
    "    public boolean uxBarHop = false;",
    include_end=True)

# ---- T2b: the detector ----
detector = slice_between(
    BA,
    "                        // v1.4.37-beta75 (T2) — THE REDIRECT-HOP DETECTOR",
    "                        } catch (Throwable ignored) {}",
    include_end=True)

# ---- T2c: the onPageStarted show-site gate ----
showsite = slice_between(
    BA,
    "            // v1.4.37-beta75 (T2) — THE REDIRECT-BAR CONSOLIDATION: a",
    "            // v1.4.35 — THE WATCHDOG ARMS",
    include_end=False)

# ---- T2d: barVisualHidden ----
barhidden = slice_between(
    BA,
    "    /** v1.4.37-beta75 (T2) — is the loading indicator CURRENTLY hidden?",
    "            return vProgress.getVisibility() != View.VISIBLE;\n"
    "        } catch (Throwable th) {\n"
    "            return false;\n"
    "        }\n    }",
    include_end=True)

# ---- T2e: the progress-door gate ----
progressdoor = slice_between(
    BA,
    "                // v1.4.37-beta75 (T2) — the redirect-hop consolidation",
    "                // v1.4.37-beta15 (P8) — THE LOAD-PATH DIET",
    include_end=False)

# ---- T3a: the bases field ----
basesfield = slice_between(
    BA,
    "    /** v1.4.37-beta75 (T3) — the bases of every origin preconnected this",
    "            new java.util.HashSet<String>();",
    include_end=True)

# ---- T3b: the SERP method ----
serp = slice_between(
    BA,
    "    /** v1.4.37-beta75 (T3) — THE SEARCH-RESULT PRECONNECT (Via parity):",
    "    protected void showOmnibox() {",
    include_end=False)

# ---- T3c: the commit hook ----
commithook = slice_between(
    BA,
    "            // v1.4.37-beta75 (T3) — THE SEARCH-RESULT PRECONNECT: the SERP",
    "            try { specPreconnectSerp(view, url); } catch (Throwable ignored) {}",
    include_end=True)

# ---- T3d: the hit line ----
hitline = slice_between(
    BA,
    "                    // v1.4.37-beta75 (T3) — THE PRECONNECT HIT LINE: a",
    "                    } catch (Throwable ignored) {}",
    include_end=True)

HB = []
HB.append("""# HANDBACK.md — v1.4.37-beta75 (the brain's review channel)

THE EDGE-NAV TAP FIX + THE REDIRECT-BAR CONSOLIDATION + THE PRECONNECT
PROBE ROUND (the brain's beta75 brief, MAINTAINER b6abf28; the owner's
beta73/74 field log: the touch dispatch drop ANCHORED — 'touch drop
host=qwen.ai kb=0 load=done renderer=idle clickable=1 fling=0 pon=0
downToClick=-1' x3 + 'edgeNav down=1 side=left x=33 band=37' = the
edgeNav OnTouchListener RETURNED TRUE on DOWN within the 22dp band,
consuming edge taps so the WebView never saw the DOWN; the DOUBLE-LOAD:
"a lot of sites' loading bar occurs twice; I count after the 2nd" — the
qwen auth chain (4.65 s between the hops) + the youtube www->m swap, NOT
a Bolt reload; the perf tail: the page's OWN CDN resources
(hscicdn/alicdn/gstatic) + the main HTML server response — network-bound,
NOT ads). THE LOOP LAW governed the whole round: plan -> produce from
the live tree + MAINTAINER + HANDBACK + the field log + the prompt ->
review -> re-review -> 3 consecutive clean reviews before every push and
the publish; the round's catches ride section 6.

## (1) VERSION / IDs

- versionCode 222 / "1.4.37-beta75", read back from inside the
  ANONYMOUSLY-downloaded published APK (aapt2 badging:
  versionCode='222' versionName='1.4.37-beta75').
- APK 2,695,428 B (the 3,000,000 B law), md5
  40ab38bab5421826ac3dff9e2d0cc69b — matched across the built APK, the
  staged download/ copy, BOTH repos' published assets AND the anonymous
  live download (the pipeline's own download-back verify + the anonymous
  re-download).
- SOURCE release id 496983739, RELEASES release id 496983934 —
  prerelease=true on BOTH (the pipeline's own PATCH leg; re-verified
  authenticated after the publish), the asset name
  Bolt-v1.4.37-beta75.apk (23 chars — the 256-char law).
- /latest stays v1.4.36 on BOTH (verified authenticated post-publish);
  main UNMOVED (the owner's 3db4439 at the tip).
- The tag v1.4.37-beta75 at the wip P2 head b0de4af1 exactly
  (code-tree-identical — no doc riders after P2), pushed BEFORE the
  release creation (the stage stamps: gates smoke build tag stage pubsrc
  pubrel — the tag leg precedes pubsrc/pubrel).
- cert bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (keytool-verified FIRST — the LEGACY store password opened the store
  the TWENTY-FIRST straight round; the rotated offline file value stays
  STALE; the CERT fingerprint is the invariant; apksigner-verified on
  the built APK before the publish).
- The chain: f0a8fe0d (CHANGELOG FIRST) + 63448cdf (P1 the code, the
  compile leg GREEN before the push) + b0de4af1 (P2 the infra: rung
  #167 + the probe + the sweep + the dated re-points + the wiring + the
  transcripts) + this handback commit.
- The FULL 167-rung ladder ALL GREEN (rung #167 = test_v1496, counted
  from the run_gates extraction — 166 live before; the transcript
  scripts/v1437b34/ladder_167.txt, the sliced three-chunk run) + the
  Robolectric suite 98/0/3 (scripts/v1437b34/robolectric.txt WITH the
  test-results XML counts line — the beta74 baseline held; the round
  added NO Robolectric test: the fixes are probe-instrumented) +
  release.sh exit 0 through one propagation-lag resume (the /latest
  verification assert fired minutes after the prerelease PATCH — the
  live state was already correct; the stage-stamp resume re-verified ->
  exit 0; named in section 6f).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

T1's ground truth (verified BEFORE any edit): the owner's log pair —
'touch drop ... pon=0' (the input NEVER dispatched to the page — the
TRUE dispatch drop, distinct from beta73's keyboard-open pon=1 synth
class beta74 fixed) + 'edgeNav down=1 side=left x=33 band=37' — decodes
exactly as the brief read it: the overlay's anonymous OnTouchListener
(BrowserActivity L3248-3278) computed `tracking = downX <= edge ||
downX >= width - edge` and `return tracking` — TRUE for every in-band
DOWN, consuming the whole 22dp band; the WebView never received the
DOWN, no click, the owner retried. The fix is the brief's own law
verbatim (the toolbar-swipe's ACTIVITY-LEVEL observe pattern, L3568+) —
plus the z-faithful arm gate the brief's one-liner did not name
(section 6.1: an unguarded activity-level arm would steal horizontal
drags from the chrome bars + every in-window sheet).

T2's ground truth: the double-load is per-hop bar re-show — the
qwen chain reads '10:00:32 src=link start=196, then 10:00:37 src=link
start=661' (BOTH hops src=link — the src alone cannot discriminate a
redirect from a user tap; the NO-USER-DOWN gate is the discriminator,
section 6.2). The bar's show sites: onPageStarted's width+VISIBLE+spark
stub + onProgressChanged's VISIBLE re-assert — both gated.

T3's ground truth: no SERP preconnect existed (the beta65 engine leg
warms only the engine origin); the preconnect API machinery
(WebViewFeature.PRECONNECT + ProfileStore + Profile.preconnect) was
already proven on this tree by the beta65 leg — reused untouched.

## (3) THE VERBATIM FINAL CODE (anchor-sliced from the live file)

### T1a — THE PLAIN OVERLAY (the touch consumption RETIRED)

```java
""" + plain_overlay + """
```

### T1b — THE OBSERVER FIELDS

```java
""" + obs_fields + """
```

### T1c — THE OBSERVER + THE Z-FAITHFUL HIT TEST (edgeNavObserveDown / edgeNavOwnsPoint)

```java
""" + observer + """
```

### T1d — THE DISPATCH OBSERVER (observe-on-DOWN / intercept-on-MOVE)

```java
""" + dispatch + """
```

### T2a — THE TAB FIELD (uxBarHop)

```java
""" + hopfield + """
```

### T2b — THE REDIRECT-HOP DETECTOR (inside the nav reset, after the attribution ladder)

```java
""" + detector + """
```

### T2c — THE onPageStarted SHOW-SITE GATE (the GONE->VISIBLE rule)

```java
""" + showsite + """
```

### T2d — barVisualHidden (Volt reads the sparkline)

```java
""" + barhidden + """
```

### T2e — THE onProgressChanged SHOW-SITE GATE

```java
""" + progressdoor + """
```

### T3a — THE BASES SET

```java
""" + basesfield + """
```

### T3b — THE SERP PRECONNECT (specPreconnectSerp)

```java
""" + serp + """
```

### T3c — THE COMMIT HOOK (onPageCommitVisible)

```java
""" + commithook + """
```

### T3d — THE HIT LINE (onPageStarted, after touchDropNoteNav)

```java
""" + hitline + """
```

## (4) THE RED->GREEN PROBE OUTPUT

scripts/instant_load_probe_beta75.py — RED exit-1-by-design on the
pristine beta74 worktree (the tag v1.4.37-beta74 = 3b3e5d6b via
`git worktree add`): **28 failures** — the overlay still consumes
('return tracking;' present, no observer, no z-faithful test, no
intercept), no redirect-hop detector, no show-site gates, no SERP
preconnect, no hit line, the version pins 221/beta74, the wiring
absent. The transcript rides scripts/v1437b34/red_instant_load_probe.txt
(the tail: the version-pin failures + `exit=1`).

GREEN on this tree (ALL GREEN): the static pins + THE DISPATCH-POLICY
SIM (node, both eras modeled from the live-Java markers — the beta74
world CONSUMES the edge-band tap: pon=0 clickN=0, the drop line's own
class; the beta75 world delivers it: pon=1 clickN=1 — clean SILENT, the
drop line STOPS for the class; the center tap byte-identical both eras;
the edge swipe COMMITS back both eras + the beta75 intercept pushed
exactly one synthetic CANCEL) + THE REDIRECT-HOP TRUTH TABLE (the
owner's own numbers: the qwen auth chain 4650 ms src=link same-base ->
HOP; the youtube www->m 400 ms src=none -> HOP; the idp auth hop ->
HOP; the freebuff restore->tap (minutes + a user DOWN) -> no-hop; the
rapid second tap (a DOWN between) -> no-hop; the omnibox typed nav ->
no-hop; the cross-base non-auth hop -> no-hop; the 30 s same-base
auto-nav -> no-hop; the show-site gate: a flagged hop with a hidden bar
does NOT re-show) + THE SERP EXTRACTION SIM (node, the REAL assembled
extraction JS over a mock SERP DOM: the /url?q= form decoded, the
engine's own host skipped, the insecure http form skipped, the
duplicate host deduped — exactly the five expected distinct external
hosts) + node --check on the REAL assembled extraction JS (the standing
beta48 syntax law).

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

- THE EDGE-TAP TEST (field ask #1): tap the qwen chat menu/input at the
  LEFT EDGE (the owner's own x=33 < band=37 case) — it CLICKS FIRST TRY
  now. The deciding lines: the 'touch drop ... clickable=1 pon=0
  downToClick=-1' line STOPS for edge-band taps (the dispatch-drop
  class dies); 'edgeNav down=1 side=left x= band=' + 'edgeNav arm=1
  door=bolt side=' still ride (the observer arms — the gesture still
  exists); an edge-band horizontal SWIPE still commits back
  ('edgeNav commit=back' — no regression); a center tap stays
  byte-identical.
- THE REDIRECT-BAR TEST (field ask #2): the qwen auth round trip + the
  youtube www->m load read as ONE bar (the GONE->VISIBLE re-show
  suppressed for the flagged hop; the per-hop 'load bar' + 'ux nav'
  measurement lines still emit — the diag stays honest). The freebuff
  restore->tap class keeps its two bars (a user DOWN between — two
  logical loads).
- THE PRECONNECT READ: on a Google search commit — 'spec preconnect
  serp top=<n> hosts=<bases>' + the per-origin 'spec preconnect
  host=<origin> api=1' lines; on tapping a warmed result — 'spec
  preconnect hit host=<base>' — the ux-nav line's tap->commit deltas
  for hit vs non-hit taps carry the win's proof (claim it only if the
  log proves the delta; the DNS+TLS setup rides inside tap->commit,
  the honest measurable proxy).
- The frozen set reads unchanged: 'dark e2 host= engine=algdark' per
  nav, the load-bar lines, the 'ux tail' breakdown, 'adprobe
  blocked=2/2', fpsAvg>=55.

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

1. **THE Z-FAITHFUL ARM GATE (the round's material extension beyond
   the brief's letter)**: the brief's "let the touch fall through" at
   the ACTIVITY level, ungated, would have armed on EVERY in-band DOWN
   in the window — including downs on the chrome bars, the FAB and
   every in-window sheet, where a horizontal MOVE past slop would then
   push ACTION_CANCEL and STEAL the gesture (the toolbar-swipe's own
   territory + the sheets). The old overlay never received those downs
   (views above it in z owned them); the fix arms ONLY where the old
   overlay was hit-tested (edgeNavOwnsPoint: no view above the overlay
   in flRoot contains the point, translation-aware, the
   inChromeBarRect convention). The named conservative corner: a
   non-consuming full-screen layer above the overlay would not have
   taken the touch in the old world either, but the z-scan skips arming
   there — the swipe does not arm in that corner (the tap falls through
   either way — the fix's own guarantee).
2. **THE DETECTOR'S TWO EXTRA GATES**: the brief named the window +
   the host family; the implementation required two more gates the
   owner's own log demanded — (a) NO USER DOWN between the hops (the
   qwen chain's BOTH hops read src=link — the src alone cannot tell a
   redirect from a rapid second tap; the fresh-DOWN discriminator keeps
   the second tap's bar) and (b) the src gate (none|link only — a
   typed/restore/tap nav NEVER consolidates). The window anchors on
   max(start, commit) — commit alone (the brief's phrase) misses the
   pure www->m redirect whose first hop never commits; 6 s covers the
   qwen chain's 4.65 s.
3. **THE "DNS+TLS ms" LOG — THE HONEST PROXY**: the renderer's own
   connection-setup timing is not visible from Java; the hit line +
   the ux-nav tap->commit deltas carry the measurable proof (the
   connection setup rides inside tap->commit) — the same honest-proxy
   class as the beta74 slowest= holder, named in the code's own
   comment and the CHANGELOG.
4. **THE RE-ENTRANCE SCARE, INVESTIGATED AND REFUTED (the loop's own
   self-refutation, on the record)**: the synthetic ACTION_CANCEL
   pushed through super.dispatchTouchEvent does NOT re-enter the
   activity's dispatchTouchEvent override — super dispatches to the
   VIEW TREE only (the toolbar-swipe's 30-beta precedent; the initial
   fear was a fresh re-entrance bug). Recorded so the next round does
   not re-investigate it.
5. **The bar width-reset residual (named, not fixed)**: a redirect hop
   whose bar is STILL SHOWING keeps updating — the width legitimately
   resets (the new hop's progress is honestly 0%) — one continuous
   bar; the suppression only kills the GONE->VISIBLE flash. Via's own
   indicator resets per hop too.
6. **The loop's catches (the paper trail)**:
   (a) beta75_edits.py's first run died at its own post-verify count
       ('edgeNav down=1 side=' counted 2 — the new overlay comment
       QUOTES the field-log line; the assertion tightened to the code
       literal; the files restored + the script re-run cleanly).
   (b) THE HEREDOC MANGELING CORPSE (new, named for the tool
       discipline): a bash heredoc corrupted the bracketed selector
       text in transit ('a[href]' landed as damaged text — the edit
       script wrote the broken form into the Java source; the compile
       probe + the extraction sim caught it; the fix rode the
       Edit/Write tools which proved reliable for bracketed text) +
       the python raw-string double-escape regex error + THE
       MULTIEDIT SEQUENTIAL-OVERLAP CORPSE (the beta41 class again —
       two truth-table edits overlapped into a joined statement line;
       repaired with single Edits).
   (c) the probe's own first GREEN was FALSE (the harness never
       printed the IIFE's return — console.log added) + the
       truth-table harness passed oStart=0 against a guard reading
       oStart > 0 (the absolute-uptime BASE re-cut) + the extraction
       regex truncated at the first ');' inside the JS body
       (re-anchored on the evaluateJavascript call) + the /url?q=
       parser bug (split('url=') never matches the '/url?q=' shape —
       re-cut to the regex match form; the mock-anchors sim caught
       it).
   (d) the dated re-points the ladder named in-round: test_v1398's
       three UA-heal seg windows widened (12600->17000, 4600->5400 x2
       — the detector + the hit line rode onPageStarted's head, the
       SERP hook rode the commit door's head; the UA heal unchanged)
       + test_v1450's DOWN-line pin re-pointed to the observer's
       shape (the overlay class retired; edgeNavObserveDown carries
       the same 'String side = downX <= edgeD ? "left"' local
       computation — the in-band-only law unchanged).
   (e) the android-all jar: the aliyun mirror 404'd the artifact;
       /tmp/my-project/robolectric-deps (the PolarFS mirror, the
       beta67 find) held the exact 150,646,262 B jar — restored into
       the workspace layout; the suite read 98/0/3.
   (f) the /latest PROPAGATION LAG at the release's final
       verification: the assert fired minutes after the prerelease
       PATCH (the endpoint served the stale answer); the live state
       was ALREADY correct (both repos prerelease=True, /latest
       v1.4.36 — re-verified authenticated); the stage-stamp resume
       re-ran the verification -> release.sh exit 0. The named
       candidate for the diagnostics round: the verification leg
       could retry once on a stale /latest answer before failing a
       clean publish.
   (g) the recycle set paid again: the stale .gradle-home transforms
       (rm + regen), the local main ref fetch, the LEGACY-password
       keytool FIRST verification (the 21st straight round), the
       .ghtoken BASE staging, local.properties with the REAL password
       BEFORE the first push (the beta50 law).

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta76 (the brain's call, the field read decides): the network-tail
  lever FROM THE PRECONNECT DATA (the tap->commit deltas on hit vs
  non-hit taps; the honest win claim) + the network-bound tail's
  remaining levers; THE BATCH-SELECTION UX (the owner's standing ask:
  downloads multi-select, the settings darkening/desktop per-site
  batch); the element picker; the diagnostics round (version-stamp +
  the sweep-docstring chain + the chain-debt doubles + the
  dual-python deps + the /latest retry candidate).
- THE E2-era watch items (carried): the wrong-verdict heal on a fresh
  host; the beta74 repair's double-click residue class.
""")

open("HANDBACK.md", "w", encoding="utf8").write("\n".join(HB))
print("HANDBACK.md written: %d chars" % len("\n".join(HB)))
