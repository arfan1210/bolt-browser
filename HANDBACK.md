# HANDBACK.md — v1.4.37-beta58 (the brain's review channel)

ONE COHERENT BUG (the brain's beta58 brief, MAINTAINER 966a39f; the
owner's 12-21 13:40 beta57 log: chess.com STILL inverts its default
dark to BRIGHT; the Play Store shows white shadows/masks under the
forced inversion; Via-like grey depth wanted — the grey-depth + shadow
damping design rides the beta59 queue, the brain's own scoping). THE
ROOT — THE CACHE-LIGHT SETTLE-BYPASS + THE PRE-VETO FAMILY BLIND SPOT:
chess.com's verdict reads CACHE LIGHT (its earlier documents were
probed pre-theme light), so beta57's settle — which lives ONLY in the
cached-native-dark branch — NEVER RUNS for it; the cached-light branch's
immediate force + the 2.5 s force-hold re-probe read darkIsNowJs,
whose LIGHT-VETO (lw>=4&&lw>dw over the bright board, g=lt — the theme
lives on a wrapper, not html/body grounds) returned '0' BEFORE the
applied-theme family ever ran: the site's own dark was INVISIBLE to the
verdict, Bolt's sheet sat over it = DOUBLE-INVERT = BRIGHT, and the
force-hold held (isDarkNow=0 vp=d0l8x0glt — the owner's log,
13:40:50.916). The fix is ONE law — THE APPLIED-THEME CONSULT: in
darkIsNowJs, the APPLIED-DARK-THEME signals (computed color-scheme:dark;
the six html theme attrs data-theme/data-mode/data-color-mode/
data-theme-mode/data-color-scheme/color-scheme; the bare html dark
attr; the html dark class family) ride BETWEEN the dw-win and the
viewport light-veto — an applied dark theme outranks a light CONTENT
island (the board) -> native-dark in BOTH cache paths (every door
reads the one verdict function). The meta theme-color stays AFTER the
veto (cricinfo/anonymous-github are meta-only). No regression may
touch beta41-57 (the frozen set). The grey-depth + shadow damping rides
beta59 (the brain's design law); the TC icon sync beta60; speed beta61;
the element-picker beta62.

## (1) VERSION / IDs

PUBLISHED (v1.4.37-beta58, 2026-12-21): SOURCE release id 490924452 +
RELEASES release id 490924668, prerelease=true BOTH (PATCHED by the
pipeline + re-verified authenticated); /latest reads v1.4.36 on BOTH
repos (re-verified authenticated post-publish — the beta law held);
main UNMOVED f60b4f0. APK 2,647,300 B (the 3,000,000 B law), md5
5a1d88dc15c77a02220b14525f59ff4e, cert bcd57eb4...8ae4
apksigner-verified on the staged artifact (keytool-verified FIRST with
the LEGACY store password — the rotated value in the offline file is
STALE the FOURTH round running); vc205/1.4.37-beta58 read back from
INSIDE the APK (aapt). release.sh exit 0 end-to-end in ONE natural run
(after ONE secret-gate kill — see (6) THE SECRET HYGIENE SWEEP — the
only re-invocation of the round; the ladder, the smoke, the build, the
tag, the dual publish and the verifies then rode the single pass); the
full 144-rung ladder 0 failures (rung #119 = test_v1478 the new gate);
Robolectric 97/0/3 (the CanvasPairTest Assume-skips). Both
download-backs md5-matched; both assets downloaded ANONYMOUSLY and
matched. THE TAG v1.4.37-beta58 at c185793 (the wip release tree) — the
tag pushed at the wip head BEFORE the release creation (the beta56
tag-at-main lesson stays closed; ls-remote verified after the publish).

THE CHAIN: 6665c9f (THE CHANGELOG FIRST — the standing law) + f18197c
(P1 the fix: the applied-theme consult + the probe + the exact-anchor
edit script; the compile leg green before the push) + 273b9e2 (P2 the
infra: rung #119 + the standing sweep (151 files, idempotence
verified — the second run repins 0) + the version pins + the About
entry + the beta48 fs probe's A4 re-point caught by the local full-
ladder pre-pass) + c185793 (THE SECRET HYGIENE SWEEP — the beta39
bd1d86d precedent class: the secret gate caught the CHANGELOG-first
commit's own keytool-verification note carrying the store-password
LITERAL; scrubbed to the pointer form, the release re-ran clean) + this
handback commit.

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

THE BRAIN'S ROOT — CONFIRMED live, from the owner's own log: 13:40:43.644
'dark seed host=www.chess.com reason=cache-light' -> 13:40:44.962 'dark
commit-pass www.chess.com (cache light)' -> 13:40:50.916 'dark
force-hold www.chess.com isDarkNow=0 vp=d0l8x0glt' — the cache-LIGHT
branch took the immediate force (beta57's settle never arms for it: the
settle lives only in the cached-native-dark branch, the beta57 §6.1
shape), and the 2.5 s late re-probe read '0' through the light-veto:
the bright board covered the viewport (l=8), the wrapper theme left
html/body grounds light (g=lt), so the veto fired BEFORE the capability
family — the applied theme was never consulted and the force-hold KEPT
the sheet over the site's own dark. THE FIX: ONE edit in
MediaHook.darkIsNowJs — the capability family MOVED from after the
light-veto to between the dw-win and the veto; the blocks moved WHOLE
(one attrs list in the function; the old post-veto copies retired), so
the ONLY behavioral delta is exactly the light-island-with-applied-
theme class (every previously-'1' case keeps its verdict); BrowserActivity
is byte-untouched (the settle, the cached-light immediate force, the
late-flip/force-hold machinery all unchanged); darkPreseedJs is
byte-untouched (at doc-start the theme has not landed yet — the
pre-theme race lives in the commit/post-commit world); darkSpaProbeJs
embeds darkIsNowJs by Java reference so the SPA route re-decide
inherits the consult for free; the TC arm (darkSmartJs's true-color
family) untouched.

THE ONE HONEST GAP (named): the brain's live-web read of chess.com's
wrapper theme (the html-level color-scheme/data-theme dark signals) is
sandbox-UNVERIFIABLE here — Cloudflare challenges the sandbox fetch
(the beta46 note says cricinfo was the same class: Akamai-blocked,
named honestly). The probe models the whole signal class (the attrs +
the computed colorScheme + the html class + the bare dark attr); the
DEVICE proving line below decides on the real site. If chess.com's
theme rides NO html-level signal of the family (a pure wrapper-div
theme), the family never fires and the corpse stays — that failure
mode is named here so the next round reads it in the log.

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor slicing)

### 3a. The whole edited ladder — the vp diag, the dw-win, THE APPLIED-THEME FAMILY, the veto, the meta

                + "try{window.__boltDkVp='d'+dw+'l'+lw+'x'+xw+'g'+gd;}catch(e){}"
                + "if(dw>=4&&dw>lw)return '1';"
                // v1.4.37-beta58 — THE APPLIED-DARK-THEME CONSULT (the
                // brain's beta58 brief, MAINTAINER 966a39f; the owner's
                // 12-21 13:40 beta57 log: chess.com reads cache-light, so
                // the settle never armed and the force-hold re-probe kept
                // reading the veto below — the bright board covered the
                // viewport, the wrapper theme left the html/body grounds
                // light (g=lt), and the light-veto returned '0' BEFORE
                // the applied-theme family ever ran: the site's own dark
                // was INVISIBLE to the verdict and Bolt's sheet sat over
                // it = DOUBLE-INVERT = BRIGHT. THE LAW: the applied-theme
                // family (the computed color-scheme:dark token, the html
                // theme attrs, the bare dark attr, the html dark class)
                // rides BEFORE the viewport light-veto — an APPLIED dark
                // theme outranks a light CONTENT island (the board) ->
                // native-dark, in BOTH cache paths (the verdict function
                // is what every door reads). The dw branch above still
                // wins first (a dark viewport never needs the family —
                // the youtube guard); the veto below still guards the
                // NO-applied-theme light page (cricinfo's color-scheme
                // reads light, no dark attrs); the meta stays AFTER the
                // veto (the meta-only anonymous-github class). The blocks
                // moved WHOLE — one attrs list, the old post-veto copies
                // retired, no family drift.
                + "try{var sch=getComputedStyle(document.documentElement).colorScheme||'';"
                + "if(/^\\s*dark\\b/i.test(sch))return '1';}catch(x){}"
                // the html theme-attr consult (moved with the family —
                // the same six attrs the seed guard and the SPA probe
                // read: the doors speak the SAME family, now also in the
                // same order relative to their own vetoes)
                + "try{var h=document.documentElement;"
                + "var attrs=['data-theme','data-mode','data-color-mode','data-theme-mode','data-color-scheme','color-scheme'];"
                + "for(var a2=0;a2<attrs.length;a2++){var v=h.getAttribute(attrs[a2])||'';"
                + "if(/(^|[^a-z])dark([^a-z]|$)/i.test(v))return '1';}"
                + "if(h.hasAttribute('dark'))return '1';"
                + "var hc=(h.className||'')+' '+(h.getAttribute('data-color-mode')||'');"
                + "if(/(^|\\s)(dark|theme-dark|dark-mode|night|nightmode)(\\s|$)/i.test(hc))return '1';}catch(x){}"
                // v1.4.37-beta56 — THE GROUNDS-AWARE VETO: a LIGHT visible
                // majority over DARK grounds is a light CONTENT ISLAND (the
                // chess.com corpse: the bright board is legitimate content
                // on a native-dark page — the beta48 veto force-inverted the
                // native-dark UI to BRIGHT). Dark grounds -> '1' (the page
                // is native-dark; Bolt never force-inverts it). Light or
                // transparent grounds keep the veto — presence never
                // overrides paint (the beta46/cricinfo law).
                + "if(lw>=4&&lw>dw){"
                + "if(gd==='dk')return '1';"
                + "return '0';}"
                // (3) meta theme-color — the anonymous-github misfire
                // class; the veto above is what keeps it honest
                + "try{var mt=document.querySelector('meta[name=\"theme-color\"]');"
                + "if(mt){var c=mt.getAttribute('content');var l2=lumOf(c);"
                + "if(l2!==null&&l2<0.16)return '1';}}catch(x){}"
                // v1.4.37-beta56 — THE GROUNDS-AWARE VETO: a LIGHT visible
                // majority over DARK grounds is a light CONTENT ISLAND (the
                // chess.com corpse: the bright board is legitimate content
                // on a native-dark page — the beta48 veto force-inverted the
                // native-dark UI to BRIGHT). Dark grounds -> '1' (the page
                // is native-dark; Bolt never force-inverts it). Light or
                // transparent grounds keep the veto — presence never
                // overrides paint (the beta46/cricinfo law).
                + "if(lw>=4&&lw>dw){"
                + "if(gd==='dk')return '1';"
                + "return '0';}"
                // (3) meta theme-color — the anonymous-github misfire
                // class; the veto above is what keeps it honest
                + "try{var mt=document.querySelector('meta[name=\"theme-color\"]');"
                + "if(mt){var c=mt.getAttribute('content');var l2=lumOf(c);"
                + "if(l2!==null&&l2<0.16)return '1';}}catch(x){}"
                // (3) meta theme-color — the anonymous-github misfire
                // class; the veto above is what keeps it honest
                + "try{var mt=document.querySelector('meta[name=\"theme-color\"]');"
                + "if(mt){var c=mt.getAttribute('content');var l2=lumOf(c);"
                + "if(l2!==null&&l2<0.16)return '1';}}catch(x){}"
                + "return '0';}catch(e){return '0'}})()";

## (4) THE RED->GREEN PROBE OUTPUT

### 4a. On the pristine beta57 worktree (966a39f) — RED (the honest read)

A. THE VERDICT FUNCTION (darkIsNowJs — the REAL extracted JS on this tree)
FAIL: chess.com attrs: applied dark theme (html attrs) + light board + light grounds -> NATIVE-DARK (got 0 vp=d0l8x0glt, want 1 vp=d0l8x0glt)
  FAIL: chess.com computed colorScheme: color-scheme:dark over light grounds + light board -> NATIVE-DARK (got 0 vp=d0l8x0glt, want 1 vp=d0l8x0glt)
  FAIL: chess.com html class: the dark class over light grounds + light board -> NATIVE-DARK (got 0 vp=d0l8x0glt, want 1 vp=d0l8x0glt)
  ok: cricinfo guard: light grounds + light viewport + color-scheme LIGHT keeps the LIGHT veto -> 0 vp=d0l8x0glt
  ok: meta-after-veto guard: dark meta theme-color + no applied theme keeps the LIGHT veto -> 0 vp=d0l8x0glt
  ok: youtube guard: dark viewport over white html reads DARK (dw branch, never the family) -> 1 vp=d8l0x0glt
  ok: dark-grounds island: light board over dark grounds (no applied theme) -> NATIVE-DARK (the beta56 law) -> 1 vp=d0l8x0gdk
  ok: light no-applied-theme page: light grounds + light viewport keeps the LIGHT veto (force-apply) -> 0 vp=d0l8x0glt
  ok: transparent-grounds guard: light viewport on transparent grounds (no applied theme) keeps the veto -> 0 vp=d0l8x0gtr
  ok: play-store mobile class: light everything, no theme -> LIGHT (the force verdict) -> 0 vp=d0l8x0glt

  FAIL: Part A: the applied-dark-theme shapes read NATIVE-DARK (attrs/computed colorScheme/html class over a light island) and every guard keeps its verdict (cricinfo light; meta-after-veto; youtube dw; the dark-grounds island; the plain/transparent light vetoes)
B. THE LADDER PINS (the live darkIsNowJs + the untouched door)
  ok:   the vp diag write exists (d/l/x/g segments)
  ok:   the dw-win rides AFTER the vp diag write (the diag read-back order unchanged)
  ok:   THE APPLIED-THEME FAMILY sits AFTER the dw-win (dw-wins-first — the youtube guard: a dark viewport never needs the family)
  FAIL: THE APPLIED-THEME FAMILY sits BEFORE the light-veto (the beta58 law: an applied dark theme outranks a light content island)
  FAIL: the html theme-attr consult (data-theme/data-mode/data-color-mode/data-theme-mode/data-color-scheme/color-scheme) rides in the pre-veto family
  ok:   the meta theme-color consult stays AFTER the light-veto (the anonymous-github guard — the meta never rides the pre-veto consult)
  FAIL: the bare html dark attr rides in the pre-veto family
  FAIL: the html dark class consult rides in the pre-veto family
  ok:   exactly ONE attrs list in the verdict function (the family MOVED whole, not duplicated — the old post-veto copies retired)
  ok:   the grounds-aware veto is unchanged below the family (dark grounds -> native-dark; light/transparent keep the veto)
  ok:   the grounds verdict (bodyBg — html-first, the CSS canvas law) is unchanged
  ok:   the text-test ground read (bodyBg) is unchanged
  ok:   the commit door keeps the beta57 settle shape (armed + ~500 ms — the door is untouched this round)
  ok:   the settle re-probe still rides darkIsNowJs (the fix rides the verdict function BOTH doors share)
  ok:   the settle-force leg count is unchanged (the door untouched)
  ok:   the preseed keeps its own trimmed family (its doc-start ladder is byte-untouched — the theme has not landed at doc-start)
  ok:   darkSpaProbeJs embeds darkIsNowJs by reference (the SPA re-decide inherits the applied-theme consult for free)
C. THE SYNTAX GATE (check_dark_js — the beta48 brace-corpse law)
   (skipped on the out-of-tree run — the syntax gate rides the fixed tree)

FAILURES (5):
  - Part A: the applied-dark-theme shapes read NATIVE-DARK (attrs/computed colorScheme/html class over a light island) and every guard keeps its verdict (cricinfo light; meta-after-veto; youtube dw; the dark-grounds island; the plain/transparent light vetoes)
  - THE APPLIED-THEME FAMILY sits BEFORE the light-veto (the beta58 law: an applied dark theme outranks a light content island)
  - the html theme-attr consult (data-theme/data-mode/data-color-mode/data-theme-mode/data-color-scheme/color-scheme) rides in the pre-veto family
  - the bare html dark attr rides in the pre-veto family
  - the html dark class consult rides in the pre-veto family


### 4b. On the beta58 tree — GREEN

A. THE VERDICT FUNCTION (darkIsNowJs — the REAL extracted JS on this tree)
ok: chess.com attrs: applied dark theme (html attrs) + light board + light grounds -> NATIVE-DARK -> 1 vp=d0l8x0glt
  ok: chess.com computed colorScheme: color-scheme:dark over light grounds + light board -> NATIVE-DARK -> 1 vp=d0l8x0glt
  ok: chess.com html class: the dark class over light grounds + light board -> NATIVE-DARK -> 1 vp=d0l8x0glt
  ok: cricinfo guard: light grounds + light viewport + color-scheme LIGHT keeps the LIGHT veto -> 0 vp=d0l8x0glt
  ok: meta-after-veto guard: dark meta theme-color + no applied theme keeps the LIGHT veto -> 0 vp=d0l8x0glt
  ok: youtube guard: dark viewport over white html reads DARK (dw branch, never the family) -> 1 vp=d8l0x0glt
  ok: dark-grounds island: light board over dark grounds (no applied theme) -> NATIVE-DARK (the beta56 law) -> 1 vp=d0l8x0gdk
  ok: light no-applied-theme page: light grounds + light viewport keeps the LIGHT veto (force-apply) -> 0 vp=d0l8x0glt
  ok: transparent-grounds guard: light viewport on transparent grounds (no applied theme) keeps the veto -> 0 vp=d0l8x0gtr
  ok: play-store mobile class: light everything, no theme -> LIGHT (the force verdict) -> 0 vp=d0l8x0glt
  ok:   Part A: the applied-dark-theme shapes read NATIVE-DARK (attrs/computed colorScheme/html class over a light island) and every guard keeps its verdict (cricinfo light; meta-after-veto; youtube dw; the dark-grounds island; the plain/transparent light vetoes)
B. THE LADDER PINS (the live darkIsNowJs + the untouched door)
  ok:   the vp diag write exists (d/l/x/g segments)
  ok:   the dw-win rides AFTER the vp diag write (the diag read-back order unchanged)
  ok:   THE APPLIED-THEME FAMILY sits AFTER the dw-win (dw-wins-first — the youtube guard: a dark viewport never needs the family)
  ok:   THE APPLIED-THEME FAMILY sits BEFORE the light-veto (the beta58 law: an applied dark theme outranks a light content island)
  ok:   the html theme-attr consult (data-theme/data-mode/data-color-mode/data-theme-mode/data-color-scheme/color-scheme) rides in the pre-veto family
  ok:   the meta theme-color consult stays AFTER the light-veto (the anonymous-github guard — the meta never rides the pre-veto consult)
  ok:   the bare html dark attr rides in the pre-veto family
  ok:   the html dark class consult rides in the pre-veto family
  ok:   exactly ONE attrs list in the verdict function (the family MOVED whole, not duplicated — the old post-veto copies retired)
  ok:   the grounds-aware veto is unchanged below the family (dark grounds -> native-dark; light/transparent keep the veto)
  ok:   the grounds verdict (bodyBg — html-first, the CSS canvas law) is unchanged
  ok:   the text-test ground read (bodyBg) is unchanged
  ok:   the commit door keeps the beta57 settle shape (armed + ~500 ms — the door is untouched this round)
  ok:   the settle re-probe still rides darkIsNowJs (the fix rides the verdict function BOTH doors share)
  ok:   the settle-force leg count is unchanged (the door untouched)
  ok:   the preseed keeps its own trimmed family (its doc-start ladder is byte-untouched — the theme has not landed at doc-start)
  ok:   darkSpaProbeJs embeds darkIsNowJs by reference (the SPA re-decide inherits the applied-theme consult for free)
C. THE SYNTAX GATE (check_dark_js — the beta48 brace-corpse law)
   darkProbeJs: 2252 bytes -> OK
   darkSmartJs: 34395 bytes -> OK
   darkClearJs: 2204 bytes -> OK
   styleRemoveJs: 82 bytes -> OK
   darkCountJs: 668 bytes -> OK
   darkIsNowJs: 2981 bytes -> OK
   darkVpReadJs: 68 bytes -> OK
   darkSpaProbeJs: 109 bytes -> OK
   darkSchemeJs: 654 bytes -> OK
   darkAutopsyJs: 317 bytes -> OK
   darkTcSampleJs: 446 bytes -> OK
   darkPreseedJs: 2035 bytes -> OK
   darkFsStripJs: 2198 bytes -> OK
   darkFsRestoreJs: 70 bytes -> OK
  ok:   check_dark_js node-checks darkIsNowJs green after the family move (a broken probe never ships twice)

dark_verdict_probe_beta58: ALL GREEN (/home/z/my-project/bolt-browser)


The RED names the corpse exactly: the three applied-dark shapes read
'0' (the attrs mock, the computed-colorScheme mock, the html-class
mock — each with light grounds + light board), while every guard kept
its verdict (cricinfo, meta-after-veto, youtube dw, the dark-grounds
island, the plain/transparent light vetoes) — the flip is the fix, not
a regression. Part B pinned the live family order (the pre-veto
position absent on beta57).

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

THE ACCEPTANCE (the eye): chess.com stays DARK under Bolt dark (its own
theme, never bright) — the verdict now reads the applied theme, so the
2.5 s force-hold flips into the late-flip (strip + the verdict healed
native-dark in BOTH stores) and from the NEXT document on the settle
owns the host (settle-armed -> settle-strip, ~500 ms); the Play Store /
google colour unchanged; the frozen set unchanged. THE TRANSITIONAL
FLASH (named honestly): the FIRST document of a cache-light chess.com
still forces at commit (the door is untouched this round) and heals at
the 2.5 s late re-probe — ONE bounded bright window (~2 s) on the
first load, then the native-dark steady state. If the owner still sees
chess.com bright AFTER the first load of beta58, that is a NEW corpse
(the family never fired on the real site — the (2) gap above).

THE PROVING LINES (DevLog -> export -> the brain):

- chess.com (cache-light, first load): `dark force-hold www.chess.com
  isDarkNow=0 vp=d0l8x0glt` REPLACED by `dark late-flip www.chess.com
  (verdict native-dark) isDarkNow=1 vp=d0l8x0glt` — the g=lt +
  isDarkNow=1 pair IS the beta58 signature (an applied dark theme read
  dark over light grounds — the family fired over the light island).
  A `force-hold ... vp=...glt` pair after the first load names the (2)
  gap (the family never fired — the wrapper carries no html-level
  signal).
- chess.com (from the second document): `dark seed` GONE (the verdict
  now native-dark: the seed gate never seeds a settled-native-dark
  host), `dark commit-pass www.chess.com (cache native-dark)` ->
  `dark settle-armed www.chess.com (500ms)` -> `dark settle-strip
  www.chess.com isDarkNow=1 vp=d0l8x0glt` — the settle reading the
  applied theme through the SAME fixed verdict function.
- play.google.com mobile: unchanged class — `dark settle-armed` ->
  `dark settle-force (paint light) isDarkNow=0` (no applied theme, the
  veto holds, the force applies — dark within ~0.5 s, no white wait).
- cricinfo/TDS/anonymous-github (the guards): `dark force-hold
  isDarkNow=0 vp=...glt` UNCHANGED (no applied theme, the veto holds,
  the force-hold keeps the sheet — exactly as before).
- The SPA re-decide on a chess.com route (same document): the
  darkSpaProbeJs embed inherits the consult (a dark route answers
  native-dark -> the strip; the code path needs no new line).
- google: `dark icons ... tcb>=1 tcf=0` + `dark autopsy ...
  preserved=...cp|#D93025` — the TC arm frozen untouched.

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

1. THE SECRET-GATE KILL (the round's own corpse): the CHANGELOG-first
   commit carried the LEGACY store-password LITERAL in its
   keytool-verification note (the phrase 'LEGACY boltbrowser123') — the
   secret gate killed the release BEFORE any tag/publish (the gate
   working as designed, this time on the hands' own hand). Response:
   the beta39 bd1d86d hygiene-sweep precedent — scrubbed to the pointer
   form, committed, re-ran release.sh clean in one pass. Bounded
   exposure (the keystore itself is not in the repo; the same literal
   has ridden the public branch history since the beta38 narrative the
   beta39 sweep scrubbed). NOTE FOR THE OWNER: the store/key password
   remains publicly readable in the git history; the offline file's
   'rotated' value has been stale four rounds running — a real
   keytool-storepasswd rotation (keeping the cert, so updates still
   install) + updating the offline file + local.properties would close
   the class for good; that is an owner decision, not a hands
   unilateral move.
2. THE SCOPE (the brain's brief followed exactly): the fix rides
   darkIsNowJs ONLY. The cached-LIGHT branch's immediate force stays
   (the brief says the verdict function is the fix; the door policy
   was beta57's round) — which leaves the ONE transitional flash named
   in (5): the first cache-light document heals through the 2.5 s
   late-flip, not the settle. A door-side settle for the cache-light
   branch was NOT taken (no brief for it; one beta per round; the
   flash is bounded and one-time per host).
3. THE MOVING-vs-DUPLICATING choice: the family blocks were MOVED
   whole (one attrs list; the old post-veto (2)/(4) copies RETIRED),
   not duplicated pre-veto. A duplicate would have kept the old
   post-veto anchors green but left dead code + a doubled payload; the
   move needed the three dated re-points below instead. The move is
   the cleaner shape and the probe pins the single attrs list.
4. THE FLIP RE-POINTS (three probes, all dated 2026-12-21 with the
   MAINTAINER 966a39f reference): dark_verdict_probe_beta56 + beta57
   Part A's 'veto-before-family guard' case (light grounds + light
   viewport + data-color-scheme dark: '0'->'1' — it IS the chess.com
   shape) + dark_fs_probe_beta48's A4 case (the same shape). The beta48
   A4 flip was NOT in the brief's guard list — caught by the local
   FULL-ladder pre-pass (144 rungs run BEFORE release.sh), which is the
   pre-pass's whole job: the round shipped with the ladder green, not
   discovered red at release time.
5. THE WINDOW WIDEN (the beta57 precedent class): the family comment
   block grew darkIsNowJs to 8397 B and pushed the veto + the meta
   read past test_v1466/test_v1476's 8000-byte seg windows (the meta at
   8166) — both windows widened 8000->16000, dated; caught by the same
   local pre-pass.
6. THE SWEEP EXCLUSION (a small improvement on the record):
   repin_gates_1478 excludes the round's OWN new files (test_v1478,
   dark_verdict_probe_beta58, beta58_edits) so the bare version replace
   cannot mangle the fresh honest beta57-history prose — the
   accumulated version-chain mangle debt (the beta57 §6.8) is not grown
   this round; the cleanup still rides the diagnostics round.
7. THE RECYCLE (the env class, fully re-grafted): the sandbox recycled
   between beta57 and this round — the repo re-cloned from the remote
   (wip/v1437 at 966a39f), the toolchain re-grafted (JDK via the
   Adoptium tarball — the system JRE lacked jlink, so a full JDK21
   landed at /home/z/my-project/jdk + the /home/z/jdk21 graft symlink
   the gates' JDK_DIR expects; Gradle 8.9; the SDK at
   /home/z/my-project/android-sdk + the /home/z/my-project/sdk symlink
   the v1437d/e gates expect; the stale caches/8.9 transforms purged
   FIRST), the Robolectric i6 jar SURVIVED in robolectric-deps (the
   exact 150,646,262 B) and 97/0/3 came back first try; the LEGACY
   password verified by keytool BEFORE signing (the fourth round
   running). The full 144-rung ladder pre-pass surfaced 43 failures —
   ALL environment (javac PATH, the two graft paths, the SDK symlink);
   after the env fixes the ladder ran 0 failures with ZERO semantic
   changes needed beyond the beta48 A4 re-point.
8. THE HONEST SIM LIMIT: the probe's Part A runs the REAL extracted
   darkIsNowJs against an EXTENDED mock (the attrs + computed
   colorScheme + html-class + META mocks are new this round — the
   applied-theme family is only honest if its whole signal class is
   modelled); no fake-clock door sim this round because the door is
   byte-untouched (beta57's Part B sim already covers the settle
   policy; re-simulating an unchanged door adds no evidence).
9. THE CERT/KEYTOOL TRAIL: keytool -list verified the pinned cert
   BEFORE signing (BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4
   — the invariant), release.sh's apksigner verify rode before the
   publish, and the /latest + prerelease checks re-verified
   authenticated after the publish.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

beta59 = the grey-depth + shadow-damping round (the brain's design law
in MAINTAINER 966a39f item 6: root contrast <1 (~0.9) so white ->
dark-GREY (#131313) preserving elevation; media counter = the exact
inverse; a dark-mode box-shadow damping rule (reduce alpha/spread,
recolor shadows dark) to kill the Play Store white masks — the
owner's Via-like 'best of both worlds' ask); beta60 = TC icon
scroll/lay-out sync; beta61 = speed; beta62 = the element-picker; the
version-stamp fix + the MAINTAINER compression (325 KB vs the 60 KB
law) + the sweep-docstring mangle cleanup ride a diagnostics round.
Blur DROPPED (the owner).
