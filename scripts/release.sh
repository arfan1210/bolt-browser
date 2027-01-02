#!/bin/bash
# Bolt Browser — full release flow (build → verify → publish), v1.4.10
# pipeline (2026-11-17): the old private repo is DEAD. The flow now lives
# entirely on the two public repos:
#   SOURCE   github.com/arfan1210/bolt-browser          <- tag v<ver> + main
#   RELEASES github.com/arfan1210/bolt-browser-releases <- release + APK +
#                                                         changelog body
# THE DUAL-PUBLISH LAW (2026-11-18): the GitHub release — APK asset +
# changelog body — is published on BOTH repos. A tag alone left the source
# repo's releases page empty (the v1.4.10 "missing APK on the source repo"
# report). The releases repo is ALSO what the in-app update checker reads
# (AboutActivity RELEASES_API) — publisher and checker cannot drift apart;
# it is published LAST so a mid-flight failure never touches the
# checker-visible endpoint.
#
# Run AFTER bumping versionCode/versionName in app/build.gradle and updating
# the About changelog + CHANGELOG.md. Everything below is automated; stop on
# any failure.
#
# Usage:  bash scripts/release.sh <ver> [notes-file]
#         bash scripts/release.sh --republish <ver> [notes-file]
#   ver        e.g. 1.4.10
#   notes-file optional markdown body for the release (default: CHANGELOG.md
#              section for that version is extracted)
#   --republish  repair mode for an ALREADY-LIVE version: no build, no
#              gates, no tag/main movement — re-publishes the STAGED APK
#              (download/Bolt-v<ver>.apk, md5-pinned to the live
#              releases-repo asset) on BOTH repos. Used 2026-11-18 to
#              backfill v1.4.10 onto the source repo's releases page.
#
# Assets uploaded (BOTH repos):
#   Bolt-v<ver>.apk   the installable APK
set -e
# v1.4.23 — THE STAGE STAMP: hostile hosts recycle processes mid-pipeline
# (a sandbox that reaps every background process between shell invocations,
# a CI runner with a per-step clock). The pipeline is STAGED: each phase
# appends its mark to /tmp/bolt-rel-stages-v<ver>, and a re-invocation
# continues after the last completed phase. Every phase still runs EXACTLY
# ONCE — nothing is ever skipped semantically; the stamp only lets one
# release span multiple invocations when the host cuts long runs short.
STAMP="/tmp/bolt-rel-stages-v${1:-}"
mark() { echo "$1" >> "$STAMP" 2>/dev/null || true; }
have() { grep -q "^$1$" "$STAMP" 2>/dev/null; }
REPUBLISH=0
if [ "${1:-}" = "--republish" ]; then REPUBLISH=1; shift; fi
VER="${1:?usage: release.sh [--republish] <ver> [notes-file]}"
NOTES="${2:-}"
BASE=/home/z/my-project
REPO_DIR=$BASE/bolt-browser
TOK="${GHTOKEN:-$(cat $BASE/.ghtoken)}"
AUTH="Authorization: Bearer $TOK"
ACC="Accept: application/vnd.github+json"
API="https://api.github.com/repos/arfan1210/bolt-browser-releases"
SRC_API="https://api.github.com/repos/arfan1210/bolt-browser"
PUSHURL="https://x-access-token:${TOK}@github.com/arfan1210/bolt-browser.git"
CERT_EXPECT="bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4"

cd $REPO_DIR
TAG="v$VER"

# =======================================================================
# FULL RELEASE MODE: preconditions, the live-version guard, every gate,
# the build and the cert check. (--republish skips ALL of this — see its
# branch below the build.)
# =======================================================================
if [ $REPUBLISH -eq 0 ]; then

# ---- 0. preconditions ----
[ -z "$(git status --porcelain)" ] || { echo "ERROR: uncommitted changes"; exit 1; }
VNAME=$(grep -o 'versionName "[^"]*"' app/build.gradle | head -1 | cut -d'"' -f2)
[ "$VNAME" = "$VER" ] || { echo "ERROR: app/build.gradle says $VNAME, asked to release $VER"; exit 1; }

# ---- 0a. THE SECRET GATE (v1.4.37-beta40 G0 — THE SECRET LAW's arm;
# MAINTAINER.md carries the law text): every tracked file + the staged
# diff + the pending commit message + (if given) the notes file — zero
# secret hits or the pipeline DIES before any gate, build or publish.
# The literals load from out-of-band homes at RUN TIME (gitignored
# local.properties, BOLT_*/GHTOKEN env, the offline password file) —
# the scanner itself carries no secrets. The pre-push hook re-runs the
# same scanner at the tag/main push; this step-0 pass protects the
# release body + the tree the build signs from.
if [ -n "$NOTES" ]; then
  python3 scripts/secret_scan.py --release-body "$NOTES" || { echo "ERROR: THE SECRET GATE failed — the release DIES (MAINTAINER.md: THE SECRET LAW)"; exit 1; }
else
  python3 scripts/secret_scan.py || { echo "ERROR: THE SECRET GATE failed — the release DIES (MAINTAINER.md: THE SECRET LAW)"; exit 1; }
fi

# ---- 0b. THE LIVE-VERSION GUARD (the v1.4.10 collision corpse: v1.4.9/123
# was already live from the private repo, so a same-version rebuild could
# never install — Android only accepts RISING versionCodes). Refuse to
# publish anything that does not compare GREATER than the live latest.
LIVE_VER=$(curl -s -H "$AUTH" -H "$ACC" "$API/releases/latest" | python3 -c "import json,sys;print(json.load(sys.stdin).get('tag_name','').lstrip('v'))" 2>/dev/null || true)
if [ -n "$LIVE_VER" ]; then
  python3 - "$LIVE_VER" "$VER" << 'PYEOF' || exit 1
import sys
live, ver = sys.argv[1], sys.argv[2]
# v1.4.37-beta30 — THE BETA-SUFFIX FIX: the old key() died on 'int(37-
# beta30)' (every beta-series release crashed the guard; the earlier
# betas only slipped past when the /latest fetch came back empty). A
# token like '37-beta30' now parses as (37, ('beta', 30)); a clean
# '37' as (37, ('', 0)) — the plain number sorts BELOW its own beta
# suffix, beta numbers compare numerically, and the guard's rising-
# versionCode question is finally answerable for every name shape.
def tok(x):
    n, _, suf = x.partition("-")
    if not suf:
        return (int(n), ("", 0))
    head = suf.rstrip("0123456789")
    numstr = suf[len(head):]
    return (int(n), (head, int(numstr) if numstr.isdigit() else 0))
key = lambda s: [tok(x) for x in s.split(".")]
if key(live) >= key(ver):
    print(f"ERROR: releases repo already serves v{live} — v{ver} is not a RISING "
          "version and Android would reject the update (the v1.4.10 corpse). "
          "Bump versionName/versionCode first.")
    sys.exit(1)
print(f"live-version guard OK: live v{live} < releasing v{ver}")
PYEOF
fi

# ---- 1. static checks (never skip) ----
if have gates; then
  echo "== gates already green this stamp — continuing =="
else
python3 scripts/check_js.py
node scripts/test_media_hook.js
# v1.3.87: the dark-mode JS payloads (probe/scan/remove) + the AI-export
# picker behavior (mock-DOM) join the static gate
python3 scripts/check_dark_js.py
node scripts/test_aiexport.js
JDK_DIR=${BOLT_JDK:-/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64}
export PATH=$JDK_DIR/bin:$PATH   # v1.3.31+: test_totp/test_migration/test_qr need javac/java; v1.3.80: the grafted JDK21 (setup_toolchain.sh)
python3 scripts/test_totp.py
python3 scripts/test_migration.py  # v1.3.32: GA export protobuf parser (real fixtures)
python3 scripts/test_qr.py          # v1.3.32: QR decode/encode round-trips (fetches zxing jar)
node scripts/test_webauthn_compat.js
# v1.3.46: the gesture math table tests are part of the gate now — they guard
# the drag-zone + swipe-walk index logic the field reports kept breaking
javac -d /tmp/simgest scripts/SimSnap.java scripts/SimSwipe.java
java -cp /tmp/simgest SimSnap
java -cp /tmp/simgest SimSwipe
# v1.3.49: the finger-true drag model joins the gate — it guards the exact
# "jumps around / disappears during auto-scroll" regression (raw deltas are
# viewport-stable in stock ItemTouchHelper; the snap offset is the only
# eased motion; the offset is suppressed while the grid scrolls).
javac -d /tmp/simgest scripts/SimDrag.java
java -cp /tmp/simgest SimDrag
# v1.3.52: the per-site wipe blast-radius test joins the gate — it guards the
# "clearing one site's data cleared ALL sites" regression (the v1.3.7 flow
# carried three global nukes: removeAllCookies jar wipe, shared clearCache(true),
# global clearFormData)
python3 scripts/test_sitewipe.py

# v1.3.53: the aggressive-reload gate joins the release checks — it guards
# the channel split (favicon/wallpaper/home-content changes bump Fx.homeGen
# and may only REBUILD the home view; skinGen stays the layout-level
# recreate channel, because a BrowserActivity recreate destroys every tab's
# WebView and reloads the page)
python3 scripts/test_reloadgate.py

# v1.3.56: the blob-download + selection-copy gate joins the release
# checks — it guards the blob: rescue chain (fetch -> same-origin canvas
# -> honest failure, wired BEFORE the !http rejection in enqueueDownload,
# targeting the active tab, never evalMedia's media tab) and the copy
# robustness (throttled re-capture, forced capture on the Copy tap with
# Copying… feedback, shadow-DOM-aware JS, JSONTokener decode, bridge
# surface untouched)
python3 scripts/test_blobdl.py

# v1.3.59: the Downloads-UI gate joins the release checks — it guards the
# shelf-dismissal fix (dialog dismiss + every open path retires the chip)
# and the redesign wiring (type icons shared with the shelf, async
# previews with the recycled-view tag guard, day-grouped sections,
# card/list toggle, the DlSheet action sheet)
python3 scripts/test_dlui.py

# v1.3.60: the fullscreen-covenant gate joins the release checks — it
# guards the phantom-fullscreen fix (the orphan exit at onDestroy + the
# healRendererFullscreen probe wired at showTab/onPageFinished, which
# together kill the "zoomed-in view instead of true fullscreen" +
# "floating overlay not hiding" + "PiP fully broken" triple from one
# root cause: a renderer stuck in element-fullscreen while the app has
# no customView) and pins the untouched PiP eligibility rules
python3 scripts/test_fs.py

# v1.3.65: the imported PiP engine gate — extracts the JS built by
# util/PipVideo.kt (the Maximize-Video-grade takeover) from the Kotlin
# source, syntax-checks both selector variants + the unpin, then the
# mock-DOM suite proves the containing-block fix (ancestor neutralizer),
# the player walk, the flicker-free beat, the two-tier/strict selectors,
# the tracked-pin re-cycle and the full restore
python3 scripts/test_pipvideo.py
node scripts/test_pipvideo.js

# v1.3.63: the notification seek-sync gate — guards the paused-seek fix
# (onSeekTo's optimistic adopt + forced publish, the paused-state position
# adopt, the unconditional 'time'-beat publish) that keeps the notification
# progress bar glued to the video through a pause + playhead adjustment
python3 scripts/test_notifsync.py

# v1.3.70: the in-place translation gate — extracts the ENGINE literal from
# util/PageTranslate.kt, syntax-checks both target-language variants, proves
# the Kotlin contract (SSRF host whitelist, per-web BoltTx registration,
# JSONObject.quote delivery, the dead /translate proxy flow gone) and runs
# the mock-DOM suite: collector skips, the script pre-filter, whitespace
# preservation, sentence splitting, BOTH response shapes, the detected==
# target keep, host fail-over + 429 backoff, the pill lifecycle with revert,
# the observer wave, the stale guard, the restart epoch, the URL guard
python3 scripts/test_translate.py
node scripts/test_translate.js

# v1.3.73: the translate-screen gate — guards the size-law rewrite (NO
# ML Kit / no native code / universal APK; capture through
# PixelSnap.viewShot only; every translation through PageTranslate.gtx;
# the only other network is the pinned tessdata_fast model download;
# the tesseract.js 5.1.1 host page + bolt.ocr local model serving; the
# overlay's luminance/auto-fit/tap/chips/save surface, the menu wiring,
# the no-new-permissions rule, and the enforced APK budget below)
python3 scripts/test_screen.py

# v1.3.77: the box-dialect replay gate — REAL provider answer shapes
# through the parseBoxes logic (native box_2d 0-1000 corner order, the
# pixel/float dialects, legacy [x,y,w,h], th dialects, the v1.3.76
# misparse shape). A faithful Python port that MUST track AiBridge.kt's
# parseBoxes — edit both together.
python3 scripts/test_boxes.py

# v1.3.76: the guard gate — the cache guard (allowlisted cache subtrees
# only, budgets, the two trim windows, the wiring) + the toolbar
# oscillation kill (settle guard + toggle cooldown in the scroll path)
python3 scripts/test_cacheguard.py

# v1.3.78: the field-fix gate — tab-cell touch target, favicon host pinning
# + contrast tiles + switcher rebind, download names/PK-sniff/icons/APK
# install path, the keyboard truce + keyboard-anchored chips, and the
# selection ActionMode fresh-rect guarantee
python3 scripts/test_v1378.py

# v1.3.79: the field-fix gate — the selection Callback2 position truth,
# field-anchored fill chips + username-first detection, the silence skipper
# (engine + sheet + FAB renovation + settings), the storage law round 3
# (immediate close-out + deep clean + cacheDir models + interrupted-sweep
# finisher), the perf pass (debounced writes, executor favicons, parse
# caches, capped scans, throttled blur), the universal favicon pass (DOM
# extraction + SVG rasterization + root-ico fallback), tab-cell press
# feedback, home customization (logo/reorder/hold-merge/edit/folders), the
# search widget, app icon aliases, and the security hardening pins
python3 scripts/test_v1379.py

# v1.3.80: the adblock hardening gate — extended-CSS "#?#" normalization
# (291 dead rules), cosmetic "#@#" exceptions (338 ignored), $elemhide/
# $generichide/$specifichide opt-outs, procedural :has-text() (was invalid
# CSS), quote-safety (2,512 dropped attribute selectors), commit-visible
# early injection, the adblock-off cosmetic leak, the customRules dead
# pref, and built-in list updates (size-guarded, easylist.to)
python3 scripts/test_adblock.py
node scripts/test_adblock_proc.js

# v1.3.81: the six-pack field-fix gate — force-dark matrix (isLightTheme +
# CSS fallback coverage), the ghost kill (instant insets, covered resize),
# themed launcher aliases, the home hold-menu, favicon full-host keying +
# the 700ms attribution race guard, and the form-resubmission back/forward
# kill
python3 scripts/test_v1381.py

# v1.3.82: the resurrection gate — the launcher guard (component-enabled
# state survives updates; MY_PACKAGE_REPLACED self-heal + enable-first
# flip), the update-time sweep (model diet + close-out at install), the
# allowlist extensions (File System/Session Storage site data, the
# Optimization Guide model cache), the startup heal, and the storage meter
python3 scripts/test_v1382.py

# v1.3.83: the manifest-resurrection gate — MY_PACKAGE_REPLACED is NOT
# delivered to stopped/never-started apps (the v1.3.82 field failure), so
# the IconDefault alias ships enabled IN THE MANIFEST (a never-before-used
# component name carries no persisted state — the install itself revives
# the icon), the real activity is demoted filter-less (its persisted
# DISABLE survives every update), faces are aliases only, the fossil-era
# pref resets, the activity scar normalizes, and the receiver heals
# synchronously inside the broadcast window with goAsync sweeps
python3 scripts/test_v1383.py

# ---- v1.3.84: the three-pack gate (relative skip factor, the audited
# history step, the body-carrier law for uploads) ----
python3 scripts/test_v1384.py

# ---- v1.3.85: the label/churn/401 gate (the truthful 4x label, HistoryNav
# v2's tracking-churn tolerance for facebook's back-to-home, the upload-401
# decoder + sign-in hint) ----
python3 scripts/test_v1385.py

# ---- v1.3.86: the four-pack gate (every-type blob rescue, real download
# names via the a[download] click capture, the incognito hop that sticks,
# the login-preserving site-data diet = the zai 401's root cause) ----
python3 scripts/test_v1386.py

# ---- v1.3.87: the four-pack gate (the skipper hysteresis overhaul with
# its four settings knobs, the already-dark gate + real media exclusions,
# the download-page repair for the GitHub releases blank tab, THE AI
# RESPONSE EXPORTER) ----
python3 scripts/test_v1387.py

# ---- v1.3.88: the four-pack gate, round 2 (the download repair rework —
# late-commit arming + the doUpdateVisitedHistory hook + the serialized
# pair; the client-hints spoof that agrees with the live UA; the QR
# portrait preview transform; the home-drag in-flight touch feed) ----
python3 scripts/test_v1388.py

# ---- v1.3.89: the six-pack gate (the fullscreen IME pad + tap-steal
# strip; the QR quality pass — big hole, 1920 streams, continuous AF; the
# desktop VIEWPORT forcing; the home-drag clobber fix + real-icon ghost;
# the perf pass — 48 MB blob budget + adaptive skipper cadence) ----
python3 scripts/test_v1389.py

# ---- v1.3.90: the four-front gate (the PARALLEL download pool; the
# name/extension rescue round — cdName law v2 + url-path ext + last-mile
# mime + 416 + the HTML-garbage guard; the background-play context
# self-heal — ctxHeal on skTick + timeupdate, ctxheal handler with the
# session rollback; the home-drag LAUNCHER CONTRACT — drop=reorder,
# hold=merge, the live gap, the finger-true ghost) ----
python3 scripts/test_v1390.py

# ---- v1.3.91: the eight-pack gate (the RELEASE-GATED folder — the
# dwell-merge deleted, the center-zone candidate, the undo snackbar; the
# HONEST VAULT — the page host on the fill report, atomic write, the
# unreadable banner, bidirectional find; the Shorts ORIENTATION contract —
# aspect-driven, one kick; the tab-count COLOR LAW; the SORT pass with the
# animated reorder; the DARK round 3 — one engine, six-signal probe, the
# late re-probe, the bg-image observer; the SAVE-PAGE pass — PDF/print/
# HTML/MHT; the AI EXPORTER round 2 — manual mode, front card) ----
python3 scripts/test_v1391.py

# ---- 1b. v1.3.92 gate (the six-pack: the native AI picker + the vector
# PDF, the launcher home matrix, the long-hold copy, the transient-failure
# vault pass, the dark parity engine) ----
python3 scripts/test_v1392.py

# ---- v1.3.93 gate (the bug-hunt pass: vault delete clobber, orphan
# Downloads rows x4, dark composition round 3, the scrollable Backup
# screen, zip-slip) ----
python3 scripts/test_v1393.py

# ---- v1.3.94 gate (the crash-loop fix: ViewPager2 pager law; the staged
# backup import; the ask-first dark pipeline + the clarity pass) ----
python3 scripts/test_v1394.py

# ---- v1.3.95 gate (the favicon ownership law / the new-tab crash; the
# 1200ms hold-menu; the omnibox fill button + Engines.queryOf; the vault
# stage codes; the AI-response discoverability; the honest PDF fallback;
# the upload-auth OPTIONS filter) ----
python3 scripts/test_v1395.py

# ---- v1.3.96 gate (the dispatch law / the home-drag TouchTarget crash;
# the AI-saver quoted-JSON corpse; the Save-as-PDF parse killer + the
# height lie + the scroller flatten + the 32000 ceiling; PageSave JS
# joins the parse-gated corpus) ----
python3 scripts/test_v1396.py
node scripts/test_v1396_js.js

# ---- v1.3.97 gate (the phantom home refresh: pull-to-refresh is a
# web-page gesture, the no-op drop builds nothing, drag rebuilds are
# quiet + position-true; the 550ms hold-menu + sdDragNoMenu; the tile
# menu is the icon-row sheet with three new vectors) ----
python3 scripts/test_v1397.py

# ---- v1.3.98 gate (the pager clash: the disallow flag rises from the
# CELL through the pager's inner RecyclerView + setUserInputEnabled kill;
# the desktop site: the UA heal at start/commit, the native client-hints
# twin UaIdentity.kt, the live viewport guard) ----
python3 scripts/test_v1398.py
node scripts/test_v1398_js.js

# ---- v1.3.99 gate (THE IDENTITY-AGREEMENT PASS: the UA string, the native
# client-hints metadata and the JS fallback spoof must all claim the SAME
# Chrome major — the frozen Chrome/124 preset vs 156 hints mismatch was the
# bot fingerprint keeping grok's Cloudflare gate suspicious; the desktop UA
# is composed from the detected engine and every hints source follows the
# STRING) ----
python3 scripts/test_v1399.py
node scripts/test_v1399_js.js

# ---- v1.3.100 gate (THE UNHURRIED DWELL + THE AUTH-CHAIN UA HOLD: the
# grouping dwell widens 600->1000 ms; an OAuth/SSO round-trip rides ONE
# stable UA — the authorize request arms a per-tab hold over the IdP + RP
# base domains, single-use response landings are never reloaded (the
# qwen->github->qwen callback corpse: the commit heal's reload re-sent the
# one-time code and killed the connect), and third-domain or 10-minute
# exits disarm; the classifier itself is compiled + run as a functional
# probe, per the parse-gate law) ----
python3 scripts/test_v13100.py

# ---- v1.4.0 gate (the put-as-insert corpse — moveGroup/moveSpeeddial rebuilt
# lossless, proven by a compiled+run probe; the orphan heal; the draggable tab
# groups; the launcher folder window + reorder-only folder drags; About + the
# update checker against the public releases repo) ----
python3 scripts/test_v140.py

# ---- v1.4.1 gate (the folder-window shared-LayoutParams corpse — the icons
# stacked in one cell because GridLayout WRITES the resolved cell back into
# the child's LayoutParams; About's simplified changelog + the 7-tap easter
# egg (Bolt Dash, a tiny offline RNG game); one ordering memory for both
# group placements (v1.4.3 re-point: the sync is GONE — both renders derive
# from tm.tabs and the toggle is a pure view change) + the group drag as a
# block move; proven by a compiled+run probe of the real methods) ----
python3 scripts/test_v141.py

# ---- v1.4.2 gate (the egg's FROZEN FRONTIER — maybeSpawn read the spawn
# frontier into a val once, so the first layout pass looped forever: the
# black screen + the whole-app lag + the dead taps, ONE corpse; the
# one-live countdown toast; About moved into deep settings; the
# MEMBERLESS-FOLDER PARITY — a folder whose tabs were all closed vanished
# in follow-tab-order but stayed in always-on-top (the two placements derive
# rows from different sources); local-first suggestions (bookmarks +
# shortcuts above history, deep-settings toggle); proven by a compiled+run
# probe: the corpse shape trips the cap, the fix terminates + monotone +
# fills the horizon + tops up after a scroll; v1.4.3 re-point: the placement
# parity now rides the ONE-MEMORY render — the toggle is a pure view change) ----
python3 scripts/test_v142.py

# ---- v1.4.3 gate (the egg's RETRY CORPSE — resetRun left py=-1, a
# first-run-only sentinel, so every retry tap died instantly off-screen and
# the death screen read as frozen; ONE MEMORY TWO VIEWS — the two group
# placements read two orderings (array vs tm.tabs) and the v1.4.1 sync
# destroyed the interleaved arrangement in the round trip, so the on-top
# render now derives folder order from first-member positions, the drag
# block-moves members in both placements and the sync is deleted; THE
# VAULT'S CALLER-IV CORPSE — ENCRYPT init passed a caller IV for an
# AndroidKeyStore key (prohibited by the documented contract), so no
# password ever saved since v1.3.38; the keystore now generates the IV and
# every vault refusal logs its throwable class+message; proven by a
# compiled+run probe: the placement laws + the cipher round-trip with the
# transcribed init/iv sequence) ----
python3 scripts/test_v143.py

# ---- v1.4.4 gate (the egg's pacing + the follow-order rearrangement:
# the dead Move up/down re-pointed at the rendered neighbour, the
# loose-drop-beside-folder law, the in-group + folder-window reorders,
# the multi-account vault; compiled+run probes: moveTabBesideGroup,
# reorderGroupMember, moveSpeeddialItem, findAll) ----
python3 scripts/test_v144.py

# ---- v1.4.5 gate (the projection materialize: the on-top -> follow switch
# writes the on-top VISUAL into tm.tabs so the follow render draws the
# identical grid — the v1.4.3 "pure view change" anchored folders at their
# first members mid-list and the arrangement jumped; the INTERCEPTION LAW:
# both v1.4.4 hold-to-drag surfaces (the folder-row minis, the
# folder-window cells) lived inside scrollable parents and died as
# ACTION_CANCEL on the first move — the lift now raises the disallow flag
# through the parent chain; the DISAPPEAR HARDENING: duplicate-id folder
# heal, atomic temp-file+rename writes, the dirty-write law (the incognito
# process can no longer rewrite groups/speeddial from its stale copy),
# and the ACTIVE-TAB law (every reorder re-resolves the positional
# index); compiled+run probes: materializeOnTopOrder + render parity,
# dedupeGroups, the atomic write round-trip) ----
python3 scripts/test_v145.py

# ---- v1.4.6 gate (the clobber round two: the folder window's cells were
# wired wireSdWinCell then tilePressFx — the second setOnTouchListener
# SILENTLY REPLACED the first, so the v1.4.4 drag (and the v1.4.5
# interception arms inside it) never ran on device; the feed is now a
# PARAMETER of tilePressFx and the window composes ONE listener; the
# EMPTY-FOLDER ANCHOR: never-emitted folders land right after the last
# folder row in follow-order (the top when none) so the on-top -> follow
# switch keeps empty groups at the top like the membered ones; THE UNDO
# FAMILY: one 3.5 s window for every delete — bookmarks, saved pages
# (soft delete + expiry finalizer), watch-later, folder-window
# remove-from-folder (a dead-since-v1.4.0 no-op corpse found on the way:
# it read sdWinFolderIdx AFTER the teardown zeroed it); compiled+run
# probes: the empty-folder render parity, insertBookmark, the .trash
# round-trip) ----
python3 scripts/test_v146.py

# ---- v1.4.7 gate (the sticky empty tab groups: the membered-slot merge
# in groupsInFirstMemberOrder + the follow-walk slot placement + the
# empty-folder drop path + the last-member swipe capture + the
# materialize slot re-pin; the rotation triple: the MediaHook
# background-rotation mute + BrowserActivity's orientation resync +
# MediaControlService's DisplayListener rotation guard with the
# focus-loss veto; add-shortcut-directly-to-folder: the pill picker +
# Prefs.addSpeeddialItemTo; compiled+run probes: the merge law, the slot
# law with the stick demonstrated on the old walk, the slotless
# convention, the folder add) ----
python3 scripts/test_v147.py

# ---- v1.4.8 gate (the anchor law: empty tab groups settle exactly where
# left — a neighbour-anchored position memory replaces the absolute row
# index; the beside-an-empty landings for tabs and folders; the departure
# refreshes at close/join/move/delete; the normalization sweep honouring
# legacy slots; the folder chooser AFTER "Add to browser home"; the folder
# window's + tile and the edit sheet's Add shortcut row; the chunked site
# settings; compiled+run probe: the settle, the insert-drift corpse
# DEMONSTRATED, the stick-free move, the departure refresh, the chain,
# the quiet upgrade, the top pin; v1.4.9 re-point: the beside-an-empty
# writes moved to the render-neighbour law — see test_v149) ----
python3 scripts/test_v148.py

# ---- v1.4.9 gate (the render-neighbour law: the (2,2) teleport corpse —
# a beside-an-empty landing resolved through the empty's possibly-stale
# stored anchor pair, whose null-fallback was the LIST EDGE, sending the
# dropped group to the very bottom; the inverted re-anchor write that
# rendered the landed row on the opposite side of the empty; the
# follow-the-drag departure refresh — all three fixed by resolving through
# the empty's VISIBLE render neighbours, walking past the departing row,
# with the empty-chain boundary for an empty beside the gap; the chunked
# MAIN menu (eight labelled sections); the visible in-group item menus —
# every tab mini and every folder-window cell wears a ⋯ opening Edit /
# de-group / Delete; compiled+run probe: the teleport, the inversion, the
# chain, the tab landing, the stick, the edge — both old shapes
# DEMONSTRATED) ----
python3 scripts/test_v149.py

# ---- v1.4.9 gate, part 2 (the hardening four-pack: the adblock PATTERN
# DIET — ~130 MB of compiled regex replaced by plain literals + one
# Aho-Corasick scan per request, equivalence-proven against the old
# engine over the full bundled lists; the dead write-only liveWebs
# WebView registry leak; the TabManager thread law vs the media service
# readers; compiled+run probes: automaton vs brute force, old-engine vs
# new-engine decision equivalence) ----
python3 scripts/test_v149_perf.py

# ---- v1.4.10 gate (the version-collision corpse + the pipeline law: the
# bump to 124/1.4.10 because v1.4.9/123 was ALREADY live from the private
# repo; the About changelog label + honesty trim; release.sh retargeted to
# the two public repos with the live-version guard; the dead private repo
# must stay out of the pipeline) ----
python3 scripts/test_v1410.py

# ---- v1.4.11 gate (the stability four-pack: the OCR rotation leak — the
# headless OCR WebView rides the app context and never touches the decor;
# the thread law round 2 — ZERO unprotected tm.tabs iterations left in the
# UI files, teardown loops snapshot-first; the adblock extension-less
# blindspot — inferType's Accept-header fall-through, first-MIME-only,
# extension still authoritative, proven by a compiled+run probe; the
# cookie-jar lock contention — bounded retry-backoff, read-only law
# intact) ----
python3 scripts/test_v1411.py
# v1.4.12 gate: the usability five-pack (payload diet, group sheet, incognito flag, system search, omnibox doors)
python3 scripts/test_v1412.py
# v1.4.13 gate: the performance five-pack (toolbar label, omnibox debounce, favicon LRU, webview pre-warm, if-range resume)
python3 scripts/test_v1413.py

# v1.4.14 gate: the interaction six-pack (group-sheet drag, external-search new tab, omnibox icon diet, incognito return route, visual-search OOM ladder, bookmarks/history search)
python3 scripts/test_v1414.py

# v1.4.15 gate: the responsiveness four-pack (downloads listener law, tab-switcher stale highlight, omnibox state cache + off-thread suggest build, handler sweep)
python3 scripts/test_v1415.py

# v1.4.16 gate: the reliability nine-pack (0KB/dup/.bin download law, mid-drag reload deferral, group-sheet row width, race-proof incognito flag, grouped-active highlight, two-row omnibox, find-bar bleed-over, omnibox dialog sweep, ghost sweep)
python3 scripts/test_v1416.py

# v1.4.17 gate: the polish seven-pack (span-void law, sheet-active highlight + rim inset, visual-search fidelity, commit-time dark pass + dark canvas, AI raw-response log, Material Symbols, incognito search face)
python3 scripts/test_v1417.py

python3 scripts/test_v1418.py

# v1.4.19 gate: the root-cure ten-pack (suffix-first incognito fix + exit
# leave, the offline error overlay + intent fallback, the drag-join
# animator bypass, the dark stroke floor, the AI translate token ladder,
# the Bing real-origin intercept, the engine-chip logos, the icon-only
# tooltip law, the vault add/edit door, the temporary AI attachments)
python3 scripts/test_v1419.py

# v1.4.20 gate: the evidence-pack (the API-29 artwork cap, the forced-dark
# icon + thickness floor, the translate thinking-off + salvage + tile road,
# the single-route image search, the ask-every-time download door, the
# downloads.json payload drop, the official engine marks, the Markdown +
# LaTeX chat rendering)
python3 scripts/test_v1420.py

# v1.4.21 gate: the corpse-map six-pack (the per-channel artwork copies +
# the API-29 artwork-off default, the back-history survival across sleep /
# trim / cold start, the translate 400 ladder-down + proactive tiles + the
# translate-model picker, the forced-dark IMG/bg-icon classifier, the DDG
# two-color mark + the engine-logo binding breadcrumb, the AI formatting
# completion — strikethrough, styled tables, syntax colors, jlatexmath
# matrices)
python3 scripts/test_v1421.py

# v1.4.23 gate: THE CRITICAL REBUILD (the four fixes re-implemented fresh
# on the clean v1.4.21 source after the decompile-port launch crash; the
# default-flip dark-icon round + the census, the engine-logo raster turn +
# the home pill/icon-row/homeGen follow, the OCR-first screen-translate
# hybrid with the numbered-lines text pass, the AiRender four-pack, and
# the launch-law pins themselves — the mock-DOM dark probe, the
# numbered-parser probe, the compiled commonmark four-pack probe)
python3 scripts/test_v1423.py

# v1.4.24 gate: THE CORPSE-FIX + SIZE ROUND (the stale-snapshot navigation
# kill — loadInTab's clearHist, restoreHist's URL guard, the warm-restore
# consume; the OCR source-language law — the picker + the eng default +
# the low-yield vision fallback; THE FONT-PACK SPLIT — the thin AAR, the
# seam replacement, MathFonts' on-demand pack + the never-a-crash
# fallback; the dark classifier's monochrome-glyph law + the mono census
# field) — probes: the compiled SimHist navigation decision model, the
# transcribed source/low-yield tables, the thin-AAR content inspection,
# the mock-DOM mono walk
python3 scripts/test_v1424.py

# v1.4.25 gate: THE RELIABILITY + COVERAGE ROUND (the core-font rebuy —
# the 7 core math fonts back IN the APK, offline/metered math, the RETRY
# law + the manual Math-fonts chip + live status; the AiRender COLOUR law
# — span/font color -> ForegroundColorSpan, hex/rgb/named parsed safely,
# the code colorizer verified multi-color; THE SCREEN-TRANSLATE GRID —
# per-tile native-resolution OCR, per-tile text-only vision cards on
# FIXED cells, box_2d never trusted again; THE PER-FRAME PASSWORD FILL —
# the FrameHooks relay routes the fill to the SSO iframe that owns the
# login field, native setters + events, the outcome toasted/Diag'd never
# silent; the dark FONT-ICON RIDE + LIGHT law — the faint hamburger lifts
# to the visible light, the census counts fi) — probes: the thin-AAR
# core-font inspection, the transcribed retry/metered/status + colour +
# grid tables, the mock-DOM fill relay (two frames, native-setter fill,
# the climb to pwFillResult) + the FA-glyph walk
python3 scripts/test_v1425.py

# ---- 1z-26. v1.4.26 gate: THE BLACK-ON-BLACK + BUBBLE ROUND (the saved-DOM
# root-cause — the DIU portal fixture: the ANCESTOR ICON SIGNAL, the DEFERRED
# RE-EVALUATION race killer, THE CONTRAST-AWARE PRESERVE + TARGET (the 153
# corpse); THE MANGA ROUND — the bubble-aware scripts; the GFM TABLE wrapper
# traversal + ~sub~/^sup^; the QR BUFFER PIN + the stylized passes) —
# probes: the pure targetOf/clampCss/bubblesOf/transform tables, TWO
# compile-and-run Java probes on the real jars, the saved-DOM fixture walk
python3 scripts/test_v1426.py

# ---- 1z-27. v1.4.27 gate: THE PICTURE-STACK + MERGED-PIPELINE ROUND (the
# saved TBS DOM's 65 picture-wrapped 16:9 thumbnails rendered as x-ray
# negatives — the counter-invert stacked html x picture x img = 3 = odd;
# the NESTED-MEDIA EXEMPTION is CSS-only so the DIU classifier leg is
# untouched, with the remote-img + 1.5-banner thumbnail laws as the
# belt-and-braces) + THE TRANSLATE ONE-PIPELINE MERGE (every mode rides the
# same per-tile native-res grid pass; cluster cards on bubblesOf regions;
# the ONE textTranslate with its ladders; manga = a per-tile preprocess
# variant; the whole-page host run RETIRED + the OcrHost re-arm — the
# fails-after-a-few-runs corpse) + THE REAL-LINE TABLE SPAN (rows+1/cols+1
# rules, bold header band, cell padding, theme colors) + THE QR round (the
# full-res-first robust gallery ladder + the preview transform's
# first-frame re-derive + fills-both-axes assertion + the readable Diag) —
# probes: the parity table + the TBS/DIU fixture walks, the stuck-worker
# re-arm + 5-consecutive-runs Node probe on the REAL page script, the
# table rule geometry, the zxing stylized-photo probe, the fills law
python3 scripts/test_v1427.py

# ---- 1z-28. v1.4.28 gate: THE SECURITY + VISIBILITY ROUND (the user's
# security asks made law: THE AUTOFILL AUTH GATE — the device credential
# before fillPwFromChip AND the account picker, the pwGate pref default
# ON, the ~60 s unlock cache, a cancelled prompt fills/picks NOTHING;
# THE VAULT ACCESS GATE — PasswordVaultActivity's entries stay UNBUILT
# until onActivityResult(1013) answers RESULT_OK, a cancel finish()es;
# THE ENCRYPTED PASSWORD BACKUP — the plaintext-zip corpse dies:
# device-credential gate -> passphrase prompt -> passwords.vault
# AES-256-GCM under PBKDF2-HmacSHA256 120k, the scheduled headless run
# skips passwords honestly, the restore path gates + asks the passphrase
# and the legacy plain passwords.json import stays behind the same gate)
# + the three bug fixes (THE VIEW-BASED AI TABLE RENDERER — the invisible
# TableSpan corpse: the TableMark marker + splitTables + the container
# bubble interleaving text segments with real TableView children whose
# onDraw paints the true grid, probe-pinned by PIXELS under Robolectric's
# native graphics; THE VISION-PRIMARY MANGA PATH + THE VERT-FAMILY TRIM —
# the wasm engine rejects the jpn_vert model family, so manga rides the
# bright-region bubble vision directly and "auto" drops to chi_sim+eng
# with the VISIBLE-FAIL law making every init/recognize failure + engine
# warning ride the diag uncapped; THE QR FULL-RESOLUTION-FIRST LADDER —
# sample 1 up to 24 MP before the 8 MP memory law, every scale through
# decodeRobust's rotations + center-crops)
python3 scripts/test_v1428.py

# ---- 1z-29. v1.4.29 gate: THE REACHABILITY ROUND (three fixes about
# content and flows that could not be reached: THE NATURAL-WIDTH TABLE
# SCROLLER — the no-shrink law (the 0.55x corpse deleted), the measured +
# exposed natural width, the HorizontalScrollView sized to the natural
# width (horizontal reach to the last columns, vertical chat scrolling
# untouched), the TableScrollTest geometry probe; THE VIEW-SPACE QR
# PREVIEW TRANSFORM — the matrix starts by undoing the implicit
# buffer->view stretch (setTransform consumes view-local geometry; the
# buffer-space corpse DEMONSTRATED leaving black regions), the
# sensor/display/content diag, the four-quarter-turn coverage table, the
# v1.4.27 fills law + first-frame re-derive unchanged; THE RELATED
# POPUP CHILD — multi-window support in buildWeb, the WebViewTransport
# child (window.opener/postMessage/window.close survive), the no-bridge
# child, the UA/cookie carry-over, the OAuth-shape + IdP-host +
# first-party allowlist reusing Tab's classifiers (now public static),
# the scheme guard, the clean close doors, the no-URL-log law, the
# compiled classifier decision table) — probes: the view-space geometry
# table (portrait + landscape + all four quarter-turns: both-axes
# coverage, one-axis-exactly, centered crop), the extracted REAL
# classifier compiled + run (ride/prompt/unsafe tables), the Robolectric
# TableScrollTest geometry probe
python3 scripts/test_v1429.py

# ---- 1z-30. v1.4.30 gate: THE FIELD ROUND (the Realme read-backs on
# v1.4.29: the QR preview sat ~90 deg off DESPITE the verified cover/
# center geometry — the camera HAL bakes a rotation into the picture
# before the app sees it, and the PRODUCER transform is now probed on
# the first frame + after every re-pin (extractProducerRotation:
# atan2 snapped to quarter-turns, the y-flip ignored) and SUBTRACTED;
# the scanner grew a rotate button (tap = +90 persisted per sensor/
# display pair, long-press = reset, a live badge) — one honest user
# correction beats another blind heuristic; the OAuth popup child
# COMES HOME now — the RP callback flags flowCompleting, a ~6s return
# watchdog + a left-RP commit + ANY close all close the child and
# refresh the opener (reload-when-RP / loadUrl-the-base), the idle
# retire went navigation-aware, the diag names door= + rp= base ONLY;
# Bolt AI grew the WEB legs — the Web chip (default OFF, once-per-
# process confirm, never incognito), L1 google_search grounding on the
# CHAT body only with the honest refusal ladder, L2 the keyless DDG/
# Bing retrieval ladder with PURE parseResults/htmlToText and the
# numbered SOURCES block; popup hardening — a flowCompleting child is
# never killed by a second window.open, the same-site destination pref
# (default overlay), the child rides the adblock NETWORK pass only;
# chat tables — the idempotent re-fill preserves each table scroller's
# scrollX and the copy gesture wins THROUGH the grid) — probes: the
# compiled REAL producer probe (4 quarter-turns x both flips + junk +
# mirror), the compiled REAL returnDecision + secondPopupPolicy tables,
# the transcribed web PUREs (parseResults over the three engine shapes,
# htmlToText chrome-stripping, groundingSources/sourcesTail,
# groundRefusal), the TableScrollTest re-fill + copy-through probes
python3 scripts/test_v1430.py

# ---- 1z-31. v1.4.31 gate: THE PERFORMANCE-AND-QUIET ROUND (seven fixes
# off the v1.4.30 field diagnostics: the QR preview's implicit buffer->view
# mapping is MEASURED once per scan session — a stripe pattern posted
# through the session's own Surface, solved per axis, whole-pattern-
# verified, undone exactly — with the RMX2020 device table (cover-undo +
# the +270 rotation seed) as the fallback; the cache guard stopped
# sweeping at bare onStop (destroy / user / delayed doors, cancelled by
# onResume); the trim-storm sleep policy (idle >3 min, never the recent
# two); boOffer once-per-process + per-version dismiss; the single-
# injection law (one document-start registration per WebView, ONE guarded
# fallback per document, cosmetic CSS cached per (host, generation));
# the passkey lazy law (<=3KB bootstrap + the once-per-WebView full
# layer); the glass snapshot diet + the CacheGuard trim-driven/30-min
# cadence; the Web-CONTEXT law (history always rides, the search query
# covers the conversation, the bounded transcript + SOURCES block
# APPENDS)) — probes: the compiled REAL stripe solver over fill/cover/
# fit synthetic rasters + the implicit-o-undo identity law at 1e-6, the
# compiled REAL trimSleepDecision + needsFallbackEval tables, the
# bootstrap size pin, the transcribed searchQueryFrom/buildContextBlock
# probes (the banana/apple/orange conversation) and the web body-builder
# history-survival probe
python3 scripts/test_v1431.py

# ---- 1z-32. v1.4.32 gate: THE ORIENTATION ROUND (three QR fixes off the
# v1.4.31 field read-backs + a bounded quiet/perf pack, no feature work:
# THE BASE-ANGLE LAW — the upright angle split into the immutable device
# base table (baseAngleFor: RMX2020 sensor=90 -> (270 + display) % 360,
# field-proven over all four displays) + the additive user offset (the
# button cycles ONLY the offset, long-press resets ONLY the offset, the
# old qrRotOffset.* conflation never read again — a tap-cycle wrap or a
# reset can no longer destroy the device default, and landscape finally
# starts upright); THE COMPOUND-ANISOTROPY LAW — the calibration capture
# runs under setTransform(identity) with the real transform restored
# after the solve AND on the 900ms timeout path, net= became the COMPOUND
# linear anisotropy (assumed implicit o undo; 1.000 = square pixels), and
# the measured solve is accepted ONLY when the bijection passes AND the
# compound ratio vs the chain prior sits in [0.98, 1.02] — a contaminated
# capture falls down the chain, never applied; THE CHROMA + DUAL-BINARIZER
# LADDER — chromaOf builds the |U-128|+|V-128| half-res plane, the ladder
# gained the FINAL chroma leg (live U/V extraction ONLY on that failure
# leg — the 4 fps budget holds), every leg tries HybridBinarizer THEN
# GlobalHistogramBinarizer, the gallery path rides the same legs at full
# res; THE QUIET PACK — the media core early-returns in non-top frames,
# the bootstrap retry loop is bounded (<=10 tries then parked ceremonies
# reject, the asset stays <=3,072 B), the CacheGuard destroy door is
# gated on isFinishing() (a skin/locale recreate never sweeps), the
# favicon + page-text evaluates ride a ~1200ms idle pass cancelled by the
# next navigation, the trim-driven check re-measures at most once per
# 5 minutes) — probes: the compiled REAL baseAngleFor over the four
# displays + the separation/migration pins, the compiled REAL
# compoundAnisotropy (the v1.4.30 corpse configuration reads 3.784, every
# self-consistent leg 1.000) + measuredAcceptable (in-window accept /
# off-window reject) over the contamination fixtures, the compiled REAL
# QrCore probes (the equal-luma blue-on-green QR decodes ONLY via chroma —
# every luma leg misses, both the ARGB and the live-YUV chroma forms hit;
# the dot/wavy fixtures decode through the ladder; the budget order pin),
# and the node probe for the bootstrap retry bound
python3 scripts/test_v1432.py

# ---- 1z-33. v1.4.33 gate: THE FIELD ROUND (seven fixes off the v1.4.32
# diagnostics, no feature work: THE PORTRAIT-ONLY LAW — the scanner
# activity locked portrait in the manifest, baseAngleFor keeps ONLY the
# portrait entry (RMX2020 sensor=90 display=0 -> 270) and the landscape
# display rows are deleted (display= is always 0); THE ACTIVE-ARRAY
# PADDING LAW — the stride-aligned buffer (1920x1088 carries a 1920x1080
# ACTIVE image) no longer feeds the cover/undo math: postScale(buf/
# active) compensates after the undo ops, ACTIVE dims ride uw/uh/cover/
# the chain prior, and net= became HONEST (measured-vs-applied when a
# solve exists, agree=unknown otherwise — never a fake 1.000); THE
# DOT-CLOSING LEG — close3x3/dilate3x3 joined QrCore, decodeLuma/decodeMulti/
# decodeRobust gained the closing legs (the live failure leg dilate-only
# at half res; a hue-flat chroma plane max spread < 8 is skipped); THE
# CHOOSER-IS-NOT-CONSENT LAW — popupDestination flips the non-consent
# classified popup to a NEW TAB (the Google account chooser rode the
# overlay only by host), consent keeps the overlay + the return leg, the
# popupNewTab old-default migration; THE BOTTOM-FLASH KILL —
# OVER_SCROLL_NEVER + setOffscreenPreRaster (API 26+) and the glass
# backdrop marks stale on scroll and paints the SOLID bar colour until
# the post-idle ~120ms snapshot; THE DOOR/DEEP MATRIX — the delayed exit
# door deep=0 after 10 minutes (the deep diet rides destroy/user/update
# only) and the trim table idles 10m-recent4; THE REPEATED-INJECTION
# GUARD — the per-hook fallback diag (name= armed= feature=), the
# __boltCoreArmed/__boltFhArmed/__boltShrArmed guards, the finish-time
# unconditional bolt-adcss evaluate REMOVED) — probes: the compiled REAL
# base/pad/compound fixtures (1088/1080: 1.007 uncompensated, 1.000
# compensated), the compiled REAL dot-module QR (50% duty, solid finders,
# centre logo) MISSES the pre-1.4.33 ladder and HITS the closing leg,
# the compiled REAL popupDestination + backdropState + trimSleepDecision
# decision tables, and the source pins for the whole round
python3 scripts/test_v1433.py
# v1.4.34 rung — THE SCANNER FIELD-OF-VIEW ROUND (the six scanner fixes:
# THE 4:3 STREAM LAW — pickStream prefers the aspect-4:3 candidates under
# the 1920 cap for BOTH streams (the YUV plane AND the preview buffer; the
# stride fallback grew the 4:3 leg); THE LETTERBOX LAW — the recipe's
# final scale is min() + centered (nothing cropped, the preview and the
# decode plane frame the scene identically; the fills assertion inverted
# to fits); THE DUAL-PRIOR ACCEPTANCE — the measured solve is accepted
# against EITHER candidate implicit model (the fill scales or the
# uniform-cover k, both on the ACTIVE dims — the 3.784x corpse class
# device outside the table no longer dies into the fill undo) and the
# diag names the verdict / the nearer prior; THE CALIBRATION CONVERGENCE
# RETRY — one bounded re-arm with 2.7x wider stripes; THE SWAP LEG — the
# rotated-implicit evidence line (a swapped solve is never applied);
# THE QUARTER-SCALE CLOSING LEG — the final failure geometry in both
# ladders) — probes: the compiled REAL isFourThree + the transcribed
# pickStream + the fallback fixtures, the letterbox hull fixtures (equal
# bars, the aspect-match degenerate), the compiled REAL measuredVerdict
# decision table (the corpse configuration ACCEPTS via the cover prior;
# the contaminated fixtures still reject), the compiled REAL
# stripeWidthFor + calibRetryEligible + the rotated-raster swap fixture
# (standard null, swapped solves), the compiled REAL dense-dot fixture
# (the glare-gradient corpse: the pre-1.4.34 ladder MISSES, the quarter
# leg DECODES) + the v1.4.33 dot-corpse regression pin
python3 scripts/test_v1434.py
# ---- v1.4.35 — THE ALWAYS-FILL + PURE-ANGLE LAWS + THE GREENNESS PLANE
# (P1 the preview geometry incl. the V2 display chain on the compiled-real
# QrPreviewGeom at producer 0/90/180/270; P2 the QR greenness decode on the
# REAL photo fixtures + the synthetic regression + the floor windows)
python3 scripts/test_v1435.py
# ---- v1.4.35b — THE RELOAD-TO-X LAW + THE ERROR OVERLAY/WATCHDOG + THE
# DESKTOP VIEWPORT + THE PER-DOCUMENT GATES (P3-P6; the behavioral dw probe
# rides node)
python3 scripts/test_v1435b.py
# ---- v1.4.36 — THE STOCK-CAMERA PREVIEW + THE FAST LIVE DECODE + THE HOP
# FIX + THE PER-HOST SETTINGS (P1 the net-rotation + posture + measured-
# correction laws on the compiled REAL geometry + the REAL markerArrival;
# P2 the live leg plan on the REAL QrCore + the REAL-photo fixtures at the
# live framing; P3 the UA write gone from the click path; P4 the
# exact-host-first law + the exact-host toggle keys)
python3 scripts/test_v1436.py

# ---- v1.4.37 — THE PROVEN ENGINE + THE PERF ROUND (P1 the CameraX
# migration on the compiled REAL rotateCropY/halfChroma/greenStats + the
# retirement of the hand-rolled stack; P2 the upright crop + the half-res
# green leg + the stats diag; P3 the decouple; P4 the dated qrMeasRot
# migration; P5 the host-first/best-first split law; P6 the README
# anti-recycle standing law; P7 the perf round + the perf budget)
python3 scripts/test_v1437.py

# ---- v1.4.37-beta2 — THE FIELD ROUND II (P1 the gallery orchestrator on
# the compiled REAL decodeGalleryFrame + the ~2 MP-first/full-res-later
# rung law; P2 the WebPool refill; P3 the surface law (the blank park +
# the destination-correct snapshot overlay); P4/P5 the page-layer slide +
# the edge peek (the PURE decision classes); P6 the PTR selection gate;
# P7 the chooser law (the manifest's ONE VIEW face); P8 the reliable
# long-press sheet; P9 the spawned-child Back law; P10 the consumed-once
# intent law)
python3 scripts/test_v1437b.py
python3 scripts/test_v1437c.py

# ---- v1.4.37-beta4 — THE FIELD ROUND IV (P1 the letterbox switch
# overlay + the first-draw fade; P2 the scroll-chain veto + the velocity
# gate + the dwell + the per-site opt-out + the sensitivity row; P3 the
# gesture prefs apply LIVE (the listener registry — never a recreate);
# P4 anchor first, image only when no anchor (the shadow-DOM aware
# probe); P5 background playback default OFF + the per-site opt-IN + the
# stop doors + the dated migration; P6 the settings card grid + hold-
# for-description; P7 the launch-law restore (lazy blobs + the idle
# prewarm — the two-strikes mechanism); P8 the budgeted live miss-plan
# (the two-strikes mechanism); P9 the disk-spilled retained snaps; P10
# the diagnostics upgrade + the session summary)
python3 scripts/test_v1437d.py

# ---- 1y2. v1.4.37 wip5 — the release-prep round (the beta4 field ----
# read-back's five failures + the second strike): P1 the nested-scroll
# authority (unknown NEVER vetoes); P2 the bottom-anchored exclusion +
# the reclaim belt + the DOWN-level diag; P3 the cosmetic doc-start
# mechanism switch (the second strike); P4 the full-viewport snaps +
# the skeleton; P5 the themed link sheet; P6 the Opera-style tiles;
# P7 the diag hygiene)
python3 scripts/test_v1437e.py

# ---- 1y3. v1.4.37 wip6 — THE NEON UI-OVERHAUL ROUND (the "Obsidian
# Voltage / Daylight Paper" spec: the Volt skin as the new default, the
# Bolt Capsule, the Bolt Arc radial quick-menu, the Volt tab deck, the
# Volt start page; every exact color/radius/spring/gesture the spec
# names, replicated in the zero-dependency view system; zero new
# dependencies, the size law holds)
python3 scripts/test_v1437f.py

# ---- 1y4. v1.4.37 wip7 — THE ZEN CALM REFACTOR (the warm-neutral
# re-tune: util/ZenTokens.kt the single source of truth, the
# de-duplicated 4-element capsule chrome + the Zen Quick Sheet (the arc
# retired), the zen tab deck + the two-button trash fix, ZenSubActivity +
# the grouped inset settings (the Opera tiles + the TileTitles
# abbreviations retired), the Workspaces consolidation, the stock
# AlertDialog elimination; versionCode 153 / versionName 1.4.37-beta6
# (the SECOND beta6 refresh — the pre-release asset is REPLACED))
python3 scripts/test_v1437g.py
# v1.4.37-beta7 (Electric Zen — the motion + thumb-zone round: the bottom
# tab strip + the surface trigger, the compact grid, the Arc-Pulse halo,
# BoltHintPopup + the title-only surface, LightningFx + the sound law, the
# spring micro-interactions; versionCode 154 / versionName 1.4.37-beta7)
python3 scripts/test_v1437h.py
# v1.4.37-beta8 (Gemini's declutter + motion round: the bottom bar re-shape
# + the universal arc-pulse, the Motion law, the settings overhaul, the six
# verified bugs, the stock-dialog retirement; versionCode 155 / versionName
# 1.4.37-beta8)
python3 scripts/test_v1437i.py
# v1.4.37-beta9 (Gemini's interaction + hierarchy round — the seven audited
# tasks: the top-bar reload/stop return, the surface cards, the
# swipe-dismiss law, the full-screen lightning, the soft ring, the
# auto-close law, the 4-layer menu hierarchy; versionCode 156 / versionName
# 1.4.37-beta9 — the ring + core pins re-pointed 2026-12-10 by beta10's
# P1/P3 below)
python3 scripts/test_v1437j.py
# v1.4.37-beta10 (the maintainer's four-task round: the HOME-FOOTPRINT LAW
# — the tab-count badge's thick ring back + the 26dp home-glyph box; THE
# ONE SURFACE MENU — the two redundant settings menus merged onto the
# 3-bar's sheet, the hub becomes the searchable index, swipe-down close;
# THE THEME-ACCORDANCE LAW — the Arc-Pulse halo + the Lightning FX follow
# the live theme accent; THE ZEN ACTION SHEET + THE NEW-TAB-IN-GROUP DOOR
# — the redesigned tab/group menus + opening new tabs inside any folder;
# versionCode 157 / versionName 1.4.37-beta10)
python3 scripts/test_v1437k.py
# v1.4.37-beta11 (the Gemini round: THE QUICK SETTINGS SHEET — the surface
# settings rebuilt as the half-screen horizontally-paged 2x4 TILE sheet
# (QuickTiles registry, the fixed All-settings/Customize/Close dock, the
# customizer, the icon audit, the rename); THE DEEP SETTINGS TIER-1 — the
# live-subtitle law + the Quick Settings row + the backup pill + THE HUB
# RETIREMENT; THE COLOUR-ROW FIX — the compact one-line dot sheet + THE
# ONE-MENU LAW — every action menu rides the zen action sheet, the pickers
# stay choiceSheet; THE DESTRUCTIVE FAMILY — Row.danger paints the wipe
# rows; versionCode 158 / versionName 1.4.37-beta11)
python3 scripts/test_v1437l.py
# v1.4.37-beta12 (the matrix round, 2026-12-10: the quick settings 4x4
# MATRIX — 16 tiles per page, the weighted rows that scale to fit, the
# 66% PRE-SIZED rise window, the New-tab | Close-Bolt dock with the red
# power glyph, the pinned-last Customize tile; THE REGISTRY GROWS the
# library family + Bolt AI + Duplicate + the dated beta11 migration;
# THE UNIFIED TILE LAW (Ui.zenTile owns every tile); THE FLICKER FIX —
# the raw-coordinates law (the period-2 oscillation corpse); THE
# GROUP-DESTINY TOGGLES (the duplicate law + the hold-tabs shortcut,
# both default in-group); THE ONE-MENU DEDUP (the tier-1 toggle grid +
# the Library grid + the QR tile + the Bolt AI row + the Ad-blocking
# master row retired from the 3-dot; Site zoom moved home to the site
# sheet) + THE RADIAL EMBER FAMILY (every lightning animation blooms
# from the exact center); versionCode 159 / versionName 1.4.37-beta12)
python3 scripts/test_v1437m.py

# v1.4.37-beta13 (THE DOCK-TILE ROUND): the three-tile last line + the
# customizable middle button, the square-ish tile geometry, the in-sheet
# grid editor, the fast-scroll fix, the colour-row width fix + the group
# sheet swipe-to-delete, the bolt-zoom lightning family + the
# skin-accordance law (the zen surfaces follow the live skin's hue)
python3 scripts/test_v1437n.py

# v1.4.37-beta14 (THE VISUAL-AUDIT ROUND): the app-wide tile unification
# (one canonical side + one rhythm everywhere), the resolution-first
# even spread (no dead band, the clean cutoff border), the big tile
# catalog, the three-slot position-locked dock, the sooner-commit
# dismiss, the read-the-mark animations + the slower-everything law
python3 scripts/test_v1437o.py

# v1.4.37-beta15 (THE SMALLER-TILE + DOCK-BAR RESPONSIVENESS ROUND): the
# 20%-smaller tiles with the compact anatomy + the dense-pack columns,
# the tighter vertical rhythm, the deep settings' list-group breathing,
# the dock's three weighted BAR buttons filling the bottom line, the
# one-time dock-defaults migration (the ai/ai corpse) + the editability
# probe, the tabs-board new-tab entrance, and the responsiveness round
# (the Motion tiers back to the beta8-13 pace, NEW_TAB 520ms)
python3 scripts/test_v1437p.py

# v1.4.37-beta16 (THE DECONGESTION + DIET ROUND — the 108th rung): the
# 4x4 square-grid law (the beta15 5-column dense pack read as
# congestion — FOUR columns on every phone, the honest 20% tile at a
# 56dp floor, the even gaps edge to edge), the no-cutoff strip
# safeguard (every strip MEASURES its host first — the site sheet's
# off-screen buttons are dead), the deep-list breathing round 2 (the
# group gap doubled, taller rows), the menu taxonomy round (the honest
# headers + the re-homed rows), and the diag diet (the
# once-per-document perf-nav line, the ptr probe pref gate, the edgeNav
# idempotence guard)
python3 scripts/test_v1437q.py

# v1.4.37-beta17 (THE SQUARE-ER + ONE-RHYTHM + SECURITY + LAG-DIET
# ROUND — the 109th rung): the square-er tile law (the matrix gap CAPS
# at 16dp — the weighted 4x4 tiles WIDEN into their cells; the editor
# previews the real anatomy), the one-rhythm deep-list spacing (38
# above a label, 16 to its rows, BOTH list families), the recovery
# affordance (the tabs dock's bin glyph -> the restore clock; 'Remove
# folder'), the GM origin gate (the SOP-bypass bridge is dead — a page
# without a matching userscript has no token), the incognito cold-start
# wipe, the local-file VIEW gate, the favicon host law, the off-main
# session save + the trash batch + the diag ThreadLocal stamp + the
# refill guard, the visual audit round 3 (the group color bug, the
# board's one geometry, the sheet hairline, the text rungs, the dead
# panel purge), and the QoL round (paste-and-go, close others, the
# clipboard link row)
python3 scripts/test_v1437r.py

# v1.4.37-beta18 (THE 4x3 + FONTS + TAB-SAFETY + EASIER-CLOSE + uBO
# ROUND — the 110th rung): the quick settings matrix goes 4x3 (three
# rows; the tile height derives from the weighted width ~72dp and the
# rise window retunes 48-62% + a 360dp floor so the tiles land SQUARE;
# the default set trims to eleven + Customize = exactly one page, the
# dated migration), the settings-font family (the +0.5sp default +
# Appearance -> Settings fonts with SEPARATE browser/site pickers),
# the tab-safety round (close others confirms; the group-residue sweep
# deletes the emptied folders on every close path), the easier close
# (10%-or-1200px/s), and THE uBO ROUND (scriptlets + $redirect= the 8
# neutered resources + the ##^ skip + the verdict API + the download-
# only list catalog + the per-page block log)
python3 scripts/test_v1438.py

# ---- v1.4.37-beta19 — the 111th rung: the transition family (the thanos-
# snap close + the bars' dust on scroll as a TESTING tier + Appearance ->
# Transitions), the pre-raster retire (the blank-until-scroll corpse), THE
# FAILED-REQUEST LAW (the superadblocktest 3% corpse: a block FAILS the
# request, the uBO/Brave signal, on all three surfaces) + the catalog's
# four verified new lists, the shield center (the QS tile opens the
# sheet), the uBO-style element picker (drag highlights, tap locks, the
# Block/Wider/Preview/Cancel bar), and THE DEVTOOLS (the console + eval
# prompt, the network verdict feed, the elements picks, the page facts)
python3 scripts/test_v1439.py

# ---- v1.4.37-beta20 — the 112th rung: THE AD-BLOCK VERDICT (the 12%
# corpse: AdGuard Mobile's @@*$app= line allowed EVERYTHING — the
# scope-truth law + the allow-all blanket guard; the crash-proof reload
# law; Peter Lowe's 70 KB guard fix + the AdGuard Base/Mobile-tracking
# catalog; THE DEAD-HOST LAW — a block answers gzip-poisoned, the
# probe-shaped requests stall 7 s then throw so the test sites' own
# aborts fire: the DNS-blocker signal without the DNS; the 8-stall
# budget), THE SNAP-PANEL ROUND (the whole-screen dust corpse: the
# panel-only law + the measured-geometry law; the finer dust — caps
# doubled, grain halved; the re-arm cooldown + one-dust-per-parent),
# THE EDITABLE DEVTOOLS (the $0 live handle + the element editor +
# the dark accord), THE DARK-INPUT ROUND (the input island law + the
# cache heal), and THE QoL ROUND (smart tab groups + site boost)
python3 scripts/test_v1440.py

# ---- v1.4.37-beta21 — the 113th rung: THE JS NET-GUARD (the field
# verdict was never the engine — the bare no-cors probe fetch resolves
# at HEADERS; fetch/sendBeacon/WebSocket wrappers reject with the exact
# uBO dead-host signals through the synchronous netAsk bridge), THE
# PROBE-TRUTH ROUND (the unknown-type law — EasyPrivacy's
# *$ping,third-party catch-all corpse; $removeparam scope-truth; THE
# DNS-GRADE BUNDLE — five more bundled default-on lists incl. HaGeZi
# Multi PRO: 446/482 = 92.5% with the APK's own lists; the catalog
# swap — the "adguardmtrack" French mislabel retired for HaGeZi
# Ultimate), THE WIPE+DISINTEGRATE LAW (the dust front sweeps
# left-to-right with the wind, never the all-at-once blast), and THE
# SERIAL AUDIT ROUND (22 verified fixes from the very beginning of the
# code in serial: the unique-temp atomic write, the download-queue CME,
# the active-same-object close law, the Userscripts empty-match crash,
# the phoenix dead rate caps, the zombie-audio last pause, the
# AudioContext prune, the wrapMap identity key, the DevLog IO-thread
# freeze, the CacheGuard stale-done, the hint that never fired, ...)
# v1.4.37-beta22 (2026-12-12) — THE SIZE ROUND + THE HOST LAW + THE VOICE
# LADDER: the six big filter lists left the APK (on-demand first-run
# fetch; the APK is back under the 3 MB law at 2,525,688 B), the snap
# transition's dust never re-flows the weighted chrome column (the
# white-rectangle + floating-buttons corpse — the HOST LAW) and rides
# with a bitmap slice behind the wipe front (the BITMAP-SLICE LAW), and
# the mic runs the voice engine ladder (the offline system engine first,
# the on-demand whisper WASM engine behind it — no Google, no
# third-party service, the transcript never leaves the phone).
python3 scripts/test_v1442.py

# ---- v1.4.37-beta23 — THE HONEST-ENGINE GATE (the 115th rung) ----
# The net-guard retirement (no web API patched — the z.ai tamper corpse),
# the stall retirement (no Thread.sleep — the lag corpse), the essential
# filter defaults (the trio default-on; the DNS-grade legs opt-in; the
# one-time prune), the dark-island repair (#202124 + white), the lighter
# voice model (moonshine-tiny, transformers 3.7.6 ESM, ~32 MB), the wave
# spectrum, and THE MENTION LAW (the @match contributor mystery closed).
python3 scripts/test_v1443.py

# ---- v1.4.37-beta24 — THE TUNNEL-BLOCK GATE (the 116th rung) ----
# The loopback proxy (a blocked host's CONNECT refuses at the connection
# level — the honest net::ERR_* a desktop blocker gives; the four-beta
# 3-13-percent probe-score corpse dies), the strong defaults (all seven
# lists on; the prune retired), the smart island (no artificial grounds),
# the odd-count image law + the pseudo-bg law + the area-weighted probe,
# the keyboard-bar law (+ its Appearance row), the voice mirror ladder +
# the lightning spectrum + the beta23 mention repair.
python3 scripts/test_v1444.py

# ---- v1.4.37-beta25 — THE ORPHANED-WRAP + README-SPLIT GATE (the 117th rung) ----
# The add-to-home corpse (beta8's stock-dialog retirement left the name
# field with TWO parents — addShortcut died silently, BOTH doors
# unreachable; the dead wrap goes, the ZEN sheet owns the field, the
# AddHomeGateTest legs drive the REAL round-trip RED-proven on the
# corpse tree) + THE README SPLIT (the short front page: features,
# Download up top; MAINTAINER.md: the detailed reference; 14 gates
# re-pointed; test_v1443's front-page @match pin stays on README.md).
python3 scripts/test_v1445.py

# ---- v1.4.37-beta26 — THE WEB-KILLER GATE (the 118th rung) ----
# The beta24/25 tunnel refused EVERY CONNECT a few seconds after launch
# (uBO's privacy list line 1964 — "*$strict3p,ipaddress=0.0.0.0,…" —
# degraded, under the old unknown-option fallthrough, into a catch-all
# .* regex: every request on every non-localhost page BLOCKED; the fix
# skips unknown-option rules and bare-star unscoped blocks), the dark
# parity counter-truth (the nested-counter news-thumbnail corpse), the
# stable IME signal (the adjustResize resize IS the keyboard signal),
# the voice engine chooser + the resumable chunked model download, and
# the negative-space gates (the everyday web never dies at the tunnel).
python3 scripts/test_v1446.py

# ---- v1.4.37-beta27 — THE POPUP-AD GATE (the 119th rung) ----
# The Daily-Star popup-ads corpse (the $popup family never parsed —
# a dedicated popup bucket now feeds a popup gate consulted BEFORE any
# OAuth/ordinary classification: an ad popup dies silently, no window,
# no tab, no prompt; $all joins both worlds) + THE HONEST OPTIONS
# (strict1p/strict3p, $important precedence, $all, the negated $~type
# family — 420 rules the strict-option law used to skip now live; the
# bars hold with clean hosts 0) + THE DARK MASTER-SWITCH (a mode flip
# re-aligns the web; the live sweep applies dark/font changes to every
# open tab without a refresh) + THE PIXEL-TRUTH LOGO LAW (a 24x24 canvas
# sample decides: colorful = content, never inverted — the Google
# profile avatar corpse; the parity probe grows the avatar/logo
# fixtures) + THE VOICE 416-COMPLETION LAW (the encoder was complete on
# disk while the ladder burned 24 attempts at 416s reading "short at=
# 7937661/0" and the bar sat at 0% — the complete signal, the one-byte
# total probe, the moving bar).
python3 scripts/test_v1447.py

# ---- v1.4.37-beta28 (THE WARM-LAW ROUND — the 120th rung): the process-
# start warm + the side-build reload (the engine never stops matching mid-
# reload; the crash floor scopes to the empty first load) + the fast line
# walk + the 72h list auto-update; the userscript document-start
# registration (the shorts-never-render law — the no-bridge start scripts
# ride the same addDocumentStartJavaScript the cosmetic payload rides);
# THE EXACT-HOST DARK LAW (the golden corpse — the site sheet writes the
# EXACT host, the dark pass resolved by BASE domain and never read the
# entries: the university portals that would not darken under a light app
# and the google page that would not go light under a dark app are the
# same corpse, now fixed on the read side + the live toggle); THE EXACT-
# COUNTER LAW (the avatar's weird colour dies — every counter filter is
# the exact inverse F^-1 = contrast(0.9524) hue-rotate(-180deg) invert(1)
# so the composition is identity EXACTLY, and the MC restore is F itself);
# THE SCHEME ASK (a doc-start matchMedia answer for the site's own built-
# in dark before inversion); THE VOICE ROUND (the backoff ladder + the
# per-leg code/mirror diag, the ask-first choice row, the Song search
# leg); THE AUTOFILL VERIFY (the set-verify retry + the always-fresh
# focus + the press/gate evidence); THE UNDO-TOAST THICKNESS LAW (one
# line, middle-ellipsized) + THE SNAP EVIDENCE LINES + the wider diag
# lens (filters ready / voice tier / userscript docstart / dark off).
python3 scripts/test_v1448.py
# ---- v1.4.37-beta29 (THE WRITE-PATH + TEXT-TRUTH ROUND — the 121st rung):
# THE VOICE WRITE CORPSE (the dot-prefix .part names landed the onnx/*
# bodies in a HIDDEN .onnx/ dir while the final rename targeted an onnx/
# dir that never existed — a fully downloaded body died at the last move
# with FileNotFoundException, every time; the same-directory part law +
# the final-parent belt + the beta28 part-name sweep); THE TIDY VOICE
# CARD (the field: the music/download buttons do not fit and come out of
# the wave box — the song chip rides INSIDE the wave row, the action row
# is exactly two pills, the download state keeps the card shape); THE
# DARK TEXT-TRUTH LAWS (the field: black texts stay black on the dark
# inverted background — the url-shape selector (background-image:none no
# longer carves a face-value island), THE SVG-TEXT RIDE (dark-inked svg
# wordmarks ride the flip at any size), THE CANVAS PIXEL TRUTH (a 24x24
# saturation sample drawn from the live canvas: monochrome = glyph class =
# rides), THE CLIP-TEXT RIDE (gradient-clipped headings flip like text),
# all three with census fields svt/cvx/clip); THE DOCUMENT-START DARK
# SEED (the field: "I want it to happen faster" — session-known-light
# hosts get the root filter at document start, before first paint);
# THE AUTOFILL AUTO-FILL-UP (tapping into a login field fills the single
# saved login instantly — Chrome-style; the unlock gate never prompts
# uninvited); THE RELAY LAW (64 KB tunnel buffers + the refuse verdict
# before the head drain — a quarter the syscalls per byte on heavy
# pages).
python3 scripts/test_v1449.py
# ---- v1.4.37-beta30 (THE DEAD-HAND ROUND — the 122nd rung): the dark
# toggle-off contamination kill (the late mutation observer + the mid-walk
# chunk loop both die with the __boltDKrun flag; darkClearJs disconnects
# the observer through the window.__boltDKmo handle — no async
# continuation of the walk ever outlives the inversion, so lazily-loaded
# sections can never again collect dark pins on a page turned light);
# THE LOGO RIDE (a medium transparent-mono wordmark — ink on air —
# samples its pixels and rides the page inversion like text: the black
# dailystar logo flips to white on the dark page); THE BORDER TRUTH (the
# 2 px border-width bump retires — the color clamp already carries the
# contrast, the site's own hairline geometry is never rewritten);
# THE ACTIVE-TAB ERROR LAW (the sad-face overlay only paints when the
# FAILING view's own tab is the active one — a background tab's 403 no
# longer covers the page being read); THE VOICE HOST-THREAD LAW + THE
# LIVE CAPTION (the decode host WebView is built on the UI thread and
# prewarmed while the user speaks — the Done-crash dies — and the
# on-device engine captions live: a WAV snapshot every ~2.5 s decodes on
# the same pipe and the words grow on the status line); THE HTM DOOR +
# THE SAVED-PAGE DOOR (the save sheet offers .htm; the manifest VIEW face
# gains file:// + content:// text/html so file managers offer Bolt for
# .html/.htm); THE DAILYSTAR AD FAMILY (site-scoped element hiding rides
# the shipped list: the DFP blocks, the popup banner, the out-of-page
# popup, the sticky footer, the header regions, the GPT containers);
# THE GOOGLE-PASSWORD DOOR (the framework Credential Manager on API 34+
# — zero new APK bytes — the system picker's consented pair fills through
# Bolt's own iframe-honest relay); THE SEE-IT LAW (the site-sheet dark
# toggle dismisses the overlays so the user SEES the site flip); THE
# FLUSH-HOP LAW (the 64-line diag flush hops off the main thread — the
# typing-cursor stall dies).
python3 scripts/test_v1450.py
# ---- v1.4.37-beta31 (THE EVIDENCE ROUND — the 123rd rung): the round
# worked from the field's own evidence handoff (the OFF-state PDFs show
# the page inverted under a light header while the saved MHT DOM is
# clean). THE LOGO RIDE v2 (the black tds logo.svg at 330x64 missed the
# beta30 law on three gates — the 320 px budget, the data:-only sample,
# the 'logo' photo marker — the budget rises to 384 (512 for .svg), the
# remote srcs sample, the transparency+mono verdict stands); THE MANUAL
# DARK FIXES (the field's ask: hand-edit what the dark engine inverts —
# a per-site directive editor (+ sel invert extra / - sel never invert /
# x sel hide) whose bolt-darkfix sheet rides the dark sheet, the preseed
# and the clear); THE OFF-RESIDUE KILL (every delayed engine leg re-
# checks the live dark state at fire time — the 2.5 s cache-heal and the
# SPA re-decide can never re-invert an OFF host — and a 350 ms post-
# clear verify sweep re-clears the family tabs after a toggle-off);
# THE VOICE QUALITY (moonshine-base — 61 M params, the recognition tier
# the field asks for — + the VOICE_RECOGNITION audio source with the MIC
# fallback + the 1 s caption beat); THE ADLOCK ROUND (the field: score
# 78 + hide the blocker — THE GENERIC-COSMETIC CORPSE: every ##selector
# with an empty domain was dropped at parse since the public birth,
# 13,630 EasyList rules never ran; the generic sheet now rides with a
# 96 KB parse-order budget, and the anti-adblock killer list (the
# EasyList authors' AAK) ships default-on so the blocker-detecting sites
# meet their own walls blocked — plus the AdblockTesterGateTest rung
# pinning all 11 of adblock-tester.com's own probes + the cosmetics
# + the filters-state diag line); THE SHORTCUT CORPSE (the cached home
# grid never rebuilt on a speeddial write — the speeddialGen law); THE
# BAR-DUST PARTICLE LAW (the scroll dust rides particles only — a
# rectangle is impossible); THE DIAG EXPANSION (the dark audit + the
# list state + the voice decode + the shortcut write lines — the
# vaguer-description law).
python3 scripts/test_v1451.py
# ---- 1y-b32. v1.4.37-beta32 — THE RESIDUE ROUND gate (2026-12-14) ----
# Every corpse found in the field's own evidence: THE MODEL-NAME LAW
# (the voice host page still named moonshine-tiny while the engine
# downloaded moonshine-base — every model fetch 404'd, nothing ever
# decoded; the page now takes the model name through the
# %%BOLTVOICEMODEL%% token the host injects, one source of truth);
# THE STALE-SCRIPT KILL (addDocumentStartJavaScript never replaced —
# every dark toggle stacked another script and the ON-era script kept
# re-darkening pages after an OFF toggle; the previous registration is
# now removed on payload change); THE SWEEP'S OWN VERIFY (the global
# dark toggle gains the per-site toggle's 350 ms post-clear verify);
# THE STROKE-TRUTH LAW (the tds hamburger's ink lives on the child
# paths' strokes — monoOf, the rescue and the hairline bump now read
# them); THE ELEMENT DARK PICKER (hold a non-text element -> Invert /
# Keep original / Hide, live-applied, plus the link-sheet dark row);
# THE ENGINE'S OWN SITE-FIX SET (the dailystar banner rules parse at
# every load — a downloaded list can never shadow them again); THE
# 24 H LIST WINDOW + THE TESTER-PROBE TRUTH (fresher lists + the
# device-side score read-back line); THE DEFERRED-INSET LAW (the
# scroll-driven bar hide never resizes the WebView mid-fling — the
# white rectangle's true home); THE ORIGIN FALLBACK (the google-pw
# door retries without the origin when the association law rejects).
python3 scripts/test_v1452.py || { echo "ERROR: beta32 gate failed"; exit 1; }
# ---- 1y-b33. v1.4.37-beta33 — THE CASE-TRUTH ROUND gate (2026-12-14) ----
# The golden corpse and its kin, all from the field's own evidence:
# THE CASE-TRUTH LAW (an SVG element's tagName in an HTML document is
# the case it was WRITTEN IN — lowercase — while the dark engine
# compared UPPERCASE; every svg law since beta27 never ran on a real
# page; all decision points now read toUpperCase()); THE OWN-COUNTER
# SIGNATURE (the walk's filter guard bailed on Bolt's own tag counter
# before the IC ride could land); THE SCHEME-STUB RESTORE + THE
# TOGGLE'S OWN RE-ARM (the light-mode residue's remaining homes — the
# real matchMedia is saved and restored, and the toggle re-arms the
# doc-start registration on the spot); THE NOISE-GATE LAW (the voice
# wave draws above an adaptive floor, a silence-only capture never
# burns a decode, the decode trims to the words); THE AD-WAIT KILL
# (the Send Anywhere countdown's setInterval neutralized by name —
# the uBlock parity ask); THE FULL-HOST EVIDENCE (tunnel refuse lines
# name the subdomain); THE PARALLEL LIST LADDER (the 9-40 s list
# parse rides <= 3 scratch-engine lanes with an order-preserving
# merge); THE SHOW-SIDE DEFER (the scroll-up show defers the WebView
# shrink to scroll-idle — the white rectangle's last home); THE
# GATE'S OWN LAUNCH GUARD (a thrown confirm-credential launch fails
# open + the cancel is named + the Google chip rides the system
# autofill below API 34); THE PAGE-SIDE SCORE READ-BACK (the tester
# family's own score + failed rows land in diagnostics).
python3 scripts/test_v1453.py || { echo "ERROR: beta33 gate failed"; exit 1; }
python3 scripts/test_v1454.py || { echo "ERROR: beta34 gate failed"; exit 1; }
python3 scripts/test_v1455.py || { echo "ERROR: beta35 gate failed"; exit 1; }
# v1.4.37-beta36 — THE COMPLETION-SPOOF + DECOUPLE ROUND (the shield-gated
# TransferAd completion spoof with the dawin3 stub + the script-load spoof
# + the React-fiber belt; the +js(prevent-setinterval) retire; the webDark
# skin-decouple + the lightresidue culprit line; the pw-fill ladder's
# negative probes + the every-focus picker; the mid-IME inset hold; the
# calmer bar hysteresis + the scroll-hide dust retirement + the toggle
# diag; the voice pipe warmup + persistence + the bounded live window +
# the stage lines; the particle diet + the session-health extension; the
# tester fail-row labels; the fresh-or-copy containers with the Profile
# cookie clone + the teal marker; the app-start vc= stamp).
python3 scripts/test_v1456.py || { echo "ERROR: beta36 gate failed"; exit 1; }
# v1.4.37-beta37 — THE OUTCOME + COALESCE ROUND (the brain's brief verified
# live before coding — the send-anywhere bundle re-read REFUTED the fiber-
# retires-the-link suspect; the real holes: the blind run loop, the
# octet-stream garbage exemption, the reload storm): the dl result outcome
# line + the failure-listener twin + the anchor-promise garbage guard +
# the page re-request leg; the late + full-document lightresidue twin with
# the renderer scheme readback + the pool want/spare line; the navfail
# blocked-resource line + the error-overlay shield-off offer; the bars
# one-beat law + the cap-restart kill + the wobble-pair guard + the
# animate verdict; the voice VAD auto-stop + the best-result commit; THE
# RELOAD COALESCE (the gen=1..4 corpse: one debounced parse after the
# toggles/downloads settle + the unchanged-skip).
python3 scripts/test_v1457.py || { echo "ERROR: beta37 gate failed"; exit 1; }
# ---- 1z0. v1.4.37-beta38 — THE REAL-SELECTOR + HONEST-TRUTH ROUND ----
# Every claim of the brain's beta38 brief was verified against the live
# code + live web before coding (the standing review law); the REFUTED
# claims are named in the rung's own header: resolvedSiteDark was already
# decoupled (the stale comment that fed the misread is corrected), the
# wide-btn selector matched nothing in the live bundle (the re-request
# leg NEVER clicked — the REAL button ladder replaces it), and the
# renderer readback's stub poisoning (window.matchMedia IS the
# darkSchemeJs stub when armed) is cured by reading through the saved
# ORIGINAL (__boltMM) with stub=1|0 naming the armed state. The
# container honesty (multiprofile bit + the no-isolation sheet/toast +
# the manager-null document.cookie fallback), the voice MEDIAN band (the
# quiet-mic dyn bar starved the VAD silence window) + the relative trim
# gate, the show-side one-beat + the wobble depth release, the tester
# full-row identity (service::row + the probe URL + the census
# fallback), and the navfail site= segment.
python3 scripts/test_v1458.py || { echo "ERROR: beta38 gate failed"; exit 1; }
# ---- 1z1. v1.4.37-beta39 — THE LOG-SURVIVAL + VOICE-TIER ROUND ----
# Every claim of the brain's beta39 brief was verified against the live
# code + a real compile before coding (the standing review law); the
# disagreements are named in the rung's own header: P0's Diag wipe was
# CONFIRMED live (CAP=64KB did f.delete() — the whole log wiped
# mid-test; the rotate-keep-tail + the flush door + the trim/stop sleep
# legs land), the theme root-cause is a STALE webDark pin (the only two
# write sites are the explicit toggles — the stale-pin migration + the
# theme line land), the send-anywhere + navfail asks were
# ALREADY-LIVE (beta38's ladder), the voice asks SPLIT (the tiny fast
# tier lands; the system-recognizer-primary ask was already the default;
# the multi-thread WASM ask is refuted-in-practice — the
# loadDataWithBaseURL host cannot carry COOP/COEP, the lane is 1 by
# construction and the page now reports it honestly), the flash corpses
# were the switch-side covers (the skeleton + the snap edges painted the
# skin's webBg — both resolve the page's own theme now + the
# early-scroll canvas guard), the download .part moves to filesDir (the
# resume state outlives the process), the popup child gains the
# download door + the kind= lines, and the svc=0 login chip reads the
# device's truth.
python3 scripts/test_v1459.py || { echo "ERROR: beta39 gate failed"; exit 1; }

# ---- 1z2. v1.4.37-beta40 — THE SECRET-GATE + MEMORY-KILL + RENDERER-
# SCHEME ROUND ----
# Every claim of the brain's beta40 brief was verified against the LIVE
# code + a real compile before coding (the standing review law); the
# round's own disagreements are named in the rung's header and ride the
# handback: the tunnel corpse was WORSE than the brief's read (the
# request line went to the CLIENT's stream — the origin never saw ANY
# request line; the first header played it -> 400), the P0 pressure pass
# COMPOSES with the beta39 idle leg (no gate amendment needed), the P6
# container ladder lands legs 1/2/4 (the separate-process leg refused
# with reasoning), the P7 streaming tier honestly deferred (the
# fast-live lane + the multi-thread arm are the measurable first legs).
# The G0 gate is the round's own law-arm: the secret scan runs at step
# 0a, at the upload door, and at every push (the pre-push hook).
python3 scripts/test_v1460.py || { echo "ERROR: beta40 gate failed"; exit 1; }

# v1.4.37-beta41 (188) — the renderer-scheme leak's COMPLETION round (one
# bug only, the brain's brief): the brief's two headline changes were
# verified against the live tree and were already beta40's own (the
# disagreement + evidence ride HANDBACK.md); what this round ships is the
# leak's remaining legs — the REAL renderer read at page-commit (the
# __boltMM probe; beta40's "theme commit" line was an echo of the armed
# scheme — the leak's own detector was blind), algdark_supported= on
# every webview= scheme line (the installed build's own answer to the
# darkening-opt-out question), the POPUP child's raw construction (the
# leak's last construction site — nightCfgContext wrapper + opt-out +
# the first-nav target re-resolve), the Settings Save-diagnostics-as-txt
# share sheet, and the Robolectric context-law probes (the in-sandbox
# RED->GREEN instrument: night caller + light scheme => wrapper base
# NIGHT_NO; the beta39 raw-swap shape fails that probe).
python3 scripts/test_v1461.py || { echo "ERROR: beta41 gate failed"; exit 1; }

# v1.4.37-beta42 (189) — the DARK-CANVAS round (one bug only, the brain's
# brief; the beta41 renderer fix is proven landed by the field log — TDS
# reads theme commit dark=0 renderer=0 stub=0 + lightresidue n=0): the
# canvas is the PAGE'S stand-in, not the UI's — the WebView background
# still followed the SKIN, so a light-resolved page under a dark Bolt UI
# sat on a dark canvas ("flash canvas=dark page=light door=switch
# snap=1", the black rectangle mid-scroll, the dark letterbox/skeleton
# at the switch). Every stand-in surface now paints the PAGE-RESOLVED
# pair (resolvedSiteDark ? webBgDark : webBgLight — Fx.webBgLight is the
# new theme-blind light arm): the construction canvas (buildWeb), the
# re-assert pass (applyWebDark — the repaint target itself), the repaint
# compare (repaintCanvasNow now EXPECTS the light canvas under a light
# page; the old compare agreed with the corpse), the switch skeleton +
# its title's own text arm, and the snap overlay's letterbox bars. The
# flash lines read the canvas's ACTUAL arm (canvasIsDark, pre-repaint):
# canvas=light page=light is the GREEN line on TDS under a dark UI; a
# canvas=dark page=light names a stale canvas that just got repainted.
# The Robolectric CanvasPairTest is the RED->GREEN instrument (a dark
# skin + light-resolved host => the constructed canvas IS webBgLight;
# per-site-dark hosts keep the dark arm under both skins).
python3 scripts/test_v1462.py || { echo "ERROR: beta42 gate failed"; exit 1; }

# ---- 1z-103. v1.4.37-beta43 gate: THE DARK-MODE-STICKS ROUND (the
# renderer's prefers-color-scheme follows the THEME'S isLightTheme
# attribute, not the configuration's night bit — the beta35-42 night
# config armed a bit nobody read; the compensating darkSchemeJs stub was
# the only dark half and every dark-side clear killed it, so
# github/cricinfo reverted to light seconds after going dark, and toggles
# needed a manual refresh). THE LAW this round carries: the WebView's
# context THEME flags the PAGE-RESOLVED scheme (Theme.Bolt.WebScheme.Dark
# isLightTheme=false for a resolved-dark host — the site's own dark
# CSS/JS activates and PERSISTS; .Light for a resolved-light host), and
# the scheme is re-asserted LIVE at the four doors where drift surfaces
# (the site toggle, the global sweep, the doc-start arm pre-paint, the
# commit pass) — no manual refresh, no torn loads. The dark-side branches
# strip Bolt's own paint without touching the page's scheme
# (darkStripJs); the full darkClearJs (matchMedia restored) runs ONLY on
# the light-resolved legs. The stub's __boltMM marker now rides below the
# real check — stub= names the WRAPPED state; theme commit's GREEN line
# for a dark site is dark=1 renderer=1 stub=0. The Robolectric
# SchemeThemeTest is the RED->GREEN instrument (the scheme context's
# THEME resolves the flag; the born WebView's wrapper base carries it;
# the live assert flips it, idempotently).
python3 scripts/test_v1463.py || { echo "ERROR: beta43 gate failed"; exit 1; }

# ---- 1z-104. v1.4.37-beta44 gate: THE DARK-ENGINE POLISH ROUND (two
# regressions of the beta43 win, which itself must not regress —
# cricinfo renderer=1 stays the stable form). FIX A — cricinfo dark
# reverts on refresh/scroll: the verdict cache held 'light' for a
# resolved-dark NATIVE site and the late-flip that pulled Bolt's
# inversion never WROTE the healed verdict back, so every later document
# re-seeded and re-inverted (the refresh flash) and only a clean SPA
# re-probe window healed it. THE LAW: the late flip writes native-dark
# into the verdict cache (live-state guarded) and names the heal in its
# diag line — dark late-flip host (verdict native-dark); the renderer=1
# hold and the strip-not-clear discipline already landed in beta43 (the
# field log's own stable theme-commit lines proved them — no change).
# FIX B — dhakatribune homepage thumbnails inverted (article imgs
# fine): the sheet pins a counter on inline-style background-image
# elements through its ATTRIBUTE selectors — CSS-level, unconditional —
# but the walk's counter vision only ever saw the NI/DK classes, so an
# inline tile nested inside a class-countered card carried a counter no
# parity code could see (odd chains, starved MC, frozen lazy parity).
# THE LAW: the walk sees the inline flavor everywhere it decides parity
# (inCounter / ancInv / the parityEl recursion toggle / the reEval
# load-path recompute — each element counts ONCE), and the sheet's
# under-counter MC rule gains the inline variants so the restore
# out-specifies the odd-count exemptions. The parity_probe_beta44 (22
# legs: RED on the beta43 tree S2/S3/S4, GREEN here) is the
# RED->GREEN instrument, run by the gate's section C.
python3 scripts/test_v1464.py || { echo "ERROR: beta44 gate failed"; exit 1; }

# ---- 1z-105. v1.4.37-beta45 gate: THE THEME-STATE ROUND (three precise
# fixes; beta43/44 must NOT regress — renderer tracks the site, the
# dhakatribune thumbs stay correct). FIX 1 — follow-system always light
# (confirmed on the live tree): Prefs.isDark() theme==2 compared the
# stored bit with ==1 while onCreate fed setUiMode the RAW masked value
# (0x20 night / 0x10 day) — never 1 — so Follow system resolved light for
# every system state. THE LAW: setUiMode normalizes at the boundary; the
# bit re-reads at onResume (before the re-theme hash) and the
# manifest-handled uiMode door (onConfigurationChanged — new) rides the
# same posted recreate channel: a live system dark/light flip applies
# without a restart. The RED->GREEN instrument: PrefsFollowSystemTest
# (Robolectric — the raw-mask leg fails on the beta44 tree). FIX 2 —
# cricinfo dark "not staying" (the 12-17 field log's toggle storms): the
# site-toggle ON leg and the sweep's dark-ON half called darkInvertNow
# UNCONDITIONALLY — the scheme assert they run first had already let the
# native-dark site paint its own dark, and the sheet+walk stacked Bolt's
# inversion on top = the double-inverted LIGHT page for the 2.5 s window.
# THE LAW: darkApplyOrHold probes first — a page already painting itself
# dark rides the strip-hold (sheet=0, no walk, the verdict WRITTEN
# native-dark, named in the diag "dark native-apply <host> src="); the
# audit read-back moves INSIDE the probe callback AFTER the strip so the
# audit line proves the post-decision state (sheet=0 walk=0) and grows
# the renderer segment (r=/stub=). The strip-not-clear discipline
# (beta43) is unchanged — the disagreement with the brief's darkClearJs
# ask is on the record in HANDBACK.md. FIX 3 — the light-mode "Normal"
# chip invisible: the Volt chip branch hardcoded the dark half (the
# white wash pill + the dark text constants) — white-on-white in light
# mode. THE LAW: the live tokens (the polarity-flipping wash +
# ZenTokens.textPrimary/textSecondary).
python3 scripts/test_v1465.py || { echo "ERROR: beta45 gate failed"; exit 1; }

# ---- 107. v1.4.37-beta46 gate — THE PRESENCE-vs-PAINT ROUND ----
# ONE BUG: cricinfo per-site-dark stays light — beta45's doors probed
# with darkProbeJs whose capability family (color-scheme, meta
# theme-color, theme attrs) reports a site HAS a dark variant, not that
# it paints dark NOW; cricinfo declares the capability but defaults
# light, so native-apply stripped Bolt's paint off a still-light page.
# THE FIX: darkIsNowJs (paint signals lead; a painted LIGHT canvas
# VETOES every capability signal; the capability family speaks only on
# transparent grounds — the color-scheme canvas law) decides at the
# doors (native-apply/force-apply isDarkNow=), the late-flip (the
# force-hold line + the false-verdict write), the commit door (the
# native-site/force-apply read-backs), the cache-heal and the SPA
# re-probe. THE CRASH GUARD: the config-recreate door can never loop
# (hash-before-recreate + the pending flag + the door's own diag line)
# and the pressure cap/UNCAUGHT/rendererGone wiring keeps its laws.
python3 scripts/test_v1466.py || { echo "ERROR: beta46 gate failed"; exit 1; }

# ---- 108. v1.4.37-beta47 gate — THE DARK-FIRST PAINT + CONTENT-PRESERVE
# ROUND ---- ONE COHERENT BUG: dark-first paint + content preserve.
# FIX 1 — the cricinfo country flags inverted in dark mode: a tainted
# (cross-origin) small img was guessed into the inversion by the
# v1.4.24 intrinsic-size proxy (a flag is intrinsically tiny -> read as
# an icon asset -> the ride flipped its colors). THE LAW: colorful
# content NEVER rides the inversion — pixels decide when they can
# (pixMono), the flag/country/emoji/sprite URL markers join the photoish
# family, and the tainted/unknown class PRESERVES at face value unless a
# CLEAR glyph signal speaks (a data:URI, an icon-named wrapper); the
# census grows flg/unk so the device readback decomposes the preserves.
# FIX 2 — the dark loading canvas on ALL doors: the resolved pair
# (resolvedSiteDark ? webBgDark : webBgLight) repaints at the SITE-TOGGLE
# and GLOBAL-FLIP (sweep) doors now (construction/switch/snap-overlay/
# skeleton already painted it since beta34/40/42) — the white screen
# before a dark-resolved site loads dies at the door that armed it.
# FIX 3 — THE SEED-FIRST LAW: the doc-start seed fires when resolved-dark
# AND (cache LIGHT OR cache UNKNOWN — the first visit — OR a per-site
# dark override); NEVER when cache==native-dark (github); the native-dark
# protection for the unknown half rides INSIDE darkPreseedJs as THE SEED
# GUARD (the doc-start isDarkNow: paint lead + THE VETO + the capability
# family on transparent grounds — a page already painting dark is never
# double-inverted whatever the cache says). RED->GREEN instrument:
# scripts/dark_flags_probe_beta47.py (the node mock-DOM harness) — RED on
# the beta46 tree (the flag RODE, no guard), GREEN here.
python3 scripts/test_v1467.py || { echo "ERROR: beta47 gate failed"; exit 1; }

# ---- 109. v1.4.37-beta48 gate — THE NATIVE-DARK DETECTION + FULLSCREEN
# VIDEO TRUE-COLOR ROUND ---- ONE COHERENT BUG: native-dark detection +
# fullscreen video true-color. FIX 1 — THE RENDERED-VIEWPORT LAW: the
# 12-18 field log's youtube corpse had TWO layers. The deeper one: the
# beta46-born darkIsNowJs shipped BRACE-BROKEN (one extra closing brace)
# — every evaluateJavascript threw a SyntaxError, every res came back
# null, every dark door read "light" and force-inverted (every
# isDarkNow=0 in the log, zero native-site lines); the per-round node
# probes exercised their own shapes and NEVER the probe, and
# check_dark_js never syntax-checked it. THE LAW: the probe is
# REWRITTEN on the rendered viewport — elementFromPoint at the CENTER
# (weight 4) + the four 8%-inset CORNERS (weight 1), walking each hit's
# ancestors to the first OPAQUE background; dark visible paint => 1 (the
# youtube/freebuff/anikoto class reads DARK: native-apply, its own
# dark), a LIGHT visible majority is the only veto left, the capability
# family (color-scheme, meta theme-color, the html attrs —
# data-color-scheme joined, the preseed's own github law) speaks only on
# neutral grounds; the sample's weights ride window.__boltDkVp and the
# decision lines carry vp= through logDarkVp. The verdict cache
# PERSISTS to disk (bolt_dark_verdicts: darkVerdictDiskPut rides every
# write, the seed gate + the commit door fall through with
# darkVerdictDiskGet, the wipe mirrors) so a known native-dark host
# never arms the doc-start seed on a later visit. THE SYNTAX-GATE
# WIDENING: check_dark_js now node-checks EVERY dark JS method — a dead
# probe can never ship twice again. FIX 2 — THE FULLSCREEN TRUE-COLOR
# LAW: the sheet pins the exact counter on the fullscreen family
# (video:fullscreen + :fullscreen + ::backdrop carry F^-1; the media
# inside :Fullscreen goes filter:none — the double-counter stack
# killed) AND the native fs door strips Bolt's whole paint at
# onShowCustomView (darkFsStripJs, the standing strip discipline, the
# had-sheet readback) restoring at fs hide (darkFsRestoreJs + the walk,
# live-state guarded, both exit paths incl. the in-PiP death) with the
# "fs dark strip/restore" diag pair; the mid-fs guard in darkInvertNow
# defers a commit/SPA invert inside the fullscreen tab to the door.
# RED->GREEN instrument: scripts/dark_fs_probe_beta48.py (the node
# mock-DOM harness) — RED on the beta47 tree (youtube read light, no fs
# family, no disk layer, darkIsNowJs SYNTAX ERROR), GREEN here.
python3 scripts/test_v1468.py || { echo "ERROR: beta48 gate failed"; exit 1; }

# ---- 110. v1.4.37-beta49 gate — THE BRAND-LOGO RASTER-DATA ROUND ----
# ONE COHERENT BUG: colorful raster data:URI favicons rode the root
# inversion on google search results — the YouTube circle PINK not red,
# the FB white-f BLACK-on-blue not white-on-blue, the IG gradient off.
# ROOT (verified against the live tree exactly as the brain briefed):
# monoOf's IMG ladder treated EVERY data: URI as a CLEAR glyph — a
# raster data: that pixMono could not sample (undecoded at walk, or the
# PIX_MAX=48 budget) got a STRONG mono verdict and rode the
# hue-APPROXIMATE F (#FF0000->#FF9393 PINK, #FFFFFF->#000000,
# #1877F2->#3DA0FF — verified numerically), and the defer gate's
# !rides leg never re-decided it (the log's signature: google
# small=3064 mono=2073/2984 pix=0-2 unk=1). THE FIX LAW: the data:
# branch SPLIT — data:image/svg KEEPS the mono claim; a raster data:
# with pixMono===null returns NULL (UNKNOWN, the __boltDR marker) so
# ridesFlip's unknown leg PRESERVES at face value and the defer queue
# re-decides once the sampler can speak; the defer gate grows the
# __boltDR leg (raster-data unknowns queued regardless of decode
# state); rePass RESETS the sampler budget (cnt.pix=0 per sweep — the
# walk's closure never reset, the stranding corpse); the census grows
# dur= (the raster-data unknowns preserved). RED->GREEN instrument:
# scripts/dark_logo_probe_beta49.py (the node mock-DOM harness with
# the per-element pixel-truth canvas mock + the controllable timer
# queue) — RED on the beta48 tree (the colorful raster data: RODE),
# GREEN here. The dated re-points: v1423/1424/1425/1426/1449
# census+reader, v1424/v1467 data: pins, v1467 ordering + window, the
# beta47 probe's dataGlyph (svg), v1426/v1427 harness canvas mocks.
python3 scripts/test_v1469.py || { echo "ERROR: beta49 gate failed"; exit 1; }

# ---- 111. v1.4.37-beta50 gate — THE YOUTUBE RED-SVG RESIDUE ROUND ----
# ONE COHERENT BUG: the YouTube red favicon STILL rides the inversion on
# google (pink-purple) — FB/IG fixed by the beta49 raster split, but the
# YouTube rides the SVG mono path beta49 never touched. ROOT (verified
# numerically against the live formulas): gray()'s extreme-lum shortcut
# (lum<=0.25 OR lum>=0.75 without a saturation guard) read #FF0000
# (spread 255, lum 0.213) as MONO INK -> the inline-svg paint law mono'd
# the vivid brand glyph -> rode F -> #FF9393 PINK (the #FFFF00 lum 0.928
# leg the latent twin); AND monoOf's data:image/svg blanket return true
# never looked at the payload (a colorful svg-data brand logo rode
# unconditionally). THE FIX LAW: (1) THE SATURATION BOUND — the
# extreme-lum shortcut requires spread<=64 (near-black ink rides: TDS
# navy #040D33 spread 47; vivid red/yellow preserve); (2) THE SVG-DATA
# PAINT-READ — atob/decodeURIComponent the payload and read the declared
# paints (fill=/stroke=/stop-color= + the style form + the KC keyword
# map): vivid -> preserve, all-mono -> ride, unreadable -> NULL + the
# __boltDV defer leg (the beta49 raster law carried to the svg-data
# class); (3) THE AUTOPSY DIAG — the mono census decomposes into
# mg/md/mp (+ mi named rides) and the darkAutopsyJs reader + the 'dark
# autopsy' line name the exact door each favicon took (tag|scheme|
# branch|hex — the brain's own autopsy ask). RED->GREEN instrument:
# scripts/dark_logo_probe_beta50.py (the node mock-DOM harness with the
# paint-read fixtures + the gray-law unit) — RED on the beta49 tree
# (the red svgs RODE; gray(#FF0000)=true) / GREEN here; the beta49
# probe stays GREEN (FB/IG hold). The dated re-points:
# v1423/1424/1425/1426/1449/1469 census+reader (+mg/md/mp/mi),
# v1424/v1467/v1469 the paint-read pin + the named-leg mi pin + the
# defer-gate __boltDV join + the rides seg windows 1400->2000.
python3 scripts/test_v1470.py || { echo "ERROR: beta50 gate failed"; exit 1; }

# ---- 112. v1.4.37-beta51 gate — THE VECTOR-FIRST SVG ROUND ----
# ONE COHERENT BUG (the owner's ask: fix BOTH as one — the intermittent
# purple AND the blur — one root: SVG media handled as RASTER). THE
# COLOR CORPSE: monoOf's IMG ladder runs pixMono BEFORE the svg-data
# paint-read and pixMono never skipped SVG — the 24x24 raster sample
# (>=8 percent saturated else MONO, cached per-src) OVERRIDED the
# deterministic paint-read when it read mono (transparent padding /
# currentColor / anti-alias at 24 px) -> the red SVG rode F -> PURPLE;
# the lucky sample or the budget-null -> RED — the oscillation (the
# owner's 12-18 log: mp=231 pixel-mono verdicts on google, the
# preserved list LOST IMG|dsvg|pr|#EA4335). THE BLUR: a preserved SVG
# keeps the counter F^-1 under the root F — the double resample of a
# tiny vector icon. THE FIX LAW: (1) THE VECTOR-FIRST LAW — pixMono
# returns null for data:image/svg BEFORE the cache (never sampled,
# never cached, never re-decided by pixels; svgDataMono + the inline
# gray() paint law are the SVG authority); (1b) THE LENIENT DECODE —
# the base64 is cleaned before atob (url-safe pair, foreign chars, the
# %4===1 tail, padding) so the paint-read reads everything the BROWSER
# reads (the round's own completion — the strict atob was stricter
# than the browser and stranded glyphs); (2) THE CRISP EXPERIMENT —
# the walk pins __boltCR on every PRESERVED svg medium (svgMedia) +
# the crisp CSS (image-rendering + will-change:filter + translateZ(0)
# — render hints only, the color law cannot regress through it) + the
# cr census + the __boltCRE sample + the darkSvgCrispJs reader + the
# 'dark svgcrisp' line (tag|css|nat|dpr|flt — the A/B keep-or-rollback
# numbers). RED->GREEN instrument: scripts/dark_svg_probe_beta51.py
# (the node mock-DOM harness with the determinism pair + the lenient
# pair + the reader unit + the crisp arm) — RED on the beta50 tree
# (18 non-vacuous failures) / GREEN here; the beta49+beta50 probes
# stay GREEN (beta50 case 8 dated re-point: the unreadable no-authority
# class preserves — the pixel re-decide it pinned was the corpse).
# The dated re-points: v1423/1424/1425/1426/1449/1469/1470 census,
# v1470 arrays, v1424/1425/1426/1470 readback.
python3 scripts/test_v1471.py || { echo "ERROR: beta51 gate failed"; exit 1; }

# ---- 113. v1.4.37-beta52 gate — THE INLINE-SVG CHILD-FILL ROUND ----
# ONE COHERENT BUG (the owner's 12-19 log on beta51: the favicon STILL
# intermittently purple — the pixMono SVG-skip landed (mp=0 md=0 mi=0,
# zero IMG|dsvg, all rides svg|inline|sg) but was NOT the whole root).
# THE REMAINING ROOT: monoOf's SVG branch, root fill=none + stroke=none
# -> childStrokeDark reads child STROKES ONLY — the red play-button is
# a child FILL (no stroke) -> null -> gray(cs.color) = the INHERITED
# gray -> TRUE -> rides F -> PURPLE. THE FIX LAW: (1) THE CHILD-PAINT
# LAW — childPaintDark reads FILLS+STROKES with the beta50 saturation
# bound (a VIVID child paint preserves through the cp door with the
# REAL hex; a dark child paint still rides; the root-none fallback
# consults child FILLS BEFORE the inherited gray); (2) THE VIVID-RIDE
# DIAG — the sg ride mark records the ACTUAL vivid hex + the VIVID-RIDE
# watchdog (cnt.vr + __boltVR + the vividride= segment) surfaces the
# favicon's door even under 825 gray rides (the first-8 cap was blind);
# (3) THE CRISP ROLLBACK — the whole __boltCR arm RETIRES (the owner
# DROPPED blur: composited-layer memory cost, no crisp gain). RED->GREEN
# instrument: scripts/dark_svg_probe_beta52.py (the node mock-DOM harness
# with the child-shape extension + the watchdog gap case + the reader
# unit) — RED on the pristine beta51 worktree / GREEN here; the
# beta49+beta50+beta51 probes stay GREEN (the beta51 crisp cases dated
# re-pointed to the rollback law). The dated re-points: v1452 the
# childPaintDark name + selector + both call sites, v1423/1424/1425/
# 1426/1449/1469/1470/1471 the census cr->vr + the readback tails +
# the v1470 arrays + the v1471 section B (the crisp pins -> the
# rollback law).
python3 scripts/test_v1472.py || { echo "ERROR: beta52 gate failed"; exit 1; }

# ---- 114. v1.4.37-beta53 gate — THE VERDICT-CAP WIDENING ROUND ----
# ONE COHERENT BUG (the owner's 12-19 14:18 log on beta52: the favicon
# STILL rode — the beta52 vivid-ride watchdog NAMED it: vr=1 +
# vividride=svg|inline|sg|#D93025, Google red, vivid — the beta52
# handback §6/§8 + probe case 6a predicted exactly this 8-cap gap).
# ROOT: childPaintDark's verdict loop caps at seen<8 painted children;
# the red play-button is the 9th+ painted child (the mono circle/rect
# shapes first), so the loop never reaches it -> dark=true -> rides via
# sg; the watchdog scans seen<16 and finds it (vr=1 — the diag named
# what the verdict missed). THE FIX LAW: the verdict scan widens
# seen<8 -> seen<32 (>= the watchdog's 16, margin for deeper icons;
# bounded 32 getComputedStyle reads, root-none SVGs only — negligible);
# the vivid veto already wins after the loop, so the widened cap alone
# closes the door — the vivid 9th child is now SEEN -> preserved
# through the cp door with the REAL vivid hex; childVividHex ALIGNS to
# the same 32 bound (the watchdog's coverage may never fall below the
# verdict's — the rides that remain are root-paint doors the verdict
# never consults, and there the watchdog is the only diag voice). THE
# HONEST BOUND: a vivid child beyond the 32nd painted shape still
# rides (documented). RED->GREEN instrument:
# scripts/dark_svg_probe_beta53.py (the node mock-DOM harness) — RED
# on the pristine beta52 worktree (the honest 8-failure read: the bug
# + the deeper margin + the alignment + the static law) / GREEN here;
# the beta49+beta50+beta51+beta52 probes stay GREEN (the beta52
# probe's case-6 gap block dated re-pointed to the new law — the
# widening closed the gap it pinned; test_v1472's watchdog pin
# re-pointed seen<16 -> seen<32).
python3 scripts/test_v1473.py || { echo "ERROR: beta53 gate failed"; exit 1; }
# scripts/dark_svg_probe_beta54.py (the node mock-DOM harness) — RED
# on the pristine beta53 worktree (the honest 13-failure read: the bug
# + the IMDb pair + the root-stroke and both legs + THE RESCUE DOOR
# in isolation + the static law) / GREEN here; the beta49+beta50+
# beta51+beta52+beta53 probes stay GREEN (the beta52 + beta53 probes'
# case-6 other-door riders dated re-pointed to the beta54 law — the
# riders PRESERVE now, vr=0, the __boltVR tripwire stays armed).
python3 scripts/test_v1474.py || { echo "ERROR: beta54 gate failed"; exit 1; }
# scripts/test_v1475.py (THE TRUE-COLOR ARM — rung #116): the sheet rules +
# the one queue door + the manager (bounds, popover feature check, the
# animated retire, the scroll epoch, the dialog mute, the dead hand, the
# teardown) + the diag (darkTcSampleJs + the tcpix draw) + the version
# pins; the render-fidelity probe (the F(F^-1) loss math) and the REAL
# Chromium run of the shipped darkSmartJs (dark_tc_probe_beta55: RED on
# the pristine beta54 worktree — #C04338/#E5B671/#028AEE, 0 clones — /
# GREEN here).
python3 scripts/test_v1475.py || { echo "ERROR: beta55 gate failed"; exit 1; }
# scripts/test_v1476.py (THE VERDICT-MARGINS ROUND — rung #117): the
# grounds-aware light-veto (darkIsNowJs: light majority + dark grounds =
# a content island -> native-dark; the vp diag carries g=dk|lt|tr) + the
# commit-door re-probe (the cached-native-dark verdict re-probes the
# current paint: dark -> strip + the 2.5 s heal; light -> force-apply +
# the verdict healed in both stores + the cache-override breadcrumb) +
# the node mock-DOM probe (dark_verdict_probe_beta56: RED on the
# pristine beta55 worktree / GREEN here) + the version pins 203/
# 1.4.37-beta56.
python3 scripts/test_v1476.py || { echo "ERROR: beta56 gate failed"; exit 1; }
# scripts/test_v1477.py (THE PRE-THEME-RACE ROUND — rung #118): the
# commit door SETTLES before deciding — never force-or-strip on the
# instant paint (the cached-native-dark branch arms 'dark settle-armed'
# + postDelayed(~500 ms) + the live-state guards, then darkIsNowJs
# decides: paint dark -> settle-strip + the native-dark verdict in
# both stores + the 2.5 s heal backstop; paint light -> settle-force
# + the light verdict in both stores; the immediate beta56
# cache-override retired — it raced the JS theme into the chess.com
# double-invert BRIGHT corpse) + the node mock-DOM + FAKE-CLOCK probe
# (dark_verdict_probe_beta57: RED on the pristine beta56 worktree —
# the sim's force@0 -> DOUBLE-INVERT@400ms / GREEN here) + the frozen
# darkIsNowJs verdict set byte-untouched + the version pins 204/
# 1.4.37-beta57.
python3 scripts/test_v1477.py || { echo "ERROR: beta57 gate failed"; exit 1; }
# scripts/test_v1478.py (THE APPLIED-THEME CONSULT ROUND — rung #119): the
# verdict function itself reads the site's own dark theme — the
# capability family (computed color-scheme:dark + the six html theme
# attrs + the bare dark attr + the html dark class) now rides BETWEEN
# the dw-win and the viewport light-veto, so an APPLIED dark theme
# outranks a light CONTENT island (the chess.com board) -> native-dark
# in BOTH cache paths (chess.com is cache-LIGHT so beta57's settle —
# the native-dark branch only — never ran for it; the force-hold's
# vetoed '0' kept the sheet over the site's own dark wrapper =
# DOUBLE-INVERT = BRIGHT). The meta theme-color stays AFTER the veto
# (the meta-only anonymous-github class); the family moved WHOLE (one
# attrs list, the old post-veto copies retired); the door/preseed/TC
# arm byte-untouched; darkSpaProbeJs embeds the function by reference
# so the SPA re-decide inherits the fix. The node mock-DOM probe
# (dark_verdict_probe_beta58: the attrs/computed-colorScheme/html-
# class/META mocks — RED on the pristine beta57 tree / GREEN here) +
# the beta56/57 verdict probes' attrs guard case re-pointed '0'->'1'
# BY LAW (it IS the chess.com shape) + test_v1466/test_v1476's
# family-order pins re-pointed + their windows widened 8000->16000
# (the beta57 widen precedent) + the version pins 205/1.4.37-beta58.
python3 scripts/test_v1478.py || { echo "ERROR: beta58 gate failed"; exit 1; }
# v1.4.37-beta60 (P2, the pre-pass's own find) — THE STRAY STAMP
# CORPSE (beta59's e25676d): the v1479 wiring landed AFTER the phase
# close line, so the ladder runner (run_gates.py splits the gates
# segment at the first phase-stamp line) NEVER extracted test_v1479
# — the beta59 "#120 rung" claim rode a ladder that ended at
# test_v1478 (#149). release.sh itself ran the gate (the else-branch
# executes past the stray call) — the corpse is the LADDER's
# blindness + the bookkeeping. THE FIX: the stray line dies; ONE
# phase close ends the gates block after v1480; the ladder now
# counts 151 rungs (v1479=#150, v1480=#151).
# scripts/test_v1479.py (THE DARK-STABILITY + GREY-DEPTH ROUND — rung
# #120): one coherent "dark stability + depth" bundle (the brain's
# beta59 brief, MAINTAINER 33a7754; the owner's 12-21 15:11 beta58
# log: chess.com starts bright ~2 s; the Play Store juggles; the Via
# grey depth + the white masks): (1) the cached-LIGHT branch takes the
# SAME settle the native-dark branch takes — no immediate force at the
# commit instant — PLUS the early THEME-WATCH (a MutationObserver on
# <html>'s attribute/class/color-scheme family, MediaHook.darkWatchJs,
# strips the INSTANT an applied dark theme lands + the Java re-probes
# at ~300/800/1500 ms catch a wrapper-div theme; near-zero bright
# window); (2) THE FLIP HYSTERESIS — every decision read records into
# the session ledger (darkLastRead) and the strip->force flips (the
# settle-force leg, the cache-heal backstop) need TWO consecutive
# agreeing reads (a lone transient records + defers — the flip-hold
# line; the Play Store juggle dies); the DARK direction stays
# single-read (the async-dark v1.3.91 safety net — the frozen law, a
# named asymmetry in the handback); (3) THE GREY DEPTH — root
# contrast(1.05)->0.9 (white->#0D dark-GREY, the #F5->#16/#E8->#21
# elevation ladder), every F^-1 counter 0.9524->1.1111 (the exact
# inverse; the CFLIP signature follows) + THE SHADOW DAMPING rule
# (the pre-invert white low-alpha shadow that replaces the site
# shadows — the Play Store white masks die) + the TC clone exemption.
# The node fake-clock probe (dark_stability_probe_beta59: the door
# sim + the observer run + the grey model — RED on the pristine
# beta58 tree / GREEN here) + the version pins 206/1.4.37-beta59.
python3 scripts/test_v1479.py || { echo "ERROR: beta59 gate failed"; exit 1; }
# scripts/test_v1480.py (THE GREY-FLOOR + FORCE-PIN ROUND — rung #121):
# one coherent "depth + stability + regression" bundle (the brain's
# beta60 brief, MAINTAINER 5cff0f8; the owner's 12-21 16:43 beta59
# log: the NEW aggressive white border around many elements — the
# beta59 blanket white box-shadow; the grey floor still invisible at
# k=0.9 (#0D reads black); the Play Store "does not stick many
# times"): (1) THE SHADOW RETIREMENT — the blanket family carries
# box-shadow:none!important now (the site shadow REMOVED, not
# re-tinted; the white 0.24-alpha shadow lightened dark-pre-invert
# edges into the post-invert LIGHT ring = the white border; depth
# rides the grey ladder, never added shadows; the TC exemption +
# the autofill lanes stay); (2) THE GREY FLOOR — k=0.8 (white ->
# #1A, #F5 -> #22, #E8 -> #2C, black -> #E6) with EVERY F site and
# EVERY F^-1 counter flipped together to the EXACT counter 1.25
# (0.8 x 1.25 = 1.0000, no rounding class; the CFLIP walk-guard
# signature follows); (3) THE BUILT-IN FORCE-DARK PIN —
# play.google.com (exact-host, never the google.com base; the user
# toggle outranks): the seed rides every document (reason=
# force-pin), the commit-door cached read pinned LIGHT, the light
# branch skips the observer + the watch probes, the settle
# force-forces unconditionally, every strip leg guarded (the
# late-flip force-pin-hold, the SPA re-decide, the toggle/sweep
# doors, the watch probe). chess.com stays native — every non-
# pinned path byte-identical (the frozen beta41-59 set). The
# dark_depth_probe_beta60 run (the pin-policy detection + the
# fake-clock door sim incl. the pinned store + the white-ring
# model + the grey-floor model): RED 24 failures on the pristine
# beta59 worktree / GREEN here + the version pins 207/
# 1.4.37-beta60.
python3 scripts/test_v1480.py || { echo "ERROR: beta60 gate failed"; exit 1; }

# ---- 1y. v1.4.37-beta61 — THE TC DOC-ANCHOR + SMOOTH-SCROLL ROUND ----
# one owner-bundled beta (the brain's brief 09f863e + addendum 0279777;
# the owner's 19:45 beta60 field log: "it felt pretty laggy at times").
# TWO rungs, wired BEFORE the single phase close (the beta60 §6.2 law):
# scripts/test_v1481.py (THE TC DOC-ANCHOR — rung #152): the clones ride
# DOCUMENT coordinates (position:absolute; the P0 lab: the top-layer
# popover's CB is the ICB at document origin — no per-pass body-rect
# subtraction); tcPos dirty-checks; the scroll door narrows to inner
# scrollers (document scroll fires ZERO JS); the layout doors (load/MO/
# fonts.ready); the shared IO cull + the cap eviction (the over-cap
# permanent exclusion dies); the anim heuristic on doc coords (the
# false-anim corpse dies); the teardown truth (listeners/rAF/IO/MO).
# scripts/test_v1482.py (THE SAMPLER SCROLL ARM + THE FPS DERIVE + THE
# PTR STAND-DOWN — rung #153): the scrollLive latch arms the frame
# sampler on plain scroll; DiagSummary.fpsFromSamples (fpsAvg/fpsMin/
# ftJank/ftN) fills the every-session n/a; the PTR DOWN stand-down +
# the chain=skip word; the frozen refutations (the sleep table, the
# SwitchSnapStore budget, the beta16 gate, the nested authority, the
# beta4 storm-free law). RED->GREEN: scripts/dark_tcsync_probe_beta61.py
# + scripts/scroll_perf_probe_beta61.py — RED confirmed on the pristine
# beta60 worktree / GREEN here (the ~44 reads + 88 writes per scroll
# step on a 22-clone page -> ZERO).
# scripts/test_v1483.py (THE WEIGHT ROUND — rung #154): the waive belt
# (applyRendererPolicies waive=!media&&!visible at both sites — the
# no-media never-waive crash root dies; the didCrash=false no-escalation
# stays; the waive-vector diag rendererPolicies tabs med vis waive), the
# two-wave warm (the light-wave job filter + the idle gate + the 45 s
# cap + the background priority + the light-stage-never-records-fp law),
# the weight table + the performance profile (the owner's switch,
# default OFF — never a silent cut), the cosmetic diet (the comma-grouped
# sheet at the SAME admitted selectors + the lazy proc first pass + the
# composition line), the weight-budget summary keys. RED->GREEN:
# scripts/weight_probe_beta62.py — RED on the pristine beta61 worktree
# (the no-media vector waives 0 of 113; the 103 KB per-selector sheet;
# the monolithic warm) / GREEN here (112 of 113; 23 KB at the same
# selectors; the staged warm).
python3 scripts/test_v1481.py || { echo "ERROR: beta61 gate failed"; exit 1; }
python3 scripts/test_v1482.py || { echo "ERROR: beta61 gate II failed"; exit 1; }
python3 scripts/test_v1483.py || { echo "ERROR: beta62 gate failed"; exit 1; }

# ---- 1y2. v1.4.37-beta63 — THE PRESET ROUND (rung #155) ----
# the owner's directive ("make 4 filter presets in the surface setting
# shield. Make it Fast, Balanced, Strong, Ultra"): ONE pref filterPreset
# derives the effective built-in set + the cosmetic budget + the
# scriptlet/procedural gates + the wave composition (the beta62
# performance profile retires INTO the preset: ON -> balanced, OFF ->
# strong, files-on-disk -> strong, fresh -> balanced — protection
# preserved for every existing state, the default's move to Balanced is
# the deliberate, NAMED change); the picker (Fast/Balanced/Strong/Ultra
# radio rows + the live weight from the weight table) replaces beta62's
# profileRow at the TOP of Filter Lists, <=2 taps from the Shield; a
# manual list toggle snapshots + moves to Custom (shown); Fast runs NO
# heavy wave (the load IS complete); the fingerprint + the cssCacheKey
# carry the preset (no stale build, no stale sheet on a tier switch);
# the preset tag rides the ready/weight/state/summary lines. RED->
# GREEN: scripts/preset_probe_beta63.py — RED on the pristine beta62
# worktree (one monolithic all-on set for every user; no sj/proc gates;
# no preset tag anywhere) / GREEN here (fast 0.81MB / balanced 5.33MB /
# strong 10.48MB — materially different engines).
python3 scripts/test_v1484.py || { echo "ERROR: beta63 gate failed"; exit 1; }

# ---- 1y3. v1.4.37-beta64 — MAKE FAST ACTUALLY FAST + SMOOTH CHATGPT
# (rung #156): the owner's 13:16 beta63 field log read rules=313047
# ms=4229 pss=333.4MB preset=fast while the weight table said 8178/0.8MB
# — the catalog opt-ins (adguardbase+hageziult, measured on the frozen
# fixtures: fast4 ~12K vs fast4+those two ~318K, the owner's 313047 in
# the band) rode the Fast parse under beta63's "catalog rides beside
# every tier" law, and the weight line iterated the built-in keys only.
# THE LAWS THIS ROUND: the fast-truth gate (the catalog + custom lists
# parse only in NON-fast tiers — under fast the ready build IS the four
# built-ins + customRules + site fixes, ~12K rules / ~0.8MB, the
# weight the picker always named); the honest weight line (cat=/cd= +
# the total sums EVERY parsed source — the rules= vs total=
# contradiction class dies); the capability-settle (a dark-capable
# streaming SPA — chatgpt.com — under the dark renderer arms the
# cached-light branch's own ~500ms settle and strips WITHOUT ever
# arming the walk/MO/TC: the ChatGPT lag root); the ~500ms streaming
# throttle (the walk/TC/scriptlet observers coalesce to one trailing
# pass per window — the trailing pass ALWAYS lands; moc/mop census +
# the mo-coalesce diag); the tunnel fast-path (under fast the override
# clears — no request pays the loopback hop; the block answers the
# interceptor's poison directly, the named fast-tier trade). RED->
# GREEN: scripts/fast_truth_probe_beta64.py — RED on the pristine beta63
# tree (the ungated catalog loop + the blind weight line + no capability
# consult + the per-mutation observers + the unconditional tunnel) /
# GREEN here.
python3 scripts/test_v1485.py || { echo "ERROR: beta64 gate failed"; exit 1; }

# ---- 1z4. v1.4.37-beta65 — THE CLEVER-WORKAROUND SPEED ROUND (rung
# #157): the owner's 23:14 beta64 field log (Via 29s, Bolt 38s —
# "optimise more, find clever workarounds without breaking existing
# stuff, use online sources"). THE LAWS THIS ROUND: the instant-seed
# premise honestly corrected (the docstart preseed has carried the FULL
# darkFallbackCss sheet — measured 3.5KB — since beta47; the brief's
# '186B marker' claim refuted against live code; the new instant-seed
# diag line names the verdict + the sheet bytes); the cached-force
# late-flip hysteresis (the google force->strip->force juggle dies: a
# stored-LIGHT verdict's strip needs TWO consecutive dark reads — a
# single transient read holds + one +2.5s confirm; unknown-verdict
# hosts, the watch probes and the settles stay byte-identical so the
# chatgpt capability-settle law holds); the startUpWebView API
# (androidx.webkit 1.15.0->1.18.0; the official cold-start recipe at
# BoltApp.onCreate, executor-carried, api=1/api=0 lines, the prewarm
# fallback); the two-scheme WebPool (a second opposite-scheme spare arms
# through the guarded refill — one construction per idle window; the
# MODERATE+ trim shrinks the pool back to one; take=hit want=light is
# the two-scheme proof; the scheme-truth law byte-identical per spare);
# the deferred onCreate restore (the main pass parses ONLY the active
# entry — the phoenix law; the background tabs fill off-main behind the
# first paint; the partial-list save gate holds and the onStop flush
# completes the fill synchronously first — a partial session NEVER
# writes); the speculative-loading eval (PRECONNECT adopted at the
# omnibox open — the engine origin warms, zero page bytes; PREFETCH +
# PRERENDER refused: Chromium-internal bytes the per-site
# noAds/tunnel-tier guards cannot see). RED->GREEN:
# scripts/instant_speed_probe_beta65.py — RED on the pristine beta64
# tree (no hysteresis, one-scheme pool, no startup API, the synchronous
# full restore, no preconnect) / GREEN here.
python3 scripts/test_v1486.py || { echo "ERROR: beta65 gate failed"; exit 1; }

# ---- 1z5. v1.4.37-beta66 — THE REGRESSION-RECOVERY ROUND (rung #158,
# counted from the run_gates extraction — 157 live before this one): the
# owner's 12:09 beta65 field log (Via 32 s / Bolt 71 s vs the beta64
# baseline's 29 s / 38 s; dhakatribune finish=18506 mc=2040; startup
# webview ms=1200; dropped touches). THE LAWS THIS ROUND: the startUpWebView
# REVERT (the app-start diag block loads the provider on main and defeated
# the API's off-thread init, racing it — the call is dropped, webkit back
# at 1.15.0, the WebPool prewarm carries the cold start exactly as
# beta64, the 'startup webview api=removed' line is the evidence); the
# FAST REBALANCE (Fast = the 4 light lists + EASYLIST — the display-ad
# core, ~63K live rules, in the FIRST wave: fast runs no light stage,
# its single full load parses EasyList with the rest so the ads are
# blocked from page 1; the wave/budget/scriptlet gates unchanged; the
# fast-truth gate unchanged — the catalog stays OFF fast; the picker
# NAMES the inclusion, never silent); the TOUCH GATES (WebPool's
# noteTouchActive latch set from dispatchTouchEvent DOWN/UP/CANCEL gates
# the refill's entry — +500 ms re-arm, never mid-gesture — and the
# restore's posted merge — +300 ms deferral, the flush path stays
# synchronous per the process-death law); the spike lines ('main
# spike=<ms> src=pool|restore' when >32 ms) + the touch-latency probe
# ('touch latency=<ms>' on the >100 ms dropped-touch class); the net
# tally ('net tally host=<base> blocked=<n> allowed=<n>
# bytesBlocked=<n>KB(est)' per page — the ad-blocking PROOF, the 48
# KB/request conservative estimate named). RED->GREEN:
# scripts/recovery_probe_beta66.py — RED on the pristine beta65 tree
# (the raced startup call + webkit 1.18.0 + the EasyList-less Fast +
# no touch gates + no tally) / GREEN here.
python3 scripts/test_v1487.py || { echo "ERROR: beta66 gate failed"; exit 1; }
# v1.4.37-beta67 — rung #159 (THE EFFICIENCY ROUND: the E2 bake-off's
# lab-negative record + the SPA repetition-dedup, the real-idle refill
# window, the per-tab net tally, the heavy parse off the launch path
# onto firstPaint; 158 live before this round)
python3 scripts/test_v1488.py || { echo "ERROR: beta67 gate failed"; exit 1; }
python3 scripts/test_v1489.py || { echo "ERROR: beta68 gate failed"; exit 1; }
# v1.4.37-beta69 — rung #161 (THE ADBLOCK CONSULT FIX: the tab-derived
# pageHost survives the IO thread + the named catch + the baseline guard
# + usable=; 160 live before this round)
python3 scripts/test_v1490.py || { echo "ERROR: beta69 gate failed"; exit 1; }
# v1.4.37-beta70 — rung #162 (THE INSTANT-LOAD ROUND: the loading
# indicator completes at the USABLE point — onPageCommitVisible + dark
# settled + ~400 ms stability, never onPageFinished; the ad-probe
# proves live blocking at every filters-ready; the E2 device-leg debug
# toggle ships OFF with the whole E1 cascade gated behind it; 161 live
# before this round)
python3 scripts/test_v1491.py || { echo "ERROR: beta70 gate failed"; exit 1; }
# v1.4.37-beta71 — rung #163 (THE LOAD-INDICATOR ROBUSTNESS ROUND: the
# loading indicator can never strand again — the start-anchored watchdog
# (uxPollBar anchors at START, the deadline max((finish|start)+2.5s,
# start+12s) ALWAYS reachable; bar=watchdog names the commit-less
# backstop class — the owner's bmd read commit=-1 usable=-1 finish=40940
# with no load-bar line ever, closed) + the FIRST-USABLE CLAMP (a late
# dark correction never pushes usable past commit+1200: dark sites'
# bar completes at commit+1600 worst case vs beta70's commit+2900; the
# ux-nav measurement layer stays byte-identical, its usable= unclamped —
# the divergence intentional and honest) + the immediate-hide completion
# mark at both doors + the tcpix hot-path retirement (the beta55
# composited-pixel proof auto-call software-drew the WHOLE WebView into
# a ~4.4MB ARGB bitmap on the main thread per dark late-re-probe —
# retired, the method stays for manual diag; the bmd jank nav class) +
# the E2-trap catch honored (darkEngineE2 default NOT flipped); 162 live
# before this round)
python3 scripts/test_v1492.py || { echo "ERROR: beta71 gate failed"; exit 1; }
# v1.4.37-beta72 — rung #164 (THE NATIVE-DARK PROMOTION + THE
# TOUCH-DROP DIAGNOSTIC ROUND: the owner's E2 device read validated the
# native paint — Bolt 33.13 s vs Via 29.87 s, near parity, cricinfo
# FASTER; the E1 filter engine was the ~15 s culprit — so the native
# darkener is the DEFAULT, VERDICT-GATED: allowed(true) for a
# light/unknown-verdict host, allowed(false) for a learned native-dark
# verdict (the site's own dark, no double-dark); the verdict probe
# KEEPS LEARNING under the native paint (the commit door's learning
# leg — the E2-trap guard closed by learning, not by standing down) so
# a new native-dark host heals after its first visit (the named trade:
# one brief first-visit double-dark); the E1 paint legs (the inversion
# sheet, the 2.5 s late re-probe, the lightresidue walks, the docstart
# dark riders) stand down under the default; the engine choice rides
# Appearance (Native default / Classic E1 — the 2-tap law) + the
# touch-drop diagnostic (dispatchTouchEvent: a tap-shape DOWN on the
# active tab's own WebView with no click/nav in ~800 ms logs 'touch
# drop host= kb= load= renderer= downToNav=<ms|-1>'; a late nav names
# the delayed-click class; the viewport-meta record per nav carries
# the double-tap-zoom correlation; NO blind touch fix — the next field
# log names the cause, the fix rides beta73); 163 live before this
# round)
python3 scripts/test_v1493.py || { echo "ERROR: beta72 gate failed"; exit 1; }
# v1.4.37-beta73 — rung #165 (THE TOUCH-CLICK REGISTRATION PINPOINT +
# THE DHAKATRIBUNE VARIANCE BAND: the beta72 touch-drop diagnostic
# measured DOWN->NAV and fired false positives — qwen-chat taps that
# never navigate by design, home taps misattributed to the omnibox's
# src=typed nav; the round fixes the INSTRUMENT to DOWN->CLICK: the
# page-side click counter (MediaHook.clickCounterJs — __boltClickN the
# DOM clicks + __boltPon the pointerup/touchend input-arrival witness;
# THE SPLIT discriminates dispatch-drop (pon=0) vs synth/tap-hold
# (pon=1) vs registered), the elementFromPoint hit-test gate (only a
# CLICKABLE target arms the check — the qwen/empty-area false positives
# die), the src-attribution (only src=tap|link answers a pending tap —
# the omnibox misattribution killed), the fling= field (scrollLive at
# DOWN), the line 'touch drop host= kb= load= renderer= clickable=1
# fling= pon= downToClick=<ms|-1>' + the late window (the delayed
# click / the delayed src-gated nav); + the per-nav finish-phase
# breakdown 'ux phases host= commitToPaint= paintToFinish=
# adTailSettle= tailReq=' (the Choreographer first-paint stamp + the
# ~700ms ad-tail settle poll) so the Dhakatribune ad-tail variance
# separates from code; NO blind touch fix — the fix rides beta74 from
# the data; 164 live before this round)
python3 scripts/test_v1494.py || { echo "ERROR: beta73 gate failed"; exit 1; }
# v1.4.37-beta74 — rung #166 (THE KEYBOARD-OPEN CLICK FIX + THE
# TAIL-REQUEST BREAKDOWN: the beta73 log ANCHORED the drop class —
# 'kb=1 clickable=1 pon=1 downToClick=-1' = the input arrived, the
# target was clickable, the IME was open, no click synthesized — so
# the round delivers the click ON THE DOWN HIT-TEST TARGET: the
# page-side __boltTD anchor (the DOWN read's elementFromPoint+closest
# element) + the repair leg at ~450 ms (touchDropRepair — el.click(),
# a REAL click event: a link navigates, a button acts; the gates: hit=
# 1 + kb=1 (the ANCHORED class ONLY — a kb=0 drop is un-anchored, no
# blind fix) + the baselines landed + no in-window nav answer +
# page-side atomic no-click-yet + pon-arrived) + the proof line 'touch
# repair kb-click host= downToClick='; the ~800 ms check then reads the
# incremented counter -> clean SILENT (the drop line STOPS for the
# covered class — the fix's own proof); the element-gone repair leaves
# the drop line as the honest failure channel; the investigated-and-
# refuted candidate recorded: defer-the-IME-hide-resize (the system
# adjustResize window resize is not deferrable app-side + Bolt's own
# padding already rides the beta36 mid-IME hold); + the
# tail-request breakdown (measurement-only): the 128-entry
# verdict-consult ring on Tab recorded at noteNetTally (the ONE
# chokepoint every verdict site rides) + the 'ux tail host= top=
# <host:type:verdict xN> blocked= allowed= slowest=<host> <ms>' line
# at the settle — the ad-initiator chain BY NAME vs the page's own
# lazy resources; the perf FIX rides beta75 from the data, NO blind
# blocking change; 165 live before this round)
python3 scripts/test_v1495.py || { echo "ERROR: beta74 gate failed"; exit 1; }

# ---- 1y-75. v1.4.37-beta75 — THE EDGE-NAV TAP FIX + THE REDIRECT-BAR
# CONSOLIDATION + THE PRECONNECT PROBE (rung #167, counted from the
# run_gates extraction — 166 live before; the brain's beta75 brief at
# MAINTAINER b6abf28; the owner's beta74 field log anchored the pon=0
# dispatch drop: the edgeNav OnTouchListener returned TRUE on DOWN
# within the 22dp band, consuming edge taps — the WebView never saw
# the DOWN). T1 the observe-on-DOWN / intercept-on-MOVE law: the
# overlay is the exclusion-rects host only (a plain View never
# consumes — the tap falls through and CLICKS first try); the
# activity-level observer arms on the z-faithful band hit + the
# selection veto, and only a horizontal MOVE past slop (dx>14dp,
# dx>dy*1.5) pushes a synthetic ACTION_CANCEL and owns the swipe to
# the UP (EdgeNav.decide commits back/forward; the toolbar-swipe's
# own pattern); T2 the redirect-bar consolidation: the redirect-hop
# detector (src none|link + within ~6s of the previous hop's
# start-or-commit + NO user DOWN between + the same base domain or
# an auth-shaped URL) flags the doc (Tab.uxBarHop) and the show
# sites skip ONLY the GONE->VISIBLE re-show (one bar per user tap;
# the per-hop measurement lines stay honest); T3 the preconnect
# probe: the SERP's own top-5 external hosts warm at the search
# commit (Profile.preconnect, zero page bytes) + the 'spec preconnect
# serp/hit' lines — the ux-nav tap->commit deltas carry the proof, NO
# blocking change (the tail is the page's own CDN resources).
python3 scripts/test_v1496.py || { echo "ERROR: beta75 gate failed"; exit 1; }

# ---- 1y-76. v1.4.37-beta76 — THE HANGING-RESOURCE LOAD-EVENT FIX +
# THE AD-NETWORK COVERAGE + THE WEBVIEW INPUT PROBE (rung #168, counted
# from the run_gates extraction — 167 live before; the brain's beta76
# brief at MAINTAINER 7c537c5; the owner's beta75 field log: the 20 s
# Dhakatribune finish — commitToPaint=15 FAST, paintToFinish=20432,
# the LOAD EVENT waited ~20 s on a HANGING ALLOWED resource the
# post-finish tail line could not see; cricinfo usestoryteller.com x42
# ALLOWED = the ad-network class Via blocks). T1 the load-time slowest
# measure: 'ux loadslow' at finish — the ring's load-window top= + the
# page's OWN resource timings for slowest/hanging (the honest proxy:
# the Java interceptor cannot see an allowed request's completion)
# + the bounded load-event grace (after usable+6s, still loading, a
# known-ad consult gets the block; the in-flight kill named
# impossible; NO stopLoading — the b65 lesson); T2 the ad-network
# coverage: the curated evidence-checked host-root set (verified
# missed at host-root by the Fast preset's live lists 2026-12-25)
# blocks at the consult BEFORE the DOCUMENT early-return, NON-MAIN-
# FRAME only — the ad iframes + subresources get the poison and the
# load event stops WAITING on them; the content-CDN law (alicdn/
# githubassets/hscicdn NEVER); T3 the WebView input probe: BoltWeb's
# DOWN/UP arrival stamps + the drop line's arrived= bit + the
# companion 'touch input arrived=' line + the visualViewport pinch
# mapping (the zoomed tap's TRUE target; unpinched identical).
python3 scripts/test_v1497.py || { echo "ERROR: beta76 gate failed"; exit 1; }

# ---- 1y-77. v1.4.37-beta77 — THE MONOTONIC REDIRECT-BAR FIX + THE TAP
# UP-ARRIVAL PROBE + THE REDIRECT-CHAIN COLLAPSE (rung #169, counted
# from the run_gates extraction — 168 live before; the brain's TWO
# beta77 briefs — the user prompt's monotonic-bar brief at MAINTAINER
# 4cebc1a + the repo-head redirect-chain-collapse brief at 6a6436bd,
# the union the hands shipped; the owner's beta76 field log: scores
# 12.33 / 13.91 / 13.45 IMPROVED, hanging=none everywhere, cricinfo
# BEATS Via; the two remaining complaints: the "second reloads ...
# SECOND progression of the top progress bar" (the double-load = the
# google /url?q= -> www.youtube.com -> m.youtube.com chain — the
# beta75 consolidation gated the bar VISIBILITY on a hop but NOT the
# WIDTH: L16439 resets vProgress to 20dp on the www->m hop and the bar
# re-progresses) + "tap registering still feels like an issue" (the
# input probe names arrived=1 pon=0 + the 1052 ms late nav — the tap
# REGISTERED; the delay was the CHAIN resolving). T1 the monotonic
# redirect-bar: the width reset gated by !uxBarHop (a fresh load
# resets, a hop keeps the current width) + the onProgressChanged
# max(current, newProgress-width) clamp + the Volt sparkline's own
# capsuleFloorPct clamp; the frozen beta75 GONE->VISIBLE gates stay
# (a suppressed hop never re-flashes); the per-hop measurement stays
# honest. T2 the tap UP-arrival probe (NO blind fix — the fix rides
# beta78 from the data): the BoltWeb inputUpSeq baseline/re-read (the
# up= bit — the release witness) + __boltPonAt in MediaHook's counter
# arm (the renderer's synthesized-pointer stamp) + the 'touch synth
# arrived= up= downToPointer= downToClick=' line naming
# UP-never-arrived vs renderer-synth vs SPA-preventDefault. T3 the
# redirect-chain collapse: Redirects.unwrapGoogle (the google /url?q=
# indirection — the open-redirect guard: only an absolute http(s)
# target; the adult/3rd-party/tracker doors re-run on the REAL target)
# + Redirects.mobileRewrite (the curated www.youtube.com->m.youtube.com
# hop — THE DESKTOP-PREF GUARD: a site set to desktop is never
# rewritten; the field-proven hop only, the widen-never-blind law) +
# the 'redirect unwrap'/'mobile rewrite' diag lines + ONE load (the
# return-true leg aborts the indirection hop). THE UA-PARITY EVIDENCE
# on the record: the default UA is ALREADY the mobile chromeUa (a UA
# change cannot remove the www->m hop — the rewrite is the parity Via
# actually ships).
python3 scripts/test_v1498.py || { echo "ERROR: beta77 gate failed"; exit 1; }

# v1.4.37-beta78 rung #170 — THE CONTENT-CUT REVERT + THE CONTENT-INTEGRITY
# PROBE: the beta76 T2 ad-network over-block REVERTED WHOLE (the curated
# ADNET_HOSTS host-root set + the isAdNetworkHost classifier + the
# interceptor consult gate + the engine leg + the grace flip + its
# machinery — usestoryteller.com IS the cricinfo stories widget, "the
# stories in cricinfo did not load at all with adblock on"; the beta76
# 'cricinfo beats Via' win was ARTIFICIAL, the stories did not load; the
# SEVENTH brain self-correction; the b64 site-break lesson repeated) +
# the content-integrity probe (instant_load_probe_beta78: the widget's
# requests ALLOWED + the stories render; the extraction names any set
# that dares return; the gate-keeper law — a content widget is NEVER
# blocked, every future ad-network addition is gated by it) + the
# escapes whole + the loadslow measure stays + the frozen set (the E2
# default + the verdict-gate + the consult fix + the ad-probe + the
# watchdog bar + the edgeNav observe-on-DOWN + the preconnect + the
# load-time slowest + the monotonic redirect-bar + the mobile rewrite +
# the click-registration diagnostic + the unclamped layer).
python3 scripts/test_v1499.py || { echo "ERROR: beta78 gate failed"; exit 1; }
# v1.4.37-beta79 (rung #171 — 170 live before, counted from the run_gates
# extraction): THE FINAL PERF ROUND — T1 the COMPLETED-BAR guard (both bar
# show sites skip the re-show/resize when the tab's uxBarAt != 0 — the
# subresource re-show after the usable completion is dead; the next
# onPageStarted resets and shows normally) + T2 the DIAGNOSTIC DIET
# (Prefs diagInstrument default FALSE + the Appearance "Field diagnostics"
# toggle; the pure-diagnostic legs gated: the ~800/2400 ms touch-drop
# re-checks + the latency probe + the frame sampler + the tail watcher +
# the loadslow read; the functional legs stay: the E2 dark probe, the
# cosmetic injection, the media hook + click-counter arm, the userscripts,
# the load-bar usable poll, the beta74 keyboard-open repair — the DOWN
# read rides the anchored class only) + T3 the CONSULT FAST-PATH
# (FilterEngine.fastAllow — the engine's own probe legs re-run; a
# provably-clean host returns null before the verdict + the ring writes;
# the block decision never changes; the consult diet counters +
# the net-consult line's avgNs=/fast= read) + the frozen set (the E2
# default + the beta78 content-integrity revert + the monotonic hop bar +
# the mobile rewrite + the edgeNav observe-on-DOWN + the preconnect + the
# watchdog bar + the ad-probe + the unclamped measurement layer) + the
# version pins 226/1.4.37-beta79 + the About order + the RED transcript
# (scripts/v1437b38/) + the probe run.
python3 scripts/test_v1500.py || { echo "ERROR: beta79 gate failed"; exit 1; }
# ---- v1.4.37-beta80 (THE ARENA VISUAL MERGE) rung #172: the visual
# arrival + the coexistence (the runner INSIDE the beta79 completed-bar
# guard) + the 10-feature preservation list + the identity skips + the
# size diet; plus the arena branch's own visual fidelity gate (brought
# with the merge; its fx reference paths re-pointed to
# scripts/arena_fx_reference/ with a dated note).
python3 scripts/test_v1501.py || { echo "ERROR: beta80 gate failed"; exit 1; }
python3 scripts/test_arena_visuals.py || { echo "ERROR: arena visual gate failed"; exit 1; }
# ---- v1.4.37-beta81 (THE CI CUTOVER + THE QUICK-SETTINGS SHIELD SLIDER)
# rung #174 (173 live before, counted from the run_gates extraction): the
# 5-stop slider (Off/Fast/Balanced/Strong/Ultra) replaces the binary master
# switch in the quick-settings shield sheet — the level name above the
# slider, the escalating tint, the snap + the CLOCK_TICK haptic + the
# contentDescription, the LIVE preset apply through the picker's own channel
# (setFilterPreset + syncPreset + fetchMissingAsync + requestReload) — plus
# the "This site" row retired from the shield sheet ONLY (the site menu
# keeps every per-site escape), the beta69-80 preservation list re-pinned,
# the CI-cutover pins (the workflow file + its byte-identity + the two
# runner-corpse fixes), and the version pins 228/1.4.37-beta81 + the About
# slide + the RED-on-pristine-beta80 probe transcript
# (scripts/v1437b81/red_shield_slider_probe.txt).
python3 scripts/test_v1502.py || { echo "ERROR: beta81 gate failed"; exit 1; }
# ---- v1.4.37-beta82 (THE SHIELD SEGMENTED-PILL + THE TAB-SWIPE LIST-ORDER
# + THE FRESH-INSTALL DEFAULTS) rung #175 (174 live before, counted from
# the run_gates extraction): the beta81 skinny SeekBar slider becomes a
# real SEGMENTED PILL (ShieldLevelControl.kt — programmatic, the five stops
# ARE Bolt's own presets, the theme-aware palette + the Motion-scaled anim
# + the haptics-gated tick + the a11y, tap + drag with snap-to-detent) with
# the status chip + the caption + the counter in the sheet header, and THE
# COMMIT-ONLY LAW (the preset callback fires on release/tap — never a drag
# frame); the tab-swipe walks the FLATTENED DISPLAYED order (the tabs
# view's own arrangement, folders inlined contiguous — the direction + the
# no-wrap clamp untouched); the fresh-install tile defaults gain the
# common actions (Desktop site joins the eleven) with the never-re-picked
# migration (a customized store is NEVER clobbered) + the preservation
# list + the version pins 229/1.4.37-beta82 + the About slide + the
# RED-on-pristine-beta81 probe transcript
# (scripts/v1437b82/red_shield_pill_probe.txt).
python3 scripts/test_v1503.py || { echo "ERROR: beta82 gate failed"; exit 1; }
python3 scripts/test_v1504.py || { echo "ERROR: beta83 gate failed"; exit 1; }
python3 scripts/test_v1505.py || { echo "ERROR: beta84 gate failed"; exit 1; }

# v1.4.37-beta85 (the feat/features-fixes -> wip/v1437 TRUE 3-WAY MERGE,
# 2026-12-27) — THE ROUND GATE: the merge's keep-list wiring (the zap
# hooks + the interception ORDER law + the single picker path + the
# container cookie + the one download selection machine), the P1 tactile
# shield slider + the stay-open commit, the PressFx reserve law, and P2's
# STABLE-ONLY array retirement ([63..73] -> [0..10] content-identical,
# the beta entries to CHANGELOG.md) — all pinned; rung #178.
python3 scripts/test_v1506.py || { echo "ERROR: beta85 gate failed"; exit 1; }

# v1.4.37-beta86 (2026-12-27) — THE IRON-OUT ROUND's P0 (stability +
# correctness; the task book's sanctioned split's first half, beta87 =
# feel to follow): the preset LIVE-APPLY (the 600 ms reason-aware
# window + the ultra uncapped sheet OFF every caller thread through the
# background prewarm + the ONE post-parse reload of the active tab + the
# sweep's in-flight skip), the MONOTONIC explicit tiers (Fast ⊂ Balanced
# ⊂ Strong ⊂ Ultra) + ULTRA = uBlock-full (the catalog derivation + the
# UBLOCK_* covers), THE ULTRA PLAYER GUARD (@@ allows scoped to
# youtube.com — videos play first load at ultra, ads keep losing), the
# first-frame FULL-READY wait (awaitFullReady — the score-100 cold first
# read), and THE HOME-BLANK CORPSE (the phoenix binds its tab by
# IDENTITY, the http-only guard, the restore heal) — all pinned; rung
# #179.
python3 scripts/test_v1507.py || { echo "ERROR: beta86 gate failed"; exit 1; }

# v1.4.37-beta87 (THE ADBLOCK ENGINE PERF + LIVE-APPLY ROUND, 2026-12-27)
# — rung #180: the owner redirected beta87 from the split's feel half
# to the engine perf (the feel round moves to beta88): CATALOG NOT
# EVERY TIER (the 306K catalog pair leaves balanced/strong/fast; ultra
# keeps uBlock FULL, async, bounded), THE CORE WAVE (wave 1 == the
# FAST_SET at every protection tier — easylist live in the ~1 s class
# before the first subresource), THE FULLWAIT RETIREMENT (the 5 s
# first-document block gone BY THE OWNER'S ORDER; the first-doc kick
# stays non-blocking; the bridge paces the CORE), LIVE-APPLY (the
# preset gen bump rides the fingerprint — `coalesce skip=unchanged`
# never skips a commit; the sweep clears the dead-generation cosmetic
# caches; the beta86 reload leg rides every publish), RAPID SWITCHING
# (the supersede skip — a state-moved parse abandons, the floor
# exempt) + the fragment release. The D2-D5 dated re-points at
# test_v1507 name the retired waits with the owner's own order.
python3 scripts/test_v1508.py || { echo "ERROR: beta87 gate failed"; exit 1; }

# v1.4.37-beta88 (Round 1.1, 2026-12-27) — rung #181: THE TIER SHRINK +
# THE PRE-COMPILED INSTANT SWAP + THE YOUTUBE ULTRA/STRONG WHITELIST +
# THE MEMORY BOUNDS (the owner's task book, "instant + small + no
# crash"): SHRINK TIERS (hzpro + the 300k catalog out of strong/ultra
# DEFAULTS; strong ~70K = fast+ac, NO hz; ultra = strong's set + ep +
# the covers ~138K, NO catalog/hz; ULTRA_SET its own array, never the
# alias; the catalog rows ride ublock/custom only), PRE-COMPILE +
# INSTANT SWAP (each tier's Build+AhoCorasick compiled ONCE — recorded
# at every full publish + ONE idle spare pass — and swapped ATOMICALLY
# in the commit door: bump gen + the cosmetic caches die + the sweep
# re-injects live tabs IMMEDIATELY; NO reparse on switch, NO delayed
# `preset apply reload-once` (the beta86 flag RETIRED), NO
# auto-refresh wait), RAPID SWITCH O(1) (cached tiers parse nothing;
# the swap is UI-thread-safe — parseInFlight decline + the beta87
# supersede skip), YOUTUBE (the player guard rides strong+ultra + the
# innertube NEXT titles allow), MEMORY (active + one spare; the
# missing-file guard; no gc/trim). The era re-points at v1483/v1484/
# v1487/preset_probe_beta63/v1507/v1508 name the moved targets dated.
python3 scripts/test_v1509.py || { echo "ERROR: beta88 gate failed"; exit 1; }

# v1.4.37-beta89 (Round 2, 2026-12-27) — THE FEEL ROUND: THE 4-STOP PILL
# (the balanced retirement: Off/Fast/Strong/Ultra, distinct colors grey/
# teal-green/amber-orange/red-magenta, the legacy filterPreset=="balanced"
# -> "strong" migration at the one read door, FilterLists drops the row,
# BALANCED_SET the named legacy alias — strong/ultra sets ride unchanged),
# THE SLIDER FEEL (the thumb tracks the finger 1:1 continuously, commit
# ONLY on release, the clean floor-semantics tap, the micro-move no-op,
# the firmer KEYBOARD_TAP crossing + the Motion-scaled release spring),
# THE PRESS LINGER (PressFx: 150ms press-in at 0.90/0.60, a 170ms hold
# AFTER lift, the 260ms spring home — the observer stays observe-only),
# THE SWAP CLEANUP (a successful tryPresetSwap CANCELS the pending
# preset-reason reload — the coalesce/skip=unchanged noise + the stray
# parse on cached swaps die; the miss path keeps the 600ms law), and
# THE SPONSORBLOCK REMOVAL (the feature deleted end-to-end: the util,
# both BrowserActivity arms, the disclosure — YouTube segments play
# normally, seeking back plays, no auto-skip ever).
python3 scripts/test_v1510.py || { echo "ERROR: beta89 gate failed"; exit 1; }

# v1.4.37-beta90 (Round 3, 2026-12-28) — THE NOTIF NEXT/PREV + THE
# CONTAINER-IN-GROUP BORDER + THE HOME-BLANK KILL + THE PRESS LINGER-2
# + THE ARM SCOPING + THE STRAY-COALESCE KILL: the notif prev/next +
# the session skip callbacks drive the NEXT/PREVIOUS VIDEO (the
# metadata hardens on track change: the stale total clears, the paused
# branch adopts the title, the page chases the late duration); the
# group row + the sheet member row carry the container teal rim; the
# about: write guards + the display-door heal kill the home-blank
# poison; the post-lift press linger grows to ~300ms (400 on reload)
# at scale ~0.85/alpha ~0.5 + the accent tint; the UpFiles captcha/wall
# arm scopes to upfilesgo.com ONLY; requestReload("preset") fires only
# on a TRUE cache-miss (the deferred swap serves the cached tiers; the
# Off commit cancels the pending reload + the retry chain).
python3 scripts/test_v1511.py || { echo "ERROR: beta90 gate failed"; exit 1; }

# ---- v1.4.37-beta91 — the 184th rung: Round 4 (THE LAST MAJOR ROUND
# before stable — the settings-search perf (precomputed keys + 120ms
# debounce + the recycled 12-row pool with the +N more affordance), the
# container CORNER DOT (the full rim + the teal underline retired; the
# folder row + the sheet member join the dot language), the
# OPEN-MY-GROUP-FIRST door (Appearance toggle, default ON), the
# WORKSPACES FULL-FIDELITY RESTORE (Tab's own serializer + the per-space
# groups array + the active index + home tabs; legacy pair files load
# unchanged), the SETTINGS-HOME FONT LAW (the Appearance slider honored,
# exactly +1sp at the default, roomier row padding), the CONTAINER
# COOKIE SEED-ONCE (seed exactly once per container id, the conditional
# construction retry, the bounded seed-before-first-nav wait at the two
# load doors, the mid-flow write ban, the __Host-/__Secure- host-only +
# Domain=<base> + SameSite=None; Secure attribute fidelity), and the
# TESTER-PROBE HARDENING (the settle-and-retry chain + the live-source
# fallback selectors + the named failure reason).
python3 scripts/test_v1512.py || { echo "ERROR: beta91 gate failed"; exit 1; }

# ---- v1.4.37-beta92 — the 185th rung: Round 4 HOTFIX (ONE user-visible
# bug: the container cookie scope). THE __Secure- DOMAIN-SCOPE FIX (the
# copy loop's host-only branch gates on __Host- ALONE — __Secure- AND
# ordinary names ride the Domain=<base> leg; the proving line "container
# copy attrs domain=<N> hostonly=<M>"), THE JAR-ON-DISK PROBE HARDENING
# (Chromium's pref_store registry resolves the "Profile <n>" dir — never a
# guess; non-empty = cookie ROWS, never the file length; any doubt FALSE;
# "container jar probe=<reason>"), and THE HANDBACK §3 REPAIR (real
# anchor-sliced code; the builder refuses to write a placeholder). The
# seed-once state machine, the conditional retry, the bounded await and
# the mid-flow ban are UNTOUCHED (the rung pins them so).
python3 scripts/test_v1513.py || { echo "ERROR: beta92 gate failed"; exit 1; }

# ---- v1.4.37-beta93 — the 186th rung: Round 4 HOTFIX 2 (two field
# bugs). THE SETTINGS-SEARCH CRASH (pooled rows keyed by APPLICATION ids
# sh_pool_icon/title/cat — View.setTag refuses framework ids), THE GOOGLE
# CONTAINER FIX (the registry-aware, Copy-of-main-only DB clone into
# Chromium's real "Profile <n>" dir; the lossy copy skips Google; the
# once-per-container recovery clear is a ROW DELETE on the jar before
# its WebView loads it — Google's auth cookies are HttpOnly and never
# fall to an app setCookie). The seed-once machine, the conditional
# retry, the bounded await and the mid-flow ban are UNTOUCHED (pinned).
python3 scripts/test_v1514.py || { echo "ERROR: beta93 gate failed"; exit 1; }

# ---- v1.4.37-beta94 — the 187th rung: Round 4 HOTFIX 3 (the faithful
# DB-clone refresh). WebView's cookie key is a FIXED process-wide key, so
# the file-level Cookies-DB clone carries EVERY cookie with its original
# attributes — it IS the carryover. An EXISTING container jar refreshes
# ONCE per container (marker ctrDbRefresh241) and only when no sibling
# tab of the container holds a live WebView (how=exists-live otherwise).
# The beta93 Google skip + recovery clear are RETIRED; the lossy
# CookieManager copy is the COMPLETE fallback, skipped when the DB clone
# carried. The readback diag counts names at three fixed hosts. The
# seed-once machine, the retry, the await and the mid-flow ban are
# UNTOUCHED (pinned).
python3 scripts/test_v1515.py || { echo "ERROR: beta94 gate failed"; exit 1; }

# ---- v1.4.37-beta95 — the 188th rung: Round 4 HOTFIX 4 (the faithful
# DECRYPT-COPY). The file-level DB clone never fired on the device (its
# dest-dir resolution failed) and the lossy getCookie copy (name=value
# only) mangled Google AND chess.com. core/CookieDb now reads main's own
# Cookies DB (a temp copy), decrypts every value with WebView's fixed
# OSCrypt key (v10 / peanuts / AES-128-CBC / the v24 SHA256(host) prefix)
# and re-sets each cookie into the container's profile manager with its
# REAL attributes; the lossy copy is the last resort only. The
# readback diag names the lane. The seed-once machine, the retry, the
# await, the mid-flow ban and the beta93 search fix are UNTOUCHED.
python3 scripts/test_v1516.py || { echo "ERROR: beta95 gate failed"; exit 1; }

# ---- v1.4.37-beta96 — the 189th rung: Round 4 HOTFIX 5 (THE MERGE-COPY).
# beta95's AES decrypt of main's Cookies DB failed for EVERY row on the
# owner's device (set=0) and the meta version was read from the wrong
# column. Now core/CookieDb MERGES two sources: the DB's PLAINTEXT
# attribute columns (Path / Domain / Secure / HttpOnly / SameSite /
# Expires) with the VALUES of main's own CookieManager.getCookie
# (Chromium's own decrypt, HttpOnly included) — one read per distinct live
# (host, path), re-set into the container's profile manager. The decrypt
# path is deleted; the lossy copy is the fallback whenever the merge is not
# carried (the DB unreadable, or set=0). The seed-once machine, the retry, the await, the mid-flow
# ban and the beta93 search fix are UNTOUCHED.
python3 scripts/test_v1517.py || { echo "ERROR: beta96 gate failed"; exit 1; }

# v1.4.37-beta97 (Round 4 hotfix 6, 2026-12-29) — THE SYNC MERGE-WRITE:
# the beta96 merge read everything right (rows=2326 miss=0 unread=0
# dbver=24) but wrote via the CALLBACK form, which Chromium's
# AwCookieManager refuses on a thread without a running Looper
# ("SetCookie must be called on a thread with a running Looper." — the
# CookieCallback constructor guard): set=0 fail=1785 on the owner's log,
# the lossy fallback ran again. The writes now ride the SYNC form
# (setCookieSync — Looper-free, the same form the fallback's 445 writes
# proved on the same thread) and the set-count is a READ-BACK through
# dst's own getCookie; the callback form + latch are deleted. Everything
# else (the values from main's getCookie, the DB attributes, the CHIPS/
# expired filters, the mid-flow Abort, the seed machine, the fallback
# rule) stays.
python3 scripts/test_v1518.py || { echo "ERROR: beta97 gate failed"; exit 1; }

# v1.4.37-beta98 (Round 4 hotfix 7, 2026-12-29) — THE CLOBBER GUARD: the
# owner's beta97 log read merge set=1781 verdict=merge then clone=manager
# cookies=444 retry=1 (readback via=retry) — the construction-time LOSSY
# retry ran OVER the carried jar. Root cause: the seed resolution accepted
# only the word "ok", so a CARRIED merge resolved the seed FAILED and the
# retry's guard passed. The law now: any completed copy seeds DONE (only a
# throw fails); the carried branch seals the jar (seed DONE + wants
# retired + the containerCarried flag); the construction guard and the
# retry's own head both skip a carried/DONE container; the retry keeps its
# legitimate class (the open-time probe failed — no merge ran, empty jar).
python3 scripts/test_v1519.py || { echo "ERROR: beta98 gate failed"; exit 1; }

# v1.4.37-beta99 (Round 4 hotfix 8, 2026-12-29) — THE SHARED JAR: the
# owner's beta98 log read merge set=1776 via=merge (a FAITHFUL snapshot —
# the beta97/98 fixes worked) and Google/chess still rejected it: a
# snapshot copy of a live, rotating session can never stay valid. A
# Copy-of-main container now shares main's LIVE jar (Tab.containerIsCopy:
# buildWeb skips the container branch — the default profile IS main's jar,
# persisted "cic" through both restore paths); Fresh keeps its isolated
# profile + clear; the copy-time clone/seed/retry bookkeeping retires.
python3 scripts/test_v1520.py || { echo "ERROR: beta99 gate failed"; exit 1; }

# v1.4.37-beta100 (Round 4 hotfix 9, 2026-12-29) — THE FILE-CLONE SEED
# (the owner's law restored): a container tab is an ISOLATED cookie jar —
# beta99's shared default jar broke the feature (no parallel different
# accounts). EVERY container gets its own profile again (the beta99
# revert: no containerIsCopy, no "cic"); a Copy-of-main's isolated jar is
# SEEDED ONCE at the first construction with a byte-exact file copy of
# main's own Cookies DB (register → the deterministic dir-diff/registry
# dest → the read-only-cursor clone → THEN the WebView; the dest gate
# never touches a populated jar; failure leaves the container empty +
# isolated); the lossy copy + merge call sites for seeding are retired.
python3 scripts/test_v1521.py || { echo "ERROR: beta100 gate failed"; exit 1; }

# v1.4.37-beta101 (Round 4 hotfix 10, 2026-12-29) — THE WHOLE-PROFILE SEED
# + THE NEW PROFILE NAMESPACE: the beta100 field read "container seed clone
# skip=unresolved ... readback google=35 accounts=42 chess=55" on reused
# container id 2. EVERY container open now allocates a brand-new profile
# name (bolt-cv2-<slot>-<gen>, persisted per slot) so Chromium always
# creates a fresh "Profile <n>" dir and the dir-diff seed resolves it; the
# seed copies main's WHOLE login state (Cookies + -wal + -shm under the
# read-only cursor AND Local Storage / Session Storage / IndexedDB /
# databases / Service Worker / blob_storage / shared_proto_db, bounded);
# the gate stays, failure deletes the partial seed; legacy poisoned
# "bolt-container-<n>" jars are never reused.
python3 scripts/test_v1522.py || { echo "ERROR: beta101 gate failed"; exit 1; }

# v1.4.37-beta102 (Round 4 hotfix 11, 2026-12-30) — THE ORPHAN SWEEP + THE
# NO-WAIT DOOR: the beta101 field log (logins carry over, isolated) showed
# two costs — every container open left the previous "Profile <n>" dir (a
# seeded copy up to ~48 MB) on disk forever, and the first nav burned the
# 1500 ms seed-wait cap for a clone that had not started (it runs
# synchronously inside the WebView construction that follows). Tab now
# sweeps registered bolt-cv2-* orphans off the UI thread on every alloc
# (mapped slots + legacy names + foreign names untouched) and
# awaitContainerSeed returns at once while the copy seed is still armed.
python3 scripts/test_v1523.py || { echo "ERROR: beta102 gate failed"; exit 1; }

# v1.4.37-beta103 (Round 4 hotfix 12, 2026-12-30) — THE API-24 SAFE ROUND +
# THE IMPORT KEEP: an audit against minSdk 24 (Android 7.x, no library
# desugaring) found live calls to API-26+ library APIs — java.nio.file.Files
# (log reads, backup import, password vault save, cookie jar copy),
# String.join, java.time.LocalTime (night schedule), ThreadLocal.withInitial,
# ConcurrentHashMap.newKeySet, bare startForegroundService — and a backup
# import that always wiped staging (unmoved files lost). Every call now has
# an API-24-safe form; refused import files stay staged for the next start.
python3 scripts/test_v1524.py || { echo "ERROR: beta103 gate failed"; exit 1; }
python3 scripts/test_v1525.py || { echo "ERROR: beta104 gate failed"; exit 1; }
python3 scripts/test_v1526.py || { echo "ERROR: beta105 gate failed"; exit 1; }
python3 scripts/test_v1527.py || { echo "ERROR: beta106 gate failed"; exit 1; }
python3 scripts/test_v1528.py || { echo "ERROR: beta107 gate failed"; exit 1; }
python3 scripts/test_v1529.py || { echo "ERROR: beta108 gate failed"; exit 1; }
python3 scripts/test_v1530.py || { echo "ERROR: beta109 gate failed"; exit 1; }
python3 scripts/test_v1531.py || { echo "ERROR: beta110 gate failed"; exit 1; }
python3 scripts/test_v1532.py || { echo "ERROR: beta111 gate failed"; exit 1; }
# v1.4.37-beta112 (the split-chrome + voice-truth round, 2026-12-31)
python3 scripts/test_v1533.py || { echo "ERROR: beta112 gate failed"; exit 1; }
# v1.4.37-beta113 (the split-exit + voice-redesign + search/downloads/shortcuts round, 2027-01-01)
python3 scripts/test_v1534.py || { echo "ERROR: beta113 gate failed"; exit 1; }
# v1.4.37-beta114 (the voice-overlay-finish + size-diet round, 2027-01-01)
python3 scripts/test_v1535.py || { echo "ERROR: beta114 gate failed"; exit 1; }
# v1.4.37-beta115 (the voice-sheet geometry/glass + design-audit + cache-cap truth round, 2027-01-01)
python3 scripts/test_v1536.py || { echo "ERROR: beta115 gate failed"; exit 1; }
# v1.4.37-beta116 (Round 11): THE STORAGE-CONVERGENCE + OFFLINE-PAGES
# RELOCATION + VOICE-MODEL COMPRESSION-CYCLE + ICON-CONSISTENCY rung.
python3 scripts/test_v1537.py || { echo "ERROR: beta116 gate failed"; exit 1; }
python3 scripts/test_v1538.py || { echo "ERROR: beta117 gate failed"; exit 1; }
# v1.4.37-beta118 (2027-01-02): THE EMERGENCY FIX — Ultra no longer breaks
# YouTube (the stable blocker). The engine's own host-cover lines for
# redirector.googlevideo.com / s.youtube.com are removed; SiteBreakageGateTest
# is the permanent real-engine site-breakage law (+4: 320 -> 324).
python3 scripts/test_v1539.py || { echo "ERROR: beta118 gate failed"; exit 1; }
# v1.4.37-beta119 (2027-01-02): THE ULTRA ADBLOCK YOUTUBE COMPATIBILITY
# HOTFIX — the proof matrix (SiteBreakageGateTest's YouTube matrix +1) + the
# P2 diagnostics (CompatDiagTest +5: the preset-switch line from both apply
# doors, the essential-block safety net) + the transparency (324 -> 330).
python3 scripts/test_v1540.py || { echo "ERROR: beta119 gate failed"; exit 1; }

# v1.4.37-beta85 (the feat/features-fixes -> wip/v1437 merge, 2026-12-27)
# — THE FEAT GATE FAMILY WIRES THE MERGED TREE: the beta97/98/99 round
# gates (each dated-re-pointed onto 232/beta85 + the stable-only About
# law this round) + the beta90 shield-compat javac probe + the two side
# identity gates (the downloads machine rides the merged tree; the
# side-build identity pins the KEPT side-release.yml). beta99 chains
# 98+97+element-picker-beta93+check_js itself; all three ride the ladder
# per the task book's letter.
python3 scripts/test_beta97_round.py || { echo "ERROR: beta97 gate failed"; exit 1; }
python3 scripts/test_beta98_round.py || { echo "ERROR: beta98 gate failed"; exit 1; }
python3 scripts/test_beta99_round.py || { echo "ERROR: beta99 gate failed"; exit 1; }
python3 scripts/test_shield_compat.py || { echo "ERROR: shield-compat gate failed"; exit 1; }
python3 scripts/test_side_downloads_fix.py || { echo "ERROR: side downloads gate failed"; exit 1; }
python3 scripts/test_side_dropdown_fix.py || { echo "ERROR: side dropdown gate failed"; exit 1; }
mark gates
fi

# ---- 1z. v1.4.23 — THE LAUNCH LAW (the v1.4.22 decompile-port corpse) ----
# "static gates prove code EXISTS, not that the app OPENS." The v1.4.22
# release was reconstructed by decompiling the shipped APK and porting
# R8-obfuscated bytecode back to source; every static gate above was green
# and the app CRASHED ON LAUNCH on the user's Realme RMX2020 / Android 10
# (no UI, no crash page, clean reinstall included). This rung drives the
# REAL Application.onCreate (BoltApp) through the REAL launcher path (the
# aliases all target BrowserActivity) into the first home-tab render
# (buildHomeView) under Robolectric — 2 tests, any FATAL EXCEPTION fails
# the release here, BEFORE the build signs and publishes anything. (It
# already paid for itself: the v1.4.23 smoke run caught a launch-crashing
# autobox NPE in the home pill's setColorFilter ternary — the exact
# corpse class — before any user did.)
if have smoke; then
  echo "== launch smoke already green this stamp =="
else
echo "== launch smoke (Robolectric: Application.onCreate -> launcher -> home) =="
export GRADLE_USER_HOME=$BASE/.gradle-home
# v1.4.37-beta88 (the run-1 corpse capture, 2026-12-27 — the workflow's
# own mirror, the byte-identical law this script keeps by convention):
# the CI run 52114806452 died at the Robolectric smoke with 98/98
# fast-fail and the -q log ate every per-test cause. THE FIX (both
# copies): the failure path prints the FIRST per-test cause from the
# result XMLs (bounded, two blocks, truncated — the diagnostics-first
# law: the corpse is NAMED, never guessed), then the step still DIES
# (the pipeline law: nothing publishes on a red suite).
if ! $BASE/gradle-8.9/bin/gradle --no-daemon -q -p $REPO_DIR testDebugUnitTest; then
  # v1.4.37-beta91 (run-1 corpse, 2026-12-28): the per-test capture is the
  # TRACKED column-0 script now (the workflow's inline -c copy died on an
  # IndentationError at the yaml indent — run 52260520021 named it); ONE
  # source for release.sh + both byte-identical workflow copies.
  python3 "$REPO_DIR/scripts/robolectric_capture.py"
  echo "ERROR: LAUNCH SMOKE FAILED — the app does not open; NOT publishing (README, THE LAUNCH LAW)"
  exit 1
fi
echo "== launch smoke OK =="
mark smoke
fi

# ---- 2. build ----
if have build; then
  echo "== build already green this stamp =="
else
export JAVA_HOME=$JDK_DIR ANDROID_HOME=$BASE/sdk
# GRADLE_USER_HOME: the workspace-shared cache (see README environment
# notes — a fresh ~/.gradle would re-resolve every dependency)
export GRADLE_USER_HOME=$BASE/.gradle-home
$BASE/gradle-8.9/bin/gradle --no-daemon -q -p $REPO_DIR assembleRelease
APK=$REPO_DIR/app/build/outputs/apk/release/app-release.apk
ls -la "$APK"

# ---- 3. signing check (same key as every release) ----
CERT=$($ANDROID_HOME/build-tools/34.0.0/apksigner verify --print-certs "$APK" 2>/dev/null | grep -o 'SHA-256 digest: [a-f0-9]*' | cut -d' ' -f3)
[ "$CERT" = "$CERT_EXPECT" ] || { echo "ERROR: cert mismatch: $CERT"; exit 1; }
echo "cert OK: $CERT"
mark build
fi

else
# ---- 0r/2r. REPUBLISH MODE preconditions --------------------------------
# No build, no gates, no tag/main movement: this mode re-publishes the
# ALREADY-LIVE artifact on both repos (used 2026-11-18 to backfill the
# source repo's missing v1.4.10 release). The tag must already be on the
# source remote and the staged APK must be BYTE-IDENTICAL to the live
# releases-repo asset — a republish redistributes the verified artifact,
# it never ships new bytes (new bytes need a new version: the guard).
if ! git ls-remote --tags https://github.com/arfan1210/bolt-browser.git "refs/tags/$TAG" | grep -q "refs/tags/$TAG"; then
  echo "ERROR: $TAG is not on the source remote — a republish needs an existing release tag"
  exit 1
fi
APK="${BOLT_APK:-$BASE/download/Bolt-$TAG.apk}"
[ -f "$APK" ] || { echo "ERROR: $APK missing — a republish reuses the staged artifact; run a full release instead"; exit 1; }
# the pin download rides the AUTHENTICATED asset API (the anonymous CDN
# 403s on transient rate limits — that is a release-health signal, not a
# pin failure; anonymity is proven in step 10 below)
AID_PIN=$(curl -s -H "$AUTH" -H "$ACC" "$API/releases/tags/$TAG" | python3 -c "import json,sys;print(next((a['id'] for a in json.load(sys.stdin)['assets'] if a['name']=='Bolt-$TAG.apk'), ''))" 2>/dev/null || true)
if [ -z "$AID_PIN" ] || ! curl -sfL -H "$AUTH" -H "Accept: application/octet-stream" "$API/releases/assets/$AID_PIN" -o /tmp/live-pin.apk; then
  echo "ERROR: no live $TAG APK on the releases repo — a republish only repairs LIVE versions"
  exit 1
fi
[ "$(md5sum "$APK" | cut -d' ' -f1)" = "$(md5sum /tmp/live-pin.apk | cut -d' ' -f1)" ] || { echo "ERROR: staged APK differs from the live releases asset (md5)"; exit 1; }
echo "republish $VER: staged APK is byte-identical to the live releases asset (md5 pinned)"
echo "               (the live-version guard is skipped by design — no NEW version is published)"
fi

# ---- 2b. THE APK SIZE LAW (v1.3.73, user-set; BOTH modes) ---------------
# The base APK must stay super light: "I cannot afford over 5-6mb for the
# base apk" — the v1.3.72 ML Kit bundle hit 23,426,101 B and broke the
# product's whole premise. 6,000,000 B is the hard ceiling (a little
# under the user's stated 5-6 MB range); anything heavier needs an
# on-demand architecture, not a bigger APK.
# v1.4.37-beta40 — THE RESUME DERIVATION (the stage-stamp gap): a run
# that stamped `build` then died mid-tag (this round's own corpse: the
# local-main ref was missing after the fresh clone) resumes PAST the
# build block — APK was set only inside it. Re-derive the built path so
# the size law and every later phase still read the artifact.
if [ $REPUBLISH -eq 0 ]; then
  APK="${APK:-$REPO_DIR/app/build/outputs/apk/release/app-release.apk}"
fi
SIZE=$(stat -c%s "$APK")
# v1.4.37-beta22 (2026-12-12): THE 3,000,000 B LAW — the maintainer's
# "around 3 MB was tolerable". The six big lists left the APK (on-demand
# first-run fetch); the measured beta22 build is 2,525,688 B.
if [ "$SIZE" -gt 3000000 ]; then
  echo "ERROR: APK is $SIZE bytes — over the 3,000,000 B budget (the maintainer's size law)."
  echo "       Move the weight out of the APK (see the v1.3.73 tesseract.js pattern) instead of raising this gate."
  exit 1
fi
echo "APK size OK: $SIZE B (budget 3,000,000 B)"
# v1.4.37-beta84 — #5 THE HEADROOM LINE (the workflow's own step mirrored
# here, the local fallback pipeline): the distance to the law, reported
# every build; under 100 KB the next size-bearing round diets first (see
# MAINTAINER's size-headroom audit).
HEADROOM=$((3000000 - SIZE))
echo "APK HEADROOM: ${HEADROOM} B left under the 3,000,000 B law"
if [ "$HEADROOM" -lt 100000 ]; then
  echo "WARN: APK headroom under 100 KB — the next size-bearing round diets first (MAINTAINER: THE SIZE-HEADROOM AUDIT)"
fi

# ---- 4. commit, tag, push (SOURCE repo: bolt-browser; FULL mode only —
# a republish never moves main and never re-creates the tag) ----
# The push URL carries the token explicitly — the remote stays clean
# https with no credentials persisted in .git/config.
if [ $REPUBLISH -eq 0 ]; then
if have tag; then
  echo "== tag already pushed this stamp =="
else
git push -q "$PUSHURL" main
git tag -f "$TAG"
git push -qf "$PUSHURL" "$TAG"
mark tag
fi
fi

# ---- 5. local assets ----
STAGE=$BASE/download; mkdir -p $STAGE
if [ $REPUBLISH -eq 0 ]; then
if have stage; then
  echo "== APK already staged this stamp =="
else
cp "$APK" "$STAGE/Bolt-$TAG.apk"
rm -f "$STAGE/Bolt-$TAG.zip"
(cd $STAGE && zip -q -9 "Bolt-$TAG.zip" "Bolt-$TAG.apk")
mark stage
fi
fi
# (republish: the APK already IS the staged artifact, md5-pinned above)

# ---- 6. release body ----
if [ -n "$NOTES" ]; then
  BODY=$(python3 -c "import json,sys;print(json.dumps(open('$NOTES').read()))")
else
  BODY=$(python3 - "$VER" << 'PYEOF'
import json, sys, re
ver = sys.argv[1]
txt = open('CHANGELOG.md').read()
m = re.search(r'^## \[?v?' + re.escape(ver) + r'\]?\s*.*?(?=^## |\Z)', txt, re.M | re.S)
print(json.dumps(m.group(0).strip() if m else 'Release ' + ver))
PYEOF
)
fi
# v1.4.37-beta40 (G0): the body rides the SECRET GATE one more time AT
# THE UPLOAD DOOR — the CHANGELOG-extracted default body (no notes-file
# given) was never scanned by step 0a; this is the body the releases
# page of BOTH repos will show. Zero hits or the pipeline dies.
if [ -n "$NOTES" ]; then
  python3 scripts/secret_scan.py --release-body "$NOTES" || { echo "ERROR: THE SECRET GATE failed on the release body — the release DIES"; exit 1; }
else
  BODY_PLAIN=$(python3 -c "import json,sys; print(json.loads(sys.argv[1]))" "$BODY")
  python3 scripts/secret_scan.py --release-body /dev/stdin <<< "$BODY_PLAIN" || { echo "ERROR: THE SECRET GATE failed on the release body — the release DIES"; exit 1; }
fi

# ---- 7. create release (or reuse) + upload the APK — on BOTH repos ----
# THE DUAL-PUBLISH LAW (2026-11-18): the report was "the source repo only
# receives a Git tag, no GitHub Release with the APK attached" — the APK
# and the changelog body must appear on the releases page of BOTH repos.
# Publish order: SOURCE first, RELEASES LAST — the releases repo is the
# endpoint the in-app update checker reads (AboutActivity RELEASES_API),
# so it only goes live after the source side is already up; a mid-flight
# failure leaves the checker-visible endpoint untouched.
publish_release() {
  RAPI="$1"; LABEL="$2"
  curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/tags/$TAG" > /tmp/rel.json
  if ! python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/rel.json')) else 1)" 2>/dev/null; then
    curl -s -X POST -H "$AUTH" -H "$ACC" "$RAPI/releases" \
      -d "{\"tag_name\":\"$TAG\",\"name\":\"Bolt $VER\",\"body\":$BODY}" > /tmp/rel.json
    python3 -c "import json;d=json.load(open('/tmp/rel.json'));assert 'id' in d, d.get('message')"
  else
    echo "$LABEL: release $TAG exists — refreshing notes"
    RELID2=$(python3 -c "import json;print(json.load(open('/tmp/rel.json'))['id'])")
    curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID2" -d "{\"name\":\"Bolt $VER\",\"body\":$BODY}" > /tmp/rel.json
  fi
  RELID=$(python3 -c "import json;print(json.load(open('/tmp/rel.json'))['id'])")
  UPURL=$(python3 -c "import json;print(json.load(open('/tmp/rel.json'))['upload_url'].replace('{?name,label}',''))")
  echo "$LABEL: release id $RELID"

  # ---- 8. upload the APK asset (skip the delete+reupload cycle when the
  # live asset is already byte-identical — keeps the endpoint continuously
  # served; otherwise replace any existing) ----
  A="Bolt-$TAG.apk"
  LOCAL_SHA=$(sha256sum "$STAGE/$A" | cut -d' ' -f1)
  STATE=$(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID/assets" | python3 -c "
import json, sys
for a in json.load(sys.stdin):
    if a['name'] == '$A':
        d = (a.get('digest') or '').split(':')[-1]
        print('MATCH' if d == '$LOCAL_SHA' else ('DIFF' if d else 'NODIGEST'))
        break
else:
    print('NONE')")
  if [ "$STATE" = "MATCH" ]; then
    echo "  $A already live on $LABEL with the identical sha256 — no re-upload"
  else
    for AID in $(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID/assets" | python3 -c "import json,sys;print(' '.join(str(a['id']) for a in json.load(sys.stdin) if a['name']=='$A'))"); do
      curl -s -X DELETE -H "$AUTH" "$RAPI/releases/assets/$AID" || true
    done
    CT="application/vnd.android.package-archive"
    curl -s -X POST -H "$AUTH" -H "Content-Type: $CT" --data-binary "@$STAGE/$A" "$UPURL?name=$A" \
      | python3 -c "import json,sys;d=json.load(sys.stdin);print(' uploaded:',d.get('name'),d.get('size'),'bytes')"
  fi

  # ---- 9. per-repo verify ritual: download back, md5 must match ----
  sleep 2
  AID=$(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID/assets" | python3 -c "import json,sys;print(next(a['id'] for a in json.load(sys.stdin) if a['name'].endswith('.apk')))")
  curl -sL -H "$AUTH" -H "Accept: application/octet-stream" "$RAPI/releases/assets/$AID" -o /tmp/verify.apk
  [ "$(md5sum "$APK" | cut -d' ' -f1)" = "$(md5sum /tmp/verify.apk | cut -d' ' -f1)" ] || { echo "ERROR: $LABEL uploaded APK differs"; exit 1; }
  echo "$LABEL: download-back verify OK (md5 match)"

  # v1.4.37-beta41 (dated fix, this round's own corpse) — THE PRERELEASE
  # LAW rides the PIPELINE at last: every -beta release must be
  # prerelease=true on BOTH repos (a beta must never hijack /latest from
  # the stable channel the in-app update checker reads — /latest keeps
  # 150/1.4.36 until stable). The beta41 run published prerelease=false
  # on BOTH and /latest flipped onto the beta within minutes; patched
  # by hand immediately after. The leg now rides publish_release itself
  # so no future round can repeat the corpse.
  case "$VER" in
    *-beta*)
      curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
        -d '{"prerelease": true}' > /tmp/rel.json
      python3 -c "import json;d=json.load(open('/tmp/rel.json'));assert d.get('prerelease') is True, d.get('message')"
      echo "  $LABEL: prerelease=true PATCHED (the beta law — /latest keeps the stable)"
      ;;
  esac
}

if have pubsrc; then
  echo "== SOURCE release already published this stamp =="
else
publish_release "$SRC_API" "SOURCE   (bolt-browser)"
mark pubsrc
fi
if have pubrel; then
  echo "== RELEASES release already published this stamp =="
else
publish_release "$API"    "RELEASES (bolt-browser-releases)"
mark pubrel
fi

# ---- 10. LIVE verification, on BOTH repos (the v1.4.10 report: "verify
# the release is live on GitHub"; the 2026-11-18 report: "the APK appears
# on the bolt-browser releases page"). In full mode the /releases/latest
# endpoint the in-app update checker reads must return THIS version; the
# tag's release on the SOURCE repo must exist in every mode; and each
# repo's APK asset must download ANONYMOUSLY and be byte-identical. The
# API metadata calls authenticate (the anonymous per-IP rate limit is NOT
# a release-health signal); only the asset downloads are anonymous —
# that is the check that matters.
echo "verifying the live releases (both repos)..."
if [ $REPUBLISH -eq 0 ]; then LATEST_ARG=1; else LATEST_ARG=0; fi
TOK_ARG="$TOK" python3 - "$VER" "$API" "$SRC_API" "$LATEST_ARG" << 'PYEOF'
import json, os, sys, hashlib, urllib.request
ver, api, src_api, latest_arg, tok = (sys.argv[1], sys.argv[2], sys.argv[3],
                                      sys.argv[4], os.environ["TOK_ARG"])
local = open(f"/home/z/my-project/download/Bolt-v{ver}.apk", "rb").read()

def fetch_anon(url, tries=3):
    # the anonymous asset CDN occasionally 403s on rate limits — retry;
    # a PERSISTENT failure is a real release-health failure and raises
    import time
    for i in range(tries):
        try:
            return urllib.request.urlopen(url).read()   # anonymous
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(3)

def check(base, label, by_latest):
    path = "/releases/latest" if by_latest else f"/releases/tags/v{ver}"
    req = urllib.request.Request(base + path,
                                 headers={"Authorization": "Bearer " + tok,
                                          "Accept": "application/vnd.github+json"})
    r = json.load(urllib.request.urlopen(req))
    assert r["tag_name"] == "v" + ver, f"{label}: found {r['tag_name']}, expected v{ver}"
    apk = next((a for a in r["assets"] if a["name"].endswith(".apk")), None)
    assert apk, f"{label}: no .apk asset on the release"
    data = fetch_anon(apk["browser_download_url"])
    assert len(data) == len(local), f"{label}: size mismatch {len(data)} vs {len(local)}"
    assert hashlib.md5(data).hexdigest() == hashlib.md5(local).hexdigest(), f"{label}: md5 mismatch"
    print(f"LIVE OK [{label}]: {r['html_url']}")
    print(f"  asset {apk['name']} {apk['size']} B, anonymous download verified, md5 match")

# RELEASES: in full mode /releases/latest (what the in-app update checker
# reads) must return THIS version; in republish mode the live latest may
# legitimately have moved on — the tag's release is the repair target.
# v1.4.37-beta44 (dated fix) — THE BETA /latest LAW: a prerelease=true
# beta NEVER appears on /releases/latest (GitHub excludes prereleases,
# and the beta law itself demands the checker endpoint keep the stable —
# /latest keeps v1.4.36 until the real 1.4.37). The old full-mode check
# demanded /latest == the beta, which is impossible for a prerelease
# and contradicts the beta law it was supposed to enforce — every beta
# since the beta41 prerelease PATCH leg has died at this leg after the
# publish had already fully succeeded. For a beta: the TAG's release
# must be live (the check below), AND /latest must NOT be this tag.
is_beta = "-beta" in ver
check(api, "RELEASES", by_latest=(latest_arg == "1" and not is_beta))
if latest_arg == "1" and is_beta:
    req = urllib.request.Request(api + "/releases/latest",
                                 headers={"Authorization": "Bearer " + tok,
                                          "Accept": "application/vnd.github+json"})
    r = json.load(urllib.request.urlopen(req))
    assert r["tag_name"] != "v" + ver, ("RELEASES /latest flipped onto the beta "
        + r["tag_name"] + " — THE BETA LAW IS BROKEN (the checker endpoint must keep the stable)")
    print(f"LIVE OK [RELEASES /latest]: stays on {r['tag_name']} (the beta law — "
          "the checker endpoint keeps the stable; the beta rides its own tag)")
# SOURCE: the tag's release must carry the APK (the dual-publish law)
check(src_api, "SOURCE", by_latest=False)
PYEOF

echo
echo "SOURCE  : https://github.com/arfan1210/bolt-browser/releases/tag/$TAG"
echo "RELEASE : https://github.com/arfan1210/bolt-browser-releases/releases/tag/$TAG"
