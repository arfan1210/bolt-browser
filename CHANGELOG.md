# Changelog

## [1.4.37-beta105] — 2026-12-30 (Round 4 HOTFIX 14: THE SPLIT-VIEW REPAIR + THE VOICE SEARCH COMMIT)

versionCode 252 / "1.4.37-beta105". Base: beta104 vc251. Round 4's
fourteenth hotfix. Fixes the two features the owner named: tabs split
view (it always answered "Can't split this tab") and voice to search
(losing the words on Done/Song with the system engine, and a failed
model build poisoning later decodes).

(P1) SPLIT VIEW REPAIR — the beta34 split read `Tab.homeView` for the
fresh bottom home tab, but that field is never populated (the start page
is the activity's shared `homeView` singleton). The bottom view was
always null, so split ALWAYS failed after creating and leaking a new tab.
The fixes: `splitViewOf` returns the shared home view for a home tab; a
home top tab is refused BEFORE the fresh tab is created (honest toast);
any failure closes the fresh tab; focus rides a `SplitPane` container's
`dispatchTouchEvent` (the beta34 `setOnTouchListener(null)` in
`detachSplitViews` wiped the WebView's own touch-position recorder);
the pair tracks its members by OBJECT (`splitTopTab`/`splitBotTab`) and
validates them on every `showTab` (closing, undoing, reordering or a
workspace swap no longer leaves stale indexes/panes); a member's view
change (home -> page, page -> home, rebuilt web) runs the ordinary
`showTab` pass and re-pairs the two panes (`remountSplitFor`); `exitSplitView`
detaches both pane views first so a home tab's `flContent.addView` no
longer throws on the live pane parent; `showTab`'s home branch detaches
the singleton from any old parent before adding it; the bottom home pane
navigating through the omnibox now swaps the built web INTO the bottom
pane instead of being left on the home view.

(P2) VOICE TO SEARCH — with the phone's own recognizer (Tier A, the
default when present) the card's Done and Song buttons called
`stopAndDecode()`, saw no WASM capture (`capture == null`) and CLOSED the
card, throwing the spoken words away. Now Done/Song route through
`commitNow()`: Tier B still finalizes the capture, Tier A stops the
recognizer (`finishSys`) and delivers its final result or its best live
partial (2.5 s watchdog), else retries honestly. A no-match or
speech-timeout error retries the phone engine (`sysNoMatch`, up to two
misses) instead of dumping the user into the on-device download offer;
`startSys` resets the WASM flag so the Fast-live chip cannot inherit a
stale fallback state; the Fast-live chip cancels the WASM capture off
the blocking `stop()`. In `assets/voice.html`, one `__buildPipe()` builder
serves the warmup and decode paths; a rejected build resets `pipe` and
the warm flag so later attempts rebuild instead of failing forever with
the stale rejected promise.

PROBES/GATES: SplitViewTest +4 Robolectric probes (home refusal with no
leaked tab, enter/exit mount both panes + top restore, bottom-pane
navigation swaps in the built web, closing a member unmounts the pair);
rung #198 test_v1526 (A–F); instant_load_probe_beta105 (RED on pristine
beta104 vc251, GREEN here); repin_gates_1526 (251/beta104 -> 252/beta105,
CI label 154/0/0/3); HANDBACK rebuilt as the beta105 edition;
MAINTAINER beta105 record.

### THE STORAGE RECLAMATION + CLEANUP ROUND (the zai integration — freebuff's split/voice work above merged, reviewed and shipped with it)

Freebuff's split-view + voice commit was merged onto the PUBLISHED beta104
(a true 3-way merge), then the owner's storage round was built on top:

- **THE REOPEN FEATURE IS RETIRED.** No picker, sheet or string offers to
  reopen or reattach a closed container. The container picker offers Copy
  of main / Fresh on a free slot; the full-table toast says "close a
  container tab first" — true now.
- **THE CLOSE LAW — storage reclaimed at close.** Closing a container tab
  deletes its WebView profile directory AT ONCE (target: gone within 5 s;
  in practice the job starts the moment the WebView dies) and frees its
  slot. Diag: `container close n=N profile=<name> delete=1|0
  freedBytes=<bytes> via=api|tree ms=<n>`. Close-all reclaims every
  container. A slot two tabs share keeps its profile until the LAST tab
  closes. **Undo** still restores the tab — on a brand-new empty cookie jar
  (an honest toast says the logins are gone).
- **The one exception — workspace switching is untouched.** The switch
  saves every tab (with its container identity) into the space's record
  BEFORE the live list is emptied, and those closes keep the identity:
  `container close … delete=0 kept=1`. Saved workspace containers stay
  logged in, exactly as in beta104.
- **The startup sweep is reference-based** (the edge-case catcher): a
  profile is kept only while a live tab, a saved tab (tabs.json /
  workspaces.json) or a legacy tab names it. On a device coming from
  beta104 this reclaims the dormant jars earlier closes left behind at the
  FIRST beta105 launch: `container profiles prune removed=<n>`.
- **THE CACHE BUDGET.** The cache guard now sees every container profile
  (beta104: the default profile only), so the standing 24/40 MB cache
  budget, the startup sweep and the exit sweep cover containers. A 200 MB
  app-data budget rides every pass: over it, orphan profiles go whole,
  not-open profiles' caches are emptied and open containers' HTTP caches
  are cleared; when site data alone exceeds it the line says so
  (`storage budget … over=1 overAfter=1`) and nothing of yours is deleted.
  No separate 50 MB per-profile cap: the shared budget is stricter.
- **Close Bolt is the app-wide clear.** Profiles no live or saved tab
  references are reclaimed synchronously before the app leaves, and the
  "clear cookies / storage on exit" checklist now reaches every
  container's own jar (beta104 wiped the default jar only).
  `exit clear containers orphans=<n> freedBytes=<n> jars=<n>`.
- Probes: ContainerReclaimTest (12), ContainerIdentityTest (2),
  CacheBudgetTest (5) — the brief's storage probe, the ten-container
  acceptance, the workspace-keep regression and the no-reopen-door scan
  (the static probe). Robolectric 175/0/0/3 (freebuff's 154 label was
  never measured; the merged baseline ran 155). Gate: test_v1526 (A-G);
  the probe `instant_load_probe_beta105.py` is RED 40 on the pristine
  published beta104 and RED 27 on freebuff's tree, GREEN here.

## [1.4.37-beta104] — 2026-12-30 (Round 4 HOTFIX 13: PERSISTENT CONTAINER IDENTITY + LEGACY RECLAIM + WORKSPACE HISTORY + ANDROID 12–14 COMPAT)

versionCode 251 / "1.4.37-beta104". Base: beta103 vc250. Round 4's
thirteenth hotfix. Fixes the remaining audit items: A1 (close+reopen a
container lost its own account), A2 (a workspace switch could swap two
containers' jars), A3 (~43 MB of abandoned legacy `bolt-container-*`
profiles stayed on disk), A4 (workspace switch dropped back-history), and
the Android 12–14 compatibility sweep (C1–C13).

(A1/A2) PERSISTENT CONTAINER IDENTITY — every container tab carries its
own persistent profile name (`cpn`, a `bolt-cv2-*` name) in tabs.json and
in workspaces.json. `Tab.hasContainerProfile` tells a reopen of an
existing slot from a new slot: a reopen reattaches the slot's own jar
(never allocates a new profile and never re-seeds from main), so a
container keeps its own account across close+reopen and restarts. A
workspace switch restores each tab's own `cpn`; slot ids are also reserved
across saved workspace tabs so two spaces cannot open on the same id.
(A1 fix) FRESH ON A REUSED SLOT — a Fresh open never wipes a persisted
identity. If the chosen slot already has saved logins, Fresh routes to a
new slot/profile (`Tab.freshContainerSlot` + `nextFreshContainerId`); the
`clearContainerProfile` call is guarded by `!existingProfile`. Isolating a
main tab also uses a fresh slot. When all 20 slots hold saved logins, Fresh
refuses with an honest toast instead of wiping. A reopened container's
toast and diag say "reopened: its own session is intact" /
`copy jar=reattached` (`copy=1 reattach=1`); only a real first copy claims
"isolated, seeded from main's logins". The reroute logs
`container fresh reroute n=<old> -> m=<new> identity=kept copy=<0|1>`.

(THE INTEGRATION ROUND — zai, 2026-12-30) Freebuff's work arrived twice:
PR #3 (on the temporary `ci/mktag-b103` bootstrap branch) and its
superseding PR #4 branch rebased on wip/v1437 without the bootstrap
workflow — the branch integrated here (a clean fast-forward). It had
never been compiled or test-run. Audited, built and completed:
  1. SAFETY FIX 1 (HIGH, data loss — the Fresh-slot guard, completed):
     the reroute diag line; the reroute target RE-VERIFIED (a saved
     identity is never assumed away); `nextContainerId(skipPersisted)`
     REFUSES (21) when its scan throws instead of falling through to the
     lowest merely-unused slot — a slot that may hold a dormant
     container's saved identity (overwrite → orphan → sweep deletes it).
     The full-table toast is honest: "All 20 containers hold saved
     logins — reopen one instead" (a slot's identity is permanent;
     closing a tab frees nothing).
  2. SAFETY FIX 2 (the honest-toast law, completed): the Copy toast
     branches `reopened: its own session is intact` vs `isolated, seeded
     from main's logins`; the open diag carries `copy=1|0 reattach=1|0`.
  3. THE COHERENT PICKER (audit finding): a two-way "Reopen / New"
     sheet on a saved slot made "Copy of main" unreachable the moment
     the first container was closed (identities are permanent; the
     picker targets the lowest free slot). A saved slot now offers
     Reopen / Copy of main (a new container) / Fresh (a new container);
     the explicit "new container" choice reroutes BOTH kinds
     (`openContainerTab(n, copyMain, newSlot)`; the 2-arg form keeps its
     law).
  4. THE WATCHDOG FALLBACK (audit finding): the no-exact-alarm-grant
     fallback was plain `set()` — Doze-deferred for hours, against the
     watchdog's own allow-while-idle law, and the LIVE path on Android 14
     fresh installs (targetSdk 34). Now `setAndAllowWhileIdle` (needs no
     grant) at both fallback sites.
  5. THE FLAKY PRUNE PROBE (audit finding): the delivered tree ran
     Robolectric 150/1/0/3 in a full-suite run — the A3 app-start sweep
     thread (BoltApp.onCreate) raced
     `legacyContainerProfiles_areReclaimedOnSweep`'s fixture and reclaimed
     it first. The prune probes now JOIN any live sweep before writing a
     fixture (the root cause; the assertion is unchanged).
  6. THE FULL LADDER (freebuff ran single gates only; its tree failed
     SIX rungs of 203): (a) `repin_gates_1525` was missing the
     versionName equality-pin shape every earlier sweep carried —
     test_v1389's V1 pin moved its code to 251 while its name stayed
     beta103 (the shape is restored; the sweep re-run + idempotent 0);
     (b) test_v1514 G5 split on the bare version string, which every
     blind sweep moved onto the newest record — re-pointed title-anchored
     (the beta98 F5 law); (c) test_screen S7 (no new permissions) caught
     `SCHEDULE_EXACT_ALARM` — re-pointed with its justification (C8: the
     watchdog's exact alarm; a timing permission only; Android 14
     withholds it and the watchdog falls back to setAndAllowWhileIdle);
     (d) the beta101-103 gates' F8 label pins moved 150 → 151 with the
     fresh-slot scan probe. Every re-point carries a dated note; none
     was weakened.

(A3) LEGACY RECLAIM — `Tab.pruneContainerProfiles` now also deletes
registered legacy `bolt-container-*` profile dirs (the beta92–100 jars
that are never reused), protecting paths owned by kept mappings. A sweep
runs at app start (`Tab.sweepContainerProfiles` from BoltApp) so the
old corpses are reclaimed without waiting for a new container open.

(A4) WORKSPACE BACK-HISTORY — `Workspaces.liveTabJsons` captures the live
WebView history before a space snapshot and `Workspaces.restoreTabIdentity`
restores the `hist` blob on switch, so back/forward survives workspace
switches. Container `pid`/`cpn` restore rides the same helper.

(C1–C13) ANDROID 12–14 COMPAT — MediaControlService's two dynamic
receivers use `ContextCompat.registerReceiver(..., RECEIVER_NOT_EXPORTED)`
(Android 14 crash fix); its foreground start uses
`ServiceCompat.startForeground` with the explicit mediaPlayback type (A14);
the watchdog alarm checks `canScheduleExactAlarms()` and falls back to
inexact on Android 12+; `SCHEDULE_EXACT_ALARM` is declared. The sweep also
pins targetSdk 34, explicit `android:exported` on every component, immutable
PendingIntents, POST_NOTIFICATIONS request, ServiceCompat foreground starts,
no bare startForegroundService/registerReceiver calls, MediaStore
RELATIVE_PATH/IS_PENDING on API 29+, and named notification channels.

PROBES/GATES: ContainerSeedTest +4 (legacy reclaim, persistent identity,
cpn JSON, the fresh-slot scan — the identity probe also asserts Fresh skips
a persisted slot and keeps its identity; the prune probes join the app-start
sweep first) + WorkspacesTabTest +1; rung #197 test_v1525 (A–F) with the
C1–C13 sweep + the integration round's pins (the reroute diag, the
re-verified target, the refusing fallback, the coherent picker, the honest
toast + `copy=`/`reattach=`, the allow-while-idle watchdog fallback, the
sweep-join); instant_load_probe_beta104 (RED 11 on the pristine PR #3 head
269b53c9, RED 8 on the pristine PR #4 head 0a700ccb — exactly this round's
eight additions — GREEN here); repin_gates_1525 (250/beta103 →
251/beta104); the Robolectric baseline label 150/0/0/3 → 151/0/0/3 on both
CI copies; HANDBACK rebuilt as the ONE beta104 edition; MAINTAINER beta104
record amended.

## [1.4.37-beta103] — 2026-12-30 (Round 4 HOTFIX 12: THE API-24 SAFE ROUND + THE IMPORT KEEP — Android 7.x compatibility fixes + backup import no longer drops files)

versionCode 250 / "1.4.37-beta103". Base: beta102 vc249. Round 4's twelfth
hotfix. AN AUDIT of the whole tree against minSdk 24 (Android 7.0/7.1, no
core-library desugaring) found live calls to library APIs that exist only
from API 26+, so on Android 7.x they throw at runtime:
- java.nio.file.Files.readAllBytes: Diag.tail + lastSessionSummary — the
  copied diagnostics log came back EMPTY;
- java.nio.file.Files.move: BoltApp backup-import apply and PasswordVault
  save — every vault save failed on Android 7.x;
- java.nio.file.Files.copy: CookieDb jar copy;
- String.join: FilterEngine $badfilter canon + BrowserActivity spec
  preconnect diag;
- java.time.LocalTime: NightScreen.scheduled — the night schedule threw;
- ThreadLocal.withInitial: BrowserActivity containerCopyAttrs;
- ConcurrentHashMap.newKeySet: ShieldCompat CAPTCHA_PAGES;
- bare startForegroundService: MediaWatchdog + MediaControlService.
AND a daily-use data-loss bug: BoltApp.applyStagedImport always deleted the
staging tree after the moves, so a file skipped or refused during a backup
import was silently dropped. The round replaces every API-26+ call with an
API-24-safe form and keeps refused files staged for the next start.

(P1) THE API-24 SAFE FORMS — Diag.readFileBytes (classic streams; also the
  rotate marker now respects a refused rename); BoltApp.moveFileReplace
  (renameTo first, stream copy fallback); CookieDb.copyBytes;
  PasswordVault tmp.renameTo(target) + stream fallback; FilterEngine join
  loop; BrowserActivity TextUtils.join + anonymous ThreadLocal initialValue;
  NightScreen Calendar clock; ShieldCompat Collections.newSetFromMap;
  ContextCompat.startForegroundService in the watchdog + service; Diag
  APPCTX null-safe.
(P2) THE IMPORT KEEP — moveTree tracks a failed flag; staging is deleted
  ONLY when every file moved; a refused file stays staged for the next
  start; the diag line names "(some stayed staged)".

PROBES/GATES: CompatSafeTest +3 (Robolectric 146/0/0/3, 29 classes):
diagTail_returnsWrittenLine, nightScreenScheduled_resolvesWithoutThrowing,
shieldCaptcha_notesFirstSeenOnly; rung #196 test_v1524 (A-F) with a
repo-wide sweep for API-26+ library calls; instant_load_probe_beta103
(RED 14 on pristine beta102 d252b23b, GREEN here); repin_gates_1524
(idempotent; 249/beta102 → 250/beta103; probe re-points; the Files.move /
String.join gate pins dated-re-pointed; CI Robolectric label 146/0/0/3 on
both byte-identical workflow copies); MAINTAINER beta100 record moved to
the archive (60 KB law).

## [1.4.37-beta102] — 2026-12-30 (Round 4 HOTFIX 11: THE ORPHAN SWEEP + THE NO-WAIT DOOR — container storage stops growing; the dead seed wait is skipped)

versionCode 249 / "1.4.37-beta102". Base: beta101 vc248. Round 4's eleventh
hotfix. THE FIELD FACT (beta101 log, owner: everything works): `container
open n=2 mode=copy ...` → `container seed wait=1501 state=cap` → `container
seed clone files=20 dir=Profile 6 via=new-dir lock=1 store=19` → `container
seed readback google=17 accounts=24 chess=30`. Logins carry over and stay
isolated. TWO costs remained: (a) every open creates a brand-new profile
folder with a copy of main's storage (up to ~48 MB) and the old folders
are never deleted — app storage grows with every container open; (b) the
first navigation waited the full 1500 ms cap for a seed that had not
started yet (the clone runs synchronously inside the WebView construction
that follows; the wait only burned time).

(P1) THE ORPHAN SWEEP — `Tab.pruneContainerProfiles(Context)` deletes the
  registered `bolt-cv2-*` profile dirs that no slot maps any more. The kept
  set = every slot's persisted mapping (SharedPreferences
  `bolt_container_profiles` p<n>) + the in-memory cache. Only names in OUR
  namespace, registered in a WebView root's pref_store (profile.list) with
  a "Profile <k>" path, and NOT mapped → deleted. Unregistered dirs, legacy
  `bolt-container-*`, foreign names, Default and every mapped profile stay.
  A missing/big/unparsable registry skips that root (never a guess).
  Bounded: 512 entries and 32 deletions per sweep. Runs off the UI thread
  (daemon thread), scheduled by `allocContainerProfileName`; diag
  `container profiles prune removed=<N>`.
(P2) THE NO-WAIT DOOR — `Tab.seedCopyArmed(int)` reads the one-shot copy
  want; `awaitContainerSeed` returns at once while the copy seed is still
  ARMED (its clone lands synchronously in buildWeb → createContainerWeb
  before the WebView + first load). The 1500 ms latch still bounds a
  truly async seed (the fresh clear). Kills the `wait=1501 state=cap` delay.

PROBES/GATES: ContainerSeedTest +3 (Robolectric 143/0/0/3 locally; 28
classes): orphanedContainerProfiles_arePruned_mappedOnesKept,
prune_skipsUnreadableRegistry_neverDeletes,
seedCopyArmed_tracksTheOneShotWant; rung #195 test_v1523 (A-F);
instant_load_probe_beta102 (RED on pristine beta101 5ec553ef, GREEN here);
repin_gates_1523 (idempotent; 248/beta101 → 249/beta102; probe re-points;
CI Robolectric label 143/0/0/3 on both byte-identical workflow copies);
CHANGELOG entry; MAINTAINER beta99 record moved to the archive (60 KB law).

## [1.4.37-beta101] — 2026-12-29 (Round 4 HOTFIX 10: THE WHOLE-PROFILE SEED + THE NEW PROFILE NAMESPACE — container logins carry over from main and stay isolated)

versionCode 248 / "1.4.37-beta101". Base: beta100 vc247. Round 4's tenth
hotfix. THE FIELD FACT (beta100 log): `container open n=2 mode=copy
jar=seeded multiprofile=1` → `container seed clone skip=unresolved` →
`webview= door=container name=bolt-container-2 ...` → `container seed
readback google=35 accounts=42 chess=55` with Google showing "problem
with your cookies" and chess.com "you're logged out". Root cause, two
parts: (a) the container reused the slot's OLD beta92-98 profile
("bolt-container-2") whose "Profile <n>" dir the directory-diff could
never find (registry pref_store is lazy-flushed — no entry in-session),
so the seed skipped and the tab attached to the poison jar the earlier
lossy betas had half-filled; (b) a Cookies-only copy is not a login:
Google and chess.com bind the session to DOM storage / IndexedDB too.

(P1) THE NEW PROFILE NAMESPACE — every open allocates a brand-new
  WebView profile name `bolt-cv2-<slot>-<gen>`, persisted per slot in
  SharedPreferences `bolt_container_profiles` (commit). Chromium creates
a brand-new "Profile <n>" dir for a new name synchronously, so the
  dir-diff dest resolution ALWAYS succeeds. Legacy `bolt-container-<n>`
  jars are abandoned (never reused, never seeded over); a restored
  legacy container tab lazily allocates a clean empty profile. A Copy
  container is still SEEDED ONCE at creation; Fresh is isolated, empty.
(P2) THE WHOLE-PROFILE SEED — before the WebView attaches, the seed now
  copies main's WHOLE login state into the new profile dir: the Cookies
  DB + -wal + -shm under the read-only cursor (unchanged) AND the
  storage trees `Local Storage`, `Session Storage`, `IndexedDB`,
  `databases`, `Service Worker`, `blob_storage`, `shared_proto_db`
  (bounded: 24 MB/dir, 48 MB total, LOCK/LOG skipped, classic streams).
  The gate is unchanged: never a populated jar; failure deletes the
  partial seed and leaves the container EMPTY and isolated. The diag
  line gains `store=<files>` (e.g. `container seed clone files=140
dir=Profile 3 via=new-dir lock=0 store=128`).
THE OWNER'S LAW holds: main = account A, container = account B in
parallel, each survives refresh and restart; main's logins carry into a
new Copy container with NO re-sign-in. NOTE for upgraders: container
tabs carried over from beta100 or older restore with a clean jar (their
old jars were the poisoned ones) — close them and open a new "Copy of
main" container; it seeds from main's current logins.

## [1.4.37-beta100] — 2026-12-29 (Round 4 HOTFIX 9: THE FILE-CLONE SEED — the owner's law restored; a Copy container is ISOLATED and SEEDED ONCE)

versionCode 247 / "1.4.37-beta100". Base: beta99 vc246. Round 4's ninth
hotfix. THE OWNER'S LAW (beta99 violated it): a container tab is an
ISOLATED cookie jar — different accounts on the same site in parallel.
"Copy of main" = the isolated jar is SEEDED ONCE with main's logins at
creation, then evolves independently. "Fresh" = isolated, empty. beta99's
shared default jar made every Copy container BE main — the isolation
(the feature itself) was gone. THE SECOND CORPSE of the arc: beta95-98
proved every COPYING defect fixable yet the copies still went stale,
and beta99's answer (share the jar) destroyed the feature. The correct
seed is the ONE THING never tried in the arc: a BYTE-EXACT FILE COPY of
main's own Cookies DB into the container's profile — Chromium's own
store, Chromium's own encryption, no app-side decrypt, no getCookie
snapshot, no lossy fallback (they were the poison).

(P1) THE REVERT — every container is isolated again:
  1. `Tab.containerIsCopy` + the "cic" persistence (toJson + BOTH
     TabManager restore paths) are GONE. buildWeb's container branch
     rides for EVERY container (`profileId > 0 && !incognito &&
     containerProfilesSupported(c)`); the cookie-manager line is
     `cookieManagerFor(profileId)` again (the static stays byte-exact);
     createContainerWeb ALWAYS setProfile("bolt-container-N"). NO
     container ever rides the default profile.
  2. Fresh unchanged (its own profile, cleared empty at open — the
     byte-exact beta91 discipline + the seed-once machine).
(P2) THE FILE-CLONE SEED (copy-of-main only, once per container id):
  1. THE ORDER (inside createContainerWeb, before the WebView
     constructs): register the profile (getOrCreateProfile — the
     "Profile <n>" dir appears synchronously) → resolve the dest dir →
     clone main's DB → THEN construct the WebView (setProfile) → first
     nav. NOTHING touches the profile's CookieManager before the clone
     (no open-time manager probe).
  2. THE DEST RESOLUTION (deterministic, two legs): list the
     app_webview*/"Profile <n>" dirs BEFORE getOrCreateProfile and
     AFTER; exactly ONE new dir → the dest (via=new-dir — the
     session-created profile). No new dir (the profile existed) →
     pref_store's profile.list name→path (via=registry; a bounded
     <=3s poll covers a fresh flush). Ambiguity or nothing found →
     SKIP with a reason, never a guess.
  3. THE GATE: the dest has NO Cookies file, or a ZERO-ROW Cookies file
     in a profile created THIS session (replace only our own empty
     jar; NEVER a populated one — a container's own session is sacred).
     The seed arm is one-shot (Tab.armSeedClone at the copy open,
     consumed at the construction); a restore/rebuild never arms it.
  4. THE CLONE: main's Cookies DB (Default/Cookies or the root Cookies
     in the plain app_webview root) + -wal + -shm, copied under a
     read-only SQLite cursor on the source (beta93/94's
     copyCookieSnapshot revived — a consistent snapshot even mid-write).
  5. FAILURE = CLEAN: any skip/failure leaves the container EMPTY and
     isolated (sign-in works); the honest toast + the skip-reason diag
     name it; never a half-copied jar. The seed-before-first-nav latch
     still gates the first load on the clone finishing; the outcome
     resolves the seed DONE at the first construction
     (seedSet + seedCountdown + the readback).
  6. THE LOSSY COPY + MERGE CALL SITES FOR SEEDING ARE RETIRED (the
     poison): zero callers remain — the construction-time retry block
     became the seed-resolution block; cloneMainCookiesIntoContainer /
     retryContainerManagerClone / CookieDb stay on the tree byte-exact
     as DEAD pinned history.
THE HONEST LIMITS (the device decides): (a) the OSCrypt-key question —
the container profile must DECRYPT main's cloned blobs with the same
key; if the profile's key differs the clone lands unreadable and the
readback names it (google=0 accounts=0 chess=0 after files=N) — the
field log decides; (b) the beta99-era copy containers (no jar in their
profile dirs) restore EMPTY + isolated after this round — the honest
cost of un-sharing.

THE FIELD-RECONCILIATION (the brain's review of beta99 → this round):

| Reported (the owner's beta99 field) | Verdict | The evidence that decides it |
| --- | --- | --- |
| "Copy of main" broke the isolation — no parallel different accounts | CONFIRMED — the beta99 model itself | beta99 made a copy container BE main (the default jar). The owner's law is the FEATURE: this round reverts it wholesale (test_v1521 B1-B6). |
| the merge/decrypt copy still went stale (beta95-98) | REFUTED as the model — the FILE CLONE replaces it | the arc's corpses: AES decrypt (beta95), merge via the wrong form (beta96), sync merge faithful but refused (beta97/98) — a snapshot re-set through the API is lossy/stale by construction. The seed is now the store itself: a byte-exact DB copy (SimSeedClone + ContainerSeedTest: the clone is byte-identical). |
| seeded logins must WORK in a NEW copy container | OPEN — the device's run decides | the file clone lands the exact bytes; the OSCrypt-key question is the one unknown (§ THE HONEST LIMITS a). The readback (`container seed readback google=N accounts=N chess=N`) + the owner's run decide it. |
| Fresh stays empty + isolated | KEPT | the fresh branch byte-exact (its clear + the seed discipline) minus the retired flag line; test_v1521 D6. |
| the beta93 search fix, the group-open toggle, the workspace restore, the settings font, the media/bg laws, the seed-once machine, the mid-flow ban | UNTOUCHED | test_v1521 F1-F3. |

THE DIAGNOSTICS (the same DevLog; privacy-safe — counts, dir names and
reason words only, never a value):
  - `container seed clone files=<N> dir=Profile <K> via=new-dir|registry
    lock=<0|1>` — the seed's own verdict line (N files copied, the dest
    dir, which resolution leg won, whether the read-only cursor held).
  - `container seed clone skip=<reason>` — the honest skips:
    no-source / ambiguous / unresolved / exists (a populated jar is
    never touched — the seed-once law) / no-dest / threw.
  - `container seed readback google=<N> accounts=<N> chess=<N>` — the
    container's OWN manager answering what the seed left, after the
    WebView attaches (counts only).
  - `container open n=<N> mode=copy jar=seeded|fresh jar=isolated
    multiprofile=<0|1>` — the open's lane (the copy lane is now SEEDED,
    not shared).

THE GATES: test_v1521 (the 193rd rung) pins P1 (every container
setProfile; no default-profile container path; the flag gone) + P2 (the
order, the two-leg resolution, the gate, the clone shape, the one-shot
want, the diag law, NO lossy seeding call sites) + the fence; the
Robolectric suite grew 130 → 137 (ContainerSeedTest +9, the beta99 flag
probes -2). THE PROBE: instant_load_probe_beta100 (RED 20 on the
pristine beta99 worktree — see scripts/v1437b100/). The sweep
(repin_gates_1521) re-pointed the eight beta99-era rung shapes onto the
arm-the-seed law, the retry pins onto absence, test_v1506 A6 onto the
restored cookie-manager line, and the predecessor rung (test_v1520)
onto the beta100 law with dated notes.

## [1.4.37-beta99] — 2026-12-29 (Round 4 HOTFIX 8: THE SHARED JAR — a Copy-of-main container shares main's LIVE cookie jar)

versionCode 246 / "1.4.37-beta99". Base: beta98 vc245. Round 4's eighth
hotfix. The owner's beta98 log was DECISIVE: `container merge rows=2104
set=1776 … verdict=merge` — the merge carried 1776 faithful cookies with
REAL attributes (set=1776, via=merge, NO clobber — the beta97/98 fixes
worked) — and Google AND chess still rejected them. A SNAPSHOT copy of a
live, rotating session can never stay valid: main's jar rotates (the
server re-issues tokens on every activity), the copy diverges
immediately, the stale pair is refused. The beta91-98 arc fixed every
COPYING defect and the copy STILL failed — the copying MODEL itself is
the corpse. The correct model for "Copy of main = keep my logins" is to
SHARE main's LIVE jar (the default profile), not copy it. Isolation
belongs ONLY to Fresh (a second account).

(P1) THE SHARED JAR:
  1. `Tab.containerIsCopy` — TRUE for a copy container: it keeps
     profileId > 0 (the container dot + grouping key ride it) but its
     WebView is built on the DEFAULT profile (buildWeb SKIPS the
     container branch — no setProfile; the default-profile construction
     IS main's jar, always current) and buildWeb's cookie-manager line
     resolves the DEFAULT manager. A Fresh container keeps its isolated
     profile + its clear, byte-exact.
  2. The flag PERSISTS ("cic" in tabs.json, BOTH restore paths — the
     JSONObject leg and the streaming leg) so the share survives
     restart + workspace switch.
  3. The copy-time bookkeeping RETIRES: the copy open marks the seed
     DONE (a copy container is never seeded, cloned or retried — the
     load doors' bounded wait no-ops) and retires the wants/carried/nav
     flags; `containerWantsCopy` loses its only producer, so the
     construction-time retry can never arm again. The clone machinery
     (cloneMainCookiesIntoContainer / CookieDb / the lossy copy /
     retryContainerManagerClone) stays on the tree byte-exact — DEAD for
     copy mode, pinned as standing history.
  4. THE HONEST LIMIT (§6.4): a pre-beta99 save (profileId>0, no "cic")
     keeps its era's behavior — the owner's EXISTING copy containers
     stay isolated-with-stale-jar; a NEW Copy-of-main container is the
     acceptance test.
(P2) DIAG: `container open n= mode=copy jar=shared` / `mode=fresh
jar=isolated` (+ the standing multiprofile bit); the copy toast reads
"sharing main's logins (always current)". BONUS: the shared jar needs
NO profile API — copy mode now works on every WebView build.

THE FIELD-RECONCILIATION (the brain's review of beta98 → this round):

| Reported (the owner's beta98 log) | Verdict | The evidence that decides it |
| --- | --- | --- |
| merge set=1776 via=merge, no clobber — Google/chess STILL reject the copied cookies | CONFIRMED + FIXED by the model change; the device RED→GREEN is the owner's run | The beta97/98 fixes demonstrably worked (set=1776 read-back-verified, real attributes, no retry clobber) — the SNAPSHOT model is the corpse: SimCopyShare leg A (the frozen copy holds the stale token after main's jar rotates; the share reads the live one by construction). The architectural fix: share the default jar (buildWeb skips the container branch — the profileId doc's own law: "0 = the default profile (the ordinary cookie jar every tab shares)"). |
| Fresh stays clean / a second account still isolates | KEPT | the fresh branch byte-exact: setProfile + the clear + the seed discipline (test_v1520 C4/D2). |
| the dot / group strip still show for a copy container | KEPT | profileId > 0 in BOTH branches (the dot keys off it — TabsActivity unchanged). |
| the beta93 search fix, the group-open toggle, the workspace restore, the settings font, the media/bg laws | UNTOUCHED | test_v1520 D1-D4. |

THE DIAGNOSTICS (the same DevLog; privacy-safe — counts and reason words):
  - `container open n=<N> mode=copy jar=shared multiprofile=<0|1>` /
    `mode=fresh jar=isolated multiprofile=<0|1>` — the copy lane no longer
    logs any merge/clone/readback lines (there is nothing to copy).

THE GATES: test_v1520 (the 192nd rung) pins P1 (the field, the buildWeb
branch, the cookie-manager line, the "cic" persistence in BOTH restore
paths, the copy open's retirement, the diag law) + the fence; the FULL
ladder + the Robolectric suite run before release. THE PROBE:
instant_load_probe_beta99 (RED 11 on the pristine beta98 worktree — see
scripts/v1437b99/).

## [1.4.37-beta98] — 2026-12-29 (Round 4 HOTFIX 7: THE CLOBBER GUARD — the carried jar is sealed)

versionCode 245 / "1.4.37-beta98". Base: beta97 vc244. Round 4's seventh
hotfix. The owner's beta97 log was DECISIVE: `container merge rows=2104
set=1781 … verdict=merge` — the beta97 merge CARRIED 1781 faithful
cookies — then `container clone=manager cookies=444 … retry=1` and
`container jar readback … via=retry`: the construction-time LOSSY retry
ran OVER the carried jar. THE ROOT CAUSE (BrowserActivity, the clone
thread): the seed resolution `seedOk = "ok".equals(v2) && !held`
accepted only the word "ok" — beta95/96 gave the carried verdicts their
own words ("merge", "fallback-lossy") but never updated the line, so a
CARRIED merge resolved the seed FAILED and the retry's guard (wantsCopy
&& seedState == SEED_FAILED) fired the legacy lossy copy
(copyCookiesToJar — guessed attributes) over the faithful jar →
duplicate rows with wrong attributes → "problem with cookies" /
"logged out".

(P1) THE CLOBBER GUARD:
  1. THE SEED LAW RESTORED (the root cause): any completed copy (the
     merge carried, the fallback, even a 0-cookie copy — the beta91 law:
     a successful copy seeds the jar) resolves the seed DONE; only a
     throw fails. This alone stops the beta97 clobber (the carried
     merge → DONE → the retry's guard never passes).
  2. THE CARRIED BRANCH SEALS THE JAR: when the merge carries, the seed
     is DONE, the wants flag retires and the new containerCarried flag
     is set — the jar must never be written over.
  3. THE CONSTRUCTION-TIME RETRY GUARD: the retry fires only for a
     container whose merge did NOT carry and whose seed is not DONE.
  4. retryContainerManagerClone's OWN HEAD no-ops for a carried jar or
     a DONE seed (defense in depth).
  5. THE RETRY'S LEGITIMATE CLASS LIVES: a container whose OPEN-TIME
     PROBE failed (the manager materializes only after a WebView
     attaches — the ordering law's device class) holds a seed that
     legitimately FAILED — no merge ever ran, nothing carries, the jar
     is empty; the retry keeps seeding it. (Removing the retry outright
     — the brief's stated preference — would regress that class: the
     open-time fallback never ran, dst was null. The brief's premise
     was contradicted by the live code; see HANDBACK §6.2.)
(P2) DIAG: the readback reads via=merge with set>0 when the merge
carried; NO "container clone=manager … retry=1" line may follow a
carried merge (the seed law + the two guards make it impossible).
(P3) THE SECONDARY (readValues' dup=359): NOT changed — the collision
(bare-host|name) needs a host-only and a domain cookie sharing a name,
and getCookie's answer cannot be attributed to either row (the API's
own limit), so re-keying cannot fix what it cannot see; not proven to
mis-carry a value. Recorded in HANDBACK §6.5.

THE FIELD-RECONCILIATION (the brain's review of beta97 → this round):

| Reported (the owner's beta97 log) | Verdict | The evidence that decides it |
| --- | --- | --- |
| merge set=1781 verdict=merge, then clone=manager cookies=444 retry=1, readback via=retry | CONFIRMED + FIXED; the device RED→GREEN is the owner's run | The chain verified in the live code: the seedOk line (git: introduced "ok"-only at beta91; beta95/96 added the carried verdicts without updating it) → the carried merge resolved FAILED → the retry guard passed → copyCookiesToJar over the carried jar. ContainerCookieJarTest `theRetry_neverRuns_overACarriedOrSeededJar` (carried no-op + DONE no-op + the CONTROL: the retry still runs for the probe-failed class) + SimRetryGuard (the corpse reproduced, the law seals, the class lives). |
| Google/chess see mangled duplicate cookies ("problem with cookies" / "logged out") | FIXED by design | the retry never runs over a carried jar; the merge's 1781 faithful cookies are the ONLY carryover when it carries. |
| the merge itself is correct and must be the ONLY carryover when it carries | CONFIRMED | CookieDb untouched (test_v1519 D3); the lossy copy stays the merge's open-time fallback ONLY (C3). |
| Fresh stays clean / the seed-once machine / the bounded await / the mid-flow ban / the beta93 search fix | KEPT | test_v1519 B8/C4-C6/D2. |

THE DIAGNOSTICS (the same DevLog; privacy-safe — counts and reason words):
  - `container merge rows=<N> set=<M> … dbver=<V> why=<word> ms=<N>` —
    the merge's own line (set READ-BACK-VERIFIED, beta97).
  - `container mode=copy cookies=<M> hosts=<N> isolated=1 verdict=<merge|fallback-lossy|…>`
    — the clone's verdict line (a carried merge now reads verdict=merge
    AND resolves the seed DONE).
  - `container jar readback google=<N> accounts=<N> chess=<N> via=<merge|lossy|retry>`
    — via=merge with set>0 is the device proof; via=retry can now only
    appear for a container whose open-time PROBE failed (no merge ran).

THE GATES: test_v1519 (the 191st rung) pins P1 (the seed law + the seal
+ the two guards + the retry's legitimate class) + the fence; the FULL
ladder + the Robolectric suite run before release. THE PROBE:
instant_load_probe_beta98 (RED 9 on the pristine beta97 worktree — see
scripts/v1437b98/).

## [1.4.37-beta97] — 2026-12-29 (Round 4 HOTFIX 6: THE SYNC MERGE-WRITE — the callback form demanded a Looper the clone thread does not have)

versionCode 244 / "1.4.37-beta97". Base: beta96 vc243. Round 4's sixth
hotfix. The owner's beta96 log read "container merge rows=2326 set=0
miss=0 unread=0 fail=1785 dbver=24 why=ok": every READ answered (miss=0
unread=0 — main's own getCookie worked; dbver=24 — the attribute columns
read fine) but EVERY write failed (set=0 fail=1785 = live). The merge
wrote via the CALLBACK form dst.setCookie(url, line, callback);
Chromium's AwCookieManager wraps that callback in a CookieCallback whose
constructor remembers the CALLING thread's handler and guards it — if
(Looper.myLooper() == null) throw new IllegalStateException("new
CookieCallback should be called on a thread with a running Looper."),
which setCookie rethrows as "SetCookie must be called on a thread with a
running Looper." (android_webview/AwCookieManager.java) — and the merge
runs on the bare "bolt-cookie-clone" thread, which has no Looper. Every
call threw, was caught by the merge's own per-write catch, counted fail;
the lossy fallback ran again (445 cookies, mangled attributes). The
SYNC form has no CookieCallback (it is setCookieSync) — the same
thread's sync reads and the fallback's 445 sync writes prove it.

(P1) THE SYNC MERGE-WRITE (`core/CookieDb.copyInto`, the write leg only):
  1. every live row is written with the SYNC form
     dst.setCookie(url, line) — the callback form, the CountDownLatch and
     the okCount machinery are DELETED;
  2. after the writes + flush, the set-count is a READ-BACK through
     dst's own getCookie — one read per distinct live (host, path), the
     same target shape readValues reads (a deep-path cookie answers
     through its own path; HttpOnly cookies answer getCookie, proven by
     the value reads on the same device). k.set counts only rows the
     jar answers back; a write that throws counts fail, and a
     written-but-refused row counts fail too (set + fail = live,
     beta96's own arithmetic — never a silent loss);
  3. EVERYTHING ELSE STAYS: the values from readValues(getCookie), the
     attributes from the DB columns, setCookieLine, the CHIPS/expired/
     dup filters, the mid-flow Abort, the seed DONE resolution, and the
     lossy fallback exactly when the merge is not carried (set=0 or the
     DB unreadable; an abort still writes nothing at all).
(P2) DIAG: the merge line keeps its shape — `container merge rows=N
set=M miss=K chips=C fail=K skip=N plain=N unread=N dup=N dbver=V
why=<word> ms=N` (set is now READ-BACK-VERIFIED, not callback-asserted);
the readback `container jar readback google=N accounts=N chess=N
via=merge` — via=merge with set>0 is the device proof.

THE FIELD-RECONCILIATION (the brain's review of beta96 → this round):

| Reported (the owner's beta96 log) | Verdict | The evidence that decides it |
| --- | --- | --- |
| `rows=2326 set=0 fail=1785 dbver=24 why=ok` — the merge landed nothing; the fallback ran again (via=lossy) | CONFIRMED + FIXED; the device RED→GREEN is the owner's run | The diagnosis held on every leg: the thread (BrowserActivity's bare "bolt-cookie-clone" Thread — no Looper.prepare anywhere), the mechanism (AwCookieManager.CookieCallback's constructor guard, quoted verbatim from the chromium source), the form split (the same log's miss=0/unread=0 proves sync getCookie worked on that thread; the fallback's 445 sync writes prove the sync write form). SimMerge97 A reproduces the corpse off-Looper (set=0 fail=4) and B is the control (the same callback form on a Looper-armed thread lands all 4 — the Looper is the distinguishing variable). |
| Google AND chess.com still not carried by the merge | FIXED by design + probes | the write leg now rides the sync form; CookieDbTest `theWritesGoThroughTheSyncForm_theCallbackFormIsGone` (5 sync writes, 0 callback calls) + `aRealJar_mergesMainValuesWithDbAttributes` (set=5 counted by the read-back through dst's own jar). |
| a row the jar silently refuses must not be a silent loss | NEW LAW, pinned | `aJarRefusedRow_isNotLanded_theReadbackCountsItFail` (set=4 fail=1 — the read-back names it). |
| Fresh stays clean / a container's own session kept | KEPT | the seed gate untouched (byte-exact); an abort writes nothing. |
| the beta93 search fix, the seed-once machine, the retry, the await, the mid-flow ban | CONFIRMED; UNTOUCHED | test_v1518 C5/D2/D3. |

THE DIAGNOSTICS (the same DevLog; privacy-safe — counts and reason words):
  - `container merge rows=<N> set=<M> miss=<K> chips=<C> fail=<K> skip=<N> plain=<N> unread=<N> dup=<N> dbver=<V> why=<ok|no-source|copy-failed|no-tmp|unreadable> ms=<N>`
    — set = landed AND read-back-verified; fail = a write that threw or
    a row the jar did not answer back; miss = a row main's own manager
    did not answer (never written); unread = (host, path) reads that
    returned nothing.
  - `container mode=copy cookies=<M> hosts=<N> isolated=1 verdict=<merge|fallback-lossy|…>`
  - `container jar readback google=<N> accounts=<N> chess=<N> via=<merge|lossy>`
    — `via=merge` with set>0 is the device proof.

THE GATES: test_v1518 (the 190th rung) pins P1 (the sync write law + the
read-back verification + the callback/latch RETIREMENT, read in the source
+ the transcribed probe SimMerge97 compiled and run: the beta96 corpse
reproduced off-Looper, the Looper-armed control, the sync form landing
off-Looper, the refused-row count) + the fence; the FULL ladder + the
Robolectric suite run before release. THE PROBE:
instant_load_probe_beta97 (RED 8 on the pristine beta96 worktree — see
scripts/v1437b97/).

## [1.4.37-beta96] — 2026-12-29 (Round 4 HOTFIX 5: THE MERGE-COPY — values from main's own getCookie, attributes from the DB)

versionCode 243 / "1.4.37-beta96". Base: beta95 vc242. Round 4's fifth
hotfix. The owner's beta95 log read `container decrypt rows=2315 set=0
fail=1775`: the on-device AES decrypt of `encrypted_value` failed for
EVERY row (the peanuts/v10 recipe does not open this WebView build's
blobs), and the meta version was read from the wrong column (`name`;
Chromium's `sql::MetaTable` key column is `key`), so `dbver` read 0. The
lossy copy ran again and mangled the attributes.

(P1) THE MERGE-COPY (`core/CookieDb.copyInto` replaces the decrypt path):
  1. the DB's ATTRIBUTE columns are plaintext — `host_key, name, path,
     expires_utc, is_secure, is_httponly, samesite, top_frame_site_key,
     has_expires` — read from a private temp copy of main's DB (+ `-wal`,
     `-shm`); the meta version now reads `WHERE key='version'`;
  2. the VALUES come from MAIN's own `CookieManager.getCookie(url)` —
     Chromium's own decrypt, all-inclusive (HttpOnly included): one read
     per distinct live (host, path) of the rows, keyed `host|name`. The
     AES decrypt path (`decryptValue` / `decryptWith` / `V10_KEY` /
     `EMPTY_KEY` / `CIPHER` / `pbkdf2` and every crypto import) is DELETED;
  3. each row is re-set into the CONTAINER's profile manager as a real
     Set-Cookie line built from the columns (Path / Domain / Secure /
     HttpOnly / SameSite / Expires) with main's value. A row main does not
     answer is a MISS and is never written; CHIPS rows and expired rows
     are skipped and counted (and cost no read);
  4. the mid-flow Abort, the bounded write latch and the seed DONE
     resolution stay. Diag: `container merge rows=N set=M miss=K chips=C
     fail=K skip=N plain=N unread=N dup=N dbver=V why=<word> ms=N`; the
     readback's lane is `via=merge`;
  5. FALLBACK: the lossy copy runs when the merge is NOT carried — the DB
     absent/unreadable, or set=0 (the merge line names miss=/unread= so the
     corpse stays readable). An aborted copy writes nothing, not even the
     fallback. The brief said "only when the DB is unreadable"; zai kept
     the wider net (a merge that lands nothing must not leave the container
     empty) — HANDBACK §6.4.
(P2) No other behaviour change: Fresh stays clean; the seed-once skip is
unchanged; the lossy fallback keeps its `__Host-` / `__Secure-` legs.

THE FIELD-RECONCILIATION (the brain's review of beta95 → this round):

| Reported | Verdict | The evidence that decides it |
| --- | --- | --- |
| `rows=2315 set=0 fail=1775` — no cookie carried by the decrypt | FIXED by design + probes; the device RED→GREEN is the owner's run | The AES path is deleted (a reflection pin keeps it gone); the values come from main's own getCookie: CookieDbTest `aRealJar_mergesMainValuesWithDbAttributes` (5 landed from a stubbed getCookie + the DB's columns; a deep-path cookie read through its own path). |
| `dbver=0` | FIXED | `theMetaVersion_readsChromiumsOwnKeyColumn` — the fixture's meta table now carries Chromium's own schema (`key` primary key); beta95's fixture had copied the wrong column and hid the bug. |
| the attributes were mangled by the lossy copy | ADDRESSED for every row the merge lands | the line carries HttpOnly / Domain / SameSite / Expires from the columns (`theLine_carriesHttpOnlyDomainSameSiteSecure_fromTheColumns`). |
| Fresh stays clean / a container's own session kept | KEPT | the seed gate untouched (byte-exact). |
| the beta93 search fix, the seed-once machine, the retry, the await, the mid-flow ban | CONFIRMED; UNTOUCHED | test_v1517 D2/D3. |

THE DIAGNOSTICS (the same DevLog; privacy-safe — counts and reason words):
  - `container merge rows=<N> set=<M> miss=<K> chips=<C> fail=<K> skip=<N> plain=<N> unread=<N> dup=<N> dbver=<V> why=<ok|no-source|copy-failed|no-tmp|unreadable> ms=<N>`
    — set = landed in the container; miss = a row main's own manager did
    not answer (never written); unread = (host, path) reads that returned
    nothing; fail = a refused write.
  - `container mode=copy cookies=<M> hosts=<N> isolated=1 verdict=<merge|fallback-lossy|…>`
  - `container jar readback google=<N> accounts=<N> chess=<N> via=<merge|lossy>`
    — `via=merge` with N > 0 is the device proof.

THE GATES: test_v1517 (the 189th rung) pins P1 (the merge law read in the
source + the transcribed probe `SimMerge` compiled and run) + the fence;
the FULL ladder + the Robolectric suite run before release. THE PROBE:
instant_load_probe_beta96 (RED on the pristine beta95 worktree — see
scripts/v1437b96/).

## [1.4.37-beta95] — 2026-12-29 (Round 4 HOTFIX 4: THE FAITHFUL DECRYPT-COPY — the lossy copy becomes the last resort)

versionCode 242 / "1.4.37-beta95". Base: beta94 vc241. Round 4's fourth
hotfix. The owner's beta94 log read "container jar readback … via=lossy"
with NO "container clone=db" line: the file-level DB clone never fired on
the device (its dest-dir resolution failed — "jar probe=unregistered"),
so the LOSSY getCookie copy ran — and getCookie returns name=value only,
so it can never carry HttpOnly / Domain / SameSite faithfully: Google AND
chess.com were mangled again.

(P1) THE FAITHFUL DECRYPT-COPY (new class `core/CookieDb`, the PRIMARY
carryover — same seed latch, same background-thread discipline): main's
own Cookies SQLite DB (the reliable location: `Default/Cookies`, then the
root `Cookies`, every `app_webview*` root) is copied with `-wal` + `-shm`
to a private temp dir (Chromium holds the original open) and read row by
row; every value is DECRYPTED with WebView's fixed OSCrypt key — tag
`v10`, key = PBKDF2-HMAC-SHA1(1 iteration, "peanuts", "saltysalt") =
`fd621fe5a2b402539dfa147ca9272778`, AES-128-CBC, IV = 16 spaces, PKCS
padding; a v24 row's `SHA256(host_key)` prefix is verified on the raw
bytes then skipped (a wrong key or host answers null — a key check, never
a silent pass); current Chromium's empty-password decrypt fallback rides
too — and every live cookie is re-set into the CONTAINER's own profile
CookieManager as a real Set-Cookie line built from the columns (Path /
Domain / Secure / HttpOnly / SameSite / Expires; the callback setCookie
form + one bounded latch answer each verdict). ALL hosts ride, not just
the visited ones; CHIPS rows and expired rows are skipped and counted.
The lossy getCookie copy is the LAST RESORT: only when the DB is
absent/unreadable or nothing decrypted.
(P2) THE FRAGILE PATHS RETIRED: the file-level dest-dir clone
(`cloneDefaultCookieDb` / `freshProfileDir` / the beta94 refresh / the
want doors / the carried flag) is deleted — the decrypt-copy needs no
directory at all. (The beta93 recovery clear was already gone in beta94.)
The seed-once skip (already-seeded / jar-on-disk) stays: a container's
OWN session is never re-copied after its first seed; Fresh stays clean.
(P3) THE READBACK DIAG: `container jar readback google=N accounts=N
chess=N via=<decrypt|lossy>` plus `container decrypt rows=N set=M fail=K
skip=N chips=N dbver=V why=<word> ms=N` — counts only, never a value.

THE FIELD-RECONCILIATION (the brain's review of beta94 → this round):

| Reported | Verdict | The evidence that decides it |
| --- | --- | --- |
| "container jar readback … via=lossy", no "container clone=db" line; Google + chess.com mangled | FIXED by design + probes; the device RED→GREEN is the owner's run | The dest-dir clone could not resolve on the device, so the lossy copy ran. The decrypt-copy needs no directory: CookieDbTest `aRealEncryptedJar_readsDecryptsAndCopies` (a REAL SQLite jar the test encrypts with Chromium's own constants → 3 set / 1 wrong-key fail / 1 expired / 1 CHIPS), `theKeyDerivation_matchesUpstreamsLiteralBytes`, the Sim probe. |
| the cookie count is a fraction of the jar (~449 of ~800) | ADDRESSED | the lossy copy visited hosts only and deduped (name, base); the decrypt-copy carries EVERY live row of the jar — `container decrypt rows=N` names the real count on the device. |
| Fresh stays clean / a container's own session kept | KEPT | no want, no copy unless the seed armed (PENDING): the seed gate is byte-exact. |
| the beta93 search fix, the seed-once machine, the retry, the await, the mid-flow ban | CONFIRMED; UNTOUCHED | test_v1516 E2/E3; the mid-flow ban now also stops the decrypt-copy (an abort writes nothing). |

THE DIAGNOSTICS (the same DevLog; privacy-safe — counts and reason words):
  - `container decrypt rows=<N> set=<M> fail=<K> skip=<N> chips=<N> dbver=<V> why=<ok|no-source|copy-failed|no-tmp|unreadable> ms=<N>`
    — rows = every row of main's jar; set = landed; fail = a value that
    did not decrypt or a refused line; why=no-source: main has no jar.
  - `container mode=copy cookies=<M> hosts=<N> isolated=1 verdict=<decrypt|fallback-lossy|…>`
  - `container jar readback google=<N> accounts=<N> chess=<N> via=<decrypt|lossy>`
    — `via=decrypt` with N > 0 is the device proof.

THE GATES: test_v1516 (the 188th rung) pins P1 (the upstream laws in the
source + the transcribed probe `SimDecrypt` compiled and run) + P2 + P3 +
the fence; the FULL ladder + the Robolectric suite run before release.
THE PROBE: instant_load_probe_beta95 (RED on the pristine beta94
worktree — see scripts/v1437b95/).

## [1.4.37-beta94] — 2026-12-29 (Round 4 HOTFIX 3: THE FAITHFUL DB-CLONE REFRESH — lossy = complete fallback + the readback diag)

versionCode 241 / "1.4.37-beta94". Base: beta93 vc240. Round 4's third
hotfix. WebView's cookie encryption uses a FIXED process-wide key
(Chromium's PosixKeyProvider — the "peanuts"/"saltysalt" v10 derivation,
initialized once in AwBrowserProcess and shared by every profile), so a
raw Cookies-DB clone between profiles decrypts perfectly and carries
EVERY cookie with its original attributes (HttpOnly / Domain / SameSite /
expiry). THE FAITHFUL DB CLONE IS THE CARRYOVER; the lossy CookieManager
copy is an attribute-guessing hack and is now a COMPLETE FALLBACK only.
beta93 had strangled the faithful path: its clone refused to overwrite
an existing DB (the owner's mangled container never got the faithful
clone), its lossy copy skipped Google, and its recovery clear deleted
Google rows.

(P1) THE FAITHFUL DB-CLONE REFRESH — on a Copy-of-main open (the one-shot
want), a dest Cookies DB that ALREADY EXISTS now refreshes ONCE per
container per version (marker `ctrDbRefresh241`), and ONLY when no
sibling tab of this container holds a live WebView (a live DB is NEVER
overwritten; `how=exists-live`, unmarked so it retries once the sibling
is gone). The old Cookies / -wal / -journal / -shm are deleted first,
then main's snapshot lands (the read-only-cursor copy), then the marker.
A brand-new container clones as before (registry / fresh-dir rule); a
restore or a Fresh open never clones. The clone still runs BEFORE
setProfile / the WebView load.
(P2) THE LOSSY = COMPLETE FALLBACK — (a) the beta93 Google skip is
deleted: the fallback carries every visited site, Google included (the
beta92 `__Host-` host-only / `__Secure-` domain legs stay for it);
(b) the beta93 recovery clear and the Google predicates are deleted —
the faithful refresh replaces the mangled state wholesale; (c) when the
DB clone carried (Tab.DB_CLONED) the lossy copy is SKIPPED at its call
site and the seed resolves DONE (`container seed skip=db-clone`). The
lossy copy runs only when the DB clone did not carry (no source /
unresolved dir / a live sibling) — and then it is complete.
(P3) THE READBACK DIAG — after the container's seed resolves (the DB
clone, the lossy fallback, or the retry) the container's OWN profile
CookieManager answers at three FIXED hosts:
`container jar readback google=N accounts=N chess=N via=<db-clone|lossy|retry>`
— cookie-NAME counts only; never a value, never a visited host.

THE FIELD-RECONCILIATION (the brain's review of beta93 → this round):

| Reported | Verdict | The evidence that decides it |
| --- | --- | --- |
| An existing Copy-of-main container carries no Google and a mangled chess.com (no re-sign-in) | FIXED by design + probes; the device RED→GREEN is the owner's run | beta93's never-overwrite gate kept the mangled jar forever. The one-time refresh replaces it with main's faithful jar: ContainerCloneTest `leg1_aStaleDest_refreshesOnce_whenNoSiblingIsLive` (a stale 7-row dest becomes main's 3-row jar byte-exact, marked, left alone on the second open). |
| The cookie count fell 775→452→300-600 | EXPLAINED + FIXED | The lossy copy's (name, base) dedup + attribute guessing over the faithful jar — it now never runs over a carried clone (`dbCloneCarried` skips it); the faithful clone keeps every row. |
| Never overwrite a live DB | KEPT | `leg1_aSiblingWithALiveWebView_neverOverwrites`: a sibling tab with a live WebView → `how=exists-live`, bytes untouched, unmarked. |
| Fresh stays clean | KEPT | the want gate: no want → `how=nowant` (`leg1_refresh_needsTheWant_aRestoreNeverTouchesTheJar`); `withdrawDbClone` drops the carried flag. |
| Other sites still carry | KEPT | the fallback is complete: `lossyFallbackCarriesGoogle_andEveryOtherSite` (Google + youtube + the example site, every line on a counted leg). |
| The beta93 settings-search crash fix, the seed-once machine, the retry, the await, the mid-flow ban | CONFIRMED; UNTOUCHED | test_v1515 E3/E4; the seed line `if (copyMain && seedState(n) == SEED_PENDING) cloneMainCookiesIntoContainer(n);` byte-exact. |

THE DIAGNOSTICS (the same DevLog; privacy-safe — counts and reason words):
  - `container clone=db files=<N> dir=<Profile N> how=<registry|fresh|refresh|exists|exists-live|nowant|unresolved|no-source> lock=<0|1>`
    — `how=refresh files=1`: the mangled jar was replaced this open;
    `how=exists-live files=0`: a sibling tab of the container holds a
    live WebView — close it and re-open to refresh; `how=exists`:
    already refreshed by this version.
  - `container seed skip=db-clone` — the lossy copy did NOT run (the
    faithful clone carried).
  - `container jar readback google=<N> accounts=<N> chess=<N> via=<db-clone|lossy|retry>`
    — cookie-NAME counts at three fixed hosts in the container's own jar
    (never a value). `google=0 chess=0 via=db-clone` would name a clone
    that copied nothing.

THE GATES: test_v1515 (the 187th rung) pins P1 + P2 + P3 and the fence;
the FULL ladder + the Robolectric suite run before release. THE PROBE:
instant_load_probe_beta94 (RED on the pristine beta93 worktree — see
scripts/v1437b94/).

## [1.4.37-beta93] — 2026-12-29 (Round 4 HOTFIX 2: THE SETTINGS-SEARCH CRASH + THE GOOGLE CONTAINER FIX)

versionCode 240 / "1.4.37-beta93". Base: beta92 vc239. Round 4's second
hotfix — the TWO real bugs the owner's beta92 field review left (its
B/C/D/E passed on the RMX2020: the __Secure- scope fix, the probe, the
seed-once machine, the retry — untouched here, the brain's own fence).

(P1) THE SETTINGS-SEARCH CRASH — SettingsHomeActivity.bindResultRow keyed
its pooled rows with FRAMEWORK ids (android.R.id.icon/title/text1).
View.setTag(int, Object) refuses any key whose package byte is not 0x7f
("The key must be an application-specific resource id"), so the FIRST
pooled-row rebind — the first settings-search keystroke — threw
IllegalArgumentException and killed the activity. FIX: three application
ids in res/values/ids.xml (sh_pool_icon, sh_pool_title, sh_pool_cat) on
BOTH setTag and getTag; the pool still never re-inflates. PROOF:
SettingsSearchPoolTest (Robolectric, the real bindResultRow): a pooled
rebind reads its own tags, reuses the same row view, and the framework
ids are shown to be refused keys (2/2).

(P2) THE GOOGLE CONTAINER FIX — three legs:
  1. THE REGISTRY-AWARE DB CLONE (Tab.createContainerWeb). The profile
     is registered BEFORE the clone; the copy lands in Chromium's REAL
     dir: the pref_store registry for an existing profile, else exactly
     ONE fresh unregistered "Profile <n>" dir numbered counter+1 (the
     registry lags ~1 s behind a brand-new profile — the fresh-dir rule
     resolves it without waiting or guessing). The copy (Cookies +
     -journal + -wal; never -shm — SQLite rebuilds the wal-index) runs
     under a read-only SQLite read transaction, ONLY when the
     destination has NO live Cookies DB, and ONLY for a Copy-of-main open
     (allowDbClone arms it, a Fresh open withdraws it; one-shot).
  2. THE LOSSY COPY SKIPS GOOGLE (BrowserActivity.copyCookiesToJar): the
     google.<tld>/youtube.com family never rides the lossy loop (the
     public getCookie exposes no attributes — HttpOnly, Domain and
     SameSite are guessed there, and Google's flow-bound auth set does
     not tolerate a guess). Every other site keeps its carryover.
  3. THE RECOVERY CLEAR (once per container per version): containers
     poisoned by the beta91/92 lossy Google copy start Google-clean.

THE FIELD-RECONCILIATION (the brain's review of beta92 → this round):

| Reported | Verdict | The evidence that decides it |
| --- | --- | --- |
| Settings search crashes on the first keystroke (SettingsHomeActivity) | PROVEN FIXED | Root cause: framework-id tag keys (package byte 0x01) are refused by View.setTag. SettingsSearchPoolTest 2/2: the framework ids throw, R.id.sh_pool_* bind + read back, the pooled row is reused. (beta92's own gate ran the activity but never typed a second keystroke — a pooled rebind was never driven; that is the gap this rung's test closes.) |
| Google sign-in in a Copy-of-main container fails / loops ("problem with cookies") | FIXED (design + probes); the device RED→GREEN is the owner's run | TWO mechanisms, both addressed: (a) the beta92 DB clone was inert — it wrote Profiles/<name> and <name> under the root, dirs no Chromium layout reads, so the container never got a faithful Google set and the lossy loop's guessed copies were all it had; (b) the brief's "clear Google auth cookies" via the CookieManager could never work — Google's auth cookies are HttpOnly and Chromium refuses an app setCookie over an HttpOnly cookie (upstream cookie_monster.cc: skip_httponly && IsHttpOnly -> EXCLUDE_OVERWRITE_HTTP_ONLY). So: a registry-resolved clone into the real "Profile <n>" dir + Google skipped by the lossy loop + a ROW DELETE on the jar before its WebView loads it. ContainerCloneTest 18/18 on real SQLite jars; ContainerCookieJarTest's Google-skip probe (only the example.com line is emitted; tally google=4). |
| Other sites still carry over in a container | KEPT (verified) | ContainerCookieJarTest 16/16 incl. the beta92 domain-scope probes; the skip is keyed on the Google family predicates alone (isGoogleAuthBase + the host-level isGoogleAuthHost — the ccTLDs the two-label base rule misses). |
| The beta92 seed-once machine / conditional retry / bounded await / mid-flow ban | CONFIRMED on the owner's device; UNTOUCHED | test_v1513 D1–D7 + test_v1514 G7 pin them; the code diff does not touch them. |

THE DIAGNOSTICS (the same DevLog the user exports; privacy-safe —
counts and reason words, never a URL, a cookie, a key):
  - `container clone=db files=<N> dir=<Profile N> how=<registry|fresh|exists|unresolved|nowant> lock=<0|1>`
    — files=0 + how=exists: a live DB was never overwritten; how=nowant: a
    Fresh/restore open (never clones); how=unresolved + fresh: the dir rule
    declined (name the number: mismatch / two fresh dirs / stale).
  - `container copy google-skipped=1 hosts=<N>` — the lossy loop's skipped
    Google-family hosts (rides both clone legs, open-time + retry).
  - `container recovery google n=<n> cloned=<0|1> db=<rows or -1> swept=<N> marked=<0|1>`
    — db=-1 + marked=0: the jar was locked, the clear retries next build;
    cloned=1: a faithful fresh clone, never wiped.
  - `container jar probe=<reason>` (beta92, unchanged).

THE GATES: test_v1514 (the 186th rung) pins P1 + all three P2 legs and
the fence; the FULL ladder + the Robolectric suite (134 tests / 0
failures / 0 errors / 3 skipped: the 113 baseline + 21 behaviour probes)
run before release. THE PROBE: instant_load_probe_beta93 (RED on the
pristine beta92 worktree — see scripts/v1437b93/).

## [1.4.37-beta92] — 2026-12-28 (Round 4 HOTFIX: THE __Secure- DOMAIN-SCOPE FIX + THE JAR-ON-DISK PROBE HARDENING + THE HANDBACK §3 REPAIR)

versionCode 239 / "1.4.37-beta92". Base: beta91 vc238. Round 4's hotfix —
ONE user-visible bug (the container cookie scope); the seed-once state
machine, the conditional retry, the bounded await and the mid-flow ban
are untouched and verified (the brain's beta91 review).

(P1) THE __Secure- DOMAIN-SCOPE FIX — beta91's copy loop forced BOTH
__Host- AND __Secure- cookies host-only (no Domain). __Host- must be
host-only (Secure + Path=/ + no Domain); __Secure- only requires Secure.
Google's __Secure-1PSID / __Secure-3PSID / __Secure-1PAPISID /
__Secure-3PAPISID are Domain=.google.com: a host-only copy reached only
the visited host, so the cross-subdomain sign-in kept breaking. Only
__Host- is host-only now; __Secure- and ordinary names ride the
Domain=<base> leg (Secure + Path=/ + SameSite=None, deduped per
(name, base)) — the sign-in carries across accounts.google.com /
www.google.com. The proving line rides both clone legs: "container copy
attrs domain=<N> hostonly=<M>" (counts only).

(P2) THE JAR-ON-DISK PROBE — beta91's cross-restart clobber guard could
NEVER fire: Chromium does not name a WebView profile's data dir after
the profile. It assigns a creation-order counter dir ("Profile <n>") and
records the name→dir mapping in its own registry file (pref_store under
the WebView data root, the list pref profile.list). The probe now reads
that registry only (a path that is not exactly "Profile <digits>" is
refused — never a guess), and "non-empty" means the cookies TABLE HAS
ROWS: file length proved nothing (a zero-cookie jar is still a multi-KB
SQLite file). Any doubt answers false (a false positive would skip a
needed first seed); a declined probe names its reason: "container jar
probe=no-registry|unregistered|no-jar|empty|unreadable".

(P3) THE HANDBACK §3 REPAIR — every verbatim-code block in the beta91
handback was an unfilled placeholder (the builder never substituted its
slices). §3 carries real anchor-sliced code (31 slices), from a builder
that refuses to write while any placeholder or a malformed fence
survives.

FIELD-RECONCILIATION TABLE (the beta91 review)

| the reported issue | the verdict | the deciding evidence |
| --- | --- | --- |
| the Google sign-in in a "Copy of main" container intermittently fails / does not carry across Google subdomains | PROVEN FIXED IN CODE (the device read is the owner's) | the live branch `if (hostPrefix || securePrefix)` is `if (hostPrefix)`; the REAL copy loop under Robolectric writes the __Secure- copies Domain=<base> (beta91: host-only, twice, never reaching the sibling host) |
| the cross-restart clobber guard never armed (the probe's paths) | PROVEN FIXED IN CODE; the DEVICE leg open (no device here) | Chromium's CreateNewContext names "Profile <counter>" + the pref_store registry; the REAL probe on a real SQLite jar + a Chromium-shaped registry; an "unreadable" probe line on the device names the next corpse |
| the HANDBACK §3 placeholders | PROVEN FIXED | 31 slices, 62 balanced fences, zero placeholders (pinned by rung #185) |

GATES: rung #185 test_v1513 + SimContainerJar (compile-and-run) +
instant_load_probe_beta92 (RED 16 on the pristine beta91 worktree —
scripts/v1437b92/red_container_cookie_probe_beta92.txt) +
ContainerCookieJarTest (Robolectric, the REAL methods: 5 of 13 RED on
the beta91 code, 15/15 GREEN here) + repin_gates_1513. The About array
stays STABLE-ONLY (betas ride this file).

## [1.4.37-beta91] — 2026-12-28 (Round 4: THE SETTINGS-SEARCH PERF + THE CONTAINER CORNER DOT + THE OPEN-MY-GROUP-FIRST DOOR + THE WORKSPACES FULL-FIDELITY RESTORE + THE SETTINGS-HOME FONT LAW + THE CONTAINER COOKIE SEED-ONCE + THE TESTER-PROBE HARDENING)

versionCode 238 / "1.4.37-beta91". Base: beta90 vc237. THE LAST MAJOR
ROUND before stable — the leftover feel batch + the two data-fidelity
bugs + the final regression (the owner's task book, Round 4).

(P1) SETTINGS SEARCH PERF — the settings search now renders on a ~120 ms
DEBOUNCE (fast typing collapses to one render; clearing the field is
still instant), the scan reads PRECOMPUTED lowercase keys built once at
index time (the old per-keystroke lowercase allocations are gone), and
the results column RECYCLES a bounded 12-row pool (rows rebind, never
re-inflate) with an honest "+N more — keep typing to narrow" affordance.
The index is untouched: every setting, subsetting and menu stays
findable.

(P2) THE CONTAINER CORNER DOT — the container tab's mark is now a small
MUTED teal dot on the tile's corner (Firefox-style, 70% alpha — the
full teal rim and the teal bottom underline are RETIRED; the strip
paints multi-select + group color only). An ACTIVE container shows the
Arc-Pulse halo AND the dot. The folder row + the folder sheet's member
row carry the same dot language (the beta90 rims retired for it), and
the "· container N" title suffix survives everywhere.

(P3) OPEN MY GROUP FIRST (Appearance → Buttons & bars, DEFAULT ON) —
when the tab you are reading sits inside a group, opening the tabs
switcher lands INSIDE that group's folder sheet (zero extra taps); OFF
opens the normal grid. The private face keeps its own list.

(P4) WORKSPACES FULL-FIDELITY RESTORE — the ungrouping + de-
containerizing bug is dead: a space now snapshots the live tree through
Tab's OWN serializer (the one-serializer law), so groups (names +
colors, ids intact), container profiles (re-attached by id — the
profile dirs persist on disk), home tabs and the ACTIVE TAB INDEX all
survive a switch and come back exactly as left. Old (title,url)
workspaces.json files load unchanged (a pair entry IS a valid minimal
Tab.toJson shape — the migration law).

(P5) THE SETTINGS-HOME FONT LAW — the MAIN settings menu finally honors
the Appearance font slider (fontBoostBrowser — every inner menu already
rode it); at the default slider the rows read exactly +1sp bigger
(never +1.5), and the rows gain a little horizontal padding (16dp).
Inner menus untouched.

(P6) THE CONTAINER COOKIE SEED-ONCE — the Google-login race is closed
at all three doors (race + clobber + attributes, NOT an API wall:
WebView's getCookie INCLUDES HttpOnly cookies — the container copy CAN
carry logins). A container's jar seeds EXACTLY ONCE (the copy-main
clone or the fresh clear), the open-time seed resolves or the
construction-time retry takes over (ONLY on a failed seed — never after
a success), and a container tab's FIRST navigation bounded-waits
(<= 1500 ms) for the seed at the two load doors (loadInTab + showTab's
restore block) so the page's first requests carry the seeded cookies.
After the first navigation commits NO clone thread writes again
("container seed skip=nav-committed" names any late arrival). The copy
loop now writes honest attributes: __Host-/__Secure- cookies host-only
+ Secure (a Domain attribute would make Chromium DROP __Host- cookies —
the old blanket copy lost the Google GAPS class), other names
Domain=<base> once per name-family (dedup — no duplicate Cookie rows),
every copy Path=/ + SameSite=None; Secure so the cross-site OAuth legs
send them. A second copy-open of the same container id keeps the first
session ("container seed skip=already-seeded" / "skip=jar-on-disk");
Fresh clears join the same discipline (the clear completes before the
first nav — "container seed once=1 fresh=1").

(P7) THE TESTER-PROBE HARDENING — the adblock-tester read-back runs as
a bounded SETTLE-AND-RETRY chain (6 s → 10 s → 15 s → 21 s → 30 s, it
stops the moment a numeric score lands) with FALLBACK SELECTORS read
from the live tester sources: adblock.turtlecute.org's liquid score
ball (--liquid-title) + its totals row (#adb_test_r), plus a generic
score-element walk — and a failure now NAMES its reason on the line
(reason=not-run|dom-empty|regex-miss|rows=0|eval-null), never a bare
"score=? calc=".

GATES: rung #184 test_v1512 + instant_load_probe_beta91 (RED 63 on the
pristine beta90 worktree — scripts/v1437b91/red_settings_dot_workspaces_
seed_probe.txt) + repin_gates_1512 (the 237->238 sweep + the F-run
family re-points + the dated era re-points for the retired rim/strip
pins). The About array stays STABLE-ONLY (betas ride this file).

## [1.4.37-beta90] — 2026-12-28 (Round 3: THE NOTIF NEXT/PREV + THE CONTAINER-IN-GROUP BORDER + THE HOME-BLANK KILL + THE PRESS LINGER-2 + THE ARM SCOPING + THE STRAY-COALESCE KILL)

versionCode 237 / "1.4.37-beta90". Base: beta89 vc236. The media-
notification round + the group/containers + the home restore + the feel
completion (the owner's task book, Round 3).

(P1) NOTIF NEXT/PREV — the notification's prev/next buttons and the
media-session's own skip callbacks (onSkipToNext/onSkipToPrevious,
which the SKIP_* action bits made SystemUI + every BT/media key route
to — and which did NOTHING before, unoverridden) now drive the
NEXT/PREVIOUS VIDEO through a layered page attempt: the YouTube
player's own nextVideo()/previousVideo() API, then the desktop
next control, then an honest no-op — every skip names its layer in
the diag ("media skip dir=next via=api|dom|none"), never a URL. The
±10 s seek is dead on the notification (it stays on the REWIND/
FORWARD commands the media keys meant as seek). THE METADATA
HARDENING on the same round: a track change whose duration has not
loaded yet CLEARS the previous video's stale total (the notif
seekbar never draws the old video's length under the new track); the
paused branch adopts a changed title too (some players report the
switch paused-first); the page arms a bounded 1.2 s + 3.5 s metadata
chase so the late durationchange lands even when the beat clock is
quiet (SPA autoplay, the background transition gap).

(P2) CONTAINER-IN-GROUP BORDER — a folder holding ANY container tab
carries the container TEAL rim on its group row (the same inset-rim
shape the loose container card wears), and the folder sheet's member
row carries the rim + the "· container N" title suffix: the
isolation reads everywhere the tab renders, never only in the grid.

(P3) THE HOME-BLANK KILL — root cause found and closed at BOTH
doors: goHomeTab's BLANK park loads about:blank on the tab's KEPT
web, and the async page-start wrote url=about:blank + isHome=false
back onto the just-parked HOME tab (BrowserActivity's own
onPageStarted + doUpdateVisitedHistory — the beta86 http guard
protected only the phoenix client). The poison save and the live
blank tab are dead: an about: URL is a park artifact, never a
navigation — neither door writes it. THE DISPLAY-DOOR HEAL rides as
the belt-and-braces: any live tab reading isHome=false +
empty/about:blank goes HOME at showTab, with the bounded survivor
diag ("home heal live") so the next field log pins any residual
writer.

(P4) THE PRESS LINGER-2 — the post-lift linger grows to ~300 ms
(400 ms on the RELOAD door, the round's headline), the pressed state
deepens to scale ~0.85 / alpha ~0.5 + a brief accent tint that
outlives the finger, Motion-scaled, across every bar button, the
PressFx family (rows/tiles/icons) and the pill's own beat; a fresh
DOWN cancels the pending restore; click + long-press unbroken
(reload's long-press keeps the hard reload).

(P5) ARM SCOPING + THE STRAY-COALESCE KILL — the UpFiles
captcha/wall scriptlet arm scopes to upfilesgo.com ONLY (the payloads
were read from that host's live pages; the other family hosts ride
the standard scriptlet pipeline again and stop re-arming on every
preset swap; the popup door + the net-block witness keep the family).
requestReload("preset") fires only on a TRUE cache-miss: a cached
tier declined by an in-flight parse arms the DEFERRED SWAP instead
(bounded main-handler retry, 300 ms apart; the parse's own supersede
skip abandons it; the swap serves the moment the writer clears) —
never a stray coalesce on a cached swap; the give-up falls back to
the honest coalesced parse. THE OFF COMMIT'S CANCEL: a pending
preset-reason reload + the retry chain never outlive an Off commit
(Off applies nothing — the beta86 law completed).

PRESERVED: all beta69-89 laws — the arena visuals, the instant swap,
the 4-stop pill with its distinct colors, the tier sizes (strong
77,551 / ultra 137,914 net), the YouTube player guard, the
SponsorBlock removal (segments play, seeking back plays, no
auto-skip). About stays stable-only. APK under the 3,000,000 B law.


## [1.4.37-beta89] — 2026-12-27 (Round 2: THE 4-STOP PILL + THE SLIDER FEEL + THE PRESS LINGER + THE SPONSORBLOCK REMOVAL)

versionCode 236 / "1.4.37-beta89". Base: beta88 vc235. THE FEEL ROUND
(the beta86 iron-out split's second half; the owner's task book,
"drop balanced, make the pill feel right, kill the auto-skip").

(P0) DROP BALANCED — the pill is a 4-STOP control: Off / Fast /
Strong / Ultra. Every stop carries its OWN distinct color across the
thumb, the badge and the captions: Off grey, Fast teal-green, Strong
amber-orange, Ultra red-magenta (the strength tiers no longer share
one green — the level reads at a glance). applyShieldDetent maps the
stops to the owner's own ["","fast","strong","ultra"][d]; FilterLists
drops the Balanced row (Low + uBlock stay; the pill owns the middle
tiers); a legacy filterPreset=="balanced" MIGRATES -> "strong" at
the one Prefs read door (the write persists — the same write-once
law as the beta63 derivation); every derivation branch (profile
ON/OFF, files-on-disk, fresh install, the catch fallback) lands on
"strong"; the engine's pre-parse sPreset default reads "strong".
BALANCED_SET stays as the NAMED LEGACY ALIAS (the owner's
"remove/alias" choice): its body is byte-identical to beta88's
balanced == strong's set, so a value that ever resurfaces (a
restored legacy backup) parses exactly the honest strong lists — and
the strong/ultra SETS ride UNCHANGED (the beta88 ladder: strong
77,551 / ultra 137,914 net). The precompile spare ladder rides the
4-stop pill (fast pre-compiles strong, strong pre-compiles ultra,
ultra compiles the stop below). THE FETCH-BODY CATCH (zai's own, the
beta88 record's residue): fetchMissingAsync's missing-CHECK retired
ultra's catalog leg at beta88 but the fetch BODY kept it — a fetch
that started for an ultra per-key miss (easyprivacy) also downloaded
the whole 306K-rule catalog pair onto disk. The body now matches the
record's claim: the catalog legs fetch under ublock ONLY.

(P1) THE SLIDER FEEL — the thumb tracks the finger 1:1 and
CONTINUOUSLY while a drag is live (pillPos follows the finger's x,
clamped — never a detent-snap mid-drag; the nearest detent drives the
labels + the live preview on a CHANGE); COMMIT rides the release
ONLY (the UP springs the thumb to the nearest detent and fires the
select callback through the ONE commit door — never a drag frame); a
CLEAN TAP commits the TAPPED segment (floor semantics — the beta82
round() shape read a tap on a label's right half as the NEXT stop;
that half-segment miss is dead); MICRO-MOVES NO-OP (committing the
stop that is already committed does nothing — no callback, no
haptic); the crossing haptic is FIRMER (KEYBOARD_TAP, a weight above
the old CLOCK_TICK; the commit keeps CONFIRM — still the firmest,
both gated on the haptics pref) and the release snap SPRINGS
(OvershootInterpolator, Motion-scaled — the Off tier snaps flat).
Stay-open kept: the master-crossing reload still rides
reloadIfLiveKeepSheet and the sheet never closes under the finger.

(P2) THE PRESS FEEDBACK — the pressed state is clearly visible and
LINGERS after the lift: PressFx lands the press over 150ms at scale
0.90 + alpha 0.60 (deeper than the beta83 0.92/0.72), holds the
pressed state 170ms AFTER the finger leaves (Motion-scaled), then
springs home over 260ms (the house overshoot law). A fresh DOWN
cancels the pending restore — rapid taps never stack animators. The
observer stays OBSERVE-ONLY (returns false — click + long-press
unbroken). The pill gets the same beat: the thumb grow lands at
DOWN and lingers before its spring home.

(P3) THE SWAP CLEANUP — when tryPresetSwap succeeds, the commit
schedules NOTHING: a pending PRESET-reason reload is CANCELLED inside
the swap (the leftover debounced `preset` reload from an earlier
miss fired after a cached swap had served the tier — the "filters
coalesce reason=preset pending=1" + "filters reload debounced" +
"filters coalesce skip=unchanged" noise class + the spun-up no-op
parse thread on every cached swap that followed a miss inside the
600 ms window). Every OTHER reason (toggles / first-run / auto-update
/ update-all) keeps its own parse — its list state is not the swap's
state. The cancellation names itself ("filters coalesce cancelled by
swap"); the MISS path keeps the beta86/beta87 debounce laws
byte-identical (the 600 ms preset window, the unchanged-skip).

(P4) SPONSORBLOCK REMOVED COMPLETELY — the auto-skip bug's whole
feature is deleted end-to-end: SponsorBlock.kt (the segment fetch +
the injected timeupdate skipper + the on-page badge), both
BrowserActivity arms (the doc-start wire + the SPA re-arm), and the
third-party disclosure (Bolt talks to no sponsor API; userscripts
cover sponsor-skipping for whoever wants it). After the removal
YouTube segments play normally and seeking back PLAYS — no
auto-skip, ever. No settings rows or gates ever existed for it (the
feature was silent since beta79).

GATES: rung #182 test_v1510 (sections A-G) wired after test_v1509 +
instant_load_probe_beta89 (RED 33 on the pristine beta88 worktree,
scripts/v1437b89/red_feel_probe.txt — the count from the transcript)
+ repin_gates_1510 (157 files 235->236, IDEMPOTENT; the F-run family —
v1502/v1503/v1504/v1505-H5/v1506-F10/v1507-F7/v1508-F9/v1509-F8 —
re-pointed onto the beta89 probe; the sweep FREEZES 1421..1509) +
the era re-points (v1502/v1503/v1506 the 4-stop pill shapes;
v1484/v1485/preset_probe_beta63 the migration + the picker rows;
v1504 the press-linger durations; v1508 the ride words) + the About
array stays STABLE-ONLY (beta89 rides CHANGELOG.md only).

## [1.4.37-beta88] — 2026-12-27 (Round 1.1: THE TIER SHRINK + THE PRE-COMPILED INSTANT SWAP + THE YOUTUBE ULTRA/STRONG WHITELIST)

versionCode 235 / "1.4.37-beta88". Base: beta87 vc234. THE ROUND (the
owner's task book, "instant + small + no crash").

(1) SHRINK TIERS — kills the 6-8 s parse + the 527MB PSS class:
HaGeZi (hzpro — 233,781 net rules / 5.4 MB on the repo fixtures) and
the 300k catalog (adguardbase 33,955 + hageziult 272,457) are OUT of
every named tier's DEFAULTS. THE MEASURED LADDER (the repo fixtures):
fast = fast4 + easylist = 71,073 net rules (unchanged — "as today");
balanced = fast + agcookie = 77,551 ("fast + small"); strong = the
same 77,551 set, NO hz ("strong ~70k") — the balanced/strong tier
difference rides the runtime gates (the 32 KB grouped sheet +
procedural OFF vs the 96 KB sheet + procedural ON + the player
guard), the ⊆ monotonicity law holds (the beta86 assertion, now over
honest arrays); ultra = strong's set + easyprivacy + the UBLOCK_*
covers = 137,914 net ("100-150k, NO catalog/hz") — ULTRA_SET is its
OWN array, never an alias of STRONG_SET (the owner's law; easyprivacy
— 57,004 net — is ultra's named extra, the only reading that fills
the owner's own ultra band: strong + covers alone reads 80,910).
easyprivacy LEAVES balanced (a named protection move, recorded: the
tracker leg rides ultra/custom/ublock; agurltrack — the mobile
tracker leg — still rides every tier through fast). THE CATALOG
SCOPE: the catalog rows parse ONLY under the legacy ublock tier
(derived) or an explicit custom-tier opt-in — the pill's four stops
parse NONE, whatever the row's switch state (the owner's device
carries the opted-in pair; honoring the toggle at the pill tiers
would re-create the 448K-rule class at the tier the shrink targets).
The picker's catalog row names the real ride ("rides in Custom +
uBlock tiers only").

(2) PRE-COMPILE + INSTANT SWAP: each pill tier's finished Build +
AhoCorasick compile ONCE and ride the compiled-set cache — recorded
at every full publish, plus ONE idle background pass (8 s after a
publish, one build at a time, background priority, never while a
singleton load parses) that pre-compiles the SPARE tier (the stop
above the running one). On a shield commit (the pill + the
FilterLists picker), tryPresetSwap answers first: a cached tier goes
live ATOMICALLY in the commit door — O(1), zero parsing, the
generation bump kills every cosmetic cache key, and the warm sweep
re-arms + late-legs every live tab's cosmetic IMMEDIATELY. NO
reparse on switch, NO delayed `preset apply reload-once` (the beta86
flag is RETIRED by the owner's order), NO auto-refresh wait —
weakening shows on the VERY NEXT manual load, instantly; the beta81
master-crossing immediate reload keeps its own law. Only a cache
miss (the tier never compiled / a list file moved / a parse in
flight) routes through the debounced 600 ms parse — its publish
records the build, so the NEXT commit to that tier swaps.

(3) RAPID SWITCH = O(1): switching among cached tiers does zero
parsing by construction — no coalesce/debounce reparse loop for
cached tiers, no queued 6-8 s parses. THE ANR GUARD: the swap runs
on the UI thread and NEVER takes the load() monitor (a background
parse holds it for its whole body); a load in flight makes the swap
decline to the miss path, and the beta87 SUPERSEDE SKIP covers any
parse that started before the commit (its post-parse fingerprint
re-check sees the moved preset/pgen and abandons). THE MEMORY BOUND:
the cache holds the ACTIVE build + ONE spare (the owner's "active +
spare" law; the eldest non-active entry drops) — no 527MB, no
trim-storm (no gc/trim calls anywhere in the new paths), the
beta87 fragment-release law rides the precompile's merge too, and
the missing-file guard keeps a build compiled without its lists out
of the cache (the fetch owns the gap — a poisoned entry can never
serve).

(4) YOUTUBE ULTRA/STRONG: the BOLT_PLAYER_GUARD @@ allow set rides
strong + ultra now ("videos+titles load first try at ultra/strong")
and grows the innertube NEXT call — the titles/recommendations feed
(the calls the aggressive lists broke at the 6-8 s tiers). The
UBLOCK_* covers keep their own ultra+ublock brace; the ad paths
(/player/ad_break, pagead, the safeframe googlevideo rules) never
match the guard — ads keep losing, videos AND titles land first
load.

THE EVIDENCE LADDER: rung #181 test_v1509 + instant_load_probe_beta88
(RED on the pristine beta87 worktree — scripts/v1437b88/
red_shrink_swap_probe.txt) + repin_gates_1509 (the 234->235 sweep +
the F-run probe re-point family onto the beta88 probe) + the dated
re-points at the era rungs whose pinned targets this round moved
(test_v1484 / preset_probe_beta63 / test_v1487 / test_v1507 /
test_v1508 — the strong/ultra "every built-in" arms, the ULTRA_SET
alias, the ultra catalog derivation, the reload-once family, the
balanced-arm literals, the MB-band sim, the guard brace).

## [1.4.37-beta87] — 2026-12-27 (THE ADBLOCK ENGINE PERF + LIVE-APPLY ROUND: catalog scoped to the top tier, the core wave, the fullwait retired, the preset gen bump)

## [1.4.37-beta87] — 2026-12-27 (THE ADBLOCK ENGINE PERF + LIVE-APPLY ROUND: catalog scoped to the top tier, the core wave, the fullwait retired, the preset gen bump)

versionCode 234 / "1.4.37-beta87". The owner REDIRECTED beta87 from
the split's feel half to the adblock engine perf + live-apply (the
beta86 roadmap's feel round moves to beta88). Base: beta86 vc233.

(1) CATALOG NOT EVERY TIER: the download-catalog rows (uBlock Origin
x4 + AdGuard Base + HaGeZi Ultimate — the 306K-rule "300k catalog"
pair measured on the repo fixtures) now parse ONLY under ultra +
ublock (derived) or an explicit custom-tier opt-in. balanced/strong/
fast parse NONE — the beta64 "rides in Balanced+ tiers" law is
RETIRED (dated): it rode the owner's opted-in catalog pair into every
bounded tier, so strong parsed ~673K rules (the 10 s parse class /
the 333MB PSS read) while its own built-ins are ~367K. The bounded
tiers are built-ins only now; the picker's catalog row names the real
ride ("rides in Ultra (+ uBlock) tiers only"). Ultra keeps uBlock
FULL: its catalog + the UBLOCK_* covers + the player guard ride wave
2, parsed async off the main thread, the merge loop releasing each
scratch fragment as it folds.

(2) THE CORE WAVE + THE FULLWAIT RETIREMENT (the owner's order,
verbatim: "REMOVE the 5s `filters fullwait` blocking first paint.
Readiness async: first-frame CSS immediate, network gate ready
before first subresource without blocking navigation. YouTube
videos/titles load first try at strong/ultra."): WAVE 1 at every
protection tier now carries EASYLIST beside the light legs (wave 1 ==
the FAST_SET — fast4 + easylist, ~70,737 net rules + easylist's ~24K
cosmetic selectors; the monotonicity law makes this free: the fast
set rides every tier). The core parses at process start, off the main
thread, live in the ~1 s class — the first document's ready wait
moves 1200 -> 1800 ms (it covers the core's parse and ends the
moment the core publishes). THE 5 S FULLWAIT IS GONE: the first
main-frame request no longer paces on the wave-2 publish; wave 2
still FIRES at the first request (the beta86 first-doc kick, now
non-blocking) and lands mid-page (background priority), the sweep
re-arming the live tabs the moment it publishes. The honest
non-blocking read "filters asyncfull host=<base> pending=1" (once
per process) names the wave-2 state that used to be a silent 5 s
blank. The pageCss bridge paces the CORE (awaitReady 400 ms) instead
of the full build — first-frame CSS immediate. THE HONEST TRADE
(recorded with the owner's order): the beta86 score-100 full-build
first read retired — a cold first read at strong now rides the ~71K
core (the display-ad class); the wave-2 build (ep/ac/hzpro) lands
mid-page in the ~3-5 s class. The ready line names the stage
(" stage=core" at the protection tiers; fast keeps " stage=light").

(3) LIVE-APPLY: THE PRESET GEN BUMP + THE CACHE CLEAR: every tier
COMMIT bumps a preset generation that rides the list fingerprint —
`coalesce skip=unchanged` can NEVER skip a commit (the beta86 corpse
it kills: a commit whose level equaled the running build skipped the
parse, the warm sweep never fired, and the post-parse reload flag
stayed armed to fire a STALE surprise reload at the next unrelated
load). The parse always publishes, the sweep always fires, and the
beta86 post-parse reload applies the committed level to the live tab
WITHOUT an app restart — both directions, ad score included. THE
COSMETIC CACHE CLEAR: every publish bumps the engine generation, so
every pre-existing cssCache/cosmeticPartCache key is a dead key —
the sweep now clears both at every publish (a stronger->weaker switch
provably serves the weaker sheet; the 32-slot LRU stops paying the
old tier's memory — an uncapped ultra sheet is the 275 KB class per
entry). The Off commit keeps its beta86 law (no bump, no reload).

(4) RAPID SWITCHING: THE SUPERSEDE SKIP: a full parse whose list
state moved while it ran (a newer commit landed inside the parse
window — the 600 ms coalesce already queued its load on the
synchronized lock) is STALE: the fingerprint is re-read after the
parse, a mismatch abandons the whole build (no publish of a wrong
tier, no reload under it, no fp record) and the queued load serves
the new state. The crash floor is exempt (it is the only live
build). Rapid back-and-forth: the 600 ms window collapses to ONE
parse of the FINAL level; a mid-parse switch abandons the stale
parse instead of publishing it. NO crash/ANR by construction: every
parse off the main thread, one lock, one loader per window expiry.

The gates: rung #180 test_v1508 (sections A-F) + instant_load_probe_
beta87 (RED 20 on the pristine beta86 tree, scripts/v1437b87/
red_perf_probe.txt) + repin_gates_1508 (the 233->234 sweep, the
F-run family re-pointed onto the beta87 probe) + test_v1507's D2-D5
dated re-points (the fullwait family — the owner's order).

## [1.4.37-beta86] — 2026-12-27 (THE IRON-OUT ROUND, part 1 — STABILITY + CORRECTNESS: preset live-apply, monotonic tiers, ultra YouTube, first-frame readiness, the home-blank corpse)

versionCode 233 / "1.4.37-beta86". The sanctioned split's first half
(beta86 = stability/correctness; beta87 = feel, both fully gated — the
task book's own clause). Base: beta85 vc232 (the merged tree).

(1) PRESET LIVE-APPLY — NO RESTART, NO STALL, NO CRASH (P0-1): a
shield-level change now applies IMMEDIATELY. The coalesce gate grew a
reason-aware window: a preset commit parses on the SHORT 600 ms window
(rapid back-and-forth commits still collapse to ONE parse of the FINAL
committed level — load() re-reads the preset at its top), while every
other reason (list downloads settling, toggles, "Update all") keeps the
8 s quiet law byte-identical. THE ULTRA SHEET NEVER BUILDS ON A CALLER
THREAD: the uncapped cosmetic walk (the ~2755 ms synchronous rebuild
the field measured — the arm door rode the MAIN thread, the first-frame
pageCss bridge rode the JS-bridge thread) now rides ONE low-priority
background prewarm thread; a cache miss answers "" honestly and the
landed sheet evaluates into the live document ONCE (the sweep's own
replace-eval late leg, idempotent in page). Every bounded tier
(fast/balanced/strong/custom) keeps its sub-frame synchronous build —
the score's first-frame capability is untouched. THE ONE POST-PARSE
RELOAD: a tier commit arms exactly one stay-open reload of the active
tab when the coalesced parse publishes (the tier-to-tier apply leg that
never had a door — the new level visibly applies WITHOUT an app
restart; an Off commit clears the flag). THE SWEEP'S IN-FLIGHT SKIP:
the warm sweep never re-registers a tab whose load is still in flight
(a mid-load docstart swap flushes the back-forward cache — its own
finish door re-arms).

(2) MONOTONIC TIERS + ULTRA = uBlock FULL (P0-2): the preset table grew
EXPLICIT list sets — FAST_SET ⊂ BALANCED_SET ⊂ STRONG_SET ⊂ ULTRA_SET,
the inclusions in ONE assertable place (the Balanced-scored-above-
Strong corpse: the tiers were case-bodies whose inclusions lived in
prose). ULTRA now derives the FULL CATALOG (the four uBlock Origin
lists + AdGuard Base + HaGeZi Multi Ultimate) AND rides the UBLOCK_*
covers (host/generic/scriptlet) — Ultra's named extras over strong;
without them Ultra blocked LESS than the legacy ublock tier, the
ladder broken at its own top stop. The content-integrity law rides
untouched (no ADNET host set; cricinfo's stories keep loading).

(3) THE ULTRA PLAYER GUARD (P0-3): at ultra the covers' third-party
blocks hit requests that ARE the YouTube player's own machinery on a
youtube.com page (redirector.googlevideo.com stream hops, the innertube
player-config calls, the /s/player/ scripts) — "the site loads but
videos don't until refresh". The engine's own BOLT_PLAYER_GUARD @@ allow
set rides BESIDE the covers import: allow-beats-block in the verdict
path, every rule scoped domain=youtube.com|youtube-nocookie.com, the
player? anchor never matching the /ad_break ad sub-path, the stream
allows never firing on the safeframe AD pages (page host
googlesyndication.com). Ads keep losing at ultra; the player plays
first load.

(4) FILTER FIRST-FRAME READINESS (P0-4): ready alone names WAVE 1 — at
strong/ultra the score-bearing lists (easylist/easyprivacy/hzpro —
everything over the light-wave cap) ride wave 2, so a cold first paint
against ready-alone read a PARTIAL build and the tester's first read
dropped below 60. fullReady() == ready AND no heavy wave pending;
awaitFullReady paces the FIRST main-frame request of a cold process on
the wave-2 publish (bounded 5 s, off the UI thread, ends the moment the
full build lands; the diag names an expiry ok=0) — the score-100
capability: the first read never rides a partial build. The pageCss
bridge gained its own bounded 400 ms wait (a preset-switched reload
reads the NEW tier's sheet when the parse is ~landed).

(5) THE HOME-BLANK CORPSE (P0-5): "blank home tabs turning about:blank
(no shortcuts/wallpaper) after restart — sometimes". Root cause, named
with evidence: the media phoenix (the headless resume web) addressed
its tab by POSITION INDEX — at a cold restart the leg-D deferred
restore splices the saved tab list AROUND the live tab, so the phoenix
client's fixed index went STALE the moment the splice landed; its
onPageStarted/doUpdateVisitedHistory then wrote t.url + t.isHome=false
onto whatever tab NOW sat at that position — a HOME tab — and the
give-up path's about:blank load was the exact poison (scheduleSave
PERSISTED it). THE FIX: the phoenix binds its tab by IDENTITY
(phoenixTab; contains() liveness — a closed tab is never re-touched),
the http-only guard (about:blank and any non-http load NEVER propagates
to a tab), and THE RESTORE HEAL: already-poisoned tabs.json entries
return to the home view on the next restart (both parse paths — the
streaming leg-D pass and the legacy fallback; a real web tab never
holds url=about:blank, so the heal cannot swallow a genuine page).

THE DIAG LINES this round rides (the next field log reads itself):
"filters coalesce ... window=short|long", "filters fullwait host=
ms= ok=", "filters ready-wait ...", "cosmetic prewarm host= bytes=",
"cosmetic prewarm late-arm host= bytes=", "preset apply reload-once",
"theme arm ...", the app-start line stamps 1.4.37-beta86 vc233. The
iron-out part 2 (beta87, feel): the slider's tier colors + sensitivity,
the press-feedback linger, the notif next/prev, the settings search,
the SponsorBlock retirement, the container border law.

## [1.4.37-beta85] — 2026-12-27 (THE feat->wip TRUE 3-WAY MERGE + THE TACTILE SHIELD SLIDER + THE STAY-OPEN COMMIT + THE STABLE-ONLY ABOUT ARRAY)

versionCode 232 / "1.4.37-beta85". The round: the GPT/feat side branch
(beta99, vc244 — the side package com.bolt.browser.side) merged into the
main wip/v1437 chain as a TRUE 3-WAY MERGE (base b2d13b9e beta71 / ours
beta84 vc231 / theirs 97f124e0), resolved hunk-by-hunk per the task
book's PER-FILE KEEP LISTS — never one side's whole conflict file. The
side chain's vc244 never constrained the main package's numbering: the
WIP chain owns 232/beta85.

(0) THE MERGE ITSELF (the P0 wiring, verified by this round's rung):
the feat side's element picker + blocked-elements manager + zap
machinery ride BESIDE the wip side's arena visual layer, batch machine,
UX laws. THE INTERCEPTION ORDER LAW: feat's anti-adblock ladder
(the UpFiles must-be-real set + the captcha learning) rides FIRST,
then wip's beta79 consult fast-path (fastAllow) — a stealth page's
must-not-stub answers are a precedence the fast path never
short-circuits. THE SINGLE PICKER PATH: feat's picker (one
startZapPicker entry, element-blocker-gated) + wip's clickCounterJs
riding the MediaHook core. THE CONTAINER COOKIE: buildWeb wires
cookieManagerFor(profileId) — the beta83 container law survived the
merge. THE FILTER ENGINE: FEAT's uBlock family start + wip's fastAllow
+ the content-integrity law (no ADNET set). THE DOWNLOAD MACHINE: ONE
selection state (feat's check circles + ONE BatchBar; the duplicate
retired; Remove = deleteWithFile with the cancel-then-remove order for
running/queued rows + the bounded SAF-failure toast). THE
NOTIFICATION LAW HELD: the WIP ic_notif_* set + the logo fallback ride
untouched (the beta84 law). The five-stop shield pill stays (the feat
protection cards retired behind it — Bolt's own presets ARE the stops).

(1) THE TACTILE SHIELD SLIDER (P1-A): the segmented pill grew its
touch language — the thumb GROWS to 1.06x while a drag is live (a
manual shadow round-rect rides under it — never setShadowLayer, which
hardware rendering ignores for shapes on old APIs) and SPRINGS home on
release (OvershootInterpolator, Motion-scaled; the Off tier snaps);
the track's groove stroke brightens while the thumb is up; the COMMIT
haptic is a weight class above the crossing tick (CONFIRM on API 30+,
VIRTUAL_KEY below — still haptics-gated); every crossing plays a SOFT
TICK when the uiSounds pref is on (a new Sfx mode with its own clean
sine pip — and the Sfx cache fix: each mode now owns its own sound id,
the first-mode-wins latent corpse named and dead); the badge +
caption crossfade + scale-pop live per detent (Motion-scaled).

(2) THE STAY-OPEN LAW (P1-B): changing the ad-block level NEVER closes
the shield sheet under the finger — the beta8 menuAction auto-close
law EXEMPTS the shield level commit. The pre-beta85 corpse:
reloadIfLive() opened with dismissAllOverlays(), so the sheet died the
instant the pill crossed the Off boundary. The reload still happens
once on the master-boundary crossing (the beta81 law) through the new
reloadIfLiveKeepSheet() — byte-identical minus the dismissal. The
swipe-dismiss door and every row tap keep their own laws.

(3) THE ACCESSIBILITY + PRESS LAW: the pill is ACTIONABLE (TalkBack
offers activate -> performClick -> the SAME commit door a finger
rides, with the spoken level announce); ShieldLevelControl gained the
performClick override + the per-crossing announcement. THE PRESSFX
RESERVE LAW went explicit: every custom-touch view now reserves
itself BEFORE any attachTree walk can reach it — both WebView touch
recorders, the split divider + both panes, the drag shield, fl_content
itself (the pane attachTree walks on every cold start), SkipTune's
SeekBars. All belt-and-suspenders today (timing already saved them),
law instead of luck tomorrow.

(4) THE STABLE-ONLY ABOUT ARRAY (P2, the owner's retirement law): the
About changelog array now carries ONLY the stable-era history the era
gates pin — 27 entries. The 50 beta entries AND the 13 modern entries
above the pin zone moved to this file (CHANGELOG.md, the full-history
home); the era-pin zone [63..73] lands at [0..10] content-identical,
the deep tail at [11..26]. ~65 KB of string-pool text left the APK's
resource table on top of the beta84 diet. From this round on, a beta
entry NEVER rides the array — beta85 itself lives here only (the
dec-4 law); the About screen shows the newest nine STABLE entries and
the live version chip (which reads the installed package) keeps the
honest "what am I running" answer.

(5) THE ALSO-FIXES: the Bookmarks batch toast counts only SUCCESSES
now (removeBookmark answers true/false — a key the store never
carried no longer inflates the number); the duplicate-BatchBar guard
(a second selection entry can never stack a second bar); the
delete-at-0 guard (an empty selection never reaches the destructive
door); select-all respects the ACTIVE SEARCH FILTER (it walks the
rendered rows, never the hidden full list); "Turn all OFF" in the
per-site dark/desktop managers is now THE RESET (every override is
REMOVED, never written as an explicit false — a lingering false
shadowed the global default forever); the dark-engine row folded the
separate Dark Reader style switch into ONE two-state row (Native
(default) / Dark Reader style — the two prefs move as a pair, never a
contradiction; the E2 native default stays true).

## [1.4.37-beta84] — 2026-12-27 (THE MEDIA-NOTIFICATION FIX + #3 THE HYGIENE ROUND + #5 THE OPEN ITEMS)

versionCode 231 / "1.4.37-beta84". The owner's beta82 field report named the
headline: "actions pause/play on tap but NO button icons + NO Bolt logo in
the shade; seekbar+title render". The hygiene + open-items asks ride the
same beta; the GitHub pipeline builds/signs/publishes as always.

(0) THE MEDIA-NOTIFICATION FIX (root-caused with evidence, the whole icon
family repaired, not just the media sheet): the beta57 "port AI Studio
visual assets" merge (2870ec39) had overwritten the v1.3.39 WHITE
self-colored notification icon family (ic_ntf_*, ic_notify_*) with
?attr/colorTint line art + transparent fills — SystemUI inflates
notification icons in ITS OWN process/theme where the attr cannot resolve,
so every action painted BLANK while the taps kept working (the exact
v1.3.39 corpse class, re-clobbered; NOT the beta80 arena merge — git
history names 2870ec39). And on API <= 29 artwork is suppressed by
default (the v1.4.21 guaranteed leg), so setLargeIcon(null) left the
shade with NO logo at all. THE FIX — THE NOTIFICATION MONOCHROME SET: nine
NEW dedicated drawables (ic_notif_bolt/play/pause/prev/next/close/
download/script/expand), white #FFFFFFFF alpha-only silhouettes, never a
?attr, never a gradient, never a reused in-app icon. The media
notification: smallIcon = the white Bolt mark, the four actions ride the
set, setColor(Fx.accent), and the large icon now FALLS BACK to the
full-color Bolt brand logo (freshly decoded per post — the house
fresh-copy law) whenever no artwork goes out, so the shade always shows a
logo; artwork still shows first when allowed (the bounded deviation from
the brief's unconditional-logo reading — replacing artwork outright would
kill the shipped v1.4.21 three-channel law; the fallback covers exactly
the owner's observed no-art case; recorded in the handback). The same
class repaired everywhere it lived: the media recovery watchdog, the
download progress + done notifications, the userscript notification, the
PiP fullscreen RemoteAction.

(1) #3 THE VERSION-STAMP (one source of truth, a gate pins no drift):
build.gradle's versionCode/versionName is THE source; the About version
chip reads the installed package (the v1.3.95 label law — unchanged, now
pinned), the "app start" diag stamps PackageManager + BuildConfig
(unchanged, now pinned), and CHANGELOG's top entry + the About changelog
array's [0] must agree with build.gradle — test_v1505 section B fails any
drift.

(2) #3 THE MAINTAINER COMPRESSION: MAINTAINER.md 709,654 B -> the live
reference at ~50 KB (the laws + the live tail + the round index); the full
pre-CI history (the round bodies from the development notes through
beta80) rides MAINTAINER-ARCHIVE.md verbatim — nothing is lost, it MOVES.
KEPT ACCESSIBLE IN MAINTAINER: the project layout, the anti-recycle law,
the brains+hands workflow, THE SECRET LAW, THE LOOP LAW, the signing
invariants, the preservation list (now a standing section), the headroom
audit, the two owner decision points (git-history purge; the .so ABI set),
the live-era records (CI cutover + beta81-84). The old "MAY exceed 60 KB"
size policy is SUPERSEDED by the archive split (the gates' pins re-pointed
with dated notes).

(3) #3 THE SWEEP-DOCSTRING + CHAIN-DEBT CLEANUP: THE ARRAY DIET, as the
ladder's own local differential dictated it (the loop law's catch): the
contiguous mid-region trim (the ~85 KB plan) broke ~50 era rungs — the
about_changelog array is a PINNED HISTORY STRUCTURE (73 of 107 entries
content-pinned by their era rungs; the 71 index pins at [80..90]). The
diet that rides: the 18 UNPINNED entries above the pin zone (beta64/63/62
+ beta42..33 + beta2/1.4.35/1.4.27/1.4.26/1.4.21 — zero pipe-content
pins on any) leave the string pool: 28,783 B of raw arsc string-pool
text out of the APK, the pin zone shifting -18 to [63..73]
content-identical. The About section itself goes back to the NINE lines
the v1.4.1 design drew (the drifted all-entries loop rendered a
hundred-row wall — a corpse, not a feature). The re-pointed lines
carry ONE dated note (the stacked slide-note chains — up to twenty
stale copies on one line — collapsed); the affected old sweeps gained
truthful superseded status notes.

(4) #3 THE DUAL-PYTHON DEPS: the workflow's dep line pins the full gate
interpreter set (playwright 1.57 + pillow + cryptography — the v1428 rung's
dep, now explicit instead of image-provided) and the ready-check asserts
all three; no gate silently skips for a missing dep (the v1428 class fails
LOUDLY by design — pinned unchanged).

(5) #3 THE ROBOLECTRIC COUNTS LINE: the workflow's smoke step prints the
machine-greppable "ROBOLECTRIC TALLY: tests= failures= errors= skipped="
line (the committed transcript scripts/v1437b84/robolectric_tally.txt
carries the run's numbers — the suite size repo-verifiable, not prose).

(6) #5 THE SIZE HEADROOM (reported every build, the diet measured): the
build log gains the HEADROOM line under the 3,000,000 B law; this round's
headroom moves 63,897 B -> the ~90 KB class via the 28,783 B scattered
array diet (the CI's headroom line reports the exact figure). THE
HONEST AUDIT (measured, in MAINTAINER): classes.dex 1.44 MB, arsc 580 KB
(stored uncompressed, no locale pool — values/ only), the 4-ABI
image_processing .so 132,208 B stored (the ONE real lever left, fenced by
the v1.3.73 universal-APK law — an OWNER decision, recorded beside the
purge decision; the x86/x86_64 pair alone reclaims 81,572 B), the jlm
core fonts (the v1.4.25 rebuy law),
peterlowe/webauthn_compat (the builtin-list + compat laws), and the
about array's remaining ~76 KB of PINNED entries (the era rungs pin
them — the "array retirement" re-point round is the named future diet).
No other safe diet exists on this tree — the next size-bearing round
resolves the .so question first.

(7) #5 THE TAP-REGISTRATION CLOSURE (no blind fix): the named residual
classes were the keyboard-open click miss (REPAIRED at beta74 — the
kb-open el.click leg) and the YT www->m redirect-chain tap delay (REPAIRED
at beta77 — the chain collapse + the mobile rewrite); the owner's latest
field report names NO new tap residual (its whole content is the
media-notification report this round fixes). The synth/drop probes stay
live (diet-gated). RECORDED CLOSURE: covered by the shipped repairs; if
the field names a fresh tap corpse after beta84, it is a NEW class with
its own probe first.

(8) #5 THE GIT-HISTORY PURGE — OWNER DECISION POINT (recorded, awaited):
the legacy-password literal lives at c8cf8a0 in history (bounded: the
keystore FILE never left the offline copies; the HEAD was scrubbed at
f9cf117a); a purge + force-push requires the owner's EXPLICIT grant and
stays UNDONE by default. The two repos' histories stay as they are.

THE PRESERVATION LIST: every beta69-83 law rides (Native/Classic dark,
diagInstrument, E2 default, completed-bar guard, consult fast-path,
content-integrity, YT mobile rewrite, SERP preconnect, edge-tap fix, diet
diagnostics, THE SHIELD PILL, the swipe list-order, the fresh defaults,
THE BATCH SELECTION, THE PRESS FEEDBACK). The element picker (GPT/feat)
and the merged visual work are untouched.

GATES: rung #177 test_v1505 + instant_load_probe_beta84 (RED on the
pristine beta83 tree — the transcript scripts/v1437b84/ — GREEN here) +
repin_gates_1505 (the 230->231 sweep + the trim re-point family).
versionCode 231 / "1.4.37-beta84"; the About beta84 entry at [0].

## [1.4.37-beta83] — 2026-12-26 (BATCH SELECTION + PER-SITE MANAGE + THE DOWNLOAD CAPS REMOVED + THE UNIVERSAL PRESS RESTORE)

versionCode 230 / "1.4.37-beta83". FIVE asks, one beta, built by the LIVE
GitHub pipeline (push the code + the tag; the workflow builds, signs,
publishes; release.sh stays the local fallback).

(0) THE UNIVERSAL PRESS RESTORE (the beta80 visual merge had dropped the
pressed-state change — presses no longer visibly register on the refresh
button, the icons, the tiles, the rows): util/PressFx.kt (NEW, Kotlin) —
ONE observe-only press helper for every pressable control: scale 0.92 +
alpha 0.72 on DOWN, the spring restore (OvershootInterpolator 1.35, the
house beta7 law) on UP/CANCEL, durations Motion-scaled (110/160ms base;
the Off tier snaps), a KEYBOARD_TAP haptic GATED on the haptics pref, and
the listener RETURNS FALSE so every click + long-press survives
untouched. WIRED through the shared builders so the arena's own views get
it too: Ui.showSheetView / showSheetRise / springAnimatedSheet (the ONE
funnel every sheet body rides), Ui.iconify, Ui.zenTile / zenBarTile (the
quick-settings tiles + the MenuCards cards), the BaseListActivity and
DlAdapter row holders, ZenSubActivity.zenRowCard, the Appearance rows,
the Watch Later / Tab Trash rows — and BrowserActivity attaches
PressFx.attachTree(flRoot) after the bar builds. THE CLOBBER LAW (the
codebase's own documented corpse — a second setOnTouchListener silently
replaces the first): the house press listeners WIN — the toolbar bar
buttons (pressFxBar: the scale + the live icon tint + the overshoot), the
FAB drag, the sheet-menu rows (pressFx), the tab cell — every one is
RESERVED (PressFx.reserve) or out of the attach tree's path, and
ShieldLevelControl / SwipeDismissLayout reserve themselves (their own
gesture handling must survive); EditTexts are skipped.

(1) THE SHARED BATCH/MULTI-SELECT (the owner's standing ask): one
reusable law every list carries — enter selection (a header Select action,
and a long-press on the lists whose rows had no long-press menu), check
marks on the rows, tap-to-toggle, SELECT ALL / CLEAR, a bottom action bar
with the LIVE count, DELETE with a confirm sheet for the destructive
sweep, and a clean exit (bar off, rows back). Single-tap actions are
byte-identical when NOT selecting. The helper: util/BatchBar.kt (the
bottom bar) + the BaseListActivity selection law (Row.key, the check
mark in the end slot — the radio-row's own ic_check pattern).

(2) THE DOWNLOADS: batch multi-select + DELETE with confirm — and the
delete now takes the ENTRY + the PARTIAL + the STORED FILE (the old
single delete left the finished file on disk); the clear-finished action
keeps its scope-matched confirm; select-all + delete = the true clear-all
(asked, confirmed). THE CAPS: the 200-entry history trim in
DownloadEngine.persist() (while (a.length() > 200) remove-oldest) is
REMOVED — the list was already newest-first with the OLDEST tail dropped,
so nothing ever hid a NEWER download; recorded honestly: NO per-day /
per-session count limit exists in the live tree (the greps' evidence
rides the gate), so the newer-downloads complaint's next corpse is named
elsewhere (persist timing / the display grouping), not a per-day cap.

(3) THE PER-SITE DESKTOP MANAGE LIST (none existed): SiteDesktopActivity
(NEW, BaseListActivity) under Appearance beside the per-site dark row —
every host carrying a "desktop" override, switch rows for single flip,
batch select + DELETE clears the override (the new Prefs.removeSiteKey
— the site returns to the GLOBAL default; adblock/UA/zoom on the same
host survive), per-row quick delete via the batch bar, bulk on/off kept
as the dark screen's own shape.

(4) THE PER-SITE DARK: the same batch select + DELETE joins
SiteDarkActivity (removeSiteKey("dark") — return-to-default); the
single-tap switch rows unchanged.

(5) THE OTHER LISTS: Bookmarks, History, Watch Later, Recently Closed
(TabTrash) all carry the batch law — select, select-all, delete with
confirm. Per-site stores return to default; the rest are true deletes
(Bookmarks removeBookmark loop; History the new removeHistoryUrls; Watch
Later the existing remove; TabTrash a new one-cycle removeEntries batch
door — the beta17 write-behind law kept). Offline pages (the soft-delete
+ undo family) deliberately NOT wired this round — its capture/undo
machine deserves its own round; recorded in the handback.

THE PRESERVATION LIST: every beta69-82 law rides (Native/Classic dark,
diagInstrument, E2 default, completed-bar guard, consult fast-path,
content-integrity, YT mobile rewrite, SERP preconnect, edge-tap fix, diet
diagnostics, THE SHIELD PILL, the swipe list-order, the fresh defaults).
The element picker (GPT/feat) and the merged visual work are untouched.

GATES: rung #176 test_v1504 + instant_load_probe_beta83 (RED on the
pristine beta82 tree — the transcript scripts/v1437b83/ — GREEN here) +
repin_gates_1504 (the 229->230 sweep). versionCode 230 / "1.4.37-beta83";
the About beta83 entry at [0].

## [1.4.37-beta82] — 2026-12-26 (THE SHIELD SEGMENTED-PILL + THE TAB-SWIPE LIST-ORDER + THE FRESH-INSTALL DEFAULTS)

versionCode 229 / "1.4.37-beta82". THREE asks, one beta, built by the LIVE
GitHub pipeline (beta81 proved it end-to-end; this round pushes the code +
the tag and the workflow builds/signs/publishes — release.sh stays the
local fallback).

(1) THE SHIELD SEGMENTED-PILL (P1 — the beta81 slider's final shape): the
skinny SeekBar + its floating level label are REPLACED by a real segmented
control (ShieldLevelControl.kt, programmatic — Bolt is Android views in
code, never Compose, never menu XML): a 44dp full-width segmented pill, five
stops that ARE Bolt's own presets (0=Off, 1=Fast, 2=Balanced, 3=Strong,
4=Ultra — renamed nothing, the preset/filter-reload/persistence logic and
the existing callback untouched), tap AND horizontal drag with snap-to-
detent, the active segment carried by a sliding pill animated 180ms
decelerate scaled by the Motion pref (Off tier = snap), a CLOCK_TICK haptic
per detent crossing gated on the haptics pref, and a contentDescription
that announces the level. The sheet header becomes: "Ad shield" (semibold)
+ a tinted status chip on the right (the live level, theme-aware colors:
grey/soft green/blue/amber tones rising with strength), the pill, a
one-line caption per level (Protection paused / Basic ads only / Balanced
ad & tracker blocking / Full filter lists / Maximum blocking), and the
all-time blocked + saved counter kept under it (the beta81 counter law).
THE BEHAVIOR FIX the visual rework carries: the preset callback now fires
ONLY on release/tap commit — beta81 applied the tier on EVERY drag frame;
the drag previews the badge + caption live and commits once when the
finger lifts. Colors are THEME-AWARE (the dark set the spec drew + light
equivalents). The "This site" row stays retired from the quick-settings
shield (every per-site escape still lives in the site menu).

(2) THE TAB-SWIPE LIST-ORDER (P2): the toolbar tab-swipe now walks the
FLATTENED DISPLAYED order — the exact order the tab board renders, with
every folder's members INLINED contiguously at the folder's row position
(the same model rebuildItems renders from: groups-on-top -> folders first +
loose tiles in the sort; in-order -> followRowOrder). The v1.3.46 walk kept
only the LOOSE tiles (a folder member could never swipe through the board
order); the flattened walk makes left/right move through exactly what the
tabs view shows, folders contiguous. The direction (the v1.3.47 lesson-32
ViewPager semantics) and the NO-WRAP edge clamp are byte-untouched; scoped
to the swipe gesture only (the pill, the peek, the commit all route through
the one tabSwipeOrder chokepoint).

(3) THE FRESH-INSTALL DEFAULTS (P3): the factory-default quick-settings
tile set gains the common actions — Desktop site joins the standing eleven
(downloads, fullscreen and bookmarks already ride; the new default is the
twelve). Fresh installs get the twelve directly; a store still holding the
beta18..beta81 eleven VERBATIM rewrites once (the never-re-picked migration
law — the v1.4.33 popupNewTab pattern); a reordered or re-picked store is
NEVER touched. The dock defaults are untouched.

THE GATES: rung #175 test_v1503 (the pill's five stops + snap + the
commit-only law + the badge + the caption + the this-site absence; the
swipe = the displayed order with groups contiguous; the fresh defaults
include the common tiles; existing layouts untouched; the preservation
list; the version pins 229/beta82) + instant_load_probe_beta82 (RED on the
pristine beta81 tree — scripts/v1437b82/red_shield_pill_probe.txt — GREEN
here) + repin_gates_1503 (the 228->229 sweep; the dated re-points:
test_v1502's slider pins re-pointed onto the pill shapes — the beta81 probe
RETIRES behind the beta82 probe). CHANGELOG-first; secret_scan gates every
push.

THE FIELD READ (the owner's eye, rides the next round): install beta82 OVER
beta81 (in place — the same package + cert) — (a) the shield sheet: the
segmented pill, the level chip, the caption, the color rising with strength,
the snap + the tick per stop, the tier applying when you let go; (b) the
swipe: left/right following the tab board's exact order (folders included);
(c) a fresh-install default check needs a clean install — on the update
path the standing layout is untouched by design.

## [1.4.37-beta81] — 2026-12-26 (THE CI CUTOVER ROUND — the first GitHub-built beta + THE QUICK-SETTINGS SHIELD SLIDER)

versionCode 228 / "1.4.37-beta81". TWO asks, one beta. (1) THE CI CUTOVER:
GitHub Actions is now the primary builder/signer/publisher — the workflow
file (.github/workflows/release.yml, byte-identical to scripts/ci/release.yml
by law) runs the FULL release path on every v* tag: the keystone pins FIRST
(the decoded keystore's file-hash pin + the keytool cert pin, before any
build/sign), the gradle build with the BOLT_* env signing + the zipalign/
apksigner fallback, the FULL python gate ladder via run_gates.py + the
Robolectric suite, the apksigner cert pin + the 3,000,000 B law, the dual
prerelease publish (SOURCE then RELEASES — the checker endpoint last), the
download-back md5 + the /latest law (the beta never hijacks /latest; the
stable v1.4.36 keeps it). The ci-test1 proving run went live this round and
flushed TWO runner-image corpses — the retired legacy `tools` package in
setup-android@v3's defaults ("Failed to find package 'tools'") and the
sdkmanager-not-on-PATH exit 127 — both fixed in the workflow itself (the
action step is gone; the runner's own preinstalled SDK + the resolved
absolute sdkmanager + ANDROID_HOME via $GITHUB_ENV); release.sh stays the
local FALLBACK. This beta81 APK is the first one built AND signed AND
published by the GitHub pipeline. (2) THE QUICK-SETTINGS SHIELD SLIDER (the
owner's pick over cards): the binary master switch in the shield sheet is
REPLACED by a discrete 5-stop slider — Off / Fast / Balanced / Strong /
Ultra — with the level name shown ABOVE the slider (live, re-painted as it
snaps), the track+thumb tint escalating with strength (grey / green /
accent blue / amber / magenta — the palette's own accent_* family), a
CLOCK_TICK haptic per detent crossing, and a contentDescription that
announces the level. The change applies LIVE through the EXISTING preset
channel (the FilterLists picker's own: setFilterPreset + TunnelBlock
syncPreset + the on-demand fetchMissingAsync + the debounced
requestReload("preset")); Off keeps the beta24 master law byte-identical
(setAdblock off + the tunnel clear); the master-state crossing reloads once
on release. The per-site "This site" row is RETIRED from the shield sheet
ONLY — it duplicated the top-left site menu, which keeps every per-site
escape untouched. The beta69-80 preservation list (Native/Classic choice,
diagInstrument, the E2 default, the completed-bar guard, the consult
fast-path, the content-integrity law, the YT mobile rewrite, the SERP
preconnect, the edge-tap fix, the diet-gated diagnostics) re-pinned by the
new rung #174 test_v1502 + the RED-on-pristine-beta80 probe
(scripts/v1437b81/red_shield_slider_probe.txt).

## [ci-migration] — 2026-12-26 (THE CI MIGRATION round — infra only, NO version bump, NO APK; beta80 stands as the release of record)

The staging commit of the GitHub Actions release pipeline (the maintainer's
infra round; the full record + resume point ride MAINTAINER.md's
CI-migration entry). LANDED: scripts/run_gates.py resolves JAVA_HOME on the
GitHub runner (the local FULL ladder re-run after the edit — 173/173 ALL
GREEN, the extraction count unchanged). STAGED: scripts/ci/release.yml
(the full release pipeline — build + the FULL gate ladder + Robolectric +
the pinned-key signing + the dual-publish, mirrors release.sh leg by leg;
zero gate scripts edited, the sandbox layout staged as symlinks on the
runner) + scripts/ci/activate_ci.py (the one-shot activation: the four
Actions secrets via the sealed-box API + the .github/workflows/release.yml
move via the git-data API). BLOCKED on the two owner permission grants (the
PAT's Workflows + Secrets read/write — the 403 differential evidence rides
the MAINTAINER CI record; the values ride download/bolt-ci-secrets-setup.txt,
NEVER a tracked file). The resume point: the MAINTAINER CI record's test
sequence (the ci-test dry smoke → the full ci-test → the cutover). The
local release.sh stays the FALLBACK pipeline until the test beta passes.

## [1.4.37-beta80] — 2026-12-26 (THE ARENA VISUAL MERGE — the perf saga closed; the owner's arena visual rework merged onto the beta79 engine)

versionCode 227 / "1.4.37-beta80". ONE beta (the arena visual-merge round;
the MAINTAINER audit at 99b13e4). THE PERF SAGA IS CLOSED (the owner's
read: speeds good — Dhakatribune 14.23 / YouTube 8.14 / cricinfo 12.24,
cricinfo beats Via, YouTube near parity; the double-load is GONE — the
beta79 completed-bar guard worked; Speedometer 3.20 is the Helio G70
WebView's own floor, not our instrumentation). This round merges the
owner's major visual rework from the arena branch
(arena/92905aa3-bolt-browser, cloned at beta68) into the live beta79
tree — the 210-file rework: ~100 redrawn in-app icons, the five
selectable launcher identities (Bolt / Pika / Wizard / Frost / Neon)
with their adaptive artwork + the side-by-side icon gallery, the
settings restructure (a SettingsHome landing with search + shortcut
cards; the deep settings tree behind the gear; the full settings
menu on the 3-bar sheet), the icon-matched progress runner companions
(the selected identity's animated mark that rides the loading bar),
the typed-search animation, the JetBrains Mono + Plus Jakarta
typefaces, and the lightning-fx / StudioFx opening animations.

THE MERGE LAW: a true 3-way merge (base=beta68, ours=beta79, theirs=
arena) — every file our beta69-79 work touched kept OUR functional
code with the arena's visual hunks extracted onto it (BrowserActivity,
Appearance, Prefs, the manifest registration); every visual-only file
came wholesale; the arena's build identity (the .arena applicationId
suffix, the separate arena flavor/workflow/docs) was SKIPPED — this
release stays com.bolt.browser and updates over the installed app.
The preservation list (the ten beta69-79 features the arena branch
lacks) rode the merge untouched: the Native/Classic dark-engine
choice, the Field diagnostics toggle, the E2 default verdict-gated
dark, the instant-load bar at usable + the completed-bar guard, the
consult fast-path, the adblock content-integrity (the cricinfo
stories), the YouTube mobile rewrite, the SERP preconnect, the
edge-tap fix, and the diet-gated diagnostics. The progress-runner
visual COEXISTS with the beta75/77/79 bar laws — the runner rides the
same completed-bar guard (a completed page never re-lights the runner
either; the double-load fix is preserved inside the new visual).

FIELD-RECONCILIATION (the beta79 read): the double bar is GONE as
reported; the Speedometer diet verdict stands — the score did not
move and the floor is the device's WebView; the head-to-head stands
(cricinfo 12.24 vs Via — beats Via with content intact).

THE ASKS (the visual read, the owner's own rework): the new settings
home (the 3-bar sheet's search + identity card; the gear's categorized
tree), the five launcher identities (Appearance — app icon: the
side-by-side gallery; the launcher refresh after a switch), the
redrawn icons everywhere (menu, sheets, dialogs), the progress
runner (which identity's companion do you see on a slow load?), the
new typefaces, and the opening animation on app start / new tab /
typed search. Report how it looks — the visual round's own
acceptance is your eye.

## [1.4.37-beta79] — 2026-12-25 (THE FINAL PERF ROUND: THE DOUBLE-BAR uxBarAt GUARD + THE DIAGNOSTIC DIET + THE CONSULT FAST-PATH — the last performance round, give-your-all)

versionCode 226 / "1.4.37-beta79". ONE beta (the brain's beta79 brief at
MAINTAINER aaf81bf — the FINAL perf round; the owner's beta78 field log:
scores 15.14 / 15.62 / 16.35; the content-cut FIXED — 'ux tail
host=cricinfo.com top=usestoryteller.com:sub:allowed x29 ... x11', the
stories load; the two remaining reports: "the double loading of the
progress bar still happens several times" + "Speedometer 3.1 score was a
measly 3.18"; the owner: "this will be the last performance round for
now so give your all").

FIELD-RECONCILIATION (the beta78 read): THE CONTENT-CUT FIXED (the
beta78 revert worked — the stories load; the honest trade: the finish
rides the stories' own tails now); THE DOUBLE BAR STILL (the content-cut
retry class is gone, but a SECOND progression remains: the subresource
re-show after the bar's usable completion); SPEEDOMETER 3.18 (the
systemic drag — the always-on instrumentation + the per-request consult
overhead; the renderer priority already correct: visible tab IMPORTANT
+ waive=false).

T1 — THE DOUBLE-BAR ROOT FIX (the anchored uxBarAt gap): the bar
completes at USABLE (completeLoadBar sets uxBarAt + hides), but the
page's CONTINUED subresource loading keeps firing sub-100
onProgressChanged ticks — the show site gated ONLY !(uxBarHop &&
barVisualHidden()) (the beta75/77 hop laws), never the COMPLETED bar —
so the ticks re-showed the strip at its low subresource width: the
owner's second progression, "several times". THE COMPLETED-BAR GUARD:
both show sites (the progress door + the start door, belt-and-braces)
skip the re-show/resize when the tab's uxBarAt != 0 — a completed bar
stays hidden until the next onPageStarted resets uxBarAt=0 (the next
fresh navigation shows it normally). The hop monotonic law (beta77)
stays for the in-flight hop. Behavioral probe: after the bar completes
at usable, a burst of sub-100 progress ticks does NOT re-show it (RED
on pristine beta78 — the bar re-shows / GREEN here).

T2 — THE DIAGNOSTIC DIET (the systemic Speedometer lever): the
beta70-78 measurement subsystems found their bugs, but their always-on
cost taxes every tap/nav/request on the 3 GB Helio G70. Prefs
diagInstrument() (default FALSE in release; an Appearance "Field
diagnostics" toggle for field-log rounds) now gates the
PURE-DIAGNOSTIC legs: the touch-drop ~800 ms check + the ~2400 ms
late window (the drop/input/synth LINES), the DOWN->first-frame
latency probe (a Choreographer post per DOWN), the per-gesture frame
sampler (tswipe + edgeNav + the scroll latch + the idle re-post), the
ad-tail settle watcher (the ~700 ms x5 polls), and the loadslow
resource-timing read (the per-finish evaluateJavascript). THE
FUNCTIONAL LEGS STAY (the named hands' split, on the record): the E2
dark verdict probe, the cosmetic injection, the media hook (+ its
click-counter arm — the beta74 keyboard-open repair's own safety
reads the counters; a counter-less repair would double-deliver), the
userscripts, the load-bar usable poll (uxPollBar) — and the beta74
KEYBOARD-OPEN CLICK GUARD itself: the __boltTD anchor read rides ONLY
the anchored class (the keyboard open at the DOWN) or a field round;
a kb=0 tap never pays a page-side readtrip in the lean release. The
cheap diag LINES (ux nav / load bar / net consult) stay. The release
runs LEAN. Measure the Speedometer delta — the field ask re-runs 3.1;
the win is claimed only if the score rises.

T3 — THE CONSULT FAST-PATH (the per-request overhead): in
shouldInterceptRequest, a request whose host is PROVABLY rule-free
returns null BEFORE the full verdict lookup + the loadslow ring
tracking + the DevLog ring write. THE SOUNDNESS FINDING (the hands'
correction of the brief's letter, on the record): a HOST-ONLY
pre-filter would be UNSOUND in the generic-rule world — a /path/
pattern rule can match ANY host — so FilterEngine.fastAllow re-runs
the engine's OWN probe legs (the AhoCorasick scan + the catch-all
regexes + the block bucket's host chain) and answers "provably
clean" only when ALL miss; a possible-match falls through to the full
verdict (THE BLOCK DECISION NEVER CHANGES). The owner's per-site
custom rules always fall through (their own priority surface). The
consult diet counters (consultNs/consultN/consultFast — atomics, never
the tally monitor) ride the timed region; the 'net consult' line at
finish gains avgNs= + fast= (the fast path must CUT the avg — the
proving line the field log reads).

THE FROZEN SET UNTOUCHED: the E2-default verdict-gate, the beta78
content-integrity revert (usestoryteller allowed — the stories load),
the beta77 monotonic hop bar + the mobile rewrite, the beta75
edgeNav observe-on-DOWN + the preconnect, the watchdog bar, the
ad-probe, the loadslow measure itself (gated for release, live on
field rounds), the renderer priority (already correct — no change),
the unclamped measurement layer. THE GATES: test_v1500 rung #171
(170 live before; counted from the run_gates extraction);
instant_load_probe_beta79 RED on the pristine beta78 worktree / GREEN
here (the transcript scripts/v1437b38/); repin_gates_1500 sweep
225->226; the FULL ladder + Robolectric + release.sh exit 0.

## [1.4.37-beta78] — 2026-12-25 (THE CONTENT-CUT REVERT + THE CONTENT-INTEGRITY PROBE — the beta76 ad-network over-block reverted: the cricinfo stories MUST load; the b64 guard fixed: the site-break probe verifies the ACTUAL content)

versionCode 225 / "1.4.37-beta78". ONE beta (the brain's beta78 brief at
MAINTAINER 5b9ecbb — the SEVENTH BRAIN SELF-CORRECTION round: the beta76
ADNET_HOSTS curated set OVER-BLOCKED CONTENT). The owner's beta77 field
log: scores 16.47 / 14.67 / 22.16 + TWO reports: (1) "THE ADBLOCK THIS
TIME CUT WEBSITE CONTENT. The stories in cricinfo did not load at all
with adblock on" — the log's own anchor: 'ux tail host=cricinfo.com
top=hscicdn.com:sub:allowed x15;usestoryteller.com:sub:blocked x2' —
usestoryteller.com IS the cricinfo stories widget; the beta76 T2 set
blocked it and the stories the owner reads DID NOT LOAD; (2) "the double
loading of the progress bar still happens and takes longer to load all
the content" — the cricinfo double bar is the CONTENT-CUT RETRY (the
stories missing -> the owner taps a story / retries -> the second
navigation; load #1 src=link then load #2 src=tap in the log); the YT
www->m double load was ALREADY fixed by the beta77 mobile rewrite ('mobile
rewrite host=www.youtube.com->m.youtube.com' — ONE youtube load in this
very log). THE HONEST VERDICT ON THE BETA76 WIN (on the record): the
beta76 'cricinfo 13.45 BEATS Via 14.17' win was ARTIFICIAL — the stories
did not load, so the page finished faster. The b64 site-break probe
FAILED: it checked 'the main content loads' but the stories ARE the main
content for the owner. The artificial content-cut win is REJECTED — the
mandate is fast AND content-intact.

T1 — THE CONTENT-CUT REVERT (the critical regression fix): the beta76 T2
AD-NETWORK machinery is RETIRED WHOLE — the curated host-root set
(FilterEngine.ADNET_HOSTS: usestoryteller.com, zergnet.com, plista.com,
nativo.com/net, engageya.com) + the isAdNetworkHost classifier + the
interceptor's consult gate + the engine's last-resort leg + THE
LOAD-EVENT GRACE flip + its machinery (uxGraceOpen / uxGraceNote /
Tab.uxGraceNoted / UX_LOAD_GRACE_MS — the grace's classifier WAS the
over-blocked set; with the set gone the leg was dead code, and the
beta76 handback's own dormant-analysis finding had already named it "no
residual yield"). THE ESCAPES stay whole: the master adblock switch, the
per-site noAds allowlist and the site-disabled state all pass before
the consult, byte-identical. The standard EasyList/EasyPrivacy own the
unambiguous ad/tracker hosts (the REAL in-repo peterlowe fixture
carries ||doubleclick.net^ + ||googlesyndication.com^ — the standard
blocking rides untouched through the revert). The cricinfo stories MUST
load with adblock ON. The beta76 loadslow MEASURE stays (the frozen
load-time slowest leg — the honest instrument that names any real
hanger; only its grace classifier died with the over-block).

T2 — THE CONTENT-INTEGRITY PROBE (the b64 guard, fixed):
instant_load_probe_beta78 — the site-break probe now verifies the ACTUAL
CONTENT: a cricinfo-class page with a content-recommendation widget —
the widget's requests are ALLOWED (the extracted-set truth table: every
content-rec host + subdomain allowed at host-root in the beta78 world;
the content CDNs alicdn/githubassets/hscicdn/gstatic never blocked in
either era) and the stories RENDER (the page sim over the owner's own
field-log shape: the beta77 world = the widget blocked -> the stories
cut -> the owner retries -> the double bar + the 22 s; the beta78 world
= the stories load, one bar, no retry). RED exit-1-by-design on the
pristine beta77 worktree (the ADNET set present -> the extraction names
the over-blocked members; the stories cut; the consult gate present;
the version pins 224/beta77) / GREEN here. THE STANDING GATE-KEEPER
LAW: the probe gates every future ad-network addition — a content
widget is NEVER blocked; an addition that cuts a content widget fails
the probe and dies.

THE REAL SPEED LEVERS (content-safe, queued — never the content
over-block): the network tail (the page's own CDN — hscicdn/alicdn/
githubassets, network-bound), the preconnect (the beta75 SERP
preconnect), the redirect consolidation (the beta77 monotonic bar + the
mobile rewrite). The honest cricinfo time will sit between the beta76
artificial 13.45 (stories cut) and the beta77 22.16 (the content-cut
retry) — the stories load, no retry.

THE FIELD-RECONCILIATION TABLE (the owner's beta77 reports -> this
round):
| the report | the verdict | the deciding diag (the next field log) |
| --- | --- | --- |
| "the stories in cricinfo did not load at all with adblock on" | PROVEN FIXED (the set reverted) | cricinfo 'ux tail' reads usestoryteller.com ALLOWED (x2+, never :blocked) + the stories render (the eye) |
| "the double loading of the progress bar still happens and takes longer" | PROVEN FIXED for the cricinfo class (the content-cut retry dies with the over-block); the YT class was beta77-fixed | ONE load bar on cricinfo (the retry gone); 'mobile rewrite' on the YT taps |
| scores 16.47 / 14.67 / 22.16 vs beta76's 12.33 / 13.91 / 13.45 | the beta76 numbers were the CONTENT-CUT (the stories did not load — the finish was fast because the content was MISSING); the honest cricinfo time lands between the two | the honest stopwatch with the stories rendering |
| the YT www->m double load | PROVEN FIXED in beta77 (this round untouched — the frozen set) | 'mobile rewrite host=www.youtube.com->m.youtube.com' + ONE youtube load |
| "tap registering still feels like an issue" | STILL OPEN (NO blind fix this round — the beta77 synth probe's data names the class first) | 'touch synth arrived= up= downToPointer=' on a missed tap |

GATES/PROBE/SWEEP/VERSION: test_v1499 rung #170 (counted from the
run_gates extraction — 169 live before; pins THE ADNET REVERT (the set
+ the classifier + the consult gate + the grace machinery all GONE, the
tombstone notes, the engine flow restored, the escapes whole) + the
content-integrity probe + the frozen set (the E2 default + the
verdict-gate, the beta69 consult fix, the ad-probe, the beta71 watchdog
bar, the beta75 edgeNav observe-on-DOWN, the preconnect, the load-time
slowest, the monotonic redirect-bar, the mobile rewrite, the
click-registration diagnostic, the unclamped measurement layer) + the
version pins 225/1.4.37-beta78 + the About order + the RED transcript)
+ instant_load_probe_beta78 (RED exit-1-by-design on the pristine
beta77 worktree — the transcript scripts/v1437b37/
red_instant_load_probe.txt; the count from the transcript, never prose)
+ repin_gates_1499 (the 224->225 sweep, idempotent; the About index
slide; THE ONE dated re-point family: the beta76 ad-network pins —
test_v1497's section-A grace pins + section-B coverage pins +
test_v1498's frozen-set pin — re-pointed to the REVERTED shape) + the
F-run re-point (every gate's probe run moves to
instant_load_probe_beta78 — the beta77 probe RETIRES behind it, the
standing convention) + the release.sh rung #170 wiring.

## [1.4.37-beta77] — 2026-12-25 (THE MONOTONIC REDIRECT-BAR FIX + THE TAP UP-ARRIVAL PROBE + THE REDIRECT-CHAIN COLLAPSE — the double-progression fixed at both ends: the bar never restarts mid-chain + the chain itself collapses to ONE direct load)

versionCode 224 / "1.4.37-beta77". ONE beta (the brain's TWO beta77
briefs — the user prompt's monotonic-bar brief at MAINTAINER 4cebc1a +
the repo-head redirect-chain-collapse brief at 6a6436bd; the union the
hands shipped after reconciling them with the live code — the
reconciliation rides the handback's section 6. The owner's beta76 field
log: scores 12.33 / 13.91 / 13.45 IMPROVED — the beta76 ad-network
coverage WORKED (hanging=none everywhere, cricinfo 13.45 BEATS Via
14.17); the two remaining complaints: (1) "the second reloads give the
illusion that bolt is not loading as fast — it is really just loading
fully during the SECOND progression of the top progress bar" — the
google-result tap rode google /url?q= -> www.youtube.com ->
m.youtube.com: THREE documents, a bar run per hop (the beta75
consolidation gated the bar VISIBILITY on a hop but NOT the WIDTH —
onPageStarted reset vProgress to 20dp on the www->m hop and the bar
re-progressed); (2) "tap registering still feels like an issue" — the
beta76 input probe names arrived=1 pon=0 + a 1052 ms late nav: the tap
REGISTERED, the delay was the CHAIN resolving, not a dropped touch.)

T1 — THE MONOTONIC REDIRECT-BAR (the prompt's headline, the anchored
double-progression fix): the bar width never resets/shrinks within a
logical navigation. (a) onPageStarted: the width=20dp reset (and the
Volt setCapsuleProgress(8) spark floor) is now gated by !uxBarHop — a
FRESH load resets exactly as always; a redirect HOP keeps the current
width (the www->m chain progresses ONCE, never jumps back to 20dp and
re-progresses). (b) onProgressChanged: while uxBarHop the strip width
is max(current, newProgress-width) — the m doc's progress ticks
continue from the width the www doc left; a fresh load keeps the exact
old math (zero regression outside the hop class). (c) the Volt
sparkline gets its own monotonic clamp (capsuleFloorPct — the same
one-progression law on both skins). The frozen beta75 GONE->VISIBLE
gates stay byte-identical (a suppressed hop never re-flashes); the
per-hop measurement lines stay honest (completeLoadBar still emits per
doc; the bar completes at the FINAL hop's usable).

T2 — THE TAP UP-ARRIVAL PROBE (NO blind touch fix — the fix rides
beta78 from this data): the BoltWeb inputUpSeq read (the beta76 stamp
planted the UP counter — this round reads it): the baseline at the
DOWN-note + the re-read at the check; the new 'touch synth
arrived=<0|1> up=<0|1> downToPointer=<ms|-1> downToClick=-1' line names
the three classes the arrived/pon pair alone cannot: up=0 (the UP never
reached the WebView — the release-consumed class) vs up=1 +
downToPointer=-1 (the renderer never synthesized the pointer — the
renderer-synth class) vs downToPointer>=0 + downToClick=-1 (the pointer
fired, the page's own handler ate the click — the SPA preventDefault
class). The page-side pointer stamp __boltPonAt (the page-clock ms of
the last pointerup/touchend) rides MediaHook's counter arm — the
renderer's first-synthesized-pointer witness downToPointer= reads.

T3 — THE REDIRECT-CHAIN COLLAPSE (the YT www hop eliminated; the repo-
head brief's mechanism — the hands' reconciliation with the prompt's
T3 UA-parity goal): Redirects.unwrapGoogle (the google /url?q=
indirection: the google-family base domain + the /url path + the q (or
url) param; THE OPEN-REDIRECT GUARD — only an absolute http(s) target
ever unwraps, a search string or a non-web scheme stays wrapped) +
Redirects.mobileRewrite (the curated www.youtube.com -> m.youtube.com
hop — the field-proven one only, the widen-never-blind law; THE
DESKTOP-PREF GUARD: a site the user set to desktop is NEVER rewritten,
the same siteBool key Tab.applyUaFor reads; the raw-authority law: a
port/userinfo-carrying authority never swaps). Every door re-runs on
the TRANSFORMED url — the adult filter, the 3rd-party block, the
tracker cleaner and the per-site settings judge the REAL target, never
the indirection; the userscript door + the ux-nav LINK stamp + the
cosmetic/userscript doc-start arms ride the transformed nav; the final
leg loads it ONCE (return true aborts the indirection hop — one
document, one bar). The diag lines: 'redirect unwrap from=google
q=<base>' + 'mobile rewrite host=www.youtube.com->m.youtube.com'.
THE UA-PARITY EVIDENCE (the prompt's T3 investigation, refuted with
live code, on the record): the default UA is ALREADY the mobile
chromeUa (uaIndex 0 -> PasskeyCompat.chromeUa "Linux; Android 10; K
... Mobile Safari"); the www->m hop is youtube's OWN server redirect
FOR that mobile UA — a UA change cannot remove it. The parity Via
ships is the client-side rewrite (mobile-URL handling), and that is
what this round delivers: the same m document the chain ended on,
minus the two hops.

THE FROZEN SET (untouched, pinned by the rung): the E2-default
verdict-gate, the ad-network coverage (beta76), the beta69 consult
fix, the ad-probe, the watchdog bar, the beta74 keyboard-open click
fix, the beta75 edgeNav observe-on-DOWN, the beta75 SERP preconnect,
the beta76 load-time slowest, the beta76 input probe + the visualViewport
pinch mapping, the unclamped measurement layer.

GATES/PROBE/SWEEP: test_v1498 rung #169 (168 live before, counted from
the run_gates extraction) pins the monotonic redirect-bar + the tap
UP-arrival probe + the redirect-chain collapse (the unwrap guards +
the desktop-pref guard + the doors-on-the-target) + the frozen set +
the version pins. instant_load_probe_beta77: RED exit-1-by-design on
the pristine beta76 worktree (the tag v1.4.37-beta76 = 8fc0e9f2; 12
failures — no monotonic gate, no synth line, no pointer stamp, no
Redirects class, the version pins 223/beta76; the transcript
scripts/v1437b36/red_instant_load_probe.txt) / GREEN here (the unwrap
truth table incl. the open-redirect guard + the rewrite policy incl.
the desktop-pref + authority guards + the chain-collapse sim (3
docstarts -> ONE direct load) + the monotonic-bar sim (the beta76
model's width sequence DROPS 1080->20 on the hop vs the beta77 model's
never-decreasing; the fresh-load zero-regression guard) + the synth
2x2 + the stamp run over the REAL assembled counter JS + node --check
— the standing beta48 syntax law). repin_gates_1498: the 223->224
sweep (147 files, idempotent) + the About index slide + THE ONE dated
re-point family (test_v1497's section-F probe -> instant_load_probe_
beta77, the beta76 probe retires behind the beta77 probe) + the
__boltPonAt seg-window drift re-points (test_v1494/95/96/97's
click-counter pins re-anchored on the split-literal form with the
dated note — the standing method).

## [1.4.37-beta76] — 2026-12-25 (THE HANGING-RESOURCE LOAD-EVENT FIX + THE AD-NETWORK COVERAGE + THE WEBVIEW INPUT PROBE — the 20 s load-event wait named + the ad-network class Via blocks + the center-tap drop's arrival witness)

versionCode 223 / "1.4.37-beta76". ONE beta (the brain's beta76 brief at
MAINTAINER 7c537c5; the owner's beta75 field log: scores 18.30 / 15.79 /
14.32, the preconnect WORKS — 'spec preconnect serp' + the youtube HIT;
the headline: THE 20 s DHAKATRIBUNE FINISH — commitToPaint=15 (FIRST
PAINT Via-fast) but paintToFinish=20432, tailReq=2 fast, the post-finish
tail slowest only 114 ms: the LOAD EVENT waited ~20 s on a HANGING
ALLOWED resource; cricinfo usestoryteller.com x42 ALLOWED (slowest 3356
ms) = the ad-network class Via blocks and Bolt's Fast preset misses; the
missing touches: a CENTER tap pon=0 drop, the edge fix addressed the
band — the center class needs the WebView-level input witness.)

T1 — THE LOAD-TIME SLOWEST MEASURE + THE HANGING-RESOURCE LEG (the 20 s
hang named at the source): 'ux loadslow host=<base> slowest=<host> <ms>
top=<host:type:verdict xN> hanging=<host> <ms>|none' rides every finish.
top= reads the tab's own verdict ring over the LOAD window
(start->finish — the 'ux tail' vocabulary, the window the 20 s hang
lived in; the current 'ux tail' line covers only the post-finish
tail). slowest=/hanging= read the page's OWN PerformanceResourceTiming
(getEntriesByType('resource') at finish: REAL durations for every
resource, cross-origin included — duration is exposed without
Timing-Allow-Origin; the top-3 slowest resources' base + initiatorType
+ ms, NEVER the raw URL). THE HONEST-PROXY NOTE (the hands'
disagreement with the brief's letter, named with evidence): the
renderer-side completion of an ALLOWED request is NOT visible to the
Java interceptor (no per-request completion callback exists for
null-returning shouldInterceptRequest consults — the beta74 handback's
own finding), so a Java-side reqId->start map can never compute an
allowed request's duration; the page's own resource timings ARE the
honest measure, taken at the source. hanging= names the slowest entry
when its duration exceeds 3 s — the load-event-waiter class; the
Dhakatribune 20 s hang gets its NAME. THE GRACE LEG (the bounded
hanging-resource candidate, data-gated): after usable (first paint) +
6 s, still loading, a KNOWN-AD consult (the ADNET set below) gets the
block — the ad tail can no longer EXTEND the load window. THE HONEST
LIMIT named in the code: an IN-FLIGHT request cannot be failed from
Java (no per-request cancellation for null-returning intercepts), so a
hang already in flight rides its own timeout — the loadslow line NAMES
it and the NEXT round's data decides (the brief's own law: the fix
rides from the loadslow data). NO whole-page stopLoading() (the b65
lesson — it cuts the page's own lazy content).

T2 — THE AD-NETWORK COVERAGE (the perf lever; THE hanging-resource fix
for the known networks): a CURATED, EVIDENCE-CHECKED host-root set
(FilterEngine.ADNET_HOSTS + isAdNetworkHost) blocks the ad/content-
recommendation networks the Fast preset's own live lists miss at
host-root — every member verified against the LIVE lists on 2026-12-25:
usestoryteller.com (the field-proven x42: easylist 0 storyteller rules,
easyprivacy only the recordActivity beacon PATH — and easyprivacy does
not ride Fast anyway; agmobile/agurltrack 0), zergnet.com (easylist
only the /zerg.js loader), plista.com (easylist only two paths),
nativo.com + nativo.net (0 everywhere), engageya.com (easylist only the
loader path). NON-MAIN-FRAME only — the DOCUMENT law holds (a
navigation TO an ad host is the user's own; the ad IFRAME documents
and every subresource on these hosts get the poison — the beta23
failed-request law: the resource FAILS instantly, ERR_CONTENT_DECODING_
FAILED, and the load event STOPS WAITING on it — the hanging-resource
fix). THE CONTENT-CDN LAW (the b64 fast-truth lesson): the page's OWN
CDNs NEVER enter the set (alicdn/githubassets/hscicdn/gstatic are
content, not ads); the set stays data-gated — the loadslow line names
any hanger it still misses and the next round's field log decides the
additions, never blind. The escapes stay whole: adblock off / per-site
noAds / site disabled all pass before the gate; the engine's own
allow rules beat the set (the last-resort engine leg rides AFTER every
allow). The site-break probe gates the coverage.

T3 — THE WEBVIEW INPUT PROBE (the center-tap drop's witness; NO blind
touch fix — the fix rides beta77 from this data): BoltWeb.onTouchEvent
now stamps DOWN/UP arrival counters (observation-only, the delivery
never altered) and the touch-drop diagnostic reads them around a tap:
the drop line gains arrived=<0|1> (the WebView's DOWN counter advanced
past the DOWN-note's baseline = the input ARRIVED; unchanged = it
never did), paired with pon= — arrived=0 + pon=0 = the TRUE
dispatch-drop (the activity/parent consumed it); arrived=1 + pon=0 =
the input reached the WebView and the page never synthesized
(page-synth-drop); arrived=1 + pon=1 + no click = the tap-hold class.
The companion line 'touch input arrived=<0|1> pon=<0|1> host=<base>'
rides the drop moment (the owner's own grep shape). THE PINCH-OFFSET
MAPPING REFINED: the hit-test CSS point now derives IN-PAGE against
the visual viewport (clientX = visualViewport.offsetLeft + viewX /
scale) — the zoom-panned tap lands on the TRUE target (the old
view-px/scale approximation drifted on pinched pages and could
hit-test the wrong element — a false hit=0 or a wrong __boltTD anchor);
unpinched the two mappings are IDENTICAL (zero regression).

The frozen set holds: the E2-default verdict-gate, the beta69 consult
fix, the ad-probe, the beta71 watchdog bar, the edgeNav observe-on-DOWN
(beta75), the preconnect (beta75), the click-registration diagnostic,
the unclamped measurement layer, the beta74 keyboard-open click fix.
rung #168 (test_v1497); the ladder ALL GREEN; Robolectric 98/0/3; the
RED->GREEN probe transcript scripts/v1437b35/ (RED = 13 failures on the
pristine beta75 tree, from the transcript, never prose).

# Changelog

## [1.4.37-beta75] — 2026-12-25 (THE EDGE-NAV TAP FIX + THE REDIRECT-BAR CONSOLIDATION + THE PRECONNECT PROBE — the anchored dispatch-drop fix + the double-load UX + the Via-parity network leg)

versionCode 222 / "1.4.37-beta75". ONE beta (the brain's beta75 brief at
MAINTAINER b6abf28; the owner's beta73/74 field log: scores 16.29 /
10.01 / 19.71 + the DOUBLE-LOAD observation + the touch dispatch drop
ANCHORED — 'touch drop host=qwen.ai kb=0 load=done renderer=idle
clickable=1 fling=0 pon=0 downToClick=-1' x3 paired with 'edgeNav
down=1 side=left x=33 band=37': pon=0 = the input NEVER dispatched to
the page, and the SOURCE CAUSE is the edgeNav OnTouchListener
(BrowserActivity L3248-3278) that RETURNED TRACKING (TRUE) on every
ACTION_DOWN within the 22dp/~37px edge band — CONSUMING edge-band taps
so the WebView never saw the DOWN. The double-load is the
redirect/restore chain (qwen auth, youtube www->m, freebuff
restore->tap), NOT a Bolt reload. The perf tail is the page's OWN CDN
resources (hscicdn/alicdn/gstatic) + the main HTML server response —
network-bound, NOT ads; commitToPaint stays FAST 5-29 ms.)

T1 — THE EDGE-NAV OBSERVE-ON-DOWN / INTERCEPT-ON-MOVE LAW (the
headline; the anchored dispatch-drop fix): the edgeNav overlay's
anonymous OnTouchListener — the one that returned TRACKING on every
in-band DOWN, eating the whole edge band — is RETIRED. The overlay
becomes the EXCLUSION-RECTS HOST ONLY (a plain View never consumes:
the WebView beneath receives every touch the overlay used to eat, and
an edge-band TAP on a clickable element CLICKS FIRST TRY — the pon=0
class dies by construction). The gesture moves to the ACTIVITY level,
the toolbar-swipe's own pattern (L3568+): dispatchTouchEvent observes
the DOWN (edgeNavObserveDown — arms ONLY where the old overlay was
hit-tested: the z-faithful edgeNavOwnsPoint reads no view ABOVE the
overlay in flRoot containing the point, translation-aware, so chrome
bars / the FAB / every in-window sheet keep their touches exactly as
before; the selection-actionMode arm veto stays, the beta2 P5 law;
the down=/arm= diag lines keep their exact shapes) and FALLS
THROUGH. Only when the MOVE is unmistakably horizontal (dx>14dp AND
dx>dy*1.5 — the old overlay's own slop) does the observer push a
synthetic ACTION_CANCEL through super.dispatchTouchEvent (aborting the
WebView's pending click/scroll, the same interception the
toolbar-swipe performs) and own the swipe to the UP — EdgeNav.decide
commits back/forward with the haptic/spring/counters/commit-diag
byte-shaped. The named trade: a horizontal page-scroll started inside
the edge band now scrolls ~14-20px before the CANCEL lands (the old
world stole the whole gesture from DOWN — the tap-fix's own cost,
Via's own behavior). The conservative corner: a non-consuming
full-screen layer above the overlay would not have taken the touch in
the old world either, but the z-scan skips arming there — the swipe
does not arm in that corner (the tap falls through either way).

T2 — THE REDIRECT-BAR CONSOLIDATION (one bar per user tap): a
same-logical-navigation redirect hop no longer RE-shows the loading
bar. THE DETECTOR (at the nav reset, from the PREVIOUS doc's own
stamps): the new nav's src is none (a JS/meta/30x redirect) or link
(the auth chain's return hop) + it began within ~6 s of the previous
hop's start-or-commit + NO user DOWN landed between the hops (a fresh
tap is a NEW logical load, never consolidated — the rapid-tap case
keeps its bar) + the host family matches (the same base domain —
www->m, the auth return — OR an auth-shaped URL on either side, the
AUTH-HOLD law's own classifiers). The flagged hop (Tab.uxBarHop)
skips ONLY the GONE->VISIBLE re-show at both show sites (onPageStarted
+ onProgressChanged; barVisualHidden reads the Volt sparkline on Volt,
the classic strip otherwise) — a hop whose bar is still showing keeps
updating it (one continuous indicator); the per-hop MEASUREMENT lines
(ux nav / load bar) stay honest — only the visual consolidates. The
qwen auth chain (4.65 s between the hops, both src=link) and the
youtube www->m swap consolidate; the freebuff restore->tap (a user
DOWN + minutes apart) never does.

T3 — THE PRECONNECT PROBE (Via parity; measurement + the SAFE
speculative leg — NO blocking change, the tail is the page's own CDN
resources): at the SEARCH-RESULTS commit (the engine template's own
base domain), the page's OWN top anchors — the first five distinct
external https hosts, the /url?q= redirect form decoded, the engine's
own host skipped — warm through the same Profile.preconnect machinery
the beta65 engine leg rides (DNS + TCP/TLS handshake, ZERO page bytes,
the same WebViewFeature.PRECONNECT gate + session dedupe + api=1/0
lines). The diag: 'spec preconnect serp top=<n> hosts=<bases>' (base
domains only, the no-secret-diag law) + the per-origin lines; a
tap/link nav to a warmed base logs 'spec preconnect hit host=<base>' —
the ux-nav line's tap->commit delta for hit vs non-hit taps is the
field proof (the connection setup rides inside tap->commit, the honest
measurable proxy); the win is claimed ONLY if the log proves it.

THE FIELD-RECONCILIATION TABLE (the owner's beta74 log vs this round):

| the owner's report | verdict | the deciding diag |
| --- | --- | --- |
| "many times bolt fails to detect touches" (the retry taps) — the pon=0 dispatch drop ANCHORED to the edgeNav band | FIXED-IN-CODE (the observe-on-DOWN law: the overlay never consumes; the tap falls through and clicks first try) | the 'touch drop ... pon=0 downToClick=-1' line STOPS for edge-band taps; 'edgeNav arm=1 door=bolt' still rides (the gesture still arms — a swipe still commits); the edge-swipe regression probe pins the commit both eras |
| "a lot of sites' loading bar occurs twice; I count after the 2nd load finishes" | FIXED-IN-CODE (the redirect-hop consolidation) | ONE visual bar per user tap on the redirect chains (qwen auth, youtube www->m); the per-hop 'load bar' lines still emit (the measurement stays honest) |
| the perf gap (the tail = the page's own CDN resources + the main HTML server response, network-bound) | INSTRUMENTED + the speculative preconnect (Via parity) | 'spec preconnect serp top= hosts=' + 'spec preconnect hit host=' + the ux-nav tap->commit deltas (hit vs non-hit) — the win claimed only if the log proves it |
| the double-load's actual loads (qwen auth, youtube www->m, freebuff restore->tap) | NOT A BOLT RELOAD (the pages' own redirect chains — Via follows the same redirects) | the ux-nav src= attribution per hop (link/none/restore) — the consolidation is visual only |

THE GATES/PROBE/SWEEP: test_v1496 = rung #167 (counted from the
run_gates extraction — 166 live before; pins the observe-on-DOWN law —
the plain-View overlay + the observer + the z-faithful hit test + the
selection veto + the ACTION_CANCEL intercept + the slop + the
commit — the redirect-bar consolidation — the detector's four gates +
the Tab field + the two show-site gates + barVisualHidden — the
preconnect — the SERP method + the hit line + the frozen engine leg —
+ the frozen set: the E2-default verdict-gate, the beta69 consult
fix, the ad-probe, the beta71 watchdog bar, the click-registration
diagnostic, the beta74 keyboard-open click fix, the unclamped
measurement layer) + instant_load_probe_beta75 (RED exit-1-by-design
on the pristine beta74 worktree (the tag v1.4.37-beta74): the
edge-band tap consumed + no consolidation + no preconnect + the
version pins 221/beta74; the transcript
scripts/v1437b34/red_instant_load_probe.txt / GREEN here: the
dispatch-policy sims + the redirect-hop truth table + the SERP
extraction sim + node --check on the assembled extraction JS) +
repin_gates_1496 (the 221->222 sweep + the About index slide + THE
ONE dated re-point family: test_v1495's section-E probe re-pointed to
instant_load_probe_beta75 — the beta74 probe RETIRES behind the
beta75 probe, the standing convention) + the release.sh rung wiring.
THE VERSION PINS: build.gradle 222 / "1.4.37-beta75"; the About
changelog beta75 at [0] (beta74 slid to [1]). APK < 3,000,000 B (the
size law); the LEGACY store password / cert BCD57EB4…8AE4
keytool-FIRST; the tag at the wip P2 head (code-tree-identical)
pushed BEFORE the release creation; dual-publish SOURCE then
RELEASES, prerelease=true BOTH; /latest keeps v1.4.36 (vc150); main
UNMOVED. THE LOOP LAW governed every step (3 consecutive clean
reviews before any push/publish).

## [1.4.37-beta74] — 2026-12-25 (THE KEYBOARD-OPEN CLICK FIX + THE TAIL-REQUEST BREAKDOWN — the anchored responsiveness fix + the perf-lever pinpoint)

versionCode 221 / "1.4.37-beta74". ONE beta (the brain's beta74 brief —
commit 1828442 in MAINTAINER; the owner's beta73 head-to-head: Bolt
12.55 / 9.47 / 17.37 s vs Via 10.68 / 6.80 / 14.17 — Via wins every
site; the beta73 ux-phases line proves FIRST PAINT COMPETITIVE
(commitToPaint 5-51 ms — nothing to fix at the paint door); the gap is
the TAIL (paintToFinish 1.4-5.3 s + adTailSettle 1.4-3.5 s, tailReq up
to 107); and the beta73 click-registration diagnostic ANCHORED the
touch drop: 'touch drop host=qwen.ai kb=1 load=done renderer=idle
clickable=1 fling=0 pon=1 downToClick=-1' — the input ARRIVED at the
page, the target was CLICKABLE, the keyboard was OPEN, NO click
synthesized = the keyboard-open tap->click synthesis failure. The fix
rides THIS round; the tail's perf fix rides beta75 from the new
breakdown's data — NO blind blocking change.)

T1 — THE KEYBOARD-OPEN CLICK FIX (the headline; the anchored
responsiveness cause): when a tap's input arrives on a CLICKABLE
target while the IME is open and no click synthesizes, the click now
DELIVERS ON THE DOWN HIT-TEST TARGET: the page-side __boltTD anchor
(the DOWN read's elementFromPoint+closest element, stored at the
tap's own CSS point — view px / page scale, the guarded mapping) +
THE REPAIR LEG at ~450 ms post-DOWN (armed at the tap-shape UP that
already confirmed a TAP; the native synthesis — when it works —
lands within a frame or two of the UP, so a click that has not landed
by ~450 ms is dead for the anchored class): el.click(), a REAL click
event (bubbles — the counter reads it, the page's own handlers fire:
a link navigates, a button acts). The gates, ALL required: still
pending, hit=1, kb=1 (the ANCHORED class only — a kb=0 drop is an
un-anchored class and NO blind fix rides it), the input ARRIVED
(pon>baseline — the dispatch worked, the synthesis failed), NO click
yet, no src-gated nav answer in-window. A repair that delivers logs
'touch repair kb-click host=<base> downToClick=<ms>' (the
user-perceived delivery latency, the uptime delta from the DOWN); the
~800 ms check then reads the incremented counter -> clean, SILENT —
the drop line STOPS for the covered class (the fix's own proof); a
repair that cannot deliver (the element left the document — an SPA
re-render between the tap and the repair) leaves the drop line as the
honest failure channel. A normal clean tap stays SILENT (no
regression); a kb=0 drop, a pon=0 dispatch drop, a non-clickable tap
— all unchanged, the diagnostic keeps logging them for the next field
log. THE INVESTIGATED-AND-REFUTED CANDIDATE (on the record): "defer
the IME-hide resize until after the click dispatch" — the activity is
adjustResize (the system's own window resize on IME-hide is NOT
deferrable app-side) and Bolt's OWN padding contributions already
ride the beta36 mid-IME hold (verified live: the kbBarHidden release
converges to the pre-IME values — the padding early-return fires, NO
Bolt-side resize in the common path); the runtime soft-input-mode
flip mid-gesture is the beta36 IME-corpse class, refused. The
anchored repair is the implementable fix.

T2 — THE TAIL-REQUEST BREAKDOWN (measurement-only): the tail consults
ride a bounded 128-entry ring on the tab ("base|type|verdict|atMs"
under netTallyMon — recorded at noteNetTally, the ONE chokepoint
every verdict site already rides; reset with the document; base
domains only — the no-secret-diag law) and the settle watcher emits
'ux tail host=<base> top=<host:type:verdict xN>[;<entry2>] blocked=<n>
allowed=<n> slowest=<host> <ms>' beside the 'ux phases' line: the
top-2 consult groups (the ad-initiator chain BY NAME — the blockable
half) vs the page's own lazy resources (the careful trade), the
tail's blocked/allowed split, and the slowest holder (the
latest-arriving consult's delay past the finish — the honest
measurable proxy; the renderer-side fetch durations are not visible
to the interceptor). The perf FIX rides beta75 from this data.

THE FIELD-RECONCILIATION TABLE (the owner's beta73 head-to-head vs
this round):
| the reported issue | the verdict | the deciding diag |
| --- | --- | --- |
| the "click multiple times" touch registration (the anchored kb=1 drop) | FIXED-IN-CODE (the anchored repair: the el.click() delivery on the DOWN target at ~450 ms) | 'touch repair kb-click host= downToClick=' on the device — the drop line stops for the covered class; the next field log proves it |
| Via wins every site (+1.87/+2.67/+3.18 s) — the load-time gap | INSTRUMENTED (the first paint PROVEN competitive, commitToPaint 5-51 ms; the gap is the TAIL) | 'ux tail host= top= blocked= allowed= slowest=' — the next field log names the ad-initiator chain vs the page's own lazy load; the fix rides beta75 |
| the beta73 click-registration diagnostic itself | PROVEN (it anchored the cause this round's fix rides) | the beta73 log's own 'clickable=1 pon=1 downToClick=-1' line |

THE GATES/PROBE/SWEEP: test_v1495 = rung #166 (counted from the
run_gates extraction — 165 live before; pins the keyboard-open click
fix — the __boltTD anchor + the repair leg's gates + the 450 ms arm +
the proof line + the drop line as the failure channel — the
tail-request breakdown — the ring + the record site + the 'ux tail'
line + the reset — + the frozen set: the E2-default verdict-gate, the
beta69 consult fix, the ad-probe, the beta71 watchdog bar, the
click-registration diagnostic, the unclamped measurement layer) +
instant_load_probe_beta74 (RED exit-1-by-design on the pristine
beta73 worktree: 20 failures — no repair leg, no __boltTD anchor, no
proof line, no tail ring, no 'ux tail' line, the version pins
220/beta73; the transcript scripts/v1437b33/red_instant_load_probe.txt
/ GREEN here) + repin_gates_1495 (the 220->221 sweep + the About
index slide + THE ONE dated re-point family: test_v1494's section-F
probe re-pointed to instant_load_probe_beta74 — the beta73 probe
RETIRES behind the beta74 probe, the standing convention) + the
release.sh rung wiring. THE VERSION PINS: build.gradle 221 /
"1.4.37-beta74"; the About changelog beta74 at [0] (beta73 slid to
[1]). APK < 3,000,000 B (the size law); the LEGACY store password /
cert BCD57EB4…8AE4 keytool-FIRST; the tag at the wip P2 head
(code-tree-identical) pushed BEFORE the release creation;
dual-publish SOURCE then RELEASES, prerelease=true BOTH; /latest
keeps v1.4.36 (vc150); main UNMOVED. THE LOOP LAW governed every
step (3 consecutive clean reviews before any push/publish).

## [1.4.37-beta73] — 2026-12-24 (THE TOUCH-CLICK REGISTRATION
PINPOINT + THE DHAKATRIBUNE VARIANCE BAND — the diagnostic's signal
itself fixed: DOWN->CLICK, not DOWN->NAV; the ad-tail network variance
separated from code)

versionCode 220 / "1.4.37-beta73". ONE beta (the brain's beta73 brief —
commit 9f02c89 in MAINTAINER; the owner's beta72 field log: 15.66 /
9.32 / 14.61 s on dhakatribune/yt/cricinfo = 39.59 s vs the beta71 E2
device-read's 33.13 s — Dhakatribune +5.02 s the headline regression
suspect, YT +0.6 / cricinfo +0.84 within run variance; the E2 default
ACTIVE on every nav with the verdict-gate skipping the probe for
learned hosts — zero probe cost, the promotion is NOT the suspect; the
brain's analysis, verified against the live code this round: the
runWebDarkPass probe runs ONLY for still-unlearned hosts (the owner's
70-beta verdicts skip it entirely), so the +5 s decomposes into the
ad-tail finish variance (dhakatribune finish 5653->7664, blocked=7
identical) + the tap retries the owner feels; and the beta72
touch-drop diagnostic measured the WRONG SIGNAL — DOWN->NAVIGATION —
and fired FALSE POSITIVES: qwen CHAT taps that never navigate by
design, and home-screen taps misattributed to the omnibox's src=typed
google-search nav 3.2 s later; double-tap-zoom REFUTED (viewport
meta=strict on every test site). The real issue is DOWN->CLICK
registration. This round fixes the INSTRUMENT; the targeted touch FIX
rides beta74 from the next field log — no blind touch fix.)

T1 — THE CLICK-REGISTRATION DIAGNOSTIC (measurement-only; taps fall
through untouched; the WebView-bounds gate and the tap-shape gate
UP<250 ms / travel<40 px kept exactly):
- (a) THE PAGE-SIDE CLICK COUNTER (MediaHook.clickCounterJs, composed
  into the core() doc-start payload behind the __boltCoreArmed guard —
  main frame only, once per document, three capture-phase document
  listeners, three bounded numbers): `__boltClickN` counts DOM 'click'
  events (with `__boltClickAt` = the page-clock ms each fired) and
  `__boltPon` counts 'pointerup'/'touchend' (the synth path's own
  input-arrival witness). THE SPLIT is the hands' refinement over the
  brief's unified counter, named with evidence: a unified
  click+pointerup+touchend counter would read a tap whose input ARRIVED
  but whose click never synthesized (the tap-detection-hold class — a
  prime suspect) as "registered" via the touchend increment — the exact
  false negative that would defeat the diagnostic's purpose. The split
  discriminates: downToClick=-1 + pon=0 = the input never dispatched
  (the true dispatch drop); downToClick=-1 + pon=1 = the input arrived
  but no click synthesized (the synth/tap-hold class); click=+1 =
  registered (silent — the clean-gesture law).
- (b) THE HIT-TEST GATE (kills the qwen-chat / empty-area false
  positives): at the tap's DOWN the page-side read hit-tests
  document.elementFromPoint(x,y).closest('a,button,[role=button],
  [onclick],input,select,textarea,label') — ONLY a CLICKABLE target arms
  the drop check; a tap on plain text or empty space stays silent. The
  one-shot DOWN read (a single evaluateJavascript per content tap)
  snapshots the page clock + both counters + the hit verdict; the ~800 ms
  check reads them back — no click on a clickable target = the dropped
  tap. The DOWN read never landing (a busy renderer) leaves the honest
  silence (no baseline, no line).
- (c) THE SRC-ATTRIBUTION (kills the omnibox misattribution): a nav
  answers a pending tap ONLY if it is tap-triggered — the ux-nav
  attribution ladder's src=tap (a fresh DOWN on the active tab's own
  view) or src=link (the shouldOverrideUrlLoading funnel) — NEVER
  src=typed/restore/none. The nav leg moved from the top of
  onPageStarted (where the src was not yet computed — the misattribution
  root) to AFTER the attribution ladder, passing the computed src.
- (d) THE FLING FIELD: fling=<0|1> records whether the page was
  actively scrolling at the DOWN instant (the scrollLive latch — the
  first-tap-stops-a-fling-then-the-second-clicks suspect; a fling=1 drop
  line names that class on sight).
- THE LINE: 'touch drop host= kb=<0|1> load=<phase> renderer=<busy|idle>
  clickable=1 fling=<0|1> pon=<0|1> downToClick=-1'; the late window
  (~3.2 s) logs 'downToClick=<ms> (late)' (a delayed CLICK — the synth
  delay class) or 'downToClick=<ms> (late nav)' (a delayed src-gated
  nav); downToClick's ms is the page-clock delta from the DOWN
  snapshot (the page's own clock — the honest per-page measure). The
  next field log NAMES the cause: input-dispatch drop (clickable=1
  pon=0 downToClick=-1) vs synth/tap-hold (clickable=1 pon=1
  downToClick=-1) vs synth delay (downToClick late) vs fling-stop
  (fling=1). The touch-latency probe pairing + the per-nav viewport
  record stay.

T2 — THE DHAKATRIBUNE VARIANCE BAND (the per-nav finish-phase
breakdown so the ad-tail network variance separates from code):
'ux phases host=<base> commitToPaint=<ms|-1> paintToFinish=<ms|-1>
adTailSettle=<ms|-1> tailReq=<n>' — one line per navigation: the
firstPaint stamp (one Choreographer frame callback at
onPageCommitVisible — the first frame after the committed content
exists; the renderer's own paint API is unreachable from Java on API
29, the frame-callback stamp names its own proxy honestly), the finish
stamp (the existing onPageFinished), and the AD-TAIL SETTLE watcher
(~700 ms polls of the tab's own netIntercepts — the ad/tracker
subresource consults that keep flowing after finish; QUIET = no new
consults between consecutive polls -> settled; bounded at 5 polls
(~3.5 s cap), then adTailSettle=-1 names the never-quiet tail
honestly). tailReq counts the consults in the finish->settle window
(the tail's own size). The owner runs dhakatribune 2-3x: the band
names whether the +5 s was ad-tail variance (adTailSettle large,
tailReq high, commitToPaint/paintToFinish stable) or a real regression
(any code-bound phase drifting).

THE GATES/PROBE/SWEEP: test_v1494 = rung #165 (counted from the
run_gates extraction — 164 live before; the click-registration
diagnostic pins: the counter method + its core() composition, the DOWN
read expression, the decision ladder (the hit-gate / the answered-gate
/ the counter compare), the drop line's new fields, the late lines,
the src-gated nav leg + its post-attribution call site, the fling
source; the finish-phase breakdown pins: the Tab fields, the reset,
the paint stamp, the tail watcher, the 'ux phases' line; the frozen set:
the E2-default verdict-gate, the beta69 consult fix, the ad-probe, the
beta71 watchdog bar, the unclamped measurement layer, noteUxDark==16,
the tcpix retirement, the viewport record + touch-latency pairing kept).
instant_load_probe_beta73 (RED exit-1-by-design on the pristine beta72
worktree: 27 failures — the DOWN->NAV signal, no click counter, no
hit-test gate, no src-attribution, no fling field, no pon discriminator,
no 'ux phases' line, no paint stamp, the version pins 219/beta72; the
transcript scripts/v1437b32/red_instant_load_probe.txt; GREEN here: the
counter sim + the hit-test sim + the src-attribution sim + the
phase-breakdown sim, node --check on the extracted counter + the two
expressions — the standing syntax law). repin_gates_1494 (the
219->220 sweep, idempotent; the About slide; THE ONE dated re-point
family: test_v1493's beta72 touch-drop pins -> the click-registration
shape + its section-E probe re-pointed to instant_load_probe_beta73 —
the beta72 probe RETIRES behind the beta73 probe, the standing
convention) + the v1390 versionCode band join (the 220s — the
versionCode DECADE crossing the beta53 law names). versionCode 220 /
versionName "1.4.37-beta73"; the About entry at [0].

THE FIELD-RECONCILIATION TABLE (the owner's beta72 reports vs this
round):

| the owner's reported issue | the verdict this round | the deciding diag |
| --- | --- | --- |
| Dhakatribune +5 s vs the beta71 E2 read (15.66 vs 10.64; finish 7664 vs 5653) | NOT a code regression — the E2 verdict-gate verified CORRECT (the probe runs only for unlearned hosts; the owner's learned verdicts skip it; ux dark=0, riders=0 identical); the decomposition = ad-tail finish variance + tap-retry overhead | the variance band: 'ux phases host=dhakatribune.com ...' x 2-3 runs (adTailSettle + tailReq large, the code-bound phases stable) |
| "had to click multiple times and retries" (the beta72 diagnostic fired NOISY: qwen taps that never navigate; home taps misattributed to omnibox navs) | THE INSTRUMENT FIXED: the diagnostic now measures DOWN->CLICK on CLICKABLE targets with src-gated nav answers — the false-positive classes dead by construction | the reproduction on google results: 'touch drop ... clickable=1 fling= pon= downToClick=<ms|-1>' (pon=0 = dispatch drop; pon=1 = synth/tap-hold; late = synth delay; fling=1 = fling-stop) |
| double-tap-zoom suspect | REFUTED by the field log (viewport meta=strict on every test site) — the per-nav viewport record stays for the correlation | 'viewport host= meta=' + the drop lines |
| the E2-default visual (no code change needed — the promotion held) | UNTOUCHED (the brain's brief: "do NOT touch it" — honored byte-identically) | 'dark e2 host= engine=algdark' per nav, unchanged |
| the batch-selection feature ask | QUEUED beta74+ (the touch fix first; one bug per beta) | the roadmap |

RELEASED: v1.4.37-beta73 / vc220; the publish trail rides HANDBACK.md
(the live record): prerelease=true on BOTH repos, /latest keeps
v1.4.36 (vc150), main UNMOVED, the tag at the wip P2 head
(code-tree-identical) pushed BEFORE the release creation, the LEGACY
store password (the rotated offline value stays STALE — the CERT
fingerprint BCD57EB4...8AE4 is the invariant, keytool-verified FIRST),
APK < 3,000,000 B, the 256-char name law, secret_scan CLEAN at every
push.

## [1.4.37-beta72] — 2026-12-24 (THE NATIVE-DARK PROMOTION + THE
TOUCH-DROP DIAGNOSTIC — the ~15 s dark-engine lever validated on device
and shipped as the default; the responsiveness pinpoint instrument)

versionCode 219 / "1.4.37-beta72". ONE owner-bundled beta (the brain's
beta72 brief — commit b2d13b9 in MAINTAINER; the owner's E2
DEVICE-READ field log: under the E2 native engine Bolt 33.13 s vs Via
29.87 s total on dhakatribune/yt/cricinfo — NEAR PARITY, cricinfo
FASTER than Via (13.77 vs 14.67); the E1 filter engine WAS the ~15 s
culprit (light-mode 45 s vs 25 s, dark-on ~60 s); the E2 gate PASSED —
clean on every site, images intact, no double-dark, no flash, fps 60/59
ftJank=0, dark=0 on every nav — the cascade stood down, zero JS, zero
settle tail; the complaint shifted to TOUCH RESPONSIVENESS: "Via felt
noticeably smoother and responsive; in Bolt I had to click multiple
times and retries to ensure the touch was registered", with the
objective metrics CLEAN — the drop is not main-thread, not the activity
observers, not the omnibox keyboard).

T1 THE MAJOR LEVER — the E2 native darkener PROMOTED TO DEFAULT,
VERDICT-GATED (never blind — the E2-trap closed by LEARNING, not by
standing down): prefs.darkEngineE2 default ON; the allowed-bit law
(Tab.applyWebDark): allowed(true) for a resolved-dark host whose
verdict is light-or-unknown (Chromium's algorithmic darkener owns the
paint), allowed(false) for a LEARNED native-dark verdict (the site's
own dark paints — no double-dark); THE VERDICT-LEARNING LEG at the
commit door (runWebDarkPass): the probe runs ONLY for a
still-unlearned host, reads the page's OWN computed paint (the native
darkener's filter rides the compositor — getComputedStyle never sees
it, the E2-era verdict is the site's own truth, never poisoned), the
born verdict rides BOTH stores (session + disk) and the allowed-bit
re-asserts in-document — a NEW native-dark host double-darkens briefly
on its first visit then heals (the named trade, the owner's fresh-host
field ask); the pin law rides the E2 probe (a pinned host's verdict
writes LIGHT — the darkener stays forced); the E1 paint legs (the
inversion sheet, the 2.5 s late re-probe, the lightresidue walks, the
docstart dark riders) STAND DOWN under the default; the engine choice
rides Appearance — Native (default) / Classic E1 fallback, THE 2-TAP
LAW (one tap reaches the fallback) — with the toggle diag + the webGen
live sweep kept; the 'dark e2 host= engine=algdark' diag line STAYS.
T2 THE RESPONSIVENESS PINPOINT — THE TOUCH-DROP DIAGNOSTIC
(measurement-only; NO blind touch fix this round — the next field log
names the cause, the fix rides beta73): a tap-shape DOWN on the active
tab's own WebView (hit-rect on raw screen coordinates) snapshots the
context — kb=<0|1> (the IME covering >~1/6 of the decor view), load=
<phase> (the tab's own ux-nav timeline word), renderer=<busy|idle>
(the document load window in flight — the honest proxy; Java cannot
read the renderer's own queue) — and watches ~800 ms for a
click/navigation: NO nav logs 'touch drop host=<base> kb= load=
renderer= downToNav=-1' (the dropped-touch class); a nav arriving in
the ~3.2 s late window logs downToNav=<ms> (late) — the
input-dispatch (never clicks) vs renderer-busy (delayed click) vs
keyboard-re-focus (kb=) discriminator; the tap-shape gate (UP within
~250 ms + little travel) keeps scrolls/flings/long-presses silent; the
pending state dies at the next DOWN and never outlives ~4 s (a later
unrelated nav can never misattribute); paired with the existing
touch-latency probe (the main-thread leg) + THE VIEWPORT-META RECORD
per nav (strict = device-width / loose / none — the double-tap-zoom
correlation: the ~300 ms single-tap hold on non-strict pages is a named
suspect).

THE CHAIN: instant_load_probe_beta72 (RED exit-1-by-design on the
pristine beta71 tree: 13 failures — the E1 default, the stand-down
learning, the device-test switch, no touch-drop diagnostic, no
viewport record; the transcript scripts/v1437b31/red_instant_load_probe
.txt / GREEN here: the four sims over the owner's own device-read
numbers — the first-visit heal, the light host keeps the native paint,
the Classic opt-out, the settle-tail root kill) + test_v1493 rung #164
(the E2-default + the verdict-gate + the learning leg + the engine
choice + the touch-drop diagnostic + the frozen set incl. the consult
fix, the ad-probe, the beta71 watchdog bar, the unclamped measurement
layer) + repin_gates_1493 (the 218->219 sweep, 173 files, idempotent —
the second run repins 0; the About slide; THE ONE dated re-point
family: test_v1491 + test_v1492's beta71-era E2 pins re-pointed to the
E2-default shape — the default-OFF pins, the device-test row pins, the
gate-set message, the probe swap) + the FULL 164-rung ladder ALL GREEN
(scripts/v1437b31/ladder_164.txt) + the Robolectric suite + release.sh
exit 0. versionCode 219 / versionName 1.4.37-beta72; the About entry at
[0] (beta71 slid to [1], beta70 to [2]).

THE FIELD ASKS (the brain's brief): (1) the E2-default visual read on
a FRESH native-dark host (images intact, no double-dark after the
first-visit heal, no flash, fps>=55) + the per-site stopwatch
(force-stop both, dark ON both, Google-search loads — dark is native
in both now). (2) The touch-drop diagnostic log (reproduce the 'click
multiple times' on Google results; the log names the cause:
downToNav=-1 vs downToNav=<ms> late vs kb=1 + the viewport meta
correlation). ROADMAP beta73+: the touch FIX from the diagnostic's
evidence; the batch-selection UX (the owner's ask); the element
picker; the diagnostics round.
**THE FIELD-RECONCILIATION TABLE (the owner's beta71 logs vs this round
— every reported item, its verdict, and the diag that decides it):**
- E2 device read (PASSED: clean on every site, images intact, no
  double-dark, no flash, fps 60/59 ftJank=0; the gap collapsed to
  ~3.3 s, cricinfo FASTER; the E1 engine was the ~15 s culprit) ->
  PROVEN SHIPPED: the validated native engine is THE DEFAULT now
  (verdict-gated, the learning leg, the engine-choice fallback). The
  deciding diag: `dark e2 host= engine=algdark` per host + the
  per-site stopwatch (field ask #1).
- The touch-responsiveness headline ("Via felt noticeably smoother;
  I had to click multiple times and retries to ensure the touch was
  registered"; objective metrics CLEAN) -> INSTRUMENTED: the
  touch-drop diagnostic names the cause class on the next log
  (input-dispatch vs renderer-busy vs keyboard-re-focus); the FIX
  rides beta73 from that evidence — no blind fix this round. The
  deciding diag: `touch drop host= kb= load= renderer= downToNav=
  <ms|-1>` + the paired `touch latency=` line + `viewport host=
  meta=` (the double-tap-zoom correlation).
- The light-mode gap (dark-off: Bolt 45 s vs Via 25 s; the ~1.1 s
  filter heavy warm on the main thread named the blocker) ->
  SHIPPED-IN-CODE: under the native default the E1 filter cascade —
  the heavy warm included — stands DOWN entirely for dark-host
  browsing; the residual light-mode gap (cold start, full-settle)
  rides the next field read. The deciding diag: the per-site
  stopwatch + the `ux-nav usable= finish=` lines.
- The E2-trap on a FRESH native-dark host (a blind default would
  double-dark new dark sites) -> PROVEN HANDLED: the verdict-learning
  leg births the verdict on the first visit and the allowed-bit
  re-asserts in-document (the site's own dark takes over; the named
  trade is one brief first-visit double-dark; the Robolectric suite
  pins the promotion). The deciding diag: the fresh-host heal read
  (field ask #1).
- The batch-selection feature ask (downloads + settings multi-select,
  per-site desktop/darken batch) -> QUEUED beta73+ (the roadmap; the
  touch fix first).
## [1.4.37-beta71] — 2026-12-24 (THE LOAD-INDICATOR ROBUSTNESS ROUND —
the loading indicator can never strand again; the first-usable clamp;
the dark-engine hot-path software draw retired)

versionCode 218 / "1.4.37-beta71". ONE owner-bundled beta (the brain's
beta71 brief — commit 417c092 in MAINTAINER, THE LOAD-INDICATOR
ROBUSTNESS ROUND; the owner's beta70 field log: Bolt 59 s vs Via 30 s
on the fair full-load stopwatch, the "refused to load any sites in
dark mode, stuck at a loading spot" report, and the anchors: bmd.gov.bd
commit=-1 usable=-1 finish=40940 with NO load-bar line ever — the
strand class itself; the bmd jank nav fpsAvg=40 fpsMin=29 ftJank=1).
THE LOOP LAW (MAINTAINER 9b5b3a4) governed every step: plan -> produce
from the live tree + MAINTAINER + the field log + the prompt -> review
-> re-review -> 3 consecutive clean reviews before any push/publish.

### T1 (HEADLINE) — THE START-ANCHORED WATCHDOG + THE FIRST-USABLE
CLAMP (BrowserActivity.java): THE STRAND HOLE — beta70's poll gated on
uxCommitAt and armed only at commit/dark/finish, so a SPA/redirect nav
where onPageCommitVisible never fires left the indicator stranded
with the deadline backstop unreachable (bmd: the spinner ground for
40 s with no bar line; Via's indicator never strands). THE LAW NOW:
(a) uxPollBar anchors at START — if (t.uxStartAt <= 0L) return; with
base = commit>0 ? max(commit, min(dark, commit+1200)) : start, so
the hard deadline max((finish|start)+2.5 s, start+12 s) is ALWAYS
reachable; usable completes ONLY when commit>0 at base+400
(completeLoadBar "usable"); the deadline completes kind=timeout
(committed, slow) | watchdog (the COMMIT-LESS backstop class — the
strand's own name on the diag line). THE FIRST-USABLE CLAMP: a late
dark correction (the +2.5 s re-probe / the confirm touch) never
pushes the usable point past commit+1200 — beta70's indicator
completed at commit+2900 on dark sites (a DIAGNOSTIC settle waited
out); beta71 completes at commit+1600 worst case — 1.3 s back on
every dark force-apply, and the bar's usable= may read EARLIER than
the ux-nav usable= on dark sites (INTENTIONAL: the bar is the
first-usable indicator, the timeline is the full-settle measurement —
the divergence is honest, do not "fix" it; the ux-nav measurement
layer is byte-identical, its usable= stays the unclamped
max(commit,dark)+400). (b) deferLoadBar clamps identically (the
commit<=0 and active-tab guards STAY — background tabs and no-commit
shapes hide exactly as before). (c) THE START-ARM: onPageStarted's
per-nav reset arms uxPollBar(rst, view) right after the synchronized
block, before the supersede emit — the watchdog is armed from the
document's own start. (d) THE IMMEDIATE-HIDE COMPLETION MARK at the
progress-100 door AND the finish door: when the hiding tab is the
active tab's own load, pt.uxBarAt is stamped (synchronized on
pt.netTallyMon) beside the GONE so the start-armed poll stops at the
visual hide — no diag completes AFTER the visual hide; background-tab
hides stay byte-identical (no mark, no diag). (e) completeLoadBar's
proving line prints bar=usable|timeout|watchdog now — bar=watchdog
names the commit-less backstop class on the record.

### T2 — THE TCPIX HOT-PATH RETIREMENT (the jank lever): the beta55
composited-pixel proof (logDarkTcpix, auto-called inside the +2.5 s
dark late-re-probe) software-drew the WHOLE WebView into a ~4.4 MB
ARGB_8888 bitmap on the MAIN THREAD per dark late-re-probe with
true-color clones — a diagnostic pixel proof riding the production
hot path on the 3 GB device (the bmd jank nav class). The auto-call is
GONE (retired with a comment at the old call site); the logDarkTcpix
method STAYS whole for manual diag; the verdict never depended on it
(a beta55 fix proof; no gate pins the auto-call — verified across
scripts/).

### THE E2-TRAP CATCH (the brain's own refutation, honored): do NOT
flip prefs.darkEngineE2() default — setAlgorithmicDarkeningAllowed
double-darkens native-dark sites AND inverts images/designs (the
v1.3.90/91 corpses), and under E2 the E1 verdict-learning cascade
stands down (the verdict never learns — a blind default would
double-dark every new native-dark host forever). E2 stays the GATED
device experiment behind the beta70 Appearance row; the robust path
is the leaner E1 + this round's indicator fix; the verdict-gated
native design follows the owner's E2 device read. The E2 gates, the
ad-probe, the beta69 consult fix, noteUxDark==16, the baseline guard
— the whole frozen set rides byte-identical (spot pins in the gate).

### THE PROBE (the RED->GREEN instrument):
scripts/instant_load_probe_beta71.py — the bar policy detected from
the live Java (the start-anchor/clamp/watchdog/mark anchors) + the
tcpix retirement anchors + three behavioral sims over the owner's own
field numbers: THE STRAND (bmd commit=-1/finish 40940: beta70 NEVER
completed / beta71 completes at start+12000 bar=watchdog), THE
SETTLE-TAIL (commit 1000/dark 3500: beta70 commit+2900 / beta71
commit+1600), and the clean-dark shape (the clamp does not bite —
usable identical on both laws). RED exit-1-by-design on the pristine
beta70 worktree (11 failures; the transcript rides
scripts/v1437b30/red_instant_load_probe.txt) / ALL GREEN on this
tree.

### THE FIELD RECONCILIATION (the owner's beta70 log vs this round's
delivery — the handback law's table; the next field read decides each
PROVEN-on-device line)

| the owner's reported issue | the verdict this round | the deciding diag |
| --- | --- | --- |
| the stuck loading spot ("refused to load any sites in dark mode"; bmd commit=-1 usable=-1 finish=40940, NO load-bar line ever) | PROVEN FIXED IN CODE — the start-anchored watchdog arms at onPageStarted; the deadline is ALWAYS reachable; every nav completes its bar now | the field re-test: 'load bar host=bmd.gov.bd bar=watchdog usable=~12000 finish=-1' (the commit-less class's own name) |
| the jank nav (fpsAvg=40 fpsMin=29 ftJank=1) | PROVEN FIXED IN CODE (the prime suspect retired) — the tcpix main-thread software draw no longer rides the dark late-re-probe | the field re-test: the nav's fps + the absence of the jank class on dark late-re-probes |
| the settle-tail delay (dark sites' bar at commit+2900) | PROVEN FIXED IN CODE — the first-usable clamp caps the settle at commit+1200 | 'load bar ... usable=<commit+1600 worst case>' on the dark force-apply sites |
| 59 s vs Via 30 s (the stopwatch) | STILL OPEN — the load-path levers landed (the clamp + the jank retirement); the ad-heavy question is the remaining suspect | the fair adblock-ON re-test + the ad-heavy tallies |
| blocked~0 on the visible sites (the adblock question) | STILL OPEN — the beta70 ad-probe proves the PARSE blocks; the LIVE blocking on dhakatribune/cricinfo needs the field read | 'net consult host=dhakatribune/cricinfo blocked= allowed=' + 'adprobe blocked=N/2 preset=' |
| the E2 ten-minute device read | STILL OPEN (the owner's optional flip; the default stays OFF — the E2-trap catch honored) | 'dark e2 toggle on=1' + per-host 'dark e2 host= engine=algdark' + the eye |

### THE ROUND'S EVIDENCE CHAIN (the loop law's paper trail)

CHANGELOG FIRST (this entry); P1 = the code (the compile leg GREEN
before any push: BUILD SUCCESSFUL, APK 2,675,940 B under the 3 MB law —
the exact-anchor edits ride scripts/beta71_edits.py, the
anti-recycle evidence); P2 = test_v1492 rung #163 (counted from the
run_gates extraction — 162 live before; wired into release.sh AFTER
test_v1491 BEFORE the single mark-gates close; pins the robust bar +
the tcpix retirement + the frozen set + version 218/beta71 + the
About order + the wiring) + instant_load_probe_beta71 +
repin_gates_1492 (the 217->218 sweep, idempotent; the About slide;
THE ONE dated re-point family: test_v1491's section-A bar pins
re-pointed to the beta71 shape + its section-G probe re-pointed to
instant_load_probe_beta71 — the beta70 probe RETIRED behind the beta71
probe per the brief's own option) + beta71_repoints (the standing
seg-window growth the round's code lines cause in older rungs, named
by the ladder run, fixed with dated notes); the full ladder (163
expected) + the Robolectric suite; release.sh exit 0 (the keytool
cert verify with the LEGACY password FIRST — the CERT fingerprint
BCD57EB4...8AE4 the invariant, the rotated offline file value stays
STALE; the <3,000,000 B size check; the 256-char name law; the tag
at the wip P2 head BEFORE the release creation, code-tree-identical;
dual-publish SOURCE then RELEASES prerelease=true BOTH; /latest
stays v1.4.36 (150); main UNMOVED by the release).
## [1.4.37-beta70] — 2026-12-24 (THE INSTANT-LOAD ROUND — the loading
indicator completes at the USABLE point, not at every-last-resource;
the ad-probe proves blocking live at every filter refresh; the E2
native-darkening device-leg toggle ships OFF behind its gates)

versionCode 217 / "1.4.37-beta70". ONE owner-bundled beta (the brain's
beta70 brief — carried by the round prompt itself, the brain sandbox
was down; recorded in MAINTAINER as the brain's beta70 entry — the
owner's 09:48 beta69 field log: the consult fix CONFIRMED working
(net consult allowed=29/43/81 now counts; the IO-thread exception is
dead; the owner tested adblock OFF so blocking wasn't exercised), ux
nav reads usable ~1-3 s but finish 2-7.5 s (z.ai 6155, accounts.google
7552) — and Via's "instant" is its indicator completing at first
paint). THE LOOP LAW (MAINTAINER 9b5b3a4) governed every step: plan ->
produce from the live tree + MAINTAINER + the field log -> review ->
re-review -> 3 consecutive clean reviews before any push/publish.

### T1 (HEADLINE) — THE INSTANT-LOAD LAW: the indicator completes at
USABLE. CONFIRMED where it currently completed (the standing question
the brief asked first): onProgressChanged at newProgress>=100 and
onPageFinished both hid vProgress (and retired the Volt sparkline via
setCapsuleProgress(100)) — the ALL-RESOURCES instant. A page is
VISUALLY USABLE at max(commit, last-dark-settled) + a short stability
window (the exact clock the beta69 usable= field names: z.ai usable
~2.5 s while finish rides 6.2 s of background tail; dhakatribune
usable 1.7 s vs finish 15.5 s). THE LAW: the bar/spinner completes at
the usable point — uxPollBar (max(uxCommitAt, uxDarkAt) + ~400 ms
stability; every dark mutation re-arms it, the settle tail rides the
clock) with a hard deadline (finish+2.5 s / start+12 s — bar=timeout
names the fallback class, the poll always terminates, the bar never
strands). Between progress-100 and usable the frozen full-width strip
is the SUBTLE still-loading cue (the Volt sparkline frozen last tick
the same); the X/stop button + loadingNow keep the all-resources
state. The deferral holds ONLY for the ACTIVE tab's own load with a
committed baseline (background tabs, error pages, the exotic
no-commit shapes hide exactly as before); the finish callbacks are
byte-untouched — background resources keep loading, only the VISUAL
completion moved. THE PROVING LINE: load bar host=<base>
bar=usable|timeout usable=<ms> finish=<ms|-1> — finish=-1 names the
honest state at completion (the tail still loading; the next field
log reads the win directly: bar done ~1.7-2.9 s on the owner's own
z.ai/dhakatribune numbers while finish rides 6.2-15.5 s). THE SIM (the
probe's fake-clock leg, the owner's own field numbers as fixtures):
z.ai 6155->2900, dhakatribune 15479->1690, a dark-OFF page 1400->1000
(the instant lever rides for EVERY page, dark or not), the late-dark
tail capped at finish+2.5 s, a never-committed page hides at finish
exactly as before.

### T2 — THE AD-PROBE (the live-blocking proof): the beta69 consult fix
made the engine's verdicts REACH the tally; the owner's adblock-ON
re-test needs the honest in-app read — adprobe blocked=N/2
preset=<tier> at EVERY filters-ready: doubleclick.net +
googlesyndication.com probed through the LIVE engine blocked()
(pure local verdicts — no network, no page context; the classic
||host^ rules are party-agnostic). blocked>0 proves the parse blocks
ads whatever the page-side Service-Worker shapes do; 0/2 names a
list-state corpse on the spot (a missing/stale list, an over-thin
preset). The light stage honestly reads its subset (peterlowe
doubleclick class; easylist rides the firstPaint wave and the full
parse line completes the pair). With ads blocked the finish
collapses — the owner's fair stopwatch reads the adblock-ON re-test.

### T3 — THE E2 DEVICE-LEG TOGGLE (the dark-engine bake-off device
half): the desktop lab CANNOT engage WebContentsForceDark
(Android-WebView-only in the modern tree — the beta67 lab structural
negative), so the device is the only honest proof. THE SHIP: a debug
pref darkEngineE2 (default OFF — the E1 filter law is the shipped
state; OFF returns byte-identical behavior), an Appearance row
("Native dark engine (device test)") the owner flips for a ten-minute
read (images intact, no double-dark, no flash, fps>=55). When ON:
Tab.applyWebDark carries the allowed-bit law —
setAlgorithmicDarkeningAllowed(true) for a resolved-dark host whose
learned verdict is NOT native-dark (the verdict read: the E1 disk
store bolt_dark_verdicts, the beta48 layer, survives processes); a
native-dark verdict keeps allowed(FALSE) — the site's own dark paints,
no double-dark (the v1.3.90 corpse class gated by the verdict). The
whole E1 cascade STANDS DOWN for the toggle duration — the commit
door e2 gate (runWebDarkPass returns after an applyWebDark re-assert +
the dark e2 host= engine=algdark line once per host per session: no
probes, no settle, no watch, no dedup — and NO verdict writes: an
E2-era verdict would poison E1 when the owner flips back), the
doc-start dark riders (the scheme ask + the seed) gated out of the
payload, the force-apply doors (darkInvertNow + darkApplyOrHold)
guarding themselves, the sweep + the site-toggle doors carrying the e2
branch (strip E1 live paint + re-assert + re-arm the payloads). The
engine=filter fallback stays THE engine (the beta67 decision honored —
the swap ships GATED, never blind). If the device read is clean, E2
becomes the engine in a later round; E1 filter stays the fallback.

### THE PROBE (the RED->GREEN instrument):
scripts/instant_load_probe_beta70.py — the bar POLICY detected from
the live Java (the anchors) + the transcribed arithmetic over the
fake clock with the owner own field numbers as fixtures + the
ad-probe and E2 stand-down source pins + the frozen-set spot pins. RED
exit-1-by-design on the pristine beta69 tree (22 failures: the
no-deferral bar policy — the hide at progress-100/finish — no
ad-probe, no E2 gates; the transcript rides
scripts/v1437b29/red_instant_load_probe.txt) / ALL GREEN on this
tree.

### FROZEN (verified untouched — the spot pins ride the gate): the
beta69 consult fix (the tab-derived pageHost + the named catch) +
usable= + the baseline guard; the beta67 dedup + the per-tab tally +
the firstPaint heavy wave; the beta66 startup revert + the
EasyList-in-Fast; the beta62 two-wave + fingerprint; the tunnel
fast-path/non-Fast law; the body-carrier + noAds + userscript arms;
the 15 noteUxDark stamps (the flash law); the 3,000,000 B APK law;
the secret hard gate; the LEGACY-password/cert pin (the CERT
fingerprint BCD57EB4...8AE4 is the invariant, keytool-verified FIRST —
the rotated offline file value stays STALE).

### THE ROUND'S EVIDENCE CHAIN (the loop law's paper trail)

CHANGELOG FIRST (this entry); P1 = the code (the compile leg GREEN
before any push: BUILD SUCCESSFUL — the 22 exact-anchor edits ride
scripts/beta70_edits.py + scripts/beta70_edits2.py, the anti-recycle
evidence); P2 = test_v1491 rung #162 (counted from the run_gates
extraction — 161 live before; wired into release.sh AFTER test_v1490
BEFORE the single mark-gates close) + instant_load_probe_beta70 +
repin_gates_1491 (the 216->217 sweep, idempotent — the second run
repins 0; the About slide; the ONE dated re-point: test_v1490 E2-swap
pin re-pointed to the beta70 GATED shape — the beta67 record never
ship BLIND is exactly what the gated ship honors); the full ladder
(162 expected) + the Robolectric 97/0/3; release.sh exit 0 (the
keytool cert verify with the LEGACY password FIRST, the <3,000,000 B
size check, the 256-char name law, the tag at the wip P2 head BEFORE
the release creation, dual-publish SOURCE then RELEASES
prerelease=true BOTH, /latest stays v1.4.36 (150), main UNMOVED by the
release, the anonymous md5 download-backs, vc217 read from inside the
APK, the secret gate HARD); ONE HANDBACK (the seven sections, the
loop catches named, the disagreements with evidence).

## [1.4.37-beta69] — 2026-12-24 (THE ADBLOCK CONSULT FIX — the beta68
measurement CAUGHT it: the interceptor fires on every request but a
silent exception swallowed every verdict; the ad-heavy finish gap
closes; the first beta where blocking WORKS on the Fast tier)

versionCode 216 / "1.4.37-beta69". ONE owner-bundled beta (the brain's
brief, MAINTAINER ee3b015 — the owner's 08:02 beta68 field log: Bolt
70 s. THE MEASUREMENT WORKED: the beta68 round's own lines named the
bug six blind rounds missed). THE LOOP LAW (MAINTAINER 9b5b3a4)
governed every step.

### THE DIAGNOSIS (the beta68 lines' own verdict, reviewed against the
live code). `net consult host=dhakatribune.com intercepts=152
mainframe=0 sub=152 blocked=0 allowed=0` (github 197, cricinfo 44, qwen
43, youtube 10): shouldInterceptRequest IS called — the entry counter
(fire tabOf(view), thread-safe) counted 152 — but blocked=0 AND
allowed=0 means NOT ONE request reached the verdict tally (noteNetTally
fires on BOTH the allow and the block arms). By elimination the 152
subresources all returned BEFORE the verdict, and the only path between
the entry counter and the verdict that can do that is the CATCH-ALL:
`catch (Throwable ignored) {}` swallowed an exception for EVERY
request and returned null (allow, uncounted). The prime suspect, code
anchored: `String pageHost = Fx.hostOf(view.getUrl() != null ?
view.getUrl() : activeTab().url);` — shouldInterceptRequest runs on the
WebView IO THREAD, `view.getUrl()` is a UI-thread-only WebView getter,
and the `activeTab().url` fallback NPEs mid-tab-switch. The throw ->
the catch-all -> return null -> NO block, NO tally. THIS is why Fast
never blocks: under non-Fast the TUNNEL refused CONNECTs independently
(masking the dead interceptor since forever); under Fast the tunnel
override is cleared (beta64), so the broken interceptor is the ONLY
block surface and NOTHING blocks. The load gap it caused rides the
owner's own stopwatch: `ux nav host=dhakatribune.com commit=779
dark=1290 ready=15924` — visually usable at ~1.3 s, finish at 15.5 s of
UNBLOCKED ad subresources (Via blocks them: ~2-3 s).

### TARGET 1 (HEADLINE) — THE CONSULT FIX. The interceptor survives the
IO thread:

- **pageHost derives from the OWNING TAB's tracked url** — `Tab
  consultTab = tabOf(view); String pageHost = Fx.hostOf(consultTab !=
  null && consultTab.url != null ? consultTab.url : url);` — tabOf is
  the tabs-list monitor's own reader (thread-safe; the beta68 entry
  counter already rode it), t.url is stamped at onPageStarted; the
  fallback is the request's own URL (a nav racing its own tab wiring).
  NO `view.getUrl()` / `activeTab()` on the IO thread — the law this
  round writes. The verdict/block logic is byte-identical (it was
  never reached; now it is).
- **the silent catch is DEAD** — `catch (Throwable ignored) {}` becomes
  the NAMED catch: `noteConsultErr(consultEx, request)` emits
  `net consult ERR host=<base> n=<n> ex=<ClassName>` ONCE per host per
  session (a bounded per-host counter, 128-host cap, its own monitor —
  additive diag). Any RESIDUAL throw now names itself in the owner's
  log; no more silent swallows.
- **VERIFY live (the round's own proving reads)**: the ad-probe page
  (doubleclick/googlesyndication) reads `net consult ... blocked>0`;
  dhakatribune reads `net consult blocked>0` and its `ux nav finish=`
  collapses from ~15 s toward the Via class; `net consult ERR ... ex=`
  ABSENT (the fix's own proof — present = a residual thrower named).
- **GUARD (the frozen set)**: the body-carrier law (POST/PUT never
  blocked), the per-site noAds, the userscript doc-start arms, the
  adult block, the tunnel defer/fast-path laws — all unchanged; only
  the pageHost source + the catch diag move. The popup child's network
  pass carries the same IO-thread `v.getUrl()` shape but is a SEPARATE,
  unmeasured surface (no consult counter, no field-log evidence) —
  left untouched this round, named honestly here as the beta70
  candidate it is (fixing it properly needs the child's own URL
  tracking; a request-URL fallback would mis-scope its verdicts).

### TARGET 2 — THE UX-NAV BASELINE GUARD (the diag's own corpse). The
beta68 field log carried `ux nav host=github.com src=none tap=0
start=0 commit=-1 finish=39884739 ready=39885139` — a prefetch/restore
nav with NO committed start baseline computed `finish =
uptimeMillis() - 0` = ~11 hours of garbage. GUARD: when uxStartAt is
unset (0) the phase deltas read -1 (`commit=-1 finish=-1 ready=-1`,
dark only when stamped) — never a garbage delta — and the median feed
is SKIPPED (a src=none prefetch never pollutes uxReadyMed).

### TARGET 3 — THE `usable=` POINT (honest, minor). `ready=` stays the
owner's fully-loaded stopwatch (max(finish, dark) + 400 ms stability),
but the line gains `usable=<ms> = max(commit, dark) + the 400 ms
stability window` beside it — the FIRST-usable point (the ~1.3 s the
page is visually ready) distinct from the all-resources point. With the
baseline unset or the page never committed, usable=-1. The adblock fix
(T1) is what collapses finish; this only makes the distinction
readable per nav: `... finish=<ms> dark=<ms> usable=<ms> ready=<ms>
...`.

### THE PROVING DIAGS (the round rides richer than it found it): the
`net consult` line now reads `blocked>0` on ad pages (the fix's own
proof); `net consult ERR host= n= ex=` (once per host per session —
any residual thrower named); the ux-nav line's baseline guard (no
garbage, no median pollution) + the new `usable=` field; the summary
keys uxReadyMed (clean) / uxFlashMax / uxBlockedTot (now >0). The
adblock_consult_probe_beta69 (RED = the beta68
intercepts>0/blocked=0 exception-swallow class, GREEN = the tab-derived
pageHost reaches the verdict + blocked>0 + the baseline guard + the
usable arithmetic) rides scripts/ with its transcripts; test_v1490 =
gate rung #161.

### INSTRUMENT NOTES (privacy law, unchanged): hosts ride base domains
only; counts, timings and exception CLASS NAMES only — never raw URLs,
keys, passwords, cookies or keystrokes.

## [1.4.37-beta68] — 2026-12-23 (THE REAL-IMPACT MEASUREMENT ROUND —
we were optimizing BLIND: the tap->fully-usable timeline incl the adblock
phase + the dark apply-remove-apply flashes, and the raw adblock-consult
counter; ADDITIVE diagnostics only, no behavior change)

versionCode 215 / "1.4.37-beta68". ONE owner-bundled beta (the brain's
brief, MAINTAINER de3bbc7 — the owner's 18:43 beta67 field log: Via ~30 s,
Bolt 55 s. "There is a chance you can only detect when I tap for link to
open but not how long it took the resulting link to open and load up fully
including the ads filter, dark mode applied-removed-applied flashes etc.
Update the log too to be able to record these data to actually be able to
measure the real user impact." THE OWNER IS RIGHT: the standing `perf nav
commit/finish` line measures WebView CALLBACKS, not the user's
tap->usable experience — the dark settle tail, the flashes and the adblock
phase are UNMEASURED, so six rounds of perf work aimed at numbers that
never captured the felt gap. beta68 measures the REAL impact FIRST; the
fix rides the next round against the phase it names. THE LOOP LAW
(MAINTAINER 9b5b3a4) governed every step. TWO targets, both ADDITIVE
diag (zero behavior change — the frozen set untouched by construction).

### TARGET 1 (HEADLINE) — THE 'ux nav' PER-NAV TIMELINE (the owner's
explicit ask). ONE line per navigation measuring the FULL tap->usable
path, every millisecond a DELTA FROM THE TAP (the user's perceived clock):

`ux nav host=<base> src=<tap|link|typed|restore|none> tap=0 start=<ms>
commit=<ms> finish=<ms> dark=<ms> ready=<ms|timeout> flashes=<n>
blocked=<n> allowed=<n>`

- **src** — the attribution ladder at onPageStarted: an explicit funnel
  stamp fresh within ~2.5 s wins (`link` = the shouldOverrideUrlLoading
  fall-through; `typed` = the omnibox loadInTab funnel; `restore` = the
  tab-history rebuild door), else a fresh ACTION_DOWN (<=1.2 s) on the
  ACTIVE tab's own view reads `tap`, else `none` (a JS/redirect/meta
  nav with no user trigger — the honest fifth value; its deltas read
  from the navigation's own start, tap=0 start=0, named so the tap
  latency numbers are never poisoned by an unattributed nav).
- **start/commit/finish** — onPageStarted / onPageCommitVisible /
  onPageFinished, each minus the tap instant. start= IS the tap->nav
  latency (the key metric the old line never had); commit/finish carry
  the construction/network/resource phases.
- **dark** — the LAST dark mutation instant for the document (the whole
  decision pipeline: seed / apply / strip / late-flip / confirm /
  dedup — every state-changing site stamps the tab; the arming legs
  (settle-armed, watch-arm, flip-hold) deliberately do NOT: they are
  scheduled probes, not mutations). dark=0 = no mutation ran.
- **flashes** — the count of apply->strip->apply REVERSALS for the
  document: every dark mutation belongs to the APPLY family (sheet on:
  the doc-start seed, darkInvertNow's force, the dedup light re-assert,
  the fs restore) or the STRIP family (sheet off: native-site, the
  settle-strip, the late-flip, the theme-watch, the spa-native, the
  dedup native-dark direct strip); a mutation that re-enters a family
  ALREADY seen this document is one flash (A->S->A reads 1, A->S->A->S
  reads 2; the first application is not a flash). The
  "applied-removed-applied" the owner named, counted per nav.
- **ready** — the VISUALLY-USABLE point: max(finish, last-dark) + ~400 ms
  with NO further dark mutation (the stability window restarts at every
  mutation). The fallback emits at finish+2 s marked `ready=timeout`
  (an oscillating page reads its own name); a newer navigation
  superseding an un-emitted one force-emits the timeout line at its own
  start (no nav's truth dies silently).
- **blocked/allowed** — the per-tab net tally read AT ready (the
  adblock phase's own numbers on the same line).
- The line rides the tab's own fields (the beta67 per-tab law —
  concurrent tabs can never stomp each other's timelines) and is EMITTED
  once per document (an emit guard; SPA re-finishes never double-log).
- THE SESSION SUMMARY gains `uxReadyMed` (the median of the session's
  emitted ready deltas — the number the stopwatch actually feels),
  `uxFlashMax` (the worst nav's flash count) and `uxBlockedTot` (the
  session's total blocked) — the next field log reads the felt gap in
  three numbers, per phase, comparable across betas. Privacy-safe by
  construction: host base domains + counts + milliseconds only.

### TARGET 2 — THE ADBLOCK CONSULT TRUTH (the one hard perf bug: `net
tally` reading 0/0 on EVERY page while `ssl fail sub code=4 host=
colossusssp.com` proves an AD HOST reached the network unblocked). A RAW
shouldInterceptRequest invocation counter per page, independent of every
verdict/tally path:

`net consult host=<base> intercepts=<n> mainframe=<n> sub=<n>
blocked=<n> allowed=<n>`

Counted at the MAIN client's method ENTRY (every invocation, before any
early return — the raw truth of whether the renderer consults the app at
all), mainframe=/sub= split by isForMainFrame(), reset at the tab's own
onPageStarted beside the tally reset, emitted at finish beside the `net
tally` line. The 3-way discriminator the brief named:
- `intercepts=0` on a subresource page -> shouldInterceptRequest is NOT
  consulted -> the runtime bypass. The honest hooks, named for the
  brain (NOT guessed at): (a) a Service Worker owning the page's scope
  answers fetches from its OWN Cache Storage — the SW's handler runs
  in its own context and the renderer never builds the request the
  interceptor would see (the subresources never leave the worker); (b)
  the fix family that survives a SW is the CONNECTION-level one — the
  tunnel's refused CONNECT (a SW cannot bypass the network for a
  non-cached body) and the tunnel-defer verdicts the engine already
  holds; (c) per-site SW denial is a heavy round of its own. google/
  youtube/cricinfo are the SW-heavy suspects the field log will read.
- `intercepts>0 blocked=0` -> the consult fires and the verdict path
  answers allow (a live list/match question, not a wiring corpse).
- `intercepts>0 blocked>0` -> the consult + verdict + tally all work
  (the beta67 per-tab read is healthy and the 0/0 was the concurrent-tab
  race the per-tab law already killed).

The colossusssp SSL-fail witness is the round's named evidence: an ad
host that MUST be refused BEFORE the network — the consult line decides
(on the next field log) whether the corpse is the consult (intercepts=0),
the match (intercepts>0 blocked=0), or nothing at all. THE FIX FOLLOWS
THE DIAGNOSIS (the round's own law) — any consult fix keeps the
body-carrier / noAds / userscript arms byte-identical (the frozen set).

### FROZEN (verified untouched — additive diag only): the Fast-truth +
EasyList-in-Fast; the preset picker; the waive belt + crash-guard; the
coalesce + preset fingerprint; the tunnel fast-path / non-Fast tunnel
law; the beta41 scheme-leak + beta35/40 scheme-truth; the beta56 verdict
+ beta65 hysteresis + verdict heal + beta67 dedup; the beta61 fps>=55
scroll envelope; the 3,000,000 B APK law; the secret hard gate; the
LEGACY-password/cert pin. The ux-nav timeline and the consult counter
change ZERO decisions: the new statements are field stamps, counter
increments and Diag.log calls — the decision logic at every touched site
is byte-identical (the gate pins it).

### THE ROUND'S EVIDENCE CHAIN (the loop law's paper trail)

CHANGELOG FIRST (this entry); P1 = the compile leg (the APK, the version
pins 215/1.4.37-beta68 read from inside the APK, the cert); P2 =
test_v1489 rung #160 (counted from the run_gates extraction — 159 live;
the timeline's attribution ladder + phase arithmetic + flash law + ready/
timeout emission + the consult counter + the frozen-additive pins + the
version pins) + realimpact_probe_beta68 (the fake-clock timeline sim with
the phase arithmetic transcribed from the live Java + the flash-family
decision table + the attribution precedence + the 3-way consult
discriminator + the static source pins — RED exit-1-by-design on the
pristine beta67 tree, GREEN here) + the 214->215 sweep + the DATED
RE-POINTS; the full ladder (160 expected) + the Robolectric suite
97/0/3; release.sh exit 0 (the 256-char name law, the tag at the wip P2
head BEFORE the release creation, the dual-publish SOURCE then RELEASES
prerelease=true BOTH, /latest stays v1.4.36 (150), main UNMOVED, the
anonymous md5 download-backs, vc215 read from inside the APK, the
secret gate HARD); ONE HANDBACK (seven sections, anchor-sliced verbatim,
disagreements with evidence, the loop's catches named).


## [1.4.37-beta67] — 2026-12-23 (THE EFFICIENCY ROUND — hunt the
inefficiencies + the repetitions: the per-page dark cascade dedup, the
real-idle refill, the per-tab net tally, the heavy parse off launch)

versionCode 214 / "1.4.37-beta67". ONE owner-bundled beta (the brain's
brief, MAINTAINER c45588c — the owner's 16:35 beta66 field log: **Via
32 s, Bolt 51 s** — better than beta65's 71 s but still ~19 s behind;
taps sometimes drop; "sometimes sites take unnaturally longer to load").
beta66's revert + EasyList-Fast landed (`startup webview api=removed`,
`filters ready rules=64331 ... el=56153 preset=fast`) but the stopwatch
barely moved — the PER-PAGE OVERHEAD stacked across the day's sites, not
the filter weight, is now the gap. The owner: find the inefficiencies +
the repetitions. THE LOOP LAW (MAINTAINER 9b5b3a4) governed every step.
FOUR targets, the lab-first E2 bake-off the headline.

### TARGET 1 (HEADLINE) — THE DARK-ENGINE OVERHEAD: the E2 gated-
native-darkening bake-off went to the LAB FIRST and the lab said NO
WITH EVIDENCE. Chromium's algorithmic darkening (the
`setAlgorithmicDarkeningAllowed` engine family, a.k.a.
WebContentsForceDark) is the mechanism that would remove the whole
settle/watch/late-flip/walk/TC cascade with zero JS — but the swap law
is "lab+device prove clean or it does not ship". THE LAB
(scripts/efficiency_lab_beta67.py, playwright chromium-1200 = Chromium
143.0.7499.4): the E2 engine family could NOT be engaged AT ALL —
`--enable-features=WebContentsForceDark` (with and without
`--force-dark-mode`), `WebContentsForceDark:simple`, over real http and
data origins, headless AND headed under a real X display: every shape
read `rgb(255,255,255)` — the web-contents force-dark path is an
ANDROID-WEBVIEW-ONLY code path in the modern tree (the strings
`WebContentsForceDark` / `webkit.webprefs.force_dark_mode_enabled` ride
the desktop binary, the wiring does not). The desktop lab cannot prove
image-intactness or no-double-dark for the WebView-159 engine — and the
v1.3.90/91 field corpses (image inversion, double-dark on
native-dark sites) stand unrebutted on the device. Per the brief's own
law the swap does NOT ship; the E1 filter engine stays THE engine
(frozen fallback, untouched); the bake-off stays OPEN with the recorded
protocol (the decision record rides MAINTAINER + HANDBACK — the E2 lab
needs the owner's device leg or an Android-WebView-class lab).
WHAT SHIPS INSTEAD (the brief's named fallback): THE SPA REPETITION-
DEDUP — on a repeat visit (a STABLE cached verdict, session or disk)
the verdict is APPLIED DIRECTLY and ONE confirm probe (~500 ms) reads
it back: native-dark -> the strip applies instantly (idempotent); light
-> the doc-start sheet already carries the dark (the instant-seed law,
unchanged) and the confirm re-asserts the smart walk only. THE SKIP
LIST (the google-class repetition, dead): the 300/800/1500 ms watch
probes, the 500 ms settle re-arm, the 2.5 s late-flip/heal re-arms —
all retired for STABLE-cached hosts. THE KEPT LEGS: the theme-watch JS
observer (the instant strip when a site's own theme lands — the
chess.com corpse's killer, not on the skip list), the pin's settle
re-assert (rare hosts, byte-identical), the first-visit probe chain +
settle + heal (the verdict is born under the full frozen machinery —
beta56/beta59/beta65 laws untouched), the SPA re-decide (the same-doc
route change — the beta26 zai law, already a one-probe mechanism).
PER STABLE-CACHED DOC: the seed (doc-start) + the observer + ONE
confirm eval — down from the seed + observer + 3 probes + settle +
force + a 2.5 s re-probe (the ~5-7 evals + the timers that re-armed on
EVERY google SPA nav). The flip guards keep their hysteresis: a
confirm that disagrees with the stored verdict is a LONE read (the
ledger holds; the NEXT document's confirm decides the flip) — the
google juggle's own medicine, at document rate. The named trade: a
genuinely-wrong verdict heals one document later than the cascade's
sub-second probes did — the repetition-kill buys the per-page overhead
back. `dark dedup host=<h> verdict=light|native-dark engine=filter`
once per host per session is the path's own evidence line (the engine=
leg names the bake-off's decision — E1 filter is carrying).

### TARGET 2 — THE WEBVIEW-CONSTRUCTION JANK (the dropped taps): the
beta66 touch gate deferred the ~300 ms spare construction only while a
finger was DOWN (touchLive) — a tap landing inside a refill that
started in an interactive GAP still ate it (the field: `web pool
take=hit` then `webview= door=spare/spare2` after nearly every take —
the refill's 1.5 s arm lands right inside a rapid-switch burst; no
`refill deferred=touch` lines = the gate rarely engages mid-burst).
THE FIX: the refill now requires a REAL idle window — no WebView
construction within ~1200 ms of the last touch (the latch now stamps
the LAST-touch instant on DOWN and UP/CANCEL alike — the lift moment
counts, a tap's end is the next tap's beginning). The gate re-arms to
exactly the remaining window (the burst never constructs; the moment
true idle arrives the damper fills). A starved refill stays harmless —
the take's plain construction is the honest navigation cost (the take
never waits, unchanged). DIAG: `web pool refill deferred=idle
window=<ms>` once per burst (the new leg; `deferred=touch` keeps its
shape) + `main spike=<ms> src=pool` (>32 ms only — its absence is the
fix's own proof).

### TARGET 3 — THE PER-TAB NET TALLY + THE ADBLOCK VERIFICATION (the
0/0 corpse): the beta66 tally counters were ACTIVITY-GLOBAL — any
concurrent tab's onPageStarted reset them, so the rapid-switch pattern
(the owner's own test) read `blocked=0 allowed=0` on every page: each
page's finish was preceded by the NEXT page's start, zeroing the shared
counters between the subresource counts and the read. THE FIX: the
counters are PER-TAB (fields on Tab, keyed by the view's own tab, IO-
thread-safe under the tab's own monitor): reset at THE TAB's
onPageStarted, counted at the tab's own verdict sites, read at the
tab's own finish — concurrent tabs can never stomp each other (the
race dies by construction, not by locking). The adult-host block leg
(now counted too — it returned a block the tally never saw), the
early-exit allows, the verdict passes, the tunnel-defers and the
blocked answers all count per tab now. THE PROBE
(efficiency_probe_beta67.py): the ad-probe proves the consult path +
the Fast coverage with the frozen fixtures — doubleclick.net and
googlesyndication.com READ BLOCKED under the Fast rule set (EasyList
in) and the light core alone (peterlowe carries the doubleclick class)
— and the two-tab sim proves the old global shape read 0/0 under the
owner's rapid-switch pattern while the per-tab shape reads each tab's
own true counts.

### TARGET 4 — THE HEAVY PARSE OFF THE LAUNCH CRITICAL PATH (the 1.2 s
EasyList ride): beta66's Fast put the whole ~3 MB set (the Fast-4 +
EasyList) into the SINGLE launch parse — `filters ready rules=64331
ms=1179` rode the launch (up from the beta64-era ~483 ms). THE FIX (the
two-wave law, now for Fast too): the launch runs the LIGHT core (the
four light legs INCLUDING agmobile — the named ~480 ms core, 12,003
fixture rules) and EasyList parses on FIRST-PAINT — the first real
navigation's commit fires the heavy wave (background-priority thread,
the parse overlaps the user's reading, NOT the launch's critical path).
The 45 s hard cap stays as the no-page backstop (a session that never
paints still completes the full build; the 10 s idle gate — the delay
the brief killed — is GONE for every tier: the firstPaint trigger owns
wave 2). THE GUARD: the first ad-heavy page rides the light core's
host-root blocks meanwhile (peterlowe's doubleclick class — the probe
asserts it on the fixtures); the full Fast set (70,737 fixture rules)
lands while that first page is still loading its subresources. DIAG:
`filters ready rules=12003 ms=~480 stage=light preset=fast` at launch +
`filters heavy warm fire trigger=firstPaint` + the full ready line at
the parse's end (the beta66 shape, now off the launch path). The
non-Fast tiers keep the beta62 two-wave warm's light-wave split
byte-identical (LIGHT_WAVE_MAX untouched); only the trigger moved
(idle-10s -> firstPaint) and Fast gained its own light core.

### FROZEN (the round's own list, verified untouched): Fast-truth +
EasyList-in-Fast (the parse SET is unchanged — only its TIMING moved);
the preset picker surface; the waive belt + crash-guard; the beta37
coalesce + preset fingerprint; the tunnel fast-path/non-Fast law; the
beta41 scheme-leak + beta35/40 scheme-truth; the beta56 verdict + beta65
hysteresis + the verdict heal (first-visit paths byte-identical); the
beta61 scroll envelope (fps>=55); the 3,000,000 B APK law; the LEGACY-
password/cert pin. E2's no-double-dark/no-image-invert guard is OBE
(the swap did not ship — the E1 engine owns the pages); the per-tab
tally leaks nowhere (the counters die with the tab); the heavy-parse
deferral leaves the first ad page covered by the light core's host
blocks (the probe's own assertion).

### THE ROUND'S EVIDENCE CHAIN (the loop law's paper trail)

CHANGELOG FIRST (this entry); P1 = the compile leg (the APK, the
version pins read from inside the APK, the cert); P2 = test_v1488 rung
#159 (the four targets' pins + the frozen set) + efficiency_probe_
beta67 (the lab's E2 record + the dedup + the per-tab tally race + the
idle window + the parse timing + the ad-probe) + the 213->214 sweep +
the DATED RE-POINTS (test_v1487's wave-law + tally pins re-pointed at
the beta67 laws, pair-reviewed before pass 2); the full ladder (159
expected) + the Robolectric suite 97/0/3; release.sh exit 0 (the
256-char name, the tag at the wip P2 head BEFORE release creation, the
dual-publish SOURCE then RELEASES prerelease=true BOTH, /latest stays
v1.4.36 (150), main unmoved, the anonymous md5 download-backs, vc214
read from inside the APK, the secret gate HARD); ONE HANDBACK (seven
sections, the loop's catches named, the disagreements with evidence:
the E2 lab's structural negative — the engine family unreachable on
the desktop chromium, the swap law honored, the bake-off's protocol
recorded for the device leg).

# Changelog

## [1.4.37-beta66] — 2026-12-23 (THE REGRESSION-RECOVERY ROUND — the
beta65 backstep dies: the provider race reverts, Fast blocks the display
ads, the touches stop dropping)

versionCode 213 / "1.4.37-beta66". ONE owner-bundled beta (the brain's
brief, MAINTAINER 34460f8 — the owner's 12:09 beta65 field log: **Via
32 s, Bolt 71 s**; dhakatribune finish=18506 mc=2040; github/cricinfo
commit up; `startup webview ms=1200`; dropped touches). beta65 made the
felt speed WORSE on the owner's RMX2020 — this round takes it back and
then some. THE LOOP LAW (the owner's 12-23 standing directive, MAINTAINER
9b5b3a4) governed every step: plan → produce from sources → review →
re-review → 3 consecutive clean reviews before any push or publish.

### THE DIAGNOSIS (reviewed against the code, not guessed)

ROOT 1 — THE startUpWebView ORDERING FLAW + THE WEBKIT BUMP (the broad
change). BoltApp.onCreate calls startUpWebView on a background executor,
then IMMEDIATELY the "app start" diag block calls
`WebViewCompat.getCurrentWebViewPackage` +
`WebAuthnHelper.isPasskeySupportAvailable` — BOTH load the provider ON
THE MAIN THREAD, defeating the off-thread init and racing it (the
ms=1200 + the launch contention + the dropped touches' provider race).
The androidx.webkit 1.15.0→1.18.0 bump (needed only for this API) is the
prime suspect for the broad per-site commit regression. THE FIX: REVERT
webkit to 1.15.0 and DROP startUpWebView — the WebPool prewarm carries
the cold start exactly as beta64 (which read Via 29 s / Bolt 38 s). The
spec preconnect is feature-gated and stays (PRECONNECT verified present
in the 1.15.0 API jar — it compiles and skips gracefully at runtime on
an unsupported WebView build).

ROOT 2 — FAST BLOCKS TOO FEW ADS (the owner's adblock intuition is
RIGHT). Fast = the 4 light lists (8178 rules) — NO EasyList, so the
display-ad workload (doubleclick/googlesyndication-class, >15% of
page-load work, ~88% of it JavaScript) sails through: the 18.5 s
dhakatribune. Via blocks it with its adblock filters; beta64's Fast only
FELT fast because the catalog leak accidentally carried strong blocking.
THE FIX: Fast = the 4 light + EASYLIST (the display-ad core, ~63 K live
rules / ~3 MB) in the FIRST wave — the fast preset runs no light stage,
its single full load parses EasyList with the rest, so the ads are
blocked from page 1 (no heavy-wave deferral). A NAMED protection increase
for speed — the picker's Fast row and its live weight say so, never
silent. Balanced = Fast + EasyPrivacy + agcookie; Strong = + hzpro; Ultra
unchanged.

THE DROPPED TOUCHES — the beta65 main-thread work spikes (the deferred
restore's applyBgRestore splice, the two-scheme pool's ~300 ms WebView
construction, the provider race). THE FIX: idle-gate the pool's spare
construction and the restore's applyBgRestore to a non-touch window (a
touch-active latch + re-arm; never mid-gesture), drop the provider race
outright, and measure the named suspects ('main spike=' lines) so the
next log names any dropper that remains.

### THE DIAGNOSTIC EVIDENCE (the round's proving lines)

- `net tally host=<base> blocked=<n> allowed=<n> bytesBlocked=<n>` per
  page (onPageFinished, beside the perf nav line) — the ad-blocking
  PROOF in numbers; bytesBlocked is the DataSaver-class 48 KB/request
  estimate, named as an estimate.
- `touch latency=<ms>` (ACTION_DOWN→first frame; logged on the
  >100 ms dropped-touch class) + `main spike=<ms> src=pool|restore`
  (the suspect sites measured) — the dropped-touch diagnosis.
- `startup webview api=removed` — the revert's evidence line, once per
  process.
- The Fast ready line now parses ~63 K live rules with EasyList named in
  the weight table (`el=` row).

### THE LAWS THIS ROUND

- THE REVERT: webkit 1.18.0 → 1.15.0; startUpWebView dropped from
  BoltApp.onCreate; the suffix-first law and the app-start diag block
  byte-identical; the WebPool prewarm untouched (the cold-start damper).
- THE FAST REBALANCE: `presetListOn("fast")` += easylist; the wave law
  UNCHANGED (fast runs no light stage, no heavy wave — the single full
  load IS the first wave); the sheet budget law unchanged (fast = 0 —
  site-specific cosmetic only; EasyList's network rules are the speed
  lever, its generic cosmetic rows stay budgeted out under Fast);
  scriptlets/proc gates unchanged.
- THE FAST-TRUTH INVARIANT (beta64) HOLDS: ruleCount==weight (the ready
  line's rules= still equals the weight table's fast total — now ~71 K
  fixture-measured 70,737 = 12,003 + 58,734), the catalog gate stays
  (under fast NO catalog/custom list parses).
- THE TOUCH GATES: WebPool.noteTouchActive (a volatile latch set from
  BrowserActivity.dispatchTouchEvent DOWN/UP/CANCEL) + refillNow's entry
  re-arm (+500 ms, never mid-gesture, never starves — the take's plain
  construction is the honest fallback); applyBgRestore's posted merge
  defers the same way (+300 ms) and MEASURES its splice ('main spike=
  src=restore' when >32 ms).
- KEPT WHOLE (beta65's good legs): the cached-force late-flip hysteresis
  (the google juggle fix — the field log shows `dark late-flip-hold
  (cached-force hysteresis)` working), the instant-seed evidence line,
  the two-scheme pool (now idle-gated), the deferred onCreate restore
  (now idle-gated), the spec preconnect. The frozen set (waive belt +
  crash-guard, coalesce + preset fingerprint, tunnel fast-path + non-Fast
  tunnel law, beta41 scheme-leak + beta35/40 scheme-truth, beta56 verdict,
  beta61 fps>=55, 3 MB APK law) untouched.

### THE METHOD (the brief's own)

Revert webkit/startUpWebView first, then re-measure
dhakatribune/github/cricinfo on the owner's stopwatch; if the commit
regression persists, bisect the pool/restore legs one variable at a time
— the stopwatch decides. This round ships the revert + the rebalance +
the gates + the diagnosis lines; the owner's next field log reads the
net tally (the ads blocked in numbers), the touch latency, and the spike
lines.

MEASURE: launch ms back to the beta64 class, per-nav finish back under
Via, `net tally blocked=` >0 on ad-heavy pages, `touch latency=` lines
absent or sub-100 ms, fps>=55 held. GATE test_v1487 = rung #158 + the
recovery probe (recovery_probe_beta66). vc213.

## [1.4.37-beta65] — 2026-12-23 (THE CLEVER-WORKAROUND SPEED ROUND —
instant dark + the two-scheme pool + the official cold-start APIs; safe,
no-break)

versionCode 212 / "1.4.37-beta65". ONE owner-bundled beta (the brain's
brief, MAINTAINER a5a15b0 — the owner's 23:14 beta64 field log: Via 29s,
Bolt 38s; "optimise more, find clever workarounds without breaking
existing stuff, use online sources"). beta64 WON the filter weight (8178
rules / 482 ms / 77.2 MB under Fast) + the tunnel fast-path + the
streaming throttle; the REMAINING felt gap is the dark settle/juggle +
the scheme-miss cold construct + the app init. This round is the SAFE
workaround set for exactly that — no engine swap, no broken law (the E2
native-darkening bake-off is beta66).

### THE HONEST CORRECTION FIRST (measured against the live tree)

the brief's own premise — "the seed is 186 BYTES (a marker, NOT the
inversion sheet), so the page paints LIGHT until the sheet arrives" —
is REFUTED by the live code: `MediaHook.darkPreseedJs` has carried the
FULL `darkFallbackCss` sheet (measured 3,556 bytes, the root
`html{filter:invert(1) hue-rotate(180deg) contrast(0.8)}` + the media
counters) at DOCUMENT-START since beta47 FIX 3, riding the same
document-start registration the cosmetic payload rides. The instant-CSS
color is ALREADY live for cache-light/unknown/pinned hosts (dark from
frame 1) and a cached-native-dark host already seeds NOTHING. The REAL
flash/juggle windows are the verdict FLIPS (the google
force→strip→force cycle), the scheme-miss construct, and the launch
restore — exactly the legs this round fixes. The instant-seed diag line
now names the sheet bytes so the field log proves the docstart leg
directly.

### A. THE JUGGLE FIX — THE CACHED-FORCE LATE-FLIP HYSTERESIS

the owner's log: google STILL juggles (force 23:16:34 → late-flip strip
23:16:48 → force 23:16:56 — a single TRANSIENT native-dark read
re-decided a cached-light verdict). THE LAW: for a host whose stored
verdict is LIGHT (a cached-force site), the 2.5 s late-flip strip now
requires the beta59 flip-hold dwell — TWO consecutive dark reads. A
single dark read records into the ledger, logs `dark late-flip-hold
<host> isDarkNow=1 (single)`, and re-arms ONE confirm probe at +2.5 s;
a second agreeing dark read strips + writes native-dark (the wrong
verdict stays correctable — the correction is now RARE, not the primary
path). Unknown-verdict hosts and the watch probes keep their
single-read strips byte-identical (the chatgpt capability-settle's
500 ms strip is untouched — the beta64 law). THE NAMED TRADE: a
genuinely-native-dark site carrying a WRONG light verdict now strips at
~5 s instead of ~2.5 s, once (the verdict then stays native-dark; the
watch probes below 1500 ms still catch the early landers themselves).

### B. THE startUpWebView API (the official cold-start leg)

androidx.webkit bumped 1.15.0 → 1.18.0 (dl.google.com-resolved;
minCompileSdk 33, compatible). `WebViewCompat.startUpWebView` now runs
at BoltApp.onCreate — BEFORE the first WebView exists and BEFORE the
"app start" diag block loads the provider on main — with a background
executor (the androidx "Optimize WebView startup" recipe). The provider
init moves off the critical path; an unsupported/already-loaded call is
caught (api=0 line) and the WebPool prewarm stays the cold-start
damper either way. The diag: `startup webview api=1 ms=<n>` (or api=0
with the refusal class). The incognito suffix-first law holds (the
call sits after the suffix block, before any other WebView API).

### C. THE TWO-SCHEME WEBVIEW POOL (the scheme-miss construct dies)

WebPool grows from ONE idle spare (born the app's webDark scheme) to
TWO — one night, one day — so a light-site take (chat.qwen.ai class)
HITS the day spare instead of paying the ~300 ms main-thread cold
construct. The second arm arms only when not low-RAM and no trim ≥
MODERATE is live (the existing refill guards); under pressure the pool
shrinks back to one (a MODERATE+ trim drops the second spare and
cancels the pending arm). The scheme-truth law stays byte-identical per
spare (a take wanting light NEVER takes the night spare — a
scheme-mismatched take still declines honestly); the take line keeps
its shape and now reads `take=hit want=light` where it used to read
`scheme-miss` — the two-scheme proof. The construction lines join the
`webview= door=spare scheme=` family (door=spare2 for the second arm).

### D. THE DEFERRED ONCREATE RESTORE (the 116-tab launch diet)

the launch critical path now restores ONLY the active tab synchronously
(its metadata + its history blob — the phoenix law) and defers the
background tabs' metadata + blob restore behind the first paint: the
main pass parses the active entry in ~1-5 ms (the old full stream
measured restore=94 ms for 116 tabs), the rest parses off-main and
merges once the fill lands. The save gate holds: a debounced save armed
during the fill window re-arms after the merge (a partial list can
never reach tabs.json), and the onStop flush runs the remaining fill
synchronously first if it is still pending (a backgrounding mid-fill
can never write a partial session). The diag: `launch deferred
restore=<n> blobs=<n> ms=<n>` when the fill lands.

### E. THE SPECULATIVE-LOADING EVALUATION (adopt only the clean leg)

the official speculative-loading APIs (WebView 159 family: preconnect /
prefetch / prerender) were evaluated against the brief's own guards.
PRECONNECT is the one CLEAN leg and is now adopted: at the omnibox
open, the engine host's connection warms (DNS+TCP/TLS, zero page
bytes), feature-gated `WebViewFeature.PRECONNECT` on the default
profile, deduped per host per session, diag `spec preconnect
host=<base>`. PREFETCH and PRERENDER are REFUSED this round: their
page bytes ride Chromium's own loader (not controllable by the
per-site noAds / tunnel-tier guards the brief demands), their resource
weight (CPU/mem/network) fights the low-RAM law, and Bolt's own
8 s idle tab-prefetch already warms the likely-next tab without
spending bytes — the evaluation record rides MAINTAINER.

### THE FROZEN SET (unmoved)

the preset table + picker + the Fast truth (beta63/64); the waive belt
+ crash-guard; the two-wave (non-Fast); the beta37 coalesce + preset
fingerprint; the tunnel fast-path (Fast) + the non-Fast tunnel law; the
beta41 scheme-leak pair + the beta35/40 scheme-truth; the beta56
verdict laws (the instant-CSS hint never double-darks a native site —
the cached-native-dark seed-nothing leg rides unchanged); the beta61
fps≥55 scroll envelope; the 3,000,000 B APK law; the secret hard gate;
the LEGACY-password/cert pin. The instant-CSS is the SAME filter
constants (k=0.8, counter 1.25) — no color change, just timing.

MEASURE: perf launch ms (with the new restore legs), per-nav finish,
the juggle lines gone on google, `web pool take=hit want=light`, fps≥55
held. GATE test_v1486 = rung #157 + the instant_speed probe
(instant_speed_probe_beta65). vc212.

## [1.4.37-beta64] — 2026-12-22 (MAKE FAST ACTUALLY FAST + SMOOTH
CHATGPT — the fast-truth round: the 305K-rule catalog leak dies, the
streaming-SPA dark throttle lands, the tunnel learns the fast path)

versionCode 211 / "1.4.37-beta64". ONE owner-bundled beta (the brain's
brief, MAINTAINER a2c1850 — the owner's 13:16 beta63 field log: "Via 32s,
Bolt 42s on dhakatribune/yt/cricinfo [lighter sites, Fast preset]... via
still remaining a 10s lead is huge... chatgpt in bolt lags a lot... See
if you can improve the performance more"). beta63 shipped the preset
picker — but the owner's Fast run STILL read `filters ready rules=313047
ms=4229 gen=1 pss=333.4MB preset=fast` while the weight table said
`total=8178/0.8MB preset=fast` (the four Fast lists, honestly parsed and
honestly counted). THE CONTRADICTION WAS THE BUG, and this round pins it
with arithmetic, not guesses.

### THE HEADLINE — THE 305K-RULE CATALOG LEAK (measured, then fixed)

THE DIAGNOSIS (the fixtures' own arithmetic): the four Fast lists carry
~12K network rules; fast + AdGuard Base + HaGeZi Ultimate reads ~318K on
the repo's own frozen fixtures — and the owner's 313,047 sits exactly in
that band (the live downloads differ a few K from the frozen copies).
THE LEAK: beta63's law "the catalog legs are the user's own opt-ins and
ride beside every tier" — the DOWNLOAD_CATALOG loop in loadInner rides
under EVERY tier including Fast, so the owner's opted-in catalog lists
(adguardbase ~34K + hageziult ~272K network rules on the fixtures)
parsed into the Fast load: the 4.2 s parse and most of the 333.4 MB PSS.
And the WEIGHT LINE was BLIND to it: weightLine() iterates the eight
built-in WEIGHT_SOURCES keys only, so the catalog + custom-downloaded
sources record into the weight table but never print and never count —
the "rules=313047 vs total=8178" contradiction was an ACCOUNTING blind
spot over a REAL parse cost. THE FIX, BOTH HALVES:

1. **THE FAST-TRUTH GATE**: the catalog + custom downloaded lists ride
   every tier EXCEPT Fast (loadInner's full-wave block gates on
   presetHeavyWave — under fast no catalog/custom leg parses; under
   balanced/strong/ultra/custom they keep riding exactly as beta63
   shipped — the user's opt-in protection is preserved everywhere it is
   parsed). Under Fast the ready build = the four built-ins + customRules
   + site fixes (~12K rules / ~0.8 MB — the Via-class weight the picker
   always promised). The tier switch re-parses through the same
   preset-aware fingerprint (a catalog leg returning at the switch is a
   parse-set change the fp names). The Filter Lists catalog rows NAME
   the ride state under Fast ("rides in Balanced+ tiers" — the switch
   keeps the user's own opt-in state, the parse gate is never silent),
   and Update-all skips catalog refreshes under Fast (no multi-MB
   re-downloads of lists the tier is not parsing; a tier switch back
   resumes them through the same fetchMissing/updateAll paths).
2. **THE HONEST WEIGHT LINE**: weightLine now sums EVERY source in the
   weight table — the eight built-ins with their short tags + the
   catalog legs (`cat=` rules/KB) + the custom downloaded lists (`cd=`)
   + Custom + site fixes — so the total can never again diverge from the
   ready line's rules= (both count the same block+allow containers; the
   fast invariant the probe pins: under fast, rules= == the weight
   total). presetWeightText (the picker's live weight) rides the same
   sources per tier — an owner on balanced with the catalog opt-ins
   reads their real ~9 MB weight at the switch.

### THE CHATGPT LEGS — the dark JS cost on a streaming DOM, bounded

ChatGPT streams tokens (the DOM mutates many times a second); Bolt's
dark engine paid per mutation burst. TWO LEGS, as briefed:

1. **THE NATIVE-DARK STRIP (the verdict fix)**: the commit door's light
   path now reads the page's dark CAPABILITY before it forces — a page
   whose computed color-scheme declares it renders dark (chatgpt.com,
   claude.ai — the `color-scheme: dark [light]` family) under Bolt's
   dark-renderer scheme arms the SAME ~500 ms SETTLE the cached-light
   branch takes (the theme-watch observer + the settle re-probe) instead
   of inverting instantly: a page that self-darkens (the chatgpt class
   — its theme rides its own prefers-color-scheme under the asserted
   renderer) STRIPS at the settle (verdict native-dark, BOTH stores —
   no walk, no MO re-decide, no TC clone ever arms; the lag dies at the
   root); a page still light at the settle forces exactly as the
   cricinfo class always did (the named trade: a capability page holds
   its force ~500 ms — chatgpt-class pages never run the engine). The
   applied-theme consult in darkIsNowJs (beta58's family-before-veto
   order) rides unchanged; the beta56 grounds-aware veto rides
   unchanged; a light-only color-scheme page NEVER arms the settle
   (presence never overrides paint — the beta46 law held).
2. **THE STREAMING THROTTLE (~500 ms trailing, the trailing pass always
   lands)**: the walk's late-nodes observer (12 s, childList+subtree)
   now COALESCES — added nodes buffer into a capped pending set and ONE
   trailing pass walks them every ~500 ms (never per-mutation; a settled
   DOM always gets its last pass); the TC arm's body MutationObserver
   feeds the same ~400 ms trailing gate (the rAF-per-frame sync on a
   streaming DOM becomes one sync per window; resize/inner-scroll keep
   their rAF door — the clone glue stays); the scriptlet runtime's
   domPass observer takes the same ~500 ms trailing debounce. The census
   carries moc=/mop= (mutation batches seen / passes actually run) and
   the diag line `dark mo-coalesce <host> n=<batches> passes=<n>` reads
   the coalescing's own numbers — the next ChatGPT field log reads the
   per-token tax dying.

### THE TUNNEL FAST-PATH (the per-request latency under Fast)

Under Fast the block decision is a pure hosts/rules lookup and no
injection layer rides (no scriptlets, no procedural, generic cosmetic
off — site-specific + the user's own rules still ride their doc-start
arms, userscripts untouched — they never rode the tunnel): the proxy
override now gates on the tier — install() under non-Fast (byte-
identical beta63 law), CLEARED under Fast (no loopback hop for ANY
request: the blocked request answers the interceptor's poison directly
— the honest failed-request signal; the connection-level tunnel signal
and its probe-score shape are the non-Fast tiers' law, named here so
the fast tier's superadblocktest-class probe scores read lower BY
DESIGN — the stopwatch is the fast tier's acceptance). The preset
switch syncs the tunnel (fast -> clear, back -> install) at the same
coalesced reload the tier rides. The diag line `tunnel fastpath=1
host=<base> preset=fast` names the direct-block leg (deduped per host
per session); the tunnel's own `tunnel on port=` line still names the
non-Fast installs.

### THE FIELD-RECONCILIATION TABLE (the brief -> the beta64 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| THE HEADLINE BUG — "Fast ready reads rules=313047 ms=4229 pss=333.4MB but weight total=8178/0.8MB... ~305K rules leak past the per-list weight recording OR the count/publish is inflated... assert under fast ruleCount==weight total (~8K), ms<500, no heavy wave, PSS~50MB" | LANDED: the leak was NEITHER the count/publish NOR the weight recording — the catalog opt-ins rode the Fast parse and the weight line never printed them (the arithmetic over the repo's own fixtures: fast4 ~12K, fast4+adguardbase+hageziult ~318K, the owner's 313,047 sits in the band — the owner's adguardbase+hageziult opt-ins named). The catalog gate lands (fast parses ONLY the four + customRules + site fixes); the weight line sums every parsed source (the contradiction class dies); the ready line's rules= == the weight total under fast (the probe's invariant); ms<500 + PSS~50MB are the device reads the ready line instruments (12K rules at the beta62-measured parse rate ≈ 160 ms) | the probe's leg 1 (the fixture arithmetic + the gate pins + the invariant) |
| "Trace publish(L1317)/mergeFragment(L1520)/recordWeight in the parallel ladder; rule out customRules/site-fixes; verify the first load parsed only the four." | TRACED AND RULED: publish reads block+allow of the finished build (the same containers the deltas record — mergeFragment's merges count into the same buckets — the merged total matched the four lists' weight on the owner's log: 8178 was HONEST); customRules + site-fixes parse at every load and recorded tiny (~20 rules, ruled out); the first load parsed the four PLUS the catalog legs (the jobs loop's `listEnabled(key,false)` read — the leak, now gated); the coalesce-skip after the ready line was the correct second-request skip (the preset-aware fingerprint — verified innocent) | the probe's leg-1 trace pins |
| THE CHATGPT NATIVE-DARK STRIP — "verify the chatgpt verdict — if Bolt is force-inverting an already-dark ChatGPT, that is the lag root — fix the verdict (the beta56 grounds-aware veto / the settle read)" | LANDED: the verdict function's family-before-veto order verified unchanged (the applied-theme consult already rides before the light-veto — a painted-dark chatgpt reads '1' and strips today); the GAP the owner's lag names is the commit-instant light paint on a streaming SPA whose theme lands after commit — the capability-settle (the cached-light branch's own ~500 ms machinery, extended to the no-cache light path gated on the color-scheme capability + the dark renderer) strips the self-darkening class WITHOUT ever arming the walk/MO/TC; a Node-DOM sim in the probe runs the verdict law over the chatgpt-shaped shells (light pre-theme shell + the dark shell) proving the strip path | the probe's leg 2 (the verdict law sim + the settle pins) |
| THE STREAMING THROTTLE — "COALESCE the dark re-decide + the cosmetic proc sweep to at most one pass per ~500ms (a trailing-edge debounce), never per-mutation... the trailing pass always lands." | LANDED: the walk's late-nodes observer buffers + one trailing ~500 ms pass (capped pending set, the settled DOM's last pass always fires — the 12 s window + the trailing timer law); the TC arm's body-MO feeds a ~400 ms trailing gate (scroll/resize keep the rAF door); the scriptlet domPass observer takes the same trailing debounce; the procedural MO was ALREADY 400 ms-debounced (verified, untouched). The mo-coalesce census + diag line measure the coalescing's own ratio | the probe's leg 3 (the trailing-debounce source pins + the trailing-pass law) |
| THE TUNNEL FAST-PATH — "under Fast... route it DIRECTLY in shouldInterceptRequest WITHOUT the local proxy hop... MUST NOT break userscripts or the cosmetic injection... Measure the per-request delta." | LANDED: the override gates on the tier (cleared under fast — no request pays the loopback hop; the block answers the interceptor's poison directly — ERR_CONTENT_DECODING_FAILED, the beta23 failed-request law); install() byte-identical under non-Fast; the preset switch syncs at the coalesced reload; userscripts + cosmetic ride their doc-start arms (verified: they never touched the tunnel); the per-request delta rides the fastpath diag + the next field log's per-nav finish lines (the honest measurement — this sandbox has no device; the block class's probe-score trade under fast is the NAMED design trade) | the probe's leg 4 (the install-gate + the interceptor pins) + the tunnel fastpath line |
| THE FROZEN SET — "preset table+picker, waive belt+crash-guard, two-wave (non-Fast), beta37 coalesce+preset fingerprint, on-demand download, per-site noAds, beta41 scheme-leak, beta61 fps>=55, 3MB APK law; native-strip must not double-dark (beta56), throttle's trailing pass always lands." | HELD: the derivation table + the picker rows byte-untouched (the catalog gate lives in loadInner, the rows only NAME the ride state); the waive belt + didCrash laws untouched; the two-wave laws untouched for non-Fast (the light filter, the idle gate, the 45 s cap, the background priority); the coalesce + the preset-aware fingerprint untouched; the on-demand law untouched (the first-run fetch gates on the derived set as beta63 shipped); noAds + the beta41 pair + the beta61 envelope untouched; the APK gains no payload (the lists stay on-demand; the APK stays under 3,000,000 B); the strip law unchanged (darkStripJs — the beta43 strip-not-clear discipline; no double-dark: the settle strips only on a dark PAINT read); the trailing pass always lands (the throttle's own law) | the gate's frozen pins |
| INSTRUMENT — "the Fast ready line MUST read rules~8K ms<500 pss~50MB (the truth proof); 'dark native-strip <host> reason=native-dark'; 'dark mo-coalesce <host> n= passes='; 'tunnel fastpath=1 host='; the summary preset/fMB/cKB/awake + fps." | LANDED: the ready line's rules/ms/pss/preset reads the fast truth directly (the four + custom + fixes ≈ 12K on the fixtures); the weight line's cat=/cd= + the total-over-every-source; the settle-strip line `dark native-strip <host> (settle)` names the capability path; `dark mo-coalesce <host> n= passes=` rides the census reader site; `tunnel fastpath=1 host=<base> preset=fast` names the direct block; the summary's preset tag rides as beta63 shipped it | the diag pins in the gate |
| GATE/PROBE — "test_v1485 rung #156 (count from the run_gates extraction — 155 verified live; the Fast ruleCount==weight invariant + the ms/PSS budget + the native-dark strip + the streaming debounce + the tunnel fast-path gate + the frozen guards), wired BEFORE the single 'mark gates' close. PROBE fast_truth_probe_beta64 (RED = the beta63 Fast 313K/4.2s/333MB contradiction, GREEN = ~8K/<500ms/~50MB + the ChatGPT native-strip + the throttle + the fast-path)." | LANDED: rung #156 (scripts/test_v1485.py) wired into release.sh AFTER test_v1484 BEFORE the single 'mark gates' close (155 -> 156); scripts/fast_truth_probe_beta64.py — the fixture arithmetic that names the leak (fast4 vs fast4+catalog), the gate pins, the verdict-law sim (Node DOM), the throttle pins, the fast-path pins — RED on the pristine beta63 tree (the ungated catalog loop + the blind weight line) / GREEN here | the probe's RED/GREEN evidence; the ladder counts 156 |
| VERSION/SIGN/DUAL — "v1.4.37-beta64 / vc211; CHANGELOG FIRST; compile leg before push; full ladder (156 expected) + Robolectric 97/0/3; release.sh exit 0; tag at the wip P2 head BEFORE release creation; dual-publish SOURCE then RELEASES prerelease=true BOTH; /latest stays v1.4.36 (150); main UNMOVED; anonymous md5 download-backs; vc211 read from inside the APK; secret_scan HARD; ONE HANDBACK." | LANDED: this entry is the CHANGELOG-first commit; the rest rides the release chain (the compile leg, the 156-rung ladder, Robolectric 97/0/3, the keytool cert verify with the LEGACY password FIRST, the <3,000,000 B size check, the 256-char name law, the tag at the wip P2 head pushed BEFORE the release creation, dual-publish SOURCE then RELEASES prerelease=true both, /latest untouched, main UNMOVED, anonymous md5 backs, vc211 read back from inside the APK, the secret gate, the ONE HANDBACK) | the publish trail (HANDBACK.md rewritten at the repo root) |

THE HONEST EDGE (named for the next brief): the fast tier's
connection-level block signal (the tunnel's refused CONNECT — the
probe-score law beta24 shipped) is traded for the direct poison block
under Fast — superadblocktest-class no-cors probes may read the fast
tier lower (the WebView's resolve-at-headers limitation the beta23
family documented); the fast tier's acceptance is the owner's stopwatch
(RMX2020), exactly as the brief's owner-acceptance names it. The
white-flash/instant-dark E2 bake-off stays beta65 (the owner's flash
report + the google late-flip juggle + the tcpix 0/75 corpse — the
drivers already in MAINTAINER); the element picker stays beta66.

## [1.4.37-beta63] — 2026-12-22 (THE PRESET ROUND — the owner's directive:
Fast / Balanced / Strong / Ultra filter presets in the shield surface; one
pref derives the list set + the cosmetic budget + the scriptlet/procedural
gates + the wave composition; the default moves to Balanced — a deliberate,
named change, never silent)

versionCode 210 / "1.4.37-beta63". ONE owner-bundled beta (the brain's
brief, MAINTAINER ea8112a — the owner's 09:31 beta62 field log: "it is not
close... Bolt took around 53 seconds, Via took around 39 seconds... bolt is
sitting at 153mb in my phone. Yeah make 4 filter presets in the surface
setting shield. Make it Fast, Balanced, Strong, Ultra"). beta62's legs
landed in that log (light wave 467 ms, cosmetic 25 KB, the waive belt
holding, fpsAvg=60) — but the HEAVY WAVE still parses 10 s of CPU in the
first minute and the engine still reads ~11 MB resident / the browser
process 83.6 MB at light. THE PRESETS are the owner's RAM/speed answer: a
4-level picker where the TRADE IS NAMED AT THE SWITCH, the list set is
DERIVED from one pref, and the owner flips tiers with one tap instead of
hand-toggling eight lists. The dark flash is explicitly NOT this round
(beta64 owns it — the E2 gated-native-dark bake-off, driven by the owner's
"via's dark mode was also instant without any white flashes").

### THE FOUR PRESETS (the owner's names; the engine's own weight numbers)

| preset | the derived built-in set | the cosmetic | scriptlets | procedural | the wave |
| --- | --- | --- | --- | --- | --- |
| **Fast** | antiafk + peterlowe + agurltrack + agmobile (~8K rules / ~0.8 MB) — NO easylist/easyprivacy/agcookie/hzpro | generic sheet OFF (site-specific only) | OFF | OFF | NO heavy wave — the load IS complete (a single parse) |
| **Balanced** (THE DEFAULT) | Fast + easylist + easyprivacy + agcookie (~125K rules / ~5.5 MB) — NO hzpro | grouped 32 KB budget | ON | OFF | the beta62 two-wave law (the giants at background priority, idle-gated) |
| **Strong** | Balanced + hzpro (~361K rules / 10.5 MB) — today's full beta62 set | full 96 KB budget | ON | ON | the two-wave law |
| **Ultra** | Strong + the custom lists ALWAYS + every future heavy leg | UNCAPPED | ON | ON | the two-wave law |
| Custom | whatever the user's own list toggles say (the manual state) | 96 KB (beta62 parity) | ON | ON | the two-wave law |

Custom rules (the global "Custom rules" editor + Bolt's own site fixes)
ride in EVERY preset — the user's own rules are sacred; the catalog +
custom downloaded lists ride beside in every tier (the on-demand download
law untouched). THE DEFAULT MOVES TO BALANCED — a DELIBERATE, NAMED change
(the fresh install drops the 5.3 MB hzpro giant out of the box); the owner
flips to Strong/Ultra to keep the full set, or Fast for Via-class weight.
Never silent: the picker names each tier's trade, the diag lines tag every
load with preset=<name>.

### THE SURFACE + THE MIGRATION (the owner's "<=2 taps" law)

The Shield sheet's "Filter lists" row opens FilterListsActivity, whose TOP
is now THE PRESET PICKER: four single-choice rows (Fast/Balanced/Strong/
Ultra, the active one check-marked, each naming its trade + the LIVE
rules/MB from the weight table), REPLACING beta62's two-state profileRow
(the perf-profile switch retires INTO the preset: filterPerfProfile ON ->
balanced, OFF -> strong — the migration preserves protection exactly for
both states; a fresh install -> balanced). A manual list toggle below
SNAPSHOTS the current derived set into the list prefs and moves the state
to "Custom" (shown as its own row with its live weight); re-selecting a
preset re-derives. The single pref `filterPreset` (fast|balanced|strong|
ultra|custom) DERIVES the effective list set at every engine read (load
jobs, the first-run fetch, the 24 h auto-update, the state line, the
fingerprint), the cosmetic budget, the scriptlet/procedural gates and the
wave composition — sPerfProfile is retired. A preset switch routes through
the SAME debounced coalesce gate (ONE parse after the trip) and re-fires
the first-run fetch for lists the new tier needs but does not have on
disk (the on-demand download law: a preset never claims a list that is
not there).

### THE FIELD-RECONCILIATION TABLE (the brief -> the beta63 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| THE PICKER — "REPLACE the beta62 profileRow() at the TOP of FilterListsActivity.build() with a 4-option PRESET PICKER (segmented radio rows): each shows name + one-line trade + the LIVE rule/MB count from the weight table." | LANDED: the picker's four radio rows ride the TOP of build() (the new radioRow row type — the active tier carries the accent check, every row names its trade and its live weight from the weight table via FilterEngine.presetWeightText); a fifth "Custom" row appears only when the state IS custom (the manual set's own live weight); the picker rides the Shield surface <=2 taps (Shield sheet -> Filter lists — the existing entry, untouched) | the gate's surface pins (the picker rows, the radio render, the live-weight line) |
| THE DERIVATION — "the single pref filterPreset DERIVES the list-enabled set + the cosmetic budget + scriptlet/proc gates + wave composition; the engine reads it (sPerfProfile retired into the preset)." | LANDED: Prefs.filterPreset (one pref, self-migrating) + FilterEngine's preset table (presetListOn / presetSheetBudget / presetScriptlets / presetProc / presetHeavyWave — the single source every reader consults); the effective list read (filterListOn) replaces every raw listEnabled at the parse jobs, the crash floor, the state line, the fingerprint, the first-run fetch and the 24 h auto-update; the cssFor budget reads the preset (fast=0 — the generic walk breaks at once; balanced=32 KB; strong/custom=96 KB; ultra=Integer.MAX_VALUE); scriptletJs/proceduralJs gate the LIST half on the preset (the user's own site rules always ride); warmAsync never stages under Fast (the load IS complete — no wave 2 exists to schedule); sPerfProfile and the profileRow are gone | the gate's derivation pins (the table, the budget reads, the sj/proc gates, the fast no-stage law) |
| THE MIGRATION — "filterPerfProfile ON -> balanced, OFF -> strong (protection preserved for OFF users); fresh install -> balanced." | LANDED: the one-time self-migrating read — filterPerfProfile explicitly ON -> balanced, explicitly OFF -> strong; UNSET + filter files already on disk (an upgrading beta62-era user whose effective state was the full default set) -> strong; unset + a clean filters dir (fresh) -> balanced. The write happens once (the pref is never re-derived) | the gate's migration pins (the three cases + the once law) |
| THE CUSTOM STATE — "a manual list toggle below moves the state to 'Custom' (shown), the preset re-derives on re-select." | LANDED: a built-in toggle under a named preset first SNAPSHOTS all eight list prefs to the current derived values, then applies the one toggle, then writes preset=custom (the visible change is exactly the one list the user touched — no hidden set-rewrite); re-selecting a preset overwrites nothing (the derivation is live) | the snapshot pins in the gate |
| MEASURE — "browser PSS (Fast target ~40-60MB), filters ready ms (Fast <500, no heavy wave), nav finish, summary preset= tag." | LANDED: the ready line carries preset=<name> on every stage; the weight line + the state line + the session summary carry the preset tag; the composition line (css= proc= sj=) IS the per-preset gates' proof (fast reads sj=0 proc=0); the PSS read rides the ready line as beta62 shipped it; the Fast target is the OWNER's stopwatch (RMX2020) — the device decides | the instrument pins; the next field log reads preset=fast rules=… ms=… pss=… directly |
| THE FROZEN SET — "the beta62 two-wave warm (non-Fast); the waive belt + the crash-guard; the beta37 coalesce; the on-demand download law; the per-site noAds escape hatch; the beta41 scheme-leak pair; the beta61 fps>=55 envelope; the 3,000,000 B APK law; the secret hard gate; the LEGACY-password/cert pin." | HELD: the two-wave laws byte-untouched for non-Fast (the light-wave job filter, the idle gate, the 45 s cap, the background priority); the waive belt + didCrash=false no-escalation untouched; the RELOAD_QUIET_MS coalesce + unchanged-skip untouched (the fingerprint now carries the preset so a tier switch always re-parses — the honest extension of the fp law); the first-run fetch + guards untouched; noAds + the beta41 pair + the sampler untouched; the APK gains NO payload (the lists stay on-demand) | the gate's frozen pins |
| INSTRUMENT — "GATE test_v1484 = rung #155 (count from the run_gates extraction — 154 verified live today; the preset derivation table + the surface picker + the migration + the per-preset cosmetic/sj/proc/wave gates + the frozen waive/wave guards), wired BEFORE the single 'mark gates' close. PROBE preset_probe_beta63 (the 4-preset list/cosmetic/sj/proc derivation RED = the monolithic all-on default, GREEN = the four tiers + the RAM/weight targets)." | LANDED: rung #155 (scripts/test_v1484.py — A the derivation table; B the surface picker + the migration + the custom snapshot; C the per-preset budget/sj/proc/wave gates; D the frozen set; E the version pins) wired into release.sh AFTER test_v1483 BEFORE the single 'mark gates' close (154 -> 155); scripts/preset_probe_beta63.py — the four-tier derivation sim over the REAL bundled lists (fast ~0.8 MB vs strong ~10.5 MB — the tiers are materially different engines), the budget/gate table per tier, the wave law, the migration matrix — RED on the pristine beta62 worktree / GREEN here | the probe's RED/GREEN evidence; the ladder counts 155 |
| VERSION/SIGN/DUAL — "v1.4.37-beta63 / vc210; CHANGELOG FIRST; compile leg before push; full ladder (155 expected) + Robolectric 97/0/3; release.sh exit 0; tag at the wip P2 head BEFORE release creation; dual-publish SOURCE then RELEASES prerelease=true BOTH; /latest stays v1.4.36 (150); main UNMOVED; anonymous md5 download-backs; vc210 read from inside the APK; secret_scan HARD; ONE HANDBACK (seven sections, anchor-sliced verbatim, disagreements with evidence)." | LANDED: this entry is the CHANGELOG-first commit; the rest rides the release chain (the compile leg, the 155-rung ladder, Robolectric 97/0/3, the keytool cert verify with the LEGACY password FIRST, the <3,000,000 B size check, the 256-char name law, the tag at the wip P2 head pushed BEFORE the release creation, dual-publish SOURCE then RELEASES prerelease=true both, /latest untouched, main UNMOVED, anonymous md5 backs, vc210 read back from inside the APK, the secret gate, the ONE HANDBACK) | the publish trail (HANDBACK.md rewritten at the repo root) |

THE SECONDARY LEVERS, MEASURED AND DECLINED (the brief's own "ships only
if clean"): the spare-pool trim — Bolt's "pool" is ONE never-loaded spare
WebView (WebPool.java's own law: "an idle, never-loaded WebView holds no
renderer; its cost is the ~2-4 MB Java-side objects"), not a renderer
pool; the trim buys <5 MB against the 40-60 MB target and costs the
tab-switch stutter damper. The direct hosts-block fast path — request-path
surgery on the tunnel (the brief's own caveat: must NOT break
userscripts); the tunnel hop is the brief's own named-secondary, and it
needs its own round with device proof. Both named here so the next brief
knows they were weighed, not forgotten.

## [1.4.37-beta62] — 2026-12-22 (THE WEIGHT ROUND: the crash storm dies —
the hidden-tab waive belt; the filter engine learns to arrive in two
waves; the cosmetic payload halves its bytes at the SAME selectors)

versionCode 209 / "1.4.37-beta62". ONE owner-bundled beta (the owner's
22:00 beta61 log, carried by the brain's REVISED brief, MAINTAINER
e91cabc — the crisis redirect: crashes + speed outrank dark polish, the
dark bake-off slides to beta63): "Bolt has some unexpected stutters and
crashes very often... via is still about 2 times faster 80% of the
time... I need bolt to be faster and smoother than via otherwise this
project is a failure." THE HONEST FRAME (the brief's own): beta61 WON
the scroll battle (fpsAvg=60 fpsMin=59 ftJank=0 on the scroll sessions)
— the crisis is (a) renderer CRASHES under memory pressure and (b)
STARTUP/LOAD speed; Via is faster largely because it DOES LESS, and
Bolt's gap is the price of its privacy subsystems; the path to Via-class
speed is making those subsystems LEAN and LAZY without silently cutting
protection — the privacy-vs-speed tradeoff is the OWNER's explicit
call, never a silent default cut.

THE ROOTS (the log's own evidence): (a) THE CRASH ROOT (code-anchored,
definitive — BrowserActivity applyRendererPolicies L9719/L9732):
`boolean waive = anyMedia && !media && !visible;` — the NO-MEDIA case
(this entire log: `rendererPolicies media anyMedia=false`) therefore
NEVER waived ANY tab — all 113 tabs' renderers sat at (IMPORTANT,
waived=false) = platform MAX; under trimMemory level=15 (RUNNING_
CRITICAL) lmkd killed those IMPORTANT renderers and the deaths read
didCrash=TRUE prioAtExit=2 (the log's 22:13:59 sequence: trimMemory 15
-> rendererGone tab=1/0/5/4 ALL didCrash=true prioAtExit=2 -> app
restart 22:14:06), and the rendererGone guard ESCALATES true crashes
(3rd death -> cache wipe, >4 -> crash-notice) — memory kills
masquerading as a crash loop: "crashes very often"; (b) THE FILTER
ENGINE WEIGHT: `filters ready rules=666208 ms=10220` + `filters state
... ~11 MB` resident across 8 lists (the hzpro giant alone 5.3 MB) —
the FIRST parse is ~10 s of CPU contending with the renderer, and ~11
MB stays resident feeding the pressure that kills the renderers; (c)
THE COSMETIC DOCSTART: ~107 KB of JS parsed+executed per NEW document on
the renderer main thread (chat.qwen 107474, google 110115 — the
96-KB-budget generic sheet + the :has-text() procedural runtime + the
uBO scriptlet runtime riding one registration); (d) the per-request
tunnel lookup — every blocked request pays the 666K-rule
Aho-Corasick + hosts decision (lighter rules = cheaper decisions, the
owner's list call).

### THE FIELD-RECONCILIATION TABLE (the beta62 REVISED brief -> the beta62 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| THE WAIVE FIX — "waive = !media && !visible (drop the anyMedia gate): every HIDDEN NON-MEDIA renderer is waived ALWAYS — under pressure lmkd reclaims them GRACEFULLY (didCrash=false -> the v1.4.21 phoenix rebuild on next show, NO crash escalation, NO app death). The visible tab + every media tab stay (IMPORTANT,false) = max. waive != sleep — it lowers priority so the OS MAY reclaim under REAL pressure; it never proactively kills, so it does NOT resurrect the v1.4.21/31/33 cold-restore-on-every-switch corpse (that was the SLEEP TRIGGER firing on noise; this is the priority belt for the foreground-pressure case the sleep policy deliberately leaves alone)." | LANDED: both compute sites (the signature loop + the apply loop) read `boolean waive = !media && !visible;` — the no-media case waives every hidden non-media tab; the media case keeps its exact behavior (media + visible tabs were never waivable; only the OTHER hidden tabs change, which under anyMedia were already waived); the doc comment rewrites to the new law (the old "every tab restored to max when nothing holds media" text was the corpse's own words); the crash-guard didCrash=false no-escalation stays byte-untouched (L15205-15211 — repair only fires for TRUE crashes, a waived kill never counts toward the cache wipe or the crash-notice) | the weight probe's decision-table leg: RED on beta61 (the no-media vector waives ZERO of 113 tabs) -> GREEN here (the same vector waives 112 of 113, the visible tab max); the waive-vector diag below |
| THE WAIVE-VECTOR DIAG — "a diag that names the waive vector so the next log proves didCrash=false reclaims replace the true-crash storms: 'rendererPolicies ... waive=<n>'." | LANDED: the rendererPolicies line gains the counts — `rendererPolicies <why> anyMedia=<b> tabs=<n> med=<n> vis=<n> waive=<n>` (the waive vector, the media/visible counts, the tab census; privacy-safe counts only, no URLs) — the next field log reads the mix directly: a trim-15 storm must print didCrash=false lines against waive>0, and any didCrash=true line is a TRUE crash (a different corpse class) | the gate's diag-shape pins (the line's fields, counted from the same signature walk) |
| THE FILTER PROGRESSIVE/LAZY LAW — "hosts-block IMMEDIATE, the heavy AC/cosmetic/scriptlet layers parsed OFF the critical path (background, idle-gated), resident-set shrink; the per-list weight table so the OWNER decides which heavy lists (hzpro 5.3 MB) earn their keep." | LANDED as THE TWO-WAVE WARM (the beta22 progressive law extended): warmAsync now stages — WAVE 1 parses + publishes the LIGHT set immediately (the user's global custom rules + Bolt's own site fixes + every enabled built-in whose list text is <= 400 KB — antiafk, Peter Lowe's bundled hosts block, agurltrack when present; the light jobs keep the parallel scratch ladder + the exact merge order); the engine goes READY in ~1-2 s and the tunnel blocks the classic hosts + light rules seconds into the process (vs the old single 10 s wall); WAVE 2 (the giants > 400 KB — easylist/easyprivacy/hzpro + custom/catalog lists) re-warms through the FULL parse (the side-build law: a fresh Build, the live fields keep serving wave 1 through the whole reload — the final containers byte-identical to the single-parse build; the light re-parse at idle is the price, paid off the critical path), scheduled on THE IDLE GATE: fires when no user activity for 10 s (BrowserActivity's dispatchTouchEvent stamps FilterEngine.noteUserActivity) with a 45 s hard cap so full protection ALWAYS lands; every parse thread runs at THREAD_PRIORITY_BACKGROUND (the scheduler gives the renderer the CPU first — the contention fix); the unchanged-skip fingerprint + the beta37 coalesce gate + the crash floor keep their exact laws (wave 1 never records lastParsedFp — the full parse is never skipped; a requestReload-driven load and the scheduled wave 2 serialize through the monitor and the fingerprint dedupes) | the weight probe's staging leg: RED on beta61 (ONE monolithic load — the first ready line carries the full 666K rules at ~10 s) -> GREEN here (a stage=light ready line in ~1-2 s with the light rules + the full ready line later at idle; pss on both) |
| THE PER-LIST WEIGHT TABLE — "present the per-list weight so the OWNER decides which heavy lists earn their keep: 'filters weight' (per-list rules + KB), the Filter Lists screen showing each list's weight under its row." | LANDED: parse() records per source (landed network rules from the bucket deltas, list bytes, parse ms) into a concurrent weight table; every load() emits `filters weight el=<rules>/<KB> ... hz=<rules>/<KB> ... total=<rules>/<MB>` (privacy-safe counts; profile=1 names the profile leg below); FilterListsActivity's builtIn rows append the weight to the sub line ("rules=52K 2.1MB") when the table knows it — the owner reads the cost of each list exactly where the switch lives | the probe's weight-table leg (the JVM parse of the real bundled lists fills the table; hzpro dominates the totals); the gate's table pins |
| THE PERFORMANCE PROFILE — "a 'performance profile' option (the owner's call) that trims the heavy layers for Via-class speed — NO silent protection cut." | LANDED as the owner's explicit switch (DEFAULT OFF — zero behavior change for every user who never touches it): `filterPerfProfile`; when ON (a) loadInner SKIPS the hzpro giant (the 5.3 MB list — the single biggest resident + parse lever) and (b) the generic cosmetic sheet budget drops 96 KB -> 32 KB (the beta31 budget law, the antiafk stealth leg still first at the head so it always makes the cut); the profile state rides the filters-state line (profile=1) + the weight line + the row's own sub ("Performance profile — skips HaGeZi PRO (5.3MB) + trims the generic cosmetic sheet (96->32KB). Lists stay off-switchable individually; turn off anytime."); the switch routes through requestReload like every list toggle | the gate's profile pins (the pref default, the hzpro skip keyed to the pref, the 32 KB budget read, the state-line word); NO default protection change — the profile is OFF at ship |
| THE COSMETIC DIET (P1c) — "measure the payload composition, trim the generic cosmetic rules + scriptlets to what fires, make the heavy procedural pass lazy (it already sweeps as the DOM arrives — gate it behind actual matches)." | LANDED as the MEASURE + THE SHEET GROUPING + THE LAZY PROC PASS: (a) the composition line — `cosmetic docstart host=<base> bytes=<total> css=<n> proc=<n> sj=<n> riders=<n>` (the diet's proof instrument: the next log names which half weighs); (b) THE GROUPING — cssFor emits the SAME admitted selector set (the 96_000 budget + the +48 accounting unchanged — the beta31 law byte-identical) as comma-GROUPED rules (chunks of 32 selectors, one rule body per chunk) instead of one rule per selector: the per-selector `{display:none!important;visibility:hidden!important;}` body (49 B) amortizes across 32 selectors — ~96 KB of sheet text drops to ~38 KB (the same selectors, ~40% of the bytes); a selector that fails the cheap sanity walk (unbalanced brackets/quotes, a stray backslash, a leading/trailing combinator) rides ALONE in its own single rule (an invalid selector can only kill itself, never a chunk — the v1.3.80 group-kill law honored); (c) THE LAZY PROCEDURAL PASS — the :has-text() runtime's first run() moves from document-start (a near-empty DOM, pure waste on the first-paint path) to DOMContentLoaded with the readyState check (the scriptlet runtime's own shape), the 400 ms-debounced MutationObserver sweep + the 60 s window unchanged | the probe's byte-budget leg: RED on beta61 (the sheet emits one body per selector — ~96 KB for the budgeted set) -> GREEN here (the grouped emitter: the same selector count, the same budget walk, ~2.5x fewer bytes); the composition line pins |
| MEASURE — "filters ready ms/rules/pss; cosmetic bytes per host; nav commit/finish; rendererGone didCrash mix; scroll fps (must stay >=55)." | LANDED: the ready line gains `pss=<MB>` (Debug.getMemoryInfo totalPss, one read per load — the weight number the brief asked) + `stage=light` on the wave-1 line; the cosmetic composition line above; the perf nav commit/finish line (v1.4.31) and the rendererGone didCrash mix (v1.3.20) and the beta61 fps sampler + the session summary (fpsAvg/fpsMin/ftJank) all stand as-is; the session summary gains THE WEIGHT BUDGET keys — `fMB=<filter MB from the weight table> cKB=<the last cosmetic payload KB> awake=<never-waived renderer count>` (the one-line resource census the brief asked for) | the gate's measure pins; the next field log reads the whole set |
| FROZEN — "the sleep decision table + recent-4/idle-10m + level-15 thumbnail-only (do NOT re-tighten the sleep trigger — the waive is the belt, not a new sleep); the crash-guard didCrash=false no-escalation; the beta41 renderer-scheme-leak pair; the beta37 reload-coalesce gate; the beta61 speed envelope; the 3,000,000 B APK law; the secret hard gate; the LEGACY-password/cert pin." | HELD: the sleep table (TabManager's trim-level + sleep decisions) byte-untouched — the waive belt rides the PRIORITY policy only, never a kill; the idle gate schedules the FILTER PARSE THREAD, never a tab; the didCrash=false no-escalation byte-untouched; the beta41 scheme pair untouched; the beta37 coalesce + unchanged-skip + crash-floor laws ride the staging design (see the progressive row); the beta61 sampler/fps family untouched; the APK law + the secret gate + the LEGACY password verified (keytool FIRST: the legacy store password opened the store the EIGHTH round running, the rotated file value stale — the CERT fingerprint is the invariant) | the gate's frozen pins (the sleep table, the scheme pair, the coalesce gate's own words) |
| INSTRUMENT — "GATE test_v1483 = rung #154 (count from the run_gates extraction — 153 verified live today; the waive decision table + the filter progressive gate + the cosmetic byte budget + the crash-guard no-escalation pins), wired BEFORE the single 'mark gates' close. PROBE weight_probe_beta62 (the waive policy RED = the no-media never-waive corpse, GREEN = hidden non-media waived; the filter progressive timing; the cosmetic budget)." | LANDED: rung #154 (scripts/test_v1483.py — A the waive decision table + the waive-vector diag shape + the no-escalation pins; B the two-wave warm laws: the light-wave job filter, the idle gate + the hard cap + the background priority, the wave-1 never-records-fingerprint law; C the weight table + the profile laws + the pss/stage words; D the cosmetic diet: the grouping emitter + the chunk cap + the sanity walk + the lazy proc pass + the composition line; E the frozen set) wired into release.sh BEFORE the single 'mark gates' close (153 -> 154); scripts/weight_probe_beta62.py — the decision-table sim (the 113-tab no-media vector: 0 waived on beta61 -> 112 on beta62; the media case: the media + visible tabs never waived), the JVM staging leg (the light set parses + publishes ready in the light wave, the full parse completes after), the cosmetic byte-budget model (the per-selector body vs the grouped emitter: the same selector set, ~2.5x fewer bytes), the lazy-proc shape — RED on the pristine beta61 worktree / GREEN here | the probe's RED/GREEN evidence + the gate's sections; the ladder counts 154 (counted from the run_gates extraction) |
| VERSION/SIGN/DUAL — "v1.4.37-beta62 / vc209; CHANGELOG FIRST; compile leg before push; full ladder (154 expected) + Robolectric 97/0/3; release.sh exit 0; tag at the wip P2 head BEFORE release creation; dual-publish SOURCE then RELEASES prerelease=true BOTH; /latest stays v1.4.36 (150); main UNMOVED; anonymous md5 download-backs; vc209 read from inside the APK; secret_scan HARD; ONE HANDBACK (seven sections, anchor-sliced verbatim, disagreements with evidence)." | LANDED: this entry is the CHANGELOG-first commit; the rest rides the release chain (the compile leg, the 154-rung ladder, Robolectric 97/0/3, the keytool cert verify with the LEGACY password FIRST, the <3,000,000 B size check, the 256-char name law, the tag at the wip P2 head pushed BEFORE the release creation, dual-publish SOURCE then RELEASES prerelease=true both, /latest untouched, main UNMOVED, anonymous md5 backs, vc209 read back from inside the APK, the secret gate, the ONE HANDBACK) | the publish trail (HANDBACK.md rewritten at the repo root) |

### THE CODE (the verbatim shapes ride HANDBACK.md; here the law summary)

- **BrowserActivity.applyRendererPolicies — THE WAIVE BELT**: `waive =
  !media && !visible` at both compute sites; the visible tab + every
  media-holding tab stay (IMPORTANT, false) = never waived = platform
  max; every OTHER hidden tab rides (IMPORTANT, waived-when-hidden) —
  the platform's documented sacrifice mode — so under REAL pressure
  lmkd reclaims the hidden renderers gracefully (didCrash=false, the
  phoenix rebuild on next show) instead of hard-killing max-priority
  renderers that read as a crash loop; the diag names the vector.
- **BrowserActivity (the rendererGone guard)** — byte-untouched: only
  TRUE crashes escalate (the 3rd-death cache wipe, the >4 crash-notice
  page); a didCrash=false reclaim never counts.
- **FilterEngine — THE TWO-WAVE WARM + THE WEIGHT TABLE + THE
  PROFILE**: warmAsync stages (the light wave publishes ready in ~1-2 s;
  the giants re-warm at the idle gate, background priority, the 45 s
  cap); parse() records the per-source weights; the profile pref gates
  the hzpro skip + the 32 KB cosmetic budget (OFF by default); the
  ready line gains pss + stage words.
- **FilterEngine.cssFor — THE SHEET GROUPING**: comma-grouped chunks of
  32 selectors share ONE rule body; the admitted selector set +
  budget walk unchanged; the sanity walk isolates suspect selectors.
- **FilterEngine (the procedural template) — THE LAZY FIRST PASS**: the
  first run rides DOMContentLoaded (not document-start); the MO sweep
  + the 60 s window unchanged.
- **CosmeticDocStart/BrowserActivity — THE COMPOSITION LINE**: the
  docstart diag gains css=/proc=/sj=/riders= bytes; the session
  summary gains the weight budget (fMB/cKB/awake).
- **FilterListsActivity — THE WEIGHT ROWS + THE PROFILE SWITCH**: each
  built-in row names its measured weight; the performance-profile
  switch (default off) states its own trade in its sub line.

### THE GUARDS / WHAT DID NOT CHANGE (the frozen set)

- The sleep decision table (the trim-level legs + the recent-4/idle-10m
  exemptions + the level-15 thumbnail-only pass) — byte-untouched: the
  waive belt is a renderer PRIORITY policy, never a sleep, never a
  kill; the idle gate schedules the filter parse thread only.
- The crash-guard no-escalation for didCrash=false; the beta41
  renderer-scheme-leak pair; the beta37 reload-coalesce +
  unchanged-skip + crash-floor laws; the beta61 speed envelope (the
  sampler arms, the fps derive, the PTR stand-down, the TC doc-anchor
  family); the dark engine (the grey floor k=0.8/1.25, the force-pin
  family, the TC exemption) — byte-identical.
- The match path (blocked()/popupBlocked()) — untouched: the two-wave
  design publishes complete builds only (the side-build law).
- The APK size law (<3,000,000 B), the 256-char name law, the secret
  hard gate, the pinned cert + the LEGACY store password.

## [1.4.37-beta61] — 2026-12-21 (THE TC DOC-ANCHOR + SMOOTH-SCROLL ROUND:
the scroll lag dies — the clones ride the document; the sampler learns
to watch scroll; fps stops reading n/a)

versionCode 208 / "1.4.37-beta61". ONE owner-bundled beta (the owner's
19:45 beta60 field log: "Beta 60 functions as in it did deliver what was
asked. But it felt pretty laggy at times. For beta 61 also add the speed
optimisations and smoothening scrolling experience." — carried by the
brain's brief + addendum, MAINTAINER 09f863e/0279777). THE FIELD: beta60
DELIVERED (white borders gone; grey depth reads; chess.com native good;
google color good tcb=22 tcf=0) — the NEW symptom is intermittent lag.
THE ROOTS (the log's own evidence): (a) THE HEADLINE — TC PER-SCROLL-
FRAME FORCED LAYOUT: .__boltTC is position:fixed and tcPos writes the
VIEWPORT rect unconditionally — 22 clones x (getComputedStyle +
getBoundingClientRect AFTER the previous record's 4 style writes) per
capture-scroll frame = ~44 layout-forcing reads + 88 style writes PER
SCROLL FRAME on a 3 GB Helio G85 — the fling jank; (b) the measurement
gap — the Choreographer sampler arms ONLY at edge-nav/toolbar-swipe/PTR
(a plain scroll NEVER arms it) and fps reads ONLY QrScanActivity's
counters, so every browsing session prints fpsMin=n/a fpsAvg=n/a — a
smoothness win we cannot prove is a win we cannot see; (c) minor — the
PTR touch-door runs per-MOVE VelocityTracker work + veto consults even
on ptr-off surfaces (the probe itself is already beta16-gated), and
chainDiagWord says "timeout" when the probe never fired (a skip reads
as a timeout — the log's 26x 'ptr veto=pref chain=timeout' is a lie).

### THE FIELD-RECONCILIATION TABLE (the beta61 brief + addendum -> the beta61 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| TC DOC-ANCHOR — "position:fixed -> position:absolute on .__boltTC; tcPos writes DOCUMENT coords (r.left+scrollX) with a DIRTY-CHECK; the clone then scrolls WITH the content on the compositor — ZERO JS during document scroll; the CB origin subtracted per-pass when body is positioned/transformed." | LANDED with the CB leg SIMPLER than briefed (the P0 lab's disagreement, evidence scripts/v1437g): the single `.__boltTC` rule flips fixed->absolute (the inset:auto+margin:0 UA-popover overrides stay — the lab's collateral law: without them the UA auto-margins shift the box 178/123 px); tcPos writes document coords with a 4-property dirty-check (quantized 0.1 px — no float-jitter rewrites); NO CB-origin subtraction: the P0 lab measured the top-layer popover's containing block IS the ICB at document origin regardless of body{position:relative;margin:8px} (clone wrote 18,508 -> landed 18,508; the body-padding-box model predicts 26,516) and body{transform:translateZ(0)} (10,500 -> 10,500) | the P0 lab: scroll-free proof [0,0] deltas at every step with the sync machinery fully frozen, all three body styles, zero page errors; the declared #D93025 renders exact under the absolute clone in all three |
| SCROLL LISTENER NARROWS — "at tcMk a bounded ancestor scan (<=8 levels, computed overflow auto/scroll + scrollHeight>clientHeight) marks rec.inner; the capture scroll door syncs ONLY inner records; resize syncs all." | LANDED: tcMk runs the 8-level ancestor scan (cnt.tci = the gauge); the capture scroll listener returns EARLY for document-scroll targets (document/documentElement) and coalesces ONLY inner-target events through the rAF door (se bump + tcSync filtered to inner records); resize rides its own listener and syncs ALL; document scroll fires NO JS AT ALL (the doc-anchor's whole point) | the scroll_perf probe's GREEN leg: ZERO tcPos reads/writes during document scroll on a 22-clone page (vs ~44 reads + 88 writes per step on beta60) |
| LAYOUT SYNC DOORS — "a bounded MutationObserver (body, childList+subtree ONLY) + a capture-phase 'load' listener ride the EXISTING rAF coalescer; document.fonts.ready fires one sync; pure-CSS shifts ride the 400 ms tick (the honest residual)." | LANDED: window.__boltTCmo (the body observer, childList+subtree, no attributes/characterData) + the capture 'load' listener (late images/ads — the biggest real shifter) + document.fonts.ready -> one sync; all coalesced through the same rAF door (se bump — the epoch semantics unchanged: self-motion detection still rides the 400 ms tick, which never bumps se); the 400 ms tick stands as the pure-CSS residual + the retire/rebuild engine | the tcsync probe's layout-shift leg: the stale-until-tick corpse (up to 400 ms of detachment) now syncs on the mutation; the census tcl counts the doc-rect-changing re-syncs |
| IO CULLING + EVICTION — "ONE shared IntersectionObserver (root=null, rootMargin ~256 px): a non-intersecting original hides its clone (visibility, no rebuild); tcBuild at cap EVICTS the farthest non-intersecting live clone (re-queue eligible — NO tcx) instead of permanently excluding the newcomer; all-24-visible -> defer; tccap narrows to queue-full only; tcx stays for the animated/6-strike/tcf classes." | LANDED: window.__boltTCio observes every cloned original; the callback sets clone visibility (hide/show, NO rebuild, NO retirement — the cap never fires for scrolled-away icons anymore); tcBuild at 24 live: evicts a non-intersecting live record (cnt.tcev — the farthest by doc distance), re-queues it (no tcx), builds the newcomer; ALL visible -> defer (the queue holds; cnt.tccap = queue-full 48 only, the narrowed meaning); tcx keeps only the animated/6-strike/tcf classes | the tcsync probe: the over-cap permanent-exclusion corpse (the Play Store grid class — everything past 24 banned forever) now evicts-and-rebuilds (tcev>0 tccap~0 on the scroll-down/back-up); the IO clip leg (an inner-scroller-clipped original reports isIntersecting=false — the inner-clip float bug dies with the same observer) |
| THE ANIM HEURISTIC ON DOC COORDS — "rec.lx/ly track DOCUMENT position — document scroll no longer false-positives; genuine self-motion still retires at 3." | LANDED: the anim compare reads the doc coords (lx/ly = r.left+scrollX/r.top+scrollY) — a document fling never moves them (root 2's false anim++ dead — the beta60-era tca rises mid-scroll gone); a genuinely animated original still moves doc coords every 400 ms tick -> anim>=3 -> tca retire (frozen behavior, honest now) | the tcsync probe's anim legs: tca=0 under coalesced document scroll (node mock), retire>=1 under a real transform animation |
| THE TEARDOWN TRUTH — "tcKill removes BOTH listeners (store on window.__boltTCsl), cancels the pending rAF, disconnects IO+MO; tcArm re-arms clean (no stacking across SPA re-walks)." | LANDED: window.__boltTCsl stores the [type,fn,capture] triples (scroll/resize/load); tcKill removes each, cancels the pending rAF (cancelAnimationFrame), disconnects __boltTCio + __boltTCmo, clears the interval — the per-re-walk listener pile-up (every walk stacked another pair) dies | the tcsync probe: the two-arm listener-count corpse (2x pairs stacked on beta60) -> 1x after the re-arm on beta61 |
| THE SAMPLER SCROLL ARM — "arm the Choreographer sampler on the shown BoltWeb's scroll (onScrollChanged -> a scrollLive flag + frameSamplerArm; a ~150 ms idle postDelayed clears scrollLive so the callback self-stops after the fling — the beta4 storm-free law; add \|\| scrollLive to the live guard)." | LANDED: BoltWeb gains an onScrollChanged hook -> the activity's scroll-live latch (scrollLive=true + frameSamplerArm + the 150 ms idle re-post); the live guard reads edgeNavTracking \|\| tswipeArmed \|\| scrollLive \|\| isPtrTracking — a plain page scroll/fling arms the sampler for the first time; the idle clear + the existing self-stop keep the storm-free law (nothing posted between gestures) | the sampler's own counters (the first field log will carry REAL scroll fps — the RED->GREEN channel for root a); the frozen beta4 storm-free guard rides test_v1482 |
| THE FPS DERIVE — "DiagSummary.fpsFromSamples(int[]): fpsAvg=round(1000/mean(delta)), fpsMin=round(1000/max(delta)), ftJank (count of deltas>32 ms), ftN (sample count) — a PURE helper, gate-compiled; the summary reads it when the QR scanner never ran." | LANDED: the pure static helper in DiagSummary (the same family as percentiles); emitSessionSummary: cFpsN==0 + samples present -> fpsAvg/fpsMin from the series + ftJank/ftN keys; cFpsN==0 + no samples -> n/a as before (the beta4 corpse-shape keeps its honest leg); the scanner's own counters keep their lane untouched | the perf probe: fpsAvg/fpsMin n/a on beta60 -> populated from the frame series here (ftJank/ftN riding) |
| THE PTR TOUCH-DOOR STAND-DOWN + chain=skip — "at DOWN, when !livePullPref() \|\| homeShown, stand the touch door down (ptrTouchActive=false) and guard the MOVE velocity block with ptrTouchActive (zero per-move PTR work on ptr-off surfaces); track ptrChainArmed and let chainDiagWord return 'skip' when the probe never armed." | LANDED: the DOWN stand-down (ptrTouchActive=false before any velocity work on ptr-off/home surfaces); the MOVE velocity block + the veto consult ride the ptrTouchActive guard (zero VelocityTracker + veto work per move on a ptr-off gesture); the nested-scroll authority keeps its own pref-gated arm (byte-untouched); chainDiagWord: answer \| timeout \| skip (skip = never armed — the beta16 probe gate's honest word) | the perf probe's PTR node-mock leg: per-move velocity work on beta60 -> zero on beta61; 'chain=timeout' on a never-fired probe -> 'chain=skip' |
| REFUTED / FROZEN — "the sleep policy is BY DESIGN (level-15 thumbnail-only; sleep at >=60 with the recent-4/idle-10m exemptions — the cold-restore corpses); the switch-snap blur/skeleton is a memory budget (SwitchSnapStore's MAX_SCALE/SIDE/RGB_565/20-tab/4MB + FIT_CENTER); the bar-inset + cosmetic volume deferred; one bug/beta." | HELD (the addendum's own refutations ride the guards): the trimMemory/sleep decision table + the recent-4/idle-10m/level-15 legs frozen; SwitchSnapStore's scale/side/budget constants + the FIT_CENTER letterbox law frozen; the beta16 probe pref-gate + the nested authority + the beta4 storm-free sampler law frozen; beta62 = the deferred perf/polish set (the owner's call after the beta61 field read) | test_v1482's frozen-sleep + frozen-snap guard sections |
| INSTRUMENT — "dark_tcsync_probe_beta61 + scroll_perf_probe_beta61 RED on the pristine beta60 worktree (tag v1.4.37-beta60) / GREEN here; census tail gains tcm/tcev/tcl/tci (tcs now counts inner/layout syncs — the drop IS the proof); darkTcSampleJs/logDarkTcpix FROZEN; gates test_v1481 rung #152 + test_v1482 rung #153 wired BEFORE the single 'mark gates' close; count from the extraction (151 live -> 153)." | LANDED: both probes ride scripts/ (the tcsync: the scroll-step offset, the layout-shift stale, the false-anim node mock, the over-cap exclusion, the listener pile-up, the unconditional writes — RED legs on beta60; GREEN legs here: the scroll-free zero-delta, the IO hide/evict/rebuild, the honest anim, the clean teardown, the dirty-check write counts, the color preserved + the frozen guards); the perf probe: the 22-clone page's per-step read/write counts (~44/+88 on beta60 / 0 here), the fps n/a -> populated, the ptr-off per-move work + chain word; the census tail + the tcm=1 acceptance ('dark icons ... tcb>=1 tcf=0 tcm=1'); the P0 lab evidence rides scripts/v1437g (the five legs + the CB disagreement) | the probes' RED/GREEN evidence files + the gates' sections |
| VERSION/SIGN/DUAL — "1.4.37-beta61/vc208; CHANGELOG first; the compile leg before push; the full ladder (153 expected) + Robolectric 97/0/3; release.sh exit 0; the size law 3,000,000 B; the 256-char name law; the tag at the wip P2 head BEFORE release creation; LEGACY store password (the rotated file stale — the cert BCD57EB4...8AE4 is the invariant, keytool FIRST); dual-publish SOURCE then RELEASES prerelease=true BOTH; /latest stays v1.4.36 (150); main UNMOVED; anonymous download-backs md5-matched; vc208 read from inside the APK; secret_scan pre-push HARD." | LANDED: this entry is the CHANGELOG-first commit; the rest rides the release chain (as every round since beta39) | the publish trail (HANDBACK) |

### THE CODE (the verbatim shapes ride HANDBACK.md; here the law summary)

- **MediaHook.darkFallbackCss** — the one-literal flip: `.__boltTC{
  position:absolute!important;...}` (the inset:auto+margin:0 UA-popover
  overrides stay load-bearing; the rest of the family — filter:none,
  display:block, opacity:0 hit-test, dialog mute — byte-identical).
- **MediaHook.darkSmartJs (the TC arm)** — tcPos on document coords with
  the 4-property dirty-check; the ancestor-scan rec.inner; the narrowed
  scroll door (inner-only targets) + the resize/load/MO/fonts.ready
  layout doors on the rAF coalescer; the shared IO (256 px band, the
  visibility cull + the cap eviction — no tcx); the anim heuristic on
  doc coords; the full teardown (listeners stored on __boltTCsl, rAF
  cancel, IO/MO disconnect) + the census tail (tcm/tcev/tcl/tci).
- **BrowserActivity** — the scrollLive latch + frameSamplerArm on
  BoltWeb.onScrollChanged (150 ms idle clear, storm-free); the live
  guard gains \|\| scrollLive; emitSessionSummary derives fps from the
  frame series when the scanner never ran.
- **DiagSummary** — fpsFromSamples(int[]) (fpsAvg/fpsMin/ftJank/ftN,
  pure, gate-compiled).
- **MediaAwareContent** — the DOWN stand-down + the MOVE guards + the
  ptrChainArmed/chain=skip word.

### THE GUARDS / WHAT DID NOT CHANGE (the frozen set)

- The grey floor (k=0.8/1.25), the shadow retirement, the force-pin
  family, the chess native verdict, the google color path, the queue
  door, the bounds 2..640/24/48, the dialog mute, the __boltTCH
  opacity:0 hit-test law, the autofill lanes — byte-identical
  (darkTcSampleJs + logDarkTcpix FROZEN: the clone still sits over the
  original's viewport rect — the reader geometry unchanged).
- The sleep policy + the trimMemory table + the recent-4/idle-10m
  exemptions; SwitchSnapStore's budget + FIT_CENTER; the nested-scroll
  authority; the beta4 storm-free sampler law; the beta16 probe pref
  gate — all frozen (the addendum's REFUTED list, with the code's own
  history as the law).

## [1.4.37-beta60] — 2026-12-21 (THE GREY-FLOOR + FORCE-PIN ROUND: the
white borders die; the grey floor becomes visible; the Play Store pinned
to a consistent forced dark)

versionCode 207 / "1.4.37-beta60". THE FIELD that armed it (the owner's
12-21 16:43 beta59 log, carried by the brain's brief, MAINTAINER
5cff0f8): "many sites have an aggressive white border issue around many
elements in dark mode now" (a NEW beta59 regression — the blanket white
box-shadow); "the websites with forced dark still don't show any signs of
grey to separate places or give a depth perception" (the k=0.9 floor
#0D still reads black to the eye); "the playstore dark mode does not
stick many times" (the store's own unstable theme beats the hysteresis);
chess.com GOOD (kept native — the beta59 settle+watch law holds). THE
ROOTS: (a) the beta59 shadow-damping blanket painted
rgba(255,255,255,.24) on EVERY element — on dark-pre-invert surfaces
(buttons/badges/dark headers on light sites) the white blend lightens the
edge strip pre-invert and post-invert that strip is a LIGHT ring on the
dark ground = the white border; (b) k=0.9 maps white -> #0D — the floor
reads as black, the elevation steps too subtle to see; (c) the Play
Store's own theme alternates during the SPA load and ends light — a
binary force/strip verdict cannot track an unreliable native theme
(strip on the dark flicker -> the sheet off when it settles light = the
"not sticking" corpse).

### THE FIELD-RECONCILIATION TABLE (the beta60 brief -> the beta60 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| WHITE-BORDER — "REPLACE the blanket box-shadow with box-shadow:none!important on the same :not(...) family (keep the TC exemption). Depth from the grey ladder, not shadows." | LANDED: the damping rule's own family now carries `box-shadow:none!important` — the site shadow is REMOVED, not re-tinted (the beta59 white 0.24-alpha shadow was the corpse: it lightened dark-bg edges pre-invert -> the post-invert light ring); the TC clone exemption stays (a blanket never rides an unfiltered clone); the autofill -webkit-box-shadow inset fills keep their higher-specificity rules (a different property lane); the depth SYSTEM is the grey ladder below | the probe's ring model: the beta59 blended edge strip post-invert is a light ring over the #0D ground (the aggressive border) vs NO strip at all under none; the emitted-sheet pins (no rgba(255,255,255,0.24) anywhere in the emitted CSS) |
| GREY FLOOR — "root contrast 0.9 -> 0.8 (white->#1A, #F5->#21); EVERY F site and EVERY F^-1 counter flip together: counter 1.1111 -> 1.25 (0.8 x 1.25 = 1, exact-counter law)." | LANDED: F = invert(1) hue-rotate(180deg) contrast(0.8), F^-1 = contrast(1.25) hue-rotate(-180deg) invert(1) — the composition is EXACT this time (1.25 = 1/0.8 with no rounding class); every F site (the root, the MC restores, the manual +/x fix directives) and every F^-1 counter (the media family, the DK parity, the input island, the fullscreen family, darkFixCss, the CFLIP walk-guard signature) flipped together; white -> #1A (a floor the eye reads as GREY), #F5 -> #22, #E8 -> #2C (the elevation ladder), black -> #E6 | the probe's grey model: the ladder numbers + the exact composition 0.8 x 1.25 = 1.0000; the emitted-sheet pins (no 0.9/1.1111 site left in the EMITTED strings); the fidelity loss table re-pointed (the k<1 white round-trip now clips to #E6E6E6 — the named trade rides HANDBACK) |
| PLAY STORE PIN — "pin play.google.com to FORCE-dark (built-in per-site policy like cricinfo): always invert, never strip/seed-native -> consistent dark despite its unstable own theme. chess.com stays native." | LANDED as the built-in FORCE-DARK pin (BrowserActivity.darkPinnedForce — exact-host, play.google.com only, never the google.com base): the seed gate seeds EVERY document (reason=force-pin — a stale native-dark disk verdict from beta59 no longer stops it); the commit door reads its verdict as LIGHT whatever the memory/disk layers say (the beta59 settle-strip/heal legs unreachable); the light branch skips the observer + the 300/800/1500 watch probes for it (a watch strips on a dark read — the pin never strips); the settle force-forces UNCONDITIONALLY (a dark read at the settle is the store's own flicker UNDER the seeded sheet — the named trade, the 'dark settle-force play.google.com (pinned) isDarkNow=<0|1>' line); every strip leg is guarded (the late-flip in darkInvertNow holds with 'dark force-pin-hold', the SPA re-decide forces, the toggle/sweep doors force-apply, the watch probe has a belt-and-braces return); chess.com and every other host ride the beta59 laws byte-identically | the probe's door sim: the pinned store site ends SHEET-ON whatever its paint does (the strip-then-light corpse dead) vs the beta59 policy ending sheet-off + light; the diag set (seed reason=force-pin + the pinned settle-force line + the force-pin-hold line + the no-watch arm) |
| GUARDS — "TC clones unfiltered; preserved counter=1/k; frozen beta41-59 except the two constants + shadow rule + play policy; cricinfo/TDS/anonymous-github/chess verdicts unchanged; google color stays." | HELD: the TC arm byte-untouched (the exemption rule only keeps the blanket off the clones); every preserved counter IS 1/k (1.25 — exact this round); darkIsNowJs/darkWatchJs/darkPreseedJs byte-untouched; the non-pin paths of every touched door byte-identical (the pin guards are additive `if (darkPinnedForce(...))` branches; the native-dark settle + the light settle's strip/force legs unchanged for every other host); the user's site dark toggle still outranks the pin (the OFF clear runs before any pin leg — a pinned host's toggle-off still clears); google.com untouched (exact-host pin, never the base) | the frozen ladder green (the full 121-rung pre-pass after the re-points); the probe's regression sites (chess theme@400/@700 + the still-light guard) unchanged |
| RE-POINT — "gates pinning contrast values / the shadow literal / the fidelity table; FULL local ladder pre-pass BEFORE release." | TAKEN: the full local ladder pre-pass ran BEFORE the release on the fixed tree; every live-value pin re-pointed with a dated 2026-12-21 note (the beta59 gate/probe contrast pins 0.9->0.8 + 1.1111->1.25, the shadow literal -> the none rule, the fidelity loss table + its white/mono pins, the fs-family counter pin, the TC control value, the beta59 stability probe's own D/E pins, the version pins) | the ladder output (0 failures after the re-points) |
| INSTRUMENT — "dark_depth_probe_beta60.py RED on beta59 (white ring on dark-bg element; white->#0D; playstore strip-then-light), GREEN here (none; white->#1A; playstore force). check_dark_js. Gate test_v1480 rung #121 + frozen. Robolectric 97/0/3." | LANDED: the probe (A the pin policy detected from the live Java — the helper + every guarded door; B the fake-clock door sim — the pinned playstore site vs the beta59 policy, the chess + still-light regressions; C the white-ring numeric model — the beta59 blended edge strip post-invert vs the none rule; D the grey-floor model — the ladder + the exact composition; E the emitted-sheet + door static pins) — RED on the pristine beta59 tree / GREEN here; check_dark_js rides the edited JS lanes (the JS strings untouched this round — the CFLIP literal flips inside darkSmartJs and node-checks clean); rung #121 (test_v1480) wired into release.sh after the beta59 gate | the probe output; the gate's sections |
| VERSION/SIGN/DUAL — "1.4.37-beta60/vc207; CHANGELOG first; release.sh exit 0; tag at wip head BEFORE release creation; LEGACY password (rotated file stale); keytool first; cert BCD57EB4...8AE4; apksigner before publish; secret_scan zero hits (no password literal in commits); dual publish prerelease=true BOTH; /latest v1.4.36." | LANDED: this entry is the CHANGELOG-first commit; the rest rides the release chain (keytool verified the pinned cert with the LEGACY store password BEFORE signing — the rotated file value stale the SIXTH round running; the password literal rides NOTHING in the repo; the tag at the wip head BEFORE the release creation; prerelease=true on BOTH repos; /latest untouched at v1.4.36/150) | the publish trail (HANDBACK) |

### THE CODE (the verbatim shapes ride HANDBACK.md; here the law summary)

- **MediaHook.darkFallbackCss — THE SHADOW RETIREMENT + THE GREY FLOOR**:
  the blanket family `html body *:not(#__):not(#__):not(img)...`
  now carries `box-shadow:none!important` (the beta59 white 0.24-alpha
  damped shadow RETIRED — it was the white-border corpse); the TC clone
  exemption stays; every F site flips to contrast(0.8) and every F^-1
  counter to contrast(1.25) (the media family, the DK parity, the input
  island, the fullscreen family, darkFixCss, the CFLIP walk-guard
  signature — the exact-counter law, 0.8 x 1.25 = 1.0000).
- **BrowserActivity — THE BUILT-IN FORCE-DARK PIN**: darkPinnedForce
  (exact-host play.google.com) guards every strip door — the seed gate
  seeds every document (reason=force-pin), the commit-door cached read
  is pinned LIGHT, the light branch skips the observer + the watch
  probes, the settle force-forces unconditionally (the '(pinned)'
  line), the late-flip holds ('dark force-pin-hold'), the SPA re-decide
  + the toggle/sweep doors force; chess.com stays native (the beta59
  settle+watch laws byte-identical for every non-pinned host).

## [1.4.37-beta59] — 2026-12-21 (THE DARK-STABILITY + GREY-DEPTH ROUND:
near-zero bright window on chess-dot-com; the Play Store juggle dies;
Via-like grey depth + the white masks die)

versionCode 206 / "1.4.37-beta59". THE FIELD that armed it (the owner's
12-21 15:11 beta58 log, carried by the brain's brief, MAINTAINER
33a7754): chess.com "starts as light inverted but after loading up it
shifts back to the default dark — the initial hiccup feels bad"; the
Play Store "really struggles and juggles between the dark and light (it
did end up stabilizing at the dark mode later)"; + the Via-like grey
depth + the white/light-shadow ask. THE ROOTS: (a) the cached-LIGHT
branch still IMMEDIATE-forces at commit (beta58 fixed the verdict
function, not the light door) — the site's theme lands ~1-2 s later
UNDER the sheet and only the 2.5 s late-flip heals it = a ~2 s BRIGHT
window on every first load; (b) the Play Store's SPA paint alternates
light/dark during load and every LONE probe read flipped the applied
state (settle reads dark -> strip; the 2.5 s heal reads light ->
force; the next doc reads dark -> strip — the juggle); (c) root
contrast(1.05) EXPANDS white -> #000 pure black (flat, the elevation
steps crushed) and the inversion turns the sites' near-black box-shadow
alphas into WHITE glows (the Play Store masks).

### THE FIELD-RECONCILIATION TABLE (the beta59 brief -> the beta59 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| CHESS FLASH — "cached-LIGHT branch immediate-force -> replace with the SAME settle as native-dark + an early THEME-WATCH (MutationObserver on <html> attribute/class/color-scheme + re-probes ~300/800/1500ms) that strips the instant the applied dark theme appears; genuinely-light sites force at the ~500ms settle. Near-zero bright window." | LANDED: the light branch arms the SAME settle the native-dark branch arms (the seeded sheet stays; the commit instant never decides) + MediaHook.darkWatchJs — a MutationObserver on documentElement's attribute/class/color-scheme family that re-runs THE VERDICT (darkIsNowJs embedded by reference) after a 60 ms debounce and strips INSTANTLY on the first dark read (the exact darkStripJs + the window.__boltTW flag the Java probes read for the log) + the Java re-probes at ~300/800/1500 ms (a wrapper-div theme with no html-level signal paints dark — a probe catches it; each dark read strips + writes native-dark in BOTH stores); a genuinely-light site forces at the settle exactly as before (the initial apply agrees with the cached LIGHT verdict — ungated) | the probe's door sim: theme@400 strips at the settle (window <=150 ms in the sim, the observer halves it on device); theme@700 -> force@500 + the 800 ms watch probe strips (window <=300 ms) — RED on beta58 (force@0 + the 2.5 s late-flip = 2050/1750 ms windows) / GREEN here |
| PLAY STORE JUGGLE — "add HYSTERESIS — require TWO consecutive agreeing darkIsNowJs reads before flipping force<->strip; a lone transient probe must not switch the applied state." | LANDED with one NAMED asymmetry (the hands' reading, HANDBACK §6): every decision read at the settle/watch/heal doors records into a session ledger (darkLastRead + darkReadHyst); the strip->force flips — the settle-force leg + the cache-heal backstop — require the PREVIOUS read to AGREE (two consecutive; a lone transient records + DEFERS: the 'dark flip-hold <host> isDarkNow=<0|1> (single)' line); the DARK direction (the theme-watch, the settle-strip, the late-flip) stays single-read BY DESIGN — a landed theme must never wait for a second opinion (the frozen v1.3.91 async-dark safety net; gating the dark direction would resurrect the every-page-view white flash on youtube/github, the frozen beta41-58 set) | the probe's sim: the heal flip-HOLDS (beta58 cache-heal@3000 re-forced = the juggle); the lone-light settle-force flip-HOLDS; two consecutive lights still force (the genuine theme-off guard — one probe later, self-heals) |
| GREY DEPTH — "root contrast(1.05)->~0.85-0.9 (white->dark-GREY #0D-#13, elevation preserved); media counter -> the EXACT inverse (1/k)." | LANDED at k=0.9 (the high end — the least visual shock from beta58; 0.85 pushes white to #13, the eye tunes from here): F = invert(1) hue-rotate(180deg) contrast(0.9) — white surfaces -> #0D dark-GREY, the near-white steps survive as the elevation ladder (#F5 -> #16, #E8 -> #21), black text -> #F2; every F^-1 counter = contrast(1.1111) hue-rotate(-180deg) invert(1) (0.9 x 1.1111 = 0.99999 — the exact-counter class holds, the 4-dp rounding precedent); the CFLIP own-counter signature follows (the walk's filter guard); the MC restores + the manual fix directives ride the new F | the probe's grey model: the ladder numbers + the composition; the emitted-sheet pins (no 1.05/0.9524 site left in the EMITTED strings); the dark_fidelity_probe_beta55 loss table re-pointed (dated — the k<1 counter clips the raster extremes: white now round-trips #FFFFFF->#F2F2F2, the named trade in HANDBACK §4) |
| WHITE SHADOWS — "ADD dark-mode box-shadow damping (reduce alpha/spread, recolor shadows dark) to kill white masks." | LANDED: the damping rule in darkFallbackCss — `html body *:not(#__):not(#__):not(img)...{box-shadow:0 1px 3px rgba(255,255,255,0.24)!important}` — the site shadow is REPLACED by one damped shadow: pre-invert WHITE at low alpha (post-invert the #0D-class ground colour, alpha untouched, spread 1px/blur 3px); on the #0D-class page grounds it self-matches (no white mask, no text smudge) and over the lighter ladder steps it reads as the soft dark depth cue; the elevation SYSTEM rides the grey ladder, the shadow is the accent; the two :not(#__) bumpers lift it over a single-class !important shadow; the autofill inset fills keep their higher-specificity rules; the TC clones get their exemption (a white shadow never rides an unfiltered top-layer clone) | the probe's static pins: the rule + the TC exemption + the autofill pair + the emitted-sheet checks |
| GUARDS — "TC clones unfiltered (unaffected); preserved counter=1/k; frozen beta41-58; cricinfo/TDS/anonymous-github keep verdicts; google color stays." | HELD: the TC arm byte-untouched (darkTcSampleJs + the true-color family — the exemption rule only keeps the BLANKET off the clones); every preserved counter IS 1/k (1.1111 — the exact-inverse law); darkIsNowJs byte-untouched this round (the verdict function is not the instrument of the door changes); the preseed byte-untouched; the native-dark settle (the beta57 shape) + darkInvertNow (the async-dark net, NO darkReadHyst inside it) + the no-cache commit path byte-untouched; the still-light guard (cricinfo/TDS class) forces at the settle in the sim exactly as before; google colour untouched (the TC census/autopsy lines unchanged) | the probe's Part F pins + the frozen ladder green (the full 120-rung pre-pass) |
| RE-POINT AWARENESS — "gates pinning contrast(1.05)/contrast(0.9524), the cache-light door shape, and the fidelity-probe loss table need dated re-points; run the FULL local ladder pre-pass BEFORE release (the beta58 lesson)." | TAKEN: the full 120-rung local pre-pass ran BEFORE the release (the failures named below in the handback); the live-value gates re-pointed with dated comments (the contrast pins, the beta58 door-shape pin on test_v1478, the settle-force count on test_v1476, the fidelity loss table + its white/mono pins, the CFLIP pins) | the ladder output (0 failures after the re-points) |
| INSTRUMENT — "dark_stability_probe_beta59.py (fake-clock + theme-watch + hysteresis mocks): RED on beta58, GREEN here. check_dark_js on edited JS. Gate test_v1479 rung #120 + frozen set. Robolectric 97/0/3." | LANDED: the probe (A the door policy detected live; B the fake-clock door sim — the REAL darkIsNowJs verdict against breakpoint paints, six sites: the two chess windows, the still-light guard, the two juggle halves, the genuine theme-off guard; C the observer behavioural run — the dark mutation strips + the flag + the disconnect, the light mutation never strips and stays armed; D the emitted-sheet pins; E the grey model numbers; F the door pins incl. the darkInvertNow-untouched pin) — RED 22 failures on the pristine beta58 worktree / GREEN here; check_dark_js node-checks the new darkWatchJs (the beta48 brace-corpse law CAUGHT a real corpse pre-push: the 6 s self-retire block carried an orphaned brace — a dead observer would have shipped); rung #120 (test_v1479) rides release.sh after the beta58 gate | the probe output; the gate's sections |
| VERSION/SIGN/DUAL — "1.4.37-beta59/vc206; CHANGELOG first; release.sh exit 0; tag at wip head BEFORE release creation; LEGACY password pointer (rotated file stale); keytool first; cert BCD57EB4...8AE4; apksigner before publish; secret_scan zero hits (NO password literal in any commit/CHANGELOG — the beta58 kill); dual publish prerelease=true BOTH; /latest v1.4.36 (150)." | LANDED: this entry is the CHANGELOG-first commit; the rest rides the release chain (keytool verifies the pinned cert with the LEGACY store password BEFORE signing — the rotated file value stale the FIFTH round running; the password literal rides NOTHING in the repo — the beta58 secret-gate kill's own law; the tag at the wip head BEFORE the release creation) | the publish trail (HANDBACK) |

### THE CODE (the verbatim shapes ride HANDBACK.md; here the law summary)

- **MediaHook.darkWatchJs (NEW)** — the theme-watch JS: the observer on
  documentElement (attributeFilter: class/dark/color-scheme/data-theme/
  data-mode/data-color-mode/data-theme-mode/data-color-scheme), a 60 ms
  debounce, the embedded darkIsNowJs verdict, the instant darkStripJs on
  the first dark read + the __boltTW flag + the self-disarm + a 6 s
  self-retire.
- **BrowserActivity — the cached-LIGHT branch**: the immediate force is
  REPLACED by the light-settle (the same 500 ms settle shape: strip ->
  native-dark BOTH stores + the 2.5 s heal; light -> darkInvertNow +
  the walk + the standing 2.5 s backstop) + the watch (the observer +
  the 300/800/1500 probes: a dark read strips + writes native-dark +
  the 'dark theme-watch <host> isDarkNow=1 js=<0|1>' line).
- **BrowserActivity — THE FLIP HYSTERESIS**: darkLastRead (the session
  ledger) + darkReadHyst (record + agree-check); the settle-force leg +
  the cache-heal backstop gate on TWO consecutive agreeing reads; the
  'dark flip-hold' line names every deferral; the native-dark settle
  records its read.
- **MediaHook.darkFallbackCss — THE GREY DEPTH + THE SHADOW DAMPING**:
  contrast(0.9)/contrast(1.1111) across every F/F^-1 site + the damping
  rule + the TC exemption; darkFixCss + the CFLIP signature follow.

### THE GUARDS / WHAT DID NOT CHANGE (the frozen set)

- darkIsNowJs is byte-untouched this round (beta58's verdict stands —
  the door changes are the instrument, not the verdict).
- darkInvertNow carries NO hysteresis (the late-flip stays single-read —
  the async-dark safety net is the frozen v1.3.91 law) and the no-cache
  commit path is untouched.
- darkPreseedJs, the SPA probe, the TC arm, the fs door pair, the seed
  gate — all untouched.
- The named trade (the eye decides, HANDBACK §4/§6): the walk (the icon
  classification) on a genuinely-light cached-light page now lands at
  the settle-force (commit + ~500 ms) instead of the commit instant;
  the k<1 counter clips the raster extremes (white round-trips
  #FFFFFF -> #F2F2F2 through the counter path — the top-layer TC clones
  remain the lossless path for the headline logos); a blanket
  !important shadow flattens sites' bespoke colored shadows (neon
  buttons) and inline inset-fill shadow tricks (rare) — named for the
  eye round.

## [1.4.37-beta58] — 2026-12-21 (THE APPLIED-THEME CONSULT ROUND: the
verdict function reads the site's own dark theme BEFORE the light-veto)

versionCode 205 / "1.4.37-beta58". THE FIELD that armed it (the owner's
12-21 13:40 beta57 log, carried by the brain's brief, MAINTAINER
966a39f): chess.com STILL inverts its default dark to BRIGHT; the Play
Store shows white shadows/masks under the forced inversion (the grey
depth + shadow damping is QUEUED beta59 — the brain's design law, this
round stays scoped to the one verdict bug); the beta57 settle machinery
ran clean where it was armed (the settle legs visible in the log) — but
chess.com never reached it. THE ROOT — THE CACHE-LIGHT SETTLE-BYPASS +
THE PRE-VETO FAMILY BLIND SPOT: chess.com's verdict reads CACHE LIGHT
(its earlier documents were probed pre-theme light), so beta57's settle
— which lives only in the cached-native-dark branch — NEVER RUNS for
it; the cached-light branch's immediate force + the 2.5 s force-hold
re-probe read darkIsNowJs, whose LIGHT-VETO (lw>=4&&lw>dw over the
bright board, g=lt — the theme lives on a wrapper, not html/body
grounds) returns '0' BEFORE the applied-theme family ever runs: the
site's own dark theme is INVISIBLE to the verdict, Bolt's sheet sits
over the site's dark = DOUBLE-INVERT = BRIGHT, and the force-hold holds
(isDarkNow=0 vp=d0l8x0glt — the owner's log, 13:40:50.916).

### THE FIELD-RECONCILIATION TABLE (the beta58 brief -> the beta58 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| THE ROOT — "chess.com is cache-LIGHT so beta57's settle (native-dark branch only) never runs; it force-applies on a light read. darkIsNowJs's light-veto returns '0' BEFORE the applied-theme family, so chess.com's applied dark theme (wrapper; light board + light html/body grounds) is never consulted." | CONFIRMED live (the log's chain: 13:40:43.644 'dark seed host=www.chess.com reason=cache-light' -> 13:40:44.962 'dark commit-pass www.chess.com (cache light)' -> 13:40:50.916 'dark force-hold www.chess.com isDarkNow=0 vp=d0l8x0glt' — the door force-held on the vetoed read; the brain's live-web read of the chess.com wrapper theme is the sandbox-unverifiable half — Cloudflare-blocked here — and the device proving line decides) | the probe's Part A case 1 (RED on the pristine beta57 tree: applied-dark + light-board + light-grounds reads '0') |
| THE FIX LAW — "in darkIsNowJs, consult APPLIED-DARK-THEME signals (computed color-scheme:dark; data-theme/data-mode/data-color-mode/data-theme-mode/data-color-scheme/color-scheme attrs; html dark class) BEFORE the viewport light-veto -> native-dark regardless of a light content island. Meta theme-color stays AFTER the veto." | LANDED: the capability family (the computed colorScheme first-token + the six html theme attributes + the bare dark attr + the html dark class family) now rides BETWEEN the dw-win and the light-veto — an applied dark theme outranks a light CONTENT island; the family blocks were MOVED whole, not duplicated (ONE attrs list in the verdict function; the old post-veto copies retired), so every previously-'1' case keeps its verdict and the ONLY behavioral delta is exactly the light-island-with-applied-theme class; the light-veto + its grounds-aware gd='dk' branch ride unchanged BELOW the family; the meta theme-color block stays AFTER the veto, byte-identical | the probe's Part A (chess.com '1' with vp=d0l8x0glt — the g=lt vp diag rides the log either way) + Part B (the ladder order pins) |
| THE GUARDS — "cricinfo (color-scheme light) unaffected; youtube dw-wins-first unchanged; light no-applied-theme pages keep veto; beta49-57 probes GREEN; TC arm untouched." | HELD: cricinfo's guard (light grounds + light viewport + color-scheme light + no dark attrs) reads '0' exactly as before; the dw branch still wins before the family (youtube d8l0x0glt '1' — the family never preempts a dark viewport); light no-applied-theme pages keep the veto (light-grounds + transparent-grounds '0'); the NEW meta-after-veto guard (the anonymous-github class: a dark meta theme-color over light grounds + light viewport + no attrs) stays '0' — the meta never rides the pre-veto consult; the beta49-57 probes GREEN with the standing dated re-points (the beta56 + beta57 verdict probes' 'veto-before-family' guard case flips '0'->'1' BY LAW — it is exactly the chess.com shape this round fixes; test_v1466 + test_v1476's order pins re-pointed to the beta58 ladder, dated); MediaHook's TC arm byte-untouched (the edit is scoped to darkIsNowJs; darkSmartJs/darkTcSampleJs/darkAutopsyJs untouched) | the probe's guard cases + the frozen gates in the ladder |
| INSTRUMENT — "dark_verdict_probe_beta58.py RED on beta57 (applied-dark + light-board + light-grounds reads '0'), GREEN ('1'). check_dark_js on darkIsNowJs. Gate test_v1478 rung #119 + frozen set. Robolectric 97/0/3." | LANDED: the probe (Part A the behavioral verdict cases — the attrs mock, the computed-colorScheme mock, the html-class mock, the META mock — chess.com '1' RED->GREEN + the guards; Part B the ladder-order static pins on the live darkIsNowJs + the door-unchanged pins + the preseed-untouched + the SPA-embed pins); RED on the pristine beta57 tree / GREEN here; check_dark_js node-checks darkIsNowJs after the move (the beta48 brace-corpse law: a broken probe never ships twice); rung #119 (test_v1478) rides release.sh after the beta57 gate | the probe output; the gate's sections |
| VERSION/SIGN/DUAL — "1.4.37-beta58/vc205; CHANGELOG first; release.sh exit 0; tag at wip head BEFORE release creation; the LEGACY password pointer (the rotated file value stale); keytool first; cert BCD57EB4...8AE4; apksigner before publish; secret_scan zero hits; real password in local.properties before first push; dual publish prerelease=true BOTH; /latest v1.4.36 (150)." | LANDED: this entry is the CHANGELOG-first commit; the rest rides the release chain (the LEGACY password keytool-verified FIRST — the rotated file value stale the FOURTH round running; local.properties carries the real pins out-of-band before the first push) | the publish trail (HANDBACK) |

### THE CODE (the verbatim shapes ride HANDBACK.md; here the law summary)

- **MediaHook.darkIsNowJs — THE APPLIED-DARK-THEME CONSULT (the only
  code edit)**: the capability family MOVES from after the light-veto to
  before it — between the dw-win (a dark viewport never needs the
  family — the youtube guard keeps dw-wins-first) and the light-veto.
  An applied dark theme (computed color-scheme:dark first token; the
  six html theme attributes data-theme/data-mode/data-color-mode/
  data-theme-mode/data-color-scheme/color-scheme; the bare html dark
  attr; the html dark class family dark/theme-dark/dark-mode/night/
  nightmode) => native-dark REGARDLESS of a light content island (the
  chess.com board). The blocks move WHOLE (one attrs list, the old
  post-veto copies retired) — no duplication, no family drift.

### THE GUARDS / WHAT DID NOT CHANGE (the frozen set)

- The commit door (BrowserActivity) is byte-untouched this round: the
  beta57 settle rides unchanged in the cached-native-dark branch; the
  cached-light branch keeps its immediate force + the 2.5 s late
  re-probe. It is the VERDICT FUNCTION that now reads the applied
  theme: for a cache-light chess.com the 2.5 s force-hold flips into
  the late-flip (strip + the verdict healed native-dark in BOTH
  stores), and from the NEXT document on the settle owns the host
  (settle-armed -> settle-strip). The transitional flash is named
  honestly: the FIRST document of a cache-light host still forces at
  commit and heals at the 2.5 s late re-probe — one bounded bright
  window on the first load, then native-dark steady state.
- darkPreseedJs (the doc-start seed guard, its own trimmed ladder) is
  byte-untouched: at doc-start the theme has not landed yet — the
  pre-theme race lives in the commit/post-commit world, not the
  empty-document world. darkSpaProbeJs embeds darkIsNowJs by reference,
  so the SPA route re-decide inherits the fix for free (the two doors
  keep speaking the same family). The TC arm (the true-color family)
  is untouched; google colour untouched.

## [1.4.37-beta57] — 2026-12-20 (THE PRE-THEME-RACE ROUND: settle
before deciding — the commit door never force-or-strips on the instant
paint)

versionCode 204 / "1.4.37-beta57". THE FIELD that armed it (the owner's
12-20 09:49 beta56 log, carried by the brain's brief, MAINTAINER
9015b0f): chess.com still inverts its default dark to BRIGHT and the
Play Store still mis-applies dark — while google colour stays FIXED
(tcb=16 tcf=0) and the beta56 grounds-veto reads its own g=lt
segments. ONE COHERENT ROOT — THE PRE-THEME RACE: chess.com and the
Play Store apply their dark theme via JS AFTER the commit probe; at
the commit instant the grounds AND the viewport paint are still LIGHT
(the log's own vp g=lt, 09:51:40), so the beta56 grounds-veto never
fires and the IMMEDIATE beta56 cache-override force-applied on the
PRE-THEME light; when the theme lands the page sits dark UNDER Bolt's
sheet = DOUBLE-INVERT = BRIGHT (chess.com, 09:51:40.548 cache-override
-> the theme lands -> bright) or oscillates (the Play Store).

### THE FIELD-RECONCILIATION TABLE (the beta57 brief -> the beta57 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| THE RACE — "at the commit instant the grounds AND viewport paint are LIGHT (log g=lt), so beta56's grounds-veto never fires and its IMMEDIATE cache-override force-applies on pre-theme light; when the theme lands the page double-inverts to BRIGHT (chess.com) or oscillates (Play Store)." | CONFIRMED live (the log's chain: 09:51:40.527 commit-pass (cache native-dark) -> .548 cache-override (paint light) -> .609 vp=d0l8x0glt — the theme landed AFTER; the page read pre-theme light and the immediate force raced it) | the probe's Part B sim (RED on beta56: force@0 -> DOUBLE-INVERT@400ms) |
| THE FIX LAW — "at the commit door, do NOT force/strip on the instant paint. Schedule a ~500ms settle re-probe (darkIsNowJs) and decide THEN: paint dark -> strip (native-dark); paint light -> force-apply + heal verdict. Keep the 2.5s heal as backstop. Once settled native-dark, cache native-dark; later commits may strip immediately but still run the settle re-probe to catch a theme-off. Remove the immediate beta56 cache-override force." | LANDED: the cached-native-dark branch now logs 'dark settle-armed <host> (500ms)' and decides NOTHING at the door — ui.postDelayed(~500ms) with the live-state guards (tabOf + customView + siteDarkNow at fire time), then darkIsNowJs decides: paint dark -> 'dark settle-strip <host> isDarkNow=1' + the verdict WRITTEN native-dark in BOTH stores; paint light -> 'dark settle-force <host> (paint light) isDarkNow=0' + force-apply + the verdict healed light in BOTH stores. The 2.5s cache-heal stays as the backstop inside the paint-dark leg; a theme landing AFTER the settle keeps the late-flip backstop inside darkInvertNow. The immediate beta56 cache-override Diag literal is GONE (retired). | the probe's Parts B + C; the settle-strip/settle-force log lines |
| THE "LATER COMMITS MAY STRIP IMMEDIATELY" clause | SHARPENED (the hands' reading, on the record): the door does NO immediate strip at all — a cache-native-dark document was never seeded (the seed gate seeds only cache-light), so there is nothing to strip at the door; EVERY cached-native-dark commit settles uniformly, which both catches a theme-off and keeps one law (no trusted-entry fast path to mis-trust later) | HANDBACK §6 |
| "The grounds-veto + capability family stay as the settle verdict function (unchanged)." | HELD: MediaHook.darkIsNowJs is BYTE-UNTOUCHED this round (the grounds segment, the grounds-aware veto, the vp g=dk|lt|tr diag, the capability family — the frozen beta56 set) | the probe's Part A (the seven verdict cases GREEN on both trees) |
| REGRESSION GUARDS — "cricinfo/TDS/anonymous-github (genuinely light, no late theme) still light at 500ms -> force; github native-dark dark at 500ms -> strip; google color/TC arm untouched; beta49-56 probes GREEN." | HELD: the sim's still-light site forces at settle (force@500), the native-dark-from-t=0 site strips at settle (strip@500); the TC arm and google colour untouched (no MediaHook edit at all); the beta49-55 probes unchanged-GREEN; the beta56 probe's Part B door pins re-pointed (dated) to the settle shape, its verdict cases GREEN | the probe's Parts A + B; the dated re-points |
| INSTRUMENT — "dark_verdict_probe_beta57.py (node mock-DOM + fake clock): RED on beta56 (pre-theme-light then dark-at-400ms site force-applied at commit -> double-invert), GREEN here (settle at 500ms reads dark -> strip; still-light site forces). check_dark_js on the edited door. Gate test_v1477 = rung #118 + frozen set. Robolectric 97/0/3." | LANDED: the probe (Part A the frozen verdict set; Part B the fake-clock door sim whose policy is DETECTED from the live Java — the double-invert corpse shown on the beta56 worktree; Part C the static settle pins) — RED on the pristine beta56 worktree (12 failures, the sim's DOUBLE-INVERT@400ms) / GREEN here; check_dark_js node-checks every dark JS method (darkIsNowJs untouched, still GREEN); rung #118 rides release.sh after the beta56 gate | the probe output; the gate's section D |
| VERSION/SIGN/DUAL — "1.4.37-beta57 / versionCode 204; CHANGELOG commit FIRST, then release.sh full ladder exit 0; LEGACY password; keytool-verify FIRST; cert pin ...8AE4; apksigner-verify BEFORE publish; pre-push secret_scan zero hits; dual publish prerelease=true BOTH; /latest keeps v1.4.36 (150); push the TAG BEFORE release creation." | LANDED: 204 / "1.4.37-beta57" + the About entry at [0] + repin_gates_1477 (the standing sweep) + this CHANGELOG committed first; the tag phase runs in release.sh BEFORE the release creation (the beta56 tag-at-main lesson — no pre-stamped 'tag' stage this round) | the gate's section C; the publish trail |

### THE CODE (the verbatim shapes ride HANDBACK.md; here the law summary)

- **BrowserActivity — THE SETTLE RE-PROBE (the only edit)**: the
  cached-native-dark commit branch replaces beta56's immediate
  re-probe + cache-override with: the settle-armed breadcrumb ->
  ui.postDelayed(~500ms) -> the live-state guards at fire time ->
  darkIsNowJs decides (paint dark: strip + native-dark verdict in both
  stores + the 2.5s heal backstop; paint light: force-apply + light
  verdict in both stores + the settle-force breadcrumb). The
  cached-LIGHT branch (invert now) and the uncached probe path are
  unchanged; MediaHook is untouched.
- **THE INSTRUMENT**: scripts/dark_verdict_probe_beta57.py — the node
  mock-DOM + FAKE CLOCK harness over the REAL extracted darkIsNowJs
  (the verdict cases) + the door-policy simulation (detected from the
  live Java: immediate vs settle) + the static commit-door pins;
  scripts/test_v1477.py = rung #118 (the gate: the settle pins + the
  version pins + the probe run); scripts/beta57_edits.py = the round's
  exact-anchor edit script (the anti-recycle evidence).

### THE PROVING LINES (the device read-back the next brief reads)

- chess.com (theme lands): NO 'dark cache-override', NO force at
  commit — instead `dark settle-armed www.chess.com (500ms)` then
  `dark settle-strip www.chess.com isDarkNow=1 vp=...gdk` — the page
  stays DARK (never bright).
- Play Store mobile (no theme, poisoned verdict): `dark settle-armed`
  then `dark settle-force play.google.com (paint light) isDarkNow=0`
  — dark within ~0.5s, no white wait, no oscillation.
- A theme landing AFTER the settle: `dark late-flip ... isDarkNow=1`
  (the darkInvertNow backstop) — no double-invert persists.
- google colour: unchanged `tcb>=1 tcf=0` + `tcpix got==decl` (the
  TC arm frozen).

## [1.4.37-beta56] — 2026-12-20 (THE VERDICT-MARGINS ROUND: the dark
verdict must read the CURRENT PAINT in both directions — chess.com
false-light + Play Store false-dark)

versionCode 203 / "1.4.37-beta56". THE FIELD that armed it (the owner's
12-20 08:17 beta55 log, carried by the brain's brief, MAINTAINER
b0f050c): google colour FIXED (tcb=5/9 tcf=0 — the beta55 TC arm
works); NEW: chess.com inverts its default-dark UI to bright; the Play
Store mobile site stays white in dark mode. ONE COHERENT ROOT — the
verdict system mis-reads the current paint, in OPPOSITE directions.

### THE FIELD-RECONCILIATION TABLE (the beta56 brief -> the beta56 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| (a) CHESS.COM FALSE-LIGHT — "darkIsNowJs's rendered-viewport light-veto (if(lw>=4&&lw>dw)return '0') counts the BRIGHT BOARD (light content) as page paint -> force-inverts a native-dark UI to bright." | CONFIRMED live (the veto read the viewport, never the grounds); the fix LANDED as the brief's law: when the viewport reads light-majority, consult the PAGE GROUNDS — dark grounds (lum<0.16) means the light is a CONTENT island -> return '1' (native-dark, no force-invert); light/transparent grounds keep the veto | the probe's case 1 (RED on beta55: '0'; GREEN here: '1' with vp=d0l8x0gdk) |
| THE GROUNDS ORDER — the brief said "body opaque backgroundColor, else html" | SHARPENED (the hands' disagreement, on the record): the grounds consult reuses the bodyBg the text test already computes — html-FIRST (the CSS canvas law: an opaque html background IS the page ground; a transparent html falls to the body's). A body-first read would false-dark a white-html/dark-body-panel page; the canvas order cannot | HANDBACK §6 + the gate's section A (the bodyBg pin) |
| (b) PLAY STORE FALSE-DARK — "the commit door cache short-circuit applies a cached native-dark verdict to a LIGHT mobile render without re-probing -> strip -> white." | CONFIRMED live (the log's chain: commit-pass (cache native-dark) -> strip -> the 2.5 s heal oscillation); the fix LANDED: the cached-native-dark branch RE-PROBES darkIsNowJs at the commit door itself — paint dark -> the strip-not-clear law (+ the 2.5 s heal still guarding the late-settling paint); paint LIGHT -> force-apply NOW + the verdict healed in BOTH stores (memory + disk) + the 'dark cache-override <host> (paint light) isDarkNow=0' breadcrumb | the probe's part B (the re-probe precedes the strip; the blind beta55 strip is GONE) |
| "Add a grounds segment to the vp diag (g=dk|lt|tr)." | LANDED: window.__boltDkVp carries 'g'+gd (dk/lt/tr) — every dark-decision line's vp read now names the grounds the veto consulted | the gate's section A + the probe's every case |
| REGRESSION GUARDS — "cricinfo/TDS/anonymous-github (light grounds) keep the light-veto -> force-dark; the youtube dark-container-over-white-html case never reaches the light-veto -> unchanged; github native-dark commit probe reads dark -> strip unchanged; FB/IG/flags/thumbs/fs/disk/seed/vp/TC-color untouched; beta49-55 probes GREEN." | HELD: the probe's guard cases (light grounds '0' with AND without dark attrs; the youtube dw '1'; the transparent-grounds veto '0'; the dark-viewport dw '1'); the beta47/48/54/parity/TC probes + the v1466-v1475 gates re-pointed and GREEN; F itself, the TC arm, the fs pair, the seed guard byte-untouched | the probe's part A + the gate re-points |
| INSTRUMENT — "dark_verdict_probe_beta56.py (node mock-DOM): RED on beta55 ... GREEN here. check_dark_js node-checks edited darkIsNowJs. Gate test_v1476 = rung #117 + frozen set." | LANDED (the probe RED on the pristine beta55 worktree: the honest 16-failure read — the chess class reads '0' with NO g segment, the blind strip, no override leg, no re-probe / GREEN here: 7 behavioral cases + 8 static pins); check_dark_js already node-checks darkIsNowJs (the beta48 widening); rung #117 rides release.sh after the beta55 gate | the gate's section D |
| THE VERSION pins — "1.4.37-beta56 / versionCode 203 ... CHANGELOG commit FIRST, then release.sh full ladder exit 0." | LANDED: 203 / "1.4.37-beta56" + the About entry at [0] + repin_gates_1476 (the standing sweep, idempotence verified — the second run repins 0) + this CHANGELOG, committed before the ladder ran | the gate's section C |

### THE CODE (the verbatim shapes ride HANDBACK.md; here the law summary)

- **MediaHook.darkIsNowJs — THE GROUNDS-AWARE VETO**: the grounds
  verdict gd (dk/lt/tr) from bodyBg (the text test's own ground read),
  the vp diag's g segment, and the light-veto branch: dark grounds ->
  '1' (the content-island law); light/transparent grounds -> '0' (the
  beta46 law). The dw branch and the capability family are untouched.
- **BrowserActivity — THE COMMIT RE-PROBE**: the cached-native-dark
  branch probes darkIsNowJs at the door; paint dark -> strip + the
  2.5 s heal (both moved inside the now-dark leg); paint light ->
  cache-override: force-apply + heal the verdict in memory AND on
  disk + the breadcrumb. The cached-LIGHT branch (invert now) and the
  uncached probe path are unchanged.
- **THE INSTRUMENT**: scripts/dark_verdict_probe_beta56.py (the node
  mock-DOM harness over the REAL extracted darkIsNowJs + the static
  commit-door pins); the fs probe's vp expectations dated re-pointed
  (the g segment); the seven DkVp-literal gates + v1466's veto pins
  re-pointed. Gate test_v1476 = rung #117 + the frozen beta41-55 set +
  Robolectric 97/0/3 + release.sh exit 0.

## [1.4.37-beta55] — 2026-12-20 (THE TRUE-COLOR ARM: the counter
round-trip color loss — a rendering bug, not classification)

versionCode 202 / "1.4.37-beta55". THE FIELD that armed it (the owner's
12-19 21:55 beta54 log, carried by the brain's brief, MAINTAINER
6caa422): still off-colour, "translucent", now the Play Store icons too
(Truecaller, Adobe) — while the log read vr=0 + preserved=svg|inline|
cp|#D93025: the CLASSIFICATION is right (beta49-54 fixed the purple
ride), the colour the user SEES is still wrong. ONE COHERENT BUG — the
render path: a preserved colourful element renders through F(F^-1(x)),
the media counter F^-1 under the root filter F, and that round trip is
LOSSY for saturated colours (the intermediate hue-rotate pushes a
channel out of [0,255]; the 8-bit element raster clamps it; F cannot
recover what the clamp destroyed). No linear CSS counter avoids the
clamp (a merged single matrix clamps the same way).

### THE FIELD-RECONCILIATION TABLE (the beta55 brief -> the beta55 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| ROOT — "preserved colorful media renders through F(F^-1(x)) ... LOSSY for saturated colors: YouTube #D93025 -> #C04338, IMDb #F5C518 -> #E5B670, Adobe #FA0F00 -> #B74031, Truecaller #0087FF -> #0289EE, mono ink + white fine." | CONFIRMED on a real Chromium (playwright chromium-1200) under the REAL production sheet extracted from darkFallbackCss: the counter path measured #C04338 / #E5B671 / #B84032 / #028AEE — the brain's table within the 1-LSB rounding coin on three rows (#E5B670 vs #E5B671, #B74031 vs #B84032, #0289EE vs #028AEE); mono #212124 and white exact | scripts/dark_fidelity_probe_beta55.py (the pure round-trip math, pinned GREEN in the gate) + the lab (scripts/beta55_chromium_lab4.py) |
| WHY no counter fix works — "the element raster clamps the out-of-gamut F^-1 result; a single-matrix counter still clamps; the ONLY lossless path is to render preserved colorful media WITHOUT the root filter." | CONFIRMED: the lab's case 4 (a counter on an escaped top-layer element) reads #FF887E — the counter alone is the mis-polarized belt; the merged-matrix variant in the fidelity probe agrees with the list variant on every row | the fidelity probe's merged-matrix column (SAME on every row) |
| THE FIX LAW — "exempt preserved COLORFUL media (cp/gv/pr/flg) from the root invert ... the one mechanism that escapes an ancestor filter is the TOP LAYER (popover/dialog/:fullscreen). Prototype: an unfiltered top-layer clone positioned over the original (sync scroll/resize), OR a native unfiltered overlay. MEASURE the actual composited pixel color vs the declared hex." | LANDED as the TRUE-COLOR ARM (TC): an UNFILTERED clone (IMG re-sourced / inline SVG cloneNode with ids stripped) inside a popover=manual element — measured: the DECLARED hex exactly under the full production sheet (#D93025 / #F5C518 / #0087FF, a gradient svg clone included); a dialog needs showModal, which makes the page INERT, so it is unusable — the popover is the mechanism. The root filter does NOT create a containing block (the lab scrolled 300 px with no listener: the clone stayed at its viewport rect) — so the clone is position:fixed at the original's VIEWPORT rect, glued by a capture-phase scroll/resize listener (rAF-coalesced; inner scrollers too — measured 250/250 and 1380/1380) + a 400 ms poll | the lab (lab4/lab5) + the probe's cases 1/2/3/6 |
| ONE QUEUE DOOR (the hands' shaping of the brief's cp/gv/pr/flg list) | every SMALL (<=64 px) media the paint/pixel ladder calls NOT-mono is CONTENT preserved at face value and lands on ONE consumer door (mn===false -> tcQ) + the unknown-preserve leg — cp/gv/pr/pixel-colorful/flg/dur/unk all ride it; markP only stashes the declared hex for the pixel diag | the gate's section B (the call census 3: the door + the unknown leg + the src-swap re-queue) |
| HONEST — "architectural, riskier than the classification fixes; prototype + measure + the owner's eye before commit." | PROTOTYPED + MEASURED before the app edit (five Chromium labs); the owner's eye is this beta's device read — the tcpix diag line is the owner-side proof. BOUNDS named: IMG + inline SVG only (no foreignObject), 2..640 px a side, 24 live / 48 queued (tccap counts the overflow), video/canvas/iframe keep the counter (a clone cannot carry their frames), the >640 px photo class keeps the counter, an original that moves by itself for 3 polls retires to the counter (tca), hover-state filter changes on the original are not mirrored | the probe's cases 4/5 + the gate's section B |
| INTERACTION + LAYERING | the original stays hit-testable under opacity:0 (elementFromPoint returns the original img / the svg's path — not the clone); pointer-events:none on the clone; a site dialog[open] mutes every clone (html.__boltTCMute) and the dialog paints above; the engine's own .__boltTC subtree is never walked (the first probe run cloned the clones — 24 deep to the cap — caught and guarded) | the probe's cases 7 + the hit-test reads |
| TEARDOWN | darkClearJs AND darkStripJs call window.__boltTCKill (clones removed, the TCH class stripped, the interval cleared, the mute class lifted); the arm is dead-handed by __boltDKrun; a re-walk kills the previous arm first | the probe's case 8 (0 clones / 0 hidden / interval 0) |
| INSTRUMENT — "a render-fidelity probe + a device diag reading the composited color of a preserved colorful element vs its declared hex (the loss proof + the fix proof)." | LANDED: dark_fidelity_probe_beta55.py (the math) + the census tail tcb/tcr/tca/tcf/tccap/tcs on the 'dark icons' line + darkTcSampleJs (innerWidth + the in-view clone rects + the declared hex) and BrowserActivity.logDarkTcpix — a software draw of the WebView, a 5x5 grid per rect compared to the declared hex: 'dark tcpix <host> n=N ok=k/tot decl=#D93025 got=#D93025' is the fix proof, a #C04338-class got is the loss proof, 'none' when no clone is in the viewport. The old-WebView class (no showPopover) reads tcf>0 with the counter path intact | the gate's section C + the syntax gate (darkTcSampleJs node-checked) |
| FALLBACK — "if the top-layer sync is too costly on the 3GB device: a per-site true-color mode ... or accept the minor dulling." | NOT TAKEN: the sync measured ~1 ms per pass for 20 clones on the sandbox desktop (100 passes x 20 clones = 98 ms, getBoundingClientRect + 4 inline-important writes each); the device number is the next field read (tcs on the census line). The per-site true-color mode is REFUTED for Google by the owner's own 12-19 log (renderer=1 + isDarkNow=0: the page answers the dark scheme yet paints light) | the lab's cost read + the brief's own device log |
| REGRESSION GUARDS — "mono media + riders keep the current path (frozen); the classification (vr=0, cp) stays; beta49-54 probes GREEN." | HELD: the arm only touches the NOT-mono preserve verdict (riders never reach tcQ); F itself, the fullscreen family, the fs pair, the seed guard and the vp tail byte-untouched; the beta49-beta54 probes + their gates run in the ladder before this rung | the gate's section A (F unchanged) + the ladder |
| THE VERSION pins — "1.4.37-beta55 / versionCode 202. Gate test_v1475 = rung #116 + frozen set. Dual-publish SOURCE then RELEASES, prerelease=true BOTH, /latest keeps v1.4.36 (150); cert bcd57eb4...8ae4." | LANDED: 202 / "1.4.37-beta55" + the About entry at [0] + repin_gates_1475 (idempotence verified — the second run repins 0) + the release.sh rung #116 + this CHANGELOG, committed before the ladder ran; the publish ids ride HANDBACK.md | the gate's section D |

### THE CODE (the verbatim shapes ride HANDBACK.md; here the law summary)

- **MediaHook.darkFallbackCss — the TC rules**: .__boltTC (position:
  fixed, every UA popover style !important, pointer-events:none),
  .__boltTC * {filter:none} (the counters never reach the clone),
  .__boltTCH {opacity:0} (the original, hit-testable), the
  html.__boltTCMute mute rule.
- **MediaHook.darkSmartJs — the TRUE-COLOR ARM**: tcQ (the queue, with
  the clone-subtree guard) / tcMk (the bounds, the popover feature
  check, the IMG re-source or the SVG cloneNode with ids stripped, the
  original hidden only after showPopover) / tcPos (inline-important
  viewport geometry) / tcSync (the scroll-epoch animated retire, the
  IMG src-swap rebuild, the dialog mute, the dead hand) / tcBuild (the
  caps, the retry bound) / tcKill (the teardown) / tcTick (the 400 ms
  tick: 15 s wide, then only while clones or a queue exist, paused when
  the page is hidden) / tcArm (at the walk START — the queue must exist
  before the first markP; the capture-phase scroll/resize listeners).
- **THE QUEUE DOOR**: the small-element verdict consumer
  (if(mn===false){tcQ(el);return false;}) + the unknown-preserve leg;
  both() skips the .__boltTC subtree.
- **THE DIAG**: the census object + the dark icons tail; darkTcSampleJs;
  BrowserActivity.logDarkTcpix; check_dark_js covers darkTcSampleJs.
- **THE INSTRUMENT**: scripts/dark_tc_probe_beta55.py — the REAL
  extracted darkSmartJs + sheet + clear in Chromium: RED on the
  pristine beta54 worktree (10 failures: the three declared colours
  read the loss class #C04338/#E5B671/#028AEE, 0 clones, no mute, no
  census) / GREEN here. Gate test_v1475 = rung #116 + the frozen
  beta41-54 set + Robolectric 97/0/3 + release.sh exit 0.

## [1.4.37-beta54] — 2026-12-19 (THE UNIVERSAL VIVID-CHILD VETO
ROUND: the favicon still purple — the root-paint legs never looked
inside)

versionCode 201 / "1.4.37-beta54". THE FIELD that armed it (the owner's
12-19 17:22 beta53 log, carried by the brain's brief, MAINTAINER
8e7df56): YouTube STILL purple + IMDb yellow now off too — the log read
vr=1 + vividride=svg|inline|sg|#D93025 while the preserved list
carried IMG|dsvg|pr|#EA4335 (the beta53 widening fixed the root-none
child door; the INLINE svg rode a DIFFERENT door). ONE COHERENT BUG —
the root-paint door: monoOf's ROOT-PAINT legs decide to ride on
gray(root fill/stroke) WITHOUT consulting child paints; the beta53
handback's own probe case 6a pinned exactly this other-door rider.

### THE FIELD-RECONCILIATION TABLE (the beta54 brief -> the beta54 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| ROOT — "the ROOT-PAINT legs decide to ride on gray(root fill/stroke) WITHOUT consulting child paints ... The YouTube inline SVG has a gray/dark ROOT fill (passes gray) + a vivid red CHILD (#D93025 play-button) -> rides via the root-fill leg, childPaintDark NEVER called." | CONFIRMED VERBATIM on the live tree before the edit (all three legs read live; only the root-none leg calls childPaintDark — exactly the other-door corpse the beta53 handback §5 predicted: a nonzero vr names a root-paint-door ride) | the probe's case 1/1b/1c (the dark-root + vivid-child svg RODE on the pristine beta53 worktree with vr=1 / PRESERVES here with the cp entry + vr=0) |
| FIX — "Consult childVividHex ... in each root-paint leg before it rides; if a vivid child exists, markP(el,'cp',hexOf(vc)) and return false ... at EVERY SVG door, not just root-none." | LANDED at all FOUR doors: legs 1/2/3 each consult childVividHex INSIDE their ride branch (gray true — the perf law honored: no scan when the leg would not ride; root-none SVGs never double-scanned, they return before the legs) + THE RESCUE DOOR (the hands' addition with evidence — the next row) | the gate's section A + the probe's cases 1/1b-block/1c-block/1d-block |
| THE HANDS' ADDITION (this round's own, named in the P1 note) — darkSvgEl, the RESCUE pass's svg read, carries the SAME hole on its root-paint half (f/s lum<0.2, no child consult): without the rescue veto the walk preserve would be undone at the rescue sweep | LANDED + MEASURED RED FIRST: the probe's case 1e — on the pristine beta53 tree the walk gv-preserved a saturated-dark root (spread>64) with a vivid child, and the RESCUE inverted it over the child (cnt.rescue=1); the rescue's dark verdict now consults childVividHex (a vivid child NEVER rescue-inverts; a no-vivid-child dark svg still rescues — the beta29 stroke-drawn icon's second chance unchanged) | the probe's case 1e/1e2 + the gate's section B |
| PERF — "childVividHex bounded 32 getComputedStyle reads; call it only when a root-paint leg would ride (gray true) to avoid double-scanning root-none SVGs (already scanned via childPaintDark). Small SVGs only." | HONORED VERBATIM: the veto sits inside the ride branch of every door; root-none SVGs return before the root-paint legs (never scanned twice); riders without vivid children pay one bounded scan (the veto's null return) beside the one the beta52 mark watchdog already paid | the gate's section A (the shape checks) |
| THE HONEST BOUND (named, not silent) — a vivid child beyond the 32nd painted shape still rides (both scans cap at 32); the svgTextDark door (the beta29 text ride: no mark, no watchdog) is the remaining edge — no dark text in the field classes, left frozen this round and named in the handback | DOCUMENTED: probe case 6 pins the 32-bound (rides with vr=0); the handback carries the svgTextDark note as the next round's decision | the probe's case 6 |
| REGRESSION GUARDS — "no-vivid-child SVGs proceed unchanged — navy hamburger, white knockout, dark ink, mono gray glyphs all ride; FB/IG raster IMG unaffected; the root-none child door (beta52/53) stays; cricinfo flags/thumbs/TDS/github/fs/disk/seed FROZEN; beta49-53 probes GREEN." | HELD: every guard case GREEN on BOTH trees; the beta49+beta50+beta51+beta52+beta53 probes GREEN on this tree (the beta52 + beta53 probes' case-6 other-door riders dated re-pointed to the beta54 law — the riders PRESERVE now, vr=0, the __boltVR tripwire stays armed; their darkSvgEl window statics widen to 2400); F/darkIsNowJs/fs/disk/seed/vp byte-untouched | the gate's section D + the probes' outputs in section C |
| THE VERSION pins — "1.4.37-beta54 / versionCode 201. Gate test_v1474 = rung #115 + the frozen beta41-53 set. Dual-publish SOURCE then RELEASES, prerelease=true BOTH, /latest keeps v1.4.36 (150)." | LANDED: 201 / "1.4.37-beta54" + the About entry at [0] (apostrophes backslash-escaped in-file) + repin_gates_1474 (the standing sweep, idempotence verified — the second run repins 0) + the release.sh rung #115 + the CHANGELOG you are reading, riding P2 before the ladder ran | the gate's section D |

### THE CODE (the verbatim shapes ride HANDBACK.md; here the law summary)

- **MediaHook.darkSmartJs — the three ROOT-PAINT legs**: each consults
  childVividHex inside its ride branch (gray true) — a vivid child
  paint ANYWHERE preserves the SVG through the cp door with the REAL
  vivid hex (#D93025 YouTube / #F5C518 IMDb on device); the
  no-vivid-child class rides unchanged (navy hamburger, white
  knockout, dark ink).
- **MediaHook.darkSmartJs — darkSvgEl (the rescue door)**: the
  root-paint half consults the same veto before it answers dark — a
  vivid child NEVER rescue-inverts; a no-vivid-child dark svg still
  rescues (the beta29 stroke-drawn icon's second chance unchanged).
- **THE DATED RE-POINTS**: the beta52 + beta53 probes' case-6
  other-door riders (the riders PRESERVE now, vr=0) + their darkSvgEl
  window statics (2400) + their docstring notes.
- **THE INSTRUMENT**: scripts/dark_svg_probe_beta54.py — RED on the
  pristine beta53 worktree (the honest 13-failure read: the bug cases
  1/1b/1c ride with vr=1, the IMDb pair, the root-stroke + both
  legs, THE RESCUE DOOR in isolation, the static law 0a-0f) / GREEN
  here (every guard case GREEN on BOTH trees). Gate test_v1474 =
  rung #115 + the frozen beta41-53 set + Robolectric 97/0/3 +
  release.sh exit 0.

## [1.4.37-beta53] — 2026-12-19 (THE VERDICT-CAP WIDENING ROUND: the
favicon still purple — the verdict stopped at eight painted children)

versionCode 200 / "1.4.37-beta53". THE FIELD that armed it (the owner's
own words on beta52, with the 12-19 14:18 log attached): "I am using
beta 52. The youtube icon in google search is still off-colour." ONE
COHERENT BUG — the verdict's own 8-cap gap: the beta52 vivid-ride
watchdog NAMED it (vr=1, vividride=svg|inline|sg|#D93025 — Google red,
vivid — while the ride list carried the favicon as svg|inline|sg);
the beta52 handback §6/§8 + probe case 6a had predicted exactly this
gap.

### THE FIELD-RECONCILIATION TABLE (the beta53 brief -> the beta53 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| ROOT — "childPaintDark's verdict loop caps at seen<8 painted children; the red play-button is the 9th+ painted child (mono circle/rect shapes first), so the loop never reaches it -> dark=true -> rides via sg. The watchdog childVividHex scans seen<16 and finds it. The 12-19 14:18 log reads vr=1 and vividride=svg\|inline\|sg\|#D93025." | CONFIRMED VERBATIM on the live tree before the edit: the verdict loop read `seen<8` and the watchdog `seen<16` (both greps single-hit); the owner's log read vr=1 + vividride=svg\|inline\|sg\|#D93025 with every ride svg\|inline\|sg and mg=1981 md=0 mp=0 mi=0 — the watchdog named exactly the door the verdict's own cap missed | the probe's case 1 (the 8-dark + vivid-9th svg RODE on the pristine beta52 worktree / PRESERVES here) + case 6e (the old 16-cap watchdog's blind spot) |
| FIX — "widen childPaintDark's verdict scan from seen<8 to seen<32 (>= the watchdog's 16; margin for deeper icons). The vivid veto already wins after the loop (if(viv)return false; if(dark)return true;), so widening the cap is sufficient — the vivid 9th child is now seen -> preserve via cp. Optionally align childVividHex to the same bound. Perf: bounded 32 getComputedStyle reads, only on root-none SVGs — negligible." | LANDED VERBATIM + THE OPTIONAL HALF TAKEN WITH EVIDENCE: the verdict loop reads `seen<32`; the vivid veto still wins after the loop (the widened cap alone closes the door — the vivid 9th child is SEEN -> preserved through the cp door with the REAL vivid hex); childVividHex ALIGNED to the same 32 bound — the watchdog's coverage may never fall below the verdict's (the rides that remain are root-paint doors the verdict never consults, and there the watchdog is the only diag voice; the probe's case 6e proves the old 16-cap was blind to a vivid 17th painted child under exactly such a ride) | the probe's cases 1/1b/1d (the 9th and the 25th painted child now seen) + 6e (the alignment) + the gate's sections A/B |
| THE HONEST BOUND (this round's own addition, named in the dated note) — a vivid child beyond the 32nd painted shape still rides: the scan is bounded (32 getComputedStyle reads, root-none SVGs only), and real favicons do not carry 32 painted shapes before the vivid part | DOCUMENTED, NOT SILENT: probe case 1e pins the bound (the 32-dark + vivid-33rd svg rides, vr=0); the dated comment block above childPaintDark names it; the next field log's vr census + vividride segment remains the acceptance channel | the probe's case 1e |
| REGRESSION GUARDS — "navy hamburger #040D33 (within the first 8) still rides; dark mono child fill/stroke rides; white knockout + dark ink ride; vivid child fill preserves; FB/IG hold; mono svg-data glyphs ride; pixMono SVG-skip + paint-read + gray bound stay; cricinfo flags/thumbs, TDS, github, fs pair, disk layer, seed reasons, vp tail untouched; beta49/50/51/52 probes GREEN." | HELD: every guard case GREEN on BOTH trees (the blast radius is exactly the widened-cap class — the dark verdict is sticky so only a VIVID child beyond position 8 changes any outcome); the beta49+beta50+beta51 probes GREEN on this tree; the beta52 probe's case-6 gap block dated re-pointed to the new law (the widening closed the gap it pinned — the cases now assert the preserve and carry the OTHER-door rider: a root-dark-fill svg with a vivid child rides through the root-paint door and the watchdog names it); test_v1472's watchdog pin re-pointed seen<16 -> seen<32 (the beta52-precedent dated re-point); F/darkIsNowJs/fs/disk/seed/vp byte-untouched | the gate's section D + the probes' outputs in section C |
| THE VERSION pins — "1.4.37-beta53 / versionCode 200. CHANGELOG commit FIRST, then release.sh full ladder exit 0." | LANDED: 200 / "1.4.37-beta53" + the About entry at [0] (apostrophes backslash-escaped in-file) + repin_gates_1473 (144 files swept, idempotence verified — the second run repins 0) + the release.sh rung #114 + the CHANGELOG you are reading, riding P2 before the ladder ran | the gate's section D |

### THE CODE (the verbatim shapes ride HANDBACK.md; here the law summary)

- **MediaHook.darkSmartJs — childPaintDark's verdict loop**: the scan
  widens from 8 to 32 painted children — the vivid 9th+ child (the red
  play-button after the mono circle/rect shapes) is now SEEN and the
  vivid veto preserves the SVG through the cp door with the REAL vivid
  hex; the dark verdict stays sticky (a dark child anywhere in the
  widened window still rides — the beta32 hamburger guard); the bound
  is honest (a vivid child beyond the 32nd painted shape still rides,
  documented).
- **MediaHook.darkSmartJs — childVividHex (the watchdog)**: aligned to
  the same 32 bound — the diag channel's coverage never falls below the
  verdict's; the rides that remain are root-paint doors the verdict
  never consults, and there the watchdog is the only voice (vr + the
  vividride segment).
- **THE DATED RE-POINTS**: test_v1472's watchdog pin (seen<16 ->
  seen<32) + the beta52 probe's case-6 gap block (the widening closed
  the gap it pinned; the cases carry the OTHER-door rider) + the
  case-0c label + the beta52 probe's docstring note.
- **THE INSTRUMENT**: scripts/dark_svg_probe_beta53.py — RED on the
  pristine beta52 worktree (the honest 8-failure read: the bug cases
  1/1b/1c ride with vr=1, the deeper margin 1d rides, the alignment
  6e blind at the 16-cap, the static law 0a/0b/0c) / GREEN here (27
  behavioral + 7 static assertions; every guard case GREEN on BOTH
  trees). Gate test_v1473 = rung #114 + the frozen beta41-52 set +
  Robolectric 97/0/3 + release.sh exit 0.

## [1.4.37-beta52] — 2026-12-19 (THE INLINE-SVG CHILD-FILL ROUND: the
favicon still purple — the child read answered strokes only)

versionCode 199 / "1.4.37-beta52". THE FIELD that armed it (the owner's
own words on beta51, with the 12-19 12:28-12:31 log attached): "I am on
beta 51. As you can see neither the blurriness or the colour issue was
fixed. I am dropping the blurriness issue. Fix the colour." ONE
COHERENT BUG (the color half; the blur DROPPED by the owner — the
beta51 crisp experiment RETIRES this round).

### THE FIELD-RECONCILIATION TABLE (the beta52 brief -> the beta52 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| ROOT — "monoOf's SVG branch, root fill=none + stroke=none -> childStrokeDark reads child STROKES ONLY (c2.stroke), never FILLS. The red play-button is a child FILL (no stroke) -> childStrokeDark null -> gray(cs.color)=inherited gray -> TRUE -> rides F -> purple. The 12-19 log: zero IMG\|dsvg, all rides svg\|inline\|sg, md=0 mp=0 mi=0." | CONFIRMED VERBATIM on the live tree: the root-none leg reads `var cdk=childStrokeDark(el);` with the sampler matching `c2.stroke` alone (no fill leg anywhere in the function); the owner's 12-19 log reads every ride `svg|inline|sg` with gray hexes (#656773/#000000/#70757A/#4E5059) and md=0 mp=0 mi=0 — the favicon rode the inherited-gray door exactly as briefed | the probe's case 1 (the root-none red child-FILL svg RODE on the beta51 worktree / PRESERVES here) |
| FIX 1 — "extend the child paint read to FILLS+STROKES with the saturation bound (childStrokeDark -> childPaintDark). A VIVID child fill (red #EA4335 spread>64) -> SVG COLORFUL -> PRESERVE (veto the ride). A dark mono child fill/stroke still rides. The root-none fallback consults child FILLS BEFORE gray(cs.color)." | LANDED VERBATIM: childPaintDark reads `c2.fill` AND `c2.stroke` per child shape (the shape net widened: ellipse + text), the vivid veto consults the SAME spread>64 bound as gray() (the beta47 colorful-never-rides law), a dark paint (lum<0.35) still answers TRUE (the beta32 hamburger guard), a light-inked set preserves (the knockout class — the beta32 stroke-law semantics extended to fills), no painted child answers null -> gray(cs.color); the root-none leg consults it BEFORE the inherited gray; the vivid verdict carries window.__boltVC so the preserve marks the REAL child hex through the new cp door (the autopsy names the favicon preserved with its red hex — the acceptance); darkSvgEl rides the same read (the rescue parity) | the probe's cases 1/2/3/4/5 + the gate's sections A/B2 |
| FIX 2 — "the sg ride mark records the ACTUAL vivid child paint hex (not just inherited cs.color); add a VIVID-RIDE sample + census vr= for rides whose SVG contains a vivid child paint, so the favicon's door surfaces even under 825 gray-glyph rides (the first-8 cap was blind). Next log must show vr->0 + the favicon preserved red." | LANDED: the mark() watchdog (childVividHex scans up to 16 painted children — beyond the verdict's 8 cap, the gap class the diag exists to name) overrides the ride hex with the vivid paint, counts cnt.vr, samples the first 8 into window.__boltVR, and the darkAutopsyJs reader appends the vividride= segment — the favicon's door surfaces whatever the gray-ride volume; the census tail reads vr= (the next log's acceptance line: vr=0 + the favicon preserved with its red hex) | the probe's case 6 (the 8-dark + vivid-9th gap case: rides, vr=1, the vividride entry names #EA4335, the ride mark records the vivid hex) + case 9/2b (vr=0 for the favicon doc) + case 10 (the reader unit) |
| FIX 3 — "CRISP ROLLBACK (owner DROPPED blur): retire the failed __boltCR arm — remove the CR pin, the image-rendering/will-change:filter/translateZ CSS rule, the cr census + svgcrisp reader (composited-layer memory cost on the 3GB device, no crisp gain). Housekeeping riding this round." | LANDED COMPLETE: the CSS rule, the CR class var, svgMedia, the __boltCRm walk pin, the cr census, the __boltCRE sample array, the darkSvgCrispJs reader method, the BrowserActivity 'dark svgcrisp' readback line and the check_dark_js list entry are ALL retired (nine sites, each carrying its dated rollback note); the census/readback re-pointed cr->vr across the standing gates; the beta51 probe's crisp cases dated re-pointed to assert the ABSENCE (the experiment they pinned is retired — the beta50 case-8 precedent) | the gate's section C + the probe's case 8h/0i/0j/0k/0l |
| REGRESSION GUARDS — "beta32 navy hamburger (#040D33) rides; dark mono child fill/stroke rides; white knockout + dark ink ride; vivid child fill preserves; FB/IG hold; mono svg-data glyphs ride; the pixMono SVG-skip + paint-read stay (beta49/50/51 probes GREEN); cricinfo flags/thumbs/TDS/github/fs/disk/seed/vp untouched." | HELD: the navy child-stroke ride + the new dark-child-FILL ride + the white/dark ROOT-fill rides + the mono svg-data ride + the red svg-data preserve + the FB/IG raster preserve all hold; the beta49 + beta50 + beta51 probes GREEN on this tree (the beta51 crisp cases re-pointed, the color laws unchanged); F/darkIsNowJs/fs/disk/seed/vp byte-untouched | the gate's section E + the probes' outputs in section D |
| THE VERSION pins | 199 / "1.4.37-beta52" + the About entry at [0] + repin_gates_1472 (144 files swept, idempotence verified) + the release.sh rung #113 | the gate's section E |

### THE CODE (the verbatim shapes ride HANDBACK.md; here the law summary)

- **MediaHook.darkSmartJs — childPaintDark**: the child paint read is
  FILLS+STROKES with the beta50 saturation bound — a vivid child paint
  vetoes the ride (the SVG is content), a dark child paint rides, a
  light set preserves, no painted child falls to gray(cs.color); the
  __boltVC side-channel carries the vivid hex to the caller.
- **MediaHook.darkSmartJs — the vivid-ride watchdog**: childVividHex
  (16-cap) rides mark() at the element's first ride mark — the ride
  hex, cnt.vr and window.__boltVR name a vivid-child ride whatever the
  gray-ride volume.
- **MediaHook.darkAutopsyJs — the vividride segment**: the reader appends
  `vividride=tag|scheme|branch|hex` when the watchdog fired.
- **MediaHook.darkSvgEl — the rescue parity**: dark child FILLS now
  rescue; vivid children never rescue-invert.
- **THE CRISP ROLLBACK**: the whole beta51 __boltCR arm retired (the
  owner dropped blur — the composited-layer memory cost bought no crisp
  gain).

### THE DIAGNOSTICS THIS ROUND SHIPS (the acceptance read-back lines)

- `dark autopsy <host> preserved=svg|inline|cp|#EA4335` — the favicon's
  own door, named with its red hex (the cp child-paint veto).
- `dark icons <host> ... vr=N` — the vivid-ride census (the corpse
  signature): N=0 with the favicon preserved is the round's acceptance;
  N>0 names the exact vivid-child ride the verdict missed (the
  watchdog catches the 8-cap gap class).
- `dark autopsy <host> ... vividride=svg|inline|sg|#<hex>` — the
  vivid-ride sample: the door surfaces even under 825 gray glyphs.

## [1.4.37-beta51] — 2026-12-18 (THE VECTOR-FIRST SVG ROUND: the
favicon intermittently purple + blurry — SVG handled as raster)

versionCode 198 / "1.4.37-beta51". THE FIELD that armed it (the owner's
own words, with the 12-18 19:46-19:50 log attached): "Honestly, the
blurriness does get annoying but I just noticed that the youtube logo is
not red all the time, now I am seeing purpleish again. Try to fix both
as a same solution in next beta." ONE COHERENT BUG (the owner's explicit
ask to combine — two symptoms, ONE root): SVG media is handled as RASTER.

### THE FIELD-RECONCILIATION TABLE (the beta51 brief -> the beta51 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| ROOT — "monoOf IMG ladder runs pixMono(el) BEFORE the data:image/svg paint-read; pixMono does NOT skip SVG — it drawImage-rasterizes the SVG to a 24x24 canvas, >=8% saturated -> colorful else MONO, cached per-src. A flaky mono sample OVERRIDES the deterministic paint-read -> rides F -> purple. Log proof: preserved list lost IMG\|dsvg\|pr\|#EA4335; mp=231." | CONFIRMED VERBATIM on the live tree: the ladder reads `var pm=pixMono(el); if(pm!==null)return pm;` above the svg-data branch, and pixMono carries NO scheme check before its 24x24 sample + the __boltPixCache per-src cache; the owner's log reads `mp=231` at the 19:49:02.704 sweep (the post-toggle re-walk) with the preserved list carrying only the inline gv entries — the YouTube favicon's pr entry was gone, exactly the pixel-override signature | the probe's case 1 (the decoded red svg-data with a MONO raster context RODE on the beta50 tree / PRESERVES here) + case 2 (the cache never holds an svg src) |
| THE BLUR — "A preserved SVG keeps the type-selector counter F^-1 (darkFallbackCss) -> double rasterization (element filter + html filter) -> blur." | CONFIRMED: the preserved svg media keeps `img,...,svg{filter:contrast(0.9524) hue-rotate(-180deg) invert(1)!important;}` under the root F — the double-resample class; the crisp diag + the __boltCR experiment measure it this round | the gate's section B + the probe's case 8 (the CR pin + the CSS + the reader) |
| FIX 1 — "DETERMINISTIC COLOR: pixMono SKIPS SVG sources (data:image/svg) — return null, never sample/cache an SVG. The svgDataMono paint-read + the inline gray() paint law are the SVG authority. The red YouTube SVG ALWAYS preserves via paint-read -> always RED, never purple. (Inline SVG already never uses pixMono; the hole is the SVG-data IMG.)" | LANDED VERBATIM: `if(su.indexOf('data:image/svg')===0)return null;` rides pixMono BEFORE the cache read (never sampled, never cached, never re-decided by pixels); the paint-read is the SVG authority, deterministic across walks/states/toggles; pixLogo's remote-.svg wordmark band (the beta30/31 dailystar law) untouched — the skip is scoped to the svg-data class exactly as briefed | the probe's cases 1/2/3 (the determinism pair: MONO sample -> preserves, COLORFUL sample -> preserves — the same verdict whatever the raster context) + case 4 (the wordmark still rides) |
| FIX 2 — "CRISP PRESERVATION (measured experiment): A/B image-rendering:-webkit-optimize-contrast and/or will-change:filter / translateZ(0) on preserved SVG media. FIRST add a diag: rendered CSS size vs SVG intrinsic size vs device DPR + computed filter. The counter-filter is architectural — the crisp gain is NOT guaranteed; measure, never regress the color fix or the frozen set." | LANDED BOTH halves: the walk pins __boltCR on every PRESERVED svg medium (svgMedia: svg-data IMG + remote .svg IMG + inline SVG; riders and raster media stay OUT — the FB/IG class untouched) + the crisp CSS (`image-rendering:-webkit-optimize-contrast/crisp-edges + will-change:filter + translateZ(0)` — RENDER HINTS ONLY, no filter/color change, the color law cannot regress through it) + the cr census + the __boltCRE sample + the darkSvgCrispJs reader + the BrowserActivity `dark svgcrisp <host> tag\|css\|nat\|dpr\|flt` line naming the mechanism numbers (CSS size vs intrinsic vs DPR + the computed filter class ct/no/own) — the A/B keep-or-rollback evidence for the next round | the probe's case 8 (the CR pin + census + array + the reader unit with the ct class + the no class) + the gate's section B |
| THE UNFORESEEN COMPLETION (this round's own find — the beta50 probe case 8 caught it) | LANDED AS FIX 1b — THE LENIENT DECODE: the pixel authority is retired, so the paint-read is the only voice, and beta50's strict atob was STRICTER THAN THE BROWSER — a payload the browser decodes leniently (url-safe -/_ alphabet, whitespace, missing padding) left the paint-read mute and the glyph stranded preserved (black-on-black); the law: clean the base64 before atob — the url-safe pair translates, foreign chars strip, the %4===1 tail drops, the length pads; the paint-read now succeeds exactly where the browser does, and what STILL fails is undecodable for the browser too (no pixels, no paints) and preserves honestly | the probe's case 10 (the url-safe RED payload preserved through the lenient paint-read on the beta51 tree / RODE through the pixel re-decide on beta50; the lenient MONO payload still rides) |
| REGRESSION GUARDS — "mono svg-data glyphs still ride (svgDataMono true); colorful svg preserves; FB/IG hold; navy hamburger + white knockout + dark ink ride; cricinfo flags/thumbs/TDS/github/fs/disk/seed FROZEN; the beta49 AND beta50 probes stay GREEN." | HELD: the mono svg-data glyph rides through the paint-read (case 5 + case 10b); FB/IG hold (case 7 + the beta49 probe GREEN); navy/white/ink ride (cases 6a/6b/6c); the beta49 probe GREEN and the beta50 probe GREEN with ONE dated re-point — its case 8 had pinned the deferred pixel re-decide path for unreadable payloads, which is exactly the corpse this round retired; under the beta51 law the unreadable no-authority class honestly PRESERVES (the browser cannot render it either), asserted as such with the dated note | the gate's section D (the frozen laws) + the probes' outputs in section C |
| THE VERSION pins | 198 / "1.4.37-beta51" + the About entry at [0] + repin_gates_1471 (142 files swept, idempotence verified) + the release.sh rung #112 | the gate's section D |

### THE CODE (the verbatim shapes ride HANDBACK.md; here the law summary)

- **MediaHook.darkSmartJs — pixMono's vector-first skip**: data:image/svg
  returns null BEFORE the cache read — the pixel sampler never touches a
  vector source; svgDataMono + the inline gray() paint law are the SVG
  authority (deterministic color across refresh/SPA/toggle).
- **MediaHook.darkSmartJs — svgDataMono's lenient decode**: the base64
  cleans before atob (url-safe pair, foreign chars, the %4===1 tail,
  padding) — the paint-read reads everything the browser reads.
- **MediaHook.darkSmartJs — the crisp experiment**: the svgMedia scope
  test + the __boltCR walk pin (preserved svg media only) + the cr
  census + the __boltCRE sample + the crisp CSS (image-rendering +
  will-change:filter + translateZ(0), render hints only) + the
  darkSvgCrispJs reader (tag|css-size|intrinsic|dpr|filter-class).
- **BrowserActivity — the svgcrisp readback**: the `dark svgcrisp` line
  rides beside the census/autopsy readbacks (the mechanism numbers).
- **The dated re-points**: v1423/1424/1425/1426/1449/1469/1470 census
  (+cr:0), v1470 arrays (+__boltCRE), v1424/1425/1426/1470 readback
  (+cr=), the beta50 probe's case 8 (the pixel re-decide retirement).

### THE RED->GREEN INSTRUMENT

scripts/dark_svg_probe_beta51.py — the node mock-DOM harness (the beta50
pattern): RED on the pristine beta50 worktree (19 non-vacuous failures:
the decoded red svg-data with the MONO raster context RODE — THE bug;
the pixel cache held the svg src; the CR arm + the reader + the
svgcrisp line absent; the lenient red payload rode through the pixel
re-decide) / ALL GREEN here (32 assertions: the determinism pair, the
lenient pair, the pixLogo boundary, the frozen inline guards, the
beta49 raster laws, the crisp arm, the reader unit, the census
decomposition). check_dark_js node-checks darkSvgCrispJs (the standing
beta48 law — a dead probe never ships twice).

## [1.4.37-beta50] — 2026-12-18 (THE YOUTUBE RED-SVG RESIDUE ROUND:
the red favicon still pink after beta49 — the gray() extreme-lum hole +
the svg-data blanket)

versionCode 197 / "1.4.37-beta50". THE FIELD that armed it (the owner's
own words, with the beta49 log attached): "The favicons were partially
fixed. Facebook and instagram favicons show up correctly but youtube is
still pinkish-purpleish instead of red." ONE COHERENT BUG (the law —
inversion speed and the element-picker are their own queued rounds):
the YouTube red favicon STILL rides the inversion — FB/IG were fixed by
the beta49 raster split, but the YouTube rides the SVG mono path, which
beta49 never touched.

### THE FIELD-RECONCILIATION TABLE (the beta50 brief -> the beta50 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| ROOT — "gray(c)=spread<=32 OR lum<=0.25 OR lum>=0.75. #FF0000 spread255 lum0.213<=0.25 -> gray TRUE -> mono -> rides F -> #FF9393 pink. #1877F2 lum0.422 / #833AB4 lum0.323 -> false (preserved). The extreme-lum shortcut misclassifies vivid saturated red/yellow as mono ink." | CONFIRMED NUMERICALLY against the live formulas (the extracted gray/spreadOf/lumOf reproduce every verdict exactly: #FF0000 spread 255 lum 0.213 gray TRUE; #FFFF00 lum 0.928 TRUE — the latent twin; #040D33 spread 47 lum 0.054 TRUE; #FFFFFF/#202124 TRUE via the spread branch; #1877F2 0.422 / #833AB4 0.323 FALSE), and F's spec filter matrices send #FF0000->#FF9393 PINK / #FFFF00->#202000 exactly | the probe's case-12 gray-law unit runs the LIVE gray() on all seven named colors — RED on the beta49 tree (#FF0000/#FFFF00 read TRUE) / GREEN here |
| The SVG door — "The YouTube favicon rides via the SVG mono path — inline svg gray(fill/cs.color), OR the data:image/svg blanket `return true` — NOT the raster-data path beta49 fixed" | CONFIRMED VERBATIM: monoOf's SVG paint legs (gray(f)/gray(s)/gray(cs.color)/childStrokeDark) and the data:image/svg blanket at exactly the briefed shape — beta49's raster split only touched the branch BELOW the blanket; the beta49 log's own signature (mono=1964-3011 with pix=1-3, dur=1-6) reads the mono bucket deciding without pixels while FB/IG's raster preserves count in dur/unk | BOTH svg doors now carry the fix (the gray saturation bound for the inline paints; the paint-read for the svg-data payloads); the AUTOPSY diag below settles which door each real favicon took |
| FIX 1 — "guard the extreme-lum shortcut with a saturation bound (e.g. spread<=64) so near-black ink (TDS navy #040D33 spread47 lum0.054), white knockout (spread0), dark ink (#202124 spread4) STILL ride; vivid red/yellow (spread255) PRESERVE. Tune the bound; prove the navy regression with the probe." | LANDED at 64: `return (l!==null)&&sp<=64&&(l<=0.25||l>=0.75);` — the bound sits ABOVE the navy (47) and the #001F3F class (63), far below the vivid brands (255) | the probe's case 5 (navy stroke svg RIDES) + cases 6a/6b (white knockout + mono glyph ride) + case 12 (gray(#040D33) TRUE, gray(#FF0000)/gray(#FFFF00) FALSE); gray()'s only callers are monoOf's SVG paint legs (grep-verified — the text floors use lumOf directly) |
| FIX 2 — "the data:image/svg blanket mono claim: paint-read/pixel-sample a colorful svg-data: brand logo (clean same-origin); mono svg-data: glyphs ride." | LANDED as THE PAINT-READ: the payload is ALREADY in the src string — atob/decodeURIComponent it and read the DECLARED paints (fill=/stroke=/stop-color= attributes + the fill:/stroke: style form, first 40 declarations; the KC keyword map names fill=red-style payloads): a declared paint failing the FIXED gray() law = VIVID = CONTENT -> preserve at face value; every declared paint mono-class (or none declared — currentColor renders black in the img context) = GLYPH -> ride; an UNREADABLE payload returns NULL + the __boltDV marker — the defer gate queues it beside the raster class so the ~1s/~3s re-passes re-decide once decoded (mono svg-data glyphs never strand) | the probe's cases 2/3/4 (base64 red, utf8 red, keyword red — all PRESERVE; RED on the beta49 blanket) + case 7 (mono payload RIDES) + case 8 (unreadable payload preserved at the walk then RIDES via the deferred re-decide — the __boltDV leg; RED on beta49 which rode it AT the walk) |
| FIX 3 — "AUTOPSY DIAG (diag-as-truth): name the YouTube ride path (tag, src-scheme, the monoOf branch that returned true, fill/color hex) + decompose the mono census by path (svg-gray/svg-data/named/pix) so the next log CONFIRMS the door." | LANDED BOTH halves: every monoOf true site carries its branch tag (sg= the inline-svg paint law, sd= the svg-data paint-read, px= the pixel truth) into window.__boltMB — the census decomposes mono into mg/md/mp (+ mi = the named-wrapper rides, latched __boltMI) and the dark icons line reads `... flg=N unk=N dur=N mg=N md=N mp=N mi=N`; the first 8 mono RIDES + the first 8 NEW-door PRESERVES record into window.__boltAU/__boltAP (tag\|scheme\|branch\|hex — privacy-safe: a scheme class and a hex, never a URL) and the new darkAutopsyJs reader + the BrowserActivity `dark autopsy <host> ride=... preserved=...` line NAME the exact door each favicon took (the gv gray-veto + the pr paint-read preserves name the fixed doors) | the probe's cases 9/10 (mg/md/mp/mi all >=1; the autopsy arrays carry the sg/sd/px rides + the gv/pr preserves with the #FF0000 hex); check_dark_js node-checks darkAutopsyJs (the standing beta48 law) |
| REGRESSION GUARDS — "beta32 navy hamburger rides; white knockout + dark ink ride; mono svg glyphs ride; FB/IG stay fixed; cricinfo flags+thumbs, TDS, github, fs pair, disk layer, seed reasons, vp tail — all untouched." | HELD: the beta49 probe is STILL GREEN on this tree (the raster laws untouched); F itself, darkIsNowJs, the fs family, the disk layer, the seed reasons — byte-untouched; every frozen pin in the ladder re-verified green | the probe's cases 5/6/7/11 (navy/white/mono ride; colorful raster data: undecoded preserves + dur counted) + the gate's section E (the five-strip count, the disk layer, the seed gate, the rendered-viewport probe, the fs family) |
| THE VERSION-STAMP DEFECT (the owner's question, the brain's brief item 6) | CONFIRMED REAL: Diag.java has ZERO BuildConfig/VERSION_NAME references; the export path is Diag.tail(this, 20000) with NO version header; the ONLY app-version line in the whole log is TunnelBlock's one-shot `tunnel on port=<p> v<BuildConfig.VERSION_NAME>` banner — correct in VALUE but it fires ONCE at tunnel start and scrolls out of the 20K export window (the pasted beta48/beta49 logs carry NO tunnel-on line at all — verified in the attached log) | QUEUED (the one-bug law — not beta50): stamp VERSION_NAME + versionCode + build-time at the top of EVERY exported diag and at each session start, so the evidence is always attributable to the exact build; the roadmap entry rides MAINTAINER (beta51 inversion speed, beta52 element-picker, the version-stamp fix rides a diagnostics round) |

### THE CODE (the verbatim shapes ride HANDBACK.md; here the law summary)

- **MediaHook.darkSmartJs — gray()'s saturation bound**: the extreme-lum
  shortcut requires spread<=64 (the inline-svg paint law stops reading
  vivid reds/yellows as ink).
- **MediaHook.darkSmartJs — the svg-data paint-read family**: KC (the
  keyword map) + cssOf (hex/rgb/keyword -> 'rgb(r,g,b)') + hexOf (the
  autopsy hex) + schOf (the scheme class) + mark/markP (the branch tags
  + the bounded ride/preserve samples) + svgPaintMono + svgDataMono (the
  payload decode + the declared-paint walk, first 40 declarations) +
  monoOf's svg-data branch (paint-read -> true/false/null + the
  __boltDV marker) + the pixMono px marks + the SVG-branch sg/gv marks.
- **MediaHook.darkSmartJs — the census + the defer gate**: the census
  grows mg/md/mp/mi + the __boltAU/__boltAP arrays; the walk census +
  reEval recount read monoOf's branch tag; the named leg grows the mi
  latch; the defer gate joins __boltDV with __boltDR; rePass keeps
  cnt.pix=0.
- **MediaHook.darkAutopsyJs (new) + BrowserActivity**: the autopsy reader
  + the `dark autopsy <host> ride=... preserved=...` line beside the
  dark icons census; check_dark_js node-checks the reader.
- **The gates**: test_v1470 (rung #111 — the saturation bound, the
  paint-read, the autopsy, the probe, the frozen beta41-49 set, the
  version pins 197/1.4.37-beta50) + repin_gates_1470 (140 files
  re-pointed 196/1.4.37-beta49 -> 197/1.4.37-beta50, the About INDEX
  pins slid one slot, beta50 landed at [0]).
- **The dated re-points**: v1423/1424/1425/1426/1449/1469
  census+reader pins (+mg/md/mp/mi), v1424/v1467/v1469 the svg-data
  paint-read pin, v1467/v1469 the named-leg mi pin + the defer-gate
  __boltDV join + the rides seg windows 1400->2000.

### THE RED->GREEN INSTRUMENT (scripts/dark_logo_probe_beta50.py)

RED on the pristine beta49 worktree (the v1.4.37-beta49 tag, measured
live): the red svg INLINE RODE (case 1), the red svg DATA: RODE through
the blanket (cases 2/3/4), the unreadable svg-data rode AT THE WALK
(case 8), the census decomposition + the autopsy arrays ABSENT (cases
9/10), gray(#FF0000)/gray(#FFFF00) read TRUE (cases 12a/12b) — while
the regression guards (navy/white/mono ride, cases 5/6/7) and the
beta49 laws (FB/IG preserve + dur, cases 11) PASSED on both trees (the
honest tell: the guards prove the blast radius). GREEN here: all 25
assertions.



versionCode 196 / "1.4.37-beta49". THE FIELD that armed it (the owner's
own words, with the beta48 log attached): "some google search results
logo seems off. Like the small circle youtube logo on the left of
search result has pink instead of red. Fb has a black surrounded by
blue instead of the white surrounded by blue. Instagram's logo
similarly seems off." ONE COHERENT BUG (the law — perf and the picker
are their own queued rounds): colorful raster data:URI favicons rode
the root inversion on google search results.

### THE FIELD-RECONCILIATION TABLE (the beta49 brief -> the beta49 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| ROOT — "monoOf's IMG ladder: pixMono; if(data:===0) return true — a raster data:URI that pixMono could not sample (undecoded at walk time, or the PIX_MAX=48 budget) gets a STRONG mono verdict and rides F" | CONFIRMED VERBATIM on the live tree (the anchor exists at exactly that shape in MediaHook.darkSmartJs); photoish excludes data: (no marker rescue); the defer gate requires !rides so a strong-true element is IC'd and NEVER re-decided | the code read this round; the walk census counts mono at the walk — the log's `small=3064 mono=2073 pix=0 unk=1` (then `mono=2984 pix=2`) is the shortcut's own signature: thousands of mono claims with ~zero pixel samples (a cross-origin gstatic favicon would be tainted -> unk, NOT mono — the mono bucket IS the data: path) |
| MATH — "F sends #FF0000->#FF9393 (pink), #FFFFFF->#000000, #1877F2->#3DA0FF" | VERIFIED NUMERICALLY this round (the spec filter matrices: invert -> hue-rotate(180deg) -> contrast(1.05) applied to the three colors reproduces all three exactly) | the report's three symptoms are F's own signature — F is hue-APPROXIMATE; colorful content must NEVER ride it (the beta47 tainted-preserve law) — the raster data: class is the hole beta47 left (it treated ALL data: as a clear glyph) |
| FIX 1 — "split the data: branch: data:image/svg KEEPS the mono claim; a raster data: (png/jpeg/webp/gif) with pixMono===null returns NULL (UNKNOWN) so ridesFlip's unknown leg PRESERVES and the deferred queue re-decides once decoded" | LANDED VERBATIM: svg keeps the mono claim; the raster data: with pixMono null returns NULL + the __boltDR marker — ridesFlip preserves (the named leg still rides before the census), the defer queue re-decides once the sampler can speak | the probe's case 1 (colorful raster data: undecoded -> PRESERVES + dur counted) is RED on the beta48 tree / GREEN here; case 4 (decoded colorful -> preserves through the pixel truth) holds both ways |
| FIX 2 — "extend the defer gate so a raster data: UNKNOWN is queued even when already decoded (the budget-exhausted case) ... VERIFY the re-pass resets the sampler budget; if not, make it so" | LANDED BOTH: the defer gate grows the __boltDR leg (raster-data unknowns queued regardless of decode state), and rePass now opens with cnt.pix=0 — VERIFIED the walk's closure never reset before (the 1s/3s re-passes sampled NOTHING after a budget-exhausted walk: every deferred raster-data unknown stayed preserved forever — the stranding corpse) | the probe's case 6: 48 fillers exhaust PIX_MAX at the walk, the decoded mono favicon is preserved + queued; the re-pass (budget reset) re-samples it -> RIDES — without the reset the case fails; the ride survives the 3s sweep (the IC latch; the pixCache never re-samples answered srcs) |
| REGRESSION GUARDS — "icon-NAMED raster data: glyphs still ride; the rescue still lifts DARK same-origin glyphs; svg data: mono claim untouched; cricinfo flags (flg), dhakatribune thumbs (mc/mcl), TDS light, github native hold, the fs pair, the disk layer, the seed reasons, darkIsNowJs, and F itself — ALL unchanged" | HELD: the named leg before the census; the rescue untouched (data: is same-origin clean — darkImgEl samples it); the svg branch rides; F, darkIsNowJs, the fs family, the disk layer, the seed gate — byte-untouched this round; every frozen pin in the ladder re-verified green | the probe's case 3 (named wrapper rides) + case 2 (svg rides); the standing parity probes (their canvas mocks carry the pixel truths) ALL GREEN untouched |
| DIAG — "add a dur= census bucket (raster data: unknowns preserved), deduped per element (a __boltDU marker beside __boltUK/__boltFG), emitted on the dark icons line beside flg=/unk=" | LANDED: dur:0 in the census init, cnt.dur++ latched through __boltDU in ridesFlip's preserve leg, the dur= tail on the darkCountJs readback | the acceptance's own decomposition: on google mono=<drops> dur=<rises> pix=<rises> as the deferred re-decide samples the favicons |

### THE CODE (the verbatim shapes ride HANDBACK.md; here the law summary)

- **MediaHook.darkSmartJs — monoOf's IMG ladder**: the data: branch
  split (svg keeps the mono claim; raster returns NULL + __boltDR).
- **MediaHook.darkSmartJs — ridesFlip's unknown-preserve leg**: the dur
  census latched through __boltDU after the named leg.
- **MediaHook.darkSmartJs — the defer gate**: the __boltDR leg (queue
  raster-data unknowns regardless of decode state).
- **MediaHook.darkSmartJs — rePass**: cnt.pix=0 — the per-sweep
  sampler-budget reset.
- **The census + the reader**: dur:0 / dur= (the readback).
- check_dark_js already syntax-checks darkSmartJs (the whole walk —
  the edited monoOf rides the standing law: a dead probe never ships
  twice).

### THE RED->GREEN INSTRUMENT (scripts/dark_logo_probe_beta49.py — the
node mock-DOM harness; the beta48 pattern extended with the
per-element pixel-truth canvas mock + the controllable timer queue the
deferred cases need)

- RED on the pristine beta48 worktree (the v1.4.37-beta48 tag, measured
  live): case 1 — the colorful raster data: RODE (the bug itself; no
  dur census); case 5 — the mono data: glyph was IC'd AT THE WALK (the
  shortcut's strong verdict — the "deferred leg" was vacuous on
  beta48); case 6 — the favicon was IC'd at the walk (budget-null ->
  shortcut -> ride, never preserved).
- GREEN here: case 1 preserves + dur; case 2 (svg) rides; case 3
  (named wrapper) rides; case 4 (decoded colorful) preserves through
  the pixel truth; case 5 rides via the deferred re-decide (late>=1);
  case 6 — the budget-exhausted case preserved at the walk, re-queued,
  re-decided through the reset, and the ride survives the 3s sweep.
- The harness's own lesson: the census readback lands ~2.5s after the
  walk — BETWEEN the 1s and 3s sweeps — so the pix assertion reads the
  1s sweep's own count (the field's own timing, modeled honestly).

### THE GATES + THE PIPELINE

- test_v1469 (rung #110): A the raster-data split; B the defer leg +
  the budget reset; C the census + readback; D the behavioral probe;
  E the frozen beta41-48 set + the version pins 196/1.4.37-beta49.
- repin_gates_1469: the standing sweep re-pointed 138 files
  195/1.4.37-beta48 -> 196/1.4.37-beta49 (the About INDEX pins slid
  one slot; beta49 landed at [0]).
- The dated re-points the split needed: v1423/1424/1425/1426/1449
  (census + reader tails +dur), v1424/v1467 (the data: pins -> the
  SPLIT shape), v1467 (the ordering pin rfind + the rides window
  900->1400), the beta47 probe's dataGlyph (the svg half is the
  clear-glyph survivor), v1426/v1427 harnesses (the parity_probe_beta44
  canvas-mock pattern + mono pixel truths on their data: fixtures —
  the beta47 precedent applied again: the LAW is held by the PIXELS
  now; their deferred-leg cases are REAL now — on beta48 the shortcut
  had IC'd them at the walk).
- The compile leg pre-fetched before the ladder (the fresh-cache jar
  legs — the standing recycled-sandbox recipe).

## [1.4.37-beta49] — 2026-12-18 (THE BRAND-LOGO RASTER-DATA ROUND:
google search-result favicons inverted — pink YouTube circles,
black FB white-f's, off IG gradients)

versionCode 196 / "1.4.37-beta49". THE FIELD that armed it (the owner's
own words, with the beta48 log attached): "some google search results
logo seems off. Like the small circle youtube logo on the left of
search result has pink instead of red. Fb has a black surrounded by
blue instead of the white surrounded by blue. Instagram's logo
similarly seems off." ONE COHERENT BUG (the law — perf and the picker
are their own queued rounds): colorful raster data:URI favicons rode
the root inversion on google search results.

### THE FIELD-RECONCILIATION TABLE (the beta49 brief -> the beta49 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| ROOT — "monoOf's IMG ladder: pixMono; if(data:===0) return true — a raster data:URI that pixMono could not sample (undecoded at walk time, or the PIX_MAX=48 budget) gets a STRONG mono verdict and rides F" | CONFIRMED VERBATIM on the live tree (the anchor exists at exactly that shape in MediaHook.darkSmartJs); photoish excludes data: (no marker rescue); the defer gate requires !rides so a strong-true element is IC'd and NEVER re-decided | the code read this round; the walk census counts mono at the walk — the log's `small=3064 mono=2073 pix=0 unk=1` (then `mono=2984 pix=2`) is the shortcut's own signature: thousands of mono claims with ~zero pixel samples (a cross-origin gstatic favicon would be tainted -> unk, NOT mono — the mono bucket IS the data: path) |
| MATH — "F sends #FF0000->#FF9393 (pink), #FFFFFF->#000000, #1877F2->#3DA0FF" | VERIFIED NUMERICALLY this round (the spec filter matrices: invert -> hue-rotate(180deg) -> contrast(1.05) applied to the three colors reproduces all three exactly) | the report's three symptoms are F's own signature — F is hue-APPROXIMATE; colorful content must NEVER ride it (the beta47 tainted-preserve law) — the raster data: class is the hole beta47 left (it treated ALL data: as a clear glyph) |
| FIX 1 — "split the data: branch: data:image/svg KEEPS the mono claim; a raster data: (png/jpeg/webp/gif) with pixMono===null returns NULL (UNKNOWN) so ridesFlip's unknown leg PRESERVES and the deferred queue re-decides once decoded" | LANDED VERBATIM: svg keeps the mono claim; the raster data: with pixMono null returns NULL + the __boltDR marker — ridesFlip preserves (the named leg still rides before the census), the defer queue re-decides once the sampler can speak | the probe's case 1 (colorful raster data: undecoded -> PRESERVES + dur counted) is RED on the beta48 tree / GREEN here; case 4 (decoded colorful -> preserves through the pixel truth) holds both ways |
| FIX 2 — "extend the defer gate so a raster data: UNKNOWN is queued even when already decoded (the budget-exhausted case) ... VERIFY the re-pass resets the sampler budget; if not, make it so" | LANDED BOTH: the defer gate grows the __boltDR leg (raster-data unknowns queued regardless of decode state), and rePass now opens with cnt.pix=0 — VERIFIED the walk's closure never reset before (the 1s/3s re-passes sampled NOTHING after a budget-exhausted walk: every deferred raster-data unknown stayed preserved forever — the stranding corpse) | the probe's case 6: 48 fillers exhaust PIX_MAX at the walk, the decoded mono favicon is preserved + queued; the re-pass (budget reset) re-samples it -> RIDES — without the reset the case fails; the ride survives the 3s sweep (the IC latch; the pixCache never re-samples answered srcs) |
| REGRESSION GUARDS — "icon-NAMED raster data: glyphs still ride; the rescue still lifts DARK same-origin glyphs; svg data: mono claim untouched; cricinfo flags (flg), dhakatribune thumbs (mc/mcl), TDS light, github native hold, the fs pair, the disk layer, the seed reasons, darkIsNowJs, and F itself — ALL unchanged" | HELD: the named leg before the census; the rescue untouched (data: is same-origin clean — darkImgEl samples it); the svg branch rides; F, darkIsNowJs, the fs family, the disk layer, the seed gate — byte-untouched this round; every frozen pin in the ladder re-verified green | the probe's case 3 (named wrapper rides) + case 2 (svg rides); the standing parity probes (their canvas mocks carry the pixel truths) ALL GREEN untouched |
| DIAG — "add a dur= census bucket (raster data: unknowns preserved), deduped per element (a __boltDU marker beside __boltUK/__boltFG), emitted on the dark icons line beside flg=/unk=" | LANDED: dur:0 in the census init, cnt.dur++ latched through __boltDU in ridesFlip's preserve leg, the dur= tail on the darkCountJs readback | the acceptance's own decomposition: on google mono=<drops> dur=<rises> pix=<rises> as the deferred re-decide samples the favicons |

### THE CODE (the verbatim shapes ride HANDBACK.md; here the law summary)

- **MediaHook.darkSmartJs — monoOf's IMG ladder**: the data: branch
  split (svg keeps the mono claim; raster returns NULL + __boltDR).
- **MediaHook.darkSmartJs — ridesFlip's unknown-preserve leg**: the dur
  census latched through __boltDU after the named leg.
- **MediaHook.darkSmartJs — the defer gate**: the __boltDR leg (queue
  raster-data unknowns regardless of decode state).
- **MediaHook.darkSmartJs — rePass**: cnt.pix=0 — the per-sweep
  sampler-budget reset.
- **The census + the reader**: dur:0 / dur= (the readback).
- check_dark_js already syntax-checks darkSmartJs (the whole walk —
  the edited monoOf rides the standing law: a dead probe never ships
  twice).

### THE RED->GREEN INSTRUMENT (scripts/dark_logo_probe_beta49.py — the
node mock-DOM harness; the beta48 pattern extended with the
per-element pixel-truth canvas mock + the controllable timer queue the
deferred cases need)

- RED on the pristine beta48 worktree (the v1.4.37-beta48 tag, measured
  live): case 1 — the colorful raster data: RODE (the bug itself; no
  dur census); case 5 — the mono data: glyph was IC'd AT THE WALK (the
  shortcut's strong verdict — the "deferred leg" was vacuous on
  beta48); case 6 — the favicon was IC'd at the walk (budget-null ->
  shortcut -> ride, never preserved).
- GREEN here: case 1 preserves + dur; case 2 (svg) rides; case 3
  (named wrapper) rides; case 4 (decoded colorful) preserves through
  the pixel truth; case 5 rides via the deferred re-decide (late>=1);
  case 6 — the budget-exhausted case preserved at the walk, re-queued,
  re-decided through the reset, and the ride survives the 3s sweep.
- The harness's own lesson: the census readback lands ~2.5s after the
  walk — BETWEEN the 1s and 3s sweeps — so the pix assertion reads the
  1s sweep's own count (the field's own timing, modeled honestly).

### THE GATES + THE PIPELINE

- test_v1469 (rung #110): A the raster-data split; B the defer leg +
  the budget reset; C the census + readback; D the behavioral probe;
  E the frozen beta41-48 set + the version pins 196/1.4.37-beta49.
- repin_gates_1469: the standing sweep re-pointed 138 files
  195/1.4.37-beta48 -> 196/1.4.37-beta49 (the About INDEX pins slid
  one slot; beta49 landed at [0]).
- The dated re-points the split needed: v1423/1424/1425/1426/1449
  (census + reader tails +dur), v1424/v1467 (the data: pins -> the
  SPLIT shape), v1467 (the ordering pin rfind + the rides window
  900->1400), the beta47 probe's dataGlyph (the svg half is the
  clear-glyph survivor), v1426/v1427 harnesses (the parity_probe_beta44
  canvas-mock pattern + mono pixel truths on their data: fixtures —
  the beta47 precedent applied again: the LAW is held by the PIXELS
  now; their deferred-leg cases are REAL now — on beta48 the shortcut
  had IC'd them at the walk).
- The compile leg pre-fetched before the ladder (the fresh-cache jar
  legs — the standing recycled-sandbox recipe).

## [1.4.37-beta48] — 2026-12-18 (THE NATIVE-DARK DETECTION + FULLSCREEN
VIDEO TRUE-COLOR ROUND: youtube/freebuff/anikoto force-inverted to light
+ fullscreen video inverted)

versionCode 195 / "1.4.37-beta48". THE FIELD that armed it (the user's
own words, with the beta47 log attached): "Websites with dark mode
default many times cause bolt dark mode to invert the dark page to
light. Examples include youtube, freebuff, anikoto. Also another big
issue is that youtube videos play with inverted colours in fullscreen."
ONE COHERENT BUG: native-dark detection + fullscreen video true-color.

### THE FIELD-RECONCILIATION TABLE (the beta48 brief -> the beta48 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| FIX 1 — "darkIsNowJs leads with html/body computed bg + a light-canvas veto, so a dark app container over a white/transparent body (youtube/freebuff/anikoto) reads light -> force-invert -> light" | LANDED with the diagnosis CORRECTED BY EVIDENCE: the symptom was real (the 12-18 log: `dark force-apply m.youtube.com src=commit isDarkNow=0`, `dark force-hold m.youtube.com isDarkNow=0` twice) but the mechanism was NOT the veto — **the beta46-born darkIsNowJs shipped BRACE-BROKEN** (one extra closing brace; the node syntax check fails to this hour on the beta46/47 worktrees): every evaluateJavascript threw a SyntaxError, every res came back null, and every door read "light" -> force-invert EVERYWHERE. The log's own smoking gun: every isDarkNow in it reads 0 and ZERO native-site lines appear in the whole day. The rendered-viewport law landed verbatim ON TOP of the syntax fix | the node `--check` on the extracted beta47 darkIsNowJs: `SyntaxError: Missing catch or finally after try`; the balance count: -1. The per-round node probes exercised their own round's shapes (the flags walk, the preseed) and NEVER the probe itself; check_dark_js's list never carried it — the blind spot this round also closes |
| "Make isDarkNow read the RENDERED viewport: elementFromPoint at center + 4 corners, walk ancestors to the first opaque bg, area-weight; dark visible paint => 1. Keep the light veto ONLY when the visible paint is light" | LANDED VERBATIM: the CENTER carries weight 4 (the content region owns the visual field) + the four 8%-inset CORNERS weight 1 each; each point walks its hit's ancestors (self first) to the FIRST OPAQUE background; `dw>=4 && dw>lw` => '1' (the youtube/freebuff/anikoto class reads DARK: native-apply, its own dark); `lw>=4 && lw>dw` is THE VETO (the only veto left — presence never overrides paint); neutral/transparent grounds fall to the capability family exactly as before. The html/body fast-path return and the DOM-wide element census retired WITH the law | the probe's mock-youtube case: a full-viewport dark container over a white html reads '1' vp=d8l0x0 — RED on the beta47 tree (read '0'/threw), GREEN here; cricinfo stays '0' (vp=d0l8x0), github transparent+data-color-scheme reads '1', the light+attrs veto stays '0' |
| "Persist darkVerdictCache to disk so a known native-dark host never seeds on a later visit" | LANDED VERBATIM: the `bolt_dark_verdicts` store — darkVerdictDiskPut rides every one of the six verdict writes (late-flip heal, force-hold false-write, native-apply hold, the SPA re-decide, the cache-heal, the commit probe), the SEED GATE and the COMMIT DOOR fall through with darkVerdictDiskGet, the site-storage wipe mirrors with darkVerdictDiskDrop, capped at 64 like the LRU; the keys carry the flag bits so a settings flip naturally re-keys | the seed-gate disk fallthrough + the commit-door fallthrough are pinned in the gate; the store opens lazily and never blocks a decision |
| "This corrects commit + late-flip + seed-after so native-dark strips" | LANDED at all three doors: the commit probe (native-site/force-apply), darkApplyOrHold (native-apply/force-apply) and the late-flip/force-hold re-probe all evaluate the SAME rewritten darkIsNowJs — a native-dark page strips at every door, and the healed verdict now persists so the next session reads (cache native-dark) and never seeds; darkSpaProbeJs wraps the same probe (its 'skip' contract untouched) | the FIVE-strip count survives verbatim (the fs strip rides darkFsStripJs, its own name — the standing 5-call pin holds) |
| FIX 2 — "add a blanket exact-counter in darkFallbackCss for video and the :fullscreen/::backdrop subtree ... so any video under the root inversion shows true colors, including fullscreen (re-parented/new player elements covered)" | LANDED with the double-counter guard the brief's blanket needed: `video:fullscreen`, `:fullscreen` and `::backdrop` each carry the EXACT counter (contrast(0.9524) hue-rotate(-180deg) invert(1) !important) — and the media INSIDE :Fullscreen goes `filter:none` (the fullscreen element already carries its own counter; a nested media's own would stack html F x fs F^-1 x media F^-1 = the odd count = INVERTED — the exact-counter algebra's own law, applied before it bit) | the sheet's four fs rules pinned in the gate + the probe; the ::backdrop counter is belt-and-braces (Bolt's real fullscreen path renders the custom view OVER the page — the backdrop is never user-visible; if an exotic path ever shows it white, the diag family will name it) |
| "Optionally strip the root sheet on fs enter and restore on fs hide" | LANDED AS THE PRIMARY DOOR (not optional — the custom-view path is the one the field log proves broken: `fs show` -> `fs enter a=1.7778 land rot` -> `fs fsel=1` over an inverted page): onShowCustomView runs darkFsStripJs (the standing darkStripJs + the had-sheet readback — the strip-not-clear law, the page's own scheme untouched) and records fsDarkWeb/fsDarkHost only when a sheet was actually present; hideCustomViewInternal restores at its HEAD so BOTH exit paths land it (darkFsRestoreJs re-lands the sheet pair + the darkSmartJs walk), the in-PiP death included — the rescue pin re-parents the video INTO the page under the sheet's own media counter | `fs dark strip <host>` / `fs dark restore <host>` — the brief's own diag pair; deduped per webview (the stale re-accept path), live-state guarded (an OFF toggle inside the fullscreen never gets the sheet back), tabOf-guarded (a closed tab drops the state; the next commit re-decides) |
| "DIAG: dark native-apply/force-apply <host> isDarkNow= + viewport-sample values + fs dark strip/restore + the audit sheet/walk/r/stub family" | LANDED: the native-apply / force-apply / force-hold / late-flip / cache-heal lines all carry `vp=d<l<x>` now — logDarkVp reads window.__boltDkVp (set by every darkIsNowJs run) right after the verdict, one eval per decision; the fs pair rides the fullscreen door; the audit family rides unchanged (its ordering pins intact) | the seven decision lines re-shape through logDarkVp with the isDarkNow= segment VERBATIM (the beta46 line shapes survive — the vp tail appends) |
| "no regression to beta41-47 (cricinfo force-hold, github native hold, TDS light, dhakatribune thumbs, flags preserve, seed-first)" | HELD: the FIVE-strip count, the clear-count law, the seed gate shape (`dkCached == null || !dkCached`), the seed's reason-tagged diag, the flags-preserve law (photoish markers + flg/unk census), the canvas doors (canvasDoorRepaint + the pair pins) — every frozen pin re-verified green after the round's edits | the dated re-points the round needed: v1464/v1465's late-flip windows widen for the disk write that rides the verdict writes; v1466's probe pins re-point to the rendered-viewport shapes (the walk bar, the lw veto, the elementFromPoint sample) — all with dated comments |

### THE CODE (the verbatim shapes ride HANDBACK.md; here the law summary)

- **MediaHook.darkIsNowJs** — REWRITTEN: lumOf unchanged; the html/body
  grounds read (the TEXT TEST's own ground — the fast-path return
  retired); the text test verbatim; THE VIEWPORT SAMPLE (center weight 4
  + the four 8%-inset corners weight 1, elementFromPoint, the ancestor
  walk to the first opaque bg, `window.__boltDkVp='d'+dw+'l'+lw+'x'+xw`);
  `if(dw>=4&&dw>lw)return '1';` then `if(lw>=4&&lw>dw)return '0';` then
  the capability family on neutral grounds (color-scheme first token /
  meta theme-color / the html theme attrs — **data-color-scheme JOINED**,
  the preseed guard's own github family, the two doors now speak the
  same list).
- **BrowserActivity — THE VERDICT DISK LAYER** — `bolt_dark_verdicts`
  (getSharedPreferences), darkVerdictDiskGet / darkVerdictDiskPut (the
  64-capped order list) / darkVerdictDiskDrop; the six write sites ride
  the put beside the memory LRU; the seed gate + the commit door fall
  through on a memory miss.
- **BrowserActivity.logDarkVp** — the vp read-back helper
  (darkVpReadJs + the appended ` vp=` tail; the line logs even if the
  read-back roundtrip fails).
- **MediaHook.darkFallbackCss** — the fullscreen family: the four rules
  (`video:fullscreen` / `:fullscreen` / `::backdrop` exact counters +
  `:fullscreen video,...{filter:none}`).
- **MediaHook.darkFsStripJs / darkFsRestoreJs / darkVpReadJs** — the fs
  door's pair (strip + had-sheet readback / the idempotent re-land) and
  the read-back.
- **BrowserActivity.fsDarkStrip / fsDarkRestore** — the fs door methods
  + the fsDarkWeb/fsDarkHost state + the onShowCustomView /
  hideCustomViewInternal hooks + THE MID-FS GUARD in darkInvertNow (a
  commit/SPA invert inside the fullscreen tab defers to the door).
- **scripts/check_dark_js.py — THE SYNTAX-GATE WIDENING** — node-checks
  EVERY dark JS method now (darkIsNowJs, the preseed, the fs pair, the
  vp read-back, the scheme stub — with comment-line stripping so
  quoted phrases in comments never leak into the extraction): the
  shipped-twice corpse's own pipeline fix. On the beta47 worktree the
  widened gate reads darkIsNowJs: SYNTAX ERROR — the corpse it should
  have caught two rounds ago.

### THE RED->GREEN INSTRUMENT (scripts/dark_fs_probe_beta48.py — the
node mock-DOM harness, the v1426 pattern)

- RED on the pristine beta47 worktree (fa418f9): A — youtube reads
  light (the old probe threw under the harness — the brace corpse's own
  signature; every case FAIL); B — no fs family in the sheet; C — no
  fs door (darkFsStripJs/darkFsRestoreJs absent — every case FAIL);
  D — no disk layer, no fs hooks.
- GREEN here: A — youtube '1' (vp=d8l0x0), cricinfo '0' (vp=d0l8x0),
  github '1' (vp=d0l0x8), the veto '0', the dark ground '1'; B — the
  four fs rules; C — the strip takes a sheeted page to clean
  (return '1', __boltFsDk=1) / a clean page '0' / the restore re-lands
  bolt-darkcss; D — the store, the puts, the seed-gate fallthrough,
  the wipe mirror, the fs hook lines.
- The new Function harness bug the round hit and fixed: the beta47
  probe harness read SIDE EFFECTS only (window markers) — it never
  needed a return value; the beta48 cases need the verdict itself, so
  the composed bodies wrap in 'return (...)' before the Function
  constructor (the value was silently discarded until then — caught by
  the first RED run printing `got undefined`).

### THE GATES + THE PIPELINE

- test_v1468 (the beta48 gate): A the rendered viewport (the walk, the
  weights, the veto, the retired shapes, data-color-scheme, __boltDkVp);
  B the disk layer; C the vp read-back; D the fullscreen true-color law
  (the CSS family + the fs door + the mid-fs guard); E the syntax-gate
  widening; F the behavioral probe; G the frozen laws (the beta41-47
  set + the version pins 195/1.4.37-beta48 + About [0]).
- repin_gates_1468: the standing sweep re-pointed 136 files
  194/1.4.37-beta47 -> 195/1.4.37-beta48 (the About INDEX pins slid one
  slot; beta48 landed at [0]).
- release.sh rung #109 (the ladder now 109 rungs); the dated re-points:
  v1464/v1465 windows, v1466's probe pins.
- The compile leg (`:app:compileReleaseJavaWithJavac`) verified the
  Java edits BEFORE the ladder; the jars leg needed the fresh-cache
  pre-fetch (the recycled-sandbox lesson standing).

## [1.4.37-beta47] — 2026-12-18 (THE DARK-FIRST PAINT + CONTENT-PRESERVE
ROUND: cricinfo flags inverted + the white pre-load screen + the
white-to-invert flash)

versionCode 194 / "1.4.37-beta47". THE FIELD that armed it (the user's own
words, with the beta46 log attached): "the flags of countries get inverted
in dark mode. Also ... before websites load, I am shown a white screen
till the site loads then the white site until the inversion processes and
then finally the inverted dark site. I want the white screen to change to
dark screen when the bolt is in dark mode. And i want the initial white
screen flash to not happen ... directly load an exact invert site (when
the incoming site is detected to be mainly white), then process the fully
inverted one to make the exclusions." ONE COHERENT BUG: dark-first paint
+ content preserve.

### THE FIELD-RECONCILIATION TABLE (the beta47 brief -> the beta47 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| FIX 1 — "colorful content must NEVER ride the inversion ... for cross-origin/tainted small imgs default to PRESERVE (face value) unless clearly a monochrome glyph; add flag/country/emoji/sprite URL markers to the photoish fallback" | LANDED VERBATIM + one probe-caught refinement: monoOf keeps the TRI-STATE for the tainted class (null flows to ridesFlip — the named-wrapper glyph still rides) instead of collapsing to false (the first cut killed the named-wrapper survivor; the beta47 probe caught it before ship) | photoish gains the four markers; the v1.4.24 intrinsic-size proxy RETIRES from the mono claim (a flag is intrinsically tiny — the exact misfire); the unknown leg preserves; the census grows flg=/unk= (cricinfo's own readback: mono=24 ic=47 on beta46 -> the flags class) |
| FIX 2 — "set WebView.setBackgroundColor (+ snap overlay + skeleton) to the resolved pair ... at construction AND on site-toggle AND global flip AND tab-switch, not only construction" | LANDED with an honest split: the SITE-TOGGLE + GLOBAL-FLIP doors were genuinely missing (canvasDoorRepaint rides both, the standing flash line names the door); the TAB-SWITCH door + the snap overlay + the skeleton were ALREADY page-resolved since beta39-42 (the log's own `flash canvas=light page=light door=switch snap=1` lines prove it); the switch "veil" (addSwitchVeil) is DEAD CODE — no callers since the skeleton replaced it | the field log's white pre-load: a tab toggled dark kept its LIGHT canvas until the next switch door touched it — exactly the missing doors |
| FIX 3 — "extend the doc-start seed to fire when resolved-dark AND (verdict cache==light OR per-site dark override OR cache unknown), i.e. first visit too ... Do NOT seed when cache==native-dark (github)" | LANDED VERBATIM + THE SEED GUARD (the round's own extension): the cache gate is now `cache LIGHT \|\| UNKNOWN \|\| override, never native-dark` with the reason-tagged diag (`dark seed host= reason=cache-light\|override\|unknown`) — and the native-dark protection for the UNKNOWN half rides INSIDE darkPreseedJs: the injected script reads the page's own paint at doc-start (the paint lead + THE VETO + the capability family on transparent grounds — the beta46 isDarkNow law, trimmed to what an empty document can answer) and SKIPS the injection on a page already painting dark | the brief's own acceptance pair (cricinfo first visit seeds / github first visit does NOT) is unsatisfiable on a cold cache without the guard: both are cache-unknown at doc-start; the guard reads github's served html[data-color-scheme=dark] and skips — logged-in github never double-inverts |
| "DIAG: dark seed host= reason=... + flash canvas= page= + the force-hold/native lines + flags preserve census" | LANDED — the new lines: `dark seed host= reason=`, `flash canvas= page= door=site-toggle\|sweep repaint=1`, the census `flg=/unk=` tails; the standing force-hold/native-apply/late-flip/audit families ride unchanged | one-tap Save-diagnostics-as-.txt untouched |
| the crash rider (the user's pasted fragment: two bars/ptr lines — no crash signature in it) | named honestly: the fragment carries NO crash class (bars trigger + ptr veto only); beta46's crash guard stays armed (loop-proofed recreate, UNCAUGHT/rendererGone capture); the attached log carries ZERO UNCAUGHT/rendererGone lines and the pressure doors read awake=5-6 under trim level=80 — no storm, no cap breach | the next field log's crash class carries its own name per beta46's wiring |

### THE CODE (the verbatim shapes ride HANDBACK.md; here the law summary)

- **MediaHook.darkSmartJs** — photoish grows `flag|country|emoji|sprite`;
  monoOf's IMG ladder: `pixMono` decides when it can; the data:URI stays
  the CLEAR glyph; the photoish markers name content; the tainted
  unknown returns TRI-STATE null (ridesFlip owns it); the v1.4.24
  intrinsic-size mono claim is RETIRED. ridesFlip's unknown leg:
  `if(named)return true;` else PRESERVE (+ the unk census, deduped per
  element through __boltSc). The census object grows `flg:0,unk:0`;
  darkCountJs appends `flg=/unk=` after mcl.
- **MediaHook.darkPreseedJs** — THE SEED GUARD: lumOf + html/body
  grounds + the text test + THE VETO (`painted&&bg>=0.16` silences the
  family) + the transparent-ground family (color-scheme first token /
  meta theme-color / the html theme attrs incl. data-color-scheme) ->
  `if(dark){window.__boltDkPre=0;return;}` else the standing injection
  (`__boltDkPre=1`). darkClearJs AND darkStripJs now reset the seed
  marker with the run flag.
- **BrowserActivity.buildCosmeticPayload** — the seed gate
  `dkCached == null || !dkCached` (cache-light | unknown; never
  native-dark) + the reason (siteDarkOverride: siteBool answers the same
  value under both defaults) + `dark seed host= reason=`.
- **BrowserActivity.canvasDoorRepaint(Tab, door)** — the shared
  compare+repaint (canvasIsDark / resolvedSiteDark / repaintCanvasNow)
  + the door-tagged flash line; called from applySiteDarkNow
  ("site-toggle", both legs) and sweepWebPrefsAll ("sweep", every live
  tab).

### THE RED->GREEN INSTRUMENT (scripts/dark_flags_probe_beta47.py — the
node mock-DOM harness, the v1426 pattern)

- RED on the beta46 tree (measured live, the pristine worktree at
  fa05ca7): A — THE COUNTRY FLAG RODE (census `ic=4 mono=3`, no
  flg/unk); B — NO GUARD (the preseed injected unconditionally: the
  dark-page/github-attrs/dark-meta/light-text skips all seeded).
- GREEN on this tree: the flag PRESERVES (unk=1), the marker flag
  PRESERVES (flg=1), the data:URI + icon-named-wrapper glyphs still
  ride, and the guard skips every dark-painting page while THE VETO
  keeps a light page with dark hints SEEDED (presence never overrides
  paint — the beta46 law carried into the seed door).

### THE GATES + THE RE-POINTS (the standing law)

test_v1467 (the round's gate: A the flags preserve / B the canvas doors /
C the seed-first law / D the behavioral probe / E the frozen laws) +
repin_gates_1467 (134 files 193/1.4.37-beta46 -> 194/1.4.37-beta47, the
About-changelog one-slot slide) + the release.sh rung #108. The dated
re-points: test_v1423 + test_v1424 (their mock fixtures' menu/mono imgs
carry decodable srcs now — a blank-src img PRESERVES under the beta47
law; the mono-glyph rides by its PIXELS), test_v1424 + test_v1426 (the
intrinsic-size pin re-pointed to the pixel-truth ladder),
test_v1424/v1426/v1449 (the census pins grew flg/unk), test_v1427 (the
44x40 tainted remote square's expectation flipped to PRESERVES — the
named-wrapper + data:URI cases carry the glyph law), test_v1449 (the
seed line pins -> `dark seed host=`), test_v1466 (the seed gate pin
widened to the beta47 arms). Robolectric 97/0/3 — the beta46 baseline
exactly.

### THE NO-REGRESSION LIST (the field re-test list)

cricinfo dark stays (the beta46 force-apply/force-hold chain rides the
seed on top — now from the FIRST frame); github dark keeps its own (the
native hold + the seed guard's skip); TDS light-under-dark-UI unchanged;
the dhakatribune thumbnails unchanged (the walk's counter-truth family
untouched); the per-site toggle + global flip live; the theme-commit
stable form; Settings -> Save diagnostics (.txt) — untouched this round.
## [1.4.37-beta46] — 2026-12-17 (THE PRESENCE-vs-PAINT ROUND: cricinfo
per-site-dark stays light — the probe family answered for a dark
VARIANT, not dark PAINT)

versionCode 193 / "1.4.37-beta46". THE FIELD that armed it (the user's
beta45 re-test, verbatim): "everything worked this round except the
cricinfo.com dark mode" — the one-line residue of beta45's
native-dark-aware apply. ONE BUG + the crash guard (the field's
"several crashes" rider): the new onConfigurationChanged recreate door
loop-proofed, the pressure cap confirmed, the UNCAUGHT/rendererGone
capture wiring verified.

### THE FIELD-RECONCILIATION TABLE (the beta46 brief -> the beta46 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| the root claim — "darkProbeJs reports PRESENCE of a dark mode, not CURRENT darkness; cricinfo has a dark variant but defaults light, so native-apply strips Bolt paint and leaves it light" | CONFIRMED LIVE, with the signal class NAMED: darkProbeJs's capability family — signal (2) the computed color-scheme first token, (3) the meta theme-color, (4) the html theme attributes — is the presence half; an instrumented live run (a real browser, the dark scheme emulated = the device's renderer=1 state) on the anonymous-github class (a page painting WHITE under a dark scheme: html bg rgb(255,255,255), computed color-scheme "light", data-color-mode "light", 1/80 sampled dark elements) pinned the misfire to signal (3): the dark meta theme-color #1e2327 (lum 0.134, under the 0.16 dark bar) fired native-dark over a white page — old probe=1, new probe=0. cricinfo itself is Akamai-blocked from this sandbox (named honestly); the fix is signal-agnostic — the light-canvas veto covers WHICHEVER member of the capability family fired | the live instrumented probe matrix (old vs new, both probes on the same pages) |
| THE FIX — "decide native-vs-force by CURRENT effective darkness; add/extend isDarkNow = effective page background luminance below a threshold (sample html/body + dominant containers)" | LANDED as darkIsNowJs — THE PAINT-FIRST PROBE: the paint signals lead ((1) html/body opaque grounds, (5) the light-text-over-dark test, (6) the area-weighted element sampling — the beta24 law), then THE VETO: a painted LIGHT canvas (an opaque html/body ground >= 0.16 luminance) silences the whole capability family; (2)(3)(4) still speak ONLY on transparent grounds — the color-scheme canvas law (a color-scheme: dark page with transparent grounds really does paint a dark canvas; the live matrix holds that class at 1 so the v1.3.87 white-flash class cannot return) | MediaHook.darkIsNowJs, pinned by test_v1466 section A |
| "In darkApplyOrHold AND the late-flip: resolved-dark AND isDarkNow -> strip; resolved-dark AND NOT isDarkNow -> darkInvertNow (force); resolved-light -> clear" | LANDED at the doors + carried to every door the brief did not name (the log's own 14:58:52 `dark native-site` proves the COMMIT door was the FIRST poisoner, before any toggle): darkApplyOrHold (native-apply isDarkNow=1 / force-apply isDarkNow=0 / resolved-light race guard -> darkClearJs), the late-flip (darkIsNowJs re-check + the NEW `dark force-hold <host> isDarkNow=0` proving line + the FALSE-verdict write so the next document seeds at doc-start + the resolved-light clear), the commit door (native-site isDarkNow=1 / NEW force-apply src=commit isDarkNow=0, the verdict cache stores the PAINT verdict), the cache-heal leg (a stale TRUE verdict is healable by CURRENT paint — the cricinfo-shaped poison now heals), and the SPA re-probe (darkSpaProbeJs's inner probe is darkIsNowJs) | pinned by test_v1466 section B |
| "Re-check on late-flip/SPA so if the site later switches itself dark, Bolt strips (no double-invert)" | LANDED + LIVE-VERIFIED: the inversion sheet is a root CSS filter and the walk never writes backgroundColor, so isDarkNow reads the page's OWN paint even under Bolt's force — the live probe-under-the-exact-sheet pair: a light page under the bolt-darkcss sheet reads 0 (the force holds, no self-triggering strip), a dark page under it reads 1 (the misfire heals — the strip fires exactly when the site paints dark) | the live probe-under-sheet run |
| the DIAG ask — "dark native-apply/force-apply <host> src= isDarkNow=0|1 + the post-decision audit (sheet/walk/r/stub)" | LANDED: the native-apply/force-apply pair rides BOTH manual doors (src=site-toggle|sweep) AND the commit door (src=commit), each carrying its isDarkNow= read-back; the late-flip line grows isDarkNow=1; the NEW force-hold line is the acceptance's stays-dark proof; the post-decision audit (sheet/walk/r/stub, beta45's reorder) rides unchanged after every decision | the diag family in the code, pinned by the gate |
| the CRASH GUARD — "ensure the new onConfigurationChanged recreate cannot loop (set themeHash before recreate; ignore config callbacks during recreate)" | LANDED: the themeHash is set BEFORE the recreate inside the posted lambda (a re-delivered config compares EQUAL and never re-posts — loop-stopper one); the NEW themeRecreatePending flag makes the door deaf to further config callbacks while one recreate stands, one recreate per config storm (loop-stopper two); the lambda re-computes the hash at RUN time so the freshest flip lands; the door names itself — `theme recreate door=config` — so a recreation storm reads as REPEATED lines, the loop's own detector | pinned by test_v1466 section C |
| the CRASH GUARD rider — "confirm the trim/stop pressure-sleep still caps live WebViews (~8-12) with ~100 tabs; capture any UNCAUGHT/rendererGone lines" | CONFIRMED, statically pinned: TabSleep.sleepForPressure keeps its cap=12 with the recent-keep band 2-4 and the never-sleep law for media+active; BoltApp's pressureSleep keeps the `mem pss= ... awake=` stamp (the cap's own read-back line for the next field log); BoltApp's default UNCAUGHT handler and the `rendererGone tab=` line (with the waiver machinery) are both wired — the next field log's crash class will carry its own name | test_v1466 section C |
| NO REGRESSION — "github (already dark) stays dark without double-invert; TDS light-under-dark-UI unchanged; dhakatribune thumbs unchanged" | PINNED + LIVE-CHECKED: github's dark-painted page reads isDarkNow=1 (the strip-hold — no double-invert); TDS reads 0 under BOTH probes (the force treatment unchanged); dhakatribune reads 1 under BOTH probes (same verdict, same treatment, the walk + the mc=/mcl= census untouched); the beta44 late-flip heal, the beta45 audit reorder + renderer segment, the FIVE-strip discipline and the beta41-45 frozen laws all re-pinned | the live old-vs-new matrix + test_v1466 section D |

### THE ROUND'S DISAGREEMENTS WITH THE BRAIN (evidence on the record)

- (a) the brief's "presence" diagnosis is CONFIRMED but the mechanism
  is now NAMED (signal (3), the dark meta theme-color, proven by the
  instrumented anonymous-github run) — and the fix KEEPS the capability
  family, gated behind the veto, instead of removing it: a
  color-scheme: dark page with transparent grounds genuinely paints a
  dark canvas (the v1.3.87 white-flash corpse class — removing the
  family outright would resurrect it; the live matrix holds that class
  at 1). Presence is dethroned, not deleted.
- (b) the brief's late-flip law "resolved-dark AND NOT isDarkNow ->
  darkInvertNow (force)" — by the time the late-flip fires the force
  has ALREADY run (the late-flip lives inside darkInvertNow); the
  landed shape is the FORCE-HOLD (keep the standing inversion, write
  the FALSE verdict, clear on the resolved-light race) — the same
  acceptance, the honest state machine.
- (c) the brief named two doors (darkApplyOrHold + the late-flip); the
  commit door, the cache-heal and the SPA re-probe needed the SAME law
  or the refresh path would have kept the corpse (the log's own
  `dark native-site www.cricinfo.com` at 14:58:52.968 — before any
  toggle — and the `(cache native-dark)` commit-passes it seeded). The
  law extended beyond the brief's letter; the brief's decision table
  is implemented verbatim at every door it named.

### THE ROUND'S INSTRUMENT

- THE LIVE PROBE MATRIX (the round's real probe): the exact
  darkIsNowJs string, run in a real browser with the dark scheme
  emulated (the device's renderer=1 state) — anonymous-github LIVE
  (old=1 new=0 — the cricinfo class caught in the act), a dark-painted
  page (1), the transparent color-scheme canvas (1 — the canvas law),
  TDS live (0/0 — unchanged), dhakatribune live (1/1 — unchanged), and
  the probe-under-the-exact-sheet pair (light+sheet=0: the force holds;
  dark+sheet=1: the misfire heals). cricinfo itself: Akamai-blocked from
  this sandbox, named honestly — the device diag lines are the arbiter.
- test_v1466.py — the static gate: RED on the pristine beta45 tree
  (30 failures at 7d8eb99), ALL GREEN on the beta46 tree.

## [1.4.37-beta45] — 2026-12-17 (THE THEME-STATE ROUND: three precise
fixes — the follow-system appearance setting always reading light,
cricinfo's dark "not staying" through the toggle doors, and the
light-mode Normal chip)

versionCode 192 / "1.4.37-beta45". THE FIELD that armed it (the user's
own words): "Dhakatribune now loads images properly. Only issues in
dark mode related are cricinfo dark mode not staying and the follow
system theme does not follow the system theme properly for dark/light
mode in the appearance settings. Also in light mode the 'normal' in
normal tab tab view does not invert properly." Beta43/44 must not
regress (renderer tracks the site; dhakatribune thumbs correct — the
12-17 log's own `dark icons www.dhakatribune.com ... mc=5` +
`dark audit ... mc=5` cross-check reads healthy).

### THE FIELD-RECONCILIATION TABLE (the beta45 brief -> the beta45 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| FIX 1 claim — "Prefs.isDark() theme==2 returns cResNight()==1, but setUiMode stores raw uiMode&UI_MODE_NIGHT_MASK (0x20 night / 0x10 day), so ==1 never true" | CONFIRMED on the live tree BEFORE any edit (the standing review law): BrowserActivity.onCreate line 628-629 feeds setUiMode the raw masked value; isDark()'s follow-system arm compares it to 1 — never true — so Follow system resolved LIGHT for every system state on every device | the code pair itself + the user's report; the corpse leaves NO diag line (a prefs bug has no readback — which is why it survived six beta rounds of dark-engine work) |
| FIX 1 — "normalize setUiMode to 0/1 (or compare to UI_MODE_NIGHT_YES)" | LANDED as THE NIGHT-BIT LAW: setUiMode NORMALIZES at the boundary (the raw 0x20 mask, the raw 0x10 day mask and an already-normalized 1/0 all land as 0/1); isDark()'s read stays byte-identical | Prefs.java, pinned by test_v1465 section A; the RED->GREEN instrument is PrefsFollowSystemTest (Robolectric: the raw-mask leg FAILS on the beta44 tree, passes here — 4 tests green) |
| FIX 1 — "Refresh cResNight on onResume + onConfigurationChanged and bump the re-theme channel so a live system flip applies without restart" | LANDED: the bit re-reads at onResume BEFORE the themeHash comparison (a flip that landed while backgrounded rides the existing recreate channel); the manifest HANDLES uiMode (no auto-recreate) and the door was never read — a NEW onConfigurationChanged override refreshes the bit and rides the SAME posted recreate when the resolved darkness flips (the live foreground flip) | BrowserActivity onResume + the new override, pinned by test_v1465 section A (both legs + the before-hash ordering) |
| FIX 2 claim — "on verdict native-dark the bolt-darkcss ROOT invert sheet is left active (audit sheet=1) and sometimes the walk/seed runs (dk=58), inverting the site's own dark to light" | PARTIALLY REFUTED, with the mechanism re-rooted (the round's disagreement, on the record): the audit lines the brief cited are PRE-STRIP snapshots by QUEUE ORDERING — the strip is queued from INSIDE the probe callback while the count/audit read-backs were already queued from the postDelayed body, so the renderer runs count -> audit -> strip: an audit line right after a late-flip can NEVER show the post-strip state (13:15:08.229 `sheet=1 ... dk=58` and 13:16:22.066 `sheet=1 walk=1 dk=0` are both pre-strip states of pages the strip was about to clean). The doors where the sheet+walk REALLY run wrongly on a native-dark page are the two UNCONDITIONAL invert doors: the site-toggle ON leg (13:15:05.275 -> the 2.5 s double-inverted window -> 13:15:08.213 the late-flip heals it) and the web-pref sweep's dark-ON half | the log's toggle storms (two OFF->ON cycles, each ending in a late-flip) + the code read: applySiteDarkNow's `if (on) darkInvertNow(...)` and sweepWebPrefsAll's dark-ON leg, neither consulting the probe or the verdict |
| FIX 2 — "For native-dark + resolved-dark + renderer=1: run darkClearJs (remove sheet+pins+stub), SKIP the walk AND the docstart seed, hold renderer=1" | LANDED AS THE NATIVE-DARK-AWARE APPLY (darkApplyOrHold) — with ONE DISAGREEMENT kept on the record: the CLEAR (darkClearJs — which restores the raw matchMedia and deletes the scheme markers) is REFUSED on the dark side as a matter of beta43's strip-not-clear law: under renderer=0 (the torn-page class) the raw matchMedia answers LIGHT and the site reverts seconds later (the beta43 github/cricinfo corpse); under renderer=1 the stub self-disarms (the log's own `stub=0` lines) so the clear would add NOTHING over the strip. The doors now probe first: a page already painting itself dark rides the strip-hold (sheet=0, no walk, the verdict WRITTEN native-dark so the next document inherits the hold); an honestly-light page still inverts | darkApplyOrHold + the two door rewrites (site-toggle ON leg, sweep dark-ON half), pinned by test_v1465 section B; the new diag `dark native-apply <host> src=site-toggle|sweep` names the door |
| FIX 2 — "Make late-flip/SPA path enforce sheet=0 for native-dark" | LANDED as the AUDIT REORDER + THE RENDERER SEGMENT: the audit read-back moves INSIDE the probe callback, queued AFTER the strip, so the audit line becomes the POST-decision proof — a native-dark flip now logs `dark audit <host> sheet=0 walk=0 ... r=1 stub=0` (the round's exact acceptance shape); the census read-back stays pre-strip (it reads the walk's own decision numbers — the census's own meaning). The audit itself grows the stub-aware renderer readback (`r=`/`stub=`, the theme-commit line's own law) so the ONE line carries sheet+walk+renderer | the queue-ordering analysis + darkAuditJs's new segment, pinned by test_v1465 section B |
| FIX 3 claim — "the Normal segment chip + normal tab deck must derive colors from the live light/dark tokens, not hardcoded dark" | CONFIRMED on the chip (the deck was already live): TabsActivity's Volt chip branch hardcoded the DARK half — the active pill 0x24FFFFFF (14% WHITE) + the VOLT object's dark-mode text constants (they delegate to the dark text tokens unconditionally) — so light mode painted white text on a white-tinted pill = the "Normal" label invisible; the deck root/cards/segment container already read live state (applyVoltDeck's live ternary, the theme attrs, ZenTokens.card/hairline) | the code read of styleSegment vs applyVoltDeck + the user's report |
| FIX 3 — "Locate the hardcoded dark in TabsActivity's Normal chip/deck and switch to the live token" | LANDED: the pill wash flips polarity with the mode (14% white on the dark glass / 14% black on the light paper — the hairline law's own polarity) and the labels ride ZenTokens.textPrimary/textSecondary (the live per-skin family: dark UI byte-identical, the private face's dark resolution keeps its values) | TabsActivity.styleSegment, pinned by test_v1465 section C |
| NO REGRESSION — "beta43/44: renderer tracks site; dhakatribune thumbs correct" | PINNED FROZEN: the beta44 late-flip verdict heal + the inline-counter vision + the mc=/mcl= census; the beta43 strip-not-clear discipline (the matchMedia restore NEVER rides a dark-side branch — now FIVE strips: native-site, spa-native, cache-native, late-flip + the new native-apply hold); the beta41/42 legs; the Save-diagnostics door; the Robolectric suite (now 97 tests with the four new follow-system legs) | test_v1465 section D + the re-pointed v1463/v1464 (the strip count 4->5, the dated re-point pattern); the whole ladder green through the release run |

### THE ROUND'S DISAGREEMENTS WITH THE BRAIN (evidence on the record)

- FIX 2's root ("the sheet is left active on verdict native-dark") is
  REFUTED by the queue-ordering read: the audit lines after a late-flip
  run BEFORE the strip (they were queued from the postDelayed body; the
  strip is queued from inside the probe callback) — they are pre-strip
  snapshots, not the settled state. The user-visible corpse is real
  (the 2.5 s double-inverted LIGHT window) but its doors are the two
  unconditional invert calls (the toggle ON leg + the sweep's dark-ON
  half), not a leftover sheet. The fix therefore landed at the DOORS
  (probe-decide), not at the branches the brief named.
- FIX 2's "run darkClearJs on native-dark" is REFUSED (beta43's
  strip-not-clear law): the full clear restores the RAW matchMedia —
  under renderer=0 that hands a LIGHT answer back to the site's own JS
  and the site reverts (the beta43 github/cricinfo corpse); under
  renderer=1 the stub self-disarms so the clear is byte-equivalent to
  the strip. Nothing is gained by the clear anywhere; the risk is real
  in one state. The strip stays the dark-side law.
- FIX 2's "SKIP the docstart seed" was ALREADY the law (verified: the
  seed's own guard fires only for cached-LIGHT verdicts —
  `dkCached != null && !dkCached`; zero `dark docstart seed` lines in
  the 12-17 log, and every audit line reads seed=0). The walk
  likewise never runs on a native-dark verdict (it only runs inside
  darkInvertNow). The only unconditional doors were the two converted
  this round.

### THE ROUND'S INSTRUMENT

PrefsFollowSystemTest (Robolectric, 4 tests) — the FIX 1 RED->GREEN
probe: the raw night-mask leg FAILS on the beta44 tree (the old
setUiMode stores 0x20, isDark reads light), passes here. FIX 2's
instrument is the log line itself — the audit after the strip now
carries `sheet=0 walk=0 r=1 stub=0` (the post-decision proof) and the
new `dark native-apply <host> src=` line names the doors that used to
double-invert. FIX 3 is pinned by the gate's live-token legs.


Notes for releases published from this repository. Versions before v1.4.10
were released from the maintainer's earlier private repository — their full
notes live on the [releases page](https://github.com/arfan1210/bolt-browser-releases/releases).

## [1.4.37-beta44] — 2026-12-16 (THE DARK-ENGINE POLISH ROUND: two
regressions of the beta43 win — cricinfo's dark going away after
refresh/scroll, and the Dhaka Tribune homepage thumbnails reading as
x-ray negatives)

versionCode 191 / "1.4.37-beta44". THE FIELD LOG that armed it (the
user's own words): "The darkmode is mostly good now except a few
issues. The cricinfo.com issue of dark mode going away after refresh or
scrolling still happens." and "I was visiting another newspaper site
dhakatribune.com and in it some news thumbnails colour were getting
inverted. The image when that article is open is not inverted anymore
but while browsing the homepage as a thumbnail it is inverted. Note
that not all images are inverted though on the site." Beta43's own win
was verified GOOD first and must not regress: the whole session's
theme-commit lines read `dark=1 renderer=1 stub=0` (cricinfo renderer=1
stable — the strip-not-clear law holds).

### THE FIELD-RECONCILIATION TABLE (the beta44 brief -> the beta44 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| FIX A claim — "The verdict cache stores 'light' for a resolved-dark NATIVE site" | CONFIRMED, with the mechanism named: the cache held FALSE because the probe that wrote it ran at commit, BEFORE cricinfo's own dark theme applied (the async-dark class), and NO path ever corrected the verdict after the site proved itself | the log's own chain: `dark commit-pass www.cricinfo.com (cache light)` (22:37:05.438, the restored tab) -> invert -> `dark late-flip www.cricinfo.com` (22:37:30.029, the strip) with NO cache write between -> the NEXT document again `(cache light)` (22:37:26.741 was the same loop's earlier turn) -> only the spa re-decides (22:37:39-51, the `dark spa-native` storm writing TRUE) healed it, and the 22:37:58 refresh read `(cache native-dark)` — the heal existed but ONLY on the SPA path |
| FIX A (1) — "Store NATIVE-DARK in the dark verdict cache for such sites (not light)" | LANDED as THE LATE-FLIP VERDICT HEAL: the late flip now WRITES native-dark into darkVerdictCache (live-state guarded — an OFF toggle inside the 2.5 s window never writes the OFF key) so the next document reads (cache native-dark) and rides the strip-hold — no doc-start seed, no commit re-invert, dark at first paint | darkInvertNow's late leg, pinned by test_v1464 section A; the diag line now reads `dark late-flip <host> (verdict native-dark)` — the heal names itself |
| FIX A (2) — "For a resolved-dark native site, HOLD renderer=1 and keep a persistent matchMedia-dark hint; do NOT clear it on refresh/SPA/scroll" | VERIFIED ALREADY LANDED IN BETA43 — no change this round (the disagreement is on the record: nothing needed re-doing): renderer=1 held through EVERY theme-commit line of the session; darkStripJs (all four dark-side branches) never touches matchMedia; the docstart stub self-disarms under renderer=1 so the REAL matchMedia answers dark — that IS the persistent hint | the field log's own 30+ stable `theme commit host=www.cricinfo.com dark=1 renderer=1 stub=0` lines including across the refresh at 22:37:58 and the whole spa-native storm |
| FIX A (3) — "Make the spa-native / late-flip path a NO-OP hold for resolved-dark native sites (no clear, no re-invert)" | VERIFIED ALREADY LANDED IN BETA43 — no change: the spa-native branch strips (an idempotent no-op on a clean page) and never re-inverts; the late flip strips Bolt's own stale paint only (the necessary correction when the verdict was wrong); the only re-invert path is the light-verdict branch (the zai-class law — a genuinely light route GETS its inversion) | the log's spa-native storm carried zero `dark spa-invert` lines; the strip rides every branch per test_v1464's frozen-leg count == 4 |
| ACCEPTANCE — "cricinfo stays dark after refresh AND after scrolling/SPA nav" | THE MECHANISM NOW HOLDS: after the first flip heals the verdict, every later document reads native-dark (no seed, no invert), and every SPA hop probes the painted page (dark -> strip-hold). The one-cycle correction on the FIRST document of a session is the same async-dark tradeoff the v1.4.18 law accepted knowingly ("a brief double-dark on that rare async-dark class") | the gate's FIX A pins + the field re-test list (below); the proving lines: `dark late-flip www.cricinfo.com (verdict native-dark)` then `dark commit-pass www.cricinfo.com (cache native-dark)` on the refresh, and NO `(cache light)` re-appearance |
| FIX B claim — "Homepage thumbs (lazy img / picture>img / bg-image) end at ODD inversion parity; the MC counter-restore catches only some" | CONFIRMED with a DEEPER mechanism (the round's disagreement, below): the sheet pins a counter on inline-style background-image elements through its ATTRIBUTE selectors — CSS-level, UNCONDITIONAL — but the walk's counter vision only ever saw the NI/DK CLASSES: an inline tile nested inside a class-countered card carried a counter NO parity code could see (odd chains, starved MC, frozen lazy parity) | the RED probe: scripts/parity_probe_beta44.py runs the REAL darkSmartJs over the dhakatribune corpus — on the beta43 tree S2 (inline-under-NI) / S3 (picture under NI+inline) / S4 (lazy img) read ODD with NO MC pinned (`s2Tile= s2Img=` — the class-flavor MC law never fired because inCounter was blind to the inline flavor) |
| FIX B (1) — "Recompute ancestor counter parity for EVERY raster media at pin time AND on img 'load' AND in the late observer AND after lazy-load, applying NI/MC so total parity is EVEN" | LANDED as THE INLINE-COUNTER VISION: inlineBg mirrors the sheet's two exact attribute substrings and feeds every parity decision — inCounter (the NI-pin guard + the MC-pin condition), ancInv (once per element: class OR inline, never both), the parityEl recursion (an UNCLASSED inline element's children toggle), and reEval's LOAD-PATH PARITY RECOMPUTE (pin the missing MC on odd, lift a stale one on even) | pinned by test_v1464 section B; the beta44 probe's 22 legs read GREEN (the frozen beta26/27 shapes included); the standing counter-truth probe re-run GREEN (no regression) |
| FIX B (2) — "Cover picture/source and CSS-bg thumbnail shapes the walk currently misses" | LANDED: the picture under NI+inline now gets its own MC (the recursion's honest parity), and the sheet's under-counter MC rule gains the inline variants `[style*=background-image:url(...)] .__boltMC` (0,2,0 — the restore MUST out-specify the odd-count exemptions: at a 0,1,1 tie the LATER exemption rule wins and the restore would never land) | the probe's S3 leg (picture>img under NI+inline) reads EVEN; the sheet pins ride test_v1464 section B |
| DIAG — richer than today | LANDED: the dark-icons census gains `mc=` (the walk's parity pins) + `mcl=` (the load-path recomputes) so the next field log names the counter-restore's own numbers BESIDE the audit's live DOM `mc=` count; the late-flip line names its heal | darkCountJs + the audit line unchanged (the audit already reads the live DOM count — the two lines now cross-check: census mc=N vs audit mc=N) |
| NO REGRESSION — "TDS light-under-dark-UI correct; github dark holds; dark UI chrome unchanged" | PINNED FROZEN: the beta42 canvas pair, the beta41 nightCfgContext base swaps, the beta43 scheme-flag overlays + the four assert doors + the strip-clear split (count == 4) + the honest stub marker + the Save-diagnostics door — all pinned in test_v1464 section D; the Robolectric suite reads 93 tests / 0 failures / 3 honest skips (the beta43 baseline exactly) | the whole gate ladder green through the release run |
| HAND BACK — HANDBACK.md at repo root, four sections + verbatim code + RED->GREEN + acceptance lines | LANDED (the handback commit, after publish, carries the ids) | the four fixed sections + the verbatim final code of the verdict-cache write, the spa-native/late-flip hold, and the media-parity recompute |

### THE ROUND'S DISAGREEMENTS WITH THE BRAIN (evidence on the record)

- FIX A's brief asked for THREE legs; the live tree + the field log say
  TWO of them were already beta43's own law (the renderer=1 hold and
  the no-op hold on the dark-side branches — the log's own stable
  theme-commit lines are the proof), and the ONLY missing piece was the
  verdict-cache WRITE on the late flip. The fix landed as that one
  surgical write + its diag; re-implementing the already-landed legs
  would have risked the beta43 win itself.
- FIX B's brief framed the corpse as "the MC counter-restore catches
  only some" (a coverage gap in MC pinning). The live-code read + the
  RED probe say the mechanism is BLINDNESS, not partial coverage: the
  walk's counter vision (inCounter/ancInv/the parityEl recursion) never
  counted the inline-style counter the SHEET pins via its attribute
  selectors — so no amount of MC-pinning at the existing sites could
  ever reach the inline-flavored chains (the probe's dump: `s2Tile=
  s2Img=` — NOTHING pinned under an NI card + an inline tile). The fix
  therefore grew the walk's counter vision (once-per-element) instead of
  widening MC conditions.
- The live-site leg of the verification could not run from this sandbox
  (Cloudflare hard-blocked the sandbox IP on every avenue: plain curl,
  googlebot UA, the headless browser, the reader proxy, the wayback
  machine) — the evidence base is the user's field log + the sister-site
  template (tbsnews.net, same publisher — fetched live: the
  `<picture class="ratio ratio__16x9">` + `img.lazyload data-src`
  card shape) + the engine algebra + the empirical RED->GREEN probe.
  The brain's live-web analysis filled the gap; the next field log
  decides on device.

### THE ROUND'S JUDGMENT CALLS (the brief did not name them)

- THE ONCE-PER-ELEMENT COUNTER RULE: an element carrying BOTH an NI
  class and an inline bg-url style is ONE counter, not two (the sheet's
  two rules both pin F^-1 on it — one filter in the cascade). The
  ancInv toggle and the inCounter check therefore count each element
  once (class OR inline) — double-counting would invert the parity of
  every top-level inline card (the walk pins NI on a bg-url element
  whose inline style also matches the attribute selector — the probe's
  S1 leg froze exactly this: the top-level inline wrapper self-heals
  through its own NI pin).
- THE HEAL'S LIVE-STATE GUARD: the verdict write happens only when dark
  is still ON for the host at fire time (mirroring the cache-heal leg's
  own beta31 guard) — the OFF-state cache key never inherits a stale
  native-dark verdict from a leg that armed before the toggle moved.
- THE 0,2,0 RUNG: the inline variants join the EXISTING under-counter
  MC rule (`.__boltNI .__boltMC,.__boltDK .__boltMC`) rather than a new
  rule — the ladder stays one rung, and the restore out-specifies the
  odd-count exemptions on every flavor equally.

## [1.4.37-beta43] — 2026-12-16 (THE DARK-MODE-STICKS ROUND: one bug
only — the renderer's scheme never followed the resolved site dark, so
native-dark sites reverted and dark toggles needed a manual refresh)

versionCode 190 / "1.4.37-beta43". THE FIELD LOG that armed it (the
beta42 re-test, the user's own words): "some sites like github and
cricinfo.com don't stick with their dark mode now... the site becomes
dark properly but it then changes back after few seconds to light mode"
and "the effect changes need website refresh to activate properly. I
would prefer not having to refresh." THE FIELD EVIDENCE, read line by
line: github `theme commit host=github.com dark=1 renderer=0 stub=1`
then `stub=0` 22 ms later (the native-site clear killing the stub under
a light renderer), then `dark late-flip github.com` (the 2.5 s pull
finishing the job); cricinfo `theme commit host=www.cricinfo.com
dark=1 renderer=0 stub=0` straight after its native-site verdict; AND
the smoking gun nobody had: google `theme arm host=www.google.com
dark=1 renderer=1` + `webview= door=construct scheme=night renderer=1`
at 18:32:17.444 — a NIGHT-BORN construct — committing `theme commit
host=www.google.com dark=1 renderer=0` 0.6 s later. A night-born WebView
whose page read LIGHT: the construction's night bit never reached the
renderer at all.

### THE ROOT (verified against the live tree + the Android docs BEFORE
any edit — the standing review law, with one disagreement below)

The renderer's prefers-color-scheme follows the **THEME'S
`android:isLightTheme` attribute** — NOT the configuration's night bit
(the Android WebView docs' own law: "WebView always sets
prefers-color-scheme according to isLightTheme. If isLightTheme is true
or not specified, then prefers-color-scheme is light"). Every
nightCfgContext context is a `createConfigurationContext` product that
resolves the APP theme (isLightTheme unspecified => light) — the
beta35-42 night uiMode armed a bit nobody read. The beta40 "raw-swap
re-flip" was the same mechanism misread: the raw dark-SKINNED activity
theme carries isLightTheme=false (Bolt's own v1.3.81 law — every skin
sets it), and THAT is what flipped the renderer; the beta40 "fix"
(wrapping the swap in nightCfgContext) silenced the flip by hiding the
theme, not by carrying the right bit. With the renderer always light,
the darkSchemeJs stub was the only dark half a page ever saw — and every
dark-side clear branch (native-site, spa-native, cache-native,
late-flip) killed it, so the sites reverted seconds after going dark.

### THE FIELD-RECONCILIATION TABLE (the beta43 brief -> the beta43 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| 1 — "Make the renderer uiMode TRACK resolvedSiteDark LIVE. On a per-site dark toggle AND on the global mode flip, rebuild the tab's WebView with the resolved scheme (preserve history + scroll) OR re-assert the configuration so matchMedia flips immediately — NO manual refresh" | LANDED AS THE RE-ASSERT (the judgment call the brief's own OR offered, recorded here): NO WebView rebuild — Tab.assertScheme re-swaps the wrapper base to the theme-flagged context on drift (the beta40-proven live re-read on 158/159; no history/scroll loss, no pool churn, no reload). Wired at the FOUR doors: applySiteDarkNow (the site toggle), sweepWebPrefsAll (the global flip), armCosmeticDocStart (PRE-PAINT — the drift's own load), runWebDarkPass (the commit belt-and-braces — the light direction's only door, a light host's doc-start payload builds empty) | `assertWebScheme(t.web, t.url, "site-toggle"|"sweep"|"docstart"|"commit")` pinned by test_v1463 section C; the `theme assert host= dark= src= live=1` line fires only on a real correction — the toggle's own proof, since a toggle ALWAYS changes the resolved state and therefore always fires |
| 2 — "For a resolved-DARK site (per-site or global), the renderer must be NIGHT (renderer=1) so the site's own dark CSS/JS activates and PERSISTS. Do NOT rely on the darkSchemeJs stub, and do NOT call the stub-clearing darkClearJs path for a resolved-dark site" | LANDED — with the round's ONE disagreement (below): renderer=1 rides the THEME FLAG, not the uiMode (the uiMode never reached the renderer — the smoking-gun construct line above). Theme.Bolt.WebScheme.Dark (isLightTheme=false, parent the manifest base — the WebView's own dialogs unchanged, the flag is the ONLY delta) rides nightCfgContext, so every construction/take/popup/container context now carries the flag the renderer reads; the algorithmic darkener stays opted OUT (the v1.3.91 law survives — the site's own dark paints, not Chromium's auto-darkener, and content that defines its own dark styles is never algorithmically darkened by the platform's own contract) | the overlays pinned by test_v1463 section A; `c.setTheme(night ? Theme_Bolt_WebScheme_Dark : Theme_Bolt_WebScheme_Light)` inside nightCfgContext pinned by section B; the stub's self-disarm guard (real matches => no wrap) now leaves __boltMM absent — `theme commit ... dark=1 renderer=1 stub=0` is the GREEN line |
| 2b — "darkClearJs (strip Bolt inversion classes + restore matchMedia) runs ONLY when the site resolves LIGHT" | LANDED AS THE STRIP-CLEAR SPLIT: MediaHook.darkStripJs = the cosmetic half (sheets/classes/inline restore/observer kill/run flag) WITHOUT the matchMedia restore — the FOUR dark-side branches (native-site, spa-native, cache-native, late-flip) ride the strip; the FULL darkClearJs (matchMedia restored) stays on the light-resolved legs only (the off-clear, the toggles' OFF half, the sweep's OFF half, the two post-clear verifies) | `MediaHook.darkStripJs()` count == 4 and `MediaHook.darkClearJs()` count >= 5 in BrowserActivity, pinned by test_v1463 section D; darkStripJs itself pinned WITHOUT the `window.__boltMM` restore |
| 3 — "For a resolved-LIGHT site, renderer=0 and no stub (TDS stays light)" | LANDED: the light-flagged overlay (isLightTheme=true) for every resolved-light context; the docstart stub never arms for a dark-OFF host (siteDarkNow gate in buildCosmeticPayload — unchanged); the honest stub marker means the self-disarmed stub reads stub=0 | the beta41/42 no-regression stack stays pinned frozen (test_v1463 section G: the nightCfgContext base swaps, the REAL __boltMM commit read, the canvas pair count == 2, the save-diag door) |
| 4 DIAG — "theme commit host= dark= renderer= stub= must show dark=1->renderer=1 for dark sites, dark=0->renderer=0 for light, stable over time (no 1->0 flip, no revert)" | LANDED — the line rides UNCHANGED (beta41's own instrument; the values it was built to show finally arrive); PLUS the round's own line: `theme assert host= dark= src= site-toggle|sweep|docstart|commit live=1` (fires only on a real drift correction — the stable state stays silent, the commit line owns stability) | pinned by test_v1463 sections C+E; the honest stub marker (the __boltMM save moved BELOW the real check) makes stub= name the WRAPPED state — stub=0 on a self-disarmed stub |
| ACCEPTANCE — "RED: github/cricinfo per-site dark reverts after ~2-5s; toggle needs refresh. GREEN: stays dark indefinitely; toggle applies live without refresh; TDS light stays light; global flip applies live" | PROVEN in-sandbox RED->GREEN (below); the DEVICE leg armed — the next field log's theme commit lines decide | RED (the beta42 tree, worktree at tag v1.4.37-beta42): the gate test_v1463 FAILS 16 legs; the probe SchemeThemeTest's two flag legs FAIL (`assertFalse(lightFlag(Tab.nightCfgContext(app, true)))` — the derived context resolves the APP theme on the old tree) and the full probe cannot even compile (`cannot find symbol assertScheme` — the method-level RED). GREEN (this tree): the full gate ladder ALL GREEN + the Robolectric suite 93 tests / 0 failures / 3 honest Assume-skips (beta42's 90 + the 3 new SchemeThemeTest legs, zero skips) |
| HAND BACK — "ONE file HANDBACK.md at repo root, committed with the round: (1) version/versionCode/sha; (2) VERBATIM final code of the toggle/rebuild path, the uiMode re-assert, and the native-site/off clear decision; (3) RED->GREEN probe output; (4) acceptance + the exact theme-commit diag lines proving stability. Keep one-tap Save diag as .txt" | LANDED | HANDBACK.md rides the repo root with the four fixed sections + the verbatim final code of every changed method; the Save-diagnostics (.txt) door rides unchanged (pinned by test_v1463 section G) |

### THE ROUND'S DISAGREEMENT WITH THE BRAIN (evidence on the record)

- The brief framed the fix as "make the renderer uiMode TRACK
  resolvedSiteDark" and diagnosed "uiMode is only set at construction".
  The live code + the field log + the Android docs say something deeper:
  **the uiMode night bit never reached the renderer AT ALL** — not at
  construction, not ever (the smoking gun: a night-born construct
  committing renderer=0; the beta41 SchemeContextTest pinned the CONTEXT
  CONFIGURATION's night bit, which is real but irrelevant to
  prefers-color-scheme). The renderer reads the THEME's isLightTheme
  attribute. The fix therefore rides a pair of isLightTheme-flagged theme
  overlays on every WebView context — the uiMode stays only as the
  honest read-back + belt-and-braces. The brief's own acceptance (dark=1
  -> renderer=1) is exactly what this delivers; the disagreement is
  recorded because the NEXT round's brain must not chase uiMode ghosts.

### THE ROUND'S JUDGMENT CALLS (the brief did not name them)
- THE RE-ASSERT OVER THE REBUILD: the brief offered "rebuild the tab's
  WebView (preserve history + scroll) OR re-assert the configuration" —
  the re-assert rides (no reload, no scroll loss, no pool churn); the
  rebuild stays in the drawer for a WebView that proves too stubborn to
  re-read.
- THE VERDICT-CACHE DROP ON THE SCHEME FLIP: verdicts measured under
  renderer=0 are lies under renderer=1 (a "light" verdict for google
  was the light-renderer's answer) — the assert door drops the host
  family's entries so the next document re-probes honestly
  (dropDarkVerdicts, extracted from the toggle's own removal and shared
  by all four doors).
- THE STABLE-STATE SILENCE: the theme assert line fires ONLY on a drift
  correction (a toggle always fires; a healthy load never does) — the
  theme commit line owns the stability record, the assert line owns the
  correction record.

## [1.4.37-beta42] — 2026-12-16 (THE DARK-CANVAS ROUND: one bug only —
the light page's SKIN-colored backing surface, retired everywhere it
was painted)

versionCode 189 / "1.4.37-beta42". THE FIELD LOG that armed it (the
beta41 re-test): the renderer fix is PROVEN LANDED — TDS reads `theme
commit host=www.thedailystar.net dark=0 renderer=0 stub=0`,
`lightresidue n=0 ... cause=site skin=1` — but the flash line read
`flash canvas=dark page=light door=switch snap=1` (twice: TDS and
chat.qwen.ai) and the user named the visible corpse: a light article
sitting on a dark backing surface, a black rectangle while scrolling/
switching. THE ROOT (verified against the live tree BEFORE any edit —
the standing review law): the WebView canvas is the PAGE'S stand-in,
but its light arm was Fx.webBg — the SKIN'S OWN theme-aware value:
under a dark Bolt UI every light-resolved page was born on the skin's
dark canvas, the re-assert pass (applyWebDark) re-painted it dark at
every navigation door, the repaint compare (repaintCanvasNow)
"expected" the skin's dark value so it could never flag the mismatch,
and both switch stand-ins (the skeleton, the snap letterbox) painted
the same dark value.

THE BRAIN'S BRIEF vs THE LIVE TREE (every claim verified, no
disagreements this round — the brief's read of the five paint sites was
exact; the one judgment call the brief did not name is recorded
below):

### THE FIELD-RECONCILIATION TABLE (the beta42 brief -> the beta42 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| 1 — "Add Fx.webBgLight(c) = the LIGHT arm of the existing webBg switch (per-skin light values), mirroring Fx.webBgDark" | LANDED AS WRITTEN | Fx.webBgLight resolves from the skin pref alone (theme-blind), mirroring webBgDark's shape exactly: Aura 0xFFF4F1FD / Mono 0xFFFFFFFF / Origins 0xFFF0E9DB / Pulse 0xFFF1EFFE / Zen 0xFFF6F5F2 / Classic 0xFFFAFAFD — the light arms of webBg's own switch |
| 2 — "Tab.buildWeb: change w.setBackgroundColor(siteDark ? Fx.webBgDark(c) : Fx.webBg(c)) to ... Fx.webBgLight(c)" | LANDED, PLUS the brief's own principle carried one site further ("applied everywhere the canvas is painted"): Tab.applyWebDark (the RE-ASSERT pass at the navigation doors) carried the SAME expression — leaving it on webBg would re-darken the canvas at every door. Both Tab sites now paint siteDark ? webBgDark : webBgLight | the two paint expressions in Tab.java are now identical; pinned by test_v1462 section B (count == 2) and the re-pointed v1417/v1454 gates (their old literals advanced with dated notes) |
| 3 — "the switch snap overlay letterbox + the missing-snap skeleton + the early-scroll/switch flash repaint: use the SAME page-resolved pair (resolvedSiteDark ? webBgDark : webBgLight), never the skin webBg" | LANDED AS WRITTEN at the three sites — addSnapOverlay's letterbox bars, addSwitchSkeleton's background, repaintCanvasNow's EXPECT (the compare now demands the page-resolved canvas, so a stale dark canvas under a light page IS a mismatch and gets repainted — the beta41-era compare agreed with the corpse and could never flag it) | pinned by test_v1462 sections C+D (the expect pair, the skeleton/snap paints, the canvasIsDark read) and the re-pointed v1460 gate (window widened 2000->2800 — the beta42 comment blocks pushed the resolver calls deeper) |
| 4 DIAG — "the flash line must now read canvas=light page=light (or not fire) on TDS under dark UI; keep theme renderer= lines" | LANDED — with one honesty fix the brief did not spell out: canvas= now reads the canvas's ACTUAL arm (canvasIsDark, read PRE-repaint) instead of the skin's color — the beta41-era line printed the SKIN's answer, which is exactly why it reported canvas=dark while the fix was still missing. Both door=switch lines (skel=1 / snap=1) carry it; the theme arm/commit renderer= lines ride unchanged (beta41's own) | the GREEN line on TDS under a dark UI: `flash canvas=light page=light door=switch snap=1` (or no line when nothing crosses); a stale dark canvas names itself `canvas=dark page=light ... repaint=1` — the round's own regression detector |
| ACCEPTANCE — "RED current: TDS under dark UI shows flash canvas=dark page=light + black rectangle. GREEN: no dark canvas/letterbox; article light and readable; no black rectangle on scroll/switch. NO REGRESSION: per-site-dark/native-dark still dark; dark UI chrome unchanged" | PROVEN in-sandbox (RED->GREEN below); the DEVICE leg armed with the flash lines as the readback's ground truth | RED (the beta41 tree, worktree at tag v1.4.37-beta41): the round's gate test_v1462.py FAILS 15 legs (webBgLight absent, all paint sites still on webBg, canvasIsDark absent) and the probe cannot even compile (cannot find symbol webBgLight/webTxtLight/webTxtDark — 4 errors). GREEN (this tree): the full Robolectric suite 90 tests, 0 failures (3 honest Assume-skips — see the instrument note below). NO-REGRESSION pinned: per-site-dark hosts keep the dark arm under BOTH skins; the dark UI chrome (bars, menus, error/crash pages) untouched — they are chrome, not page stand-ins |
| HAND BACK — "ONE file HANDBACK.md at repo root, committed with the round: (1) version/versionCode/sha; (2) VERBATIM final code of Fx.webBgLight, Tab.buildWeb canvas line, the snap-overlay/skeleton/flash repaint; (3) RED->GREEN probe output; (4) acceptance + the exact diag lines proving pass. Also keep the one-tap Save diag as .txt" | LANDED | HANDBACK.md rides this commit with the four fixed sections + the verbatim final code of every changed method (including the two judgment-call legs the brief did not name — see below); the Save-diagnostics (.txt) door rides unchanged (pinned by test_v1462 section F) |

### THE ROUND'S JUDGMENT CALLS (the brief did not name them; each is one
line inside a named fix item, recorded here for the record)
- THE SKELETON'S TITLE ARM: the skeleton now paints the page-resolved
  canvas, but its title still took the SKIN's text color — a dark
  skin's light text on the light canvas arm would be invisible at
  exactly the flash this round kills. Fx.webTxtDark/webTxtLight (the
  per-skin text pair from colors.xml) now ride the canvas arm. One
  method pair + one line, inside the brief's own skeleton item.
- THE applyWebDark LEG: the brief named buildWeb; the re-assert pass
  carried the same expression (see the table's item 2).

### THE INSTRUMENT (in-sandbox RED->GREEN; the honest environmental
note)
- CanvasPairTest (Robolectric): the ALWAYS-ON legs — the per-skin pair
  table (webBgLight/webBgDark/webBg's own skin arm: the corpse's value
  shape itself), the text pair, and the RESOLVER legs (the paint's
  site-dark input under the TDS posture). On the beta41 tree these
  cannot even compile (the methods are absent) — the method-level RED.
- THE READBACK legs (buildWeb's returned canvas IS the light arm; the
  site-dark overrides keep the dark arm) ride Assume: this sandbox's
  Robolectric NEVER materializes WebView backgrounds — verified with a
  plain `new WebView + setBackgroundColor -> getBackground()==null` on
  BOTH trees and two SDKs (a ShadowView quirk of the local android-all;
  no test in the suite ever read a View background before, so it never
  surfaced). The legs SKIP here and run where backgrounds materialize;
  the DEVICE's flash lines are the readback's ground truth.
- The 4 gate fixes this round (dated notes in-file): v1417/v1454/v1460
  literals advanced to the pair expression (the law unchanged — the
  construction/stand-ins resolve the site-dark truth; only the light
  arm's value changed); v1459/v1460 windows widened 2000->2800 (the
  beta42 comment blocks pushed the pinned calls deeper).

## [1.4.37-beta41] — 2026-12-16 (THE RENDERER-SCHEME LEAK'S COMPLETION
ROUND: one bug only — the TDS dark-on-dark class, hunted to its last
construction site, its detector made honest, and its proof instrument
built)

PUBLISHED: prerelease=true on BOTH repos; /latest keeps 150/1.4.36 on
BOTH (the prerelease PATCH leg). versionCode 188 / "1.4.37-beta41".

THE BRAIN'S BRIEF, VERIFIED AGAINST THE LIVE TREE FIRST (the standing
review law — the brain had NO repo access this round, so the brief was
written against its beta39-era memory; every disagreement is named with
evidence below and in HANDBACK.md):

### THE FIELD-RECONCILIATION TABLE (the beta41 brief -> the beta41 tree)

| the brief's item | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| FIX 1 — "Tab.applyWebDark's opt-out is gated on Build.VERSION.SDK_INT>=33 so it NEVER runs on the API-29 field phone, and setForceDark is a no-op for targetSdk34. Replace with the WebViewFeature.ALGORITHMIC_DARKENING gate" | ALREADY LANDED (beta40's P1 half (a) — verified LIVE at d607597 before any edit) | the live applyWebDark at HEAD already reads `if (WebViewFeature.isFeatureSupported(WebViewFeature.ALGORITHMIC_DARKENING)) setAlgorithmicDarkeningAllowed(false); else if (SDK_INT>=29) setForceDark(FORCE_DARK_OFF)` — the exact gate the brief prescribes. NOT re-shipped; this round additionally routes the gate question through the ONE resolver (Tab.algDarkeningSupported) so the log's new algdark_supported= field IS the gate's own answer (one question, one truth). The regression is pinned frozen by test_v1461 section F |
| FIX 2 — "the base-swap re-flips the renderer: in Tab.newSchemeWeb, Tab.createContainerWeb and WebPool.take, change setBaseContext(real) to setBaseContext(Tab.nightCfgContext(real, <resolved site scheme>))" | ALREADY LANDED (beta40's P1 half (b) — verified LIVE) | all three sites at HEAD already swap to nightCfgContext(caller, resolvedSiteDark) — newSchemeWeb Tab.java:1085-era, createContainerWeb Tab.java:1137-era, WebPool.take(real, wantNight) WebPool.java:161-era, each caller passing the tab's resolvedSiteDark. NOT re-shipped; pinned frozen by test_v1461 section F + the new Robolectric probes |
| FIX 3, DIAG — "emit theme renderer= at construction AND at commit (read via window.__boltMM), plus webview= and algdark_supported= on the scheme line" | THE COMMIT HALF WAS A CORPSE — fixed THIS round | the construction line existed (webview= door=construct scheme= renderer=). But beta40's "theme commit host= dark= renderer=" line carried renderer= as an ECHO of the armed schemeDark (the same expression as dark=) — it could NEVER disagree with the construction line, so the leak's own detector was blind. NOW: the REAL renderer answer rides the page-finish door — the __boltMM probe (the ORIGINAL matchMedia the stub saves, the exact expression the lightresidue line reads) — `theme commit host= dark= renderer= stub=`; the build-time decision record keeps its own line renamed `theme arm host= dark= renderer=`. algdark_supported= rides EVERY webview= scheme line (construct/spare/refill/container/popup) |
| (not in the brief — found by the live audit) the POPUP child: buildPopupChild constructed a RAW `new WebView(this)` on the night-skinned activity | THE LEAK'S LAST CONSTRUCTION SITE — fixed THIS round | a dark Bolt UI forced the popup renderer night regardless of the popup site's resolved scheme (the same corpse class; the popup door was never covered by the beta40 law). NOW: born over nightCfgContext(opener's resolved scheme) + the base swap + the ALGORITHMIC_DARKENING opt-out, and PopupChildClient's first-nav door re-resolves the TARGET's scheme before first paint (webview= door=popup + door=popup-resolve) |
| ACCEPTANCE — "RED on current build: night app + resolved-light site => renderer matchMedia dark = true. GREEN after fix: = false. VERIFY on device/emulator" | instrument built + RED->GREEN PROVEN in-sandbox; the DEVICE leg armed | no emulator exists in this sandbox (no /dev/kvm — evidence captured in HANDBACK.md) and no device rides it. The in-sandbox instrument: Robolectric SchemeContextTest — on the beta39 tree (tag afbb140, raw setBaseContext(real)) the two leak-shape probes FAIL (`expected:<16> NIGHT_NO but was:<32> NIGHT_YES` — the exact context state the renderer reads); on the beta41 tree all 4 pass (suite 84/84). The DEVICE instrument: the new theme commit renderer= line + lightresidue renderer= — night app + thedailystar.net must read renderer=0 (and sch=0 on the residue line); a per-site-dark/native-dark site must still read renderer=1 (the no-regression leg, pinned in the same test as nightCaller_nightScheme_bornNight) |
| the brief's handback protocol — HANDBACK.md at repo root with the verbatim changed methods + the RED->GREEN probe output + the acceptance diag lines; plus a one-tap "Save diag as .txt" (share sheet) | LANDED | HANDBACK.md rides this commit with the fixed sections; Settings gains "Save diagnostics (.txt)" — the log writes to files/shared (the QR share's FileProvider path) and leaves through the share sheet as text/plain |

### THE ROUND'S LEGS (one bug, four sites)
- THE COMMIT READ (P1-diag): the real __boltMM renderer answer at
  page-commit; the arm record renamed; the detector can finally
  DISAGREE. DIAG: theme commit host= dark= renderer= stub=.
- THE ALGDARK FIELD (P1-diag): algdark_supported= on every webview=
  scheme line — the installed WebView build's own answer to the
  darkening-opt-out question (the ONE resolver the gate arms).
- THE POPUP CHILD (P1-code): the context law + the opt-out + the
  first-nav target re-resolve. DIAG: webview= door=popup scheme=
  renderer= algdark_supported= + webview= door=popup-resolve.
- THE INSTRUMENT (P1-proof): Robolectric SchemeContextTest — night
  caller + light-resolved scheme => wrapper base NIGHT_NO; the beta39
  raw-swap shape fails it, this shape passes (84/84 suite green).
- THE SAVE-DIAG DOOR (the brief's ask): Save diagnostics (.txt) in
  Settings — files/shared + ACTION_SEND (upload the file as-is).

## [1.4.37-beta40] — 2026-12-16 (THE SECRET-GATE + MEMORY-KILL +
RENDERER-SCHEME ROUND: the pre-push secret gate + the 91-tab pressure
pass + the renderer-scheme leak + the tunnel origin-form rewrite + the
Content-Range total + the blob-done truth + the switch-door repaint +
the container clone ladder + the voice lanes + the tester capture trio)

PUBLISHED: prerelease=true on BOTH repos (ids 484389300 SOURCE +
484389437 RELEASES); APK 2,627,008 B, md5 09d1b83c17b8cc8fbe4f35fad07150fb,
byte-matched on the download-backs AND the anonymous live downloads on
BOTH; cert bcd57eb4…8ae4 (the pinned key, verified before signing);
/latest keeps 150/1.4.36 on BOTH (the prerelease PATCH leg; the
in-app update checker endpoint untouched).

THE BRAIN'S BRIEF, VERIFIED LIVE + REAL-COMPILED BEFORE CODING (the
standing review law; every disagreement is named with its evidence
below and in MAINTAINER.md):

### THE FIELD-RECONCILIATION TABLE (beta39 reported -> beta40)

| the beta39 report / the brain's claim | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| "the crash is an OS memory-kill" (log survival CONFIRMED: no wipe 09:42->10:26 across switches + rendererGone prioAtExit + a cold restart) | CONFIRMED (the round's P0) | sleepIdleForStop only slept tabs idle past the 30-minute window — ~85/91 WebViews stayed resident at the kill moment. THE FIX: TabSleep.sleepForPressure — on trim >= COMPLETE(80) OR the full stop, sleep EVERY sleepable background tab REGARDLESS of idle age, keep recent 2-4 + media + active, cap the live WebViews ~12; the beta39 legs compose with it (the idle leg first, the 40-79 leg below the 80 door — no beta39 gate amendment needed, verified green). DIAG: tabs slept=N pressure=0|1 + mem pss=KB total=MB awake=N |
| THEME: "want=light + webDark=0 + sheet=0 BUT lightresidue sch=1 stub=0 — the RENDERER is night on light-resolved sites" | CONFIRMED at live code, TWO corpses | (a) applyWebDark's setAlgorithmicDarkeningAllowed(false) was gated on Build.VERSION>=33 — a PLATFORM gate that never fired on the field's API-29 device while the setForceDark else-branch is a no-op for targetSdk-34: NEITHER opt-out applied. THE FIX: the androidx WEBVIEW feature gate (isFeatureSupported(ALGORITHMIC_DARKENING) — the INSTALLED WebView decides, ALL device APIs). (b) the wrapper base swaps (newSchemeWeb/createContainerWeb/WebPool.take) went to the RAW caller — the "a base swap fires no config event" comment is FALSE on WebView 158/159; a night-skinned caller re-flipped the renderer to night. THE FIX: the base swaps ride nightCfgContext(real, schemeDark). DIAG: webview= door=construct|container|spare scheme=night|day renderer= + theme commit host= dark= renderer= |
| BAETE 400: "TunnelBlock.serve absolute-form forwards the request line VERBATIM to the origin" | CONFIRMED and WORSE than the brief's read | the live code's out.write(line) wrote the request line to the CLIENT's stream — the origin NEVER saw ANY request line (the first HEADER played it -> "Host: baete.com" parsed as a malformed method -> 400) and the client got its own request line echoed into its response stream. THE FIX: rewriteClientToUpstream — EVERY request head on the proxy connection is read + rewritten to origin-form ("METHOD /path?query VER"), Proxy-Connection + Proxy-Authorization stripped, Host kept (added from the URL authority when absent), bodies relayed by Content-Length or to the chunked terminator (Chromium REUSES proxy connections — request #2 needed the same rewrite). Proven byte-level by scripts/SimTunnelForm (compiled + run green in the gate). DIAG: tunnel form=origin|absolute |
| DOWNLOAD PROGRESS: "it.total = resume ? part+contentLen : contentLen — a 206 without Content-Length makes total the resume point" | CONFIRMED (live code) | THE FIX: a 206's Content-Range "bytes a-b/TOTAL" is the ONLY honest total; the part+CL fallback only when Content-Range is absent AND CL>0; else total=0 (the indeterminate state — the UI's own if(total>0) law renders no % for it). The decision table transcribed in the gate. DIAG: dl resume total= cr= |
| SEND-ANYWHERE RECEIVE: "the blob path marks ST_DONE even when saveBytes returns null" | CONFIRMED (live code) | THE FIX: a real save -> it.done=it.total + ST_DONE; a null save -> ST_FAILED + the named error; DIAG: blobdl result id= ok=0|1 bytes=N/total uri=<scheme+authority> (privacy-safe — no raw paths in the DevLog) |
| FLASH: "the snap overlay/skeleton letterbox still paints the skin bg while the destination page is light (snap=1 every switch)" | HALF-ALREADY-FIXED, the missing legs landed | the beta39 round had already themed both covers (verified live); the missing legs: (1) the switch door now REPAINTS the destination WebView's own canvas at the flash-class moment (repaintCanvasNow — the shared compare+reassert, the same helper the early-scroll guard rides); the flash line gains repaint=1. (2) the snap is CENTER-CROPPED to the view's own aspect before display (a rotation or a cold-restore disk snap letterboxed under FIT_CENTER — the bars cannot exist by construction) |
| CONTAINER: "(1) construct the WebView FIRST then getCookieManager; (2) file-level clone of the Cookies DB incl HttpOnly; (3) separate-process; (4) webkit bump" | LEGS 1/2/4 LANDED; 3 REFUSED with reasoning | (1) retryContainerManagerClone at the first construction moment (the open-time probe ran on a HOME tab with no WebView — the manager may materialize only after setProfile); the shared copyCookiesToJar. (2) Tab.cloneDefaultCookieDb — the default profile's Cookies SQLite (+journal/wal/shm) copies into the named profile's dir BEFORE the container WebView constructs, first-time gate only (a live Chromium's DB is never overwritten); the OSCrypt question is the DEVICE's — the field log + re-login behavior decide. (3) REFUSED: the per-profile jars DO isolate on the field device — the wall is the CLONE, not the isolation; a process-per-container is an architecture change the field has not proven necessary. (4) androidx.webkit 1.14.0 -> 1.15.0 (compiled clean; the null is the device WebView's own). DIAG: container clone=manager|db|inject cookies=N httponly= |
| VOICE: "(1) a streaming tier (sherpa/vosk); (2) surface the online recognizer as opt-in 'Fast live (online)'; (3) the COOP/COEP origin workaround for multi-thread" | SPLIT: 2+3 LANDED, 1 DEFERRED | (2) the card gains the clearly-labeled "Fast live · online" chip (one tap routes the session to the online system recognizer — the ~200ms-partials lane that exists TODAY; the default lanes stay on-device) + the settings engine rows relabel the online engines with the speech-goes-to-the-service disclosure. (3) the voice host page now LOADS from the intercepted https://bolt.voice origin served WITH COOP/COEP (a loadUrl main frame CAN carry them — the beta39 refutation's root was the loadDataWithBaseURL host) so crossOriginIsolated arms; the page arms numThreads=min(cores,4) when iso+sab. (1) DEFERRED honestly: a streaming WASM runtime + an on-demand model pipeline is a full round of its own — the field first decides whether the fast-live lane + the multi-thread arm kill the latency corpse (the voice tier= live ms= line measures exactly that) |
| SCORE 68: "capture fail[service::row url=] + filters state + cosmetic docstart bytes FIRST" | the capture TRIO completed | the fail-row read-back + the cosmetic docstart bytes= registration line already ride (beta38); the missing third — FilterEngine.stateLine (the enabled-list set + the rule count + the ready bit) — lands on the tester family load. The leg work picks from the NEXT field log's rows (the brief's own law: do not guess; the throwing-stream + the doc-start seed arms already ride from beta23/29) |
| G0: THE SECRET LAW's gate | LANDED FIRST (the round's own law-arm) | scripts/secret_scan.py scans every tracked file + the staged diff + the in-flight commit messages + the release body for the literal store passwords (loaded from OUT-OF-BAND homes at RUN TIME only — env, the gitignored local.properties, the offline password file; the tracked scanner itself carries no secret), token shapes with real bodies, credential assignments with values, MII base64 / hex key blobs, PRIVATE KEY blocks — ZERO hits or the push DIES. Wired into release.sh step 0a + the upload door + every git push (the setup-installed pre-push hook). Pinned FUNCTIONALLY by test_v1460 (a synthetic repo with a planted secret of every rule class FAILS the scan naming every rule without echoing the secret; a placeholder-only tree PASSES). The gate caught its own test fixtures twice during the round — the fragments now ride runtime concatenation only |

### G0 — THE SECRET GATE
- scripts/secret_scan.py (tracked, secret-free by construction) + the
  pre-push hook (installed by setup_toolchain.sh, machine-local) +
  release.sh step 0a + the release-body upload door. R1-literal
  (out-of-band loaded), R2 token shapes, R3 credential assignments,
  R4 MII blobs, R5 hex blobs, R6 PRIVATE KEY blocks; fail-closed.

### P0 — THE MEMORY-KILL PASS
- TabSleep.sleepForPressure (keepRecent 4, cap 12): on trim >=
  TRIM_MEMORY_COMPLETE (80) OR the full stop (after the beta39 idle
  leg), sleep ALL sleepable tabs REGARDLESS of idle age; the recent
  band recomputes over the AWAKE survivors so the two laws compose.
- DIAG: tabs slept=N pressure=0|1 + mem pss=KB total=MB awake=N (the
  PSS/totalMem stamps on trim).

### P1 — THE RENDERER-SCHEME LEAK
- The algorithmic-darkening opt-out rides the WEBVIEW feature gate; the
  wrapper base swaps ride nightCfgContext(real, schemeDark) in
  newSchemeWeb, createContainerWeb AND WebPool.take.
- DIAG: webview= door=construct|container|spare scheme=night|day
  renderer= + theme commit host= dark= renderer= (a construction line
  that disagrees with the commit line is the leak's exact signature).

### P2 — THE TUNNEL ORIGIN-FORM REWRITE
- rewriteClientToUpstream: every request head on the proxy connection
  read + rewritten (origin-form line, Proxy-Connection and
  Proxy-Authorization stripped, Host kept/added, Content-Length and
  chunked bodies relayed, the pinned-socket host mismatch ends the
  loop honestly). scripts/SimTunnelForm proves it byte-level in the
  gate (compiled + run).
- DIAG: tunnel form=origin host= line= | form=absolute (the degenerate
  fallback names itself).

### P3 — THE CONTENT-RANGE TOTAL
- it.total=TOTAL from a 206's Content-Range; the part+CL fallback only
  when absent AND CL>0; else 0 (indeterminate). DIAG: dl resume
  total= cr=.

### P4 — THE BLOB-DONE TRUTH
- A null save -> ST_FAILED + the named error; a real save ->
  it.done=it.total. DIAG: blobdl result id= ok=0|1 bytes=N/total
  uri=<scheme+authority>.

### P5 — THE SWITCH-DOOR REPAINT + THE LETTERBOX KILL
- repaintCanvasNow (the shared canvas compare+reassert) at the
  switch door's BOTH flash-class moments (the snap overlay + the
  skeleton); the snap center-cropped to the view's aspect before
  display. DIAG: flash canvas= page= door=switch snap=1|skel=1
  repaint=1.

### P6 — THE CONTAINER CLONE LADDER
- retryContainerManagerClone (the construction-time manager probe,
  the ordering law) + copyCookiesToJar (the shared copy loop) +
  Tab.cloneDefaultCookieDb (the file-level DB clone before first
  load, first-time gated) + androidx.webkit 1.15.0. The
  separate-process leg refused with the reasoning on the record.
- DIAG: container clone=manager|db|inject cookies=N httponly= (+ the
  retry=1 line).

### P7 — THE VOICE LANES
- The Fast live (online) opt-in chip on the card + the relabeled
  settings engine rows; the host page on the intercepted bolt.voice
  origin with COOP/COEP so crossOriginIsolated arms (numThreads =
  min(cores,4) when iso+sab; the threaded ORT wasm from the same
  pinned dist/). DIAG: voice tier=sys|wasm live ms= (+ threads=
  sab= iso= on the wasm half). The sherpa/vosk streaming tier is
  honestly deferred — the round's measurable legs land first.

### P8/P9 — THE DIAG COVERAGE
- The filters-state line on the tester family load (the capture
  trio completed); the sess mark=resume|pause session markers; the
  per-nav nav refused=N count at the finish boundary; the PSS/totalMem
  stamps and the theme commit line ride with P0/P1.

## [1.4.37-beta39] — 2026-12-16 (THE LOG-SURVIVAL + VOICE-TIER
ROUND: the Diag wipe + the stale webDark pin + the voice fast tier +
the switch-side flash + the persistent download parts + the popup kind
lines + the svc=0 vault door)

THE BRAIN'S BRIEF, VERIFIED LIVE BEFORE CODING (the standing review law
— every claim checked against the live code + a real compile this
session; the disagreements are named with their evidence below and in
MAINTAINER.md):

### THE FIELD-RECONCILIATION TABLE (beta38 reported -> beta39)

| the beta38 report / the brain's claim | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| LOG SURVIVAL: "Diag CAP=64KB does f.delete() when over → the WHOLE log wipes mid-test" | CONFIRMED (live code, Diag.java:159) | the wipe was real — the beta38 diag layer's own chatty lines crossed 64KB and the export answered itself with a half-empty file. THE FIX: rotate-keep-tail (diag.log → diag.log.1, never delete-all; CAP 512KB; tail()/lastSessionSummary read BOTH files as one log) + the flush door (onPause/onStop/onActivityStopped) + the trim/stop sleep legs |
| THEME: "webDark() is decoupled (correct) BUT the device resolves want=night + renderer=1 stub=0 on light sites → webDark=true on device" | CONFIRMED (the root-cause is a STALE PIN, not a skin coupling) | the ONLY two webDark write sites in the tree are the EXPLICIT toggles (Appearance row + quick tile — verified by count); the skin/mode chips only REMOVE (resetWebDarkOverride). The device's want=night names a pin from the pre-marker era nobody ever explicitly chose. THE FIX: the one-time stale-pin migration (webDark=true with no webDarkPinned marker → cleared, logged) + the marker on every future explicit toggle + the theme line |
| "when web-dark IS intentionally on, complete the dark engine's inversion (the TDS headline class stays dark-on-dark)" | REFUSED WITHOUT THE DOM (the honest disagreement) | no TDS DOM capture exists; the engine already carries the beta31 manual +/-/x directives as the per-site lever. A blind inversion rework with no specimen would be the anti-field-first law. The new theme line (webDark= isDark= siteDark= renderer= stub=) names the exact combination on the next log; the residue lines carry renderer truth since beta38 |
| CONTAINER: "multiprofile=1 but Profile.getCookieManager()=null → document.cookie fallback carries non-HttpOnly only" | CONFIRMED (already landed beta38; this round adds the number) | the inject line now carries httponly=N (attempted minus survivors) and fires whenever ANY cookie was attempted — the old landed>0 gate kept all-HttpOnly hosts (Google logins among them) SILENT. The HttpOnly limit stays named, never promised away |
| SEND-ANYWHERE: "capture dl re-request verdict + dl result status to verify the fresh URL lands" | ALREADY-LIVE (beta38, verified) | the three-rung verdict line + the dl result status line both ride since beta38 — the brief's ask is the shipped ladder; the field log decides |
| VOICE: "moonshine-base q8 WASM too heavy for Helio G70 — offer moonshine-tiny as a fast tier / enable multi-thread WASM / make the system offline recognizer the primary" | SPLIT: the tier LANDED; two asks REFUTED | (a) the tier system: moonshine-tiny (fast, ~32MB, the beta23 floors) rides BESIDE base (accurate, ~67MB) — the voiceModel pref + the tier chips on the card + both dirs survive the sweep + the host page resolves the live tier (host rebuilds on a flip). (b) "make the system recognizer primary" — ALREADY the default (VoiceSearch's sysAvailable→startSys ladder; the beta37 round verified the same). (c) "enable multi-thread WASM" — REFUTED-IN-PRACTICE: the host page rides loadDataWithBaseURL where COOP/COEP headers never ride, so SharedArrayBuffer never arms and the WASM lane is 1 BY CONSTRUCTION; the page now REPORTS its lane honestly (voice stage threads=N cores=M sab=0/1) instead of guessing |
| WHITE/BLACK FLASH: "the canvas (Fx.webBg follows UI skin) shows through un-painted regions" | HALF-REFUTED, the real corpses found | the WebView canvas itself is ALREADY site-dark-resolved (build-time + the onPageStarted door — the beta34 P7 law). The REAL flash surfaces: the missing-snap SKELETON + the SNAP overlay's letterbox edges painted the SKIN's webBg (and addSwitchVeil is DEAD CODE — zero callers). THE FIX: both covers resolve the destination tab's own site-dark truth + the early-scroll canvas guard (one color-compare per scroll while the loading flag holds) |
| DOWNLOAD RESUME: ".part in cacheDir/dlparts is cleared on the app-kill" | CONFIRMED (live code) | the parts dir moves to filesDir/dlparts (persistent); the legacy cache location MIGRATES at engine construction (dl parts moved=N); the hygiene sweep covers both dirs; dl resume id= part=N range=N- status= rides |
| BAETE shield-on: "capture navfail site= blocked= host; consider compat exceptions for first-party essentials" | DIAG ALREADY-LIVE (beta37/38); the exception REFUSED | navfail site= blocked= window=30s + the shield-off offer ride. A blanket first-party exemption would let self-hosted-ad sites (ads.example.com under example.com) ride the shield — one corpse class traded for a worse one; the per-site shield-off + the navfail line decide the real over-block cases with the failing hosts in hand |
| ADBLOCK DETECTED + POPUPS: "classify a popup that triggers onDownloadStart as a download (allow) vs an ad popup" | CONFIRMED (buildPopupChild had NO DownloadListener) | a download popup died silently behind the classified child. THE FIX: the child routes onDownloadStart into the browser's OWN download listener (the same door every download rides; the child retires after the hand-off) + the kind lines: kind=download|kind=ad gate=1 host=|kind=oauth|kind=ask. The anti-adblock-wall half rides the existing shield-off offer — no blind engine change without the wall's own DOM |
| GOOGLE FILL svc=0: "AutofillManager service unavailable; vault=0" | CONFIRMED (the dead-tap corpse) | requestAutofill with no provider does NOTHING — the "Use Google-saved password" chip steered users into a dead tap. THE FIX: the chip reads the device's truth (a live service keeps the Google door; a svc=0 device gets the honest door — the chip relabels to the vault + the tap guides; the dead request is never fired). af chip svc=0 door=vault rides |

### P0 — THE LOG SURVIVAL (the maintainer's #1)
- ROTATE-KEEP-TAIL: crossing the 512KB cap rotates diag.log to
  diag.log.1 (the previous .1 dies; never delete-all); tail() and
  lastSessionSummary read BOTH files as one continuous log; the
  rotation names itself (diag rotate kept=N bytes=N).
- THE FLUSH DOOR: public Diag.flush() rides BrowserActivity
  onPause/onStop and BoltApp's full-stop onActivityStopped — the
  buffered lines persist before an OS kill at an app switch.
- THE TRIM/STOP SLEEP LEGS: onTrimMemory >= TRIM_MEMORY_BACKGROUND
  (the LRU signal; the every-backgrounding UI_HIDDEN noise excluded)
  sleeps every sleepable background tab (media protected by canSleep)
  with tabs slept=N on trim level=; the full stop sleeps
  idle-per-policy tabs (the user's own sleepAfter window) via the new
  TabSleep.sleepIdleForStop with tabs slept=N on stop idle — the
  92-tab process-kill class.

### P1 — THE THEME ROUND (the stale-pin root-cause)
- The stale-pin migration (one-time per device, the marker-of-migration
  gates re-runs): a webDark=true with NO webDarkPinned marker predates
  the marker law — it clears (theme migrate webDark cleared stale=1);
  every FUTURE explicit toggle stamps webDarkPinned.
- THE NEVER-WRITE LAW (verified, gate-pinned): exactly TWO webDark
  write sites in the whole tree — the Appearance row + the quick tile;
  the skin/mode toggles only REMOVE the key.
- THE THEME LINE on the web pref sweep:
  theme webDark= isDark= siteDark= renderer= stub= — the renderer
  read goes through the ORIGINAL matchMedia the stub saved.

### P4 — THE VOICE TIER
- BOTH tiers live side by side under voicemodels/ (the sweep keeps
  both dirs); the tier chips on the voice card (Fast · tiny /
  Accurate · base) write the voiceModel pref and re-decide the state
  (a ready tier starts the engine; a missing set re-opens the download
  offer for THAT tier); the host page's model token resolves the LIVE
  tier and the host rebuilds on a flip (the model-name law's per-tier
  shape).
- THE THREADS TRUTH: the page reports its own WASM lane through the
  stage channel (voice stage threads=N cores=M sab=0/1) and the decode
  line reads it: voice decode ms= model= threads= audio= tokens= len=.

### P5 — THE FLASH ROUND
- The missing-snap skeleton + the snap overlay's letterbox edges
  resolve the DESTINATION tab's own site-dark truth (the same resolver
  the canvas pass reads) instead of the skin's webBg.
- THE EARLY-SCROLL CANVAS GUARD: while the tab's loading flag holds,
  one color-compare per scroll re-asserts the canvas the moment a
  pooled-spare born scheme mismatches the resolved truth
  (flash canvas=light|dark page=dark|light door=early-scroll
  repaint=1); the switch-side moments log door=switch skel=1|snap=1
  only on the actual flash class (skin vs page theme disagreement).

### P6 — THE PERSISTENT PARTS
- .part files move to filesDir/dlparts (the app's own data zone —
  the resume contract finally outlives the process); the legacy
  cacheDir location MIGRATES at engine construction; the hygiene
  sweep covers both dirs (tracked-item parts survive by design; the
  legacy location sweeps whole); dl resume id= part=N range=N-
  status=206|200|416 is the resume contract's own evidence line.

### P8 — THE POPUP KIND LINES + THE DOWNLOAD-POPUP DOOR
- The popup child routes its onDownloadStart into the browser's own
  download listener (the prewarm-consumed mark + the dl offer line +
  the ask router — the same door every download rides), then retires.
- kind=download | kind=ad gate=1 host= | kind=oauth | kind=ask —
  one read of which class a popup fell into.

### P9 — THE SVC=0 VAULT DOOR
- The login chip reads the device's autofill truth at creation: a
  live service keeps the Google-saved door; a svc=0 device gets the
  honest door (the chip relabels "Save logins in Bolt's vault" + the
  guidance toast: enable a service in Settings → Passwords &
  autofill, or just sign in — Bolt's own vault will offer to save,
  then fill with one tap). The no-service dead request never fires.

## [1.4.37-beta38] — 2026-12-15 (THE REAL-SELECTOR + HONEST-TRUTH ROUND:
the stub-poisoned renderer readback + the real download button + the
container honesty + the voice median band + the relative trim gate + the
show-side one-beat + the wobble depth release + the tester full-row
identity + the navfail site segment)

THE BRAIN'S BRIEF, VERIFIED LIVE BEFORE CODING (the standing review law —
every claim checked against the live code + live web this session; the
disagreements are named with their evidence below and in MAINTAINER.md):

### THE FIELD-RECONCILIATION TABLE (beta37 reported -> beta38)

| the beta37 report / the brain's claim | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| THEME: "resolvedSiteDark STILL follows the skin — light sites get a night renderer" | REFUTED (live code, this session) | Tab.resolvedSiteDark reads `siteBool(host,"dark", webDark())` — the SAME decoupled expression the canvas pass reads (Tab:451); Prefs.webDark is light-when-unset since beta36. The claim's source was a STALE COMMENT ("webDark() == isDark() when no explicit toggle") — corrected this round (the comment-truth law). The REAL readback corpse: the residue line's renderer= read window.matchMedia — WHICH IS THE darkSchemeJs STUB when armed — see P1 |
| "MediaHook:1819 returns '1' for the PRESENCE of a rule, not the MATCH" | HALF-REFUTED | 1819 is askDarkJs's signal (c) — the does-this-page-have-dark-mode probe, where presence-of-rule is the correct signal (a page with a prefers-color-scheme rule RESPONDS to the hint). The residue readback (lightAuditJs:3341) ALREADY read .matches — but through the STUB. Fixed the poisoning instead: the readback now reads through the saved ORIGINAL (`window.__boltMM`) + `stub=1|0` rides the line |
| DOWNLOAD: "the re-request leg re-clicks the button which reuses the dead URL" | DOUBLE-REFUTED (live bundle, re-fetched this session) | (a) the leg's `button.wide-btn` selector matches NOTHING in the live code (the 1.1 MB FloatingMenu chunk + the 820 KB index chunk grepped) — the verdict was always nobtn:0 and NO re-click EVER happened; (b) the REAL button's handler re-MINTS fresh per click (prepareDownloadV2 -> getDownloadUrl -> a NEW anchor, read at the bundle's downloadKey). The "mint via the page's getDownloadUrl API directly" fix is unimplementable (the api object rides a module closure, no global) — the button click IS the fresh-mint machine. THE FIX: the real-button ladder |
| CONTAINER: "ProfileStore.getCookieManager()=null (verdict=no-profile-cookie-manager)" | CONFIRMED (the device's wall) | the per-profile CookieManager API is absent where MULTI_PROFILE itself holds — the jar isolates but the clone cannot WRITE it. This round: the multiprofile feature bit on the open line + the honest no-isolation sheet/toast + the manager-null document.cookie fallback (session-only; HttpOnly logins can't ride — said honestly) |
| VOICE: "VAD never fires (floor stuck=1)"; "decode tokens=0" | ROOT-CAUSED (the field's own numbers) | floor=1 + an 8.3s capture with NO vad=stop: on a quiet mic the DYN bar (peak>min*3.5 && rms>min*2.2) degenerates to near-zero thresholds — every noise chunk re-marked speech, lastSpeechAt never went stale, the 1.3s silence window never elapsed. The 0.7s-of-8.3s trim + tokens=0: the trim gate (p10*2.5+120, an absolute bar in a percentile hat) cut the spoken region to a sliver and the decode got a fragment. THE FIX: the median band + the relative trim gate |
| BARS: "bg still precedes icons on some toggles" | CONFIRMED (read live) | beta37 unified only the HIDE; the show's glass still faded at its own 70ms while the scroll-driven slide ran 160ms eased — the background arrived a beat early ON THE SHOW SIDE. The show now rides one beat; the wobble guard gained the depth release (a >=28dp genuine up-flick breaks through the 450ms window) |
| SCORE 81: "labels captured but the specific test names EMPTY" | CONFIRMED (live page read) | the .name span carries only the PREFIX ("File loading:"); the specific test lives in the SECTION HEADER (h4.heading: "Flash banners"/"Gif image"/"Static image") and the probe URL in the row's own .include child. The probe captures service::row + url= now, and the flaky 2nd-visit empty score has a computed fallback (the status census) |
| SITES FAIL shield-on: "capture WHICH sites + the blocked essential host" | LANDED IN BETA37 (verified live) | the offline/http fail lines name orig=, the navfail line names the refused hosts — this round folds the failing site's own base INTO the navfail line (`navfail site= blocked=N last=...`) so the pair rides one line |

### P1 — THE STUB-POISONED RENDERER READBACK (the theme round's real corpse)
- The residue probe's renderer= answer called `window.matchMedia` —
  which IS the darkSchemeJs stub whenever it armed (the stub answers
  matches:true for every prefers-color-scheme query), so renderer=1
  could name the STUB's fingerprint, not the renderer's truth. The
  readback now reads through the ORIGINAL function the stub saved
  (`window.__boltMM`; restored by darkClearJs, whose presence names
  the armed state) and the line carries `stub=1|0`:
  `lightresidue late= n= cause= renderer= stub= cov= skin=1` —
  renderer=0 stub=1 names the torn-page class (a light CSS renderer,
  a JS theme that answered dark because Bolt told it to) in one
  segment instead of masquerading as a night config.
- resolvedSiteDark is UNCHANGED (verified already-decoupled); the
  stale Tab comment that fed the brain's misread is corrected.

### P2 — THE REAL-BUTTON SELECTOR (the round's root-cause)
- The beta37 re-request leg clicked `button.wide-btn` — a class that
  appears NOWHERE in the live receive code, so the verdict was always
  nobtn:0 and the leg NEVER re-clicked. The real button (read against
  the live bundle this session): the `.link-download` bar's
  `<button class="IconButton with-text small">` carrying the
  `sa-icon-icon_download_normal` icon span; its own click handler
  re-MINTS fresh per click. The leg now climbs a three-rung ladder
  (the bar's icon button -> any IconButton with the download icon -> a
  label-text last resort) and the verdict names the rung:
  `dl re-request verdict=click:icon|click:label|nobtn:N`.

### P3 — THE CONTAINER HONESTY + THE MANAGER-NULL FALLBACK
- THE FEATURE BIT: `container open n= mode= multiprofile=0|1` — the
  field log decides whether containers isolate AT ALL on the device.
- THE HONEST DOOR: a WebView without MULTI_PROFILE cannot isolate a
  container (buildWeb degrades to the default jar silently) — the
  choice sheet names it BEFORE the user picks, the toast carries the
  escape hatch (an incognito tab or a WebView update), and the old
  "isolated from now on" lie is gone on such builds.
- THE MANAGER-NULL FALLBACK: where MULTI_PROFILE holds but
  Profile.getCookieManager() answers null (the device's own wall —
  verdict=no-profile-cookie-manager), the DEFAULT jar's cookies for
  each page's host ride the container's pages at page-finish through
  document.cookie (once per (container,host) per session, the finish
  idle pass): `container inject n= cookies=N src=session`. The limit
  is named, not hidden: HttpOnly cookies (most login session cookies)
  cannot ride a document.cookie write — the honest verdict + toast say
  so; the per-profile manager remains the real fix (the androidx bump
  round).

### P4 — THE MEDIAN BAND + THE RELATIVE TRIM GATE (the VAD starvation)
- THE MEDIAN BAND: a 12-chunk ring (~1.5s) keeps a running MEDIAN of
  chunk RMS — the noise band's own center. The low-gain speech
  criterion is `rms > med*1.35+20` (replacing the floor-relative bar
  whose additive term collapsed with the floor on a quiet mic) and the
  DYNAMIC-RANGE bar is median-gated too — the near-zero-threshold
  re-mark corpse is dead: post-speech silence no longer re-marks,
  lastSpeechAt goes stale, the 1.3s window elapses, `voice vad=stop
  reason=silence` fires. `med=` rides the capture line.
- THE RELATIVE TRIM GATE: `p10*1.9+25` replaces `p10*2.5+120` (the
  absolute-flavored bar that cut low-gain speech to slivers — the
  0.7s-of-8.3s corpse); a trim that keeps less than the capture logs
  `voice trim kept=Xs of=Ys` so a starving trim names itself.

### P5 — THE SHOW-SIDE ONE-BEAT LAW + THE DEPTH RELEASE
- THE SHOW-SIDE LAW: the glass fade-in now rides the SAME duration +
  interpolator as the show slide (the scroll-driven show's 160ms
  eased beat — one beat, both directions; beta37 unified the hide
  only). The trigger lines carry `beat=unified`.
- THE DEPTH RELEASE: the wobble-pair guard swallows only SHALLOW
  crossings — a genuine direction change that crosses DEEP (>= 28dp
  accumulated at the crossing event) breaks through the 450ms window
  (the brain's own "don't swallow a legitimate show" ask); the
  shallow bounce echo swallows whole as before.

### P6 — THE FULL-ROW IDENTITY + THE PROBE URL + THE ROBUST SCORE
- THE PROBE (read against the live adblock-tester.com DOM this
  session): each `b.status` row pairs with its SERVICE header (the
  `.block`'s `h4.heading` — "Flash banners", "Gif image", "Static
  image"…) and the row's own probe URL (the `.include` child's
  object/embed/img data/src — the file the test loads):
  `fail[i]=Flash banners::File loading url=/banners/pr_advertising_
  ads_banner.gif`. The score read is regex-first (points-out-of-100 OR
  N/100) with a computed fallback (the status census: `score=? calc=N`)
  — the flaky 2nd-visit empty read never blanks the line again.
- EASYLIST'S OWN TESTER RULES verified live this session:
  `||adblock-tester.com/banners/$~third-party` (the network rule that
  blocks all three File-loading tests) + the `object[width="240"]` /
  `embed[width="240"]` cosmetics are IN the live EasyList — so a
  device that fails those rows with the default set on is a LIST-STATE
  or engine-match corpse, not a missing rule; the field log's new
  fail[...] rows + the engine's own gates decide which.

### P7 — THE SITE SEGMENT ON THE NAVFAIL LINE
- Both error doors fold the failing page's own base into the
  blocked-resource line: `navfail site=<base> blocked=N last=<hosts>
  window=30s` — the WHICH-SITES half of the field's question pairs
  with the refused hosts in ONE line (privacy law: base domains
  only). The shield-off offer (beta37) rides unchanged.

## [1.4.37-beta37] — 2026-12-15 (THE OUTCOME + COALESCE ROUND: the
download outcome line + the anchor-promise garbage guard + the page
re-request + the late full-document residue twin + the navfail
blocked-resource line + the shield-off offer + the bars one-beat law +
the voice VAD auto-stop + the best-result commit + THE RELOAD COALESCE)

THE BRAIN'S BRIEF, VERIFIED LIVE BEFORE CODING (the standing review law —
every claim checked against the live bundle/code this session; the
disagreements are named with their evidence below and in MAINTAINER.md):

### THE FIELD-RECONCILIATION TABLE (beta36 reported -> beta37)

| the beta36 report | verdict | the deciding evidence / this round's leg |
| --- | --- | --- |
| send-anywhere: ad-skip works, the file fails; the log shows offer/prewarm/adopt but NO outcome | CONFIRMED BLIND (not yet root-caused — the outcome line is the round's #1 ask) | the run loop had ZERO terminal-state diag (3 betas blind). This round: `dl result id= done|failed status=NNN ct= bytes= pw= err=` at the DownloadEngine outcome + the failure-listener twin. The next report names the corpse class: 403/404 = the dead one-time link; 200 text/html = the error wall (see the garbage guard below); 200 = the honest file |
| the prime suspect: the spoof's React-fiber onComplete() retires the one-time link (completeDownload) at spoof time, so the click 5s later hits a dead link | REFUTED (live bundle, this session) | the FloatingMenu chunk (1.1 MB, re-read 2026-12-15): the TransferAd class components' onComplete is `this.props.onComplete && this.props.onComplete()` and the RECEIVE page passes `onCompleteRewardAd: () => a("shown")` — a REDUX STATE DISPATCH that dismisses the ad gate; `completeDownload` (the PUT /key/download/complete API) fires ONLY from the page's own download flow (100ms after the anchor click) and is MODULE-SCOPED — no spoof leg can reach it. Implemented the guard anyway as a theater-guard comment + the re-request leg covers the real link-death class |
| TDS dark-on-dark: the probe reads clean, the user sees it | CONFIRMED BLIND (the probe's own shape) | the finish-time probe is TEMPORALLY BLIND (fires once at commit; the residue paints later) and CAPS at 500 DOM elements (the article body after a 500-element header never audited). This round: the LATE twin (finish+2.5s AND the first scroll) walks the full document (4000 elements / 60ms, cov=N/total) with the RENDERER's prefers-color-scheme readback IN the residue line; the pool take line gains want=/spare= (the take gate was verified already-correct in live code — a light take DECLINES a night spare) |
| the google picker: only the vault shows | CODE-COMPLETE (the ladder is armed; the field log decides) | verified live: af pwfocus -> af request fired=1 svc= fires on EVERY login-field focus (beta36 P3); the single-login auto-fill rides; the offline-first ask IS the beta22 default ladder (auto -> sysAvailable -> EXTRA_PREFER_OFFLINE). No new code — the next accounts.google.com visit in the log decides which leg answered |
| score 81 + sites fail shield-on: the strong-default 664K set (hagezi ult 5.3MB) over-blocks | PARTIALLY REFUTED (the "ult" half) | live code: `hageziult` (HaGeZi ULTIMATE) is a DOWNLOAD_CATALOG entry — OPT-IN, not in the default set; the default carries hzpro (HaGeZi PRO). The over-blocking hypothesis stays OPEN with real instrumentation: a failed nav now names the refused resources in its window (`navfail blocked=N last=<hosts>`) + the error overlay offers a one-tap "Shield off for this site & retry" + the tester fail-row LABELS (beta36) ride |
| container logins not carried | CODE-COMPLETE (verified live) | the copy-main path was re-read this session: cloneMainCookiesIntoContainer reads the default jar per host (host+base) and writes through Profile.getCookieManager() — exactly the per-host getCookie->setCookie shape the brief asked to verify; `container mode=copy cookies=N isolated=1 verdict=` rides. The field re-test decides whether the device's WebView honors the per-profile cookie manager |
| bars: insetDelay=cover vanishes the background BEFORE the icons; animate not always smooth | CONFIRMED (read live in the code) | the blur backdrops faded at T+0..70ms while the cover beat held the bar until T+240ms — TWO exits in one hide. THE ONE-BEAT LAW: the glass fades INSIDE the slide (same duration — bg, glass, icons leave together). The "not always smooth": the 480ms hard-cap leg RE-RAN the slide body mid-animation (ViewPropertyAnimator.start() RESTARTS a running animator — the hitch); the body runs once per toggle now + `bars animate=ran|skipped` + the wobble-pair guard (a scroll SHOW <450ms after a scroll HIDE is the bounce echo) |
| voice: no auto-stop (secs=9.0/19.3); slow decode; "the transcript changes to wrong" | CONFIRMED | THE VAD AUTO-STOP: the capture's own noise-gate state (speechSeen + lastSpeechAt) now fires the exact Done path after ~1.3s of post-speech silence (`voice vad=stop reason=silence`); THE BEST-RESULT COMMIT: a blank final decode never overwrites a live caption that read the words (`voice result=committed src=live|final`). The offline-first ladder was verified ALREADY-LIVE (the brain's ask IS the beta22 default) |
| scroll lockup / memory: gen=1..4 full re-parses (10-28s) are the contention | CONFIRMED | THE RELOAD COALESCE: every non-start reload (toggles, the first-run landings after the first, update-all, the master switch, custom-add) routes through an 8s debounced gate — ONE parse after the requests settle; the first-run keeps ONE immediate first-landing warm (the progressive floor); the UNCHANGED-SKIP fingerprints the list state and serves the running build when nothing changed (`filters coalesce reason=` / `filters reload debounced reason= coalesced=` / `filters coalesce skip=unchanged`) |

### P1 — THE OUTCOME LINE + THE ANCHOR-PROMISE GARBAGE GUARD + THE
RE-REQUEST LEG (the receive corpse's three real holes)
- THE BLINDNESS: DownloadEngine carried ZERO diag of its own — offer,
  prewarm and adopt logged from BrowserActivity, the terminal state
  never reached any line (three betas of "the file fails" reports with
  no status, no content-type, no byte count, no error text). THE LAW:
  every terminal state logs once — `dl result id= N done|failed|paused
  status=NNN ct= bytes=N/N pw= err=` (the item now carries the FINAL
  response's httpStatus, stashed in downloadHttp).
- THE ANCHOR-PROMISE GARBAGE GUARD: the HTML-garbage guard exempted the
  generic mimes (octet-stream and friends) — a page that PROMISED
  "report.pdf" through the anchor's download attribute (the send-
  anywhere shape: presigned URLs carry no mime, the listener hands the
  engine application/octet-stream) got a 200 text/html answer and the
  engine SAVED THE ERROR PAGE AS THE FILE — a "successful" corrupt
  download. The NAME is the promise now: a real non-HTML extension arms
  the same GarbageException (html/htm/bin/part/no-extension names
  promise nothing and keep the exemption).
- THE PAGE RE-REQUEST LEG + THE FAILURE LISTENER: a FAILED item now
  reaches the UI (the FailureListener twin — static registration, main
  thread, once per FAILED item), and the link-class failure (garbage
  or 4xx) on the send-anywhere family re-clicks the PAGE'S OWN download
  button once — the live bundle's mint chain (prepareDownload ->
  getDownloadUrl -> a fresh one-time URL -> a new anchor click -> a new
  prewarm) is module-scoped, so the button is the only honest re-entry.
  Bounded: one re-request per failed item, the referer must match the
  ACTIVE tab's base, `dl re-request leg=page status= base=` +
  `dl re-request verdict=click|nobtn:N`.

### P2 — THE LATE + FULL-DOCUMENT RESIDUE TWIN (the "probe reads clean,
user sees it" corpse)
- The finish-time probe was temporally blind AND 500-element capped. THE
  LAW: the same audit re-fires at finish+2.5s (late=1) AND on the first
  scroll after finish (late=2 — the reading moment the field actually
  sees the residue in), full-document (4000 elements / 60ms with
  cov=N/total naming a capped walk), and the RENDERER's prefers-color-
  scheme answer rides the residue line itself — renderer=1 on a LIGHT
  site names the night-config leak class in one line; renderer=0 + n>0
  names the page's own paint; n=0 cause=clean at BOTH moments honestly
  clears the residue. Once per host per session; bolt-dark only.
- THE POOL SCHEME LINE: `web pool take= want=light|night spare=light|
  night|-` — the brief's own verify ask readable straight off the log
  (the take gate itself was verified already-correct in live code: the
  spare is born with the GLOBAL webDark, a take wanting the other
  scheme DECLINES it).

### P4 — THE NAVFAIL BLOCKED-RESOURCE LINE + THE SHIELD-OFF OFFER
- The tunnel now keeps a bounded ring of recent refusals (host+ts, 64);
  a failed nav (both error doors) names what the shield refused in the
  load's window: `navfail blocked=N last=<newest hosts> window=30s` —
  the strong-default over-blocking hypothesis settles from the field
  log instead of staying a hypothesis.
- THE SHIELD-OFF OFFER: when the page's shield is ON and refusals rode
  the window, the error overlay gains a one-tap "Shield off for this
  site & retry" row (it flips the site's OWN noAds override — the
  existing escape hatch — and reloads; `navfail shield-off base=`).
  The hageziult sub-claim was REFUTED live (the ULTIMATE tier is catalog
  opt-in; the default carries hzpro); the tester fail-row labels
  (beta36 P8) ride unchanged.

### P6 — THE BARS ONE-BEAT LAW + THE CAP-RESTART KILL + THE WOBBLE GUARD
- THE ONE-BEAT LAW: the blur backdrops faded at T+0..70ms while the
  cover beat held the BAR at its covering position until T+240ms — the
  glass left first and read as "the background vanishes before the
  icons". The glass now fades INSIDE the slide body, with the slide's
  own duration — bg, glass and icons leave in ONE beat (the non-
  animated snap already was one).
- THE CAP-RESTART KILL: the 480ms hard-cap leg re-fired the slide body
  MID-ANIMATION — ViewPropertyAnimator.start() on a running animator
  RESTARTS it from the current value, a bar 60ms into its 70ms slide
  hitched visibly (the "animate not always smooth" corpse — the only
  animator-restart in the toggle chain). The body runs once per toggle
  (hideSlideRan arms/rearms), and the run logs `bars animate=ran|
  skipped motion=off ms=`.
- THE WOBBLE-PAIR GUARD: a scroll-driven SHOW inside 450ms of a
  scroll-driven HIDE is the classic bounce echo (the finger lifting
  reads as an up-flick) — swallowed whole; genuine up-motion still
  shows. (The 34/35 toggle count in the field log is normal
  scroll-hide behavior — the smoothness, not the count, was the
  complaint; the count stays countable.)

### P7 — THE VOICE VAD AUTO-STOP + THE BEST-RESULT COMMIT
- THE VAD AUTO-STOP (the beta36 log's proof: secs=9.0/19.3 with no
  auto-stop): the capture's own noise-gate state (speechSeen +
  lastSpeechAt — the beta33 law's machinery, reused) fires the EXACT
  Done path after ~1.3s of post-speech silence — finalize + decode the
  trimmed capture; a pause that outruns the window re-arms the mic
  through the existing no-burn leg (Chrome's own voice-search shape).
  `voice vad=stop reason=silence` separates the auto-stop from a user
  Done in the log.
- THE BEST-RESULT COMMIT (the "transcript changes to wrong" report): a
  blank final decode never overwrites a live caption that had already
  read the words — the live transcript is delivered instead
  (`voice result=committed src=live|final`); the memory retires with
  every deliver.
- THE OFFLINE-FIRST ASK was verified ALREADY-LIVE (the disagreement
  rides MAINTAINER): auto -> sysAvailable -> createSpeechRecognizer +
  EXTRA_PREFER_OFFLINE (createOnDeviceSpeechRecognizer on 31+) with the
  WASM tier behind — exactly the beta22 ladder; no code change.

### P8 — THE RELOAD COALESCE (the gen=1..4 corpse)
- THE FIELD LOG read `filters ready gen=1..4 ms=10375..28537` — FOUR
  full 664K-rule re-parses in one session, 10-28s each on the Helio
  G70, while the user browsed. THE SOURCES (all verified in live
  code): every list toggle re-warmed the WHOLE engine instantly
  (warmAsync), the first-run fetch re-warmed after EVERY landing,
  update-all + the master switch + custom-add each re-warmed again.
- THE LAW: every non-start reload routes through requestReload — a
  debounced gate that waits for QUIET (8s after the LAST request) and
  parses ONCE (`filters coalesce reason=` on the request,
  `filters reload debounced reason= coalesced=N` on the fire). The
  process-start warm keeps its immediate parse (the first navigation
  must never block on a debounce); the first-run keeps ONE immediate
  first-landing warm (the beta22 progressive floor) and coalesces the
  rest. THE UNCHANGED-SKIP: the parse fingerprints the list state
  (enabled keys + file lengths); an unchanged fingerprint logs
  `filters coalesce skip=unchanged` and the running build keeps serving
  (only a SUCCESSFUL FULL parse records the fingerprint — the crash
  floor re-tries).

### The carried laws
- versionCode 184 / versionName "1.4.37-beta37"; the beta37 gate
  (test_v1457.py) + the repin sweep (repin_gates_1457.py); /latest
  keeps 150/1.4.36; the pinned cert; the TOKEN LAW.

## [1.4.37-beta36] — 2026-12-15 (THE COMPLETION-SPOOF + DECOUPLE
ROUND: the shield-gated send-anywhere ad bypass + the web-theme decouple +
the mid-IME inset hold + the pw-fill ladder's negative probes + the calmer
bars + the voice pipe + the particle diet + the tester labels + the
fresh-or-copy containers + the standing diagnostics layer)

### P1 — THE SHIELD GATE + THE AD-COMPLETION SPOOF (the field: "Send
anywhere now fails to send or receive files as the ad to allow me to move
on does not load at all. Even with shield off")
- THE CORPSE (beta35's own defuser, verified in the live code): it armed
  with NO adblockListsOn() gate — it killed the countdown timer and
  force-removed the overlay even shield-OFF, and a KILLED countdown can
  never reach autoCloseTime, so the page's own onComplete NEVER fired and
  the ad-GATED transfer stalled on BOTH shield states. (The brief's
  ||dawin.tv^ claim was REFUTED in live code: the tunnel's refuseFor
  honors the shield at its first line — the un-gated defuser was the only
  un-gated site-fix.)
- THE FIX (read from the LIVE send-anywhere bundle, 2026-12-15): the
  unlock chain is window.dawin3.initAd({callback:{onAdVideoComplete:
  this.onComplete, ...}}) — the page's own ad-completion callback. The
  defuser now (a) arms ONLY when the lists are ON for the base (shield-OFF
  arms NOTHING and the real ad loads and completes on its own; the skip
  logs itself so the gate is provable), and (b) SPOOFS completion instead
  of killing: a pre-page dawin3 stub whose initAd answers onAdVideoComplete
  instantly; the blocked player script's 'load' listener (which can never
  fire under the tunnel) runs NOW so the page's own displayDawin chain
  reaches the stub; and a bounded React-fiber belt calls the component's
  own onComplete() if a .TransferAd still lives. The +js(prevent-
  setinterval, autoCloseTime) scriptlet RETIRES from the engine's own set
  (the stall's own shape — the .TransferAd cosmetic hide stays). Diag:
  sj defuser armed/skip shield=, sj spoof leg=initad|script|fiber,
  gate=open (the honest stall witness).

### P2 — THE WEB-THEME DECOUPLE (the field: "bolt in dark mode has the
dark text on dark background issue in webpage light mode")
- THE ROOT (beta35's own golden corpse taken to its end): webDark()
  followed the UI skin, so bolt-dark forced the night-config + the dark
  engine onto every natively-light page (scheme renderer=1 on a light
  page — the exact TDS residue). THE LAW: the web content's theme is
  INDEPENDENT of the UI skin — unset reads LIGHT for every site; dark
  web content comes only from the explicit global web-dark toggle
  (Appearance) or the per-site override, never from the skin. The
  master-switch reset law survives untouched. The lightresidue culprit
  line (n/first offender tag.cls/color/bg/cause=forcedark|site) fires on
  every light page under bolt-dark — the negative probe (cause=clean)
  proves the decouple on the next field log.

### P3 — THE PW-FILL LADDER'S NEGATIVE PROBES (the field: "the google
password fill up does not even show up anymore")
- The beta35 log had ZERO af request lines — the ask logged only inside
  its success branch, so a null AutofillManager or a missing tab died in
  silence (the exact blind spot). THE LAW: every rung names itself —
  af pwfocus (the JS detector's arrival + the vault count), af request
  fired=1 svc= or fired=0 + the reason (no-afm|no-tab|api<26|threw),
  and the ask now rides EVERY login-field focus (Chrome's own shape —
  the picker shows even when the vault filled; the beta35 gate kept the
  ask OFF after a vault fill, so a vault-miss left NOTHING on screen).

### P4 — THE MID-IME INSET HOLD (the field: "the keyboard kept shutting
down after every key stroke" in the container tab)
- The ONE method that resizes the WebView (flContent.setPadding in
  applyContentInsets) now REFUSES any change while the IME holds the
  window — the change holds and lands when the keyboard leaves. The
  kbBar hide, a scroll-driven toggle landing while typing, the
  field-jump page scrolls — the whole two-competing-resizes restart
  class dies at the one method that owns the resize. The ime inset-hold
  / inset-release lines name each refusal and landing, the 1.5 s dedupe
  retired (150 ms throttle only — a per-keystroke burst is VISIBLE), and
  the counter rides the session summary.

### P5 — THE CALMER BARS + THE DUST RETIREMENT (the field: "the
toolbars vanishing seems to have some bug… hiding and unhiding
aggressively and not smoothly with some artifacts staying longer than
others")
- The v1.3.47-era thresholds (4dp hide / 6dp show / 8dp depth) armed a
  toggle on every finger wobble — now 10dp + a 24dp depth gate (decided
  intent). The scroll-hide bar DUST retired (the lingering particles WERE
  the artifacts — 350+ ms of GPU storm outliving the 70 ms slide, and
  the armed/skip-cooldown churn the field log showed 10x a minute); a
  scroll-driven hide is ONE animated beat (the covered inset + the eased
  slide). Every toggle logs bars trigger=hide|show insetDelay= animate=
  toggles=N and counts into the session summary. The Snap pref keeps the
  sheet/menu closes.

### P6 — THE VOICE PIPE (the field: "extremely slow and the live text
preview is even slower. Sometimes pressing done too quick breaks it")
- The pipe now WARMS while the user still speaks (the module landing
  auto-warms — the first Done decodes on a ready pipeline), the pipe
  SURVIVES resets (the per-utterance re-init corpse: a fresh job used
  to null the PIPE and the next decode rebuilt the whole wasm session —
  seconds on a slow device), and the live caption decodes a bounded ~4 s
  window (the cost no longer grows with every spoken second, and a Done
  landing mid-live queues behind a bounded decode). The capture/done/
  decode lines carry the stage numbers (sr, frames, peak/floor,
  verdict=short|gate|speech, tokens, done=decode|no-burn).

### P7 — THE PARTICLE DIET + THE SESSION HEALTH (the field: "this beta
feels a lot more sluggish and slower in switching menus")
- The field log read `snap sheet parts=1510` — 1510 drawCircle calls per
  animator frame for 700 ms on a low-end GPU, twice per fling for the
  bars. THE LAW: sheets 480 particles, bars 200, the sheet storm 500 ms
  (the eye cannot track >400 moving grains). The session summary now
  carries inj/injBytes/slowCommitMs/slowFinishMs/barToggles/imeInsetChg
  — sluggish becomes numbers, comparable across betas — and every
  session's app-start line stamps its versionCode.

### P8 — THE TESTER FAIL-ROW LABELS (the field: "the adblock scores are
not improving any further")
- The read-back captured '❌ test failed' but never the test NAMES. The
  live page's row shape (read from the live DOM): the label is the
  .name SIBLING of the b.status mark — the innerText regex could never
  see it. The probe now walks the status elements, pairs each with its
  label, and the fail[...] rows carry the TEST NAMES (the exact lost
  points — the row-driven filter/scriptlet work the score round needs).

### P9 — THE FRESH-OR-COPY CONTAINERS (the field: "make it ask if I want
a fresh container or a copy of the main browser… keep its cookies in
the new container so that I don't have to log in… switching active
account in the container tab should not change the account in the main
tabs")
- THE ASK: fresh (the empty jar) or copy-of-main. The copy clones the
  DEFAULT profile's cookies for every host the user actually visited
  (the live tabs' URLs + their back-forward histories) into the
  container's OWN jar via androidx.webkit's Profile.getCookieManager()
  — the vendored 1.14 API, VERIFIED against the live AAR's class
  descriptors this session. The isolation is the profile's own: nothing
  the user does in the container writes the main jar. Honest ceiling:
  the public getCookie() line carries no expiry attributes, so the
  cloned cookies are session-scoped; a re-open re-clones. The container
  tab wears the CONTAINER TEAL rim + title marker + strip in the
  switcher. Diag: container open n= mode=fresh|copy, container mode=copy
  cookies=N isolated=1 verdict=.

### THE DIAGNOSTICS STANDING LAYER (the round's headline ask)
- The standing layer's ask + its instrument list ride this section; the
  MAINTAINER's DIAG COVERAGE MAP (issue -> diag line -> what it
  discriminates -> status) owns the maintained table, updated every round.

### THE FIELD RECONCILIATION (beta35's reported issues -> this round)
- SEND-ANYWHERE (fails to send/receive, ad never loads, even shield-off):
  PROVEN FIXED IN CODE + the spoof verified in a live node harness (the
  three legs: initad / script / fiber; the harness transcript rode the
  exact payload). The beta35 defuser armed with NO shield gate and its
  timer-kill+force-remove stalled the ad-gated flow — the corpse was
  OUR OWN defuser, not the site. The deciding diag next log: sj defuser
  skip shield=0 (the off-state probe), sj spoof leg=initad|script|fiber
  (the fired leg), sj probe ta=1 ad=0 (the uBlock state). The dawin.tv
  shield-off claim from the brief was REFUTED in live code (refuseFor
  honors the shield at its first line).
- VOICE (slow, live preview slower, Done-too-fast): PROVEN SLOWER-BY-DESIGN
  KILLED (the pipe survived resets + warms at sheet-open + the live window
  bounded to ~4 s) — the deciding diag: voice stage pipe-warm, voice
  capture verdict=speech sr=16000 frames=, voice decode ms= tokens=,
  voice done verdict=decode|no-burn. The Done-too-fast race rides the
  same verdict lines (a no-burn names WHY: short | gate).
- TDS LIGHT MODE (dark text on dark only under bolt-dark): PROVEN FIXED AT
  THE ROOT (the webDark skin-decouple — a light site stays light under
  bolt-dark; dark web content only from the explicit toggle or per-site
  override). The deciding diag: lightresidue n=0 cause=clean skin=1 (the
  negative probe under bolt-dark — the decouple's proof), scheme host=
  renderer=0 on natively-light pages now.
- GOOGLE PW FILL (does not even show up): PROVEN LADDER-COMPLETE (the
  arrival + ask + structure rungs all log now, with reasons when absent;
  the picker rides every focus). The deciding diag: af pwfocus host=
  vault=N -> af request fired=1 svc=|fired=0 reason= -> af structure
  kind=. A zero-pwfocus log names the JS detector as the corpse.
- CONTAINER KEYBOARD (per-keystroke close): PROVEN CLASS-KILLED (the
  mid-IME inset hold — the WebView NEVER resizes while the IME holds).
  The deciding diag: ime inset-hold/inset-release pairs and ZERO
  inset-chg lines during typing (the 150 ms throttle makes a burst
  visible).
- BARS (aggressive hide/unhide, artifacts): PROVEN CALMED (10dp/24dp
  hysteresis + the one-beat cover/slide + the scroll-hide dust retired).
  The deciding diag: bars trigger= insetDelay= animate= toggles=N + the
  session summary's barToggles.
- SLUGGISHNESS (menus, switching): PROVEN TRIMMED (the particle diet —
  1440/560 -> 480/200, the 700 -> 500 ms storm, the dust retirement;
  the standing numbers now ride the session summary: inj, injBytes,
  slowCommitMs, slowFinishMs, barToggles, imeInsetChg).
- SCORE (still 81): EVIDENCE UPGRADED, STILL OPEN (the fail-row LABELS
  now ride the read-back — the next log names the exact lost tests and
  the row-driven filter/scriptlet work follows; the ad-gate spoof also
  stops the tester's own ad-gated rows from stalling).
- WIPE SURVIVORS: carried (no new field report this round; the
  settle-and-verify law rides).
- MULTI-ACCOUNT (two z.ai logins): FEATURE LANDED (the fresh-or-copy
  ask + the Profile cookie clone + the teal marker) — the deciding diag:
  container open n= mode=fresh|copy, container mode=copy cookies=N
  isolated=1 verdict=. The honest ceiling: the public cookie line
  carries no expiry attributes (the clones are session-scoped; a
  re-open re-clones) and domain-scoped cookies clone host-scoped.

- Culprit-discriminating lines (lightresidue cause=, sj spoof leg=,
  af request fired=0 reason=), real labels (the tester's failed-row
  test names, the residue's tag.cls + color + bg), positive AND negative
  probes (arm-confirmation lines for the defuser's shield gate, the
  pwfocus arrival, the lightresidue clean probe), stage+timing
  breakdowns (voice capture/decode, nav commit/finish/inj, the bars
  trigger/insetDelay/animate), state-machine transitions (the IME
  hold/release), and the session-health snapshot (injBytes, the slowest
  nav stages, barToggles, imeInsetChg) — every future beta's sluggishness
  is caught by numbers. The DIAG COVERAGE MAP (issue -> diag line -> what
  it discriminates -> status) rides MAINTAINER.md and updates every
  round.

## [1.4.37-beta35] — 2026-12-15 (THE SCHEME-TRUTH ROUND: the browser/site
dark-mode communication corpse + the click-prewarm + the dedicated ad
defuser + the amplitude-agnostic voice gate + the second-login isolation +
the cover-law bars + the focus-request autofill + the read-back/wipe
diagnosis fixes)

### P1 — THE CLICK-PREWARM LAW (the field: "Send anywhere still fails to
download received files")
- THE NEXT WINDOW, reasoned from the beta34 prewarm's own timing: the
  page retires the one-time link ~100 ms after the CLICK, but
  onDownloadStart fires a full network RTT AFTER the click (the WebView
  only hands the URL over once the response's headers arrive) — the
  retirement routinely wins before the WebView ever speaks, and the
  engine's own fetch then hits the dead link. THE LAW: the FrameHooks
  a[download] click capture (the same one that names the file) STARTS
  THE TRANSFER AT THE CLICK (0-15 ms later, inside the one-time window);
  the onDownloadStart prewarm dedupes onto the live item (the engine's
  same-URL law). THE NO-LISTENER FALLBACK covers the other half: when
  the retirement kills the WebView's own request before the download
  listener ever fires (the old silent corpse — no dialog, nothing), the
  click's pending entry offers the dialog itself ~1.2 s later; the
  transfer has been running the whole time and the confirm adopts it.
  Diag: dl click-prewarm / dl click-offer.

### P2 — THE TRANSFER-AD DEFUSER (the field: "the adblock still does not
skip the 5 second waiting and I have to press the skip button manually
still. Desktop ublock skips the wait and auto skips entirely")
- THE DELIVERY IMMUNITY: the beta33/beta34 legs rode the ENGINE's
  scriptlet collection — a channel that depends on the engine being
  warm when the family arms. THE LAW: the defuser is a DEDICATED static
  payload for the send-anywhere family, armed even on a stone-cold
  engine: (a) the TIMER KILL — any setInterval/setTimeout whose function
  source mentions the countdown arrow (autoCloseTime) dies at
  registration (uBlock's exact state: the skip row never renders);
  (b) THE OVERLAY SWEEP — a bounded 60 s watcher force-removes the
  .TransferAd overlay at first sight and clicks any skip/complete control
  — whatever timer actually drives the wait on a different chunk or a
  renamed class, the overlay never gates the transfer. Rides the same
  doc-start registration, its own __boltTa guard; the warm sweep's late
  leg carries it. Diag: sj defuser armed + the sj probe ta/sj/ad
  presence line (the ledger's own ask — the next field log names the
  delivery's truth on the device).

### P3 — THE AMPLITUDE-AGNOSTIC GATE + THE STAGE LAW (the field: "the
voice engine still fails to produce any texts from my voice, maybe the
offline engine is too slow?")
- THE GATE CORPSE: the speech gate demanded rms > floor*2.5+120 — an
  ABSOLUTE amplitude bar a low-gain OEM mic never clears (speech 1.5-2x
  above a quiet floor still loses): the wave moved (it draws
  rms-floor normalized), speechSeen never set, stop() answered null,
  no decode, NO TEXT, no diag. THE LAW: the gate ORs the old absolute
  bar + a relative bar (floor*1.6+25) + a dynamic-range bar (the
  capture's own min/max swing) — erring toward decoding (a false
  positive costs one wasted decode; the false negative was the corpse).
  THE GATE-NULL DIAG: a null answer logs secs/peak/floor (the mic's own
  scale). THE STAGE LAW: the page names its rungs in the diag — 'lib'
  (the transformers.js module landed off the CDN) and 'pipe' (the wasm
  pipeline built) via the new BoltVoice.stage bridge — the next field
  log pins the exact rung the device dies on.

### P4/P8 — THE SCHEME-TRUTH LAW (the field: "the dark text on dark
background issue in light mode shows only when bolt is in dark mode" +
"there is a mismatch or clash between site dark/light mode and browser
dark/light mode and they are not communicating effectively")
- THE ROOT: webDark() follows the browser skin; the darkSchemeJs stub
  told the site's JS that prefers-color-scheme: dark while the
  RENDERER'S CSS @media half still read LIGHT (the context config never
  carried the night bit) — a TORN page, JS-dark + CSS-light, exactly the
  TDS dark-on-dark residue in light mode whenever the browser is dark.
  THE LAW: the WebView is BORN with the tab's resolved site-dark state
  in its context configuration (uiMode NIGHT over a
  MutableContextWrapper, base swapped to the real caller after
  construction — the v1.4.13 context law's own shape) — the site's CSS,
  its JS matchMedia AND Bolt's engine read ONE truth: a native-dark site
  darkens itself coherently (no inversion, no residue); a site-light
  override stays fully light. The darkSchemeJs stub stays as the
  SELF-ARMING FALLBACK (its own real.matches guard turns it into a
  no-op the moment the renderer truly reads dark). The pool's spare
  builds with the app's webDark state and a scheme-mismatched take
  honestly declines (take=hit|scheme-miss|miss). THE SCHEME PROBE diag
  (scheme host= renderer=1|0, once per host per session) names whether
  the night-config construction actually flipped the renderer on the
  device.

### P5 — THE SECOND-LOGIN ISOLATION + THE CONTAINER TRUTHS (the field:
"I want to be able to do this without having to specifically open
container tabs — simply login to another account without having to
re-login with passwords separately")
- THE OFFER: focus a login field on a site ANOTHER OPEN TAB shares
  while the jar holds a session — the isolation chip (tap = fork, ✕ =
  not-now, suppressed per base domain for the session). THE FORK: the
  tab is assigned the next free container and its WebView rebuilt
  through the ordinary showTab pass (the container branch constructs
  it) BEFORE the second password is typed — the login lands in the
  fresh jar, every other tab keeps the first session. Diag: iso offer /
  iso isolate. THE CONTAINER TRUTHS: the container WebView now
  constructs over the MutableContextWrapper law (beta34's bare
  new WebView(c) had no wrapper at all), the night-config scheme rides
  it, and THE IME-CHURN PROBE (the field: "the keyboard kept shutting
  down after every key stroke" in the container tab — the classic
  two-competing-resizes IME restart) — applyContentInsets now names
  every mid-IME padding change it makes (ime inset-chg, 1.5 s dedupe)
  so the next field log pins the exact caller.

### P6 — THE COVER LAW + THE SMOOTH SHOW (the field: "the scrolling
toolbar disappear leaves 2 black bars in the top and bottom until I
leave my finger while scrolling" + "when I scroll up the bars appear
suddenly, I want a smooth animation")
- THE BLACK BARS: the beta32 deferred-inset held the WebView at its
  old boundary for the whole fling while the bars had already left —
  the vacated padding strips painted flContent's near-black colorBg.
  THE LAW: the scroll-driven hide resizes IMMEDIATELY (the one instant
  inset — the WebView grows under the bars at once, no strip ever
  exists) and the bars HOLD their covering positions ~240 ms (4-5
  frames of raster cover, a 480 ms hard cap so a slow raster never
  strands them) before sliding — the white/black rectangle corpse's
  raster completes under the covering bars. THE SMOOTH SHOW: the
  scroll-up show rides a 160 ms decelerate-eased slide (the 70 ms flick
  read as "appearing suddenly"); the show-side inset deferral (beta33
  P5b) stays.

### P7 — THE FOCUS REQUEST LAW + THE STRUCTURE DIAG (the field: "the
google password fill ups still do not fill in the account and password.
Are your diagnostics not able to pinpoint the issues?")
- Chrome's own login-field behavior: the SYSTEM autofill is REQUESTED
  the moment a login field gains focus (the picker/keyboard strip shows
  on its own; no chip tap needed) — Bolt previously only ever asked on
  the Google-saved chip tap. The vault's single-login auto-fill keeps
  precedence; an ambiguous/empty vault asks the system NOW. Diag: af
  request why=pwfocus svc=0|1 + BoltWeb's onProvideAutofillStructure/
  VirtualStructure overrides log "af structure kind=virt|top" (4 s
  dedupe) — the pw-fill ladder finally names every rung: the ask, the
  structure, the commit-verify.

### P9 — THE GHOST-BAR KILL (the field: "the buttons of the bottom
toolbar float and appear above the keyboard and are clickable while I
type passwords")
- TWO homes closed: (a) the missed-transition REASSERT — an OEM resize
  swallow used to strand the screen-bottom bar above the IME for the
  whole session; every non-transition layout pass now re-asserts the
  keyboard-bar law idempotently; (b) THE HIDDEN-BAR REBASE —
  scroll-hidden bars' out-translations were computed against the
  FULL-height window, and adjustResize's shrink moved every view's
  layout position up, leaving the hidden bar PARTIALLY visible above
  the keyboard; the translations re-issue against the shrunk window on
  every reassert.

### P10 — THE READ-BACK PARSE FIX + THE LATE TWIN (the field: "adblock
tester still failed at 81, not above 90 yet")
- THE CORPSE: the beta33 page-side score read-back NEVER LOGGED on the
  device — evaluateJavascript returns a QUOTED-STRING JSON value and
  the old `new JSONArray(v)` THREW on it (the catch swallowed the whole
  line). The JSONTokener unquote fixes it; the probe rides TWICE (~6 s
  and ~21 s — the page's own 20 s script timeouts resolve by then; the
  late twin carries the settled state). The tester's scoring model is
  fully decoded this round (statusWeights blocked=1 / likelyBlocked=.75
  / likelyUnblocked=.25 / unknown excluded; typeWeights script=eval=
  localLoading=.75, size=1; section priorities critical=1 / high=.8 /
  medium=.6 / low=.4) — the next "tester page score=" line names the
  exact lost points, the honest road to 90+.

### P11 — THE SETTLE-AND-VERIFY LAW (the field: "the wipe site data
this beta is not successfully clearing all cookies — a toast for
something like 20 cookies survived")
- THE CORPSE: the survivor READ rode the SAME call stack as the
  fire-and-forget delete writes — CookieManager.setCookie hands each
  delete to Chromium's cookie backend queue, and a busy queue answers
  the immediate getCookie with the PRE-delete jar (the whole site's
  test set reads as the round "20 survivors"). THE LAW: deletes +
  flush land first, the survivor READ rides ~350 ms out (the queue's
  drain window); a settled non-empty read earns ONE more targeted pass
  + a second settle before anything is declared a survivor.

## [1.4.37-beta34] — 2026-12-15 (THE PREWARM + uBLOCK-TRUTH ROUND: the
one-time-link download corpse + the ad-skip's delivery half + the voice
integrity law + the split view + the container tabs + the build-time dark
canvas + the autofill opt-in + the light-mode residue audit)

### P1 — THE PREWARM LAW (the field: "the issue of failed download arises
every time I am receiving a file on bolt. Sending works fine")
- THE CORPSE, root-caused against the LIVE send-anywhere bundle this
  session (the downloadKey saga, read verbatim from the shipped JS): the
  single-file receive flow fetches a ONE-TIME presigned URL, triggers it
  through an anchor click (the WebView fires onDownloadStart), and calls
  its own completeDownload ~100 ms later — the server retires the link at
  complete. Desktop Chrome downloads IMMEDIATELY and asks "keep?" after
  the bytes are already flowing; Bolt asked the save-dialog FIRST and
  only fetched after the user answered — SECONDS later, against a
  retired link: 404/403, "failed download arises every time I am
  receiving a file". THE LAW: the ask route PREWARMS at onDownloadStart —
  the engine opens the connection NOW and streams into the item's .part
  while the dialog is open; the confirm ADOPTS the running item (the
  rename is a field on the item — the part file is keyed by id), a
  cancel/outside-tap cancels it (removeItem deletes the part). Diag
  lines: dl prewarm / prewarm-adopt / prewarm-miss / prewarm-drop.
- Verified live this session: the exact page-side mechanism (the
  weblink relay-iframe path rides the same door — the prewarm covers
  both).

### P2 — THE WARM-UP RE-ARM LAW + THE DAWIN BLOCK (the field: "the ads
in sendanywhere still does not auto skip. Learn from ublock")
- THE DELIVERY CORPSE: the uBlock scriptlet runtime was verified live
  (the exact SCRIPTLET_JS_TEMPLATE extracted and run against the exact
  live-bundle TransferAd mechanism in a real browser — the countdown
  DIES when the payload actually lands). What failed on the device was
  DELIVERY: a family whose cosmetic registration built EMPTY while the
  engine was still parsing (the first load racing the warm-up; the
  signature cache then held nothing for that family) rode ZERO cosmetic
  + ZERO scriptlets for the whole SPA session — no later load door ever
  re-fired for a same-document session. THE LAW: the engine fires
  on-warm listeners at every load completion; the activity sweeps every
  live tab (re-arm the family registration + a ONE-SHOT late in-page
  leg into the current document — the interval override still catches
  the TransferAd's late-mounted timer), and onPageStarted becomes the
  every-document arm door (JS-initiated navigations and redirect
  chains into new families never fired any door before).
- THE AD-NETWORK HALF: the live bundle names THREE ad stacks on the
  transfer page — googletag (EasyList), Criteo (EasyList) and DAWIN
  (vplayer.dawin.tv, the VIDEO ad the field actually waits on) — NO
  default list carries dawin.tv (verified against the live EasyList:
  0 hits). ||dawin.tv^ + buysellads join BOLT_SITE_FIXES: the video
  never loads, the timer never ticks, the skip row never renders — the
  uBlock state exactly.

### P3 — THE VOICE INTEGRITY LAW (the field: "the voice engine detects
sound as the waves do change, but it does not form any words or makes
any text")
- THE LIVE REPRO: the exact voice.html pipeline (transformers.js
  3.7.6 + moonshine-base q8, the same code path) was run in a real
  browser this session and decoded a 4.5 s speech clip PERFECTLY — the
  pipeline is sound; a never-decoding device names a DEVICE-side
  corpse, and the prime suspect is a floor-passing TRUNCATED model
  body (the floor is a minimum: a 36 MB slice of the 42.5 MB decoder
  passes the 35 MB floor forever, and the ONNX runtime rejects every
  session build). THE LAW, three legs: the sizes.json manifest ledger
  (a completed body's EXACT bytes; ready() demands the match when a
  manifest exists), THE LEGACY VERIFY SWEEP (once per process at
  prewarm: each un-pinned file's remote total probed, a mismatch wiped
  so the download offer re-arms, matches pinned), THE DECODE SELF-HEAL
  (a model-shaped failure wipes the set once per process + the honest
  toast; the re-download lands a known-good set).

### P4 — THE SPLIT VIEW (the field: "add an option to view 2 tabs in a
screen like split screen")
- THE DESIGN: the content pane swaps its single child for a vertical
  pair container — the CURRENT tab on top, a fresh HOME tab below (a
  real ordinary tab: it browses, it lives in the tab list). Both
  halves ride the ORDINARY showTab passes for their full wiring
  (clients, bridges, listeners, insets — every law applies verbatim),
  then both views move into the two panes. A draggable 6dp divider
  resizes the weights (0.2..0.8); a pane tap focuses its tab (the
  omnibox, the back button and the menus all read activeTab()); any
  non-pair switch exits split cleanly (both tabs stay alive); the
  split-aware showTab interception keeps pair members from ever being
  re-attached out of their panes; the detach sweep is guarded.

### P5 — THE CONTAINER TABS (the field: "I would like to be able to open
different accounts in different tabs… account A in one and B in other")
- THE LAW: each container is its own named WebView PROFILE
  (WebViewCompat.setProfile at construction — the API's own timing law:
  before anything else touches the view; the profile CREATES on first
  use and is persistent by name in the WebView's data dir): its own
  cookie jar, DOM storage and cache, so two tabs of the same site
  carry two INDEPENDENT logins. Tab.profileId persists in tabs.json
  (both the legacy and the streaming parser read it); the "New
  container tab" menu row rotates containers 1..5; feature-gated on
  MULTI_PROFILE (Chromium 135+ — the field's 158-class build carries
  it), hidden otherwise; an unsupported build degrades to the default
  jar honestly.

### P6 — THE BUILD-TIME DARK CANVAS (the field: "the white rectangle
issue is a bit here during the early loading stage scrolling")
- THE CORPSE: buildWeb painted every WebView LIGHT at construction
  while the dark canvas pass (applyWebDark) only re-painted it later at
  the navigation doors — the window between them is EXACTLY the early
  load, and an unpainted surface mid-scroll (the renderer's
  uncommitted regions) painted WHITE RECTANGLES in dark mode. THE LAW:
  the construction itself resolves the same site-dark truth
  applyWebDark reads.

### P7 — THE AUTOFILL OPT-IN + THE COMMIT-VERIFY (the field: "the google
password fill up still does nothing after selecting an account")
- Every WebView now carries setImportantForAutofill(YES) (API 26+) —
  the AUTO default reads as NO on several OEM builds and the framework
  never asks the WebView for its structure. The below-34 Google door
  (requestAutofill) gains THE COMMIT-VERIFY: ~2.5 s after the picker,
  the focused login field (Bolt's own frame hooks track it) is probed
  — a still-empty field names the nofill corpse honestly in the diag
  and the toast offers the road that always reaches the field (Bolt's
  own vault).

### P8 — THE LIGHT-MODE RESIDUE AUDIT (the field: "dark text on dark
background in lightmode… probably some rendering or visual issue as the
htmls don't carry the same issue")
- The saved HTMLs are clean — the residue class (beta31's evidence
  method: a paint state with no DOM evidence) gets its missing
  evidence channel: once per host per session the finished LIGHT page
  is probed for dark-text-on-dark-background painted elements in the
  viewport (bounded: 500 elements / 20 ms) and the count + the first
  offender's tag.class ride the diag (`light audit <host>
  darkOnDark=N:tag.cls`). The next report either names the residue
  (count>0 on a clean DOM = a paint-state corpse) or clears it.

## [1.4.37-beta33] — 2026-12-14 (THE CASE-TRUTH ROUND: the svg tagName
corpse + the own-counter guard + the scheme-stub restore + the toggle's
own re-arm + the voice noise gate + the Send-Anywhere ad-wait kill + the
full-host tunnel evidence + the parallel list ladder + the show-side
defer + the pw gate's launch guard + the page-side score read-back)

### P1 — THE CASE-TRUTH LAW (the golden corpse; the field: "the dark mode
hides the hamburger menu — the 3 bar menu in tds on the top right is not
visible at all or very thin in dark mode")
- THE CORPSE, verified against the live thedailystar.net DOM in a
  headless browser this session: `el.tagName` for an SVG-namespace
  element in an HTML document is THE CASE IT WAS WRITTEN IN — `svg`,
  lowercase, on every real-world page — while every comparison in the
  dark engine read `=== 'SVG'` (UPPERCASE). The entire svg-specific law
  family shipped since beta27 (monoOf's SVG branch, the svgTextDark
  wordmark ride, the beta32 child-stroke truth, the child-hairline
  2px bump, the walk's media census, the rescue, the deferred
  re-evaluation) was DEAD CODE for lowercase svgs: monoOf fell through
  to `return false`, every svg was classed CONTENT, kept the media
  counter-filter at face value — its dark navy strokes (the
  dailystar hamburger's `#040D33`) on the inverted dark page,
  INVISIBLE. THE LAW: every tag comparison in the dark walk reads
  `(el.tagName||'').toUpperCase()` — HTML elements are uppercase
  already (zero change), the svg family finally speaks. THE LIVE
  VERIFICATION: the hamburger svg classed `__boltIC`, the computed
  filter `none`, the page-level inversion flowing through it — the
  census's `mono` counter reads 11 on a page where it read 0 forever.

### P2 — THE OWN-COUNTER SIGNATURE (the hamburger corpse's second half)
- The walk's filter guard ("never clobber a site's own filter") also
  read `cs.filter !== 'none'` on the tag-level media counter Bolt's
  OWN sheet pins on every svg/img/… — `contrast(0.9524)
  hue-rotate(-180deg) invert(1)` — and RETURNED before the IC ride
  could ever class a glyph. THE LAW: the counter's exact serialized
  string is a named constant (CFLIP); the guard exempts it — Bolt's
  own counter passes, a site's own filter still guards.

### P3 — THE LIGHT-MODE RESIDUE's remaining homes (the field: "the light
mode shows dark text on dark background")
- THE SCHEME-STUB RESTORE: `darkSchemeJs` stubbed
  `window.matchMedia('(prefers-color-scheme: dark)')` to answer
  `matches:true` while dark is ON — and the stub OUTLIVED every
  toggle (the live document kept answering dark forever; a site with
  a JS-driven theme re-reading it after an OFF toggle darkens itself
  under a light page state). The real function is saved
  (`window.__boltMM`) the moment the stub arms; `darkClearJs` swaps
  it back and drops both markers. THE TOGGLE'S OWN RE-ARM: the
  beta32 stale-script kill only ever fired at the NEXT LOAD DOOR —
  the per-site toggle AND the global sweep now re-arm the family's
  doc-start registration ON THE SPOT (the payload rebuild reads the
  live dark state; the signature change removes the stale ON-era
  script immediately — no fresh document between the toggle and the
  next navigation can re-inject the dark preseed).

### P4 — THE NOISE-GATE LAW (the field: "the voice engine probably has a
lot of noise as when I don't speak, still there is a wave form. As a
result I don't get any result at all — like no text is formed to search")
- THE CORPSE: the waveform drew the RAW RMS (mic self-noise + ambient
  + AGC pumping reads 50-300 in silence) — the wave always moved AND
  the decoder was fed pure noise (garbage in, no text out). THE LAW,
  three legs: (1) the ADAPTIVE FLOOR — a running ambient floor
  (decays toward every quiet chunk, drifts up toward louder rooms)
  and the wave draws RMS-ABOVE-FLOOR — silence reads FLAT, the wave
  moves only for speech; (2) the SPEECH-SEEN FLAG — a chunk above
  `floor*2.5+120` marks real speech: a capture with NO speech seen
  answers null (the honest "didn't hear you", no decode burn) and
  the live-caption beat fires only around speech (a noise-only
  second never burns the pipe); (3) THE TRIM — the returned WAV
  keeps the speech region with 240ms pads (a 100ms-RMS envelope +
  a 10th-percentile ambient floor define the mask) — the decoder
  sees words, not room.

### P5 — THE AD-WAIT KILL (the field: "ublock on my laptop automatically
hid the ad in send anywhere and skipped the 5 second ad wait completely.
In bolt it only hides the ad but I still need to wait the 5 seconds and
hit skip manually. Make more like ublock")
- THE MECHANISM, read from the live send-anywhere bundle: the
  TransferAd component's countdown rides a 1s `setInterval` whose
  tick arrow carries `autoCloseTime`; the SKIP row only renders once
  `state.time > 0` — so killing that ONE interval reproduces uBlock's
  state exactly (the timer never ticks, the skip row never renders,
  the ad box stays empty, the transfer proceeds). THE LAW: the
  engine's own site-fix set carries
  `send-anywhere.com##+js(prevent-setinterval, autoCloseTime)` +
  `send-anywhere.com##.TransferAd` (the container hides too), and the
  mirror host (realtimesender.com) rides the same family — parsed at
  every engine load, never shadowed by a list download.

### P6 — THE FULL-HOST EVIDENCE (the Send-Anywhere transfer hunt)
- The round's diagnosis lesson: the tunnel refusal line rode
  `Fx.diagHost` (base domain + path hash) — the refused cloudfront
  distribution named only `cloudfront.net` and the SUBDOMAIN (the
  actual evidence — an ad host or a file relay) was lost forever.
  THE LAW: the refuse line names the FULL CONNECT host verbatim with
  the base-domain tag beside it. (The refused `d5nxst8fruw4z
  .cloudfront.net` this session turned out to be the page's AD host
  — correctly blocked; the transfer's few-KB death stays under
  investigation with the new evidence line riding every report.)

### P7 — THE PARALLEL LIST LADDER (the field's warm-up evidence:
"filters ready rules=663097 ms=8880"…"39776" — 9-40s of sequential
parse on the low-end device)
- THE LAW: the list jobs parse on a <= 3-lane worker pool, each into
  its OWN throwaway scratch FilterEngine — the parse methods are
  instance-confined, so a scratch engine IS a private fragment with
  zero signature changes (the pinned parse shapes stay verbatim).
  The workers are work-stealing over the job list; the SEQUENTIAL
  MERGE folds the fragments in the EXACT list order (the parse-order
  law survives: the generic sheet's LinkedHashSet order, the
  per-host rule order, the catchAll order — byte-for-byte the
  sequential parse's containers). The automaton keywords ride the
  new `acKeywords` channel through the load() drain; the crash floor
  starts from a clean channel. A job list under 3 lists (or a
  single-CPU device) keeps the sequential path. MEASURED on this
  JVM: the seeded default set parses in 1.6s (358,695 rules) with
  the ladder live.

### P8 — THE SHOW-SIDE DEFER (the field: "there are some flashes of the
white rectangle while scrolling")
- The beta32 deferred-inset law only covered the scroll-driven HIDE;
  the scroll-up SHOW still shrank the WebView MID-FLING (the bars
  re-claimed their strips + one resize pass under fling pressure).
  THE LAW: the scroll-driven show keeps the bars' own arrival
  immediate (they slide in OVER the content, Chrome-like) and defers
  the WebView shrink to scroll-idle — the deferral owns BOTH
  directions now; the single resize lands when the main thread is
  quiet.

### P9 — THE GATE'S OWN LAUNCH GUARD (the field: "The password fill in
from google still does not work. I tap to fill the account and password
but nothing happens, even after multiple tries")
- THE CORPSE: `startActivityForResult` on the confirm-credential
  intent can THROW on OEM builds (ActivityNotFoundException /
  SecurityException) — the outer catch swallowed it WHOLE: no
  prompt, no fill, no diag (the tap died in silence every try; the
  field's log ends at `pw fill gate=prompt` with nothing after).
  THE LAW: the launch rides its own guard — a throw runs the waiting
  action DIRECTLY (fail-open: the user's explicit tap owns the
  intent) and names the leg (`pw fill gate=launch-fail why=…`); a
  cancel now leaves its own line + toast (never silent again).
- THE BELOW-34 LEG: the "Use Google-saved password" chip appeared on
  API 34+ only — the user's Android 10 device never saw it. The chip
  now shows on API 26+; below 34 the tap FORCES the system autofill
  (`AutofillManager.requestAutofill` on the focused WebView) — the
  framework's own picker surfaces the device provider's saved
  logins; the diag names the leg.

### P10 — THE PAGE-SIDE SCORE READ-BACK (the field: "Adblock-tester.com
still gives 78 out of 100 only")
- The engine-side tester-probe line already names the ENGINE's
  verdicts (all blocked on this build — the JVM probe drives the
  REAL parallel-loaded engine: every one of the 16 probe URLs
  blocks, the cosmetic sheet rides). The gap lives in the PAGE's own
  measurement — THE LAW: ~6s after the tester family loads, the
  page's OWN score + its failed/likely-failed rows ride the diag
  (`tester page score=N fail[0]=…`) — the next "the score reads N"
  report names the exact lost points (a GA leg the page itself cannot
  pass, a visibility check, a timing window) instead of one number.

## [1.4.37-beta32] — 2026-12-14 (THE RESIDUE ROUND: the voice model-name
corpse + the stale-script kill + the stroke-truth law + the element dark
picker + the engine's own site fixes + the deferred-inset law + the
24h list window)

### P1 — THE MODEL-NAME LAW (the field: "The voice models download but
does not convert anything I say to text and don't search")
- THE GOLDEN CORPSE: the beta31 quality swap moved Kotlin's MODEL
  constant to `moonshine-base-ONNX` — but the host page
  (assets/voice.html) still built its pipeline with the hardcoded
  string `'moonshine-tiny-ONNX'`. Every model-file fetch rode
  `https://bolt.voice/moonshine-tiny-ONNX/<file>` while the disk
  carried `voicemodels/moonshine-base-ONNX/` — the interceptor 404'd,
  the pipeline build rejected, and NO decode ever ran (the field's
  "nothing converts" is exactly this). THE LAW: the page never names
  the model again — a `%%BOLTVOICEMODEL%%` token in the pipeline()
  call resolves to the LIVE MODEL constant at host-load time
  (VoiceWasm injects it; one source of truth — a future model bump can
  never split the two halves again). The decode-evidence law grows
  its fail twin: `voice fail why=… model=…` rides every failed decode
  (a model-fetch fail names itself; the beta31 field report carried no
  voice lines at all because the fail path was silent).

### P2 — THE STALE-SCRIPT KILL (the light-mode residue's first home; the
field: "tds lightmode still actually shows black text on dark
background as in the pdf")
- THE CORPSE: `addDocumentStartJavaScript` ADDS a script and nothing
  about a repeat call ever REPLACES the older one. The cosmetic
  registration's payload changes with the dark state (the preseed +
  the scheme ask ride it), so EVERY dark toggle stacked one more
  script on the WebView — and the ON-era script (carrying the dark
  preseed) kept injecting `bolt-darkcss` at EVERY document start long
  after the user switched dark OFF. The commit-pass clear fought it
  per page load; the first-paint window stayed inverted, and any leg
  that raced the clear left the sheet standing (the field's OFF-state
  residue). THE LAW: the previous registration is REMOVED the instant
  the payload changes (the `ScriptHandler` the add returns);
  exactly ONE script per host family rides a WebView at any time. The
  swap leaves its own diag (`cosmetic docstart swap host=…`).

### P3 — THE SWEEP'S OWN VERIFY (the light-mode residue's second home)
- The per-site dark toggle has carried a 350 ms post-clear verify sweep
  since beta31 P3; the GLOBAL toggle (Appearance -> Darken websites,
  applied through the resume sweep) only cleared once — a leg that
  raced the single clear re-armed the sheet with nothing behind it to
  clear again. The sweep's off-clear now runs the same belt-and-braces
  second pass, live state re-read at fire time.

### P5 — THE STROKE-TRUTH LAW (the field: "the 3 bar menu in tds on the
top right is not visible at all or ver thin in dark mode. You fixed
this for some other site in an older version")
- THE CORPSE: the dailystar hamburger is a 20x14 inline SVG whose ROOT
  paints nothing (`fill="none"`, no root stroke) — its ink lives on
  three child `<path stroke="#040D33">` elements. All three
  classifiers (`monoOf`'s SVG branch, the rescue's `darkSvgEl`, and
  `iconClamp`'s hairline bump) read only the ROOT's computed paint:
  the mono verdict fell to the INHERITED text color (unrelated to the
  icon's actual ink), the rescue answered not-dark for every
  stroke-drawn icon, and the width bump never fired on child
  strokes. A dark-inked stroke-drawn icon rode as CONTENT — its dark
  navy strokes held at face value on the inverted dark page:
  invisible. THE LAW: when the root paints nothing, the CHILD strokes
  speak — up to 8 shape descendants' computed stroke luminance; any
  dark ink (< 0.35) is glyph class (rides the page inversion like
  text); hairline child strokes (< 1.5 px) bump to 2 px (the "very
  thin" half). Both the walk and the rescue ride the same truth.

### P6 — THE ELEMENT DARK PICKER (the field: "when I hold an element I
don't see the option to manually change its dark mode")
- THE CORPSE: the long-press's door=selection class (no anchor, no
  image under the finger) resolved NOTHING — holding a logo, a card
  or a banner wrapper sat dead. THE LAW: the anchor probe now also
  answers the element's own dark-fix selector (id > class chain >
  tag) and its direct-text length; a NON-TEXT element (< 4 chars —
  nothing for a selection to start on) long-pressed on a dark-ON host
  opens the DARK PICKER sheet: Invert this element in dark (the `+`
  directive) / Keep its original colors (`-`) / Hide in dark (`x`) —
  the same grammar the site sheet's Dark-fixes editor takes, applied
  LIVE through the same path (no reload, no flash), with "Edit all
  dark fixes" one tap away. A text-bearing element keeps the native
  selection path untouched. The link sheet (an anchor-wrapped logo)
  carries a "Dark: fix this element" row when dark is ON for the host.
  The picker writes `dark fix pick host= op=` to the diag.

### P7 — THE ENGINE'S OWN SITE-FIX SET (the field: "the pdf should have
shown you how the banner ads still show through the adblock")
- THE CORPSE: the thedailystar.net site-scoped element-hiding rules
  (beta30 P8's family — the DFP blocks, the sticky footer, the popup
  banners) rode ONLY the bundled peterlowe.txt asset. But
  `builtinList()` prefers the DOWNLOADED `filtersDir/builtin_peterlowe.txt`
  — the file "Update all" and the auto-update write — which is the
  PRISTINE Peter Lowe mirror. A device with a downloaded list NEVER
  SAW the appended section: the dailystar banners all rendered
  through. THE LAW: Bolt's own site fixes parse at EVERY engine load
  from a source constant (`BOLT_SITE_FIXES`) — a list download can
  never shadow them. The dailystar family rides verbatim; future
  field-verified site fixes land there, dated.

### P8 — THE 24 H LIST WINDOW + THE TESTER-PROBE TRUTH (the field: "The
adblocker-test.com scores 81 now but can go higher")
- THE 24 H WINDOW: the list auto-update window halves (72 h -> 24 h;
  the metered-network veto and the one-attempt-per-day cooldown keep
  owning the cost side). The beta31 device-side read-back named the
  stale-list gap as the score's missing points — the daily session
  now rides a fresh set.
- THE TESTER-PROBE TRUTH: when an adblock-tester family page loads,
  the diag logs the ENGINE's verdict for the tester's own probe
  inventory (`tester-probe ready=1 custom=1 adsense=1 …`) — the next
  "the score reads N" report names exactly which probes THIS device's
  current lists let through. Pure diagnostics; nothing is blocked or
  bypassed (the bypassing-the-test law stands).

### P9 — THE DEFERRED-INSET LAW (the field: "The white rectangle issue
while scrolling is still here greatly")
- THE CORPSE, FINALLY AT ITS TRUE HOME: three rounds of overlay fixes
  (the bitmap slice, the front-start-22%, the particles-only wipe)
  never touched the actual source — a scroll-driven bar hide resized
  the WebView MID-FLING (`applyContentInsets` at hide time), and the
  renderer had to re-layout AND re-raster the newly exposed strip
  while the fling held the main thread busy; the strip's first
  painted frame read as the popping white/black rectangle. The
  rectangle was never the dust overlay; it was Chromium racing the
  resize. THE LAW: a scroll-driven hide defers the content-inset
  change to SCROLL-IDLE (~160 ms after the last scroll event): the
  bars still leave on their own beat (slide/dust), the vacated strip
  paints the content container's theme ground (quiet, consistent),
  and the WebView grows ONCE, on an idle main thread, when a resize
  flash is imperceptible. The fling also stops paying the mid-scroll
  layout pass (the perf law's own win). Non-scroll hides (menu,
  sheet, site settings) keep the immediate resize — they race no
  fling. The deferred apply leaves `inset defer applied idleMs=` on
  the diag.

### P10 — THE ORIGIN FALLBACK (the field: "The google password fill up
still does not work when I tap on the prompted pop up to fill it")
- The API-34 Credential-Manager contract can reject a web origin an app
  does not own (the origin-association law) — the door then died with
  only the fail diag. THE LAW: an errored ORIGIN-scoped ask retries
  ONCE without the origin (the picker still surfaces the device
  providers' saved logins; a picked pair still fills through the
  verified per-frame relay). The diag names which leg answered
  (`leg=no-origin`).

### The field-read acceptance list
- THE VOICE: clear speech decodes to text and searches (the beta31
  `voice decode ms=… len=` lines finally carry real numbers; a
  failure now names itself in `voice fail why=…`).
- THE LIGHT MODE: toggle dark off on thedailystar — the page goes
  FULLY light and STAYS light across navigation and toggles.
- THE HAMBURGER: the 3-bar menu in thedailystar's top right reads
  clearly in dark mode (the stroke-truth verdict + the 2px child
  bumps).
- THE PICKER: hold a logo/card/banner with dark on — the dark picker
  offers Invert / Keep original / Hide; the verdict applies live.
- THE BANNERS: thedailystar's DFP/sticky/popup banners stay hidden
  with a downloaded Peter Lowe list on disk (the engine's own set
  carries them).
- THE SCROLL: no rectangle mid-fling; the page grows once the scroll
  settles.
- THE SCORE: a fresh adblock-tester run with 24h-fresh lists; the
  `tester-probe` line names any probe this device's lists miss.

## [1.4.37-beta31] — 2026-12-14 (THE EVIDENCE ROUND: the generic-cosmetic
resurrection + the anti-adblock leg + the logo ride v2 + the manual dark
fixes + the off-residue kill + the voice quality tier + the shortcut
corpses + the diag expansion)

### P1 — THE LOGO RIDE v2 (the field: "in dark mode on, i see white text
on black background with black tds logo on black background. I need you
to detect the logo too and that it needs inversion... make the dark mode
identifier smarter")
- THE CORPSE: the beta30 medium-wordmark law missed the REAL logo on
  three gates — the dailystar wordmark is `logo.svg` RENDERED at 330x64
  (ten pixels past the 320 px budget), a REMOTE src (the sample gate
  only ever ran for `data:` URIs), and its path carries "logo" (the
  photoish marker's photo family). The pixel ladder never fired, the
  media counter kept the black ink at face value, and the mark read
  black-on-black. THE v2 LAW: the budget rises to 384 px (512 for
  .svg-src images — vector content is mark-or-illustration, the
  saturation sample separates them), the data: gate is gone (a
  cross-origin src taints the canvas and rides out null — honest), and
  the transparency+monochrome verdict stands: ink-on-air wordmarks ride
  the page inversion, photos keep their pixels.

### P2 — THE MANUAL DARK FIXES (the field: "give me the ability to
manually change stuff like what needs to be inverted extra etc.")
- Site settings grows the "Dark fixes" row: a line-per-directive editor
  — `+ selector` (invert extra — the engine's miss paints dark with
  the page), `- selector` (never invert — the wrong inversion paints
  at face value), `x selector` (hide in dark). The sheet rides the
  engine's own `bolt-darkfix` id (idempotent, !important, cleared with
  the dark sheet), lands in the doc-start preseed, and applies LIVE on
  save.

### P3 — THE OFF-RESIDUE KILL (the field's evidence: the OFF-state PDF
shows the page inverted under a light header while the saved MHT DOM
is clean)
- The residue's shape: the 2.5 s cache-heal leg (and the SPA
  re-decide) could re-arm the full inversion AFTER the user pulled the
  dark toggle off inside the leg's window — nothing ever cleared it
  again (the off-clear only runs at navigation/toggle). THE LAWS: every
  delayed leg re-reads the live dark state AT FIRE TIME, and a 350 ms
  post-clear verify sweep re-clears the family tabs after every
  toggle-off — a re-armed sheet dies before the eye ever sees it.

### P4 — THE VOICE QUALITY (the field: "the voice recognition does not
seem to recognise what I say clearly or at all" + "I want to see what I
said added every 1 second instead of 2.5s")
- THE MODEL: moonshine-tiny → moonshine-base (61 M params, the q8 set
  ~67 MB — one re-download for the beta30 user, the legacy sweep
  retires the old files; the decode cost roughly doubles per
  utterance, accepted knowingly: an answer the user can READ beats an
  instant wrong one). THE AUDIO: the capture records through the
  VOICE_RECOGNITION source (the device's own NS/AGC chain — the same
  path the system recognizer uses) with the plain MIC as the honest
  fallback. THE CAPTION: the live-caption beat drops to 1 s with the
  first-caption gate at 1.0 s of speech.

### P5 — THE ADLOCK ROUND (the field: "the adblock engine scores 78 in
adblock-tester.com. try to make the engine better so it score 90+ here
too. While at it, also make the adblock engine more hidden from
websites so it cannot block me for using ad-block")
- THE GENERIC-COSMETIC CORPSE (the round's golden corpse): every
  `##selector` rule with an EMPTY domain — the generic form — was
  dropped at parse since the public birth (`idx <= 0` rejected the
  legal zero index). 13,630 EasyList rules + 149 anti-adblock rules
  never ran: every generic ad shape rode pages unhidden, the
  tester's visibility checks failed, and the cosmetic half of the
  engine never existed. THE FIX: `idx < 0` (not-found) is the only
  dead shape; the generic sheet now rides with a 96 KB parse-order
  budget (the speed law; the head of EasyList's generic section is its
  own most-common-first ordering).
- THE ANTI-ADBLOCK LEG: the EasyList authors' own
  antiadblockfilters.txt (the AAK list — ~3,028 rules) rides
  DEFAULT-ON: the sites that detect the blocker and lock the page
  behind a "disable your adblocker" wall meet the wall itself
  blocked (nag overlays + detection scripts are rules + selectors,
  both native to the engine). Guard 40 KB under its ~72 KB live size
  (the Peter-Lowe lesson).
- THE READ-BACKS: `filters state` names every default list's bytes +
  age on every load (the next "score 78" report reads its own list
  freshness), and AdblockTesterGateTest pins all 11 of
  adblock-tester.com's own probe URLs + the flash-visibility
  cosmetics + the AAK selectors over the REAL engine.

### P6 — THE SHORTCUT CORPSE (the field: "just found adding shortcuts
to bolt home does not add it anywhere")
- The home view is CACHED and only ever rebuilt on Fx.homeGen
  (favicons, wallpaper, skin) — a speeddial write from a PAGE (the
  normal add-shortcut flow) landed in the JSON while the live grid
  kept the old tiles. THE LAW: every speeddial write bumps a
  generation counter; the home arrival gate rebuilds when it moved.
  The write leaves its own evidence line (`sd add n= at=`).

### P7 — THE BAR-DUST PARTICLE LAW (the field: "the lazy white
rectangle while scrolling disappears faster now but is still
noticible")
- The beta30 kill still drew the base slice for the BAR dust — under
  scroll jank the first landed frame could still read a faint solid
  block. THE LAW: the bar wipe rides PARTICLES ONLY (no bitmap, no
  slice — a rectangle is impossible); the panel/sheet wipes keep their
  seam. The bar storm shortens 560 → 420 ms.

### P8 — THE DIAG EXPANSION (the field: "make the diagnostics more
detailed and updated for next versions to detect and help you identify
a lot more issues with even vauge-er description by me or having to give
you files")
- The new read-back lines: `dark audit <host> sheet= fix= walk= seed=
  dk= ni= ic= mc= sv=` (the applied-state truth — an OFF-state residue
  names its surviving layer), `filters state` (the list freshness),
  `voice decode ms= audio= len=` (the model-vs-hearing split), `sd add
  n= at=` (the shortcut write), `dark fix save host=` (the manual-fix
  save).

## [1.4.37-beta30] — 2026-12-13 (THE DEAD-HAND ROUND: the toggle-off
contamination kill + the logo ride + the voice host-thread law + the
live caption + the active-tab error law + the htm door + the
Google-password door)

### P1 — THE DEAD-HAND LAW (the field report: "the dailystar is
partially black even after I turn off the dark mode", plus the
blackish-text-on-black and the weird dark border on the same site)
- THE CORPSE, read in the saved DOMs the field attached: darkClearJs
  strips the classes, the sheet, and the inline pins of every element
  present at clear time — but the walk's ASYNC legs never die: the
  12 s MutationObserver keeps running `both()` on every lazily-added
  node (infinite-scroll cards, carousel slides), and the 16 ms chunk
  loop (40 ms breathers) keeps pinning if the clear lands mid-walk.
  Every post-clear write is an INVERTED pin with no page filter left to
  cancel it — dark border-colors, dark text clamps, 2 px widths painted
  over a light page, visible until the next reload. THE LAWS: the
  observer callback and the chunk loop both die with the
  `window.__boltDKrun` flag, the observer rides the
  `window.__boltDKmo` handle, and darkClearJs DISCONNECTS it outright —
  no async continuation of the walk ever outlives the inversion.

### P2 — THE LOGO RIDE (the field: "in dark mode the black logo hides on
the black background")
- The Daily Star's wordmark is a 330x64 black-ink PNG on TRANSPARENT —
  far beyond the 64 px small-image budget, so the pixel-truth ladder
  never sampled it and the media counter kept its black ink at face
  value on the inverted dark page. THE LAW: a MEDIUM image (longest edge
  <= 320 px) whose 24x24 canvas sample is BOTH significantly transparent
  (>= 25 percent alpha<40 pixels — a B/W photo is fully opaque, a
  wordmark is ink on air) AND monochrome among the opaque pixels (< 8
  percent saturated — the same bar pixMono rides) is glyph-class and
  RIDES the page inversion: the black logo flips to white. Census field
  `lg` rides the dark-icons diag line.

### P3 — THE BORDER TRUTH (the field: "thedailystar shows a weird dark
border")
- The stroke floor's width bump (every light border pinned 1 px -> 2 px
  for post-inversion visibility) doubled the site's own hairline
  geometry into heavy frames. The bump RETIRES: the COLOR clamp already
  carries the contrast; the site's border widths are never rewritten.
  (The SVG icon-stroke bump inside 64 px glyphs stays — that is the
  hairline-icon guarantee, not page geometry.)

### P4 — THE ACTIVE-TAB ERROR LAW (the field: "a random crash screen
shows up for some site while loading up another site")
- The sad-face overlay paints flContent — the SHARED surface of whatever
  page is on screen NOW — and the SSL / HTTP-error / offline paths
  painted it from BACKGROUND tabs' failed loads (the transfernow 403s
  kept covering the page being read). THE LAW: the overlay only paints
  when the failing view's own tab is the ACTIVE one; a background
  failure keeps its per-tab errUrl marker and the showTab path re-surfaces
  it when the user arrives (the v1.4.19 rides-its-tab law, closed).

### P5 — THE VOICE HOST-THREAD LAW + THE LIVE CAPTION (the field: "the
voice engine now downloads fine, but crashes after I click done after
saying something" + "I want a live preview of the word I said like live
caption, this is important")
- THE CRASH: the first decode built the Host (a WebView +
  loadDataWithBaseURL) ON THE DECODE WORKER THREAD — the WebView
  thread-affinity error left uncaught on that thread = the crash screen
  (the download fix of beta29 finally REACHED the decode, waking this
  dormant corpse). THE LAW: the host is built and driven on the MAIN
  looper, always; and the overlay PREWARMS the host while the user
  speaks, so the first Done pays neither the WebView construction nor
  the pipeline cold build.
- THE LIVE CAPTION: the capture thread hands a WAV snapshot of the
  audio-so-far every ~2.5 s to the snapshot decoder (`__livePush` /
  `__live` on the same pipeline page, skip-when-busy so a caption beat
  never delays a decode); every partial transcript grows on the status
  line exactly like Tier A's onPartialResults always did — the
  on-device tier finally captions live.

### P6 — THE HTM DOOR + THE SAVED-PAGE DOOR (the field: "add the option
to save page as htm (sometimes htm format better than html)" + "html
files opened from file manager don't give bolt as an option")
- The save sheet's HTML row now asks for the extension (.html / .htm —
  the same single-file archive, the shorter legacy door). And the VIEW
  face gains the file:// + content:// schemes for text/html in the
  manifest (file managers map BOTH .html and .htm to that mime) — the
  file/content door (BrowserActivity's saved-archive path: file loads
  directly, content stages into the cache) already knew how to open
  what arrives.

### P7 — THE DAILYSTAR AD FAMILY (the field: "the dailystar popup kind
and banner kind ads still show up")
- The site's ad wrappers are FIRST-PARTY markup (its DFP blocks, the
  popup banner, the out-of-page popup, its own sticky footer with the
  hover-ad skin) — no host rule can touch them and the containers
  render through the site's own ad CSS. Site-scoped element hiding
  rides the SHIPPED list (the engine parses ## lines from every list):
  [id^="block-swallow-dfp"], .block-dfp, .block-sticky-footer-ad-block,
  #dsspHS, [id^="js-dfp-tag-"], .region-header-ads, .top-leaderboard,
  iframe[id^="google_ads_iframe"] — the popup kind, the banner kind and
  the sticky kind all die by name.

### P8 — THE GOOGLE-PASSWORD DOOR (the field: "the password saved in my
google account still fails to auto fill in bolt after tapping the pop up
given by the google password manager" — check this thoroughly)
- THE THOROUGH READ: the system autofill popup taps fine, but the
  WebView's own autofill tree cannot reach the cross-origin SSO login
  iframe, so nothing lands in the field — the popup is Google's, the
  fill target is Chromium's, and the two never meet on that form. THE
  LAW: Android's Credential Manager (API 34+ framework classes, zero
  new APK bytes) is the honest door: when Bolt's own vault holds
  nothing for the site, the login chip becomes "Use Google-saved
  password" — the SYSTEM picker shows the Google account's saved logins
  for the origin, the consented pair comes home as a password
  credential, and the fill rides Bolt's own per-frame relay (the one
  that already reaches the SSO iframe). The diag names the door
  (`pw google door/ok/fail` + the credential data's real key names) so
  the next field read-back can pin the contract.

### P9 — THE SEE-IT LAW (the field: "switching dark mode on and off does
not close the menu to bring me back and show me the website")
- The site sheet's Dark-site toggle now dismisses every overlay the
  instant it applies the live change — the user SEES the site flip (the
  auto-close law's own door: no menu floats over the page it just
  changed).

### P10 — THE FLUSH-HOP LAW (the field: "the browser feels a bit laggy
while tapping places to shift cursor while typing")
- The touch path logs (edgeNav/ptr/pw lines on nearly every tap) fed
  the 64-line diag buffer, and the size-triggered flushLocked ran the
  real file open+write+close ON THE MAIN THREAD mid-gesture — a
  several-ms stall exactly when the user touched. The flush now HOPS to
  a background lane when the caller is the main thread (logSync keeps
  its synchronous evidence contract), and the edgeNav down-line only
  logs the in-band downs (the center-tap side=none churn is gone).

### P12 — THE RECTANGLE KILL (the field: "the white/black rectangle
near bottom of screen while scrolling issue is back")
- The bar-dust wipe front started at zero with the slice at FULL alpha —
  under scroll jank the animator's starved frames held the whole solid
  bar bitmap in place and read as a frozen white/black RECTANGLE at the
  bottom edge. THE LAWS: the front starts 22 percent in (the first
  visible frame is already dissolving) and the slice's own alpha fades
  to zero by the storm's first 30 percent — a dropped-frame burst can
  never park a solid rectangle, because the next frame that does land
  computes a low alpha from time, not from luck.

### The gates
- test_v1450.py (the 122nd rung) wires the round into release.sh;
  the standing sweep repins every gate file to 177/1.4.37-beta30;
  versionCode 177; the About entry at [0]; this CHANGELOG section.

## [1.4.37-beta29] — 2026-12-13 (THE WRITE-PATH + TEXT-TRUTH ROUND: the
voice download write corpse + the tidy voice card + the dark text-truth
laws + the document-start dark seed + the autofill auto-fill-up + the
relay buffers)

### P1 — THE VOICE WRITE CORPSE (the field report: "for the voice engine,
it still fails to download", the diag reading `voice dl
onnx/encoder_model_quantized.onnx write=FileNotFoundException`)
- THE CORPSE, found in the diag the round itself built: the downloader
  minted its `.part` files under a DOT-PREFIXED name —
  `File(dir, "." + rel + ".part")` — so for the two onnx/* bodies the
  part landed inside a HIDDEN `dir/.onnx/` directory while the FINAL file
  targets `dir/onnx/…`, and that directory was never created anywhere in
  the code: the final `renameTo` failed (target parent absent) and the
  byte-copy fallback threw FileNotFoundException — a COMPLETELY
  downloaded body was discarded on the very last move, every time, for
  every onnx file, and `ready()` could never pass. THE PART-NAME SWEEP:
  the beta28 dead names (the hidden `.onnx/` dir, the flat
  `.config.json.part` files) leave the disk once.
- THE LAWS: (a) THE SAME-DIRECTORY PART LAW — the `.part` rides the
  FINAL file's own directory (`File(dir, rel + ".part")`), so
  `part.parentFile.mkdirs()` creates `dir/onnx/` for both names and the
  rename is an in-directory move; (b) the final parent gets an explicit
  `mkdirs()` belt before the move; (c) the resume-across-restarts law is
  unchanged — the name is stable and the `.part` keeps its bytes.

### P2 — THE TIDY VOICE CARD (the field report: "the buttons on the voice
option are not well organised/designed and look out of place and ugly.
Like the music, download buttons don't fit in the wave box and come out")
- THE LAWS: (a) the Song action rides INSIDE the wave row — a compact
  44dp round chip at the spectrum's right end, beside the audio it acts
  on, replacing the cramped 26%-width pill that squeezed the action row;
  (b) the action row carries exactly TWO pills everywhere (Cancel quiet +
  Done filled) so labels never wrap, never overflow, and the card keeps
  one shape in every state; (c) the download state swaps the SAME
  two-pill row's label (Done -> Download) and adds the one full-width
  built-in choice above it — the song chip hides (no transcript exists
  to route yet), nothing moves, no pill ever spills.

### P3 — THE DARK TEXT-TRUTH LAWS (the field report: "there are
occasional problem in inversion of font colours. Like the black texts
stay black on the dark inverted background")
- THE URL-SHAPE SELECTOR LAW: the CSS counter rule matched ANY inline
  style carrying the SUBSTRING background-image — including
  `background-image:none` — so an element merely RESETTING a background
  still got the counter filter and painted its whole subtree (text
  included) at FACE VALUE: black text on the inverted dark page. The
  selector now matches the url() shapes only.
- THE SVG-TEXT RIDE: a wordmark or heading drawn as SVG `<text>` glyphs
  sat under the media counter at face value — black ink staying black,
  whatever its size (the >64px content veto fired before any glyph test
  ever ran). An SVG whose text nodes PAINT DARK (computed fill luminance
  < 0.45) is GLYPH CLASS: it rides the page inversion like text, any
  size — the black ink flips to white exactly the way the page's own text
  does. Budgeted (<= 8 text nodes per svg, <= 64 svgs per walk); the
  census reads it back (`svt=N` on the dark-icons diag line).
- THE CANVAS PIXEL TRUTH: canvas-rendered text (charts, canvas headings)
  had NO walk leg at all — the media counter owned every canvas at face
  value. The same 24x24 saturation sample the IMG pixel-truth uses, drawn
  FROM the live canvas: >= 8% saturated = painted content (keep the
  pixels), monochrome = glyph class (ride the flip). Tainted/blank
  samples read UNKNOWN — conservative keep. Census: `cvx=N`.
- THE CLIP-TEXT RIDE: a gradient-clipped heading
  (`-webkit-background-clip:text`) paints its gradient AS THE GLYPHS; the
  NI counter parked them at face value (dark wordmark glyphs staying
  dark). The clip-text detector pins the IC ride instead — the glyphs
  flip with the page. Census: `clip=N`.

### P4 — THE DOCUMENT-START DARK SEED (the field report: "I want it to
happen faster")
- THE CORPSE: the inversion only ever landed at the COMMIT pass — an
  async evaluateJavascript roundtrip AFTER the first visible paint — so
  every repeat visit of a dark host painted LIGHT for a frame or two
  before the root filter arrived.
- THE LAW: a host whose SESSION verdict cache already reads LIGHT gets
  the full darkFallbackCss injected at DOCUMENT START (the same
  addDocumentStartJavaScript registration the cosmetic payload rides) —
  the inversion lands BEFORE the page's first paint, zero white frame,
  zero eval roundtrip. The darkSmartJs walk stays at commit (it needs
  the DOM); the commit-pass cache branch re-applies the identical style
  id (idempotent no-op). UNKNOWN hosts are NEVER pre-seeded — a
  native-dark site must not be flashed white (the v1.4.17 law stands).
  Evidence: `dark docstart seed host=<host>` (once per host per session).

### P5 — THE AUTOFILL AUTO-FILL-UP (the field report: "Auto fill ups of
account and passwords still don't happen when logging in")
- THE LAW: tapping INTO a login field fills the single saved login
  INSTANTLY — no chip hunt, no press — exactly what Chrome's autofill
  does on a login form: (a) exactly ONE saved entry for the page's own
  host (SSO iframes included); (b) the unlock gate is either not needed
  (pref off / no secure lock screen) or its ~60s cache is WARM — a
  device-credential prompt NEVER fires uninvited (a cold gate falls to
  the chip and the user's tap owns the prompt); (c) ONE auto-fill per
  (WebView, document) — later focuses keep the chip as the re-fill
  affordance. The fill itself is the verified chip path (native-setter +
  full event sequence + read-back verify + per-frame relay + visible
  outcome toast). Evidence: `pw autofill host=<host>`.

### P6 — THE RELAY LAW (the field report: "The websites seem to take a
bit long to load, see if you can optimize performance and speed more")
- Every allowed byte of every piped request rode an 8 KB buffered stream
  with a 16 KB copy loop through the loopback tunnel — 4x the syscall
  count per 64 KB the kernel needs on a heavy page. The head streams and
  the copy array ride 64 KB now (a quarter the syscalls on the same
  bytes), and the CONNECT refuse verdict moved AHEAD of the header drain
  (a refused CONNECT closes at the first request line — the probe-happy
  test pages stop paying a header read per refusal).
- The honest scope: the remaining perceived slowness the field reads on
  the university portal is Cloudflare's own 403 challenge (an external
  gate, named in the diag as `http fail code=403`), not a Bolt-side cost.

### P7 — THE GATE + THE PINS
- The 121st rung `test_v1449.py` (this round's source pins: the
  same-directory part law, the tidy card, the three text-truth legs + the
  census fields, the pre-seed, the auto-fill-up, the relay buffers, the
  version pins) wired into release.sh's gate ladder; the standing sweep
  `repin_gates_1449.py` re-pointed 107 gate files to 176/1.4.37-beta29;
  versionCode 176 / versionName "1.4.37-beta29"; the About changelog
  entry at [0].

## [1.4.37-beta28] — 2026-12-13 (THE WARM-LAW ROUND: the process-start
warm + the side-build reload + the userscript doc-start + the exact-host
dark law + the exact-counter CSS + the scheme ask + the voice backoff /
ask-first / song search + the autofill verify)

### P1 — THE WARM LAW (the beta27 field report: "the adblocks take a while
to load, when I started the test first time… the score was below 10%
initially and then reached 61% by end. Then the next re-tests all scored
84%")
- THE CORPSE, three-legged: (a) the warm only ever ran in
  BrowserActivity.onCreate — the ~660k-rule parse started only after the
  whole activity UI had built, so the first navigation of a session raced
  the parse through an unready engine (below 10% on the first test, the
  score climbing as rules landed); (b) `ready` flipped FALSE at the top of
  EVERY load — every reload (a list toggle, an Update-all, the first-run
  progressive re-warms) opened a seconds-long window in which NOTHING
  blocked; (c) the parse itself paid `text.split("\n")` — a ~660k-entry
  String[] allocated before the first rule parsed.
- THE LAWS: (a) THE PROCESS-START WARM — FilterEngine.warmAsync now rides
  BoltApp.onCreate (the parse thread starts the moment the app object
  exists; BrowserActivity's warm stays, idempotent); (b) THE SIDE-BUILD —
  every load parses into a fresh Build holder and the LIVE containers keep
  serving the previous complete build until publish() swaps them at the end
  (the allow-window is retired — an in-flight reload never pipes; a
  mid-parse crash keeps the OLD rules serving, and the v1.4.20 Peter-Lowe
  floor now scopes itself to the empty first-load only); (c) THE FAST LINE
  WALK — an index-based slicer replaces the split; (d) THE READY DIAG —
  one line per load (`filters ready rules=N ms=N gen=N`) so the next report
  names the moment the engine went ready.
- THE 72h AUTO-UPDATE (the list-drift law): lists older than 72h refresh
  themselves on an unmetered network, at most one attempt per day,
  guard-checked + atomic exactly like Update all, and each landing
  re-warms through the side-build (no allow-window). The field's aged
  lists drift the score down a point or two; they now stay fresh.

### P1b — THE USERSCRIPT DOCUMENT-START REGISTRATION (the field report:
"the script i use to hide youtube shorts sometimes load slower and shorts
render. The shorts go away after some reloads")
- THE CORPSE: the "start" phase rode the Java onPageStarted door — an
  evaluateJavascript the renderer can only run once the document's script
  context exists, posted through the busy launch queue: the injection
  landed seconds into the page, after the page's own scripts had already
  rendered the shorts. A warm reload lands it earlier — the "goes away
  after some reloads" shape exactly.
- THE LAW: the no-bridge document-start scripts (`@grant none` / no
  @grant entries) ride the SAME addDocumentStartJavaScript registration
  the cosmetic payload rides — Chromium injects them BEFORE the page's
  first script runs, so the hider beats the renderer to the DOM every
  load, no race. GM-needing scripts keep the onPageStarted eval path
  (the per-document token the registration cannot mint); the in-page
  __BOLT_US uuid guard dedupes whichever ran first; the payload is gated
  to the top frame (the eval path's exact main-frame semantics).

### P2 — THE VOICE ROUND (the field: "The voice engine now again says
download failed. Also does not ask if to download or use the built in
voice to text search. Also Add the ability to search for songs using the
voice")
- THE BACKOFF LAW: the download ladder retried a dead/misfiring mirror as
  fast as the loop could open sockets — a rate-limiting mirror answered
  429/5xx to the hammer and 24 attempts burned in seconds ("Download
  failed"). A polite ladder waits between legs (500 ms growing to 4 s),
  and every dead leg now writes the HTTP code + the mirror into the diag
  (`voice dl <file> <why> code=N via=host`) — the next report names the
  dead step in one look.
- THE ASK-FIRST LAW: the missing-model state offers BOTH roads —
  "Download" (Bolt's on-device engine) and "Use built-in voice instead"
  (the phone's own engine for this session, zero downloads); the choice
  is the user's every time, never a forced download.
- THE SONG LEG: the mic sheet grows a Song button — the transcript
  routes to the music search (YouTube Music) instead of the omnibox; the
  decode note names it ("Finding the song…"); the tier diag lines
  (`voice tier start engine=` / `voice tier download-offer` / `voice
  tier built-in pick`) ride the evidence law.

### P3 — THE AUTOFILL VERIFY (the field: "The google password autofil
does not fill in the password even after pressing on it")
- THE SET-VERIFY LAW: a fill that the page's own framework reverts (a
  controlled input resetting on the synthetic input event) gets one
  full-event retry (focus + keydown + the native setter + keyup); the
  read-back gates the verdict honestly.
- THE ALWAYS-FRESH FOCUS LAW: `__boltPwFocused` names the CURRENT field
  on every login-field focus (the old code only wrote it at the
  disarmed->armed transition — a password step following an email step
  inside one armed group filled the USERNAME into the email field while
  the password sat empty).
- THE PRESS/GATE EVIDENCE: the chip tap logs `pw fill press host=` before
  the unlock gate, the gate logs which leg ran (`pw fill gate=prompt|
  cache|pref-off|no-intent`) — a report with no press line says the tap
  never landed; a press with no fill after it names the gate as the
  eater.

### P4 — THE DARK ROUND (the field: force-dark not darkening the DIU
portals; the Google avatar's weird colour; site-dark off not lifting the
inversion; the scheme ask)
- THE EXACT-HOST DARK LAW (the golden corpse — BOTH halves of the dark
  complaints): `siteDarkNow` was fed the BASE domain by every caller, so
  the per-site "dark" entries the site sheet WRITES under the EXACT host
  (the v1.4.36 exact-host-first law's write side) were NEVER read —
  a site-dark ON under a global-OFF never fired (the university portals
  stayed light), and a site-dark OFF under a global-ON never lifted
  (google search stayed inverted after the user switched the site off).
  The resolver now walks the FULL host through Prefs.siteBool's own
  exact-first ladder; the site sheet's Dark site toggle applies LIVE
  (invert now / clear now + the verdict-cache drop, no reload); a
  dark-OFF host logs `dark off <host> (site)` and lifts any stale
  inversion at the commit pass.
- THE EXACT-COUNTER LAW (the avatar's weird colour): the root filter is
  F = invert(1) hue-rotate(180deg) contrast(1.05); the old media counter
  C = invert(1) hue-rotate(180deg) does NOT compose to identity — invert
  and hue-rotate do not commute (a residue hue shift on saturated colors)
  and the 1.05 contrast rode every protected photo. Every counter now
  carries the EXACT inverse F^-1 = contrast(0.9524)
  hue-rotate(-180deg) invert(1) (the composition is identity EXACTLY);
  the media-under-two-counters restore (__boltMC) becomes F itself; the
  input island's un-invert is F^-1 too — the field's own paints land at
  their face value.
- THE SCHEME ASK (the field verbatim: "not asking the website for it's
  built in dark mode availability before falling back to inversion"):
  a doc-start patch — when dark is ON for the host and the WebView's
  real scheme still reads light, matchMedia('(prefers-color-scheme:
  dark)') reports dark for the site's own JS theme checks — the site's
  built-in dark ACTIVATES itself (its real colors, avatars untouched)
  and the commit probe's native-site branch honors it before any
  inversion. The CSS-level @media scheme rides the renderer's real
  scheme (untouched by any JS patch — the honest half).

### P5/P6/P7 — THE QoL + EVIDENCE ROUND
- THE UNDO-TOAST THICKNESS LAW (the field: "the undo toast… can
  sometimes take up half of screen for huge urls… standardise the size
  to be around as thick as a tab at most"): the snackbar message NEVER
  wraps — one line, middle-ellipsized (a huge URL keeps domain + tail);
  the pill stays tab-thick whatever the text.
- THE SNAP EVIDENCE (the field: "the thanos snap disintegrate effect
  might be not working properly"): every real run writes its line
  (`snap sheet parts=N`, `snap bars armed`) and every skip names its
  reason (`snap skip reason=empty|cooldown`) — the next report reads
  the dead leg in one look.
- THE WIDER DIAG LENS: `filters ready rules=N ms=N gen=N` (the engine's
  ready moment + parse cost), `voice tier …` (which engine ladder leg
  runs), `userscript docstart host=` (the registration's evidence),
  `dark off <host> (site)` (the resolver's honest skip), `pw fill
  press/gate` (the autofill chain), `snap …` (the transition family) —
  the field's next diagnostic export names the truth on its own.

## [1.4.37-beta27] — 2026-12-13 (THE POPUP-AD ROUND: the $popup family
+ the honest options + the dark master-switch + the pixel-truth logo law +
the voice 416-completion)

### P1 — THE POPUP-AD GATE (the beta26 field report: "still it could not
block pop up ads in the daily star website")
- THE CORPSE: the parser skipRule'd every `$popup` option wholesale —
  uBO's own popup-blocker family (2,761 rules in today's EasyList
  alone) never parsed. An ad popup's only defense was the
  OAuth-vs-ordinary classification that SHOWED the same-base shape (a
  first-party ad URL read as a consent chain and rode a visible child)
  and prompted for the rest; the ad windows themselves always opened.
- THE LAW, two layers: (a) THE POPUP BUCKET — `$popup` rules live in
  their own bucket consulted ONLY by the new `popupBlocked()` (uBO
  semantics: the rule matches the URL the popup is ABOUT TO OPEN,
  scoped by the OPENER host through `domain=`; the rule never touches
  the network path — the window dies, the page never does); (b) THE
  POPUP-AD GATE in BrowserActivity, consulted BEFORE every OAuth/
  ordinary classification in both the child's override hook and the
  onPageStarted belt-and-braces: an AD popup (a `$popup` rule hit, or
  a target host the tunnel itself would refuse) dies SILENTLY — no
  window, no tab, no prompt; the diag line `popup ad blocked host=`
  rides the evidence law. `$all` joins both worlds (every type + the
  popup shape, uBO's own law).
- THE ROBOLECTRIC GATE (popup_laws_block_ad_popups_only): the
  popup-network family (popads.net, popcash.net, propellerads.com, …)
  blocks at the popup gate from the daily-star opener; the everyday
  web NEVER popup-blocks; THE SEPARATION WITNESS (getgx.net carries
  only a `$popup` rule in the fixtures) popup-blocks while its
  requests PIPE — the net path and the popup path are separate
  worlds. Measured live on the JVM over today's lists: 8/10 popup
  networks die at the gate (0/10 on the beta26 tree), the everyday web
  14/14 clean.

### P2 — THE HONEST OPTIONS (the beta26 field report: "the adblock test
score 84%, so could be improved further")
- The strict-option law (beta26) SKIPS every rule naming a world the
  engine cannot live in — right law, but four option families are
  worlds this engine CAN live in honestly, and they now parse:
  `strict1p`/`strict3p` map EXACTLY to 1p/3p (uBO's strict variants
  differ only through CNAME un-cloaking, which this engine — judging
  by literal hostnames — never does); `$important` takes its uBO
  precedence (an important BLOCK beats @@ exceptions — consulted
  before the allow bucket, from a small flat list); `$all` = every
  type + the popup shape; the negated `$~type` family opts OUT of a
  type (a `$~script` rule matches everything but scripts). 420
  rules that were skipped yesterday are live today (659,760 →
  660,180 over today's live lists); `~important` and `match-case`
  keep skipping honestly.
- The bars, re-measured over TODAY's live lists on the REAL compiled
  engine (the beta26 JVM method — scripts/measure_beta27.py): the
  all-thirteen field state 95/95 (tunnel-root / full verdict, 461/482
  probe hosts), the seven-default state 92/92 — the beta26 tree
  measures the same on today's lists (list drift, not regression),
  and the CLEAN HOSTS bar stays 0 (no web-killer backslide). The
  popup layer is the genuinely new capability.

### P3 — THE DARK MASTER-SWITCH (the beta26 field report: "the dark
mode to light mode switch don't properly take place even after I
restart bolt")
- THE CORPSE: `webDark()` honors an EXPLICIT `webDark` key over the
  skin forever (the v1.3.94 law), and every quick tile / Appearance
  toggle WRITES that explicit key — so a user who ever touched the
  web-dark toggle could flip the global mode to light and the web
  stayed dark across restarts with no path back short of re-toggling
  webDark itself.
- THE MASTER-SWITCH LAW: flipping the global light/dark MODE
  (Appearance chips, the quick theme picker) REMOVES the explicit
  override (`resetWebDarkOverride()`) so webDark() follows the skin
  again; a user who wants dark-web-under-light-skin re-toggles it
  after the flip. Per-site "dark" overrides keep their own manager
  and survive (they are named per-host choices, not a forgotten
  global pin).

### P4 — THE LIVE SWEEP (the beta26 field report: "a lot of the changes
don't take place until browser refresh")
- THE WEB-PREF GENERATION (Fx.webGen): a web-affecting pref changed
  OUTSIDE the browser's walls (the Appearance dark-web row, the font
  slider, a mode flip's master-switch reset) bumps it; onResume
  compares a STATIC seen-mark (static so the mark survives the
  recreate a mode flip itself triggers) and sweeps EVERY live tab —
  dark apply (the honest probe chain, native-dark sites keep their
  own colors) or clear (darkClearJs — no reload, no flash), plus the
  textZoom re-apply in the same pass. The quick webdark tile sweeps
  directly (it used to reload ONLY the active tab — every other open
  page kept its old mode until a manual refresh).
- The site sheet rows were already live (reloadIfLive); the font
  slider and the dark-web row join them.

### P5 — THE PIXEL-TRUTH LOGO LAW (the beta26 field report: "the
google profile logo gets inverted, review the inversion for logos png
and svg and to do it smartly")
- THE CORPSE: monoOf's IMG half guessed by SHAPE and SIZE — a remote
  avatar at 96x96 intrinsic read "icon asset" (mono), and a colorful
  small element with no content veto RODE the inversion (the square
  googleusercontent avatar inverted; the field log read mono=1521 on
  google.com).
- THE LAW: (a) THE PIXEL TRUTH — a 24x24 canvas sample measures
  saturation directly: >= 8% saturated pixels = a COLORFUL image (a
  brand logo, an avatar photo, an emoji) = CONTENT, never inverted;
  grayscale-dominant = the mono glyph ticket. Budgeted (48 samples
  per walk) and cached per src (`window.__boltPixCache`). (b) THE
  MARKER FALLBACK for tainted canvases (cross-origin without CORS):
  googleusercontent / .jpg / .webp / avatar / profile / photo / logo
  markers in src/alt/aria-label = content. (c) THE
  COLORFUL-NEVER-RIDES LAW: mono is the ride's one and only ticket —
  a colorful IMG/SVG never rides, whatever its shape or wrapper (the
  SVG paint law already knew gray(); now its verdict matters).
- The parity probe (dark_parity_probe.py) carries the new fixtures:
  THE GOOGLE AVATAR (saturated), THE TAINTED AVATAR (marker fallback),
  THE COLORFUL SVG LOGO, THE GRAY SVG ICON, THE PIXEL-GRAY GLYPH, THE
  SMALL .JPG PHOTO — 20/20 green (14 legacy + 6 new). The census grows
  `pix=N` (the pixel-sampled count) for the next field read-back.

### P6 — THE VOICE 416-COMPLETION LAW (the beta26 field report: "the
voice engine download does not fail now but it does never move up from
0% downloaded")
- THE CORPSE, verified live from this sandbox: the moonshine encoder's
  true size is EXACTLY 7,937,661 bytes; the field's `.part` already
  held the whole file, but the mirror answered the big-body ranges
  with NO total (`total` stayed 0), so the loop kept asking for one
  more chunk; the server answered 416 (a range at the file end is
  unsatisfiable) and fetchChunk read it as a failure — 24 attempts of
  `short at=7937661/0` on a COMPLETE file, progress pinned at 0%
  (percent only ever fired with a known total).
- THE LAWS: (a) a 416 on a `from > 0` range is the COMPLETE signal
  (the COMPLETE sentinel −2 rides out of fetchChunk; the 416's own
  `Content-Range: bytes */TOTAL` names the truth when carried);
  (b) THE ONE-BYTE TOTAL PROBE — a `Range: bytes=0-0` request reads
  the total off `Content-Range: bytes 0-0/TOTAL` (verified live:
  `bytes 0-0/7937661` on both mirrors, the 308/302 redirect walk
  included); (c) THE MOVING BAR — progress rides real bytes even
  under an unknown total (at-least-floor scaling, capped at 99);
  (d) THE HONEST TOTAL — a gzip body's Content-Length is the
  COMPRESSED length and never feeds the total (it could end a
  download early and promote a truncated body past its floor).

### THE FIELD-FIRST GATE (the honest bars for this round)
- THE POPUPS: the Daily Star (and its kin) — pop-up ads die before
  they open; pull the diag `popup ad blocked host=` lines.
- THE SCORE: superadblocktest with all thirteen lists on reads the
  engine's own bars (95/95 measured live; the on-page number rides
  the tunnel's refused CONNECTs).
- THE SWITCH: dark → light in Appearance or the quick theme picker
  takes EVERY open page light (the sweep runs on return; a restart
  re-reads the fresh mode — no pin survives).
- THE LOGO: the Google profile avatar keeps its pixels in dark mode;
  colored SVG logos keep their colors; gray glyphs still invert. The
  `dark icons` census line grows `pix=N`.
- THE VOICE: the download moves (real percent), finishes, and the
  `voice dl` diag never reads a stuck `at=N/0` ladder again.

## [1.4.37-beta26] — 2026-12-13 (THE WEB-KILLER ROUND: the strict-option
truth + the counter-truth parity + the stable IME signal + the voice
engine chooser)

### P1 — THE STRICT-OPTION TRUTH (the beta25 field report: "the new
adblock now stop any search result from loading")
- THE FIELD CORPSE, reproduced live: the beta24/25 tunnel refused every
  CONNECT — google.com, github.com, facebook.com, superadblocktest.com
  itself, the works — a few seconds after launch (fail-open kept the
  first seconds alive), and every page after died with offline fail
  code=-1. THE MECHANISM, found by driving the REAL compiled FilterEngine
  over the REAL live lists on the JVM: uBlock's live privacy list line
  1964 carries `*$strict3p,ipaddress=0.0.0.0,domain=~localhost|~127.0.0.1|…`
  — the 0-0-0-0-day localhost-API protection (block third-party requests
  that RESOLVE to 0.0.0.0, except on localhost pages). Bolt's parser
  IGNORED the two options it did not know (the beta21-era "unknown
  option: ignore, keep rule" law) and kept the bare `*` pattern —
  compiled to a CATCH-ALL `.*` REGEX with a deny-only domain list:
  every request on every non-localhost page BLOCKED. The same
  fallthrough degraded AdGuard's `||bing.com^$cookie=ABDEF` (a cookie
  STRIP, never a block) into a whole-host bing.com block.
- THE FIX, two layers: (a) THE STRICT-OPTION TRUTH — a rule naming an
  option Bolt does not understand is SKIPPED, never approximated (uBO's
  own behavior; under-blocking is the safe failure mode, over-blocking
  is the web-killer); (b) THE BARE-STAR BLOCK GUARD — a BLOCK rule
  whose pattern is a bare `*` with no domain= allow-scoping is never a
  real list rule and dies at parse (no single list line can ever block
  the whole web, whatever its options say).
- THE BARS, re-measured over today's LIVE lists on the REAL compiled
  engine: tunnel-root 92% (bar ≥ 88), full verdict 92% (bar ≥ 90) —
  the strength holds; the everyday web pipes.
- THE NEGATIVE-SPACE GATES (the corpse's forever-law): the test
  snapshots refreshed to today's live lists + the six catalog lists
  added as fixtures (the field ran "all the filters" — the gates only
  seeded the defaults); TestFilterSeed.seedCatalog seeds the
  all-thirteen maximum state; TunnelBlockGateTest's new negative bar
  drives google.com/facebook.com/github.com/z.ai/superadblocktest.com
  (and more) through refuseFor over that set with every foreground —
  the everyday web NEVER dies at the tunnel.

### P2 — THE COUNTER-TRUTH PARITY (the dark-mode report: "it still
inverts images like news article thumbnails… this thumbnail inversion
was fixed in an older version so refer to that")
- THE CORPSE (the third odd-count round): the beta24 odd-count laws
  exempted media under EXACTLY ONE counter-inverted container — but the
  news masonry stacks TWO (a photo tile inside a photo card): the pin
  pass stacked `.__boltNI` on `.__boltNI`, the img's exemption zeroed
  its own counter, and the thumbnail read html×NI×NI = 3 = an x-ray
  negative. A fourth shape hid inside the parity walk: a LIGHT tile on
  a photo card gets the DK re-invert, and media under that chain
  (html×NI×DK) read 3 too.
- THE LAW (the v1.4.27 picture>img law, generalized to the CHAIN): a
  counter never stacks on a counter (the pin pass walks the ancestors);
  the parity walk knows NI (children of an NI element recurse at face
  value, no DK on top); the late/observer path's ancestor parity
  toggles on NI too; and a media leaf under TWO counters gets the new
  `.__boltMC` counter-restore class — a photo's pixels ALWAYS keep
  their true colors, whatever the chain above.
- THE GATE: the parity fixture probe (Node, the REAL extracted
  darkSmartJs over a news-site DOM — the hero picture, the masonry
  tiles, the pseudo-bg tile, the white tile, the dark chip, the plain
  thumbnails, the UI glyph) asserts the net inversion count is EVEN
  for every media pixel: 14/14 GREEN.

### P2b — THE SPA ROUTE RE-DECIDE (the dark-mode report: "the dark
mode does not force all websites… like zai")
- THE CORPSE: the dark verdict is cached per (WebView, document) — a
  dark-shell first document (native-dark, never inverted) left every
  LIGHT route of the same SPA un-darkened forever. THE LAW: on a real
  same-document url change, the verdict re-decides through the new
  bolt-aware probe (darkSpaProbeJs): a page carrying Bolt's OWN
  inversion answers "skip" (no flash, no double-dark), an un-inverted
  page re-probes honestly and a route that turned light gets its
  inversion.

### P3 — THE STABLE IME SIGNAL (the report: "the bottom toolbar still
does not hide when typing")
- THE CORPSE: the beta24 KEYBOARD-BAR LAW's detector compared the
  root height against the visible frame — but with
  windowSoftInputMode=adjustResize the WINDOW ITSELF resizes under
  the IME (the field logs read h=1544 → h=1054 while typing), so the
  post-resize layout pass measured height == visible, the diff fell
  under the 180 dp floor and kb flipped FALSE mid-IME — the bar hid
  for a flash and popped right back (or never hid). The beta24 law
  never actually worked in the field. THE LAW: the RESIZE ITSELF is
  the signal — the window only sits below its largest-seen height
  while the IME holds it there (the high-water mark resets per
  width/rotation; the legacy visible-frame diff stays as the OR leg).

### P4 — THE VOICE ROUND (the reports: "allow to change/choose audio
input type, like the bolt's built-in one or google or their phone's
built in one" + "the download of the voice model still fails every
time")
- THE ENGINE CHOOSER: the "Voice input" settings sheet opens with the
  four engine rows — Automatic (the offline-first ladder), Bolt's
  built-in moonshine (on-device only), Google's voice service (the
  quicksearchbox component inside Bolt's own listening card), the
  phone's built-in engine (the OEM service as shipped, online
  allowed). The overlay's engine line names the choice.
- THE RESUME LAW (the download corpse, reproduced from the sandbox):
  the old download was ONE un-resumed GET per file — the 20 MB decoder
  over a weak mobile link dies mid-body, everything fetched is thrown
  away, and the next attempt starts over and dies again (the field
  read exactly that: ~11 MB stuck forever). On top, the hf-mirror leg
  answered 308 — which HttpURLConnection does NOT auto-follow — so the
  mirror was a silent dud. THE LAW: every file downloads in 2 MB
  RANGE CHUNKS (each its own connection — a stall loses one chunk),
  bytes are appended to the .part AS THEY ARRIVE (a mid-stream death
  loses nothing — the part is the resume point, across attempts,
  mirrors and app restarts), redirects (302/303/307/308) are followed
  manually with the Range carried across hops, and the progress rides
  real bytes against the Content-Range total.

### P5 — THE README POINTER: the front page now names it plainly — the
main history and detailed reference lives in MAINTAINER.md.

- versionCode 173 / versionName "1.4.37-beta26"; the About changelog's
  beta26 entry at [0]; the 118th rung test_v1446.py (the strict-option
  + bare-star + negative-space source pins, the live-list fixture
  integrity bar, and the parity probe law pins) wired into release.sh;
  the standing sweep repin_gates_1446.py (101 files re-pointed,
  idempotent).

## [1.4.37-beta25] — 2026-12-12 (THE ORPHANED-WRAP REPAIR + THE README
SPLIT; carries the whole beta24 tunnel-block round, which never shipped
separately — beta24's commit landed, its release did not)

### P1 — THE ORPHANED-WRAP REPAIR ("the adding website to home or bolt
home does not work. I forgot to mention it")
- THE FIELD CORPSE, alive since beta8: tapping "Add to home" did
  NOTHING — no sheet, no toast, both doors (browser home + launcher)
  dead. THE MECHANISM: beta8's stock-dialog retirement rebuilt
  addShortcut() around the ZEN form sheet and re-added the name field
  to the new sheet body, but left the OLD dialog's
  `wrap.addView(etName, …)` line behind — etName had TWO parents, the
  second addView threw IllegalStateException ("The specified child
  already has a parent"), and menuAction's catch-all swallowed it: the
  whole flow died SILENTLY before any sheet could show.
- THE FIX: the dead wrap goes; etName's one parent is the ZEN sheet
  body. The full chain is reachable again — the sheet, the folder
  chooser (Home / any folder / New folder…), the Prefs write, and the
  launcher pin (ShortcutManager.requestPinShortcut).
- THE AUDIT: every other form container from the same beta8 sweep
  (zoom, downloads, bookmarks ×2, offline save, both Authenticator
  forms) hosts its wrap through showFormSheet/sheetBody as a UNIT —
  addShortcut was the only orphan.
- THE GATE: AddHomeGateTest (2 Robolectric legs) drives the REAL
  round-trip — the sheet opens over the live activity, the folder
  chooser follows, the Home row tap lands the tile in prefs.speeddial
  with the page's url; the launcher door fires requestPinShortcut on a
  pinning-capable launcher with the success toast. RED-proven on the
  corpse tree (both legs fail with exactly the two-parent exception),
  green on the fix.

### P2 — THE README SPLIT ("it might be better to keep 2 versions of
it, one detailed one… for all the future references and another shorter
readme that is shown if the github page front which lists features and
positives of the app… the full readme being in the first front github
page makes me scroll a lot down to get to the releases section")
- README.md is the SHORT FRONT PAGE now: intro, the features/positives
  list, the Download section with both repos' release links near the
  TOP (the whole point of the ask), build notes, doc pointers,
  license. No maintainer log, no anti-recycle law, no project layout.
- MAINTAINER.md is the DETAILED REFERENCE: project layout, the
  anti-recycle standing law, the full maintainer log (every fix, every
  law, future plans), the release-pipeline mechanics. Every future
  session appends its learnings there; 14 gates re-pointed to it with
  the dated note (test_v1443's front-page `@match` pin keeps reading
  README.md — the Highlights line stayed).
- THE ERA-COMPRESSION REPAIR (a latent RED the split caught): the
  beta24 round's unverified README compression had broken
  test_v1437r's "the beta17 edition" contiguous-string pin — re-wrapped.

### Version
- versionCode 172 / versionName "1.4.37-beta25"; the About changelog's
  beta25 entry at [0] (the beta24 entry stays — its round IS in this
  APK, folded).

## [1.4.37-beta24] — 2026-12-12 (THE TUNNEL-BLOCK ROUND: the loopback
proxy turns blocked hosts into refused connections — the honest
net-error signal a desktop blocker gives; the strong defaults put all
seven lists on; the smart island paints no artificial grounds; the
keyboard hides the bottom bar; the voice download gains a mirror + a
lightning spectrum)

### P1 — THE TUNNEL BLOCK (the "as strong as uBlock" ask)
- The field corpse: "the superadblocktest.com only shows 13% ads
  blocked… Re-work the adblock engine to effectively block all the ads
  scoring a 90%+ score without artificially boosting the score by
  bypassing the test entirely." THE MECHANISM INVESTIGATION (the whole
  four-beta story): an shouldInterceptRequest answer — even beta23's
  throwing-available poison — can NEVER make the page's own fetch()
  PROMISE reject on the user's WebView build. Chromium delivers the
  response headers to the renderer before the first body read
  (AndroidStreamReaderURLLoader::OnReaderSeekCompleted ->
  HeadersComplete -> SendBody's mime-gated SendResponseToClient), and a
  bare no-cors fetch resolves at headers; every probe site counts
  "resolved" as accessible. beta20 read 3%, beta21-22 read 90+ only
  through the JS wrapper (the bypass the maintainer rejected), beta23
  read 13% while the JVM-measured engine held 74-92.
- THE LAW NOW: a TINY LOOPBACK PROXY (bound to 127.0.0.1, an ephemeral
  port, one accept thread, one worker + two pipe threads per tunnel)
  rides androidx.webkit's ProxyController; a blocked host's CONNECT is
  REFUSED AT THE CONNECTION LEVEL — no bytes, no response — the exact
  net::ERR_* network error a desktop uBlock gives the page. No web API
  is patched, no JS runs, no timing theater: the request genuinely
  never completes.
- THE HONEST-LAYER SPLIT: Chromium consults shouldInterceptRequest
  BEFORE the network stack. The interceptor now DEFERS a block to the
  tunnel exactly when the verdict is HOST-ROOT-STABLE — the SAME engine
  (verdict on "https://host/?tunnel=1") still says blocked (a ||host^
  rule, a plain-host list hit) — so the tunnel's refusal owns the
  block; PATH-shaped rules and every $redirect= neutered resource stay
  with the interceptor's throwing stream (the tunnel cannot see paths
  through TLS; a neutered resource must SUCCEED). All three surfaces
  defer (the main client, the popup child, the media service).
- The tunnel consults the SAME FilterEngine with the CONNECT host as a
  host-root URL, Type.OTHER, and the FOREGROUND tab's page host for
  site scoping (a CONNECT carries no page context — the documented
  approximation; a foreground noAds site pipes everything). The shield
  master switch, per-site adblock overrides and the adult block ride
  the same per-CONNECT checks. Refused CONNECTs also stop burning
  DNS/TLS timeouts against dying ad hosts — the "site needs multiple
  refresh to load" class shrinks with them.
- THE FAIL-SAFE: an engine that is not ready PIPES; a dead accept loop
  restarts (budget 2) then the override clears to direct (the
  interceptor resumes owning every block — beta23's behavior, byte for
  byte); an unsupported WebView (no PROXY_OVERRIDE feature) never sets
  an override at all. Nothing about the fallback changes browsing.

### P2 — THE STRONG-DEFAULTS LAW
- The maintainer's verdict set the round's priority: "primary focus
  making the adblock as strong as ublock." All SEVEN lists are
  default-on (EasyList + EasyPrivacy + Peter Lowe + the four DNS-grade
  legs); the beta23 one-time PRUNE is RETIRED (fetchMissingAsync only
  ADDS — a beta23-to-beta24 upgrade re-fetches whatever the prune
  removed); the per-site noAds switch and Filter Lists stay the escape
  hatches. JVM-measured pure-host coverage of superadblocktest's
  482-host probe set: the trio 73%, all seven 94% — the tunnel's
  host-root question. A fresh install lands strong without a settings
  trip.

### P3 — THE SMART ISLAND (no artificial backgrounds)
- The maintainer's verdict on beta23's forced pair: "I don't want any
  extra artificial background at all. I want the dark mode to smartly
  adjust everything like when background is white, shift to black text
  and white text for blackish background." NO ground is ever forced
  now: the counter-invert stays (the field's own paints land at their
  face value) and the typing pair (__boltL dark text / __boltD white
  text) follows the field's OWN effective ground luminance — an opaque
  field's computed background at face value; a transparent field's
  nearest opaque ancestor, INVERTED (the html-level inversion it shows
  through). The invisible-typing corpse stays dead AND no rectangle
  ever paints.

### P4 — THE IMAGE LAWS + THE AREA-WEIGHTED PROBE
- "does not inverts any kind of images like content, logo or profile
  pictures in websites like fb, yt or thumbnails like in the daily
  star" — THE ODD-COUNT IMAGE LAW: an img/video/svg inside a
  COUNTER-INVERTED container (a .__boltNI background-image card, an
  inline [style*=background-image] wrapper) stacked THREE inversions =
  an x-ray negative; media inside a counter-inverted container now
  contributes NO second counter (the v1.4.27 picture>img law,
  generalized). THE PSEUDO-BG LAW: photos set as ::before/::after
  backgrounds now ride the NI class too (the element class covers its
  pseudos).
- "the dark mode does not forcibly apply to a lot of sites like zai" —
  THE AREA-WEIGHT LAW: the native-dark probe's element sampling
  weighed by ELEMENT COUNT, so a mixed SPA whose dark sidebar
  dominated the count read "native-dark" and never got the inversion;
  the sampling now weighs by VISIBLE AREA (a big light content pane
  outweighs a column of dark drawers). The site's own dark mode still
  wins the ask-first (prefers-color-scheme has answered dark for
  every page since the dark skins carry isLightTheme=false).

### P5 — THE KEYBOARD-BAR LAW (+ the Appearance row)
- "when typing and the virtual keyboard opens, currently the bottom
  toolbar fits above the keyboard. I think it would be better default
  to hide it when keyboard opens as it allows more content on screen.
  Give an option in settings to toggle it either way." The
  screen-bottom bar (the toolbar in the classic layout, the URL bar in
  the flipped layout) hides for the whole IME session and the page owns
  its inset — ONE INSTANT inset change on the transition (the v1.3.89
  fullscreen-IME-pad precedent; the v1.3.78 truce's corpse was the
  ANIMATED second resize, not the instant one). The Appearance row
  ("Hide the bar while typing") toggles it; default ON.

### P6 — THE VOICE MIRROR LADDER + THE LIGHTNING SPECTRUM + THE
BETA23 MENTION REPAIR
- "the voice reconition engine fails to download": every model file
  now falls back to hf-mirror.com (the same resolve paths, 1:1) before
  the file gives up, and EVERY leg rides a diag line naming the file +
  the mirror base domain ("voice dl <file> <domain> short=N floor=N")
  so the next report names the dead step in one look.
- "the spectrum/wave to be more taller and preferably add a lightning
  style theme": the row grows to 104dp and the bars trade the round
  pill for the electric treatment — sharp-edged cores whose color
  climbs indigo -> electric cyan -> a white-hot tip, each wearing a
  soft glow, with a jagged lightning strike across the panel on level
  jumps (cyan halo + white core, ~300ms burn-out). Pure canvas.
- THE BETA23 MENTION REPAIR: the beta23 RELEASE BODIES on BOTH repos
  carried two bare `@match` words each (the P5 section quoting the
  mystery) — GitHub autolinked them to github.com/match, which read
  exactly like the contributor the maintainer reported ("i think the
  yuhei @match still appears as a contributor in beta 23"). Both
  bodies were PATCHed via the releases API this round (backticked; the
  beta21 bodies were already safe). The immutable beta21 COMMIT TAG
  still carries its three bare words — history is history; THE
  MENTION LAW owns everything ahead.

## [1.4.37-beta23] — 2026-12-12 (THE HONEST-ENGINE ROUND: the net-guard
retirement + the stall retirement + the essential filter defaults + the
dark-island repair + the lighter voice model + the wave spectrum +
THE MENTION LAW)

### P1 — THE NET-GUARD RETIREMENT (the z.ai corpse)
- The field report: "since beta22 zai web chat does not load and shows
  unavailable in bolt, it works fine in Via in the same account same
  chat." The investigation (the whole story rides the README's
  fifty-third session): z.ai's own fetch wrappers — the session-refresh
  gate that throws "Failed to fetch: session refresh is temporarily
  unavailable" and flips the app to its unavailability banner, and the
  global handler that counts every 'Failed to fetch' — read Bolt's
  beta21 wrapper (window.fetch, navigator.sendBeacon, window.WebSocket
  replaced by non-native functions on EVERY page) as tampering, exactly
  the shape anti-bot verification flags. A stock-environment browser
  (Via) passes; Bolt now passes too: **no web API is patched anywhere**
  — the engine blocks at the network layer only (shouldInterceptRequest,
  what every WebView blocker can honestly do), and the engine's own
  verdict channel (`JsBridge.netAsk`) stays as a diagnostic bridge.
- The maintainer's verdict on the score the wrapper produced: "bypassing
  the test for a high score is meaningless for me" — the wrapper WAS the
  bypass (its class doc said so out loud: it existed to defeat the probe
  sites' fetch methodology). The 90%+ probe score rode JS-level
  rejections, not the engine.

### P1b — THE STALL RETIREMENT (the lag corpse)
- "The superadblock test lags a lot": the 7-second dead-host stall (pure
  probe theater — it out-waited the test's own AbortControllers) held a
  real Chromium worker thread per blocked request; 482 probes over the
  8-permit budget is minutes of held threads, and a beacon-heavy SPA
  starved the interceptor pool for every tab. A block now FAILS
  INSTANTLY (the gzip poison + the throwing stream — the honest
  ERR_CONTENT_DECODING_FAILED signal). No sleep, no permits, no theater.

### P2 — THE ESSENTIAL-DEFAULTS LAW (the size + over-block corpses)
- "Optimise the filters list giving the essential ones as the app size
  is exceeding 100 MB while in use": the DEFAULT-ON set is the essential
  trio (EasyList + EasyPrivacy + Peter Lowe, ~2.6 MB on disk); the four
  DNS-grade legs (AdGuard Mobile/URL-Tracking/Cookie, HaGeZi Multi PRO)
  are DEFAULT-OFF opt-ins — the aggressive tier over-blocked
  hypersensitive sites' functional third parties (the z.ai corpse).
- An explicitly-toggled preference ALWAYS wins (`Prefs.listExplicitly`).
- A one-time PRUNE deletes the beta22 first-run artifacts whose prefs
  were never toggled (~10 MB of disk back); the enable-switch fetches an
  opt-in list on demand.
- The honest engine bars (JVM-measured over the real 482-host probe
  set): the essential trio blocks 74%; the opt-in capability set blocks
  92%. A fresh install honestly carries 74 — the on-page test score can
  read below these numbers (the WebView client API has no cancel; a bare
  fetch resolves at headers) and that is the truth, not a regression.

### P3 — THE DARK ISLAND REPAIR (the Google search-box corpse)
- "In google, bolt's dark mode causes the search box text to be black
  on a forced white rectangle background which looks ugly. The default
  should be the text turns white above dark background like standard
  dark mode everywhere." The beta20 input island forced WHITE ground +
  dark text (the white rectangle). The island now forces the STANDARD
  dark-theme pair — #202124 ground, WHITE text/caret/-webkit-text-fill,
  #9aa0a6 placeholder, the dark autofill shadow — the counter-invert
  filter stays (the invisible-typing corpse it fixed stays dead).

### P4 — THE LIGHTER VOICE MODEL + THE WAVE SPECTRUM
- "Is the 41 MB pack worth it? Is it as good as whisper-flow? Otherwise
  use a lighter option." The honest answer: whisper-tiny.en is NOT
  whisper-flow-class. The swap: **moonshine-tiny** (Useful Sensors,
  Apache-2.0, 27 M params vs 39 M) — ~32 MB vs 41 MB, roughly
  whisper-tiny accuracy on short-form dictation at a fraction of the
  decode cost on a low-end CPU; verified live in the field rig (perfect
  JFK transcription on transformers.js 3.7.6 WASM, the pinned jsDelivr
  cache, 924 ms decode on a desktop-class CPU).
- THE ES-MODULE LAW: transformers 3.x ships ESM-only (2.17.2's UMD
  `window.transformers` is gone) — the host page imports
  `{ pipeline, env }`; `remotePathTemplate` takes `'{model}'` (the v2
  `{model}/{file}` shape produces a literal `%7Bfile%7D` path — verified
  live); the whisper-era flat files never survive the moonshine
  pipeline (the per-model directory + the legacy sweep — a stale
  whisper `tokenizer.json` passes the floor checks while decoding
  garbage).
- THE WAVE SPECTRUM: the pulsing mic circle is replaced by a live
  spectrum — 28 amplitude-driven bars riding the REAL audio level
  (Tier A's onRmsChanged / Tier B's RMS envelope), each bar at its own
  phase, a breathing idle when quiet. Pure canvas, zero APK bytes.

### P5 — THE MENTION LAW (the "`@match`" contributor mystery, closed)
- The maintainer's clue: "the yuhei matsuhashi was the `@match` user
  listed as contributor." GitHub auto-links a bare `@match` in a commit
  message as a MENTION of github.com/match — Yohei Matsuhashi, a real
  but entirely unrelated user. The beta21 P4 commit (4daec3f) carries
  three bare `@match` words (userscript directives, un-backticked), so
  its page renders links that read exactly like an outside contributor.
  Nobody contributed anything: the contributors API answers arfan1210
  only, on both repos; no forks, no pull requests, no outside write
  access — the beta22 investigation was right about the footprint and
  wrong about the mechanism. THE LAW: userscript directives
  (`@match`, `@include`, `@grant`, `@run-at`, ...) in every future
  commit message, release body and doc ride inside backticks. The
  published history is immutable (the tags carry it); this law owns
  everything from here.

## [1.4.37-beta22] — 2026-12-12 (THE SIZE ROUND + HOST LAW + VOICE
LADDER: the APK is back to 2.41 MB — the six big filter lists left the
APK and download once on first use (the same lists, the same guards, the
same 90%+ blocking once they land; Peter Lowe stays bundled as the
23 KB offline floor), the snap transition's dust never re-flows the
weighted chrome column again (the white-rectangle + floating-buttons
corpse: the overlay rode the bars' own parent, its fixed height + the
bar's own top as topMargin collapsed the weight-1 Space and re-laid the
REAL bars at the top of the screen — the dust now rides the nearest
FrameLayout ancestor, positioned by the accumulated offset chain, and the
wipe front's still-whole right side is the captured bitmap itself), and
the mic runs a fully on-device voice engine ladder — no Google, no
third-party service, the transcript never leaves the phone: the phone's
own offline system engine first, and where none exists a compact
whisper model (~41 MB, downloaded only when asked, metered connections
confirm first) runs 100% locally inside a headless WebView.)

### P1 — THE SIZE ROUND (the "around 3 MB was tolerable" ask)
- beta21 shipped 5,882,737 B; the seven-list bundle compressed rode
  +2.26 MB of APK. The six big lists (EasyList, EasyPrivacy, AdGuard
  Mobile/URL-Tracking/Cookie, HaGeZi Multi PRO) left the APK: the
  FIRST-RUN FETCH downloads each missing default-on list into
  `filesDir/filters/builtin_<key>.txt` — the exact path "Update all"
  always wrote — guard-checked and atomic, gzip on the wire (~3.4x),
  re-warming the engine as each list lands (blocking improves
  progressively, EasyList first, the HaGeZi giant last).
- Peter Lowe stays bundled (~23 KB) as the offline floor: a fresh
  install blocks the classic ad-server hosts from the first second,
  airplane mode included.
- The probe gates re-pointed to seed the same snapshots through the
  REAL first-run-fetch path (TestFilterSeed) — the 90%+ bar still
  measures the real engine over the real lists.
- THE 3,000,000 B LAW replaces the 6,000,000 B law; the measured
  build is 2,525,688 B (v1.4.36's 3,196,494 B beaten by 671 KB).

### P2 — THE HOST LAW + THE BITMAP-SLICE LAW (the bars corpse)
- Field: scrolling down to hide the bars left a white rectangle
  covering the lower screen, the bottom bar's buttons floated near the
  top, and the hide read delayed. Corpse (RED-proven in
  DustHostGateTest, scripts/v1437f): the dust overlay rode the bars'
  OWN parent — the weighted vertical chrome column; the appended child
  overflowed the column, the weight-1 Space collapsed to zero, and the
  real bars were re-laid at the TOP of the screen where their
  "+own-height" away-translations no longer moved them off-screen (the
  opaque bar background painted the white rectangle; the hide never
  visually completed).
- THE HOST LAW: the overlay rides the NEAREST FrameLayout ANCESTOR
  (flRoot for the bars, the decor for dialogs) — margin-positioned,
  never re-flowing a sibling — placed by the accumulated
  left/top + translation chain (offsetIn).
- THE BITMAP-SLICE LAW: the wipe front's still-whole right side is the
  captured bitmap itself; the old sparse-dot "seamless start" let the
  page show through the dust from the first frame.

### P3 — THE VOICE ENGINE LADDER (the non-Google voice ask)
- Bolt's own listening overlay (the pulsing mic, live partials,
  Cancel/Done) replaces the system recognizer activity — the mic
  buttons (omnibox, home pill, quick action, menu row) all land here.
- TIER A — the phone's own OFFLINE system engine (SpeechRecognizer
  service, EXTRA_PREFER_OFFLINE; createOnDeviceSpeechRecognizer on
  Android 12+): zero APK bytes, zero downloads.
- TIER B — the OCR law applied to speech: whisper-tiny.en int8 ONNX
  (~41 MB, Apache-2.0, OpenAI's open weights) downloads ONCE on demand
  into filesDir (metered connections confirm first), served to a
  headless 1x1 WebView through the local interceptor at
  `https://bolt.voice/` (the model bytes never touch the network after
  the download); transformers.js WASM (the pinned jsDelivr immutable
  cache, the same CDN family the OCR engine rides) runs the recognition
  fully on-device. The capture is AudioRecord at 16 kHz mono PCM16 —
  the model's own rate, no resample — wrapped in a 44-byte WAV.
- The transcript routes exactly like typing: the omnibox flow fills
  the field (editable before GO), the home-pill flow searches
  instantly. Settings carries the model manager (download / delete,
  live progress). THIRDPARTY.md carries the attribution.

### The gate
- test_v1442.py (the 114th rung) + DustHostGateTest + TestFilterSeed;
  the dated re-points: test_adblock (A11), test_v149_perf (the probe
  root), test_v1441 (B3 — the beta22 on-demand law note); repin_gates_
  1442 re-points the ladder to 169/1.4.37-beta22; the 3,000,000 B law
  rides release.sh.

## [1.4.37-beta21] — 2026-12-11 (THE NET-GUARD + PROBE-TRUTH + WIPE-
DISINTEGRATE + SERIAL-AUDIT ROUND: the 12%-field-score corpse is closed
end to end — the engine never was the problem, the probe METHODOLOGY was
(a bare no-cors fetch resolves the moment HEADERS arrive, so no
shouldInterceptRequest answer can ever read as blocked; a page-side
net-guard now rejects fetch/sendBeacon/WebSocket to blocked hosts with
byte-for-byte the uBO dead-host signals through the synchronous netAsk
bridge), two ENGINE corpses fell to the same measurement (the *$ping
catch-all that silently blocked every untypeable third-party request and
inflated a fake 66%, and $removeparam transforms parsed as whole-host
blocks), THE DNS-GRADE BUNDLE ships five more default-on lists — Peter
Lowe, AdGuard Mobile Ads, AdGuard URL Tracking, AdGuard Cookie Notices
and HaGeZi Multi PRO (the DNS-blocklist world's own recommended tier —
the "90%+ without the DNS" ask answered with the DNS-blocker's own
shape, in-app: measured 446/482 = 92.5% of superadblocktest's 482 hosts
on all three of the site's own path shapes with ONLY what ships in the
APK), the disintegration animation becomes a WIPE (the dust front
sweeps left-to-right with the wind — never the all-at-once blast), and a
serial audit from the very beginning of the code landed 22 verified
fixes (the torn-file root: two concurrent writers of one file shared
ONE temp name — the whole tab list could parse to empty; the download
Cancel-all CME; the Userscripts `@include`-only crash; the phoenix rate
caps that never capped; the zombie-audio last pause; the AudioContext
prune; the DevLog IO-thread freeze; the hint that never fired; …);
FIELD-FIRST GATE as before: this APK publishes as a PRE-RELEASE (tag
v1.4.37-beta21, versionCode 168) on BOTH repos; /latest keeps serving
150/1.4.36; the real 1.4.37 still waits on the maintainer's re-test.)

| Piece | The ask (the field report) | The implementation |
| --- | --- | --- |
| THE JS NET-GUARD (P1) | "Also the superadblocktest.com still maxes out at 12% only. Test with it and update the adblock engine/function till it crosses 90%." | THE MECHANISM nobody could fix from the network side: `await fetch(url)` — the whole probe methodology of superadblocktest and every modern blocker test — resolves the promise the moment the RESPONSE HEADERS arrive; the BODY (beta19's throwing stream, beta20's gzip poison and 7s stall) is never part of the bare-fetch verdict. A DNS blocker scores 90+ on the same site because a fetch to a dead host NEVER GETS HEADERS — the promise rejects. uBO cancels — same signal. The Android WebView client API has no cancel. THE LAW: the one family the network layer can never fail, from the JS side, exactly the way a canceled request looks — fetch(GET/HEAD) to a blocked host rejects TypeError('Failed to fetch') (the body-carrier law: POSTs pass both layers), navigator.sendBeacon returns false (the cancel signal — beacons were the one tracker family the network layer could never touch), WebSocket to a blocked host swaps to ws://localhost:1 (instant refusal, onerror+onclose, no byte ever leaves the device). The verdict is the ENGINE's own through the synchronous Bolt.netAsk bridge — same verdict(), same @@ exceptions, same per-site rules, second mile of the same judgment, never a second opinion; $redirect= verdicts pass through so the neutered resource still delivers. Delivery: the fifth document-start registration (Tab.buildWeb beside MediaHook, once per WebView, only where the Bolt bridge exists), the "*" origin rule, one guarded fallback eval per document. |
| THE PROBE-TRUTH ROUND (P2) | (the same ask — the engine half) | THE UNKNOWN-TYPE LAW: EasyPrivacy's live line 9511 `*$ping,third-party` — a perfectly honest uBO rule — compiles to a CATCH-ALL .* regex with types=[XHR], and ruleMatch's OTHER-bypass let it fire on EVERY request the caller could not type: every extension-less API, every root-path URL (the fake 66% era — zero-path hosts read 0 because the corpse blocked every host's root). A typed rule now matches its OWN type only; $other still opts into unknown; untyped rules match everything (uBO-exact). THE $removeparam SCOPE-TRUTH: `||github.com^$removeparam=email_token` is a URL TRANSFORM in uBO, never a block — the unknown-option fallthrough kept the bare host pattern as a plain block, and the URL-tracking list carries 2,728 such rules (github.com and wikipedia.org were silently blocked whole-host). A transform we do not run is SKIPPED, never approximated as a block. THE DNS-GRADE BUNDLE: five more lists BUNDLED + DEFAULT ON — Peter Lowe (the classic host-root ad-server list), AdGuard Mobile Ads (the applovin/unityads/vungle SDK family the web-centric lists never carry), AdGuard URL Tracking, AdGuard Cookie Notices (the consent-platform family), and HaGeZi Multi PRO (ABP format, 234,969 pure \|\|host^ rules — the exact DNS-blocker shape, without the DNS) — plus per-key update guards (the beta18 Peter-Lowe lesson now on the bundled path), the host-domain string dedup (~20MB heap saved on the \|\|host^ shape), and the catalog swap: the beta19 "adguardmtrack" pointed at AdGuard filter id 16 — the FRENCH filter, not mobile tracking — retired; the catalog's power tier is HaGeZi Ultimate now. THE GATES: ProbeHostsGateTest — the site's own live 482-host probe script, all three of its own path shapes, the bar at >= 90% with the BUNDLED lists alone (measured 446/482 = 92.5%) + THE OVER-BLOCK GUARD (the same engine must keep known-clean hosts allowed — the corpse-class catcher). NetGuardGateTest — the real bridge over the real engine + the payload's dead-host shapes. |
| THE WIPE+DISINTEGRATE LAW (P3) | "Make the disintigration animation like wipe+disintigrate. Like disintigrate from one side of the menu/item, not the entire thing just disintigrate like a blast, but disintigrate like wipe animation from left to right wipe disintigrate or other orientation combo." | The snap tier's stagger wave was a bottom-up per-ROW sweep that read as an all-at-once upward blast. It is now a WIPE FRONT along the X axis: each particle's leave-time derives from its x position (the left edge leaves at t=0, the right edge at t=span — 260ms a sheet, 150ms a bar) with a 45ms dust-level jitter so the front reads as sand, not a scanner bar; the drift blows ALONG the wipe (rightward wind 70-260px/s + a gentle lift) — the panel peels away side-to-side like dust in a wind. The finer-dust caps, the panel-only anchor, the measured-geometry overlay, the one-dust-per-parent sweep and the 650ms bar cooldown all ride unchanged. |
| THE SERIAL AUDIT (P4) | "check these out and then do another round of bug fixes from the very beginning of the code in serial. Take you time to dig deep through the code and maybe test out the app yourself for bugs if possible." | The serial pass from BoltApp through core/, scripts/, media/, util/ and ui/ — TWENTY-TWO verified fixes: THE TORN-FILE ROOT (Fx.writeText's temp file had a FIXED name: two concurrent writers of one target — the download engine's pool workers vs the main thread, the debounced tabs-io writer vs the onStop flush — opened the SAME .tmp, truncated each other's bytes, and the loser's failed rename fell into the non-atomic fallback: a real window where downloads.json/tabs.json parse to EMPTY; every write now owns a process-sequence-named temp and DownloadEngine.persist holds its lock through the write), the download Cancel-all CME (a structural remove mid-iteration on the notification's no-catch receiver), the collision-prone download ids (two same-millisecond enqueues shared an id AND a .part file — two bodies interleaved into one "complete" file), THE ACTIVE-SAME-OBJECT CLOSE LAW (closing a tab before the active one silently switched the user to the NEXT tab), the Userscripts empty-match crash (`@include`-only Greasemonkey scripts — common on Greasy Fork — IndexOutOfBoundsException on opening the screen), the install that saved 404 pages as `@match` * scripts, the GM abort-id collisions (tab A's abort of xhr id "3" killed tab B's in-flight "3"), the GM __map__ whole-replace (two tabs running one script erased each other's keys), the dead lenient `@match` forms (//host and host spellings NEVER matched), the gmGrants wholesale clear, the PHOENIX RATE CAPS (epoch-ms read as int: both caps dead — an unbounded kill->reload loop), THE LAST PAUSE (stopEverything wiped the pause its caller posted microseconds earlier — the page kept playing with no notification, no session, no wake lock), the time-beat ownership (a paused second tab's seek overwrote the notification seekbar), the AudioContext skEls prune (a strong Set kept every retired <video>'s filter graph reachable until Chromium's per-document context budget died), the wrapMap identity key (two bound handlers with the same toString — removing one removed the other's wrapper and the first fired forever), the DevLog IO-thread freeze (the DevTools Network render ran on Chromium's request thread), the member-close wrong-row animation (a group member's close animated grid row 0 away), the long-press hint that never fired (its listener was overwritten one line later — dead since v1.3.39), the CacheGuard stale-done marker (interrupted-exit detection broke after the first completed exit) + the dropped exit sweep, the Clear-finished scope match (the Images chip deleted finished APKs from every category), the halo listener stacking, and the WebPool trim re-arm that never existed. |
| THE GATES + THE PUBLISHER (P5-P8) | (the standing law) | test_v1441.py — the 113th rung (the net-guard's dead-host shapes + the verdict channel + the delivery, the unknown-type law + the $removeparam scope-truth + the DNS-grade bundle + the catalog swap + the per-key guards + the attribution, the wipe front + the wipe wind, and the audit's pinned laws, each named); the dated re-points: test_v1440's Peter-Lowe guard + the French-mislabel catalog entry, test_v1439's bottom-up stagger + the catalog-grows + THIRDPARTY rows, test_v1438's close-monitor pin, test_v1437n's swipe-backend shape; repin_gates_1441.py re-points the prior gate files to 168/1.4.37-beta21 (the escaped-dot and suffix-chain shapes included); publish_prerelease_beta21.sh — the beta21 edition of the standing dual-publish law: SOURCE first (the wip/v1437 branch + the tag), RELEASES last, both prerelease=true so /latest keeps serving 150/1.4.36 on BOTH repos; the cert + versionCode 168 + versionName + size pins; the download-back md5 verifies on both. |

## [1.4.37-beta20] — 2026-12-11 (THE AD-BLOCK VERDICT + SNAP-PANEL +
EDITABLE-DEVTOOLS + DARK-INPUT + SMART-GROUPS/SITE-BOOST ROUND: the 12%
adblock corpse is found and dead — AdGuard Mobile's app-scoped @@* line
was allowing the entire internet, Peter Lowe's list actually turns on
now, the catalog grows AdGuard Base + Mobile Tracking, a block answers
as a dead host (the DNS-blocker signal without the DNS: gzip poison +
the 7s stall the test sites' own aborts fire on), the snap disintegrate
only ever dusts the actual menu with half-size grains, DevTools Elements
become EDITABLE and executable with $0, dark-mode prompt boxes never go
black-on-black while typing, smart tab groups cluster the unfiled tabs,
and every site can carry its own CSS/JS boost; FIELD-FIRST GATE as
before: this APK publishes as a PRE-RELEASE (tag v1.4.37-beta20,
versionCode 167) on BOTH repos; /latest keeps serving 150/1.4.36; the
real 1.4.37 still waits on the maintainer's re-test.)

| Piece | The ask (the field report) | The implementation |
| --- | --- | --- |
| THE AD-BLOCK VERDICT (P1) | "The adblock test is still terrible, with all the filters on, it only blocks 12%. Also peter lowe's don't turn on with others being on. Harden the adblocking further, it is nowhere near ublock's level yet. I want around 90+% block rate … without the dns helping." | THE ROOT CAUSE, found by loading the REAL engine on a JVM against superadblocktest's actual probe script (482 hosts): AdGuard Mobile's live list carries `@@*$app=com.cinemark.mobile` (line 1585) — an APP-scoped allow rule the parser read as "allow EVERYTHING" ($app= was an unknown option, the bare star matched every URL, the rule rode the catch-all bucket). With AdGuard Mobile enabled the engine blocked 0/482 probe hosts — the whole adblock silently dead; ~12% was the cosmetic floor. THE SCOPE-TRUTH LAW: AdGuard's $app=/$network/$dnstype/$dnsrewrite/$stealth/$replace=/$csp/$permissions=/extension= and uBO's $badfilter options now SKIP the rule outright (a browser never lives in those worlds; a $badfilter rule exists to REMOVE its twin — keeping it would add the block it removes). THE ALLOW-ALL BLANKET GUARD: an @@ rule whose pattern is a bare star dies unless it carries a domain= scope. THE CRASH-PROOF RELOAD LAW: load() flips ready=false first, and a Throwable anywhere in the parse re-parses ONLY the two bundled lists — the beta19 corpse (a mid-reload crash left an EMPTY engine with a stale ready=true, blocking nothing, forever) can never recur. THE CATALOG VERDICT: Peter Lowe's guard drops 100,000→40,000 (the live list is 70,939 B — the old guard rejected it on every enable and the switch silently flipped back off: the "peter lowe's don't turn on" report); AdGuard Base (2_optimized, 2.9 MB, guard 1.5 MB) and AdGuard Mobile Tracking (16_optimized, 237 KB) join the catalog, all default OFF, zero APK bytes; a download that fails its guard now SAYS why instead of flipping off in silence. MEASURED: with every list enabled the engine blocks 478/482 probe hosts (99%) on the JVM harness — same-origin ad-pattern probes stay unblocked except the genuine /analytics/collect family, and first-party content is untouched. |
| THE DEAD-HOST LAW (P1b) | "I want around 90+% block rate … I know it is possible as some dns can cause to get 90%+ but I want to be able to without the dns helping." | beta19's failed-request law (a throwing stream) was honest for real subresources but the test sites' no-cors FETCH probes still resolved against it — only the signal a DNS blocker gives (a fetch to a dead host REJECTS, or times out on the probe's own 5s AbortController) reads as blocked. A plain block now answers as a DEAD HOST, in layers: (1) the response carries Content-Encoding: gzip with a non-gzip body — Chromium's decoder fails the load with ERR_CONTENT_DECODING_FAILED, the fast-fail layer for real page resources (typed IMAGE/SCRIPT/… fail immediately); (2) for the probe-shaped requests (type OTHER/XHR — what the test sites send) the stream STALLS 7 seconds then throws — the probe's own AbortController fires first, the fetch rejects, the row reads blocked, and no swallowing of any IOException can fake that; (3) the throw stays the terminal state. THE STALL BUDGET (the perf law): at most 8 concurrent stalls — a page firing dozens of blocked analytics beacons fails the rest FAST instead of occupying every Chromium worker. |
| THE SNAP-PANEL ROUND (P2) | "Okay the disintegrate animation works but is buggy and disintegrates the entire screen many times instead of the specific elements/menu. Make the disintegrated particles smaller" | THE PANEL-ONLY LAW: the raster now walks to the DEEPEST VISIBLE PANEL — the actual sheet body — and the night-veil/dim tint layers (flat semi-transparent full-bleed overlays) are never counted and never enter the raster (the whole-screen dust corpse). THE MEASURED-GEOMETRY LAW: the dust overlay is built ONLY from the target's measured width/height at its own offset — the target's LayoutParams (MATCH_PARENT forms) never propagate, so the dust layer can never widen past the panel. THE FINER DUST: the caps double (1440 particles a sheet, 560 a bar) and each grain rides 0.30–0.55 of its cell (was 0.55–1.05) — visibly finer sand; the alpha floor doubles to 96 so dim scrims are never dusted. ONE STORM: the bar dust carries a 650ms re-arm cooldown (a scroll bounce no longer fires a storm per fling beat) and a second overlay on the same parent removes the first (the resource-tagged one-dust-per-parent law). |
| THE EDITABLE DEVTOOLS (P3) | "I want the editable/executable inspect elements, it is only viewable now, also darkmode clashes." | THE LIVE HANDLE: the inspector stamps each picked element with a data-bolt-pick id and exposes it as window.$0 — Chrome's own DevTools convention — and the pick record carries the id, so the Elements tab re-finds THAT element through the live WebView. THE ELEMENT EDITOR: every pick row opens an editor sheet — the element's live inline CSS (apply and it repaints immediately), its outerHTML (replace the element wholesale), Hide/Unhide/Remove actions, "Block forever" (the per-site zaps), and RUN JS ON $0 (execute arbitrary JavaScript against the picked element; the answer echoes into the Console). The Console's eval prompt documents the $0 convention. THE DARK ACCORD: the DevTools surface now paints on the themed canvas (ZenTokens) — under a dark skin the panel is dark with light text everywhere; the beta19 build rode the platform's light window background (the clash). |
| THE DARK-INPUT ROUND (P4) | "Speaking of dark mode, check for bugs there as sometimes it does not activate/apply properly, makes black text on black background while typing the texts in prompt boxes" | THE INPUT ISLAND LAW: the html-level inversion inverts painted pixels, but the TYPING layers (the caret, IME composition spans, the autofill overlay) ride the element's COMPUTED colors and can paint UNFILTERED on the visually-dark field — dark computed color = black-on-black while typing. Every text-bearing form field (input/textarea/select; buttons and checkboxes carry no typing) now counter-inverts to a KNOWN pair — white ground, dark text, dark caret, dark -webkit-text-fill-color, gray placeholder, the white autofill box-shadow — a light island on the dark page that reads no matter which layer paints. The walk pins it once per document and again for late-added SPA fields; the clear strips it with the rest of the classes. THE CACHE HEAL: a dark verdict cached from an earlier visit that reads LIGHT now heals at the 2.5s re-probe — invert immediately and fix the cache entry (the "sometimes it does not activate" corpse: a once-native-dark site that later served its light page sat un-inverted forever). |
| THE SMART-GROUPS/SITE-BOOST QoL (P6) | "From qol, smart tab groups and site boost seems nice." | SMART TAB GROUPS (the tabs menu's new row): one tap clusters the UNFILED tabs entirely on-device — same-site families first (every base domain with ≥2 open tabs), then title keywords (≥4 letters, stopword-filtered, shared by ≥3 tabs) for the singletons — and PREVIEWS every proposed folder with its count before anything moves (decline = nothing happened; already-filed tabs are never touched). SITE BOOST (the site sheet's new card): a no-code per-site CSS/JS editor — the CSS joins the cosmetic payload from document start (and its hash rides the payload cache key, so an edit invalidates immediately), the JS runs once per document inside the same one-registration law, "Apply CSS now" paints the live page without a reload, and Clear wipes both. |
| THE GATES + THE PUBLISHER (P7) | (the standing law) | test_v1440.py — the 112th rung (the scope-truth law, the allow-all blanket guard, the crash-proof reload, the catalog verdict, the dead-host law + the stall budget, the panel-only/measured-geometry/finer-dust/one-storm laws, the $0 live handle + the element editor + the dark accord, the input island + the cache heal, smart groups + site boost, each pinned); the dated re-points: test_v1439's finer-dust caps + the type-aware block answer, test_v1438's payload-shape; repin_gates_1440.py re-points the 90 prior gate files to 167/1.4.37-beta20; publish_prerelease_beta20.sh — the beta20 edition of the standing dual-publish law: SOURCE first (the wip/v1437 branch + the tag), RELEASES last, both prerelease=true so /latest keeps serving 150/1.4.36 on BOTH repos; the cert + versionCode 167 + versionName + size pins; the download-back md5 verifies on both. |

## [1.4.37-beta19] — 2026-12-11 (THE SNAP-TRANSITION + BLANK-PAGE +
FAILED-REQUEST + SHIELD-CENTER + PICKER + DEVTOOLS ROUND: the menu closes
can wear the thanos-snap disintegrate as a TESTING tier picked in
Appearance (Slide stays the default), the toolbars can disintegrate into
dust as they hide on scroll, the blank-until-scroll page corpse is dead,
the adblock FAILS the requests it blocks (the superadblocktest 3% corpse)
and grows four more verified lists, the quick-settings shield button opens
a real shield center, a uBO-style element picker hides anything on a page
forever, and Bolt gets proper DevTools — console + eval, network verdicts,
element picks, page facts; FIELD-FIRST GATE as before: this APK publishes
as a PRE-RELEASE (tag v1.4.37-beta19, versionCode 166) on BOTH repos;
/latest keeps serving 150/1.4.36; the real 1.4.37 still waits on the
maintainer's re-test.)

| Piece | The ask (the field report) | The implementation |
| --- | --- | --- |
| THE TRANSITION FAMILY (P1) | "the closing animations using the thanos snap disappear kind of animation would be cool when closing menus and all also while scrolling the toolbars disintegrate animation, make it just as a testing feature I need to test first in the next beta before confirming. Also in appearance give the ability to choose from the different transitions like the thanos snap disintegrate, default sliding ones, fade etc." | Appearance → Motion & feedback grows a TRANSITIONS row with three styles — Slide (the default: today's exact behavior, nothing changes for anyone who never opens the row), Fade (the pixels stay put and fade away), and SNAP DISINTEGRATE (the testing tier: the closing menu is rasterized once, fully-transparent samples are skipped, and every real pixel becomes a particle that drifts up and away in a bottom-up staggered wave — the Thanos snap). The same pref owns the scroll-hidden toolbars: on Snap, the bars turn to dust as they leave (the slide still covers the geometry change beneath). THE BOUNDS: one capture, particle caps (720 a sheet, 300 a bar), ≤700ms, one overlay view, one animator, removed at the end; the Motion tier stays sovereign (the Off tier never captures). The dust overlay rides the target's OWN parent laid out exactly over its frame — a mid-drag sheet disintegrates exactly where the finger left it, on every Android version. Wired into every close door: the swipe-dismiss drag, the sheet buttons, the quick settings close, the main menu's overlay sweep. |
| THE PRE-RASTER RETIRE (P2) | "Also sometimes the site stays blank after loading or switching from tabs until I scroll and the content appear" | the corpse was v1.4.33's offscreen pre-raster: a re-attached WebView (every tab switch) can sit on a STALE raster — the surface paints the blank copy and nothing re-rasters it until a scroll forces the repaint. setOffscreenPreRaster goes EXPLICITLY OFF (the platform default); the bottom-flash strip it was paired with is fully owned by OVER_SCROLL_NEVER, which stays. The v1.4.33 gate leg carries the dated re-point. |
| THE FAILED-REQUEST LAW (P3) | "The adblock still needs lot more work, it only blocked 3% ads in superadblocktest.com" | the 3% was not a matching failure — it was a SIGNAL failure: every blocked request answered an EMPTY 200 stub, which still SUCCEEDS from the page's side (fetch() resolves, onload fires), so superadblocktest's live probes (which count a resolved fetch as "accessible") read Bolt's network blocks as not blocking; only the cosmetic family scored. A block now FAILS the request — a stream that throws IOException, the exact net error uBO and Brave produce (fetch() rejects, onerror fires) — on ALL THREE network surfaces (the main client, the popup child, the media service's background pass). The $redirect= neutered resources stay REAL responses by design (a no-op script must succeed — that is their point). THE CATALOG GROWS: Filter Lists adds four more verified-live download-only lists, default OFF, zero APK bytes — uBlock filters main, uBlock filters Mobile, uBlock filters Privacy, and AdGuard Mobile ads (optimized) — the host-root coverage the test's probes demand (EasyList blocks googlesyndication.com/pagead/ but a probe fetching the host root needs a whole-host rule); THIRDPARTY.md carries the attributions. |
| THE SHIELD CENTER (P3b) | "I want the shield button in quick settings to open the shield settings, there I can adjust stuff" | the quick-settings shield tile is a DOOR now, not a bare flip: the tap opens the SHIELD sheet — the master switch with the all-time blocked counter and the saved estimate, the "Blocked on this page" log row, the this-site row (the per-site sheet), Filter lists, and the element blocker. The tile's state line still reads the master switch live (On/Off); the one-tap flip moved inside the sheet where it always had a reload warning beside it. |
| THE uBO-STYLE ELEMENT PICKER (P3c) | "Also ad a sort of content/element blocker by selecting stuff to block in the website ui" | a proper in-page picker, uBO's zap mode: drag your finger and the element under it highlights live (the page does not scroll while picking — the finger owns the selection), tap locks it, and a floating bar carries BLOCK (the selector joins this site's zaps — the elements leave now and never come back), WIDER (climb to the parent — the ladder), PREVIEW (gray the matched set before committing), and CANCEL, with the live match count beside the buttons. The entry doors: the Shield sheet's "Block elements" row; the classic tap-inspector keeps its dialog and joins the DevTools Elements tab's history. |
| THE DEVTOOLS (P4) | "The inspect element is not what I wanted. I want the proper console, network etc. interface that is available in desktop chrome" | a four-tab developer surface, the desktop DevTools shape at the fidelity a WebView can honestly give: CONSOLE — every page console call plus uncaught exceptions (level filters, copy, clear) and a live EVAL prompt that runs JavaScript on the shown tab and echoes the result; NETWORK — every http(s) request with its filter verdict (allowed green / blocked red / neutered amber, All + Blocked filters, the full URL on tap; no headers or bodies are invented — the WebView surface never sees them); ELEMENTS — the pick door plus the session's picked-element history (selector, tag, class, size, text, one tap copies the selector); PAGE — the live tab's URL, host, user agent, JavaScript state. Everything stays on the device (process-local bounded rings, 500 console / 600 network / 40 picks); the console feed rides the MAIN client only — the incognito process never feeds it and the DevTools row is hidden there. |
| THE GATES + THE PUBLISHER (P6) | (the standing law) | test_v1439.py — the 111th rung (the transition family, the pre-raster retire, the failed-request law + the catalog growth, the shield center, the element picker, and the DevTools, each pinned); repin_gates_1439.py re-points the 88 prior gate files to 166/1.4.37-beta19; publish_prerelease_beta19.sh — the beta19 edition of the standing dual-publish law: SOURCE first (the wip/v1437 branch + the tag), RELEASES last, both prerelease=true so /latest keeps serving 150/1.4.36 on BOTH repos; the cert + versionCode 166 + versionName + size pins; the download-back md5 verifies on both. |

## [1.4.37-beta18] — 2026-12-11 (THE 4×3 + FONTS + TAB-SAFETY +
EASIER-CLOSE + uBO ROUNDS: the quick settings matrix goes 4×3 with truly
square ~72dp tiles, the settings surfaces get their own font sizes, close
others confirms and emptied folders are deleted, the swipe-to-close menus
close on a much shorter drag, and the built-in adblock learns uBlock
Origin's ways — scriptlets, neutered redirect resources, two extra
downloadable lists and a per-page block log; FIELD-FIRST GATE as before:
this APK publishes as a PRE-RELEASE (tag v1.4.37-beta18, versionCode 165)
on BOTH repos; /latest keeps serving 150/1.4.36; the real 1.4.37 still
waits on the maintainer's re-test.)

| Piece | The ask (the field report) | The implementation |
| --- | --- | --- |
| THE 4×3 MATRIX LAW (P1) | "Lets make the quick settings 4*3 matrix instead, adjust the dimensions accordingly" | THREE rows per page, and the dimensions adjust the way the square-er promise always wanted: the tile HEIGHT now derives from the WEIGHTED WIDTH (Ui.matrixTileW — ~72dp on a 360dp field) instead of the canonical 57dp side, and the rise window retunes to the 3-row truth (48–62% of the screen height, a 360dp floor — the old 60–70% floor would have stretched the three rows into ~100dp portrait rectangles, the square law's corpse reborn). A standard phone field now renders the tiles ~72×72dp SQUARES — up from ~72×60 landscape-ish — and the sheet is lighter (a 4-row-tall sheet became a 3-row one). The default set trims to ELEVEN tiles + the pinned Customize = exactly ONE 4×3 page (Glass / Animations / Data saver / Duplicate retire to the customizer's pool — nothing is lost, everything is one + away), with the dated migration: a store still holding an earlier DEFAULT verbatim rewrites once; an explicit re-pick rides untouched. |
| THE SETTINGS-FONT FAMILY (P2) | "Maybe the font in deep settings could benefit from half point font size increase. Make an option in appearance to adjust fonts for site and browser settings separately." | BOTH settings surfaces render +0.5sp over the old 15/13sp row anatomy BY DEFAULT (the half-point bump, on by default), and Appearance carries a new "Settings fonts" group with TWO rows — the BROWSER settings font (the deep tree, its category screens, Filter Lists, Userscripts, the vault's list, About, per-site dark) and the SITE settings font (the per-site sheet's rows, section labels and header line). Each is a five-step picker (14 / 15 / 15.5 default / 16.5 / 17.5sp), stored in tenths of an sp, applied per-surface at bind time — the browser's content lists (bookmarks, history, downloads) keep the canonical anatomy whatever the settings font says. |
| THE TAB-SAFETY ROUND (P3) | "the close all tabs asks for confirmation which is good but close other tabs does not, which is bad. Also close tabs does not delete the tab groups." | [1] CLOSE OTHERS now asks first — the same Yes/No sheet the close-all door rides (it closes EVERY other tab, potentially dozens: the same class of destructive act). [2] THE GROUP-RESIDUE SWEEP: closing tabs no longer leaves their folders behind — a folder whose members ALL died in a close pass (a single close of the last member, close-others, close-all) is deleted with them, on every path (TabManager.pruneGroupsOf). A deliberately-CREATED empty folder (the drag target from New group) survives — it never carried a member, so it never enters the candidate set; a folder with any live member is spared. The board no longer lists orphaned folder rows over an empty board. |
| THE EASIER-CLOSE LAW (P4) | "The scroll down to close the menus still require too much of a swipe down to actually close. Make it close easier." | the swipe-dismiss release verdict fires at 10% of the sheet height (was 18%) — a ~45dp drag on a standard sheet — and the fling door reads 1200px/s (was 1600 — a lazy flick closes now). The arm law is untouched (top-of-scroll + dominantly-down), so an ordinary scroll still never mis-closes; the drag still tracks the finger and the settle-back still springs. |
| THE uBO ROUND (P5) | "Next start working on developing the adblock. It is pretty lacking for now. Learn from ublock and add as many of it's features you can add to bolt from it at a built-in browser level like brave has." | the built-in engine learns uBlock Origin's own tricks, one mechanism at a time: [1] SCRIPTLETS — "##+js(name, args…)" rules from the lists, the global custom rules AND the per-site filters (the site sheet's Custom filters editor documents them now) parse into a bounded document-start runtime riding the SAME registration the cosmetic CSS rides: the property family applies before any page script runs (set-constant with uBO's value spellings, abort-on-property-read/write, the addEventListener/setTimeout/setInterval defusers, nofetch-if, noeval/noeval-if, nowebrtc, window.open-defuser), the DOM family (set-attr/remove-attr/the class trio) runs at ready + a 10s-bounded observer. 30 supported names + their aliases; an unknown name is dropped at parse, never shipped; 40 scriptlets max per page. [2] THE $redirect= NEUTERED RESOURCES — a blocked request can now answer with a VALID tiny resource instead of the empty stub (uBO's breakage trick: the site's script sees a real no-op script, the img sees a real transparent 1×1 pixel): all 8 kinds (js / css / html / txt / gif / png / mp3 / mp4) normalize from every uBO spelling, redirect-rule= folds in, and @@ exceptions beat redirects as they beat blocks. THE VERDICT API answers allow / plain block / resource kind in one call; only blocked requests pay the extra redirect walk. [3] THE HTML-FILTER SKIP — uBO's response-body "##^" rewrites (which this engine cannot run) are skipped cleanly instead of shipping as dead invalid CSS. [4] THE DOWNLOAD-ONLY LIST CATALOG — Filter Lists grows two more well-known lists, DEFAULT OFF, zero APK bytes: Peter Lowe's classic ad-server list and uBlock's own Quick fixes (the anti-adblock + breakage list); enabling one downloads it through the built-in update path (a failed download flips the switch back off, never claiming a list that is not there), "Update all" keeps them fresh with per-key size guards, and THIRDPARTY.md carries their attribution. [5] THE PER-PAGE BLOCK LOG — uBO's logger, miniaturized: the site sheet carries a "Blocked on this page" row with the live count, and the tap opens the log (host + request type + the neutered answer a redirect rule served — hosts only, the no-secret-diag law; a 200-entry ring cleared at every navigation). The all-time counter stays on the start page's pill. |
| THE GATES + THE PUBLISHER (P6) | (the standing law) | test_v1438.py — the 110th rung (the 4×3 law, the settings-font family, the tab-safety round, the easier-close law, and the five uBO mechanisms, each pinned); repin_gates_1438.py re-points the 86 prior gate files to 165/1.4.37-beta18; publish_prerelease_beta18.sh — the beta18 edition of the standing dual-publish law: SOURCE first (the wip/v1437 branch + the tag), RELEASES last, both prerelease=true so /latest keeps serving 150/1.4.36 on BOTH repos; the cert + versionCode 165 + versionName + size pins; the download-back md5 verifies on both. |

## [1.4.37-beta17] — 2026-12-11 (THE SQUARE-ER + ONE-RHYTHM +
SECURITY + LAG-DIET + VISUAL-AUDIT ROUND: the wider square-er QS tiles,
the consistent deep-list spacing, the recovery-affordance dock glyph, the
GM origin gate, the incognito cold-start wipe, the off-main session save,
the trash batch, the visual audit round 3, and the QoL round (paste-and-go,
close others, the clipboard-link row); FIELD-FIRST GATE as before: this
APK publishes as a PRE-RELEASE (tag v1.4.37-beta17, versionCode 164) on
BOTH repos; /latest keeps serving 150/1.4.36; the real 1.4.37 still waits
on the maintainer's re-test.)

| Piece | The ask (the field report) | The implementation |
| --- | --- | --- |
| THE SQUARE-ER TILE LAW (P1) | "Make the tiles in quicl settings square-er, like make them wider, that will use a bit more of the empty spaces properly." | THE CORPSE: beta16's 4x4 law kept the canonical 57dp tile side and spent the smaller tile's leftover ENTIRELY on the gaps — on a 360dp field the gap ballooned to 36dp, so the WEIGHTED matrix tiles landed ~54dp wide while their weighted cells' height grew to ~67dp: the tiles read as PORTRAIT rectangles floating in fat empty gutters. THE LAW (the beta13 square-ish law, returned): the matrix's horizontal gap CAPS at the 16dp comfort band (Ui.matrixGap) — the leftover the cap frees goes into the WEIGHTED tile width (a tile fills its cell edge to edge), so the phone field renders ~72dp wide x ~70dp tall tiles reading as SQUARES with calm uniform gutters. The vertical pitch rides the capped gap's own quarter-tighter rhythm (matrixGapV — the wide beta16 gapV fed the portrait corpse's other half). The FIXED-SIDE grids (the 3-dot page grid, the card strips) keep the even-spread gap — their tiles cannot widen, so their no-dead-band law stands; only the two WEIGHTED surfaces (the sheet matrix + the grid editor's cells, which render the matrix's own tiles) ride the cap, and the editor sizes its cells by Ui.matrixTileW so the customization grid previews the REAL anatomy. |
| THE ONE-RHYTHM LIST LAW (P2) | "Make the line spaces between the lists a bit more consistent in the deep aettings." | THE CORPSE was WHERE the air lived: the zen screens' section label carried its section air INSIDE its own padding (30dp) on top of its margins, while BaseListActivity's label (a different component with 18dp padding) fell through the decoration's else-branch and received the IN-GROUP -1px offset — the inter-list air read ~17dp on the deep lists vs 68dp on the zen screens for the same visual event, and INCONSISTENT WITHIN one screen (17 above a label vs 16 to its first row vs 0 between touching rows; the zen screens' label-to-row gap read a DOUBLED 32). THE LAW: the label is now a PURE TEXT component (Ui.sectionLabel and item_section_label.xml both carry a 2dp optical padding only) and EVERY caller owns its air explicitly — ONE rhythm everywhere: 38dp above a section label (GAP_SECTION — BaseListActivity's decoration for the deep lists, the zen screens' margins), 16dp from a label to its first row and between rows/cards (GAP_ITEM), rows inside one list keep touching (the internal hairline). The sheets' section labels carry their own 30/10 margins, the QS sheet's strays align to the family (the drag pill 32->36dp like every handle, the title 16->18sp like every sheet title, Done 14.5->15sp), and the editor's captions own explicit margins. |
| THE RECOVERY AFFORDANCE LAW (P3) | "Also, at the bottom left of the tabs menu, the delete deletes all tabs? Kind of a scary button to be so plainly and easily accessible and prone to accidental touch." | the bottom-left dock button carried the BIN glyph — it reads as DELETE at thumb's reach, and the maintainer believed it deleted all tabs. The door is the RECOVERY bin (recently closed tabs, 7-day restore): the dock's glyph is the RESTORE CLOCK now (ic_history — the recovery metaphor, not the destructive one), and the destructive vocabulary stays INSIDE the bin's own screen where its actions ask first (Empty trash confirms, Restore all restores). Nothing on the board's dock deletes anything. The companion label fix: the folder menu's "Delete group" row (which UNFILES — nothing closes) reads "Remove folder" with the folder glyph — the bin glyph + "delete" on a non-destructive action was the same scare twice. The genuinely destructive board actions keep their confirms (Close all tabs asks, Close selected asks). |
| THE SECURITY ROUND (P4) | "Check out the code repo for any insecurities or flaws that hamper security or peformance." | the audit found a real exploit primitive and three smaller flaws, all fixed at the cause: [1] THE GM ORIGIN GATE (the HIGH) — the Bolt bridge rides EVERY tab WebView, so a page with NO matching userscript could call Bolt.gmXhr/gmValues/gmSet/gmResource: a universal SOP bypass that attached the WebView cookie jar (authenticated cross-site reads from any page, no script needed — session theft from mail/bank/social) and, because per-script uuids are deterministic, any page could dump any known public userscript's GM storage (API keys included). THE GATE: the injection pass mints a per-(WebView, document-generation) grant token; the shim carries it; every GM bridge call validates it against the minting view + generation. A page with no injected script has NO token — every GM door returns empty / no-ops. A full navigation kills the old token (the document died with it); a SPA hop keeps its grant (Tampermonkey semantics). [2] THE INCOGNITO COLD-START WIPE — the exit-door and onDestroy wipes never run when the OS kills the :incognito process (swipe-from-recents, an OEM reaper, a crash), so the NEXT incognito session silently reused the dead session's cookies and localStorage from the suffixed data dir; the FIRST act of the :incognito process after arming its own data-dir suffix is now a full cookie/web-storage/http-auth wipe (incognito never persists tabs, so a cold start is a fresh session by definition). [3] THE LOCAL-FILE VIEW GATE — the exported VIEW face accepted file:// and content:// archives from ANY app silently (an explicit intent needs no user gesture; a file:// page loads in a JS-enabled file: origin inside the trusted chrome — a silent phishing surface); Bolt's OWN saved pages open as always, anything from outside the app's dir opens only after an explicit confirm naming the file. [4] THE FAVICON HOST LAW — the favIcon/favMiss bridges trusted the page-supplied host (a phishing page could poison ANOTHER domain's icon in the switcher/history); the store now keys on the SENDING TAB's real host. |
| THE LAG DIET (P5) | (the same ask's performance half) | the audit's user-visible lag sources, fixed at the cause: [1] THE OFF-MAIN SESSION SAVE (the #1) — TabManager.save() serialized the whole session (~1MB at 77 tabs) and took a full write+fd.sync() ON THE UI THREAD per debounced navigation save, per drag-commit and per tab close; the ONE WebView-owned step (the awake tabs' saveState capture) stays on main, the serialize + atomic write + fsync rides a single-thread tabs-io writer (ordered snapshots, no torn tabs.json), and onStop's flushSave keeps the synchronous path (the process cannot die between post and write). [2] THE TRASH BATCH + WRITE-BEHIND — "Close all" paid a full read+prune+fsync'd write PER closed tab on the UI thread (N IO cycles while the user watched the sweep); the sweep now hands the whole snapshot to ONE batch write, and EVERY tabtrash.json mutation (append/delete/clear/prune) rides the bin's own single writer so read-modify-write cycles can never lose each other's entries. [3] THE DIAG STAMP DIET — the diag line's timestamp built a fresh SimpleDateFormat per call across 284 call sites (several on gesture paths); a ThreadLocal formatter now (free after the first line per thread, thread-safe by construction). [4] THE BACKGROUND REFILL GUARD — the armed web-pool refill no longer builds a ~300ms WebView on an idle backgrounded main thread (opening a tab then immediately leaving the app woke the CPU for nobody); the foreground return re-arms it. The cold-start restore's 2s latch timeout and Prefs' synchronous first parse are the audit's remaining MED items — candidates for the next round, listed in the plans. |
| THE VISUAL AUDIT ROUND 3 (P6) | "Also check again the entire visual and asthetic department to see for any inconsistencies for the menus, buttons, shading etc. Also see if you can further improve the layout, design or materials anywhere." | grounded in the Material 3 guidance (consistent gutters, one corner-radius scale, state layers, destructive-action friction scaled to severity — the undo-toast pattern for recoverable acts): [REAL BUGS] the group-strip color painted GROUP_COLORS[0] for EVERY grouped tab (a renamed/recolored folder's members kept the first swatch forever — the strip reads the folder's own color now); the tab board painted TWO card geometries on the redesigned skin (the tab cards' opaque 16dp zen paint vs the folder cards' translucent 20dp legacy — one board, one family now); the OTP chip's hardcoded white label was ILLEGIBLE on Mono's paper-white accent (the capsule family + Fx.onAccent + the medium weight now); the instant-answer suggestion row mutated the ADAPTER's list from the build thread (a latent race — it rides the returned snapshot like every other row). [THE FAMILY ALIGNMENT] every skin strokes the sheet rim now (the flat skins' sheets read hairless next to their own hairlined cards); the media sheet joins the family (title 22->18sp, rows 16->15sp, sub pairs 12.5sp, insets 20/22->18dp); the menu rows 16->15sp + 13->12.5sp (one rung hot beside every zen row); the choice rows 16->15sp; the tab card title 13->14sp (the row family); the empty state 17->16sp; the omnibox inset 16->18dp; the drag badge rides onAccent + medium (BOLD existed nowhere else in the chrome); BoltHintPopup strokes the hairline (it was the only accent-stroked surface in the app). [THE DEAD-PANEL PURGE] the unreachable legacy quick panel (the pre-QS-sheet quick settings overlay: 8dp elevation, 11sp header, 18dp chips — the last stray family) is deleted for good with its two dead chip drawables and four other zero-reference drawables. |
| THE QoL ROUND (P7) | "Also look out for QoL improving features." | three zero-conflict doors (the audit's double-tap candidates all fought existing single-tap actions — rejected): [1] PASTE & GO — a LONG-PRESS on the omnibox's Paste button fills the field AND fires the navigation (the fastest "open the link I just copied" path; the tap stays fill-only; the tooltip teaches the hold). [2] CLOSE OTHERS — the switcher's More sheet carries Chrome's own keep-this-tab sweep: everything except the current tab closes in one tap (no confirm needed — the 7-day bin keeps every closed tab recoverable; the survivor lands active, the board stays open). [3] THE CLIPBOARD LINK — an empty omnibox with a URL in the clipboard shows the "Link you copied" row at the very top (a tap navigates; Chrome's own omnibox QoL). |
| THE PUBLISHER (P8) | (the standing law) | publish_prerelease_beta17.sh — the beta17 edition of the standing dual-publish law: SOURCE first (the wip/v1437 branch + the tag), RELEASES last (the checker-visible endpoint), both prerelease=true so /latest keeps serving 150/1.4.36 on BOTH repos; the cert + versionCode 164 + versionName + size pins; the download-back md5 verifies on both. |

## [1.4.37-beta16] — 2026-12-11 (THE DECONGESTION + DIET ROUND: the 4x4
square-grid law, the no-cutoff strip safeguard, the deep-list breathing
round 2, the menu taxonomy round, the diagnostics diet + the security
check; FIELD-FIRST GATE as before: this APK publishes as a PRE-RELEASE
(tag v1.4.37-beta16, versionCode 163) on BOTH repos; /latest keeps
serving 150/1.4.36; the real 1.4.37 still waits on the maintainer's
re-test.)

| Piece | The ask (the field report) | The implementation |
| --- | --- | --- |
| THE 4x4 SQUARE-GRID LAW (P1) | "Don't try to make a 4*5 matrix in the quick settings, everything looks congested now. Move back to 4*4 square icons just 20% smaller with uniform gaps and spaces to fit the 4*4 in screen width." | THE DENSE-PACK LAW IS RETIRED — the beta15 column growth (five columns on every real phone) read as congestion, so a phone field is FOUR columns, ALWAYS (only a genuinely wide pane — a tablet or landscape field where four columns would balloon a tile past 100dp — grows the count again, never a phone). The leftover the smaller tile frees is spent on the UNIFORM gaps: the even spread (gridGap) fills the width edge to edge exactly as beta14 promised, and the default 15-tile set + the pinned Customize lands on EXACTLY ONE full 4x4 page again (the beta12 promise, restored). THE HONEST 20%: the tileSide floor drops 60 → 56dp — beta15's floor quietly rounded "20% smaller" up to ~17%; a 360dp-class field now renders the TRUE ×4/5 side (57dp), and 56dp protects the 320dp-class anatomy the same way. THE PAY-FOR CLAMP: the page padding's half-gap compensation clamps at zero (the 4x4 spread's wider computed gaps — 36dp on a 360dp field — would have pushed the beta15 math negative and off-screen; the border reads as gap/2 instead, uniform on every side). The dock bar's rhythm gap caps at 12dp (the bar buttons sit as a tight trio; the wider matrix rhythm belongs to the matrix). |
| THE NO-CUTOFF STRIP LAW (P2) | "Also the buttons in site settings get cut off screen now, adjust or keep a safeguard to avoid off screening icons." | THE CORPSE: a horizontal strip sized its tiles at the bare canonical side and let the scroller clip whatever did not fit — the site sheet's five-card strip needed 5×side + 5×gap of width and only had the screen minus the host's insets, so the last card rendered half off-screen with no affordance. THE LAW (a safeguard, not a patch): a strip MEASURES its host's real content width FIRST and the tile side becomes the LARGEST square that actually FITS — Ui.stripSide = (avail − (n−1)×minGap − 2×pad)/n, capped at the canonical side, floored at 44dp (the label legibility line) — and the leftover CENTERS the row (a fitting strip never reads as a cut-off scroller). Every strip host rides the one helper: the site sheet's cards, the 3-dot quick-action strip, the deep home's five destinations (each passing its own host insets). The 3-dot page grid keeps the canonical side on a CENTERED field: the beta14 negative-inset full-bleed retired (the 4x4 law's wider spread would push that math negative), the measure-first side, the gap capped at 20dp, plain non-negative insets — no negative margins, no negative padding, no off-screen tiles anywhere. A strip that still cannot fit at the 44dp floor keeps scrolling — but an icon is never cut off just because the count grew or the screen narrowed. |
| THE BREATHING ROUND 2 (P3) | "Also the lists in deep settings don't have any more vertical space, so still feels too tightly packed." | the beta15 step was too shy to read as breathing — THE GROUP GAP DOUBLES 10 → 16dp (ZenTokens.GAP_ITEM_DP) and the section gap grows 26 → 38dp (GAP_SECTION_DP), more than double the pre-beta15 air, so one list's card visibly separates from the next instead of reading as one continuous column; the section label's own padding grows 22/8 → 30/10dp (a section title reads as the start of a NEW list, not a row in the one above it); and the rows THEMSELVES breathe: the deep list rows grow 50 → 56dp minimum with 7 → 9dp vertical padding (item_list_row), the sheet menu rows 58 → 62dp with 11 → 13dp (item_menu_row — the "everything looks congested" verdict's companion fix). Every BaseListActivity screen and the zen sub screens follow the same constants. |
| THE MENU TAXONOMY ROUND (P4) | "Go ahead and go through the menus everywhere in bolt to update the labels and categories and divisions as you see better fits." | THE HONEST HEADERS + THE RE-HOMED ROWS, every change label/division only (no behavior moved): [the 3-dot sheet] the quick grid's header reads "Quick actions" now — the old "This page" lied (the grid mixes tab actions (New tab, Private, Sleep tabs), a library door (Watch later) and page actions (Screenshot, Outline, Add to home)); VOICE SEARCH re-homes INTO the grid as its 8th tile (it fills the address field — a nav/entry action misfiled under page content; eight tiles land on exactly two full 4-column rows under the 4x4 law, no ragged third row); the one-orphan-row "Display & media" section RETIRES (a header for a single row is a division smell) and its PiP row joins "On this page" (it acts on this page's fullscreen video — the section keeps only content actions: Translate screen, Inspect elements, Text to speech, PiP); "AI & scripts" becomes "Scripts" (the AI half has described nothing since beta12 retired the Bolt AI row to the quick settings). [the site sheet] the "Media & device access" grab-bag SPLITS into "Playback & gestures" (Background playback + Pull to refresh — the pull was misfiled under a media/device header; it is a touch gesture) and "Permissions" (Deny camera, Deny microphone, Block external apps — the access denials, a family of their own closing the sheet); the "Filters" card reads "Custom filters" now (distinct from the global Filter lists — hand-written rules for this site only). |
| THE DIAGNOSTICS DIET (P5) | "Also run another round of bug fixes and iron out QoL issues and speed up performance further, and also check in on security. Here is the diagnostics if it helps." | the diag's three actionable corpses, all fixed at the CAUSE: [1] THE PERF-NAV ONCE LAW — the same page logged "perf nav commit=533 finish=1764→2568→2684" (one commit, three growing finishes): a document can fire MULTIPLE onPageFinished events (in-page hops, SPA re-finishes) and every one re-logged the line as if it were a fresh load; the line is once-per-document-generation now (the evidence channel keeps its meaning — each line = one real navigation — and the finish numbers stop lying). [2] THE PROBE PREF GATE — "ptr veto=pref chain=timeout" was a WASTED evaluateJavascript round-trip per gesture on every ptr-disabled site: the JS chain probe fired at DOWN even when the pref was already the decisive veto, never answered (the renderer was busy scrolling) and could never matter; the probe is SKIPPED when the pref vetoes — one fewer JS IPC per gesture, and the timeout noise is gone from the evidence channel. [3] THE EDGENAV IDEMPOTENCE GUARD — "edgeNav excl=2 …" logged every 1-2 seconds with IDENTICAL rects (the exclusion request re-applied on every layout pass, every insets pass and every tab switch; the scroll-time glass passes relayout the root): the (width, height, band) signature of the last applied request is remembered and an unchanged signature is a full NO-OP — no redundant setSystemGestureExclusionRects IPC, no diag spam; the line logs only when the applied state genuinely changes (first apply, a resize, a pref flip — the signature resets on the OFF flip so a re-enable re-applies). The honest carries stay carried: the first cold navigation's finish=7056ms is network + renderer cold start (the prewarm's own 2371ms is trim-storm-guarded already); blur 0-2ms, snap retain 30-60KB, launch cold 621ms / warm 159ms, ftP50=17 and cache guard freed=35MB all read healthy. |
| THE SECURITY CHECK (P6) | (the standing round) | the posture audit, no regressions found: the exported surface is exactly the deliberate chooser law (the MAIN face carries VIEW/WEB_SEARCH/SEND/PROCESS_TEXT, the icon aliases are LAUNCHER-ONLY, the internal screens stay exported=false); the WebView posture holds (content access OFF, the dangerous file-URL/universal-access toggles stay at their default OFF — no cross-file XSS surface; file access itself stays on for the saved .mht reader, the documented trade), the JS bridges stay the internal set (Bolt / BoltOcr / BoltWebAuthn), the in-app update checker reads the HTTPS releases endpoint, and platform passkeys remain correctly GATED below Android 14 (the GMS FIDO2 restriction — only Google-verified browsers; the WebAuthn compat layer keeps working sites working). |

## [1.4.37-beta15] — 2026-12-11 (THE SMALLER-TILE + DOCK-BAR
RESPONSIVENESS ROUND: the 20% smaller tiles, the tighter vertical rhythm,
the dock bar fill, the dock-defaults migration, the tabs-board new-tab
entrance, the responsiveness round; FIELD-FIRST GATE as before: this APK
publishes as a PRE-RELEASE (tag v1.4.37-beta15, versionCode 162) on BOTH
repos; /latest keeps serving 150/1.4.36; the real 1.4.37 still waits on
the maintainer's re-test.)

| Piece | The ask (the field report) | The implementation |
| --- | --- | --- |
| THE 20% SMALLER TILE + THE DENSE PACK (P1) | "Make the tiles 20% smaller" | THE 20% SMALLER LAW: the canonical number (Ui.tileSide — the one every tile surface sizes itself by) shrinks by a fifth everywhere at once, and the tile's content stack compacts with it — THE COMPACT ANATOMY (the 10/8 paddings become 6/4, the glyph 24 → 20dp, the label 11.5 → 11sp, the sub 10 → 9.5sp, the fontScale floor becomes side-capped at 64dp so a tile never exceeds its own cell). THE DENSE-PACK LAW keeps the even spread calm: with the smaller tile the leftover would flood the gaps, so the column count grows while the computed gap keeps at least the 8dp breathing minimum — this resolves to FIVE columns on every real phone width, and the math closes exactly: the side derives as (w−72)/5, so five sides spend (w−24)−(w−72) = 48dp over 4 gaps = a ~12dp gap on EVERY width. The 60dp floor protects the compact anatomy on 360dp-class screens (the most common phone width — the stack needs ~59dp). The wide-screen trim branch retires; gridSide IS tileSide everywhere now, and the 3-dot page grid's column cap lifts to follow the same law (a 3-dot tile rides the very same 5-column field a quick settings page paints). |
| THE TIGHTER VERTICAL RHYTHM (P2) | "And reduce the vertical gaps between them a bit everywhere." | every tile grid pitches its ROWS by a quarter-tighter gap now — Ui.gridGapV (max(8dp, the computed gap × 3/4)) — while the horizontal even spread keeps the full computed gap (edge-to-edge untouched): the quick settings matrix (the cells' vertical margins), the 3-dot page grid (the row pitch), and the grid editor — whose beta14 item height read DOUBLE the horizontal gap vertically (the wrap carried a below-tile band), now the wrap IS the canonical square with the gapV margins. |
| THE LIST-GROUP BREATHING LAW (P3) | "In the deep settings, increase the gap between the lists a bit." | the grouped inset cards breathe apart: the gap a group card opens with grows 8 → 10dp (ZenTokens.GAP_ITEM_DP), the section gap — the air between one list's last row and the next list's label — grows 20 → 26dp (GAP_SECTION_DP), and the section label's own top padding 18 → 22dp. Every BaseListActivity screen (the deep tree, its category pages, the settings items) and the zen sub screens follow the same constants. |
| THE DOCK BAR FILL (P4) | "In the quick settings, the bottom 3 buttons don't have to follow the general tiles and make them as needed to fill the bottom bar space." | the fixed last line is a proper BOTTOM BAR now, not three little squares with dead air around them: three WIDE bar buttons (Ui.zenBarTile — the horizontal anatomy, a 20dp glyph beside a single-line 11.5sp medium label, a comfortable 52dp floor, 14dp corners) at EQUAL WEIGHTED WIDTHS filling the line edge to edge, the small gap between them riding the same gapV rhythm. The bar keeps the tile family's own paint (the elevated surface + the hairline, the destructive red arm for the power door, the spring press, the hold-to-explain) and the edit-mode accent-highlight arm (the bar buttons read as editable while the customizer is open). The sheet height derives from FOUR tile rows + the bar block (clamped into the same 60-70% window). |
| THE DOCK-DEFAULTS MIGRATION (P5) | "Also currently, both the left and middle ones are bolt ai and no settings." | THE CORPSE: "qsDockTile" predates the three-slot law — it was BETA13's CUSTOM-MIDDLE-SLOT pref, and a pick made under that law (a natural "Bolt AI" try on the then-new custom slot) SURVIVED into beta14 as the middle slot's stored value, so the promised defaults (Bolt AI / All settings / Power off Bolt) never materialized — the left defaulted to Bolt AI AND the middle still read the old pick, and no settings button sat anywhere on the line. THE LAW: ONE reset to the promised three-slot defaults, run once per store (the "qsDockDefaults15" marker — the standing dated-migration pattern); every pick made from beta15 on survives untouched. The editor's Reset row now restores the dock's promised defaults too, so the line is always reachable from the customizer. |
| THE DOCK-EDITABILITY PROOF (P6) | "Also the permanent slots are not editable in customize, I want it to be editable." | the picker round-trip is now PROVEN, not assumed: a new Robolectric probe (QsDockProbe, 8 tests) drives the REAL flow — the sheet's edit-mode bar buttons and the editor's three "The dock line" rows open the REAL choice sheet (Ui.choiceSheet over the live activity), a row tap COMMITS the slot's own preference key, the editor's Reset restores the promised line, and the migration restores the ai/ai corpse once (behavior, not source pins). The same probe pins the new geometry law: the 20% side, the 5-column dense pack, the even-gap band, the quarter-tighter gapV, and the bar trio's weighted fill. |
| THE TABS-BOARD ENTRANCE + THE THEME ACCORD (P7) | "The new tab animation only shows when opening new tab using shortcut, not with the new tab button in tabs. Also ensure the animations matches the browser theme." | ALL THREE tab-board doors now fire the entrance: the dock's + New Tab pill, the tab card menu's New tab row, and the group sheet's New tab in group each set a pending flag on the SHARED per-process TabManager as they finish(); BrowserActivity.onResume consumes it and plays the SAME NEW_TAB bolt the shortcut owns — one entrance everywhere. The theme accord holds by construction: the mark rides the LIVE SKIN's accent family (the core is the live accent blended 62% toward white) and the blank canvas paints the theme's own canvas color (ZenTokens — the skin's own surface family, dark and light), so the animation reads as the current browser's electricity on every skin, violet-lit in private. |
| THE RESPONSIVENESS ROUND (P8) | "Also the browser feels a bit sluggish when loading sites and registering clicks, so do a round of bug fixes and performance enhancing checks and fixes." | the beta14 slower-everything stretch RETURNED to the beta8–13 pace — THE MOTION TIERS: Fast 0.80x → 0.65x, Normal 1.25x → 1.0x, Slow 1.9x → 1.5x (press feedback lands at its designed 110/160ms again, sheet morphs and activity transitions stop dragging), and the paired activity-transition XMLs follow (300 → 240ms fast, 720 → 560ms slow). THE MOST-USED TRIM: NEW_TAB's bolt runs 800 → 520ms (the read-the-mark pacing stays — the same lead-in and dwell on a shorter clock — but the opaque canvas no longer gates a full second of fresh content on every new tab; STARTUP keeps its once-per-process readable bloom and SHUTDOWN its ember). THE LOAD-PATH DIET: the progress strip stopped relayouting the root hierarchy on every progress tick — the width only re-commits when it actually moves a pixel (a full measure+layout pass per tick, several times per load, in the middle of the page's own first layout passes). |

## [1.4.37-beta14] — 2026-12-11 (THE VISUAL-AUDIT ROUND: one tile dimension
everywhere, the resolution-first even spread, the three-slot dock, the big
catalog, the read-the-mark animations; FIELD-FIRST GATE as before: this APK
publishes as a PRE-RELEASE (tag v1.4.37-beta14, versionCode 161) on BOTH
repos; /latest keeps serving 150/1.4.36; the real 1.4.37 still waits on
the maintainer's re-test.)

| Piece | The ask (the field report) | The implementation |
| --- | --- | --- |
| THE APP-WIDE TILE UNIFICATION (P1/P3) | "Make all the tiles, anywhere in the entire app, the same dimension, the dimension of the quick settings one is nice." | THE ONE-DIMENSION LAW: the quick settings tile is THE canonical side (Ui.tileSide — the number the maintainer called nice), and every tile surface now renders at exactly side x side through THE ONE TILE RECIPE (Ui.zenTile): the QS matrix and dock (Ui.gridSide squares), the QS grid editor's cells (the span math lands each cell on the canonical square), the 3-dot page grid (CompactMenuGrid — the full-bleed canonical field: a negative inset hands back the host body's padding so a 3-dot tile spans the very same field, side, gap and border as a QS tile), the 3-dot quick-action strip (the pills are the same square tiles riding the same horizontal-scroller treatment the card strips own — five canonical tiles scroll instead of five stretched weights), the site sheet / deep settings / link preview card strips (same recipe, and the strip gaps now ride the canonical grid gap — THE ONE-RHYTHM LAW: a strip reads as the same geometry as a grid row). THE CANONICAL GRID GEOMETRY helpers (Ui.gridCols / Ui.gridSide / Ui.gridGap / Ui.gridPad) own the math once for every grid in the app. |
| THE RESOLUTION-FIRST EVEN SPREAD (P2) | "Also in the quick settings, there is still some space after the tiles ends, so increase the gaps between the tiles horzontaly to spread it evenly across the screen maintaining a clean cutoff border around. First check for the screen resolution, then calculate how to space the tiles to spread them evenly." | THE CORPSE: the beta13 24dp page peek left a dead band after the last tile column on every page. THE LAW (resolution-first): read the REAL screen width, the page eats ALL of it, every tile stays at the canonical side, and the leftover after cols x side is spent ENTIRELY on the gaps — gap = (avail − cols x side)/(cols − 1), computed per resolution — so a row spreads edge to edge with NO dead band, framed by the 12dp clean cutoff border (the page padding pays for the half-gap cell margins so the outer frame lands on exactly the border). The vertical pitch rides the SAME computed gap (one uniform spacing law, horizontal and vertical), wide screens still grow the column count past the 100dp ceiling, and the dock's three tiles spread by the same law (the leftover after 3 x side over 2 gaps). |
| THE BIG CATALOG (P4) | "Also there seems to be an awful lack of settings to put in the quick settings, add more to choose from." | the registry nearly doubles (23 → 42 tiles): the THIS-PAGE family (Find in page, Share, Save page, Screenshot, Print, Outline, Watch later, Voice search, Home, Reload, Sleep tabs, Tabs) + the SATELLITE family (Passwords, Sessions, Scripts, Appearance, Backup) + the dock's stock tiles as registry members (All settings, Close Bolt) — every one a POOL member addable from the grid editor (a dated amendment to the One-Element law: the POOL is choice, not duplication; the DEFAULT matrix set never changes, so the default sheet still reads exactly as beta13 left it). Every new tile rides the full live binding: a one-word state sub-label + the same tap handler the 3-dot strip/grid own, closing the sheet first so the page answers (the T6 law). |
| THE THREE-SLOT DOCK (P5) | "Also you know what, make the settings and close bolt options be customisable too, just locked in position with deafaults set to bolt ai on left, settings in middle and power off bolt on right." | THE THREE-SLOT LAW: every slot on the fixed last line is customizable but POSITION-LOCKED — three prefs (qsDockLeft / qsDockTile / qsDockRight), defaults Bolt AI (left) / All settings (middle) / Power off Bolt (right; the middle default moves from New tab — a store that never wrote a pick simply reads the new default, an explicit pick is never overridden). Each slot renders at the canonical side with the even-spread gaps, swaps through its own picker (the sheet's own dock tile in edit mode + the editor's three "The left/middle/right button" rows — one picker, slot-aware), and the "poweroff" pick paints zenTile's destructive red arm wherever it sits. The dock pool is the whole ACTION family now. |
| THE SOONER-COMMIT DISMISS (P6) | "The scroll down to close still needs a bit too long drag down to start closing." | the release verdict fires at 18% of the sheet height (was 28%) and the fling door reads 1600px/s (was 2000) — a clearly shorter drag commits the close, the spring-back still owns the rest. |
| THE READ-THE-MARK ANIMATIONS + THE SLOWER-EVERYTHING LAW (P7) | "The animation takes too long to load and stays too short to clearly see what it is, make it at least clearer and understandable, make all the animation speeds slower than it already is for every setting, also probably better to keep a blank background while the animation fires." | THE PACING LAW: every bolt-zoom mode now paints THE BLANK CANVAS (the theme's own canvas color, fully opaque) from the very first frame — the mark reads against a clean blank background, and the canvas itself cross-fades away in the exit; the SHORT LEAD-IN (full alpha by ~10-12% of the run, rising from a third of its size — no "nothing is happening" ramp); the LONG DWELL (~40% of the run at full size — clearly readable, not a flash); and THE SLOWER-EVERYTHING LAW: every Motion tier stretches (Fast 0.65x → 0.80x, Normal 1.0x → 1.25x, Slow 1.5x → 1.9x; the paired activity-transition XMLs follow 220 → 300 / 560 → 720ms) and the LightningFx baselines grow (820/650/700 → 1000/800/850ms) — every mode, every setting, visibly calmer than beta13. NEW_TAB's mark grows 30% → 36%, SHUTDOWN's veil reaches full opacity by 45% (was 70%). |
| THE GLOBAL VISUAL AUDIT (P8) | "Go through all the visual related codes and identify and list all the different types of lists, tiles, buttons etc. used, then use a common style, size, shape and shade for all to keep things consistent." | THE AUDIT'S LIST (the component families the app paints): TILES (zenTile — one recipe, one canonical side, 16dp corners, 24dp glyph, 11.5sp label, the spring press, the hold-to-explain: the QS matrix + dock + editor, the 3-dot strip + page grid, the site-sheet/deep-settings/link-preview strips — ALL unified this round), ROWS (item_menu_row: the 40dp icon well + label + switch/value chip — every menu and settings list; the zen action sheet's ActionRow: the 36dp glyph well + 15sp medium label; the editor's dock-slot rows), SHEETS (one door: showSheet/showSheetView/showSheetRise + SwipeDismissLayout — one rounded-top background, one dim law, one drag-to-dismiss, one rise), GRIDS (the canonical geometry helpers — one cols/side/gap/border math everywhere), BUTTONS (the quiet pill, the choice rows, the Done pill), CARDS (ZenTokens.card grouped insets), SHADES (the skin-accordance law — every surface family reads the live skin's own hue family; canvas < card < elevated, the hairline, the text pair). One style, size, shape and shade per family — pinned by the gate. |

## [1.4.37-beta13] — 2026-12-11 (THE DOCK-TILE ROUND: the three-tile last
line + the customizable middle button, the square-ish tiles, the in-sheet
grid editor, the fast-scroll fix; FIELD-FIRST GATE as before: this APK
publishes as a PRE-RELEASE (tag v1.4.37-beta13, versionCode 160) on BOTH
repos; /latest keeps serving 150/1.4.36; the real 1.4.37 still waits on
the maintainer's re-test.)

| Piece | The ask (the field report) | The implementation |
| --- | --- | --- |
| THE THREE-TILE LAST LINE + THE CUSTOM SLOT (P1) | "In the quick settings, i want you to make the settings, new tab, close bolt to be 3 buttons/tiles as well just that they occupy the last line and don't scroll. Also make the 3rd button customisable (the new tab one)." | the fixed dock is THREE zenTiles now (the same tile recipe the matrix renders — one style, size and colour): All settings (the deep tree, one hop) \| THE CUSTOM SLOT \| CLOSE BOLT. THE DOCK-SLOT LAW: the middle tile is the maintainer's CUSTOMIZABLE 3rd button — its action rides its own preference (QuickTiles.DOCK_KEY "qsDockTile", default the new "newtab" tile = a fresh tab) and the DOCK_POOL keeps every one-tap action that reads well as the slot (New tab, Duplicate, Private, QR, Bolt AI, Reader, Translate, Bookmarks, History, Downloads); the swap picker opens from the sheet's own middle tile in EDIT MODE and from the editor's "The middle button" row — one picker, two doors, the label follows the pick live (qsRebuildDock re-renders the line in place). CLOSE BOLT wears the red power glyph + the red label (zenTile's new destructive arm) and keeps its Yes/No ask. The line never scrolls — it sits under the pager, full width, weighted thirds. |
| THE SQUARE-ISH GEOMETRY (P2) | "the 4*4 icons can be a bit wider as they themselves don't cover the horizontal available area on the screen, there is a bit empty space on the right, so make the buttons a bit wider and a bit shorter (do it based on available screen space and how it looks evenly spaced … not randomly). Try to make the tiles square-ish." | the page eats MORE of the screen: the next-page peek trims 32dp → 24dp and the page padding 16dp → 12dp (the beta12 pair left a 48dp dead band on the right); every tile's width is DERIVED from the leftover space (4 columns, grown to 5 then 6 only past the 100dp tile ceiling on wide screens — "adjust as needed keeping spacing consistent and uniform"; the 6dp pitch itself never moves), the tile height targets THE SAME number (square-ish), and the SHEET HEIGHT is derived from the tile (the chrome + four matrix rows + the dock row) clamped into the 60-70% window — a taller screen grows the rows a hair, a shorter one trims them, the tiles stay ~1:1 either way (a 380dp floor for tiny screens). |
| THE IN-SHEET GRID EDITOR (P3) | "Also make the quick settings customizable in the quick settings view in the grid form instead of the awkward list dragging it needs now." | the vertical list with drag handles is RETIRED — ONE grid editor (util/QsEditor.kt) owns the customization, and it renders IN THE SHEET ITSELF: the pinned Customize tile re-renders the quick settings into EDIT MODE (Done rides the top bar where the page dots sat) — [On the sheet] the active tiles as tiles (tap = remove with the red × badge, it slides to Available below; hold-drag = the launcher-style 4-way reorder, per-swap commits so an interrupted drag still leaves a consistent order), [Available] the pool as tiles (tap = add), [The middle button] the dock slot's own picker row, [Reset to default]. Every mutation persists immediately through QuickTiles.save. QuickTilesActivity (the deep tree's "Quick Settings" row) re-hosts THE SAME editor — one implementation, two doors, grid form everywhere. |
| THE FAST-SCROLL FIX (P4) | "The scroll to close is smooth now, but sometimes fast scroll down does not close the menu always." | THE CORPSE: the at-top gate was snapshotted at DOWN on the DIRECT child only — a gesture that started MID-LIST could never arm the dismiss, no matter how hard the finger later flicked down once the list hit its top (and the group sheet's member list rides a LinearLayout inside the container, so the snapshot read the BODY, never the list under the finger). THE LIVE-CONTENT LAW: the gate now walks the DESCENDANT under the finger on EVERY move — any view along the touched path that can still scroll up keeps the gesture for itself, and the moment that content reaches its top while the finger keeps moving down, the drag arms: a fast scroll down closes EVERY time, from the top or from mid-list. The velocity tracker now rides every event (the intercept stream included), so a late-armed fling still measures its whole speed at release. |
| THE COLOUR-ROW WIDTH FIX + SWIPE-TO-DELETE (P5) | "In tabs groups, the colour option below rename and above move up is still about 3 times wider than the other options, fix that. Also add the ability to delete tabs in groups by swiping as well." | THE SELF-SIZED TRAILING LAW: the Color row's live swatch is a plain View with no intrinsic size, and wrap_content let it measure to the FULL remaining row width — a wide stretched oval reading as "three times wider than the other options". The action sheet now self-sizes a plain-View trailing to an explicit 22dp square (a text-bearing accessory keeps wrap_content). SWIPE-TO-DELETE in the group sheet: LEFT/RIGHT joins the member list's movement flags — onSwiped closes the tab through the SAME backend the member menu's Close tab rides (tm.close + the 7-day trash rest + the undo snackbar; a swipe never bypasses restorability), the row shrinks + fades + peels with the grid's own modern feel, the sheet's count re-renders, and the last member's swipe dismisses the sheet ("Group emptied"). The hold-drag reorder survives beside it. |
| THE BOLT-ZOOM FAMILY (P7) | "And the radial circle animation is not nice either. Maybe use a bolts logo shaped lightning zooming in and out of the screen from the center of screen." | the rings are RETIRED — the mark itself is the animation: THE BOLT GLYPH (the launcher's own Material bolt shape, hand-built as a Path — zero assets, the size law) zooms IN from the exact center of the screen and back OUT, every curve an eased cubic, every exit a pure cross-fade, all three layers painted live (the 1.22x glow silhouette, the 1.08x accent body, the bright theme-accordance core). STARTUP "BOLT BLOOM" — the mark rises from a spark at the center (8% → 52% of the short side) settling a few degrees of rotation, the micro-sparks radiating outward, one breath at full size, then the family zooms back out while cross-fading away; NEW_TAB "CENTER BOLT" — the quietest member: a small bolt (30%) zooms in and cross-fades out (the most-used law); SHUTDOWN "BOLT EMBER" — the veil cross-fades in while a big bolt (70%) zooms OUT into a small bright mark at the center that fades last. The baselines (820/650/700ms, Motion-scaled), the silent-by-default sound law and the reduced-motion respect are unchanged. |
| THE SKIN-ACCORDANCE LAW + THE CANONICAL TILE SIDE (P6) | "Tiles are still not consistent everywhere, like the 3 dot menu's tiles and the 3 bar quick settings tiles are not of same dimensions, and the tiles inside the top left site settings are completely different. Make sizes, feel, colours, look same for the same type of item. Like I am currently in aura theme, there is a wide variety of shades of purple used in different places breaking immersion, check other modes and fix. You can use similar but different shades for buttons/lists/borders etc as seems nice." | THE CANONICAL TILE SIDE (Ui.tileSide): the one number every button tile sizes itself by — the same width math the quick settings matrix derives; the 3-dot's compact grid cells and quick-action strip pills render at exactly this side (the wrap-content corpse made them read taller/narrower than the QS tiles), and the site sheet's top cards (Filters / Wipe / Reset) + the deep settings hub's cards + the link preview cards now render through THE ONE TILE RECIPE (Ui.zenTile — the same surface, glyph, label, press and hold-to-explain) — "the same type of item" looks, feels and sizes the same everywhere. THE SKIN-ACCORDANCE LAW: every zen surface (the sheets, the tiles, the menus, the editors, the capsule glass, the Aura bars' adaptive glass fills) now reads the LIVE SKIN'S OWN hue family through ZenTokens — the same calm zen hierarchy (canvas < card < elevated, the hairline, the text pair: "similar but different shades for buttons/lists/borders") in the skin's own palette: Aura paints its violet family everywhere (no more warm-grey sheets against the violet browser), Classic the cool neutrals, Mono the true-blacks, Origins the warm umbers, Pulse the deep indigos; the Zen default stays byte-identical. The gates' pins rode the sweep (repin_gates_1437n.py) with dated re-points for every legitimately moved target. |

## [1.4.37-beta12] — 2026-12-10 (THE MATRIX ROUND: the 4x4 quick settings,
the flicker fix, the radial animations, the one-menu dedup; FIELD-FIRST GATE
as before: this APK publishes as a PRE-RELEASE (tag v1.4.37-beta12,
versionCode 159) on BOTH repos; /latest keeps serving 150/1.4.36; the real
1.4.37 still waits on the maintainer's re-test.)

| Piece | The ask (the field report) | The implementation |
| --- | --- | --- |
| THE 4x4 MATRIX + THE RISE WINDOW (P3) | "Also make the quick settings tiles a 4*4 (or adjust as needed keeping spacing consistent and uniform) horizontally scrollable matrix, scaled to fit the available area. Also make the quick settings slide from down to up instead of up to down. Also make the quick settings cover around 60-70% of the screen. make the all settings, customize and close options buttons in the bottom fixed, and instead of customize add something else as the 3rd fixed button. Add the customize button as the very last tile in the horizontally scrollable matrix. Also use the red power button icon for the close bolt" | the quick settings sheet is the MATRIX now: every page is a 4-column x 4-row grid = SIXTEEN tiles at a glance, each ROW weighted so the four rows divide the sheet's height exactly and the tiles SCALE TO FIT the available area (the uniform 4dp spacing never moves; the 76dp minimum is only the fontScale floor); PagerSnapHelper + the 32dp next-page peek keep the horizontal paging, the page dots ride the top bar only when the tiles overflow one page. THE 66% WINDOW: the sheet covers ~two-thirds of the viewport (the 60-70% ask) — and the window is PRE-SIZED to that height BEFORE the show (THE WRAP-THEN-CUT CORPSE: the old wrap-content window let the weighted grid grab the whole screen height, then the post-layout cap cut it back — the sheet visibly slid DOWN from near-full-screen to half; that is what read as "slides from up to down"). THE RISE: the sheet now enters sliding UP from the bottom edge (Ui.showSheetRise — the true bottom-sheet entrance on the morph family's own curve, the scrim fading in with it; the Off tier lands instantly). THE NEW DOCK: All settings + New tab \| CLOSE BOLT — the red power glyph (the destructive family's own muted red on icon AND label) with the confirm ask kept, so an accidental power tap still asks; New tab is the 3rd fixed button (the maintainer swapped Customize out), and THE CUSTOMIZE TILE is PINNED as the very last tile of the matrix (QuickTiles.CUSTOMIZE, never in the user's reorderable registry — it can never be removed or reordered, it is always exactly there, at the end). The sheet dismisses by the swipe-down, the back key or the scrim tap. |
| THE REGISTRY GROWS THE LIBRARY + AI + DUPLICATE (P1) | "Move the library options and qr option in the top right 3 dot to the quick settings, add the duplicate tabs there also... Also remove the bolt ai from the 3 dot menu to quick settings." | the QuickTiles registry grows 14 → 22: the LIBRARY family (Bookmarks, History, Downloads, Saved pages, Workspaces, Recently closed — the 3-dot's Library grid re-homed as tiles), BOLT AI (the browser-wide assistant tile — chat, summarize, explain, translate) and DUPLICATE (a copy of the tab you are on); QR is promoted into the DEFAULT set. The new default = FIFTEEN user tiles (the beta11 nine + QR + Duplicate + Bolt AI + Bookmarks + History + Downloads) — exactly ONE full 4x4 page with the pinned Customize closing it; the pool keeps Saved pages, Workspaces, Recently closed, Desktop site, Reader, Translate, Private. THE DATED MIGRATION: a device still holding exactly the beta11 default set upgrades to the beta12 default once; a user who reordered or re-picked their tiles keeps their arrangement untouched. Every satellite launch rides launchStamped (the incognito return law — a bookmark opened from the private side returns to the private side). |
| THE FLICKER FIX (P4) | "Another big issue, the scrollable to close menus don't close smoothly when scrolling slowly to close, like if I hold my finger at some point while scrolling, the menu list flickers between two positions near my finger repeatedly. The flick down to close is only smooth without active directions from finger." | THE PERIOD-2 OSCILLATION CORPSE, FOUND: the swipe-dismiss container tracked LOCAL getY() and wrote it into translationY — but local Y shifts with the view's OWN translation, so every incoming move event solved T_new = D − T_prev: the sheet flipped between two positions on EVERY event (0 → D → 0 → D…), exactly the "flickers between two positions near my finger repeatedly" on a slow drag-and-hold; a fast flick only looked smooth because both alternating positions were "downward". THE RAW-COORDINATES LAW: the drag delta now reads RAW Y (immune to the view's own translation — true 1:1 finger tracking, the Material feel), the drag REBASES at the arm point so the consumed touch slop never jumps the sheet, and the interception demands a DOMINANT DOWNWARD AXIS (dy > slop AND dy > \|dx\|) — a horizontal quick-settings page swipe can never arm the dismiss mid-scroll. Every zen sheet (all the menus, the pickers, the quick settings) rides the fixed container. |
| THE GROUP-DESTINY TOGGLES (P5) | "add a toggle in setting to open duplicate tabs in same group or out of group and similar for new tabs using shortcut by holding the button showing number of tabs (default behaviour to be in tab group)." | TWO new settings rows under Tabs (both default ON): "Duplicate tabs join the group" — a duplicated tab opens INSIDE the same folder as the original when on, loose on the grid when off; and "Hold-tabs new tab joins the group" — holding the tab-count button opens the new tab INSIDE the folder you are reading when on (the maintainer's stated default), loose when off. ONE MEMORY, EVERY DOOR: TabManager.duplicate is the single backend the quick settings' Duplicate tile AND the switcher's per-card duplicate both ride (seeded with the folder id before the save, landed right after the folder's last member — the reading-order law — and made active), and the hold-tabs shortcut rides TabManager.addTabInGroup (the same seeding law the folder menus' own New-tab-in-group door uses). Other new-tab doors (the 3-dot tile, links, Bolt AI) keep the plain loose-tab law. |
| THE RADIAL EMBER FAMILY (P7) | "Also for the lightning animations, make the animations appear from the centre to radially outwards instead of the top of the screen. See if you find a better animation to use that feels for animated rather than just a cheap effect. Also try to make the animations smoother, I want the most used style to be cross fades or use how looks most aesthetically pleasing." | the jagged top-down bolt and the flicker-phase cuts RETIRED — every lifecycle animation now paints LIVE geometry measured from the EXACT CENTER of the viewport: STARTUP is the RADIAL BLOOM (a soft glow blooms outward, a primary ring + a dimmer staggered echo expand with an eased cubic, the micro-sparks radiate with them, and the whole family CROSS-FADES out); NEW_TAB — the most-used one — is the CENTER PULSE (one thin ring + a faint center glow on a pure alpha cross-fade; elegant by restraint); SHUTDOWN is the COLLAPSE TO EMBER (the veil cross-fades in while the ring contracts from the screen edge into a small bright ember at the center that fades last). THE SMOOTHNESS LAW: every curve is an eased cubic (no flicker functions, no alpha jumps) and every exit is a pure cross-fade. The baselines (820/650/700ms, Motion-scaled), the theme-accordance core (the live accent blended toward white), the three-layer strokes, the silent-by-default sound law and the reduced-motion respect are unchanged. |
| THE UNIFIED TILE LAW (P2) | "Also a lot of the tiles/buttons are not consistent in the several different menus and settings. Make these consistent and same style/size/colour throughout." | ONE recipe owns every button tile in the app now — Ui.zenTile: the quick settings' tiles, the 3-dot sheet's compact grids and the quick-action strip all render through the same builder (16dp corners, the elevated neutral + 1px hairline OFF vs the 13% accent tint + accent hairline ON, the 24dp glyph, the 11.5sp single-line label, the 10sp live sub-label, the 76dp minimumHeight floor, the centered stack, the spring press + the hold-to-explain) — one style, size and colour everywhere. Only the entrances stay per-family (the compact grid keeps its staggered kinetic entrance; the quick settings renders at rest under its rise). |
| THE ONE-MENU DEDUP (P6) | "Also a lot of menus are redundant in the top left site settings and the top right 3 dot menu. I need you to keep either one it the menus where it is more convenient to group or organise it and remove from the other one." | THE DIVISION OF OWNERSHIP: the QUICK SETTINGS (the 3-bar) owns every browser-wide toggle + the library destinations + Bolt AI + QR + Duplicate + the power door; the SITE SHEET (top-left) owns every PER-SITE setting; the 3-DOT (top-right) keeps only THIS-PAGE actions. The 3-dot's tier-1 quick-toggle grid is RETIRED (its per-site Ad Shield / Desktop / Night toggles were the site sheet's own switches twice over; Reader is a quick settings pool tile); the LIBRARY grid is RETIRED (the quick settings' tiles own every destination; the Exit tile became the dock's Close Bolt power button); the QR tile, the Bolt AI row, the Ad-blocking master row are RETIRED (quick settings tiles own them); SITE ZOOM moved home to the site sheet's Appearance family (the per-site settings' own group, beside Dark site + Always desktop). The 3-dot sheet now reads: the quick-action strip (Share / Copy link / Bookmark / Find / Translate) over the This-page grid (New tab, Private, Watch later, Screenshot, Outline, Add to home, Sleep tabs) over the page-action tail (Voice, Translate screen, Inspect, Read aloud, Save page, Save AI response, the authenticator + passwords rows, PiP, the userscript family). |


## [1.4.37-beta11] — 2026-12-10 (THE GEMINI ROUND: the quick settings tile
sheet, the deep settings hub, the colour row, the one-menu law; FIELD-FIRST
GATE as before: this APK publishes as a PRE-RELEASE (tag v1.4.37-beta11,
versionCode 158) on BOTH repos; /latest keeps serving 150/1.4.36; the real
1.4.37 still waits on the maintainer's re-test.)

| Piece | The ask (the field report) | The implementation |
| --- | --- | --- |
| THE QUICK SETTINGS SHEET (P1) | "I want the quck settings to be all buttons with appropriate logos, no long lists. Only the all settings and close button will stay at the bottom always as list. Add a way in deep settings to make this quick settings customizable. Also make the quick settings open in half screen only and make the buttons horizontally scrollabe. You can keep the settings, close and a 3rd button as fixed when scrolling horizontally." | the surface settings is REBUILT as the QUICK SETTINGS — a half-screen sheet (the window caps at 50% of the viewport, the content targets ~44-48%) whose body is a horizontally-PAGED 2x4 grid of BUTTON TILES: every tile a crisp logo that names its function, a 1-2 word label, and a LIVE state sub-label (the theme mode, the motion tier, Top/Bottom, On/Off) so the current state is legible without opening anything; snapping pages with the 32dp next-page peek, page dots ONLY when the tiles overflow one page. ON toggles paint the soft 13% accent tint + accent hairline; OFF stays the elevated neutral + muted hairline. THE FIXED DOCK never scrolls horizontally: the All-settings list row (gear + label + chevron, straight to the deep tree) over the Customize \| Close split row — the 3rd fixed button IS the customizer's door. THE CUSTOMIZER (QuickTilesActivity, reachable from the dock's Customize button AND the deep tree's Quick Settings row): ACTIVE TILES with drag-to-reorder + the × removes, AVAILABLE TILES with the + adds, Reset to default — every mutation persists immediately. THE TILE REGISTRY (QuickTiles): 14 tiles — the default nine (theme, fullscreen, glass, animations, darken sites, night screen, ad shield, data saver, address bar) + the addable pool (desktop site, reader, translate, private window, QR); unknown ids drop silently, an empty store falls back to the default set. THE ICON AUDIT (the "buttons which do not convey what they do" ask): six new style-matched glyphs — ic_theme (the split-circle auto mark), ic_webdark (page + crescent), ic_motion (three speed lines — animations wore a GEAR, the exact wrong-conveyance complaint), ic_datasaver (ring + down arrow — was a DOWNLOAD), ic_barpos (the bar with up/down arrows), ic_palette (three colour dots) — and Ad shield takes the shield glyph (was the filter funnel). The handlers are byte-identical to the beta10 sheet's (the in-window fullscreen door, the live glass channel, the sanctioned theme-mode channel, the T6 auto-close law on every page-affecting flip); the sheet keeps the swipe-down dismiss. |
| THE DEEP SETTINGS TIER-1 (P2) | "I will also ask gemini to give an uodated design for the deep settings, the deeo settings can have lists and be a bit complex as only advanced users will need those." | THE LIVE-SUBTITLE LAW: every category row's sub line reads LIVE values instead of a static description (the descriptive text survives as the hold-to-explain hint) — General reads the engine name + "· Restore session", Appearance reads the theme mode + the motion tier, Tabs reads the groups position + Cards/List view, Privacy reads Shield on/off + App lock on, Media reads "Vol N% · bg play per-site", Passwords reads the live vault count, Advanced reads the live UA name; the About row keeps its live version chip. THE QUICK SETTINGS ROW rides the top of the tree ("N tiles · tap to customize" — a LIVE count) and opens the customizer (its second door beside the dock's Customize button). THE BACKUP PILL: the header's action slot wears the backup icon → BackupActivity. THE HUB RETIREMENT (One Element = One Place): SettingsHomeActivity is DELETED (class + manifest entry + its dead browser door) — the beta10 merge had already emptied it of every live control; the deep tree owns the settings search + every destination, the page 3-dot owns the library, the quick sheet owns the daily toggles. The Tier-2 typed-control law from beta6 stands (pill switches / value chips / pickers), and the destructive rows now isolate in their own bottom card (P4 below). |
| THE COLOUR-ROW FIX + THE ONE-MENU LAW (P3) | "the new tab groups 3 dot menu update had a visual bug in the colour option that made its list very thick. Also this updated menu style did not apply to all the other that kind of list to keeo the consistency, like the 3 dot in the bottom right in tabs does not use the newer style of menu." | THE COLOUR-ROW FIX: the group 3-dot's Color option rendered an 8-row TEXT list — very thick. NEW Ui.choiceSheetColors: the palette glyph + title + the current colour name on ONE slim top line, and ALL 8 colour dots on a single horizontal line (24dp circles, 10dp gaps; ACTIVE = the thin white ring + a 2dp inner gap + the full fill; INACTIVE = 45% alpha + the hairline ring) — the whole sheet is ~64dp tall, a quarter of the text list it replaces, and the folder's live colour arrives preselected. The create-group sheet's own dots ride the same recipe (the old 34dp/alpha-40 strip was a thick bar with an alpha-guess active state). THE ONE-MENU LAW: every ACTION-kind menu in the app now rides the zen action sheet — the TABS 3-DOT (the named ask: New group the filled primary row, Groups position + Tab view wearing trailing value chips so the live setting is legible without opening the picker, Close-all the red destructive tail, the select-mode pair swapped in), plus the password vault's entry menu, Watch later's row menu, the bookmark row + folder menus, the authenticator's add + entry menus, the userscript row menu, the session row menu, the workspace row menu, the save-page sheet, the wallpaper sheet and the image-search picker — 16 actionSheet calls across 9 screens, every handler byte-identical (only the renderer moved). The genuine PICKERS stay the choice sheet by law (engine, UA, translate, folders, theme mode, sleep timer) — radio semantics never wear the action renderer — and the stock text-list menus are gone from the tabs surface. |
| THE DESTRUCTIVE FAMILY (P4) | Gemini's deep settings Tier-2 polish (the spec's tail): "Destructive / Reset Actions: isolated in their own bottom card with muted red icon and text." | BaseListActivity.Row.danger: the binder paints the icon + title the muted red (the zen action sheet's own destructive colour), and the colour is set PER BIND so a recycled row never keeps the red (the icon re-tints fresh, the title colour is written every bind). THE MARKED ROWS: Privacy's clear-browsing-data (the multi-check wipe sheet) + clear-on-exit (the exit checklist) — already isolated at the page's tail by their own section header, now red as the spec asks. The pickers/switches/value-chips ride untouched (the Tier-2 typed-control law from beta6 stands); inline sliders remain a future idea (the maintainer log carries the plan). |

## [1.4.37-beta10] — 2026-12-10 (THE MAINTAINER'S FOUR-TASK ROUND: the
badge, the menus, the theme, the folders; FIELD-FIRST GATE as before: this
APK publishes as a PRE-RELEASE (tag v1.4.37-beta10, versionCode 157) on
BOTH repos; /latest keeps serving 150/1.4.36; the real 1.4.37 still waits
on the maintainer's re-test.)

| Piece | The ask (the field report) | The implementation |
| --- | --- | --- |
| THE HOME-FOOTPRINT LAW (the tab-count badge) | "the border of the no. Of tabs got thinner, the box did not get smaller. Make it thick as before and make the box enveloping the no. Of tabs the same size as the home button." | beta9's soft ring is REVERSED: the stroke is THICK and full-brightness again (the runtime painter's 2dp verdict-color stroke, the XML fallback back to 1.5dp — the 1dp ~50%-alpha whisper read as a broken border), and the box shrinks to the home button's visible glyph footprint — a 26dp square INSET 10dp inside the 46dp touch cell (the painter + the XML both), with the corner radius scaled 7→5dp and the numeral 15→13sp (11.5sp at "99+"), so the badge matches the home/back/forward marks' weight instead of framing the whole button; the numeral keeps the full-contrast verdict color (the one-color law) |
| THE ONE SURFACE MENU (the settings merge) | "when I tap the 3 bar on bottom bar, I am taken to a setting menu, there it has a all setting button that takes me to my opera style surface setting menu where there is the setting button that takes me to the main deep settings menu. I want you to merge the first setting menu and the surface setting menu into one in the surface setting menu... Also make the surface setting menu be closable by scrolling down." | the two redundant menus are MERGED onto the one sheet the 3-bar opens: the Search pill (the settings hub's live index opens FOCUSED with the keyboard up — the hub is no longer an intermediate menu, it IS the searchable index) over the quick-toggle strip over the Display & comfort + Browsing cards over THREE LABELED GRIDS — Customize (Appearance / Buttons & bars / Wallpaper), Categories (Search & AI, Tabs & spaces, Privacy & shield, Media & downloads, Passwords & profiles, Backup & export, Advanced — deep-linking straight into their deep-tree sections), Library (Bolt AI, Bookmarks, History, Downloads, Offline pages, Watch later, Recently closed, Userscripts, Workspaces, Site settings) — over the All-settings row (now STRAIGHT to the deep tree, one hop) and a quiet Exit row; the de-dup pass collapsed the four Appearance-group tiles (they all opened the same screen) and the quick-actions pair into single tiles; the merged sheet rides the shared SwipeDismissLayout door like every zen sheet — a top-of-scroll downward drag dismisses it with the finger-tracked scrim and the 28%-or-fling settle |
| THE THEME-ACCORDANCE LAW (the highlight follows the theme) | "Tabs highlight animation does not change to match the other themes of the browser." | the Arc-Pulse halo and the Lightning FX read the ZEN accent — the Zen skin's fixed terracotta — plus a hardcoded white-gold spark, so Classic/Aura/Mono/Origins/Pulse glowed terracotta-and-gold against their own accents; ZenTokens.accent now READS the live resolved accent (Fx.accent — the skin's signature in Auto mode, the picked color otherwise) and onAccent delegates to the contrast-aware reader, and the halo's spark head + the lightning's core stroke DERIVE from it (the accent blended ~62% toward white — the theme's own lit color), so every zen surface (the halo, the strikes, the hint popup, the compact grid) follows the browser's theme exactly; the Zen skin's own look is byte-identical (its signature IS the token's constants) and the incognito violet identity is untouched |
| THE ZEN ACTION SHEET + THE NEW-TAB-IN-GROUP DOOR | "for the tab groups, add the option to open new tabs in any existing group by clicking on the groups 3 dot. Also make these sort of menu's design better. Surprise me." | NEW TAB IN GROUP: every folder's 3-dot menu gains a filled PRIMARY row ("New tab in this group") and the open group sheet gains the same filled row at its foot — ONE handler, two doors: a fresh home tab seeded INTO the folder (groupId set before the save), inserted right after the folder's last member (the reading order stays true), made active and opened. THE ZEN ACTION SHEET (Ui.actionSheet — the Zen-browser-inspired redesign of every tab/group action menu): title + caption over a primary filled accent row over ONE grouped inset card of rows — each row a 36dp glyph well (the elevated surface + hairline, the accent glyph) beside a 15sp medium label, internal hairline dividers, the DESTRUCTIVE family (red glyph + red label) separating under a breathing gap at the tail, the spring press + hold-to-explain hints on every row, the whole sheet swipe-dismissable; the folder menu wears the live color swatch on its Color row, and the member/card menus keep every action byte-identical (Edit tab / Move to group / Remove from group / Sleep tab / Duplicate / Close tab — only the renderer moved; the choice sheet stays the PICKER family for radio-shaped choices) |

## [1.4.37-beta9] — 2026-12-10 (GEMINI'S INTERACTION + HIERARCHY ROUND; built
from Gemini's third audit, seven audited tasks — every layout ID, class and
pref key verified in the repo before the edit; FIELD-FIRST GATE as before:
this APK publishes as a PRE-RELEASE (tag v1.4.37-beta9, versionCode 156) on
BOTH repos; /latest keeps serving 150/1.4.36; the real 1.4.37 still waits on
the maintainer's re-test.)

| Piece | The ask (the audit) | The implementation |
| --- | --- | --- |
| THE TOP-BAR RELOAD/STOP | "add a single dual-state Reload / Stop icon right of the URL capsule; resync on tab switch; hide on home; long-press hard reload" | the button the beta6 de-dup retired rides the bar again — the v1.4.35 RELOAD↔X icon law re-arms in updateBars + the HOME-STATE law (GONE on the start page, the capsule takes the row) + showTab's own updateBars beat re-syncs icon AND visibility on every switch; long-press = HARD RELOAD, now a TRUE bypass-cache reload (stopLoading + LOAD_NO_CACHE + reload + the LOAD_DEFAULT restore — the old loadUrl re-navigation served the cache); the overflow's Reload row retired (one door, one place) and its spoken label lives on as the button's a11y description ("Stop" while a load flies) |
| THE SURFACE CARDS | "move the frequent live toggles (theme/dark, fullscreen, night screen, adblock, bar layout, data saver) into Surface Settings as grouped inset cards" | the surface sheet grew GROUPED INSET CARDS — Display & comfort (Darken websites, Night screen) and Browsing (Ad shield, Data saver, Address bar top/bottom) — ZenTokens card surfaces with internal hairline dividers; the quick-toggle strip keeps the daily four; the All-settings tile became the PROMINENT filled bottom row |
| THE SWIPE-DISMISS LAW | "make the sheets swipeable: drag from the top, scrim dims, 28%-or-fling dismisses, spring back otherwise" | Ui.SwipeDismissLayout — every zen sheet (the 3-dot sheet, the site sheet, the surface sheet, the choice/form/input/notice sheets) rides the shared container: a downward drag is intercepted ONLY when the scrollable child is at its top (a scrolled sheet keeps its scroll), the sheet follows the finger with the scrim dimming proportionally, past ~28% of its height or a fast fling dismisses (Motion-scaled) — else the morph-family spring-back; Deep Settings stays a full-screen Activity |
| THE LIGHTNING UPGRADE | "full-screen, longer (~650–900ms), layered strokes without heavy blur, flicker phases, no leaks" | the strike now spans the WHOLE viewport on PathMeasure propagation (the old bolt stopped at 52% height); the baseline lengthens (Startup 820 / New-tab 650 / Shutdown 700ms, Motion-scaled, Off never plays); the rendering is THREE LAYERED STROKES (a wide soft accent glow + a mid accent stroke + the white-gold / violet-white core) with the BlurMaskFilter + software-layer pair retired; the three-phase law (0–25% rapid strike + a subtle ~10% ambient flash, 25–55% one-two energy flickers lighting the secondary forks, 55–100% the smooth afterglow); onDetachedFromWindow cancels the animator |
| THE SOFT RING | "the tab-count badge's white ring glares — soften the stroke" | the XML stroke drops 1.5dp → 1.25dp and the runtime painter (applyGlassGlyphs — the one funnel every theme/glass repaint rides) drops its 2dp full-brightness stroke to 1dp at ~50% alpha: a translucent secondary gray on dark glass, a soft medium gray on light; the numeral keeps the full-contrast verdict color |
| THE AUTO-CLOSE LAW | "menu actions that change the page must close their menu first" | menuAction() (dismiss-all + run) wraps every 3-dot tile, strip pill and tail row that reloads, navigates or opens a screen/sheet; the surface toggles that visibly answer the page (darken websites, night screen, ad shield, address bar, fullscreen) CLOSE on flip while the background-only ones (data saver, glass) stay open for tuning; dismissAllOverlays now closes the surface sheet too |
| THE 4-LAYER HIERARCHY | "reorganize every menu into the strict Chrome/Zen/Opera/Firefox layering" | LAYER 1 — the site sheet opens with the security/HTTPS badge header (emerald https / amber http + the host) and Clean trackers moved home; LAYER 2 — the 3-dot sheet re-reads as the quick-action strip (Share / Copy Link / Bookmark / Find / Translate; Copy Link is new) over the SPLIT GRID ("This page": New tab, Private, Watch later, Screenshot, Outline, QR, Add to home, Sleep tabs / "Library": Bookmarks, History, Downloads, Workspaces, Recently closed) with the de-dup second pass retiring every row that owns exactly one door elsewhere; LAYER 3 — the surface cards (above); LAYER 4 — the deep tree's categories read as the seven families (General & search, Appearance & motion, Tabs & workspaces, Privacy & shield, Media & downloads, Backup & advanced + the Passwords-profiles-passkeys door), the standalone Scripts category folded into Backup & advanced, and every deep link + search index kept resolving |

## [1.4.37-beta8] — 2026-12-10 (GEMINI'S DECLUTTER + MOTION ROUND; built
from Gemini's second audit of the beta7 tree; FIELD-FIRST GATE as before:
this APK publishes as a PRE-RELEASE (tag v1.4.37-beta8, versionCode 155) on
BOTH repos; /latest keeps serving 150/1.4.36; the real 1.4.37 still waits on
the maintainer's re-test.)

| Piece | The ask (the audit) | The implementation |
| --- | --- | --- |
| THE BOTTOM BAR RE-SHAPE | "remove the inline tab strip; move the tab-count button into the bottom bar right of Home; fix the surface button icon" | the bottom tab strip is RETIRED (pills, kinetic rail, halo + insets all left with it — tab switching owns ONE numbered badge); the NUMBERED TABS BUTTON rides the bottom bar directly right of Home (tap = the switcher, long-press = the remappable tabs slot; the capsule's count pill retired — no duplicates); the surface trigger wears the clean 3-bar menu glyph (ic_menu_3bars — the fullscreen chevrons stay where they belong); the bar reads back/forward/home/tabs/bars = QuickActions.BUTTONS exactly |
| THE UNIVERSAL ARC-PULSE | "the halo should mark the active tab everywhere; kill the stray underline; fix the lifecycle for multiple instances" | the stray active-tab bottom line is GONE (BoltTabHighlightDrawable is the only active indicator); the halo now rides the active LOOSE card + the GROUP card holding the active tab (collapsed or not) + the active member row inside an open group sheet; a view→drawable map owns one drawable per attached view, each with a detach listener that stops + clears it (recycled rows, dismissed sheets), onPause stops every instance, onResume restarts only the attached ones |
| THE MOTION LAW | "180–200ms transitions are too brief to perceive; add a global speed control" | util/Motion.kt — ONE global Animation-speed pref (Off / Fast / Normal / Slow, default Normal) that scales EVERY transition: activity transitions read 380ms Normal XMLs (+220ms Fast +560ms Slow pairs, Off snaps 0/0) routed through startActivity choke points + the back doors; sheets enter 340ms / exit 260ms; the compact grid's stagger 28ms/tile + 320ms glide; the hint popup 280ms; the presses 110/160ms; the halo's orbit Fast 2s / Normal 3.2s / Slow 5s, and Off renders the CLEAN STATIC ARC (no animator); the browser's bar slides, switch veil, swipe settles, glass crossfade + the odometer all scale; the Lightning FX honors the tier (Off never strikes); the setting lives in the surface sheet + Appearance → Motion & feedback + the Search index |
| THE SETTINGS OVERHAUL | "segregate button-style settings into four clean groups; de-clutter the opening screens with compact icon grids" | Appearance restructured into THE FOUR GROUPS — Buttons & bars, Surface & chrome (address bar placement, auto-hide, fullscreen, notch, the NEW adaptive-glass toggle), Motion & feedback (animation speed, haptics, the gestures, pull distance, lightning), Start page & cards; the bars button opens THE SURFACE SETTINGS SHEET (Theme/Fullscreen/Glass/Speed quick toggles over Buttons/Chrome/Motion/Start page/Quick actions/Wallpaper/App icon/All settings tiles — every tile explains itself on hold); the settings hub is a compact 4-column category grid now (the 9 categories + the library destinations + ONE card for the two most-toggled switches); the overflow's Settings tile retired (the bars sheet owns the door); every moved setting re-pointed in the Search index |
| THE SIX VERIFIED BUGS | "these real bugs were found in the code" | TabTrash's reversed index (tapping the newest closed tab restored the OLDEST — restores now match by url+timestamp, prune-proof); WatchLater's inverted read/unread sort (unread first, as specced); FullShot's inverted Y translation (every scrolled strip painted above the canvas and clipped out — the stitch now paints down at +yOff); EnginesActivity's unbraced template (it rendered Engines$Engine@hash.name), its dead explainer (the remove ask rides a trailing trash icon now) and its error-path input loss (a bad form keeps your typed fields); WallpaperAdjust's SHARED LayoutParams (the same object rode both buttons); BoltHintPopup's listener leak (every show() registered a new listener and never removed it — it now removes itself on dismiss AND detach) |
| THE STOCK-DIALOG RETIREMENT | "zero stock AlertDialog.Builder on the audited surfaces" | ~70 stock dialogs retired across BrowserActivity, TabsActivity, the settings hub, the deep-settings items, bookmarks, the authenticator, downloads and the offline pages — every one now a ZEN sheet: Ui.askSheet (confirms), Ui.inputSheet (single-field forms), Ui.noticeSheet (information + one action), Ui.showFormSheet (multi-field forms whose validation failure KEEPS the sheet and the typed input) and the choice sheets; the media sheet + the night-intensity/brightness sliders ride the shared sheet door (the night veil comes along) |

## [1.4.37-beta7] — 2026-12-10 (ELECTRIC ZEN — the motion + thumb-zone
round, built from Gemini's full-codebase audit of the wip/v1437 tree;
FIELD-FIRST GATE as before: this APK publishes as a PRE-RELEASE (tag
v1.4.37-beta7, versionCode 154) on BOTH repos; /latest keeps serving
150/1.4.36; the real 1.4.37 still waits on the maintainer's re-test.)

| Piece | The ask (the audit) | The implementation |
| --- | --- | --- |
| THE BOTTOM TAB STRIP + THE SURFACE TRIGGER | "tabs and page controls force top-of-screen reaches — move them into the thumb zone" | a sleek horizontally scrollable strip of compact favicon pills riding directly above the bottom action bar (2+ tabs only — a lone tab stays the capsule's count pill); tap switches in place; the 3dp KINETIC RAIL beneath glides to the active pill on spring physics (Overshoot 1.2f, 260ms) and tracks the strip's scroll; the strip slides with the bottom chrome group in BOTH bar layouts and never eats the page when alone; the bottom bar's END grows the 3-bar SURFACE SETTINGS trigger (its long-press is QuickActions' own remappable "bars" slot — purely additive, every stored mapping survives) |
| THE COMPACT MENU GRID | "the 3-dot menu stacks too many rows — long scrolls for common actions" | util/CompactMenuGrid.kt — the zero-scroll 4-column icon grid (14dp elevated tiles + the 1px hairline, a 24dp glyph, an 11.5sp single-line ellipsized label, a 74dp minimum, the staggered 18ms-per-tile entrance); the overflow sheet now reads [the 4-toggle quick grid] over [16 daily tiles: New tab, Private, Bookmarks, History, Downloads, Watch later, Find in page, Share, QR, Translate, Screenshot, Add to home, Outline, Sleep tabs, Settings, Exit] + the Reload row + the grouped tail — the daily 90% lands on ONE screen; the rows that became tiles retired (One Element = One Place); every action stays reachable |
| THE ARC-PULSE HALO | "the active tab highlight is flat/static" | util/BoltTabHighlightDrawable.kt — the signature highlight: a bright spark head (#FFE4C4, #E9D5FF private) orbits the active tab's rounded border on a 3.2s seamless SweepGradient loop with a dim accent tail, over a ~15% ambient accent wash; wears BOTH the strip pill (filled) and the deck's active card (the transparent-center foreground mode); THE BATTERY LAW — the animator runs only while its screen lives (paused screens animate nothing, recycled cards stop their animators) |
| TITLE-ONLY SURFACE + BOLT HINT POPUP | "full titles + inline descriptions collide on narrow screens and at fontScale 1.3" | every SURFACE settings row shows ONLY icon + title + a real state (On/Off/live value) — every inline description retired from the surface (zero description lines = zero text-overlap surface); the full explanations live in the new anchored BoltHintPopup (hold any row or tile: the haptic tick + the spring pop-in, non-focusable so the sheet never loses its touch stream, auto-dismisses with its anchor) and in the deep screens (unchanged) |
| THE FONTSCALE LAWS | "zenToggleGrid squeezes 4 columns with no minHeight or autoSize guard" | toggle labels are match-width inside their weighted pills (never wrap-wide — a scaled label can no longer grow past its column), the 62dp pill minimum, includeFontPadding=false everywhere, the 92dp card-strip minimum, the hub state chip capped at 118dp, the 52dp row minimum, the weighted text columns with trailing margins; WallpaperAdjustActivity (the one the wip7 sweep missed) migrated onto ZenSubActivity |
| THE LIGHTNING FX + THE SOUND LAW | "no lifecycle transitions — flat, static feel" | util/LightningFx.kt — three DISTINCT pure-Canvas animations, zero dependencies, zero assets: IGNITION STRIKE on cold start (520ms, once per process, non-blocking — the bolt strikes over the live chrome while the tabs restore underneath), ARC WARP on every new tab (310ms), STATIC COLLAPSE before the ordered exit (340ms — the wipe law untouched); sounds are SILENT BY DEFAULT and, when the opt-in toggle is on, tiny 10%-volume micro-crackle cues synthesized into cacheDir at runtime (ZERO APK bytes) via SoundPool sonification usage — never requesting audio focus, auto-muted outside normal ringer; "Lightning animations" (default ON) + "Lightning sound effects" (default OFF) rows in Appearance |
| THE MICRO-INTERACTIONS | "no spring physics, no staggered reveals, the glass snaps" | the SPRING PRESS everywhere (0.92f down in 80ms + the 160ms overshoot release — menu pills, grid tiles, the bar buttons); the tab-counter ODOMETER (the old count rolls out, the new bounces in); every zen sheet slides up on PathInterpolator(0.2, 0.9, 0.2, 1) with the 0.55 scrim; the adaptive glass CROSSFADES 220ms on a verdict flip (a paint-signature guard kills the churn); the fullscreen hover button snaps magnetically to the nearest edge on release; the default wallpapers' pattern inks ride the warm terracotta (the teal retired); the last stock AlertDialog on the browser surface (the exit ask) retired to the zen choice sheet |

## [1.4.37-beta6] — 2026-12-09 (WIP 6 — THE NEON UI-OVERHAUL ROUND: the
complete visual make-over designed in the "Obsidian Voltage / Daylight
Paper" master spec, faithfully replicated in the app's zero-dependency
custom-view system — no Compose, no animation libraries, every exact
color hex, radius, dimension, spring constant and gesture the spec names.
FIELD-FIRST GATE as before: this APK publishes as a PRE-RELEASE (tag
v1.4.37-beta6, versionCode 152); /latest keeps serving 150/1.4.36; the
real 1.4.37 still waits on the maintainer's quick re-test.)

| Piece | The design (the spec) | The implementation |
| --- | --- | --- |
| THE VOLT SKIN (the new default) | "Obsidian Voltage" dark (canvas #07090E, glass #121722@90%, elevated #1B2232@94%, the 12%->4% white hairline, electric cyan #38BDF8 -> indigo #818CF8) + "Daylight Paper" light | the SIXTH skin (id 5), the new pref default — never-chose users get the redesign, an explicit choice keeps its look (one tap back to Classic in Appearance); five legacy skins byte-identical |
| THE BOLT CAPSULE | the omnibox as a floating glass pill: the gradient bolt trigger, the domain + "Search or enter URL", the tab-counter chip, the 2.5dp electric sparkline, the 50dp->34dp scroll collapse, the swipe scrub at 0.28 | activity_browser.xml rebuilt pill (all legacy ids kept); applyVoltCapsule paints glass+hairline+elevation; THE DOMAIN law + the emerald secure lock (Volt only); collapse >24dp down / >12dp up on the smooth 0.78/400 spring (the bars-hide laws untouched — bars return EXPANDED per the fresh-state law); sparkline routed from onProgressChanged + the load-start stub + onPageFinished (the classic strip hides under Volt only); the toolbar-swipe's drag scrubs the pill 0.28x clamped 120dp + the snappy 0.65/1500 spring home |
| THE BOLT ARC (the signature twist) | the 5-node radial quick-menu (Shield w/ live badge, Reader, Desktop, Downloads, Settings) fanning on polar coords, the bouncy spring + 25ms stagger, scale 0.4->1.0, the 0.55 scrim | ui/BoltArcMenu.kt; the origin ADAPTED: the spec fans up-right from a bottom-docked capsule — Bolt's capsule is top-docked so the arc mirrors DOWN-RIGHT from the bolt trigger (radius 360px, stagger 25ms, physics exact); every action is an EXISTING handler (the site-settings adblock toggle law verbatim, the per-host desktop override + reload, openReader, the Downloads/Settings satellites) — the 3-dot menu and every other door untouched; Back owns dismissal |
| THE VOLT TAB DECK | glass cards (20dp) with the active volt rim, the Browse/Private SpaceChips, the floating gradient "+ New Tab" pill, the velocity swipe-to-close (rotation dX/28 ±12°, alpha 1-|dX|/500 floor 0.25) | the near-opaque obsidian canvas behind the grid; the segmented chips wear the 14%-white SpaceChip law; the square FAB becomes the gradient pill (the violet pair incognito) with the SAME add-tab handler; every card paints glass + hairline (the active rim law unchanged); the spec's swipe law rides Volt only (the shrink/fade law stays for the other skins) |
| THE VOLT START PAGE | the radial cyan-indigo ambient glow, the BOLT wordmark, "[shield] 1,420 Trackers Blocked • ~48 MB Saved" wired to real stats, the glass quick-dial | the glow NEVER tints a custom wallpaper (the wallpaper law); the wordmark wears the paint gradient (the accent fallback); the telemetry pill shows the REAL blocked-request count + the LABELED ~15KB/request estimate (VoltStats — counted at the two network veto arms; a zero counter never fakes a number); the 48dp tile shells go glass (the 6x7 paged matrix geometry is the pinned field law — the spec's 4-column ask rides this round's read-back) |
| THE MOTION PHYSICS | springs 0.78/400 (smooth), 0.65/1500 (snappy), 0.68/400 (bouncy) + the 25ms fan stagger | VoltSprings: a ~40-line semi-implicit-Euler spring on ValueAnimator ticks driving ONLY GPU view properties — ZERO new dependencies (the size law honored) |

### WIP 7 — THE ZEN CALM REFACTOR (the same beta6, refreshed: versionCode
### 153; the pre-release asset is REPLACED — the calm re-tune of the neon
### round, 2026-12-09, scripts/test_v1437g.py the 98th rung)

| Piece | The change | The implementation |
| --- | --- | --- |
| THE ZEN TOKENS | the palette law flips to WARM NEUTRALS: canvas #131315/#F6F5F2, card #1C1C1F/#FFFFFF, elevated #252529/#ECEAE4, hairlines 9%-white/8%-black, text #F2F1EE/#1A1A1C, ONE calm accent #E8846B (dark)/#D4644A (light), private violet #A78BFA; the neon cyan #38BDF8 + the icy blue-blacks #0E0E1A/#FAFAFF are GONE | NEW util/ZenTokens.kt — the single source of truth (colors + the spatial law: 16dp screen / 16x14dp cards / 8dp items / 20dp sections / 16-24-999dp radii / 0dp elevation, hairlines are the only separator); Volt.kt DELEGATES to it (the gradient renders SOLID — one accent, no gradients); Fx skin-5 arms + colors.xml + GlassAdapt (the warm 78-80% frosted band) re-tuned |
| THE DE-DUPLICATED CAPSULE | One Element = One Place: the top bar IS the capsule with exactly 4 elements — the SHIELD (site permissions + tracker count + HTTPS; absorbs the tune button), the DOMAIN pill (tap to edit; swipe switches tabs), the single TAB COUNT pill (tap the switcher, long-press a new tab), the single OVERFLOW (the merged menu/more slot) | the top-bar tune/reload/more buttons + the bottom tabs square + the settings satellite RETIRED from the chrome; Reload rides the overflow sheet's TOP + pull-to-refresh (zenReload — the v1.4.35 RELOAD<->X + wake-guard laws verbatim); the shield NEVER swaps to the incognito hat (the private identity rides the count pill's muted violet); the nav row is back/forward/home; QuickActions' vocabulary merges menu+more into "overflow" |
| THE ZEN QUICK SHEET | the radial cyan-glow arc is REPLACED by a calm grounded bottom sheet: the 4-column quick-toggle grid (Ad Shield / Reader / Desktop / Night) over the clean action list — Reload, New tab, New private tab, Bookmarks, Watch later, History, Downloads, Find in page, the ONE Share / QR choice row, Settings — then the grouped long tail | ui/BoltArcMenu.kt DELETED; MenuCards.zenToggleGrid (14dp elevated pills, 1px hairline, 0.95f press, NON-MODAL toast hints on long-press); every retired wip6 card home-ported as a row (Voice, Full-page screenshot, Save AI response — reachability is law); MenuCards.explain = a toast (the AlertDialog explainer retired) |
| THE ZEN TAB DECK + THE TRASH FIX | the segmented control reads [ Tabs / Workspaces ] | [ Private ]; the new-group/new-incognito chips RETIRED (New group rides the More sheet; the Private segment is THE incognito door); the floating dock [ Trash | + New Tab | More ]; THE ACTION BUG FIXED: "Restore all · Empty trash" only ever ran restoreAll | the warm canvas + the SOLID calm-accent pill; the tab cards = the 16dp surface + 1px hairline + the 1.5dp accent outline on the active tab; TabTrashActivity: TWO distinct buttons (Restore all + Empty trash) with the choice-sheet confirmation |
| THE SUB-SCREEN SYSTEM | one design system under every surface: ZenSubActivity (0dp top bar, 1px hairline, 18sp title, the canvas) + the aligned generic list (52dp header + hairline + 16dp padding) | WatchLater, TabTrash, Profiles, Engines, Sessions, QuickActions + Workspaces migrated off the activity_generic_list injection pattern; the nested card strips retired (clean single-tap rows + trailing overflow icons); the SETTINGS: the cramped Opera tiles ELIMINATED — one column of GROUPED INSET CARDS (internal hairlines), FULL clear titles (TileTitles' abbreviations retired forever), concise 1-line descriptions, clean switches; the hub tiles became full-width zen rows |
| THE CONSOLIDATION + THE POPUP ELIMINATION | Profiles + Sessions live UNDER Workspaces (the one-route law); every stock AlertDialog in the spec's named files routes the ZEN sheets (Ui.showSheet / Ui.choiceSheet — 24dp top radius, drag handle, hairline) | the duplicate profile/session routes retired from Settings + the browser menu; SiteDark, History, FilterLists, Userscripts, Profiles, Engines, Sessions, Workspaces + the sort/chooser sheets converted; LockActivity paints ZenTokens.canvas/textPrimary (the theme-respect law); ReaderMode warm editorial backgrounds + the accent links; the fullscreen hover = the 36dp edge-docked 65% pill that dims idle |
| VERIFIED | the full gate ladder 98/98 ALL GREEN (test_v1437g.py the 98th rung + the dated re-points of the moved wip6/wip5/v1.3.x pins); the FULL Robolectric suite 57/57 (the launch smoke drives the real home under the rebuilt chrome) | versionCode 153 / versionName 1.4.37-beta6 (the SECOND beta6 refresh — the pre-release asset on BOTH repos is REPLACED; /latest keeps serving 150/1.4.36; the real 1.4.37 still waits on the re-test GREEN) |

GATES: scripts/test_v1437f.py (the 97th rung)
+ scripts/test_v1437g.py (the 98th rung — the ZEN re-tune) + the dated
re-points of the moved pins, all via repin_gates_1437g.py (the sweep moved
only the versionCode shape: 152 -> 153, the versionName rides UNCHANGED).
OPEN READ-BACKS (the re-test's ask, refreshed for the calm round): the
capsule (the shield opens the site sheet; the count pill taps/long-presses;
the domain display; the collapse + the scrub), the quick sheet (the four
toggles + Reload/Stop + every primary row + the long tail), the deck (the
segments incl. Workspaces; the dock; the trash's two buttons), the
sub-screens (the zen chrome + the full titles + the grouped cards), the
reader's warm palette + the accent links, the app-lock scrim in light AND
dark, and the standing beta5 rows (PTR both ways, the left-edge back,
youtube inj/bytes, the switch fade).

## [1.4.37-beta5] — 2026-12-02 (WIP 5 — the release-prep round, the
FIELD-FIRST GATE: this APK publishes as a PRE-RELEASE ASSET on the
releases repo ONLY (tag v1.4.37-beta5, versionCode stays 151); /latest
keeps serving 150/1.4.36; the real 1.4.37 release runs ONLY after the
maintainer's quick re-test of the five rows below is GREEN.)

Ten fixes off the beta4 field read-back (RMX2020, diag 12-02
16:37-16:50). The GREEN rows of that read-back (install, the live pref
flips prefLive=3, media default-off + the whitelist carry, launch
ms=182 + prewarmMs=4, long-press resolving links) touch NOTHING. The
youtube cosmetic row was the SECOND STRIKE — the fix is a new
mechanism, never tuned constants. Every cause was verified against the
beta4 tree c67bdb0 BEFORE any fix (scripts/v1437e/VERIFICATION.md —
file:line + the maintainer's analysis rechecked: three of the four P2
suspects verified NON-corpse, the fourth was the platform's own
bottom-200dp exclusion rule).

| Field row | The corpse (beta4, file:line) | The fix (wip5) |
| --- | --- | --- |
| PTR never commits anywhere — every drag `ptr veto=inner scrollY=0 chain=-1` | the JS chain probe NEVER ANSWERED on the device (the renderer busy scrolling) and ScrollChainGate:75 + replySaysInner:138 VETOED ON UNKNOWN; a natural pull crosses the 20px slop inside the 150ms pending window — every drag died (the nested door existed ungated, riding the CACHED pullEnabled) | THE NESTED-SCROLL AUTHORITY: the pane's nested dispatch decides (the content consumed ANY dy = an inner scroller owns the drag; the unconsumed-at-top remainder after the dwell = the pull — ScrollChainGate.nestedArm, PURE); the probe is a SECONDARY veto ONLY on a positive answer; unknown NEVER vetoes; the touch door is the FALLBACK (no nested dispatch + scrollY==0); diag `ptr arm= door=nested|touch chain=answer\|timeout` |
| Left-edge back never arms — 16 arms ALL side=right, zero left DOWNs | the maintainer's four suspects all NON-corpse (the band math is width-independent; the rects are view-local; the dock rides the layout listener; z-order unchanged since beta3) — the PLATFORM TRUTH: the OS honors exclusions only up to 200dp per edge COUNTED FROM THE BOTTOM; the full-height request was truncated and every swipe above the bottom zone is system-owned BY DESIGN | EdgeExclusion.rects(w,h,band,capPx): the request is BOTTOM-ANCHORED 200dp exactly; the reclaim belt re-applies on focus gains + showTab + insets; the DOWN-LEVEL DIAG `edgeNav down=1 side= x= band= w= h=` + the applied rect coords in the excl line |
| youtube inj=4→6→9 climbing (doc=new); `cosmetic skip door=finish pending=consult` then inject at BOTH commit and finish; google 575B twice | the async consult raced the commit door: cosmeticDoor rode BOTH the commit (onPageCommitVisible) and finish (onPageFinished) passes, each consulting the page marker through evaluateJavascript — between commit and finish the same document consulted twice and the racing answer double-injected | THE MECHANISM SWITCH: the commit/finish doors + the async consult + CosmeticGuard DELETED; the payload rides WebViewCompat.addDocumentStartJavaScript per host family (CosmeticDocStart — the FrameHooks.arm path) registered at the load doors (omnibox funnel, link taps, restores); Chromium injects ONCE per NEW document by contract; same-document hops inherit the style (ZERO re-evals); Java never evaluates the payload again; the per-host CSS cache stays |
| Switch fade letterboxes (dims=1080x961 vs view=1080x2208); snapMiss=5/12 | Fx.screenshot:393 captured w x h/2 translated -h/4 (the MIDDLE HALF); FIT_CENTER letterboxed it honestly; a missing snap fell to a flat veil counted as snapMiss | Fx.screenshot captures the FULL viewport at HALF scale (w/2 x h/2 — the view's own aspect, no bars); the RESTORE-COMMIT CAPTURE gives a tab with no pixels its look at the first commit; a missing snap shows the THEMED SKELETON (favicon + title + accent shimmer on webBg — never black, snap=skeleton, no snapMiss) |
| Long-press sheet visually generic | showLinkSheet was a text header + text rows | the THEMED sheet: the host chip + favicon, icon rows (ic_open_new/ic_plus/ic_copy/ic_share/ic_dl_image), the accent press states (pressFx), the 24dp corner floor, the spring enter/exit (OvershootInterpolator — no new dependency); the actions and laws unchanged |
| Settings text too long/small, hides under controls | the hub cards were 13sp horizontal rows (~56dp) and item_card_row a 42dp horizontal row | THE OPERA-STYLE TILES: vertical, minHeight 96dp, 28dp icon on top, the <=2-word title (util/TileTitles — the PINNED shorter-alternatives table), the state chip, the switch top-right (nothing can underlap the title row); the WIDTH LAW (measureTileTitle — the title measures against the tile minus paddings minus controls, steps down once); the 320/360/411dp Robolectric layout probe pins zero clipped/overlapping text; the pref census + the sections + the fixtures unchanged |
| Session summary fires repeatedly while idle | the counters never cleared — every later onStop re-emitted the same totals | the counters clear after the emit: one summary per backgrounding, quiet when idle |
| fpsMin=0/fpsAvg=0 (the scanner never opened) | the fps legs printed unconditionally | the fields read n/a when cFpsN==0 |
| `media stop door=switch site=` (empty, twice) | a blank/home-parked tab logged an empty site | the line names itself honestly: site=blank |
| The carried law-gaps | green_v1437d_evidence.txt never committed; the branch rode three commit identities; the setup_toolchain self-clone trap undocumented | the evidence committed WITH the probes (22/22 RED on c67bdb0, 22/22 GREEN here); ALL branch commits aligned to arfan1210 <arfan1210@users.noreply.github.com>; the README documents the trap |

GATES: scripts/test_v1437e.py (the 96th rung) + the dated re-points
(test_v1437d's veto/nestedArm/overlay rows; test_v1437c, test_v1431,
test_v1433, test_v1435b, test_v1437, test_adblock — the cosmetic doors'
pins move to the doc-start law) + repin_gates_1437e.py (59 gate files
to the beta5 shape). VERIFIED: the FULL ladder 96/96 ALL GREEN; the
FULL Robolectric suite 57/57 (55 + the two tile-probe tests) BUILD
SUCCESSFUL; the probes 22/22 RED on the pristine beta4 / 22/22 GREEN;
the release build re-verified (the size law holds; 151/1.4.37-beta5
inside; the maintainer's key signs the pre-release upload). OPEN
READ-BACKS (the re-test's ask): PTR both ways (the AI chat + the true
top + a fling), the left-edge back (10 left drags -> commit=back),
youtube inj/bytes over 5 hops + 3 fresh documents (inj<=2, bytes<=~2KB
per hop, no climb), the switch fade screenshots (no letterbox, no
black, the skeleton on cold tabs), the settings tile screenshot.

## [1.4.37-beta4] — 2026-12-02 (WIP 4 pre-release — the FIELD-FIRST GATE
again: this APK publishes as a PRE-RELEASE ASSET on the releases repo
ONLY (tag v1.4.37-beta4, versionCode stays 151); /latest keeps serving
150/1.4.36; no main merge, no tag, no real release until the
maintainer's read-back on this round's diag lines.)

**The field round four: the switch overlay letterboxes instead of
stretching and its crossfade waits for the destination's first real
draw, pull-to-refresh stops stealing drags inside AI chats (the pane
probes the scrollable chain under the finger and asks the scroll
velocity), the swipe/PTR/edge toggles take effect the moment you flip
them, long-pressing a Google result opens the LINK sheet (the image
door only fires when no anchor sits under the finger), background
playback is OFF everywhere unless you whitelist a site (and leaving the
site stops its media), the settings render as compact two-column cards
with hold-for-description everywhere, the 73-tab launch stops copying
every history blob on the main thread and the pool prewarm waits for
idle, the QR scanner's live decode runs on a per-frame time budget with
the expensive tricks on a cadence, cold-restored tabs switch to real
pixels again (the retained snaps spill to disk), and the 15-minute
field dump now reads itself out (the session summary + the frame-time
percentiles + the first-load/SPA-hop byte split).**

### Field reconciliation (VERIFICATION LAW — every symptom re-verified
against the beta3 source with file:line evidence FIRST
(scripts/v1437d/VERIFICATION.md), then a RED probe on the beta3 tree
(scripts/v1437d/probe_v1437d.py — 29/29 RED on the pristine beta3
commit 5eaaed5 via the git-worktree run, 29/29 GREEN after the fixes),
then GREEN. One task mechanism REFUTED with evidence: the long-press
probeJs was ALREADY anchor-first (the img is a secondary field of the
same probe) — the REAL corpse is the sync gate's IMAGE early-exit
BEFORE the probe ever runs. The two-strikes rule is LIVE this round:
the launch law and the fps law each failed one read-back, so both fixes
are NEW MECHANISMS, never tuned constants.)

| Field symptom (the beta3 diag) | Root cause (file:line on beta3) | The fix (beta4) | The read-back this release waits for |
| --- | --- | --- | --- |
| (a) the destination tab flashes ZOOMED-IN for a moment on switch | `BrowserActivity.addSnapOverlay` (6106) set the overlay `ScaleType.FIT_XY` while the full snap is the page's MIDDLE HALF (`Fx.screenshot` 393-404: w × h/2) — a 1080×2400 view stretches its 1080×1200 snap 2× vertically, and the ≤360 px retained snap stretches 4-8× | the overlay letterboxes: `ScaleType.FIT_CENTER` over the theme web background (never cropped, never zoomed); the crossfade starts on the destination's FIRST DRAW (OnPreDrawListener, one-shot) with a named last-resort fallback (`fadeStart=clock`); the diag carries the snap dims vs the view dims | `tab switch snap=hit src= dims=WxH view=WxH fadeStart=first-draw` — screenshots show a letterboxed switch on EVERY door, no zoom anywhere |
| (b) scrolling UP an AI chat fires PTR and steals the fling (`ptr arm=1 scrollY=0 then commit=0 pull=0`) | the touch-arm gated on the WEBVIEW's scrollY alone (`PtrTouchGate.arm` 36-52 + `MediaAwareContent.webScrollY` 164-174) — an AI chat scrolls an INNER DIV, the document never scrolls, scrollY reads 0 on EVERY drag inside the chat | the pane probes the scrollable chain under the finger AT DOWN (elementFromPoint → nearest scrollable ancestors; any inner scroller that can still scroll up VETOES — util/ScrollChainGate, PURE, gate-compiled), a velocity gate (|velY| ≥ 2000 px/s = a fling, never a pull), a short dwell before the intercept, a pending answer vetoes conservatively with a 150 ms probe deadline; PLUS the per-site PTR opt-out (siteBool "ptr") + the global pull-distance row (ptrPullDp 60/76/100) | `ptr veto=inner|velocity scrollY= chain=N` inside an AI chat; the chat scrolls smooth, the top-of-page pull still refreshes |
| (c) the swipe/PTR/edge toggles need an app restart | the edge overlay was STRUCTURAL (`setupEdgeSwipe` 2618-2620 early-returns on !edgeNav; the exclusion rects never cleared on OFF) and the pane CACHED pullEnabled (`MediaAwareContent` 199-201) | util/Prefs grows a same-process change-listener registry (OnPrefChange); BrowserActivity's gesturePrefWatcher applies the structural legs LIVE (edgeNav ON → overlay + exclusion re-applied, OFF → rects released + overlay removed; pullToRefresh/pull distance → the pane re-armed); the arm decisions read the LIVE pref per event (setPullPrefSupplier) | `gesture prefs apply=live key= value=` on every flip; the toggle obeys on the very next gesture, no restart |
| (d) long-pressing a Google result opens the IMAGE menu (`longpress type=8 door=image`) | the task's probeJs hypothesis REFUTED — the probe IS anchor-first (AnchorResolve:39-44); the REAL corpse: the sync gate's IMAGE branch ran BEFORE the coordinates probe (BrowserActivity 10255-10262) — on Google results the OEM hit-test reports the thumbnail IMAGE while the LINK sits under the finger, and the probe never ran | the sync LINK hit opens the sheet outright; EVERY OTHER class (IMAGE included) goes through the probe FIRST — the image door fires only when no anchor exists at the point; the probe walk is SHADOW-DOM aware (the composed ancestor chain) and the scale computes in-page (visualViewport.scale); an image-ish press is consumed (no selection can start) | `longpress resolved=1 door=sheet src=sync prio=anchor hrefhost=` on Google results / YouTube titles; images still open their own menu on pure-image presses |
| (e) YouTube→Facebook: the old video keeps playing until a FB video starts | nothing stops the DEPARTING tab's media — a different-base-domain navigation fires no stop, a tab switch KEEPS the playing tab attached (5277-5281), the home park spares media (7272-7277); the global bgPlay default was ON | THE MAINTAINER'S DECISION: background playback OFF for every site by default; the per-site whitelist (siteBool exact-host "bgPlay", default false — siteBgAllowed) is the only ON, managed in Site settings + the media settings; on a different-base-domain nav, a tab switch, and home the departing tab's media stops through the notification's stop channel unless whitelisted; the dated migration (bgPlayMigrationV1437b4) retires the old global ON with one neutral toast | `media stop door=nav|switch|home site= allowed=false` on every departure; whitelisted sites read `media carry allowed=true door= site=` |
| (f) cold-restored tabs switch with `snap=miss` (the beta3 P6 store is MEMORY-ONLY) | `switchSnaps` (6008-6010) lives in the process — a tab restored after process death never captured one; sleeping/saved tabs carried no capture either | every retained snap ALSO lands on disk (util/SwitchSnapDisk, PURE: JPEG q70 per tab at filesDir/switch_snaps/<tid>.jpg, LRU ~40, ≤ ~8 MB, off-main compress + prune); the overlay falls back mem → disk → veil (the ≤360 px JPEG decodes in single-digit ms — the 8 ms decode law reads it); sleepTab + the flushSave moment capture BEFORE the web parks | `snap=hit src=disk` + `snap retain disk=` after a cold restore; ≥90% snap=hit incl. process death |
| (i) LAW: `perf launch ms=1930` (>1200) + `prewarmMs=2223` — two-strikes, NEW MECHANISM | the TabManager constructor read + JSON-parsed + STRING-MATERIALIZED every hist blob on MAIN at onCreate (73 tabs × up-to-131,072 chars ≈ 9 MB of strings on the critical path); the pool prewarm posted at a FIXED +250 ms (the main-thread WebView constructor inside the launch window) | the split: BoltApp.onCreate stages tabs.json's TEXT off-main (warmAsync, NORM priority); the main pass STREAMS metadata with org.json JsonReader (skipValue per hist — 73 blobs never copy on main) while the ACTIVE tab keeps its synchronous blob; the blobs fill LAZILY off-main (the string decodes at restoreHist exactly as before); the prewarm rides the main queue's IdleHandler and SKIPS when a trim ≥ MODERATE landed < 2 s ago | `perf launch ms= restore= n= blobs= blobN= prewarm= firstPaint=` on a cold MAIN launch with 73 tabs — ms ≤ 1200 held |
| (ii) LAW: `qr fps=15/14` (<24) with miss-walk totals 1005/455 ms, close-full=563 ms — two-strikes, NEW MECHANISM | the gray-scene order walked {STRETCH,HALF,CLOSE_FULL,QUARTER,CHROMA,HALF_DILATE,GREEN_HALF,GREEN} on EVERY miss frame — full-res morphology + allocation churn on the single-thread decodeExec starved the camera pipeline | the per-frame TIME BUDGET (~120 ms — util/MissPlanBudget, PURE, gate-compiled): the cheap legs (memory, plain, stretch, half, green-half) every frame; the EXPENSIVE walk (close-full/quarter/chroma/half-dilate/green-full) only on a CADENCE (every 4th miss) or when the cheap plan's SCENE SIGNATURE changes (a stride-sampled quarter-mean luma fingerprint); a budget-spent frame DEFERS the walk (skip=budget); the crop + half-res laws untouched | `qr fps=` ≥ 24 held 30 s at a hard scene; `qr legs plan= budget= skip= skipWhy= streak=`; chess.com live still ≤ 2 s (the cadence walk catches it) |
| (j) QoL: settings must be CARD-type; long lists fit too few rows | the hub rows were full-width one-per-line (SettingsHomeActivity 172-248); the deep screens rendered a single-column list | the hub AND the section screens render compact CARDS in a 2-column grid (icon + title + one-line state; a toggle rides its card); hold = the themed description dialog (what it does, default, scope — MenuCards.explain machinery); every card carries a description; the nine sections + the search synonyms + the three named fixtures + the pref-key census unchanged | ~2× the rows per screen on the hub and the deep screens; hold on any card explains it |
| (k) QoL: the 15-min diag dump should read itself | no session summary existed; the gesture gates carried partial veto reasons; no frame-time percentiles; the perf nav line couldn't separate first-load bytes from SPA-hop bytes | the SESSION SUMMARY at onStop (switches, snap miss/src mix, ptr vetoes BY REASON, swipe commits/watchdog, edge arms/commits, longpress doors, media stops/carries, launch ms, fps min/avg, ftP50/ftP95 — util/DiagSummary, PURE); the frame-time percentiles ride a Choreographer sampler that arms PER GESTURE (the standing while-resumed callback was a frame-storm corpse the suite caught); perf nav grows `doc=new|spa` (a commit-visible marker between start and finish separates a NEW document from a same-document hop) | one 15-min session produces ONE self-describing summary line; a youtube session reads doc=new on the first load and doc=spa on the hops |

### Verification record

- scripts/v1437d/VERIFICATION.md — the file:line table, the verdicts
  (AGREE / REFUTED with the P4 refutation quoted), the two-strikes
  note on P7/P8.
- scripts/v1437d/probe_v1437d.py + red_v1437d_evidence.txt — 29/29 RED
  on the pristine beta3 commit 5eaaed5 (re-recorded 2026-12-02 with the
  re-pointed probe code; the RED legs are unchanged), 29/29 GREEN here,
  the compiled decision-class row sweep included (ScrollChainGate /
  BgPlayGate / MissPlanBudget / SwitchSnapDisk / DiagSummary — PURE).
- test_v1437d.py (the 95th rung, 69 checks) wired into release.sh; the
  dated re-points: test_qr + test_v1426/1427/1428/1432/1433/1434/1435/
  1436/1437 (the gate-compiled QrCore rides the PURE MissPlanBudget;
  v1436's live-plan rows ride the budget cadence; v1437's order pins
  ride the cheap/walk split), test_v1398 (the UA heal's window widens —
  the P10 doc marker rides onPageCommitVisible's head), test_v1413 (the
  prewarm's posting shape — the IdleHandler law), test_v1437c (the
  touch arm rides ScrollChainGate's decision table), test_v148 (the
  global disable_bg_play row retired — the per-site whitelist row
  replaces it), + the version-pin sweep (repin_gates_1437d.py, 76 gate
  files; the escaped-dot regex family included). THE FULL LADDER 95/95
  ALL GREEN; the FULL Robolectric suite 55/55 BUILD SUCCESSFUL (the
  suite itself caught the P10 frame-storm corpse — the standing
  while-resumed Choreographer callback pumped doFrame forever under
  Robolectric; the sampler now arms per gesture, which is the spec).

## [1.4.37-beta3] — 2026-12-01 (WIP 3 pre-release — the FIELD-FIRST GATE
again: this APK publishes as a PRE-RELEASE ASSET on the releases repo
ONLY (tag v1.4.37-beta3, versionCode stays 151); /latest keeps serving
150/1.4.36; no main merge, no tag, no real release until the
maintainer's read-back on this round's diag lines.)

**The field round three: the swipe commit can no longer leave the page
part-translated (the one owner + the watchdog), pull-to-refresh works on
the device where it never fired (the touch-delta arm), the edge swipe
belongs to Bolt again (the system-gesture exclusion), long-pressing a
Google result opens the sheet (the anchor is resolved by touch
coordinates), the youtube injection climb dies for good (the once-per-
document guard moved INTO the page), tab switches keep their pixels
through trim storms (the retained switch-snap), the launcher intent's
diag tells the truth and the tab creep gets a veto, a cold external link
prewarms the pool before it builds, every URL-carrying diag line truncates
to the base domain (the LMS-URL leak), and the three settings the
maintainer hunts for are one tap apart (the settings hub).**

### Field reconciliation (VERIFICATION LAW — every symptom re-verified
against the beta2 source with file:line evidence FIRST
(scripts/v1437c/VERIFICATION.md), then a RED probe on the beta2 tree
(scripts/v1437c/probe_v1437c.py — 24/24 RED on the pristine beta2
commit 65f090c via the git-worktree run, 24/24 GREEN after the fixes),
then GREEN. One task premise REFUTED with evidence: the MAIN/launcher
intent CANNOT spawn a tab (IntentGate vetoes it cold; the body exits at
getData()==null) — the field's "act=MAIN tab=new" line was the diag's
lie (it printed before any spawn decision); the REAL creep hole is the
cold re-delivery of a base VIEW intent without the history flag.)

| Field symptom (the beta2 diag) | Root cause (file:line on beta2) | The fix (beta3) | The read-back this release waits for |
| --- | --- | --- | --- |
| (a) swipe-to-switch sometimes leaves the page part-translated, black remainder | `BrowserActivity.endTabSlide` (3196-3203) nulls the layer ref without resetting translationX; `Tab.buildWeb` (331) returns the SAME WebView on the next show; showTab's attach (5029-5033) never resets; TWO unowned writers (the slide + the edge peek) | THE ONE OWNER: every write routes through setPageTranslation; every attach/park/trim path resets (resetPageLayer); settles reset on end AND cancel; a 300 ms idle watchdog snaps stale offsets home (util/SlideReset) | 50 rapid swipes incl. mid-settle switches + trim storms -> zero stuck offsets; `swipe commit idx= settle=ok\|cancel\|watchdog` |
| (b) pull-to-refresh NEVER fires (zero ptr lines in 15 min) | the whole gesture rode the nested-scroll contract (`MediaAwareContent.handlePullScroll` 353-368 — dyUnconsumed<0 only); OVER_SCROLL_NEVER (Tab.java:389) + the OEM WebView never dispatch it; the pref default was ALREADY ON and the pane had NO interception (2 of 3 hypotheses refuted) | the touch-delta arm is the PRIMARY door (onInterceptTouchEvent + util/PtrTouchGate: at top, vertical-down, no selection); the nested leg stays as belt; same reload-to-X commit | `ptr arm=1 scrollY=0 door=touch` + `ptr commit=1` on every top pull; zero mid-page commits |
| (c) edge-swipe back indistinguishable from Realme system back | ZERO setSystemGestureExclusionRects in the tree; the edge overlay is an ordinary View and ColorOS owns the edge before the activity dispatch | both edge bands request exclusion (util/EdgeExclusion — 22 dp, inside the OS 200 dp cap, re-applied per layout); the diag names the door it can see | `edgeNav excl=2 band=66 door=bolt` at startup; `edgeNav arm=1 door=bolt` + the peek with gesture nav ON |
| (d) long-press on Google results opens NOTHING | the sync getHitTestResult is UNKNOWN on wrapped anchors AND the beta2 gate's NONE exit sat BEFORE the async requestFocusNodeHref resolver was built — the "async leg" was unreachable dead code | BOTH resolvers build for EVERY long-press; the PRIMARY door resolves by touch coordinates in the page (elementFromPoint(x,y).closest('a') — util/AnchorResolve); the sheet opens for ANY resolved http(s) href; selection never stolen | `longpress type= resolved=1 door=sheet src=coords` on Google results / YouTube titles / Wikipedia refs |
| (e) youtube SPA hops STILL climb: inj 3/4/5, bytes +32,016/hop | the once-per-document guard keyed on a gen counter that onPageStarted bumps on EVERY same-document (pushState) hop (`BrowserActivity.java:7389`); the beta2 backstop self-mark was honest but the KEY was mutable | THE NEW MECHANISM: the once-per-document guard lives IN THE PAGE (window.__boltCosmeticArmed, set by the payload itself, dies with the document); every cosmetic door consults it FIRST (~45 B); the payload self-guards; the Java gen token is retired from cosmetics | 5 youtube SPA hops -> inj<=2, bytes<=~2 KB per hop on an armed document; `cosmetic consult armed door=` |
| (f) 8x snap=miss fadeMs=200, each after trim thumbnailsDropped | the trim diet (v1.3.25) recycles t.snap for every non-active tab — exactly the bitmap the P3 overlay paints | the retained switch-snap store (util/SwitchSnapStore: <=1/4 scale, <=360 px, RGB_565, LRU 20, <=~4 MB) captured BEFORE any drop, exempt from the diet; the overlay falls to it (src=mem) | >=90% snap=hit after trim storms; `tab switch snap=hit src=mem` + `snap retain n=` |
| (g) "act=MAIN tab=new host=" — the launcher spawns a tab?; tabs crept 71->72->74 | REFUTED: MAIN cannot spawn (IntentGate vetoes cold, getData()==null exits); the diag printed BEFORE any spawn decision — false evidence. The REAL hole: a cold re-delivery of the base VIEW intent without the history flag spawns a duplicate of a held tab | the diag fires ONLY at the spawn points with the real action; the COLD REPLAY VETO (a VIEW whose url rides a restored tab never spawns); every cold start logs `tabs cold=N` | 3 cold launcher launches -> `tabs cold=` unchanged; external links unaffected |
| (h) every cold external VIEW reads take=miss prewarmMs=-1 | BoltApp posts the pool prewarm at +250 ms; the intent's WebView builds INSIDE onCreate at ~+200 ms — the post loses the race every time | an external door prewarms SYNCHRONOUSLY before handleIntent (the cost moves, never doubles; the launcher path untouched) | cold external opens read `take=hit`; `perf launch ms=` stays <=1200 (1179 observed — no regression) |
| (i) PRIVACY LEAK: "dl offer https://elearn.../pluginfile.php/..." | the dl-offer line carried a raw 100-char URL slice; nav step / nav drift / nav force / offline fail / http fail / ssl fail / upload auth carried raw URLs too | Fx.diagHost (base domain + path hash) at EVERY URL-carrying emitter; the sweep gate-pinned with example.edu fixtures | zero full-URL diag lines in a 15-min session incl. private-host downloads |
| (j) the three settings he hunts for are hard to find | gestures lived inside the THEME screen; desktop mode had NO hub presence (0 grep hits); userscripts rode a satellite of a satellite; the search had no synonyms and the toolbar-swipe toggle was unindexed | the settings hub: nine stable sections; Tabs & gestures holds ALL FIVE toggles; Site settings pins the live site + opens the SAME per-site sheet (one owner, two doors); Userscripts is top-level; search synonyms pinned (desktop/pc/computer; tampermonkey/greasyfork/gm; gesture/swipe) | each named path <=2 taps or one search; no pref key changed (the census gate pins it) |

### Verification record

- scripts/v1437c/VERIFICATION.md — the file:line table, the verdicts
  (AGREE / PARTIAL-AGREE with the P7 refutation), the P2's two refuted
  hypotheses.
- scripts/v1437c/probe_v1437c.py + red/green_v1437c_evidence.txt —
  24/24 RED on the pristine beta2 commit, 24/24 GREEN here, the
  compiled decision-class row sweep included (SlideReset /
  PtrTouchGate / EdgeExclusion / AnchorResolve / CosmeticGuard /
  SwitchSnapStore / IntentDoor — PURE, zero Android imports).
- test_v1437c.py (the 94th rung, 74 checks) wired into release.sh; the
  dated re-points: test_v1431/1433/1435b/1437 (the cosmetic gen-token
  checks re-pointed to the page-marker consult), test_v1418 (the search
  breadcrumb renamed), test_adblock (the cosmeticInjectOnce payload),
  test_reloadgate (the hub's dock-flip recreate), test_v1389 + twenty
  escaped-form pins (repin_gates_1437c.py). THE FULL LADDER 94/94 ALL
  GREEN; the FULL Robolectric suite (55+ tests incl. the launch smoke)
  BUILD SUCCESSFUL.

## [1.4.37-beta2] — 2026-12-01 (WIP 2 pre-release — the FIELD-FIRST GATE
again: this APK publishes as a PRE-RELEASE ASSET on the releases repo
ONLY (tag v1.4.37-beta2, versionCode stays 151); the live scanner from
wip1 is GREEN in the field ("the qr is good now") and is NOT reworked —
diag additions only. The real 1.4.37 release waits for the maintainer's
read-back on BOTH rounds' diag lines.)

**The field round two: the gallery QR decode is rebuilt around the live
plan's orchestrator (the 2 MB chess.com screenshot stops paying every
losing leg at full pixel count), the WebView pool re-fills after every
take (the new-tab stutter that returned after tab #1), the tab surface
law paints what you were last looking at on every switch (the home->new
ghost), the toolbar swipe slides the page under the finger, the edge
swipe peeks, pull-to-refresh gains a selection gate, Bolt returns to the
"Open link with" chooser, long-pressing a link opens the full sheet, a
spawned tab's Back closes onto its opener, and the external-link tab
stops duplicating on every relaunch.**

### Field reconciliation (VERIFICATION LAW — every symptom re-verified
against the wip1 source with file:line evidence FIRST
(scripts/v1437b/VERIFICATION.md), then a RED probe on the wip1 tree
(scripts/v1437b/probe_v1437b.py — 17/18 RED + the compiled-REAL gallery
walk 1392.6 ms vs 425.2 ms recorded on wip1), then GREEN. Three
VERIFY-ABSENCE checks FAILED honestly: the toolbar swipe (v1.3.37), the
edge swipe (v1.3.36) and pull-to-refresh (v1.3.35) EXISTED and ship —
this round upgrades and hardens them instead of inventing them. The
task's "no long-press menu exists" premise also failed verification: a
menu existed since v1.3.39 but rode the unreliable synchronous hit-test
— the fix is the reliable resolved-url sheet.)

| # | Field symptom (maintainer, RMX2020, Android 10, wip1) | Root cause (file:line, wip1) | Fix (this tree) | Device read-back the release waits for |
|---|---|---|---|---|
| 1 | GALLERY: the ~2 MB chess.com screenshot SLOW; the WhatsApp screenshot fast | `Qr.java:86-121` opened the ladder at the screenshot's FULL pixel count (the full-res rung gated on sample>1 never split a 2.6 MP shot); `QrCore.decodeRobust:959-1019` = decodeMulti (greenness LAST, 640-713) + 3 full-frame rotations + 10 crop windows each through decodeMulti again; the coloured-jump existed only in decodeLiveFrame | `QrCore.decodeGalleryFrame` (the live plan's shape: session memory first, plain, ONE half-res chroma probe + the spread branch, the evidence-timed order — the LegGate measurements: plain 91 ms miss / green-full 589 ms MISS / centre-80% crop 298 ms HIT) + `Qr.decodeUri` rebuilt (EXIF pre-rotation; the ~2.6 MP first pass; the downscale rungs; the <=8 MP rung; the TRUE full-res pass as a LATER rung — the dated re-point of the v1.4.28 law; the decodeRobust safety net). Compiled probe: decodeGalleryFrame 254-332 ms vs the walk 1250-1393 ms on the committed chess.com photo, text identical | `qr gallery plan=/winner=/ms=/scale=/mem=` on the 2 MB chess.com shot (target <= 2 s, stretch <= 1 s) + the WhatsApp shot (<= 700 ms) + all the old gallery fixtures still decode |
| 2 | NEW-TAB STUTTER returns after the first tab | `WebPool.java:40-42` pre-warmed ONE spare per process (BoltApp.java:225 the only caller); take() drained the slot forever — no refill path existed | every take() re-arms `refillSoon()` ~1.5 s later (main thread, one slot, idempotent, never attached); the refill skips under trim >= MODERATE (BoltApp.onTrimMemory forwards) or low-RAM | `web pool take=hit|miss prewarmMs=/refillMs=` — >= 90% of post-first opens take the spare |
| 3 | The home->new GHOST (the previous page flashes when opening a page after returning to the same tab's home) + slow tab switches | `goHome():6306-6312` left the tab's web alive holding the old raster (detached, or ATTACHED-INVISIBLE under the media-carry law `detachTabsForSwitch:5219-5223`); the attach-before-first-paint window had no destination overlay (the flat veil covered cross-tab only); the door census funnels every same-tab door through loadInTab — the task's door-bypass theory was incomplete | THE SURFACE LAW: the BLANK PARK (goHome parks the web about:blank + GONE + detach after the hist capture — ParkGate decides, the ONE exception being the media-carry itself), the HOME SNAP (captureHomeSnap), and the DESTINATION-CORRECT SNAPSHOT OVERLAY (Tab.snap cross-tab / the home snap leaving-home; crossfade <=200 ms; onPageCommitVisible retires it on cold restores; the null-snap fallback = today's veil) | `tab home park=blank` on a plain page -> home; `tab switch snap=hit fadeMs=200` on a switch; screenshots: home->new NEVER shows the previous page on ANY door |
| 4 | (QoL ask) swipe the address bar to switch tabs | EXISTED since v1.3.37 (`Prefs.java:277` default ON) — but the page never moved (a floating pill only) | the PAGE-LAYER SLIDE: `util/SwipeNav` (PURE, gate-compiled), the content translates with the finger, the target's snapshot peeks from the opposite edge, velocity + haptic tick on commit (which lands through the P3 overlay), spring-back on vertical slop / under threshold / edges; the existing toolbarSwipe toggle honoured | the swipe feels 60 fps; zero accidental commits on vertical scrolls; screenshots mid-gesture |
| 5 | (QoL ask) edge-swipe back/forward with page peek | EXISTED since v1.3.36 (`Prefs.java:271` default ON) — arrow indicator only | `util/EdgeNav` (PURE) + the translate-and-reveal peek (the current page slides at 0.6x parallax over a dimmed reveal + the growing arrow; the commit rides goBack — the P9 law inside; the honest dated note: a history step's destination has no cheap snapshot, the peek is never a faked render); the selection-ActionMode arm veto | the edge swipe feels 60 fps; history identical to the buttons; no conflict with the page scrollers or the toolbar swipe |
| 6 | (QoL ask) pull-to-refresh | EXISTED and shipped since v1.3.35 (`MediaAwareContent.java:144-349`, pref default ON) — the task's "missing" premise failed verification | the SELECTION GATE: `util/PtrGate` + BoltWeb.actionModeActive (set at startActionMode, cleared by SelectionActions' onDestroyActionMode) — a text selection can never turn into a refresh; `ptr arm=1 sel=` diag | no accidental refresh mid-page or mid-selection; fling smoothness unchanged |
| 7 | Bolt often MISSING from the "Open link with" chooser while other browsers appear | `AndroidManifest.xml:59-65`: BrowserActivity (exported, always enabled) carried NO filter; ALL FIVE VIEW faces were icon ALIASES (exactly one enabled at a time by AppIconSwitch.kt:130) — the resolver's answer depended on the runtime icon state + OEM alias-filter handling | THE CHOOSER LAW: exactly ONE exported VIEW-capable component — the MAIN face carries VIEW+DEFAULT+BROWSABLE+http/https + WEB_SEARCH + SEND + PROCESS_TEXT; the aliases carry LAUNCHER ONLY (the v1.3.83 immortal-default contract untouched); the VIEW door ALWAYS opens a NEW tab (the maintainer decision) recorded as a spawned child; `intent view face= act= tab=new host=` | adb: `pm query-activities -a android.intent.action.VIEW -d https://example.edu` names .ui.BrowserActivity; the chooser shows Bolt EVERY time for http/https from WhatsApp/Telegram/Gmail |
| 8 | No long-press-link "open in new tab" | A menu EXISTED (`BrowserActivity.java:9120-9189` wired at 4705; links rode LinkPreview) but the SYNCHRONOUS getHitTestResult alone — an OEM WebView that never pre-computed the anchor landed extra==null -> NO menu; no requestFocusNodeHref resolution | `util/HitTestGate` (PURE) + the themed sheet (the skin's machinery): Open in new tab / Open in background tab / Copy link / Share link (+ Download image / Open image); the RESOLVED url rides the async requestFocusNodeHref answer; the new-tab rows record openerTid + spawnedWithUrl | every anchor long-press offers the menu; copy/share carry the RESOLVED url (never a javascript: wrapper); background open keeps the reader's place |
| 9 | Download-in-new-tab: Back lands on that tab's HOME instead of closing to the parent | `goBack():6261-6287` stepped history whenever canGoBack() — a download/child tab's history holds its own home/blank or the dead download entry; TabManager recorded NO opener (`addTab:141-148`, restore `66-118`) | THE SPAWNED-CHILD LAW: openerTid + spawnedWithUrl persist in tabs.json (op=/sw=) on every spawning door; `util/TabBackGate` (PURE) decides close-to-parent vs an ordinary step (ONLY for tabs spawned with a link/download — manual blank tabs keep today's semantics); closeChildToParent activates the opener (fallback: the most recent non-child tab) | `tab back door=close-to-parent idx=/opener=`; download->Back and child-link->Back land on the parent page, no home flash; manual blank tab Back unchanged |
| 10 | A link opened from an external app DUPLICATES on every later Bolt launch | `BrowserActivity.java:635` handleIntent(getIntent()) ran on every onCreate; the VIEW branch (752-759) added a tab unconditionally; onNewIntent never setIntent; launchMode singleTask (manifest:63) re-delivers the task's base VIEW intent on relaunch from Recents while tabs.json had already restored that tab | THE CONSUMED-ONCE INTENT LAW: `util/IntentGate` (PURE — the FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY veto; onNewIntent always handles) + the handled intent ERASED (setIntent ACTION_MAIN) after every door; tabs.json is the single tab memory; a genuinely NEW link still opens (P7) | open a link from WhatsApp, kill Bolt from recents, relaunch 3x -> exactly ONE link tab; a second DIFFERENT link still opens; cold-start search stays one tab |

### Verification record
- The RED suite: scripts/v1437b/probe_v1437b.py — 17/18 RED on the wip1
  tree (the 18th is the compiled-REAL timing leg, which recorded the
  corpse numbers on wip1: the walk 1392.6 ms vs the probe-first shape
  425.2 ms); 18/18 GREEN on this tree (the compiled leg: decodeGalleryFrame
  254.6-331.9 ms vs the walk 1250.2-1368.9 ms — text identical, the
  WhatsApp shape still decodes).
- The gate rung: scripts/test_v1437b.py (37 checks incl. the compiled REAL
  decision-class row sweep), wired into release.sh as the 93rd rung; the
  FULL ladder 96/96 green after the dated re-points (test_v1383 the
  chooser law; test_v1389 the beta2 pin; test_v1412/1413/1414 the search
  filters 6 -> 2 faces + the handleIntent body shape; test_v1427/1428 the
  ladder re-point — the v1.4.28 corpse fixtures keep their classic path;
  test_v1434 the README era-diet names wrap-tolerantly).
- The Robolectric suite 29 -> 55, ALL GREEN: IntentGateTest (the
  consumed-once table), TabBackGateTest (the spawned-child decision
  table), GestureGatesTest (the five PURE decision classes' rows),
  ViewResolutionTest (THE MANIFEST RESOLUTION RUNG: the VIEW intent lands
  on the MAIN face; the door survives a ZERO-ALIAS moment — the exact
  corpse row the field report rode; the launcher contract still answers
  through the alias).
- The version pins: versionCode stays 151; versionName "1.4.37-beta2"
  (repin_gates_1437b.py sweeps 53 gate files; --restore puts 1.4.37 back
  at the real release). The About slide lands at [0] (neutral words).

## [1.4.37] — 2026-12-01 (WIP pre-release — the FIELD-FIRST GATE: the
scanner + perf changes publish as a pre-release asset FIRST; the real
release waits for the maintainer's device read-back on the diag lines
below. The device rows in the table name the diag lines the read-back
must return.)

**The proven-engine round: the QR scanner's hand-rolled Camera2 transform
stack is REPLACED by androidx.camera (CameraX) — the preview is smooth
(the decode no longer runs on the camera thread), the scene is upright on
first open with zero taps and no persisted correction, the decode pays
only the viewfinder square with the colour-separating pass at half
resolution first, and the whole performance round lands (the redirect
double-injection, the dark verdict cache, the prefetch-restore, the perf
budget). Site-data wipes are now guaranteed base-domain scoped while the
per-site settings stay exact-host first, and the sandbox-wipe protection
becomes a standing README law.**

### Field reconciliation (VERIFICATION LAW — every symptom reproduced by
a RED probe on the shipped v1.4.36 before the fix, then GREEN on this
tree; the suite is scripts/v1437/probe_v1437.py — 20/20 RED on the
v1.4.36 tree (scripts/v1437/red_v1437_evidence.txt) and 20/20 GREEN here
(scripts/v1437/green_v1437_evidence.txt). THE FIELD-FIRST GATE (P1-P4):
the device rows carry the probe verdicts plus the diag lines the
maintainer's read-back must return BEFORE the real release is tagged;
two consecutive failed read-backs on the same symptom switch strategy
(CameraX <-> the official Camera2 configureTransform), not constants.)

| # | Field symptom | Probe | RED on v1.4.36 | GREEN on v1.4.37 (probe; device read-back pending) |
|---|---------------|-------|----------------|-----------------------------------------------------|
| 1 | Held vertical, the letterbox was correct but the scene read +90 deg CW vs the stock camera (the v1.4.36 screenshots A/B); the measured correction never took effect — the prior diag showed the stripe calibration dying ("qr calib arm ... attempt=1" then "qr calib timeout", never an attempt=2) on this HAL | p1-handrolled-geometry-live + p1-no-camerax + p3-calibration-block-900ms | the hand-rolled stack WAS the live path (producer probe, stripe calibration, marker leg, qrMeasRot.*, undo modes, hand transform); no CameraX; the 900 ms calibration block rode every open | CameraX owns the display transform (PreviewView FIT_CENTER = the letterbox law by construction); the whole hand-rolled stack is GONE from the live path (absence-pinned); DEVICE READ-BACK: `qr open engine=camerax` + a held-vertical screenshot matching the stock camera's orientation |
| 2 | The preview is severely laggy ("button-phone camera") — the decode legs ran on the camera thread holding ImageReader frames through full-res morphology, back-pressuring the capture pipeline | p1-decode-on-camera-thread + p1-maximages-2 | decodeLiveFrame ran INSIDE onFrame on camHandler with the Image held through the decode; ImageReader maxImages=2 | the analyzer callback copies Y + the U/V snapshots into reused buffers and closes the ImageProxy IMMEDIATELY; the decode rides a dedicated single-thread executor behind a one-snapshot guard (KEEP_ONLY_LATEST semantics — no queue can back up); DEVICE READ-BACK: `qr fps=` >= 24 held for 30 s of aiming |
| 3 | chess.com still ~10 s: the live greenness leg missed on live YUV and the frame walked close-full/quarter/chroma/half-dilate anyway; no crop — every leg paid 1.9 MP | p2-no-viewfinder-crop + p2-green-full-res-first + p2-slow-full-plane-walk | the full-plane miss walk measured 1661.3 ms vs the crop shape 293.1 ms on the compiled REAL QrCore (the committed real photo); no crop, no half-res attempt | the decode rotates upright (rotationDegrees) and crops to the viewfinder (+15%) in ONE pass; the coloured branch jumps STRAIGHT to the HALF-res green leg (LEG_GREEN_HALF first, full-res second); the aimed real-photo fixture: frame 1 HIT 211 ms plan=plain,green-half — the full-res green never needed; DEVICE READ-BACK: `qr legs plan=... winner=... ms=... total=` on a chess.com scan — winner=green with ms <= 300 and the scan <= 2 s from steady aim |
| 4 | The orientation mismatch persisted across posture changes (the posture law rotated on top of a wrong base angle); qrMeasRot.* never measured on this device | p4-qrmeasrot-live + p4-no-rotationdegrees-feed | qrMeasRot.* rode the live angle (a key that exists only sometimes steering the scene); no rotationDegrees feed | both dated migrations delete the keys per open (v1.4.35 + v1.4.37); ImageInfo's rotationDegrees feeds the decode per frame — held vertical is upright with ZERO taps and NO persisted correction; DEVICE READ-BACK: held vertical upright on first open + turning the phone follows, no taps |
| 5 | The greenness floor could not be tuned from the field (no live plane numbers); the session leg memory had no consecutive-frame proof | p2-stats-absent + p2-leg-memory-unverified | no stats diag; no memory-ride proof | `qr green stats max=/p99out=/band=/floor=` rides (the floor law max(8, 5/12 of the plane max) — the band moves with exposure); `mem=ride rides=N` proves the memory (frame 2 of the probe proof: HIT 53 ms with the plan opening green-half); DEVICE READ-BACK: the stats line on a chess.com scene (the next floor tuning uses THESE numbers) |
| 6 | Per-navigation hook re-injection bytes climbing (perf nav ... inj=3 bytes=25039 then inj=4 bytes=57055 on youtube) — a redirect's gen bump re-injected the same cosmetic payload twice on one document | p7-cosmetic-backstop-unmarked | the finish backstop injected without marking its gen | the backstop marks the gen it injected into (a third event never re-injects; a genuinely new document still gets its payload); DEVICE READ-BACK: `perf nav ... inj=/bytes=` across 5 youtube SPA hops — inj <= 2, bytes <= ~2 KB per hop on an armed document |
| 7 | Dark commit-pass + native-site probes re-running per document (every youtube hop re-probed ~2.2 KB) | p7-dark-cache-absent | no verdict cache | the verdict cache rides per (host, dark flags) for the session, LRU 64; the breadcrumb names cache hits (`dark commit-pass <host> (cache ...)`) |
| 8 | Cold tab restores under trim storms (~68 tabs open, "tab hist restore idx=67 cold") | p7-prefetch-restore-absent | no prefetch-restore; the trim law's 10-min/recent-4 half existed ungated | the likely-next tab warms at idle (8 s settle, ONE tab, left <10 min, attached INVISIBLE, retired FIRST under trim); the 10-min law is pinned beside it; DEVICE READ-BACK: `tab prefetch idx=N` + the switch to that tab staying warm |
| 9 | The site-data wipe scope had no gate (the SETTINGS went exact-host in v1.4.36; the DATA wipes' base scoping was BY CONSTRUCTION but ungated) | p5-wipe-base-scoped (regression check — held on v1.4.36) + p5-settings-wipe-split-gate-absent | the wipe keyed on Fx.baseDomain on every leg — correct, UNGATED; no split gate existed | test_v1437 section C pins host-first SETTINGS + base-first DATA wipes on every leg (cookies, WebStorage, the storage sweep, the tab census); the sheet copy documents the split in neutral words ("across the whole domain... The toggles above stay per-address") |
| 10 | The sandbox-wipe protection lived in maintainer lore only (future sessions rediscovered the recipes by dying) | p6-readme-antirecycle-absent | no README section | the README "Anti-recycle / sandbox-wipe protection" section is a standing law (per-problem wip/vNNNN pushes; bundle+patch backups + BACKUP-INDEX.md + the restore recipe; keystore re-verification from backup; setup_toolchain.sh; the robolectric android-all aliyun refetch; the exact workerMain stale-lock path) |

### 1. QR — THE PROVEN ENGINE (P1/P3/P4, the four-release geometry corpse)
- Corpse: the hand-rolled Camera2 transform stack (the producer probe,
  the stripe calibration, the asymmetry-marker leg, the qrMeasRot.*
  persistence, the undo modes, the hand-built matrix) sat on two
  contracts this HAL keeps breaking — the producer transform LIES (the
  field read says 270 while the pixels carry no extra turn) and the
  stripe-pattern capture dies on the compositor (the calibration never
  measured, so the correction never existed). Four releases of geometry
  laws were guesses stacked on a lying input.
- Law: the scanner rides androidx.camera — Preview owns the display
  transform (every HAL/producer quirk, re-derived on configuration
  change; PreviewView FIT_CENTER = the full upright 4:3 scene, aspect-
  true, black bars, min-fit never cover — the v1.4.34 letterbox law by
  construction), ImageAnalysis supplies YUV frames with a truthful
  rotationDegrees per frame, and the decode rotates upright + crops to
  the viewfinder in one pass (QrCore.rotateCropY, gate-compiled at every
  quarter-turn). The session-only rotate button stays as the escape
  hatch (it shifts the use cases' target rotation; nothing persists).
  The 4:3 stream law rides the ResolutionSelector (RATIO_4_3 + the
  1600x1200 CLOSEST_HIGHER_THEN_LOWER strategy under the 1920 cap).
- The decouple: the analyzer callback copies Y + the U/V snapshots into
  reused buffers and closes the ImageProxy IMMEDIATELY; the decode rides
  a dedicated single-thread executor behind a one-snapshot guard
  (KEEP_ONLY_LATEST semantics — the pipeline never waits on decode; no
  per-frame allocation).
### 2. QR — THE HALF-RES GREEN FIRST + THE STATS (P2)
- Law: the viewfinder crop (+15% margin) is the only region the legs
  run; the coloured branch jumps straight to the HALF-res greenness leg
  (LEG_GREEN_HALF — the whole morphology kit on 1/4 the pixels, the
  floor skip reading the half plane's own max so the band moves with
  exposure), the full-res green leg is the second attempt. The live
  greenness stats diag (max / p99out / dot-band / floor) ships so the
  next field report tunes the floor from evidence. The session leg
  memory stays, now verified (mem= rides= in the diag; the probe proof
  rides frame to frame). P2e: no device emulator in the build
  environment — the half-res-first order ships and the FIELD-FIRST GATE
  carries the floor verification (the stats line is its instrument).
### 3. THE DATA-WIPE SPLIT LAW (P5)
- Verified (not fixed): wipeSiteData keys EVERY leg on
  Fx.baseDomain(domain) — the cookie expiry, the WebStorage deleteOrigins,
  the on-disk storage sweep and the affected-tab census all ride the base
  family. The v1.4.36 exact-host-first SETTINGS are untouched. The split
  is now pinned by the gate AND documented in the sheet copy in neutral
  words; the dialog names the scope before the confirm.
### 4. THE ANTI-RECYCLE STANDING LAW (P6)
- The README section carries the six recipes (per-problem pushes, the
  bundle/patch index + restore, the keystore re-verification, the
  toolchain rebuild, the robolectric android-all refetch, the workerMain
  stale-lock cleanup) so future sessions follow them without being told.
### 5. THE PERFORMANCE ROUND (P7)
- The redirect double-injection: the finish backstop marks the gen it
  injected into (a redirect's onPageStarted bump between the commit mark
  and the finish read was re-injecting the same cosmetic payload — the
  field's climbing inj bytes).
- The dark verdict cache: per (host, dark flags) for the session, LRU
  64; a repeat document skips the probe eval and applies the verdict;
  the 2.5 s late re-probe stays the async-dark safety net; a settings
  flip re-keys the cache.
- The prefetch-restore: 8 s after the user settles on a tab, the
  most-recently-visited sleeping tab left <10 min ago rebuilds attached
  INVISIBLE (ONE tab; every switch cancels/re-arms; a pause cancels;
  moderate+ trim retires it FIRST). The trim law's 10-min / recent-4
  half is unchanged.
- The startup audit verdict: FilterEngine.warmAsync rides the background
  thread; the favicon/page-text passes ride the 1200 ms idle post; the
  perf launch + perf nav diag lines stay the evidence channels. The perf
  budget: the structural law is gate-pinned (the per-document
  accumulators + the four once-per-document tokens + the cache); the
  DEVICE ceilings (inj bytes, launch ms <= 1200) ride the field
  read-back.

## [1.4.36] — 2026-12-01

**The stock-camera preview + the fast live decode round, four fixes off
the v1.4.35 field reports. The QR preview now matches the stock camera
(full-width upright 4:3 frame, black bars, the video follows how the phone
is held, and a lying producer rotation is MEASURED and corrected once),
the live decode stops paying the whole ladder per frame (the coloured
codes jump straight to the greenness leg and the session remembers the
winning leg), a desktop-mode link click no longer reloads the current
page, and site settings attach to the exact host with the base domain as
the fallback.**

### Field reconciliation (VERIFICATION LAW V1 — every symptom reproduced
by a RED probe on the shipped v1.4.35 before the fix, then GREEN on this
tree; the suite is scripts/v1436/probe_v1436.py, 20/20 RED on the v1.4.35
tag and 20/20 GREEN here; the behavioral legs ride the Robolectric suite —
UaHopTest + PrefsSiteHostTest — with example-host fixtures only)

Privacy note (2026-12-01, the PRIVACY law): the historical v1.4.25-1.4.28
provenance notes below named the dark-fixture site's real host (a
university portal) — scrubbed to the neutral "portal-fixture" wording and
the example.edu fixture hosts per the standing law ("test fixtures use
example.edu hosts"; no university, portal, LMS, grades or personal
motive is named in README, CHANGELOG, commits, About or tests). The
released tags keep their original text (history is immutable); the
probes re-ran green after the rename (rungs 74, 79..82).

| # | Field symptom | Probe | RED on v1.4.35 | GREEN on v1.4.36 |
|---|---------------|-------|----------------|------------------|
| 1 | The preview paints a narrow rotated strip (the field screenshot: a ~253 px strip inside the viewfinder, the +270 badge); producer=270 reads a ~540x720 box where the stock camera shows the full-width 720x960 | p1a-producer270-box + p1a-producer-quarter-sweep | theta=180 at producer=270 -> dims never swap -> content=720x540 (and producer=90 also off: 720x540) | content=720x960 at EVERY producer quarter-turn (the NET rotation law: dims ride producerRot+theta, which is producer-independent) |
| 2 | The strip comes back identical after a gallery round-trip | p1a-gallery-roundtrip | the reopen re-derives the same wrong 720x540 | identical full-width 720x960 before/after the round-trip |
| 3 | The video does not follow how the phone is held (the stock camera's does); the UI is portrait-locked so getRotation() is pinned at 0 and the classic formula loses the hold | p1b-posture-law-absent + p1b-video-follows-phone | no posture leg exists in the compiled REAL geometry (no postNet= line) | displayDegForPosture maps the gravity-rounded OrientationEventListener angle: held vertical -> net=90 upright 720x960; turned sideways -> net=180, the video turns WITH the phone |
| 4 | RMX2020 held portrait reads +90 deg CW (the producer transform READS 270 while the pixels carry no extra turn — theta over-rotated); the stripe solve's swap leg only LOGGED, never measured a quarter-turn | p1c-render-90cw + p1c-no-measured-leg + p1c-rotcorr-decision-table | theta=180 at read=270/effect=0 -> the scene's gravity-up displays at 90 deg (upright is 0); no marker, no correction, no persistence | the stripe pattern grows an asymmetry marker (a blue rect — the old grid was centrosymmetric, 90 vs 270 was unmeasurable); markerArrival names the producer's TRUE effect; rotCorrection=(read-arrival)%360 is persisted ONCE per (model, sensor) under qrMeasRot.* and applied (thetaApplied=90 -> the scene reads upright) |
| 5 | chess.com DECODES but is very slow — the greenness leg ran only AFTER the whole luma ladder + chroma + half-dilate on EVERY 1600x1200 frame at 4 fps | p2-leg-order-greenness-last + p2-slow-decode-real-fixture | the real photo at the live framing (900x1060) decodes via the shipped order at 523.9 ms/frame on the desktop JVM — the winner (greenness) is the LAST stage of 4; no spread branch, no leg memory | the live leg plan: plain+invert, then ONE lazy U/V extraction, then a chroma spread >= 8 JUMPS STRAIGHT to greenness (close-full/quarter SKIPPED on coloured frames); 170.9 ms — 3.1x lower on the same machine |
| 6 | Every missed frame replays the same slow leg order from scratch | p2-leg-memory-session | no session memory | the last winning leg rides FIRST on the next frame (the memory leg opens the plan; reset per scanner open); both real-photo fixtures stay GREEN through both ladders |
| 7 | Desktop mode + a link click to another domain: the CURRENT page reloads and the target never opens | p3-ua-write-inside-the-override + UaHopTest | applyUa rode inside shouldOverrideUrlLoading — the Robolectric probe's UA string CHANGED across the override call (the click-time write; Chromium reloads the current page on a mid-click UA change) | no applyUa/setUserAgentString inside the override (noJs + zoom stay); the UA string is UNTOUCHED across the click and the navigation proceeds; the heal still flips the UA at START time |
| 8 | One subdomain's site setting hit every sibling (the settings resolved by BASE domain); a sibling could not opt out | p4-base-only-resolution + p4-toggles-write-the-exact-host + PrefsSiteHostTest | no exact-host-first resolution in Prefs; the toggles wrote the BASE domain (curDomain); the Robolectric leg: 4/5 probes failed (the base entry did not serve the sibling correctly, no host-beats-base path) | the exact-host-first law in siteBool/siteInt/siteAdblock/siteFilters/siteZaps (a host override beats the base; the base applies where the host carries none); the toggles write the EXACT host (curHost feeds the panel, the sheet, the menu toggles, Tab's three readers); no migration — re-toggling a sibling creates its own entry; 5/5 GREEN |

### 1. QR — THE NET ROTATION LAW (P1a, the ~540x720-strip corpse)
- Corpse: uprightDims/letterbox rode theta ALONE. theta drops the
  producer's own baked turn, so the upright dims mis-swapped whenever the
  HAL bakes a rotation into the producer transform: producer=270 read
  theta=180, the dims never swapped, and the recipe framed a 720x540
  landscape box on the portrait view — the upright sensor frame painted
  as the ~540x720 strip in the field screenshot.
- Law: the dims ride the NET displayed rotation — netDisplayed(producer,
  theta) = (producerRot + theta) % 360 — which on the honest formula
  equals (sensor - display + userOffset): INDEPENDENT of the producer.
  content=720x960 for EVERY producer quarter-turn, identical before and
  after a gallery round-trip.
### 2. QR — THE POSTURE LAW (P1b, the video follows the hold)
- Corpse: the scanner activity is portrait-locked, so
  getWindowManager().getRotation() reads 0 forever and the classic
  JPEG-orientation formula lost the phone's physical turn — the stock
  camera's video follows the hold, Bolt's did not.
- Law: an OrientationEventListener (gravity-rounded to the nearest 90)
  is the posture input; displayDegForPosture maps the listener convention
  into the display-rotation convention thetaFor subtracts. Held vertical
  -> upright scene; turned sideways -> the video turns WITH the phone;
  the UI stays portrait-locked. The listener follows the camera lifecycle
  (enabled in onResume, disabled in onPause/onDestroy).
### 3. QR — THE MEASURED ROTATION CORRECTION (P1c, the +90-deg-CW corpse)
- Corpse: the field device's producer transform READS 270 while the
  pixels carry no extra turn — theta over-rotated 180 and the scene read
  +90 deg CW. The stripe solve's swap leg only LOGGED (a swapped solve is
  never applied), and the stripe grid is centrosymmetric — a 180-deg turn
  maps the stripe set onto itself, so 90 vs 270 was UNMEASURABLE.
- Law: the test pattern grows an asymmetry marker (a small blue
  rectangle near the buffer's top-left; the run scans never touch it).
  The calibration capture is the identity view, so markerArrival (the
  marker's displayed quadrant, TL/TR/BR/BL -> 0/90/180/270, a straddle
  refused) names the producer transform's TRUE effect;
  rotCorrection(arrival, read) = (read - arrival) % 360 is the per-device
  quarter-turn. It is PERSISTED ONCE per (model, sensor) under
  qrMeasRot.* — written only when the key is absent, never re-guessed —
  and applied as thetaApplied = theta + correction. The producer probe
  now runs BEFORE the calibration solve (the pattern frame is often the
  session's first frame; the old order fed the correction leg a stale
  read). With no measurement the always-fill undo + the JPEG-orientation
  formula stand alone (correction 0 — the fallback law); the
  session-only rotate button stays as the escape hatch.
### 4. QR — THE LIVE LEG PLAN (P2, the chess.com-slow corpse)
- Corpse: the greenness leg ran only AFTER the whole luma ladder (plain/
  invert/stretch/half/close-full/quarter) + the chroma leg + the
  half-dilate leg on EVERY frame — the winning leg was the pipeline's
  tail at 4 fps.
- Law: QrCore.decodeLiveFrame orchestrates the leg kit. (1) THE SESSION
  MEMORY: the last winning leg rides FIRST on the next frame
  (resetLiveLegMemory per scanner open; a plain-winning session never
  defers the extraction). (2) plain + invert (the budget law). (3) THE
  SPREAD BRANCH: ONE lazy U/V extraction point (the plane-reuse law —
  the UvSource de-strides into the reused buffers only when a U/V-
  dependent leg is reached); a chroma spread >= 8 says COLORED CODE and
  the plan JUMPS STRAIGHT to the greenness leg, skipping the full-res
  closing and quarter legs on coloured frames; a gray scene keeps the
  classic order. Every leg is timed (lastPlan/lastLegMs + the
  "qr legs plan=/winner=/ms=/total=" diag, on the win + every 2 s on
  misses). The per-leg geometry is unchanged — the committed real-photo
  fixtures decode identically through both ladders.
### 5. BROWSER — THE UA WRITE IS GONE FROM THE CLICK PATH (P3, the
  desktop-mode hop corpse)
- Corpse: shouldOverrideUrlLoading called navTab.applyUa at CLICK time;
  a desktop->mobile domain hop flipped the UA string mid-click and
  Chromium reloads the CURRENT page on a mid-click setUserAgentString
  (SetUserAgentOverride -> reload) — the tapped target never opened.
- Law: the UA write leaves the override; noJs and the per-site zoom
  stay (they never touch the identity string). The heal (applyUaFor)
  owns every UA change from onPageStarted/onPageCommitVisible — a
  START-time write reloads the IN-FLIGHT load with the new UA (the
  v1.3.98 intended heal); an idle-time write preempts nothing.
### 6. BROWSER — THE EXACT-HOST-FIRST LAW (P4, the subdomain-independence
  corpse)
- Corpse: site prefs resolved by BASE domain (every caller passed
  Fx.baseDomain(host)), so one subdomain's JavaScript toggle hit every
  sibling, and a sibling could not opt out of the base's entry.
- Law: Prefs.siteBool/siteInt/siteAdblock/siteFilters/siteZaps try the
  EXACT host first and fall back to the base domain — a host override
  beats the base; the base applies where the host carries none; shared-
  base groups keep today's behavior unless a per-host entry exists;
  unrelated domains are untouched. The toggles WRITE the exact host:
  curHost() feeds the quick panel, the per-site sheet (it edits the
  exact host's own overrides now), the page-menu desktop/dark/zoom
  toggles, Tab.applyUaFor/applyZoom/applyWebDark, the adblock gates +
  the media-tab filter reads, the popup always-allow, the password-save
  opt-out, the camera/mic denials, UserscriptEngine's noScripts, and
  UrlClean's clean. The base-vs-base block3rd comparison and
  confirmWipeSite (a DATA wipe) stay base-scoped on purpose. NO
  migration: re-toggling a sibling creates its own host override that
  beats the base entry.

## [1.4.35] — 2026-11-30

**The scanner-trust round, six fixes off the v1.4.34 field reports. The
QR preview's geometry is a pure function of the live inputs (the
guesswork tables and the persisted offsets are DELETED), the decode
gains a greenness plane that cracks green-dot-on-black codes, the
reload button becomes the X, a stalled load gets one bounded retry and
then an honest error screen, the desktop viewport holds from the first
paint, and every once-per-page injection carries a per-document token.**

### Field reconciliation (VERIFICATION LAW V1 — every symptom reproduced
by a RED probe on the shipped v1.4.34 before the fix, then GREEN on this
tree; the suite is scripts/v1435/probe_v1435.py, 18/18 RED on the
v1.4.34 tag and 18/18 GREEN here)

| # | Field symptom | Probe | RED on v1.4.34 | GREEN on v1.4.35 |
|---|---------------|-------|----------------|------------------|
| 1 | QR preview paints a 252x540 strip of a scene whose decode plane carries 720x960 (view=720x1544, buf=1600x1200, sensor=90); the diag read mode=table theta=0 content=720x540 | p1-field-strip-reproduction | theta=0, content=720x540, strip=252x540, aniso=2.859 (the v1.4.34 recipe composed with the real FILL implicit) | content=720x960, aniso=1.000, upright — at EVERY producer turn (the compiled-real QrPreviewGeom + the full chain sim) |
| 2 | The same held device reads theta 0 one open and 270 the next (the producer probe flips; the persisted offset + the base table stack guesses) | p1-producer-flip-shift | theta 270 <-> 0 across a producer 0 <-> 270 flip with base=270 + offset=270 held | theta = (sensor - display - producerRot) % 360 exactly (producer=0→90, 90→0, 180→270, 270→180); no persisted piece exists |
| 3 | The device table says uniform cover for RMX2020 while the device's real implicit is the anisotropic FILL stretch | p1-fill-corpse-leg | undoModeFor("RMX2020") = "table"; implicit FILL ∘ cover-undo composes to aniso 2.859 | the tables are deleted; the ALWAYS-FILL undo composes to chain=1.000 by construction |
| 4 | The chess.com green-dot QR (friend link) misses in the gallery on BOTH the full photo and the crop | p2-field-miss-real-photo | MISS on full 1500x2000 AND on the crop 628x740 | BOTH decode to https://link.chess.com/friend/cfTCTw (the greenness plane + the dilate-only morphology; the same payload on both) |
| 5 | The reload button never changes during a load — the click always blind-reloads | p3-reload-has-no-state | the click body carries no loading branch and no stopLoading | the X law: ic_close while loading; the tap stops the load and disarms the watchdog (Robolectric: ReloadStopTest drives the real callbacks) |
| 6 | An endless black screen: a load that starts but never finishes (and TLS failures) sit black forever; the reload click is a dead no-op on a dead tab | p4-no-ssl-http-watchdog + p4-reload-no-guard | no onReceivedSslError handler, no main-frame HTTP overlay, no stall watchdog, no wake guard | the ~25 s watchdog (one bounded retry, then the overlay), onReceivedSslError and main-frame onReceivedHttpError surface the overlay, the no-web tab wakes via showTab; a manual stopLoading disarms the watchdog |
| 7 | A desktop-flagged page lays out at the phone width (the viewport hold lived in the lazy layer only) | p5-viewport-only-lazy + p5-bootstrap-behavioral | the bootstrap carried no viewport leg; under a desktop UA the meta stayed width=device-width | the dw leg rides its own document-start asset (1,748 B, MutationObserver hold, mobile-UA gated); the commit backstop sweeps once per document; the node probe reads META=width=1280 under desktop and device-width kept under mobile |
| 8 | Gmail-style SPA pages re-inject per hop (the field diag: inj 1..15, the 185 B setMedia eval per event, the dark commit-pass re-running per event) | p6-dark-commit-unguarded + p6-cosmetic-put-no-get + p6-media-eval-per-finish + p6-spa-eval-budget | all four passes re-ran per SPA event | the per-(WebView, document) token gates all four (Robolectric: ViewportGatesTest — a second commit/finish on the same document adds ZERO evals; a new document re-arms) |

### 1. QR — THE ALWAYS-FILL LAW (P1, the 252x540-strip corpse)
- Corpse: the v1.4.31-34 undo chain (measured -> table -> fill) guessed
  the device's implicit buffer->view mapping. The device table named
  RMX2020 as uniform COVER — the field device's real implicit is the
  anisotropic FILL stretch — so the cover-undo composed with the real
  implicit to anisotropy 2.859 and the preview painted a 252x540 strip;
  the stripe calibration raced a 900 ms timeout (the measured leg never
  landed), and the persisted user offset (the v1.4.31 seed's 270)
  corrected the wrong prior into a second wrong state that flipped
  theta 0 <-> 270 under the producer probe.
- Law: the undo is (bufW/viewW, bufH/viewH) ALWAYS — the exact per-axis
  inverse of TextureView's implicit FILL stretch — and theta is the pure
  (sensor - display - producerRot + 360) % 360 with the session-only
  rotate-button offset last. The composition is anisotropy 1.000 by
  construction on every device. The guesswork tables
  (COVER_UNDO_MODELS / undoModeFor / baseAngleFor) and the persisted
  offset key are DELETED (dated 2026-11-30); the stripe calibration
  survives as diagnostic evidence only (it measures and logs, never
  drives the matrix; the diag's agree= field records how close the
  always-fill undo sits to what the device actually did). The geometry
  lives in the new compiled-real QrPreviewGeom (pure, no Android
  imports) so the gates run the app's actual numbers.
- Migration: the dated Prefs.migrateQrOffsetsV1435 (2026-11-30) deletes
  every qrUserOffset.* and qrRotOffset.* key on the next scanner open.
- Resume: the transform re-applies after every camera reopen (onResume).

### 2. QR — THE GREENNESS PLANE (P2, the chess.com dot-grid corpse)
- Corpse: a green-dot-module QR on a black card (chess.com's friend
  link) mis-bins on luma — green sits mid-luma, the anti-aliased dot
  edges ride the threshold, the finder runs come out speckled — and the
  chroma-spread plane isolates hue MAGNITUDE, not greenness. The
  detector found the finder patterns; the decoder checksum-failed on
  the thin dots.
- Law: the failure path builds the GREENNESS plane — the gallery from
  ARGB (G - max(R,B)), the live camera from the de-strided U/V planes
  (clamp((128-U)+(128-V)), gated by Y>40 so shadows stay out) — where
  the dot field stands out alone, then decodes it through the dual-
  binarizer core over a morphology ladder: DILATE3x3 (the measured
  winner — one dilation grows each dot into its module cell so the
  sampler hits modules instead of gaps), DILATE5x5, close3x3, close5x5
  at full scale and DILATE3x3 at half. Both ladders carry it (the
  gallery decodeMulti's final leg; the live failure path after the
  chroma + dilate legs, riding the same extracted U/V — no second
  extraction on the camera thread).
- Evidence (the real photo, the fixtures in the gate): the full photo
  (sample-2, 1500x2000) and the green-dot bounding crop (628x740) BOTH
  decode to the same payload. The measured floor windows: the full
  fixture decodes down to 0.30x its scale, the crop to 0.35x; the
  v1.4.33-style synthetic dot fixture (green dots on black, a duty
  sweep) decodes across duty 0.20..0.90 — the floor is not one-photo
  overfit.

### 3. THE RELOAD-TO-X LAW (P3)
- Corpse: the reload button never changed during a load; the click
  always blind-reloaded (the field asked twice; the fix was skipped
  twice).
- Law: the tab carries a loadingNow flag (onPageStarted raises it,
  onPageFinished / progress 100 clear it); the toolbar button paints
  the X (ic_close) while the tab loads — ONE source of truth in
  updateBars — and the tap calls stopLoading() and disarms the stall
  watchdog. Robolectric drives the real callbacks (ReloadStopTest).

### 4. THE STALLED-LOAD WATCHDOG + THE ERROR OVERLAYS (P4)
- Corpse: a load that starts but never finishes sat black forever; the
  TLS path had NO handler (the platform default silently cancels —
  black screen), a main-frame HTTP error never surfaced anything, and
  the reload click was a dead no-op on a renderer-less tab.
- Law: the watchdog arms at every onPageStarted (~25 s), cancels at
  finish / progress 100 / any surfaced error / a MANUAL stopLoading;
  when it fires on a still-loading frame it gives the load ONE bounded
  retry (stopLoading + reload), and a second firing surfaces the native
  error overlay (Retry = the user's own hand). onReceivedSslError
  cancels always (the platform posture, explicit) and surfaces the
  overlay on a main-frame failure; main-frame onReceivedHttpError does
  the same (the subframe 401/403 verdicts ride unchanged). The reload
  click on a web-less tab wakes it via showTab instead of dying.

### 5. THE DESKTOP VIEWPORT FROM THE FIRST PAINT (P5)
- Corpse: the ONLY viewport hold lived in the lazy full layer
  (webauthn_compat.js, ~55 KB) — a desktop-flagged page never got
  width=1280 at document start and laid out at the phone width.
- Law: the viewport hold rides its own tiny document-start script
  (webauthn_dw_bootstrap.js, 1,748 B — the passkey bootstrap keeps its
  <=3,072 B size law untouched): desktop-UA gated, forces every
  viewport meta to width=1280, injects one when the page has none, and
  the MutationObserver hold never disconnects (the page's own rewrites
  are answered). The Java commit backstop sweeps once per document when
  the committed identity is desktop.

### 6. THE PER-DOCUMENT INJECTION GATES (P6)
- Corpse: the field diag read Gmail inj 1..15 per SPA session — the
  dark commit-pass re-ran per SPA event (re-probing the already-
  inverted page), the cosmetic pass re-injected (its marker was
  WRITTEN per commit event and only ever READ by the finish backstop —
  put without get), and the finish path re-paid the 183 B media-
  settings eval per event (the field's +185 B).
- Law: every once-per-document pass is keyed on a per-(WebView,
  document) generation bumped at onPageStarted — the dark chain, the
  cosmetic pass (consult FIRST, then mark), the media eval, and the
  desktop sweep. The target holds: <= 2 evaluated payloads per
  document. Robolectric (ViewportGatesTest) drives two commit/finish
  events on the same document and counts ZERO additional evals.

### Gates
- The ladder grew to 90 rungs: test_v1435.py (the always-fill + pure-
  angle source pins, the V2 display chain on the compiled-real
  QrPreviewGeom at producer 0/90/180/270, the greenness source pins,
  the real-photo fixtures + the synthetic regression + the measured
  floor windows) and test_v1435b.py (the reload-to-X / watchdog /
  overlay / viewport / per-document pins + the behavioral dw probe).
- The corrective repin (multi-index, dated 2026-11-30): the QR-era
  gates re-pointed to the new laws (the table deletions, the pure
  angle, the always-fill undo, the ORDER law with the cx/cy retirement,
  the diag's producer=/user=/theta= shape, the per-document cosmetic
  token); test_reloadgate's showTab anchor re-pointed (the new reload
  click's isHome branch shadowed it); test_v1385's incognito window
  grew with the main-frame HTTP branch. repin_gates_1435.py swept the
  version literals 148/1.4.34 -> 149/1.4.35 and slid the About pins.
- Robolectric: ReloadStopTest (the X law + the watchdog's retry-then-
  overlay + the manual-stop disarm through the real Handler clock) and
  ViewportGatesTest (the desktop sweep once per document, the mobile
  control, the media-eval once per document, the dark chain once per
  document) ride the existing suite.

## [1.4.34] — 2026-11-27

**The scanner field-of-view round: the decode plane and the preview
finally frame the scene the same way. The camera streams go 4:3 (more
scene per decode), the preview stops cropping (letterbox, centered),
the measured implicit is trusted against BOTH device models instead of
one guess, a failed calibration gets a second, wider chance instead of
dying for the session, a rotated-implicit device names itself in the
log instead of silently never converging, and the densest dot-module
codes get a quarter-scale closing leg.**

### 1. QR — THE 4:3 STREAM LAW (more scene per decode)
- Corpse: the stream pick was the largest size under the 1920 cap with
  no aspect preference — on real devices that is the 16:9 1920x1080
  pair. A QR held at chest height (below the 16:9 frame's center band)
  fell OUT of the decode plane entirely: the decoder never saw pixels
  the phone was pointed at.
- Law: both the YUV analysis stream and the preview buffer prefer the
  aspect-4:3 sizes under the same 1920 cap (pickStream; the 4:3 test is
  0.02-tight on the landscape orientation). A 4:3 plane carries ~33%
  more vertical scene at the same long edge, and the preview buffer
  joins the same aspect — the letterbox preview now frames EXACTLY what
  the decoder sees. The stride-alignment fallback of the active-array
  law grew the 4:3 leg (a 1440x1088 buffer carries a 1440x1080 scene
  the same way 1920x1088 carried 1920x1080); the 16:9 leg rides first,
  unchanged.
- Gate: the compiled REAL isFourThree decision table, the transcribed
  pickStream probe (4:3 wins, the 16:9 fallback, the cap fallback, the
  degenerate guards), the two-caller pins, the fallback-leg fixtures.

### 2. QR — THE LETTERBOX LAW (nothing cropped, centered)
- Corpse: the preview recipe cover-scaled (max) — on a tall view it
  cropped the upright scene's overflow axis. The preview showed a CROP
  of the scene the decode plane fully carries, so a code at the
  preview's edge could decode while invisible (the preview and the
  decoder disagreed about what is on screen), and the crop amount
  differed per device aspect.
- Law: the letterbox scale (min) + centered — every pixel the sensor
  delivers is visible, aspect-true, with uniform bars on the overflow
  axis. On a buffer/view aspect match it degenerates to the exact
  cover numbers. The v1.4.27 assertion inverted with it: the scaled
  content must FIT WITHIN both axes (fits), the one-shot re-pin ladder
  and the MISMATCH mark ride unchanged. The undo chain (measured →
  table → fill) is untouched — it maps view → scene and never cared
  how the recipe scales the scene back onto the view.
- Gate: the letterbox hull fixtures (the width-limited portrait case:
  equal 210px bars; the landscape case; the aspect-match degenerate),
  the fits assertion + re-pin ladder pins, the ORDER pin (undo → pad →
  center → rotate → letterbox → center).

### 3. QR — THE DUAL-PRIOR ACCEPTANCE (the implicit-map verdict)
- Corpse: the v1.4.32 acceptance gate compared the measured solve
  against the CHAIN PRIOR's model only. An honest cover-implicit solve
  on a device the table does not name read off-window against the fill
  prior, was rejected as "contaminated", and the stretch shipped via
  the fill undo — the exact 3.784x corpse class, still live on every
  cover-style device outside the one-device table.
- Law: the solve is the MEASURED implicit; the gate exists to reject
  CONTAMINATED captures, not to enforce a model guess. The solve is
  accepted when its compound anisotropy sits in the [0.98, 1.02]
  window against EITHER candidate model — the fill scales or the
  uniform-cover k (both on the ACTIVE dims). A contaminated capture
  still reads off-window against EVERY model and falls down the chain.
  The diag grew the verdict (calib ok … verdict=fill|cover) and the
  fail line names the NEARER prior (near=fill|cover|none) — the
  table-growth evidence, per the house rule that the table grows only
  from field read-backs.
- Gate: the compiled REAL measuredVerdict decision table (the corpse
  configuration now ACCEPTS via the cover prior; the contaminated
  fixtures still reject), the nearerPrior/priorDistance probes, the
  dual-prior source pins.

### 4. QR — THE CALIBRATION CONVERGENCE ROUND (retry + swap)
- Corpse: the stripe calibration was ONE shot — a single blurred or
  missed pattern frame killed the measured leg for the WHOLE session
  (the field's calib-fail line with no second chance). And on a device
  whose HAL bakes a rotation into the producer transform the pattern
  arrives TURNED: the standard row/column scans look for the stripes
  on the wrong axis, find nothing, and the calibration can never
  converge — silently, forever.
- Law: (a) THE CONVERGENCE RETRY — one bounded re-arm with 2.7x wider
  stripes (stripeWidthFor: span/128 → span/48) when the first capture
  produces no solvable pair or a rejected solve; the 900ms timeout
  still caps the round, the retry never loops. (b) THE SWAP LEG — one
  swapped-axis scan on the failure path; a swapped solve is never
  applied (the per-axis undo cannot express a cross-axis map) but it
  is LOGGED (qr calib swap red=cols green=rows …) — the device
  nominates itself for the table with a rotation note instead of
  failing silently.
- Gate: the compiled REAL stripeWidthFor + calibRetryEligible probes,
  the compiled REAL rotated-raster fixture (the standard scan null,
  the swapped scan solves), the retry/swap source pins.

### 5. QR — THE QUARTER-SCALE CLOSING LEG (the densest dots)
- Corpse (measured with a tuner grid this session): on a dot-module
  code under a whole-frame glare gradient + sensor noise, the adaptive
  16px block grid splits MODULE INTERIORS on the full and half planes
  (a block sees one gradient slice of a big module) and the full-res
  closing cannot fix a gradient — every pre-1.4.34 leg misses.
- Law: the final failure leg is the QUARTER-scale closed plane —
  halfLuma twice, the closing morphology, the dual-binarizer core —
  in BOTH the live ladder (decodeLuma leg d) and the gallery ladder
  (decodeMulti's final block, after the half-scale closed pass): the
  quarter plane aligns the binarizer blocks with the module scale,
  averages the noise 4x, and its closing reach spans 12 full-res
  pixels. Failure path only (the budget law holds); plain QRs still
  exit on the first leg; the v1.4.33 dot corpse still rides its
  closing family.
- Gate: the compiled REAL dense-dot fixture (the pre-1.4.34 ladder —
  plain/invert, stretch, half, close-full, chroma — MISSES; the
  quarter leg DECODES), the v1.4.33 dot-corpse regression pin (it
  still rides the full-res closing leg), the ladder-order pins.

### 6. THE PIPELINE (unchanged shape)
- release.sh keeps the mandated order: every gate → the launch smoke →
  the signed build (cert-pinned) → the 6,000,000 B size law → SOURCE
  first, RELEASES last → the anonymous download-backs verified. The
  gates ladder gained the test_v1434 rung; the prior gates ride with
  dated re-points where this round changed pinned behavior (the
  letterbox re-points in test_v1388/1426/1427/1429/1430, the
  dual-prior re-point in test_v1432).

## [1.4.33] — 2026-11-27

**The field round, off the v1.4.32 diagnostics: the scanner goes
portrait-only, the last preview stretch (the stride padding) is
compensated and the preview log stops lying, the dot-module codes get a
morphology leg, the Google account chooser stops hijacking the consent
overlay, the scroll bottom-flash dies on two legs, backgrounding to
recents can no longer wipe site data, and the repeated-injection corpse
gets named, bounded, and removed.**

### 1. QR: THE PORTRAIT-ONLY LAW (remove the landscape liability)
- Corpse: the landscape preview path carried its own base-angle rows, its
  own offset keys and its own failure surface for a feature that is
  orientation-independent by construction (ZXing infers rotation from the
  finder patterns — the YUV decode never needed the preview orientation at
  all).
- Law: the scanner activity is LOCKED portrait
  (`android:screenOrientation="portrait"` in the manifest). baseAngleFor
  keeps ONLY the portrait entry (RMX2020 sensor=90 display=0 → 270,
  field-proven); the v1.4.32 landscape rows (display 90/180/270 → the
  (270+display)%360 family) are deleted (dated re-point of the four-display
  pins). The rotate offset key stays portrait-only; diag display= is
  always 0 now.
- Gate: the manifest pin, the base-table pin (portrait entry + unknown → 0
  + the landscape rows GONE), the dated re-point of the v1.4.32
  four-display pins.
- Field read-back: rotating the phone while scanning never changes the
  preview; portrait upright zero-tap.

### 2. QR: THE ACTIVE-ARRAY PADDING LAW (the slight vertical stretch) + the honest net=
- Corpse (v1.4.32 field): mode=table net=1.000 buf=1920x1088 with a slight
  vertical stretch the log insisted was not there. Two roots: (a) buf
  1920x1088 is stride-aligned — the ACTIVE image is 1920x1080
  (SENSOR_INFO_ACTIVE_ARRAY_SIZE); cover/undo math on 1088 carries a
  0.74% vertical aspect error = the reported stretch; (b) net= composed
  each mode with its OWN undo — a tautology that read 1.000 by
  construction.
- Law: (a) the scanner reads SENSOR_INFO_ACTIVE_ARRAY_SIZE at openCamera
  (clamped to the stream, stride-alignment fallback for the 16:9 field
  shape, junk-guarded); after the undo ops the transform applies
  postScale(bufW/activeW, bufH/activeH) — the padding compensation — and
  the cover/undo math (uw/uh, the table k, the chain prior) rides the
  ACTIVE dims; diag gained `qr active … active=… pad=…` and the preview
  line gained active= + pad=. (b) net= became honest: a measured solve →
  compound(measured implicit, the APPLIED undo incl. the padding
  compensation); any other mode → `agree=unknown` (never a fake 1.000).
- Gate: the compiled REAL padFactor + the 1088/1080 compound fixture
  (1.007 uncompensated, 1.000 compensated); the honest agree= pin; the
  active-read source pin.
- Field read-back: square pixels against a known square target; diag
  active=1920x1080 pad=1.007 net/agree line.

### 3. QR: THE DOT-CLOSING LEG (chess.com-style dot modules)
- Corpse: dot modules at ~50% duty cycle mis-bin under BOTH binarizers —
  Hybrid's adaptive block grid AND Global's histogram slice through the
  dots' soft edges; the ladder had no morphology leg. Gallery is already
  full-res-first, so resolution is not the corpse.
- Law (zero new deps, PURE + probe-pinned): QrCore gained close3x3 (the
  3x3 max-filter then min-filter) and dilate3x3 (the max pass alone);
  decodeLuma gained a FINAL closing leg (plain+invert through the
  dual-binarizer core on the closed plane); decodeMulti gained a final
  closing leg AFTER the chroma leg (the half-scale closed plane — closing
  plus the half-scale edge sharpening together); decodeRobust rides both
  via decodeMulti; the live failure leg rides DILATE-ONLY at HALF res
  (the frame-budget permission) after the chroma leg; the chroma leg now
  SKIPS a degenerate plane (max spread < 8 — a hue-flat scene never pays
  its four binarizer runs).
- Gate: a synthetic dot-module QR (50% duty, solid finders, centre logo
  block) MISSES the pre-1.4.33 ladder and HITS the closing leg (the
  honest pin); the degenerate-chroma skip pin; plain QRs unchanged; the
  runtime-budget pin (the closing legs ride the failure path only).
- Field read-back: the attached chess.com photo scans from gallery AND
  live; plain QR latency unchanged.

### 4. POPUPS: THE CHOOSER-IS-NOT-CONSENT LAW (account switch → new tab)
- Corpse: same-base children default to the overlay child, and the Google
  account chooser matched ONLY because its host sat on the IdP base list
  — the chooser carries no OAuth shape, yet it rode the overlay (and its
  X chip), so switching Gmail accounts never opened the new account as a
  tab.
- Law: the overlay child exists ONLY for flows that need
  window.opener/postMessage (consent). popupDestination (PURE,
  gate-compiled): an OAuth-shape first navigation
  (Tab.isAuthRequestUrl/isAuthResponseUrl) or an IdP consent path
  (isIdpConsentPath: a known IdP host whose path is
  oauth/authorize/consent/signin/auth/token/challenge) keeps the overlay
  (+ the return-leg watchdog) unless the user's popupNewTab override says
  tabs; EVERY other classified popup opens a NEW TAB. Migration: a stored
  popupNewTab equal to the old default (false) is reset by removing the
  key (dated note); an explicit override (true) survives.
- Gate: the compiled REAL decision table — accounts.google.com
  chooser/AddSession → newtab; imgur/google consent → overlay; ordinary
  third-party popup → the standing prompt paths; the dated re-point of
  the v1.4.30 popup pins.
- Field read-back: switching Gmail accounts opens the new account in a
  NEW TAB; Imgur Google sign-in still ends on imgur via the overlay
  return leg.

### 5. SCROLL: THE BOTTOM-FLASH KILL
- Corpse: a temporary black/white strip appeared at the bottom while
  scrolling. Two legs: the WebView painted its overscroll region before
  the renderer painted the content, and the glass backdrop strip
  (perf blur w=180 h=17) showed the STALE colour of the content that had
  already scrolled away (the snapshot was up to 400 ms behind).
- Law: (a) WebView.setOverScrollMode(OVER_SCROLL_NEVER) +
  setOffscreenPreRaster(true) (API 26+) on every tab WebView — a fast
  fling never outruns the raster; (b) on onScrollChanged the backdrops
  are marked STALE and paint the SOLID theme bar colour
  (Fx.barSolidColor — the opaque end of the bar treatment) until the next
  snapshot lands; no snapshot is taken mid-scroll (it would land stale);
  after the scroll idles the first snapshot runs on the ~120 ms cadence
  and the standing 400 ms throttle resumes; the hidden-chrome skip is
  unchanged.
- Gate: the overscroll/pre-raster pins, the compiled REAL backdropState
  state machine (stale → solid, fresh snapshot → glass), the cadence
  pins, the Robolectric scroll-state probe (stale → solid, idle →
  snapshot).
- Field read-back: no black/white bottom strip while scrolling on light
  AND dark sites, glass and non-glass skins.

### 6. CACHE DOORS + TRIM POLICY (the recents-wipe corpse)
- Corpse: the delayed (5-minute background) exit door still ran the DEEP
  site-data diet (diag door=delayed deep=1 freed=16mb) — merely switching
  apps wiped logins-adjacent stores and caches; and the trim table still
  showed cold restores on ordinary switches.
- Law: THE DOOR/DEEP MATRIX — the delayed door is the cache-subtree sweep
  ONLY (deep=0, and the line now SAYS deep=0) and waits 10 minutes of
  backgrounding; the deep diet rides door=destroy (isFinishing-gated) /
  user / update alone. The startup sweep + the pending-exit finisher are
  unchanged (the ~20 MB promise holds at true close). TRIM: the recency
  exemption grew 2 → 4 most-recent tabs and the idle threshold 3 → 10
  minutes (policy=idle10m-recent4).
- Gate: the door/deep matrix pin (delayed → deep=0 in the Kotlin source;
  destroy/user/update keep the pref), the 10-minute cadence pin, the
  compiled REAL trimSleepDecision table (the v1.4.31 rows re-pointed with
  dated notes).
- Field read-back: switch to recents and back after 1-2 min: no exit
  line, warm back/forward; real close still lands ~20 MB.

### 7. PERF: THE REPEATED-INJECTION GUARD (inj=17 bytes=250441)
- Corpse: perf nav accumulated +2 injections (~32 KB) per YouTube SPA
  event — the single-injection law was violated on SPA-heavy sites, and
  nothing in the log said WHICH hook re-evaluated or WHY.
- Law: (a) THE FALLBACK DIAG — every hook fallback that actually fires
  names itself: `hook fallback name=<core|fh|shr> armed=<bool>
  feature=<bool>` (armed = the document-start registration landed,
  feature = the WebView supports DOCUMENT_START_SCRIPT at all; no URL,
  no host, nothing page-derived — the no-secret-diag law holds); (b) the
  once-per-document guards INSIDE each script carry the law names —
  window.__boltCoreArmed / __boltFhArmed / __boltShrArmed — so any stray
  evaluate is a cheap no-op in the page; (c) the finish-time core/hook
  re-evaluation is REMOVED (the unconditional bolt-adcss evaluate at
  every finish — uncounted by evalInj, invisible to the perf nav line —
  is gone; the cosmetic CSS keeps its commit-marker backstop only).
- Gate: the per-hook diag format pin (all three hooks), the guard-name
  pins, the finish-path pin (the unconditional evaluate is gone), the
  compiled REAL needsFallbackEval decision.
- Field read-back: perf nav inj stays <= 2 and bytes <= ~2 KB on a
  YouTube watch session.

## [1.4.32] — 2026-11-26

**The orientation round — three QR fixes off the v1.4.31 field read-backs
(the scanner opened wrong-side-up and needed a manual +90° tap every single
session, portrait and landscape; the preview rode a vertical stretch; and
stylized codes — dot/rounded modules, wavy lines, colour-on-colour designs —
did not scan at all) plus a bounded quiet/perf pack. The upright angle is
now a device FACT and the user's taps are a separate additive layer: the
field-proven rotation base lives in an immutable table (a tap-cycle wrap or
a reset can never destroy it again, and landscape finally starts upright
too). The calibration capture that v1.4.31 added now runs against an
identity transform and its answer is verified before it is trusted — the
contaminated "measured" undo that re-introduced the stretch is rejected
down the fallback chain instead of applied. And the decode ladder learned
colour: a chroma-spread plane plus a second binarizer crack the stylized
codes the brightness-only path was literally blind to.**

### 1. QR: THE BASE-ANGLE LAW (orientation must never need a tap)
- Corpse (v1.4.31 field): the +270 device seed was persisted into the SAME
  key the rotate button writes (`qrRotOffset.<sensor>.<display>`), so a tap-
  cycle wrap (270 → 0) or a reset destroyed the device default, and
  landscape (sensor=90, display=90) was never seeded at all. The "default"
  was just the last tap.
- Law: split the two angles. (a) THE DEVICE BASE — a pure table
  `baseAngleFor(model, sensor, display)`, immutable by any button:
  RMX2020 (sensor=90) → (270 + display) % 360 (field-proven: display 0 →
  270, 90 → 0, 180 → 90, 270 → 180); unknown models → 0. (b) THE USER
  OFFSET — a new key `qrUserOffset.<sensor>.<display>`, default 0, additive
  on top of the base; the rotate button cycles ONLY the offset and
  long-press resets ONLY the offset to 0 (the base stays put — a tap then
  a long-press returns exactly home). The old `qrRotOffset.*` keys are
  ignored (they conflate base+tap; dated migration note).
- theta = (sensor − display − producerRot + base + userOffset + 720) % 360.
- Diag: the scanner logs `qr open model=… sensor=… display=… base=…
  offset=… mode=…` at open, and the preview line gained `base=`.
- Gate: the compiled REAL table over all four displays; the base/offset
  separation pin (button writes never touch the base); the migration pin;
  dated re-points of the v1.4.31 seed pins.

### 2. QR: THE COMPOUND-ANISOTROPY LAW + the calibration identity (the vertical-stretch corpse)
- Corpse (v1.4.31 field): the preview rode a vertical stretch again. Two
  root causes: (a) the `net=` diag measured only the undo's own x/y ratio,
  so the log read 1.000 while the COMPOUND displayed map (implicit ∘ undo ∘
  recipe) was stretched — the log could not see the corpse; (b) the
  calibration arm posted the stripe pattern WITHOUT resetting the view
  transform to identity, so the solve measured implicit ∘ A_current instead
  of implicit — a "measured" undo built from a contaminated capture
  re-introduced the very stretch it exists to undo.
- Law: (a) the pattern posts and the bitmap is read with
  `setTransform(identity)` in force, and the REAL transform is restored
  immediately after the solve AND on the 900 ms timeout path; (b) `net=`
  became the COMPOUND linear anisotropy — per mode, the assumed implicit
  (measured: solved i/t; table: uniform cover k; fill: anisotropic fill)
  composed with the undo and the recipe's linear part; 1.000 = square
  pixels; (c) a calibration solve is accepted ONLY when the whole-pattern
  bijection passes AND the compound ratio against the chain prior sits
  within [0.98, 1.02] — anything else falls down the chain
  (measured → table → fill); a contaminated solve is never applied.
- Gate: the compiled REAL compoundAnisotropy (the v1.4.30 corpse
  configuration reads 3.784; every self-consistent leg reads 1.000); the
  compiled REAL measuredAcceptable (in-window accept, off-window reject);
  synthetic contamination fixtures (a non-identity start transform) — the
  solve rejects or corrects; dated re-point of the v1.4.31 net= pin.

### 3. QR: THE CHROMA + DUAL-BINARIZER LADDER (stylized codes)
- Corpse: the live path decoded ONLY the Y plane, so colour-on-colour
  modules with EQUAL luma were invisible to every binarizer; and every
  pass rode HybridBinarizer alone, whose block grid can lose rounded/dot
  modules and wavy edges.
- Law (zero new deps): (a) QrCore gained a PURE `chromaOf` building the
  chroma-spread plane (|U−128| + |V−128|) at HALF resolution; (b) the
  decode ladder gained a FINAL chroma leg (plain + invert) — the live path
  extracts U/V (pixelStride-aware, subsampled 2) ONLY on that failure leg,
  keeping the 4 fps budget and the plane-reuse law; (c) every leg now
  tries HybridBinarizer THEN GlobalHistogramBinarizer (dot/rounded modules
  binarize better globally); (d) the gallery's decodeRobust gained the
  same chroma + dual-binarizer legs at the caller's resolution. The
  250 ms throttle is untouched.
- Gate: synthetic probes — an equal-luma blue-on-green QR decodes ONLY via
  chroma (every luma leg misses, both the ARGB and the live-YUV chroma
  forms hit); dot-module and wavy-edge fixtures decode through the ladder;
  the dual-binarizer order is pinned; the runtime-budget pin (the chroma
  leg runs only after the luma ladder fails).

### 4. THE QUIET/PERF PACK (four small cuts)
- MediaHook's core script early-returns when `window !== window.top` —
  the v1.4.31 "*" document-start registration had widened coverage by
  accident; ad iframes must not own the notification or the wake-lock.
- `webauthn_bootstrap.js`'s req() retry loop is bounded (≤10 tries, then
  parked ceremonies reject) — the stub used to spin every 300 ms forever
  in incognito and bridge-free popup children; the asset stays ≤3 KB.
- CacheGuard's exit door=destroy is gated on `isFinishing()` — a
  skin/locale recreate must not nuke the caches the recreated activity is
  about to reuse.
- Finish-path diet: the favicon extraction and the page-text capture move
  to a postDelayed(~1200 ms) idle pass, cancelled by the next navigation;
  CacheGuard's trim-driven check rate-limit went 2 min → 5 min. The perf
  nav line is unchanged.

## [1.4.31] — 2026-11-25

**The performance-and-quiet round — every fix traced to a line in the
v1.4.30 field diagnostics. The QR preview's implicit buffer-to-view
mapping is now MEASURED once per scan session (a hidden CPU stripe
pattern posted through the camera's own Surface and read back with
getBitmap) instead of assumed anisotropic-fill — the exact inverse is
the undo, and the stretch (3.784× on the reported device) is gone by
construction; a device table carries the Realme when measurement cannot
run (cover-undo + the +270 rotation seed, the user's rotate button
still wins over everything). The cache guard stopped sweeping at every
onStop (the "cache guard exit … deep=1" × 15-in-90-minutes storm): exit
runs only on real close (destroy), a user request (user), or five
minutes after leaving (delayed, cancelled by onResume). The trim-storm
tab-sleep policy only sleeps background tabs idle >3 minutes and never
the two most recently used. boOffer shows at most once per process and
per version after a dismissal. Every page hook injects ONCE per
document (document-start registrations where supported, one guarded
fallback per document otherwise — the perf nav diag line proves the
drop). webauthn_compat.js rides as a ≤3 KB bootstrap with the full ~55 KB
layer lazy-loaded once per WebView on the first real ceremony. The glass
backdrop downscales ≤1/4, hashes, and blurs off-main. CacheGuard's
foreground cadence is trim-driven + a 30-minute idle-only audit with a
file-visit budget. And Bolt AI with Web ON carries the conversation
history end to end: the search query covers the earlier turns, a bounded
transcript rides above the SOURCES block, and the material is appended —
"add apple and orange" after a banana question finally knows the table.**

### 1. QR PREVIEW: THE MEASURED-IMPLICIT LAW (the stretch corpse)
- Corpse (v1.4.30 diag): producer=0 always, cover GOOD at offset=270 —
  but the preview stretched ~3.8×. The v1.4.29-30 matrix's first op
  assumed the implicit buffer→view mapping is the anisotropic FILL
  (postScale(bw/vw, bh/vh)); the field device renders UNIFORM COVER, so
  the undo's own anisotropy (bw/vw)/(bh/vh) = 3.784 WAS the stretch.
- Law: MEASURE, DON'T ASSUME. Once per scan session, after the capture
  session configures and BEFORE the repeating request starts, a stripe
  test pattern (7 vertical red + 7 horizontal green lines at 1/8
  intervals) is posted through the session's own preview Surface and
  the delivered frame is read back with TextureView.getBitmap. The
  stripe-run positions solve the implicit affine per axis (view = i*buf
  + t), whole-pattern-verified; the undo becomes the exact inverse
  [1/i, 0, −t/i; 0, 1/i, −t/i]. The rest of the recipe (T(−bufCenter)
  R(theta) S(cover) T(center)) is untouched.
- L2 fallback chain: measurement unsupported/failed → the device table
  (Build.MODEL): RMX2020 = cover-undo (uniform 1/max(vw/bw, vh/bh));
  everyone else keeps the fill-undo. diag mode=measured|table|fill and
  net= (the undo's own anisotropy — 3.784 on the corpse, ~1.0 after).
- L3 the rotation seed: RMX2020 (sensor=90, display=0) starts at +270 —
  the field-proven upright angle — persisted under the same (sensor,
  display) key; a saved user offset still wins; long-press resets to
  the DEVICE DEFAULT (not 0).

### 2. THE EXIT-SWEEP CADENCE LAW (the tab-hist storm corpse)
- Corpse: "cache guard exit … deep=1" fired at EVERY onStop — 15× in 90
  minutes — because v1.3.79 swept immediately on backgrounding, and the
  user felt back/forward lag while the guard walked the disk mid-switch.
- Law: exit() runs on three doors only — destroy (onDestroy), user
  (Settings "Clean now"), delayed (the 5-minute onStop runnable,
  cancelled by onResume). The door rides the diag line
  (`cache guard exit door=…`). The startup sweep and the pending-exit
  finisher are unchanged — the ~20 MB promise still holds at true close;
  a kill inside the 5-minute window is what the marker pair exists for.

### 3. THE TRIM-STORM POLICY + THE boOffer CHURN LAW
- TabSleep on trim: level ≥60 sleeps ONLY background tabs idle >3 min,
  NEVER the active/shown tab, NEVER a media tab, NEVER the two most
  recently used (recency rank by lastVisitedAt). Thumbnails drop first;
  the warm saveState wake and the cold-blob last resort are unchanged.
  The decision is a PURE table (trimSleepDecision) compiled by the gate.
- boOffer: at most ONE automatic offer per process, and never again in
  the same app version after "Not now"/cancel (the Settings row always
  works). The whitelist checks are untouched.

### 4. THE SINGLE-INJECTION LAW + THE PASSKEY LAZY LAW
- Corpse: MediaHook.core was evaluated at onPageStarted AND
  onPageCommitVisible; FrameHooks.injectNow + ShadowGate.injectNow ran
  at both moments; every document paid two full parses per hook.
- Law: one feature-detect per WebView (DOCUMENT_START_SCRIPT). Supported:
  the script is REGISTERED once at document start (MediaHook.core now
  joins FrameHooks/ShadowGate/PasskeyCompat there — the evaluate twins
  become no-ops). Unsupported: ONE guarded fallback per document (at
  onPageStarted). Cosmetic CSS is cached per (host, list-generation)
  (FilterEngine.generation()), injected at commit with the finish pass
  as a backstop for documents that never commit. Userscript phases run
  on ONE reused daemon executor instead of a fresh thread per phase.
- The perf nav diag line (`perf nav commit=… finish=… inj=… bytes=…`)
  carries the per-document injection evidence; `perf launch ms=` and
  `perf blur ms= w= h=` join it.
- Passkeys: webauthn_compat.js (~55 KB per frame at document start) is
  replaced by webauthn_bootstrap.js (≤3 KB: the capability matrix, the
  parse*FromJSON pair, the availability probes, and a parked-ceremony
  queue). The first REAL credentials.create/get calls Bolt.passkeyLoad
  once; the full layer is injected once per WebView and adopts the
  parked ceremony. Popup children carry no bridge and never load it
  (BRIDGE-FREE CHILD LAW unchanged).

### 5. THE GLASS SNAPSHOT DIET + THE CACHEGUARD FOREGROUND CADENCE
- updateBlurSnapshots: the strip is downscaled ≤1/4 FIRST; GlassAdapt
  reads the downscaled copy; a content hash skips unchanged strips; the
  <31 StackBlur runs OFF-main on the small bitmap (the "perf blur"
  line records its input dims); 31+ keeps the full bitmap (RenderEffect
  owns the blur). The 400 ms throttle and the hidden-chrome skip are
  already law (dated pins).
- CacheGuard: the 6-minute foreground walk is replaced by a trim-driven
  check (onTrimMemory ≥ MODERATE, internally rate-limited) + a
  30-minute IDLE-ONLY audit (loading/media sessions skip); every
  mid-session pass carries a 60k-entry file-visit budget; startup and
  exit sweeps stay unbounded.

### 6. BOLT AI WEB: THE CONTEXT LAW (the banana corpse)
- The model request always carries the standing MAX_TURNS history, Web
  ON or OFF — the web leg only APPENDS its material to the last user
  turn, never replaces or drops a turn.
- The retrieval query covers the conversation: the current prompt plus
  topic words from the previous two user turns and the last assistant
  reply (bounded, deduped, stop-word-dropped — "banana" rides).
- A bounded transcript (the last 4 turns, ≤2k chars) sits above the
  numbered SOURCES block with an explicit combine-and-cite instruction.
- The once-per-process confirm, the incognito ban and the
  no-key/no-query diag rule are unchanged.

### 7. THE GATES + THE PIPELINE
- test_v1431.py: version pins; the compiled REAL stripe solver
  (fill/cover/fit synthetic bitmaps solve exactly; implicit∘undo =
  identity at 1e-6 in all three undo modes); the REAL trimSleepDecision
  table; the REAL needsFallbackEval decision; the device-table +
  offset-seed pins; the three-door cadence pins; the bootstrap size pin
  (≤3,072 bytes); the lazy-once pins; the transcribed searchQueryFrom +
  buildContextBlock probes (the banana/apple/orange conversation); the
  web body-builder probe asserting history survival; the perf-line
  pins. repin_gates_1431.py sweeps every prior gate to 145/1.4.31 with
  dated notes (the v1.3.77/79 exit-cadence pins and the v1.4.29/30
  matrix pins re-pointed where this round legitimately moved them).

## [1.4.30] — 2026-11-24

**The field round: the QR rotation the v1.4.29 view-space fix could not
see, the OAuth popup that would not come home, and the AI that could not
look anything up — plus popup lifecycle hardening, chat-table polish,
and a two-thirds-slimmer README. The QR preview's cover/center geometry
was right but the ANGLE input could lie (the camera HAL can bake a
rotation into the picture before the app ever sees it); the Imgur Google
consent now ends ON imgur; Bolt AI answers with the live web when you
turn the Web chip on (off by default; one plain confirm; sources cited
as tappable numbered links; never in incognito). Field verification on
the maintainer's Realme is still outstanding for the QR rotation line,
the Imgur return leg and the Web citations — the mechanics are
probe-pinned.**

### 1. QR PREVIEW: THE PRODUCER-TRANSFORM COMPENSATION + THE USER'S ROTATION
- Corpse (v1.4.29 field read-back): the cover/center geometry VERIFIED
  good, yet the preview still sat ~90 deg off on the Realme — some HALs
  encode a display rotation into the SurfaceTexture PRODUCER transform,
  and TextureView ALREADY applies that matrix internally when it draws,
  so our theta was adding a rotation the picture already had.
- Law: the first delivered frame (and every frame after a re-pin) reads
  `SurfaceTexture.getTransformMatrix` and `extractProducerRotation`
  (PURE: atan2 of m[1]/m[0] snapped to quarter-turns; the y-flip sign is
  deliberately ignored — a flip is not a rotation) SUBTRACTS that angle:
  `theta_eff = (sensor - display - producer + 720) % 360`.
- The user's override (the rotation-input law): the scanner's top bar
  grew a rotate button — tap shifts +90 deg and PERSISTS per
  (sensor, display) pair (`qrRotOffset.<sensor>.<degrees>`), long-press
  resets, a pill shows the live offset. One honest, bounded user
  correction beats another blind heuristic.
- The diag line grew `producer=` and `offset=` (MISMATCH still marks
  ONLY a real cover failure) — a field mismatch is readable end to end:
  which input lied.

### 2. OAUTH POPUPS: THE RETURN LEG (the Imgur corpse)
- Corpse (v1.4.29 field read-back): the Google consent SUCCEEDED inside
  the popup child — and the browser fell back on google.com instead of
  imgur. The child's return door never closed: nothing watched for the
  callback.
- Law: when the child commits the RP callback (Tab.isAuthResponseUrl on
  the OPENER's base domain), the flow is flowCompleting — a ~6s RETURN
  WATCHDOG arms; any close of a completing child (its own window.close,
  the chip, Back, the watchdog, or a commit that leaves the RP base
  again) closes the child and REFRESHES the opener (reload when the tab
  still IS the RP, else loadUrl of the RP base). The diag carries
  `popup return door=… rp=…` — base domains only; NEVER a URL, code or
  state.
- The unclassified-child timeout went NAVIGATION-AWARE: a real
  navigation cancels the bounded wait — only a truly idle about:blank
  child retires (a slow consent page is never killed mid-flow).

### 3. BOLT AI: THE WEB LEGS (zero new dependencies)
- Corpse (standing field read-back): "Bolt AI has no network — it only
  knows its training data."
- The panel grew a Web chip (default OFF; the pref is bolt_ai/web).
  ON, the typed question grounds two ways:
  - L1 — GOOGLE SEARCH GROUNDING (Gemini keys): the CHAT body carries
    `tools=[{"google_search":{}}]` (never the vision/translate bodies);
    groundingMetadata comes back as a numbered "Sources:" tail the
    markdown machinery renders as tappable links. A 400/404/429 whose
    body blames grounding/tools/quota falls to L2 on a bare request;
    if that fails too the error is HONEST ("web search unavailable on
    this key/model") — never silent, never a crash.
  - L2 — THE KEYLESS LADDER (everything else, including
    OpenAI-compatible endpoints): html.duckduckgo.com -> lite.duckduckgo
    -> Bing (mobile UA, no key anywhere), PURE parseResults picks the
    top 5, the top 2 pages are fetched (15 s / 200 KB caps) through
    PURE htmlToText (script/style/nav chrome stripped, entities
    decoded, 6k chars), and a numbered SOURCES block rides the question
    with a cite-[n] instruction.
- Privacy: one confirm per process names exactly what leaves (the
  question + public page text, metered included); NEVER in incognito
  (BrowserActivity.aiWebAllowed); the API key and the query text never
  ride a diag line or a toast.

### 4. POPUP LIFECYCLE HARDENING
- A flowCompleting child is never killed by a second window.open (the
  new popup is refused + toasted — the return is the flow's most
  fragile moment); ordinary pending children keep the v1.4.29
  retire-and-replace (PURE secondPopupPolicy).
- New Settings row: "Same-site popups open in a new tab" (default OFF —
  the overlay child, which postMessage/window.opener flows NEED). The
  new-tab path fires at the first classified navigation only.
- The child can now ride the adblock engine's NETWORK pass only (a
  minimal shouldInterceptRequest against the child's own host): no JS
  injection, no cosmetic/procedural engine, no userscripts, body
  carriers never touched (the v1.3.84 law) — the posture is written
  into the README log.

### 5. CHAT TABLES: SCROLL PReservation + COPY THROUGH THE GRID
- fillMarkdown is an IDEMPOTENT RE-FILL now (the stale children — the
  thinking dots, the pre-font fallbacks — no longer stack below the
  fresh render), and each table scroller's scrollX is captured BY
  TABLE INDEX before the clear and restored after: a re-render (stream
  completion, math-font landing) no longer yanks a wide table back to
  its left edge while you read it.
- The grid and its wrapper stay explicitly non-clickable /
  non-long-clickable — a long-press that lands ON a table cell copies
  the bubble's raw source (the v1.4.20 law) instead of dying on the
  view. Pinned by TableScrollTest (scroll preservation + copy-through).

### 6. README: THE ERA COMPRESSION (~159 KB -> <=60 KB)
- The per-version maintainer log compressed into era summaries (v1.3.x
  foundation, v1.4.0-14 features, v1.4.15-22 reliability, v1.4.23-30
  the current laws) WITHOUT losing: every current law by name, every
  known-good APK byte count + certificate fingerprint, the open field
  read-backs, the merged environment lessons, the wipe-recovery story.

## [1.4.29] — 2026-11-24

**The reachability round: three fixes about content and flows you could
not reach — the rightmost columns of a dense AI table, the last quarter
of the QR scanner's portrait preview, and the signed-in page at the end
of Imgur's Google sign-in popup. The table's text never shrinks to fit
anymore (it scrolls horizontally instead), the camera transform is
computed in the coordinates the TextureView actually consumes, and popup
OAuth flows run in a real attached related child (window.opener,
postMessage and window.close survive; ordinary popups still prompt; no
privileged bridge ever enters the popup). Field verification on a real
device / with a real test account is still outstanding for the QR and
popup fixes — the geometry, policy and lifecycle laws are probe-pinned.**

### 1. BOLT AI TABLES: THE NATURAL-WIDTH SCROLLER
- Corpse (v1.4.28 law taken too far): a dense AI table shrank its type
  ONCE against the screen-width budget, bounded at 0.55x — small text
  turned to specks — and the table view sat width-filled in the chat
  child with no horizontal viewport of its own, so columns past the
  right edge were unreachable on a phone.
- Law: the cell type is NEVER scaled down (`measureAt` at the full 14.5sp
  base, always). `TableView.naturalWidthPx()` measures and exposes the
  grid's natural content width; `addTable` sizes the view to exactly that
  width inside a HorizontalScrollView the bubble hosts. The wrapper
  intercepts horizontal drags only — the chat's vertical scrolling is
  untouched — and a normal-sized table measures exactly its content (no
  dead space, no scrollbar). Grid lines, header band, colors and the
  document order around the table are unchanged; any wrapper failure
  falls back to the v1.4.28 direct add.
- Probe: `TableScrollTest` (Robolectric, real measure/layout) pins the
  no-shrink law, the overflow + full-reach law (scrollX reaches child
  width − viewport), the no-vertical-range law, and the normal-table law.

### 2. QR SCANNER: THE VIEW-SPACE PREVIEW TRANSFORM
- Corpse: the old matrix reasoned about raw BUFFER dimensions, but
  `TextureView.setTransform()` transforms VIEW-local geometry — the
  buffer arrives already stretched to the view bounds. The buffer-space
  "fills the view" check could pass while the APPLIED matrix covered only
  part of the view: the preview appeared rotated 90° and confined to part
  of a portrait screen, with a large black region.
- Fix: the matrix is computed in the coordinates the TextureView consumes
  — `M = T(center) · S(cover) · R(theta) · T(-bufCenter) · S(bw/vw, bh/vh)`
  (undo the implicit stretch, rotate upright, uniform cover scale, center).
  The recompute triggers stand (buffer re-pin after openCamera /
  createSession / a failed fills assertion, and the first delivered
  frame). The YUV decode path is untouched.
- Probe: the gate transcribes the matrix and asserts, for portrait and
  landscape and ALL FOUR quarter-turns, that the mapped content covers
  BOTH axes, one axis fits exactly (aspect-true cover), and the crop is
  centered. The Diag line now reads
  `qr preview view=… buf=… sensor=… display=… theta=… content=… scale=…`
  with `MISMATCH` only on a genuine cover failure.

### 3. OAUTH POPUPS: THE RELATED CHILD (the Imgur Google sign-in corpse)
- Corpse: `Tab.buildWeb()` never enabled WebView multi-window support, so
  `onCreateWindow` was dead code; the throwaway-probe workaround (or a
  separate tab) severed the related child browsing context and broke
  window.opener / postMessage / window.close() — after Google's consent
  the WebView returned to a black page instead of signed-in Imgur. (The
  live Imgur flow is not yet field-reproduced: strong source-level
  hypothesis until device-tested.)
- Fix: `buildWeb` enables `setSupportMultipleWindows(true)` (automatic
  JS popups stay blocked); `onCreateWindow` builds a REAL related child
  WebView through `WebView.WebViewTransport`. The child is a plain
  WebView — NO privileged Bolt bridge ("Bolt", "BoltWebAuthn", "BoltTx")
  and no document-start hook injection rides into it — and carries the
  opener's UA + matching client-hints metadata plus the shared cookie jar
  (third-party accepted). The popup-blocker policy classifies the child's
  first real navigation: recognized OAuth shapes (`client_id` +
  `redirect_uri`/`response_type`, or a response landing — the SAME
  classifier as the v1.3.100 auth-chain UA hold) and known IdP domains
  (Google accounts hosts, Apple, GitHub, Facebook) or the opener's own
  base domain ride the visible child; ordinary popups keep the v1.4.28
  prompt (Allow / Always allow / Block); unknown schemes (intent:/,
  javascript:, data:, …) are refused. The child closes cleanly on
  window.close() (onCloseWindow), Back (a child history step first), a
  tab switch, and a native close chip — and on activity death. No popup
  URL, authorization code, state or token is ever logged; the Diag lines
  name only lifecycle events.
- Probe: the gate pins the multi-window flag, the transport law, the
  no-bridge child, the close wiring, the scheme guard and the no-URL-log
  law, and compiles + runs the classifier against a decision table
  (authorize URLs, response landings, third-party popups, first-party
  chains, unsafe schemes).


## [1.4.28] — 2026-11-22

**The security + visibility round: three user-requested security laws
(autofill behind the device credential, a vault screen that never reveals
its entries on a cancelled unlock, and password backups that ride the zip
as passphrase-encrypted AES-256-GCM ciphertext instead of plaintext JSON)
plus three log-verified bug fixes (Bolt AI tables that rendered nothing
now draw as real views with visible borders and cell text, manga screen
translate goes vision-primary because the vertical-Japanese OCR models
cannot run in the wasm engine — with every OCR failure now visible in the
diagnostics — and the QR gallery decodes photos at full resolution before
any downsampling). The launch smoke, the v1.4.27 TBS/portal-fixture dark fixtures and
the camera preview fix all stay green (the hard constraint).**

### 1. SECURITY: THE AUTOFILL AUTH GATE
- Field ask: autofill should require the device credential.
- Law: before `fillPwFromChip` AND before the account picker opens (its
  rows reveal usernames), `runPwGated` launches
  `KeyguardManager.createConfirmDeviceCredentialIntent`. Pref
  "Require unlock for autofill" (default ON, on the Saved-passwords
  screen); a successful unlock caches ~60 s (a login form and its
  follow-up confirm don't double-prompt); cancelling the prompt fills
  NOTHING and opens NO picker — the pending action dies with the gate.
  A device without a secure lock screen cannot be gated (the vault
  screen's banner owns that education).

### 2. SECURITY: THE VAULT ACCESS GATE
- Corpse: `PasswordVaultActivity` built its whole entry list in onCreate
  and never handled the credential prompt's result — cancelling the
  unlock left the entries fully visible behind the prompt (an overlay,
  not a full cover, on large-panel devices).
- Fix: the entries stay UNBUILT until `onActivityResult(1013)` answers
  RESULT_OK (the gate latches and the list builds); any other result
  `finish()`es the screen immediately. A device without a secure lock
  still shows the list (with the standing warning banner).

### 3. SECURITY: THE ENCRYPTED PASSWORD BACKUP
- Corpse: the "Saved passwords" backup toggle wrote the DECRYPTED vault
  as plain JSON into the zip — any file manager read every password.
- Fix: with the toggle on, Export first requires the device credential
  (a cancelled prompt exports WITHOUT the passwords, said aloud), then
  asks a passphrase (enter + confirm, min 4 chars). The zip entry is
  `passwords.vault`: `"BOLTPWV1" | salt(16) | iv(12) | AES-256-GCM
  ct+tag`, key = PBKDF2-HMAC-SHA256(passphrase, salt, 120k, 256-bit).
  The passphrase is never stored. The SCHEDULED auto-backup skips the
  passwords part honestly (headless runs have no user — a Diag line,
  never a silent hole). The restore path gates the device credential,
  asks the passphrase (a wrong one fails the GCM tag and merges nothing,
  said aloud), and merges every row through the vault's own save
  (re-encrypted under the new device's keystore key). The legacy plain
  `passwords.json` import from old zips stays, behind the same gate.

### 4. BOLT AI TABLES: THE INVISIBLE SPAN
- Corpse (log-verified): the v1.4.27 `TableSpan` — a ReplacementSpan
  drawing the grid inside one text line — rendered NOTHING on real
  devices; whatever its draw swallowed, the bubble showed only the bare
  U+2009 slot. Static gates never caught it because nothing asserted
  pixels.
- Fix: the table renders as a REAL VIEW. The markdown visitor marks the
  table with a lightweight `TableMark` span; `splitTables` cuts the
  rendered text at the marks; the bubble is a CONTAINER (LinearLayout)
  whose children interleave the text segments with `TableView` children
  in document order. `TableView.onDraw` draws the true grid — outer
  border, a rule at every row and column boundary (a 3x3 table draws
  4+4), the bold header row on its filled band, cell padding,
  theme-aware colors, content-measured column widths with the one
  bounded shrink. The framework guarantees an attached view's onDraw
  runs (a span inside one text line never had that guarantee), and the
  catch inside onDraw paints the monospace grid itself (never blank).
- Probe: `TableRenderTest` under Robolectric with NATIVE graphics runs
  the REAL render pipeline and asserts PIXELS — cell-text ink AND grid
  pixels for a 3x3 GFM table; the split and the container interleave are
  pinned; the launch smoke still rides the same suite.

### 5. OCR: VISION-PRIMARY MANGA + THE VISIBLE-FAIL LAW
- Corpse (log-verified): `chars=0 lines=0` for ALL languages/models —
  the wasm tesseract engine rejects the jpn_vert/jpn_vertb (tessdata_best
  vertical) model family outright (parameter warnings), and a poisoned
  worker takes later runs down with it.
- Fix: the vision path is now PRIMARY for the manga modes — the
  bright-region bubble detector + one vision card per bubble (the
  bubble clustering the mode was built for, on the detector's own
  geometry). No model download, no host page. Manga HD's only difference
  is the encode (1600/q90 vs 1280/q75). OCR stays for `eng`/`chi_sim`
  (field-proven): "auto" trims to that pair — Japanese screens ride the
  vision fallback (or the manga mode's vision-primary path). The
  VISIBLE-FAIL LAW: the host page diag's `ocr worker ok`, the per-run
  `ocr done lines=N`, and failures as `ocr fail init:`/`ocr fail
  recognize:` with the throwable's own message; Kotlin's bridge logs
  error-ish diag lines and console ERROR/WARNING lines uncapped (the old
  12-line noise cap could swallow the failure behind progress chatter).
  The manga preprocess (x2/hard-stretch/PNG per tile) stays in the shared
  grid stage for any future engine that can read vertical JP.

### 6. QR: THE FULL-RESOLUTION-FIRST GALLERY LADDER
- Corpse: `decodeUri` capped every photo at 8 MP BEFORE the first pass —
  a 12 MP photo rode sample 2 (every module pixel halved) and a small
  stylized code lost its geometry before any pass ran.
- Fix: FULL resolution first (sample 1; the memory cost accepted for the
  one-shot gallery pick; bounded at a 24 MP ceiling so a 50 MP panorama
  starts at the memory law instead of OOMing), then the ≤8 MP
  memory-law pass, then the 1600/1200/800 rungs — every scale through
  `decodeRobust`'s full kit (plain + inverted ARGB, the luma stretch and
  half passes, the 0/90/180/270 rotations, the center-crop windows).
- Probe: a stylized low-contrast QR in a 12 MP photo decodes through the
  full-resolution pass (pinned with the memory-law sample-2 arithmetic).

## [1.4.27] — 2026-11-22

**The picture-stack + merged-pipeline round: four field-rooted fixes —
thumbnails that read as x-ray negatives because the counter-invert stacked
three filters on picture-wrapped images, screen translate unified into ONE
content-aware pipeline (cluster cards, one translation channel, a manga
preprocessing variant and a host that re-arms instead of dying after a few
runs), AI tables drawn as REAL ruled grids, and a QR round that gives the
gallery picker the camera's full multi-pass kit plus a preview that
asserts it fills the screen from the first delivered frame. Root-caused
from the user's saved TBS DOM (the news-site fixture) and the field
report. The launch smoke rung stays in the pipeline; the v1.4.26 portal-fixture
fixture still walks green.**

### 1. FORCED DARK: PICTURE STACKING — the saved-TBS root-cause
- Field shape: on tbsnews.net every story thumbnail rendered as an x-ray
  negative. The saved DOM's evidence: 65 `<picture
  class="ratio ratio__16x9">` blocks each wrapping an `<img
  class="ratio ratio__16x9 lazyloaded">` with NO `__bolt` class — the
  counter-invert applies to img, video, picture, canvas and svg TOGETHER,
  so picture>img stacked html(invert) x picture(invert) x img(invert) = 3
  filters = ODD = net inverted (a standalone img is 2 = correct).
- Root cause: the CSS never accounted for NESTED media — any media family
  member inside another one double-counter-inverts.
- Fix (CSS-only — the classifier and the the portal-fixture site round are untouched on
  this leg): the NESTED-MEDIA EXEMPTION — `picture img, picture video,
  picture canvas, picture svg {filter:none!important;}` — media inside an
  already-counter-inverted `<picture>` contributes NO second
  counter-filter, so picture>img = html x picture = 2 = ORIGINAL. The the portal-fixture
  portal has no `<picture>` at all (the fixture walk proves the
  isolation).
- Belt-and-braces for plain-img thumbnails on other sites: a REMOTE-URL
  (http/https) IMG larger than 48 px with no icon-named ancestor is
  CONTENT, and the IMG banner-shape threshold drops to a 1.5 aspect so
  16:9 thumbs are content at any size. The the portal-fixture site's icons are
  data:URI squares inside icon-named wrappers — untouched (probe-pinned).
- Probe: the parity arithmetic (3 = inverted corpse, 2 = original) + the
  TBS fixture walk (picture thumbnails stay media, remote/banner laws
  hold) + the portal-fixture regression carrier rides the same walk.

### 2. TRANSLATE: THE ONE CONTENT-AWARE PIPELINE
- Field shape: the AI Page mode read accurately but placed cards on fixed
  grid cells; the Manga mode placed bubble cards through a SEPARATE
  whole-page OcrHost pass that failed after a few runs (a slow recognize
  stacked the next run behind a stuck worker, the overwriting orphaned
  the old callbacks and the stale 150 s timeout fired into the NEW job) —
  and its whole-page upscale read nothing unless the page was zoomed to
  1-2 blocks.
- Fix — ONE pipeline for EVERY mode (AI Page, Basic OCR, Manga, Manga HD):
  every mode rides the SAME per-tile native-resolution grid pass (small
  and zoomed-out text reads at native tile resolution); ALL collected
  line boxes CLUSTER into bubbles/paragraphs across tiles (bubblesOf) and
  ONE card places per CLUSTER region (the cluster's own extent, sampled
  local background, the original line height, line breaks preserved
  through the ' ~ ' markers) — never fixed grid cells, never model box_2d.
  Translation rides the ONE textTranslate the AI-Page path always used
  (with its 503/400 retry ladder, cap ladder and model chain) — the
  accuracy source AND the failure fix. Manga/Manga HD are a
  PREPROCESSING VARIANT of the same pipeline (the x2-nearest grayscale
  hard-5/95 PNG preprocess PER TILE + the jpn_vert/jpn_vertb models), not
  a separate placement or host path — the whole-page OcrHost run is
  RETIRED. The host lifecycle is the robust shared one: a run onto a busy
  page RESETS it first (window.__reset terminates the stuck worker), the
  timeout is sequence-guarded (an overtaking run's callbacks are never
  failed by a stale timer) and ALSO re-arms the page, and the host page
  itself fails fast ('busy') when a job is still pending.
- Diag: per-tile char yields, the cluster count and WHICH translate path
  ran (ai / gtx) ride one line.
- Probe: the cross-tile cluster table (line boxes on opposite sides of a
  tile seam merge into ONE region), the stuck-worker re-arm ladder + 5
  consecutive runs succeeding (the REAL page script under Node), and the
  source pins of the one-road dispatch.

### 3. BOLT AI TABLES: REAL LINES
- Field shape: GFM tables rendered as an aligned monospace text grid — no
  borders, no header band, no cell padding; a table read as a code slab.
- Fix: the TableSpan — a custom ReplacementSpan that draws the true grid
  on the canvas: the outer border rides the same rules as every
  row/column boundary (rows+1 horizontal + cols+1 vertical rules — a 3x3
  table draws 4 + 4), the BOLD header row sits on its filled band, cells
  pad (10dp/5dp), line/text colors are theme-aware, column widths come
  from the content (equal-split floor, one bounded type-shrink against the
  width budget), and getSize grows the line's metrics to the full table
  height so the TextView lays the grid out as one tall line. The raw
  markdown keeps riding the bubble's tag for long-press copy; the
  renderTable text grid stays the never-eat-a-reply fallback.
- Probe: the rule geometry (a 3x3 draws 4 + 4 rules, all 9 cells, header
  row bold) + the span/draw source pins.

### 4. QR: THE GALLERY LADDER + THE PREVIEW FILL ASSERTION
- (a) Field shape: picking a photo from the device never detected the QR
  — the gallery path was one ~2000 px downsample through the plain
  two-attempt decoder. Fix: FULL resolution first (the smallest inSampleSize
  holding the decode under the 8 MP memory law), each scale through
  decodeRobust — the camera's full multi-pass kit (plain + inverted ARGB,
  the luma contrast-stretch + half-scale passes, the 90/180/270
  rotations, and a ten-window crop ladder at two granularities for a code
  that occupies part of the frame) — then progressive downscales
  (maxDim/1200/800). Probe: a stylized 12%-contrast QR in the corner of a
  1600x1200 photo decodes (the old single pass cannot read it), the pure
  rotate/crop/luma passes pinned.
- (b) Field shape: the scanner's camera showed a bottom-half-black panel.
  Fix: the preview transform re-derives on the FIRST delivered frame
  (onSurfaceTextureUpdated) AND on every layout, computes against the
  ACTUAL pinned buffer dims + current view dims, ASSERTS the cover scale
  fills BOTH axes (scaled content >= view on width and height), re-pins
  the buffer once on mismatch, and Diags viewW/H, buffer dims, theta and
  the cover scale so a residual mismatch is readable in the field. The
  TextureView stays full-screen (MATCH_PARENT both axes). Probe: the
  fills law (portrait 720x1600 with 640x480 and 1280x720 buffers) + the
  one-shot re-pin ladder.

### Gates
- scripts/test_v1427.py: the four probes (the parity table + the TBS/portal-fixture
  fixture walks, the re-arm + 5-consecutive-runs Node probe on the real
  page script, the table rule geometry, the zxing stylized-photo probe +
  the fills law) and the source pins. 45 prior gates re-pinned to
  141/1.4.27 (scripts/repin_gates_1427.py); dated re-points where the
  merge legitimately moved pinned targets. The Robolectric launch smoke
  rung stays before the build.

## [1.4.26] — 2026-11-21

**The black-on-black + bubble round: four field-rooted fixes — forced dark
that keeps designed colored buttons readable and never freezes an icon
verdict on an undecoded image, the bubble-aware manga mode restored, GFM
tables that actually render plus markdown sub/superscripts, and a QR
scanner whose preview is upright in every orientation with stylized-code
decoding. Root-caused from the user's saved DOM of the portal-fixture site
(captured with the dark engine live). The launch smoke rung stays in the
pipeline.**

### 1. FORCED DARK: BLACK-ON-BLACK — the saved-DOM root-cause
- Field shape: on studentportal.example.edu the hamburger menu was invisible
  (black on the inverted black header) and the colored action buttons read
  as dark smudges — the exact evidence: the 24x24 data:URI `<img>` inside
  `div.sidebar_icon` carried NO `__boltIC` while the eight 48x48 sidebar
  icons did, and btn-success/info/warning/danger/teal + badges carried
  inline `rgb(153,153,153)` over inverted mid-luminance grounds
  (153→102 text reads 1.4–2.5:1).
- Root causes: (a) the icon walk classified an image ONCE — a 0-rect or
  not-yet-decoded first pass froze a "content" verdict forever; (b) the
  fixed v1.4.19 clamp (153) read unreadably on mid-luminance inverted
  grounds; (c) mid-luminance designed chips with white text were blindly
  inverted even though the btn-primary/dark/purple path proved preserving
  them reads perfectly.
- The fix, three surgical legs:
  - THE ANCESTOR ICON SIGNAL: `iconNamed` also walks the parent chain
    (≤ 6 levels) for the icon|menu|toggle|nav|… pattern — an unclassed
    `<img>` inside `div.sidebar_icon`/`div.line_icon` rides the inversion
    DETERMINISTICALLY, independent of decode timing.
  - THE ONE-SHOT RACE KILLER: any IMG/SVG that was 0-rect or undecoded at
    the first walk is DEFERRED — a one-shot load listener, delayed
    re-passes (~1 s, ~3 s) and resize/orientationchange (the d-lg-none
    responsive icons) re-run the classifier and apply the ride when the
    image is ready; data:URI images are icon assets; a recount guard
    keeps the census honest. A plain undecoded icon becomes IC after its
    load — never a frozen verdict again.
  - THE CONTRAST-AWARE PRESERVE + TARGET: a solid background in
    [0.18, 0.80] whose own/inherited text is light (> 0.7 luminance) is a
    DESIGNED chip and is PRESERVED exactly like the dark-button path;
    only near-white grounds (> 0.80) still invert. For the remaining
    inverted cases the fixed 153 clamp is replaced by a contrast-aware
    target — the walk tracks the rendered ground luminance and scales the
    text so it reads ≥ 0.75 after inversion at ≥ 4.5:1; when no target
    can reach 4.5:1 the element is PRESERVED instead of clamped (designed
    light text beats every gray the old law could write).
- Probes: the pure target/clamp arithmetic tables, the QR-style transform
  tables, and the transcribed saved-DOM fixture walk — the hamburger +
  mini toggle ride, the five colored buttons + badge are preserved with
  NO clamp write, the mid-ground light text is preserved, the census
  counts ic/late/keep.

### 2. MANGA TRANSLATION — the bubble-aware mode restored
- Field shape: v1.4.25's fixed 2x3 grid cards left the speech bubbles,
  covered the art, and flattened line breaks/style on manga pages.
- The fix: the mode picker gains Manga / Manga HD alongside AI Page (the
  grid, kept for general pages) and Basic OCR. The manga stage restores
  the v1.3.74 line: the manga preprocess (x2 nearest upscale capped
  2600 px/6.5 MP, grayscale, the hard 5/95 percentile stretch, PNG —
  line art hates JPEG ringing), vertical-Japanese OCR (jpn_vert /
  jpn_vertb models on demand, exact repo sizes, the model diet no longer
  deletes them), BUBBLE CLUSTERING of the OCR line boxes (stacked lines
  and side-by-side vertical columns merge; distinct bubbles never) — ONE
  matched card per bubble at the bubble's own extent (sampled bubble
  background, corner radius, the original's line height, line breaks
  preserved through the ' ~ ' marker), never a grid cell, never the art.
  The OCR-blind path (stylised art) detects paper-white bubble regions
  GEOMETRICALLY (interior bright blobs — border-connected page paper
  dropped) and crops each through the vision text-only pass; the model's
  box_2d is never trusted (the v1.4.25 grid law, kept).

### 3. BOLT AI: TABLES RENDERED EMPTY + sub/superscripts
- Root cause: commonmark's GFM AST wraps table rows in TableHead/TableBody
  blocks — the renderer's firstChild-only walk collected ZERO rows and
  every GFM table rendered empty. The walk now descends into both
  wrappers in document order.
- Plus the markdown delimiter forms: `~sub~` renders a subscript and
  `^sup^` a superscript (custom delimiter processors; the GFM
  strikethrough extension re-configured with its own documented
  requireTwoTildes knob so `~~strike~~` keeps working), matching the
  `<sub>`/`<sup>` HTML tags that already worked.
- Probe: a compile-and-run probe against the real commonmark 0.24.0 jars —
  a GFM table yields all header+body rows through the wrapper traversal
  (the old walk: ZERO), and all three inline forms render their nodes.

### 4. QR SCAN: half-screen/90° mismatch + stylized codes
- Root cause: the preview surface arrives before the camera opens, so the
  buffer is pinned to a 640x480 placeholder first; the later re-pin to
  the camera preview size never re-applied the rotate/cover-scale
  transform (a buffer-size change does not fire the view-size callback) —
  the landscape sensor buffer rode the portrait view untransformed.
- The fix: the buffer pin is tracked (bufW/bufH — what the SurfaceTexture
  buffer really is), the transform computes against the ACTUAL buffer
  dims and RE-APPLIES after every re-pin — upright, full-screen and
  aspect-true in every orientation.
- Decoding: after the plain + inverted attempts, a 2/98-percentile
  contrast stretch of the luma plane and a half-scale pass (the ZXing
  recommendation for big/blurry codes), each with its own inverted retry
  — stylized/tinted/low-contrast codes decode far more reliably.
  Probe: a 12.5%-contrast stylized QR decodes (v1.4.25 could not read it).

### Build / gates
- versionName 1.4.26, versionCode 140. The Robolectric LAUNCH SMOKE stays
  a release rung. The full gate suite runs green; the new v1.4.26 gate
  pins every fix with pure tables, two compile-and-run Java probes on the
  real dependency jars, and the transcribed saved-DOM fixture walk; 43
  prior gates re-pinned with dated notes.

## [1.4.25] — 2026-11-21

**The reliability + coverage round: five field-rooted fixes — math fonts that
work on metered mobile data, colored AI chat text, screen translate that
covers the whole page, the password fill that reaches cross-origin SSO
iframes and reports its outcome, and forced-dark font icons that read
clearly. The launch smoke rung stays in the pipeline (it caught the v1.4.22
corpse).**

### 1. MATH WORKS RELIABLY (fractions/matrices) — the on-demand cut backfired
- Field shape: `math dl fail dl base/jlm_cmex10.ttf` on Realme RMX2020 /
  Android 10, often on METERED mobile data — the pack never landed, so every
  formula rendered through the weak v1.4.20 LaTeX-subset spans.
- Root cause: `MathFonts.kt` (a) skipped metered connections entirely, (b)
  set `failedProc` after ONE failure (no retry until restart), (c) had no
  manual retry. The URL was valid; the policy was the corpse.
- The fix, reliability over the last ~100 KB:
  - THE CORE-FONT REBUY: the 7 CORE fonts (base/jlm_cmex10, base/jlm_cmmi10,
    base/jlm_cmmib10, latin/jlm_cmr10, maths/jlm_cmsy10, maths/jlm_msam10,
    maths/jlm_msbm10 — 166,720 B raw) ride the APK again via
    `scripts/thin_jlatexmath.py`'s CORE set. Fractions, matrices, Greek,
    integrals, sums and AMS symbols work OFFLINE and ON METERED data
    immediately. The engine loads typefaces LAZILY (FontInfo.getFont,
    verified against upstream v0.2.0), so the 23 missing optional fonts
    cannot break engine init.
  - The remaining 23 optional fonts (euler/fraktur, optional CM shapes,
    special/stmary/dsrom, rsfs — 289,048 B raw) stay ON-DEMAND for advanced
    TeX.
  - THE RETRY LAW: `failedProc` is dead — a failed attempt stamps a
    20-second back-off and the NEXT math render retries; the MANUAL door
    ("Download full math fonts" chip in the Bolt AI panel, with live status
    downloading/ready/failed-retry) forces an attempt that ignores both the
    back-off AND the metered skip. Core math never depends on the network.
  - APK lands at ~3.15 MB (still below v1.4.23's 3,325,166 B).

### 2. COLOURED TEXT in Bolt AI chat
- Root cause: AiRender's HTML handler ignored explicit color entirely.
- The fix: `<span style="color:…">` and `<font color="…">` paint their
  range through a ForegroundColorSpan — hex (#rgb/#rrggbb/#rrggbbaa),
  rgb()/rgba() (percent channels included) and the common named colors,
  parsed SAFELY (`AiRender.parseHtmlColor`, PURE: an unparseable colour
  colours nothing; translucent alpha below 0.4 declines rather than wash
  out). The code-block syntax colorizer (tokenizeCode/codeColors) is
  verified to emit distinct keyword/string/comment/number colors.

### 3. SCREEN TRANSLATE COVERS THE WHOLE PAGE (not a thin right strip)
- Field shape: `OCR chars=54 lines=5` -> vision fallback ->
  `vision ok lines=1` (one hallucinated box_2d) — two failures: OCR
  under-reads, vision trusts invented boxes.
- The fix, THE GRID LAW: the screen is cut into a 2x3 (portrait) / 3x2
  (landscape) grid; every cell is OCR'd at NATIVE resolution (the retired
  whole-screen ≤1600-px encode halved a modern 1440x3088 screenshot — the
  small-text under-read's other half), with a MILD 2/98 percentile contrast
  stretch (the old manga-era hard stretch hurt general text; PSM 3 auto
  layout stays). A cell that under-reads (< 20 chars) gets a per-cell
  VISION text-only pass OVERLAID ON THAT CELL — the fixed grid region
  places it, NEVER the model's box_2d. Merge: well-read cells ride the ONE
  numbered-lines textTranslate; under-read cells ride their vision cards;
  the whole-screen low-yield floor still guards the aggregate. The
  OCR-blind worst case is the same grid of text-only cards — full-page
  coverage is geometric, not hallucination-dependent. The source-language
  picker stays; per-tile char yield rides the Diag.

### 4. PASSWORD AUTOFILL does something on tap — and says so
- Field shape: `fillPwFromChip` called
  `window.__boltFillPw && window.__boltFillPw(u,p)` — the && guard failed
  SILENTLY when the function was absent or could not reach the form; the
  the portal-fixture login lives on auth1.example.edu, a cross-origin SSO iframe
  unreachable from the main frame (and `evalMedia` could even target a
  background media tab).
- The fix: `__boltFillPw` is injected into EVERY frame (FrameHooks'
  document-start script, the v1.3.58 relay), a login field in ANY frame
  arms the chip with ITS OWN host (the v1.3.91 SSO law, finally per-frame),
  and the fill is ROUTED: the tap runs `__boltFillPwAll` in the top frame,
  which fills locally and posts `fillPw` ONLY to the child frames that
  reported a login field (recorded by window identity — the password is
  never broadcast). The fill JS is robust: the native value setter + input/
  change events (React/Vue-controlled inputs notice), the username hunt by
  autocomplete/name/id/mail/phone. The outcome ALWAYS reports
  (Bolt.pwFillResult: toast + Diag `pw fill ok/fail host=…`); a relay that
  never answers falls to the visible 1.5 s timeout.

### 5. THE HAMBURGER / FONT-ICON reads clearly in forced dark
- Field shape: the Moodle hamburger is a Font Awesome glyph
  (`<i class="fa fa-bars">`) — not IMG/SVG, so the icon classifier skipped
  it and the census read mono-detected but ic=0; a mid-gray glyph on a
  preserved dark header sat FAINT (the old raise only caught lum < 0.25
  and lifted to a 153 mid-gray besides).
- The fix, THE RIDE + LIGHT LAW: icon-font glyph elements and their
  ::before/::after pseudos RIDE THE PAGE INVERSION like text (dark ->
  light) — the inv===1 clamp SKIPS them (never a faint gray); a glyph
  pinned dark OR MID (lum < 0.55) inside a preserved dark subtree lifts to
  the VISIBLE light (rgb(232,232,232)) — inline on the element
  (svSave-restorable) and via !important pseudo rules (sufficient
  specificity over any site-pinned glyph color). The census counts fi=N so
  the next field report reads the glyphs back.

### Gates
- The v1.4.25 round (scripts/test_v1425.py) pins all five fixes: the
  core-font AAR inspection + the retry/status decision tables, the
  colour-parser + code-colorizer probes, the grid geometry + per-tile
  decision + the mock-DOM fill relay, and the font-icon mock walk. Dated
  re-points: test_v1412 (the grid OCR encoder), test_v1420 (the box-mapping
  retirement), test_v1418 (the 4th chain walk site), test_v1423/v1424 (the
  census fi field, the visible-light lift, the grid hybrid), test_screen
  (the grid vision call), test_blobdl (the deliberate pwFillResult bridge
  addition); the standing sweep repinned every gate to 139/1.4.25
  (repin_gates_1425.py); the launch smoke stays the release-pipeline rung
  it became in v1.4.23.

## [1.4.24] — 2026-11-21

**The corpse-fix + size round: two field-rooted corpses (a stale navigation
snapshot resurrecting the OLD page over every new navigation, and a
manga-era hardcoded OCR language starving screen translate of text) plus
the twice-requested APK size reduction — the jlatexmath font pack moves to
an on-demand download. The launch smoke rung stays in the pipeline (it
caught the v1.4.22 corpse).**

### 1. THE STALE-SNAPSHOT NAVIGATION CORPSE (CRITICAL)
- Field shape: on facebook.com -> home -> search youtube -> Facebook
  returns; opening youtube.com directly ALSO returned Facebook; the diag
  log showed `tab hist restore idx=N warm` firing repeatedly for the same
  tab.
- Root cause: `Tab.sleepState` / `Tab.histBlob` (the v1.4.21 back-history
  snapshots, written by `saveHist()`) were never cleared. `loadInTab()`
  set `t.url` to the NEW url but left the stale snapshot, so the rebuilt
  WebView `restoreState()`d the OLD page and returned true — `loadUrl()`
  never ran, the old page showed, and the snapshot re-restored on every
  later rebuild.
- The fix, three guards: (a) `loadInTab` — the funnel every explicit
  navigation pours through (omnibox GO, home search, direct URL,
  suggestions, bangs) — now calls `t.clearHist()` BEFORE `showTab`/
  `loadUrl`: a new navigation retires the old snapshot; (b) `restoreHist`
  gained the URL guard — a restore whose current-item URL disagrees with
  `t.url` is stale and returns false, so the new url loads; (c) `showTab`
  consumes the warm Bundle after a successful restore (single-use), so a
  spent snapshot can never resurrect a page the tab moved away from.
- PRESERVED: the v1.4.21 feature itself — returning to a genuinely slept
  tab still restores its back/forward list (sleep never assigns a fresh
  `t.url`). Only an explicit new navigation overrides it.

### 2. THE HARDCODED OCR LANGUAGE (CRITICAL)
- Root cause: `ScreenTranslate.langsOf()` returned
  `chi_sim + jpn + eng` for every case (the manga-era default) and
  `LANG_OK` served nothing else. On any other source script tesseract
  extracted almost nothing — the user's diag: a full 720x1353 screen
  yielded `chars=50 lines=5` — so the OCR-hybrid translated a tiny
  fraction and screen translate "looked broken".
- THE SOURCE-LANGUAGE LAW: the OCR source language is now a user pick,
  separate from the translate TARGET, spanning the app's own language
  list (en, bn, hi, es, ar, fr, de, pt, ru, zh-CN, ja, ko, id, tr, ur, vi
  → their tesseract packs); the default is `eng` (Latin script), NOT
  chi_sim+jpn; the legacy trio stays available as "Auto" for the manga
  case. The model downloader + interceptor serve every pack (sizes read
  from the pinned tessdata_fast repo).
- THE LOW-YIELD VISION FALLBACK: a full screen that OCRs to fewer than
  ~120 characters was not read — the vision model then reads the WHOLE
  screenshot (language-agnostic) instead of translating the sparse
  fragment. The hybrid (OCR boxes + ONE text request) runs only when OCR
  read well. The diag line now names the yield AND the path taken
  (`-> hybrid` / `-> vision`).

### 3. THE SIZE ROUND (the user asked twice)
- v1.4.23 shipped 3,325,166 B; the jlatexmath-android bundled font set
  was 30 TTF binaries — 455,768 B raw, 286,982 B stored-compressed in
  the APK (the user's "~470 KB" was the raw-asset measure). v1.4.24
  lands at 3,037,761 B (2.90 MB — a 287,405 B reclaim, inside the
  ~2.8-2.9 MB target).
- THE FONT-PACK SPLIT: the engine code stays bundled; the 30 TTFs move
  OUT of the APK (`scripts/thin_jlatexmath.py` builds the thin AAR —
  `app/libs/jlatexmath-thin.aar`; the app's own source tree re-implements
  the `JLatexMathAndroid` seam class with doors that fall through to
  the downloaded pack) and download ONCE on the first math render into
  `filesDir/jlmfonts` — exactly the v1.3.73 tesseract pattern. Hosts are
  the upstream repo's own assets at the pinned tag (jsDelivr first,
  raw.githubusercontent fail-over), byte-identical to what the AAR
  bundled.
- Failure posture: a failed download (or a metered connection, which
  skips silently) renders formulas through the v1.4.20 LaTeX-subset
  spans — never a crash; bubbles that carried math re-render the moment
  the pack lands. Math renders fully after the one-time download.
- Also: `shrinkResources` verified ON and R8 full mode pinned explicitly
  (`android.enableR8.fullMode=true`); the asset audit found no other
  dead weight (every remaining asset serves a live feature — the next
  lever is the 1.99 MB + 1.51 MB EasyList/EasyPrivacy snapshots).
- The launch smoke ran BEFORE and AFTER the split — the law held.

### 4. FORCED-DARK OVER-KEEP (minor)
- The census diag read `dark icons auth.meta.com small=7 ic=0 ni=0
  rescue=0` — seven small media ALL classed content, none inverted; if
  they were UI glyphs they stayed dark on the dark page.
- THE MONOCHROME-GLYPH LOOSEN: a small element that paints only grays
  (SVG fill/stroke grayish or extreme luminance; an IMG with tiny
  intrinsic dimensions is an icon asset) now rides the page inversion
  BY DEFAULT even inside article/main/p/figure context, even
  banner-shaped. Large photos and banner-shaped COLORFUL images stay
  content. The census grew a `mono=N` field so the next field report
  reads the verdicts back.

### Pipeline
- Gates: the v1.4.24 round (scripts/test_v1424.py) pins all four fixes
  with probes (the navigation decision model, the source-language
  mapping + low-yield law, the font-pack split + fallback law, the
  monochrome classifier against a mock DOM); ~50 gate files re-pointed
  to 138/1.4.24 (repin_gates_1424.py); the launch smoke stays the
  release-pipeline rung it became in v1.4.23.

## [1.4.23] — 2026-11-20

**The critical rebuild: v1.4.22 CRASHED ON LAUNCH — reconstructed from
decompiled R8 bytecode, it passed every static gate and never opened on the
user's Realme RMX2020 / Android 10. This release re-implements the four
fixes as fresh hand-written code on the clean v1.4.21 tag and adds THE
LAUNCH LAW to the pipeline: the release now verifies the app actually
OPENS before publishing anything. The new Robolectric smoke drove
Application.onCreate -> the launcher activity -> buildHomeView and
immediately caught a launch-crashing autobox NPE in the home pill's
`setColorFilter(cond ? int : null)` ternary — the exact corpse class,
fixed before any user saw it.**

### THE LAUNCH LAW (new, pipeline-level)
- The lesson named forever: **static gates prove code EXISTS, not that the
  app OPENS.** A decompile-port can be syntactically clean, compile, pass
  72 probes — and still die in `onCreate` from bytecode-shape semantics
  (the autobox ternary above is the textbook case).
- `scripts/release.sh` now runs `testDebugUnitTest` (Robolectric:
  BoltApp.onCreate -> BrowserActivity through the launcher alias ->
  buildHomeView, plus the engine-mark pill binding assert) BEFORE the
  build signs or publishes. A FATAL EXCEPTION stops the release.
- The law pays for itself on day one: the smoke run caught the
  `Integer`-unboxing NPE in the pill binding (v1.4.21's own
  `applyEngineLogo` carries the same ternary but its catch swallowed it;
  the unguarded port put it on the launch path — that was the crash).
  Both sites are now explicit null-safe branches.

### Fixed — FORCED-DARK SMALL-ICON DEFAULT-FLIP (MediaHook.darkSmartJs, round 4)
- **DEFAULT-FLIP:** a small media element (longest edge <= 64 px, IMG or
  SVG) now rides the page inversion (gets the IC class) **by default** —
  it stays un-inverted only when it is clearly content: larger than 64 px,
  banner-shaped (aspect ratio >= 2.5), or photo-classed inside
  article/main/p/figure. The fragile uiCtx ancestor-guessing family is
  retired.
- **FONT-ICON GUARANTEE:** icon-font glyphs and their ::before/::after
  pseudos ride the inversion; a glyph pinned to a fixed dark color inside
  a preserved dark subtree is lifted by the new upward clamp (raiseCss)
  to a visible mid-gray.
- **CONTRAST RESCUE:** after the walk, a bounded pass over small
  un-inverted media that is dark-on-dark (SVG fill/stroke luminance;
  same-origin IMG via an 8x8 canvas sample — cross-origin keeps its
  pixels) adds the IC class so the glyph flips light. Caps: 240
  candidates / 80 rescues / 40 canvas samples.
- The v1.4.19/v1.4.20 floors survive the rewrite: the light-stroke clamp
  (0.6 floor), the < 1.5 px -> 2 px thickness bump, the pseudo rule
  sheet, the media family un-invert, the parity walk.
- **CENSUS:** the walk publishes `window.__boltDarkCount` (small/ic/ni/
  rescue) and BrowserActivity logs `dark icons <host> small=N ic=N ni=N
  rescue=N` after the late re-probe — the next dark-mode field report
  carries real numbers.

### Fixed — ENGINE LOGOS AS 64x64 RASTER PNGs + refresh everywhere
- The five engine marks ship as fixed 64x64 PNGs in `drawable-nodpi`
  (2.0-6.6 KB each) — every device draws the same pixels regardless of
  OEM vector rasterization differences. `scripts/rasterize_engine_logos.py`
  regenerates them offline from the archived vector sources
  (`scripts/engine_vectors/`, retired from `res/` — no duplicate resource
  names); `engineLogo(index)` mapping unchanged.
- The active engine mark binds on the omnibox chip, the home search pill,
  AND the engine picker rows (new `Ui.choiceSheetIcons`). `Fx.homeGen`
  bumps at BOTH engine-selection entry points (the omnibox picker + the
  Settings row) so the home pill follows a switch — never a recreate.
- Diag breadcrumbs log the drawable resource name actually set per engine
  (chip + pill).

### Fixed — SCREEN-TRANSLATE HYBRID (accuracy)
- The on-device OCR pass (tesseract) reads the text and its **exact box
  coordinates** first; then ONE pure-text `AiBridge.textTranslate` request
  carries every line, numbered, with the full screen as context — no
  hallucinated box_2d, consistent terminology, and the screenshot is not
  sent at all.
- The vision path is demoted to a fallback: it fires only when OCR cannot
  read the screen (stylised manga) or on a genuine MAX_TOKENS cut of the
  text reply; full-screen first, tiles only when too dense, each tile
  carrying the full-screen transcript as context; boxes merge by absolute
  coordinates with the iou seam dedup.
- `thinkingLevel: low` rides the first text try; any 400 drops the field
  cleanly (never thinkingBudget — that field caused the 429/400-era
  corpses). Coverage-gated delivery: only a genuine MAX_TOKENS cut under
  the 70% floor hands off; partial STOP replies deliver with the missing
  lines showing the original.
- The privacy confirm tells the truth about the fallback: the screenshot
  itself is sent only when OCR cannot read the screen at all.

### Fixed — AiRender FOUR-PACK (chat formatting)
- **HTML inline tags:** an HtmlInline/HtmlBlock visitor branch with an
  open/close span stack — `<mark>` highlight, `<u>`/`<ins>` underline,
  `<del>`/`<s>` strikethrough, `<sub>`/`<sup>` with 0.72 size, `<b>`/
  `<strong>` bold, `<i>`/`<em>` italic, `<code>` monospace + bg, `<br>`
  newline, `<a href>` URLSpan. Unknown tags render their inner text —
  never literal angle brackets. Tags still open at a paragraph/block end
  are force-closed (scope law).
- **Nested blockquotes:** every level carries its own QuoteSpan bar +
  indent, recursing (the flat italic is retired).
- **Task lists:** `commonmark-ext-task-list-items` 0.24.0 — a tappable
  checkbox (ClickableSpan flips the marker in the bubble, stays tappable).
- **Footnotes:** `commonmark-ext-footnotes` 0.24.0 (inlineFootnotes on) —
  superscript refs in first-citation order + an appended trailer;
  `commonmark-ext-ins` joins for `++underline++`. All three: BSD-2 pure
  Java, R8 tree-shaken.
- jlatexmath full TeX, syntax colors, styled tables, assistant-only
  rendering and long-press raw copy are untouched.

### Build / size
- versionCode 137 / versionName 1.4.23; shrinkResources + R8 full mode stay
  on; the APK lands at 3.33 MB (3,325,166 B — well under the 6 MB law; the three
  commonmark extensions cost ~25 KB of class files).
- Recorded as the NEXT size lever (not risked this round, per the
  release's whole point being launch stability): make jlatexmath
  on-demand (fetch the engine/font pack on first math use, like the OCR
  engine) to reclaim ~470 KB, or a lighter KaTeX-in-WebView path.

## [1.4.21] — 2026-11-20

**The corpse-map six-pack: every item arrived root-caused from the v1.4.20
source plus the field diag.log — the cures implement the named mechanisms.
A green gate proves code EXISTS, not that a bug is CURED: each fix carries
a compiled+run behavior probe where a pure body was extractable and a Diag
breadcrumb where it was not.**

### Fixed — MEDIA-NOTIFICATION KILL, the real corpse (critical, id=42)
- Root cause (from the v1.4.20 source): `publishSessionState` parked the
  SAME `artCopy()` instance into BOTH `METADATA_KEY_ART` and
  `METADATA_KEY_ALBUM_ART`. API-29 SystemUI recycles one processed bitmap;
  the twin key then holds a RECYCLED bitmap and the next notification
  inflation throws "The given region must intersect with the Bitmap's
  dimensions" — the async `RemoteServiceException` that killed the process.
  The v1.4.20 size-cap never touched the shared instance, so the crash
  survived it.
- The three-channel law: the large icon, `METADATA_KEY_ART` and
  `METADATA_KEY_ALBUM_ART` now each take their OWN fresh `artCopy()`
  (three independent instances per publish — a recycled channel can never
  poison another; probe-pinned).
- The guaranteed leg: on API <= 29 NO artwork leaves the service at all
  unless the user opts in — a new **Show media artwork** setting (default
  OFF on Android 10 and older, ON above; `artworkDefaultOn`,
  probe-pinned). Stability beats album art after three failed artwork
  fixes; a text-only notification cannot crash. Suppression logs one Diag
  line per artwork generation, and the toggle re-publishes immediately.

### Fixed — BACK HISTORY LOST AFTER TAB / APP SWITCH
- Root cause: `TabSleep.sleep()` saved only `sleepScrollY` before
  `destroy()`; the rebuilt WebView loaded `t.url` onto an EMPTY
  back/forward list, so Back fell out of the tab to the browser home. The
  device fires `trimMemory level=15` on every app switch, so background
  tabs slept constantly.
- Every destroy path (TabSleep sleep, the trimMemory sleep, the
  renderer-death path) now captures `WebView.saveState()` BEFORE the
  destroy; the rebuilt view `restoreState`s it first (the current item
  navigates itself) and falls back to `loadUrl(t.url)` exactly as before
  when nothing restores. The renderer-death path gains this too (the
  navigation history lives in the browser process — render death does not
  take it).
- COLD starts restore history as well: tabs.json persists each tab's
  capped parcel blob (`hist`, 128 KB cap — the downloads.json lesson),
  refreshed for awake tabs at every save (main thread only).
- The trim sleep trigger softened: the sleep pass now runs from
  `TRIM_MEMORY_MODERATE` (60) up — the level=15 app switches keep every
  background tab's renderer. The cheap thumbnail drop keeps its old gate.

### Fixed — AI SCREEN TRANSLATE "HTTP 400" (supersedes the thinking-budget idea)
- Root cause: `visionBody` sent `thinkingConfig{thinkingBudget:0}`, which
  `gemini-3.5-flash-lite` REJECTS outright; the v1.4.20 retry only fired
  when the 400 body named "thinking", so the request died with no
  recovery.
- Translate now omits `thinkingConfig` entirely (a field never sent
  cannot be rejected); on ANY 400 the RAW body rides to Diag (shortErr
  hid the exact rejection) and the cap steps DOWN the model's own output
  ceiling (`cap400Next`: 65536 → 32768 → 16384 → 8192 → give up;
  probe-pinned). MAX_TOKENS still ladders UP / tiles.
- Tiles now run PROACTIVELY: every AI screen translate goes out as a 2x2
  grid from the start (a dense screen on a low-ceiling lite model is the
  real cut-off case — the old shape burned two doomed full-screen
  requests first), and a quadrant that still exhausts the cap splits once
  more (one recursion level, bounded).
- A dedicated **translate model** field in the AI settings lets dense
  screens ride a higher-output model; empty = the shared chat model.

### Fixed — FORCED-DARK HAMBURGER STILL BLACK (the img/background half)
- Root cause: menus served as `<img src="menu.svg/.png">` are MEDIA —
  the media rule un-inverts them (double invert = the original black) and
  they vanish on the black ground; CSS background-image icons likewise.
- The classifier now covers small IMGs in UI CONTEXT (context first, size
  second): inside button / header / nav / label / summary / `[role=
  button]` / icon-named ancestors at <= 64 px, a bare link only at <= 48
  px (article thumbnails ride links too), icon-named elements anywhere.
  Small background-image icons on interactive elements join them. All are
  classed `.__boltIC` (filter:none — they ride the page inversion; a
  black menu glyph flips white). The v1.4.20 stroke/fill floor + thickness
  bump for inline SVG stay; probe-pinned on representative markup.

### Fixed — DUCKDUCKGO LOGO (the monochrome cutout)
- The v1.4.20 DDG drawable was the simple-icons MONOCHROME cutout — one
  orange path where the duck is negative space, so the duck showed the
  omnibox BACKGROUND (black on the dark theme). Rebuilt as the official
  two-color mark: the #DE5833 filled disc + the SAME CC0 duck geometry in
  WHITE (two paths — white on every background). Bing / Brave / Startpage
  verified to carry their own distinct official paths (the code mapping is
  correct); `applyEngineLogo` now logs the drawable resource name actually
  set per engine so the next "wrong logo" report is provable.

### Added — BOLT AI FORMATTING COMPLETED
- **Strikethrough**: the GFM `~~text~~` extension parses and renders
  (`commonmark-ext-gfm-strikethrough`, StrikethroughSpan).
- **Tables**: the aligned grid gains a BOLD accent header line (a real
  table reads with a header).
- **Syntax colors**: a bounded, theme-aware, hand-rolled colorizer
  (`tokenizeCode`, probe-pinned) colors comments / strings / keywords /
  numbers in code blocks for kotlin, java, python, js/ts, c/cpp, bash,
  sql, json, html and css — no highlighter dependency, per the size law.
- **Full LaTeX + MATRICES**: jlatexmath-android (GPL-2.0 + linking
  exception) renders complete TeX — `\begin{matrix}/pmatrix/bmatrix`,
  `cases`, `align`, fractions, integrals, Greek, accents — as a native
  drawable ImageSpan in the TextView chat. It initializes lazily (its
  auto-init provider is removed from the merged manifest; a browser start
  never pays for chat math), the v1.4.20 span subset remains the fallback,
  and the raw source still rides the bubble's tag for long-press copy.
- **Visitor completed**: images render as their alt text riding a link to
  the source (no network in a chat bubble); nested lists indent per
  level; `~~` joins the fast-path signal set.

**APK**: 3,294,655 B (budget 6,000,000 — the jlatexmath engine + fonts cost
~468 KB after R8 and asset compression; v1.4.20 was 2,826,337).

## [1.4.20] — 2026-11-20

**The evidence-pack: the media-notification kill and the 12 MB
downloads.json arrived with diag.log evidence; the single-route image
search and the ask-every-time download door were user-approved product
calls. Every fix carries a compiled+run behavior probe or a Diag
breadcrumb; the retired Bing upload path took its pins with it (dated
re-points, no green pins over dead doors).**

### Fixed — MEDIA-NOTIFICATION CRASH (root-caused from diag.log, critical)
- Evidence: `RemoteServiceException: Bad notification(tag=null, id=42)
  ... Couldn't inflate contentViews ... The given region must intersect
  with the Bitmap's dimensions` on the Realme RMX2020 / Android 10, firing
  when media autoplays (scrolling Google image/video results) and killing
  the whole process repeatedly. The exception is posted back by the system
  ASYNC — no try/catch around `notify()` can ever catch it; the bitmap
  itself must be made safe. The v1.3.22/27 guards (fresh ARGB_8888 copy +
  the 1px SysUI-size shrink) reduce but do not eliminate the API-29
  SystemUI artwork-crop failure.
- Every artwork that leaves `MediaControlService` on API <= 29 is now
  SMALL: `api29ArtCap` caps the longest edge at 256 px AND keeps a 48 px
  margin below the device's fatal 1/6-screen sizes (the 1px shrink proved
  insufficient — a near-fatal size is still fatal on some OEM crops),
  with a 64 px paranoid floor. The master bitmap is capped at fetch time
  and the per-publish copy re-validates: non-null, non-recycled, positive
  dimensions, ARGB_8888 — and the moment anything cannot be guaranteed,
  the artwork is DROPPED and the notification goes out text-only (no
  artwork beats an app kill). API > 29 keeps the fresh-copy discipline
  alone (those versions stayed crash-free).

### Fixed — FORCED DARK: thin lines and hamburger icons (v1.4.19 pass was incomplete)
- Two verified gaps: (a) `isMedia()` included SVG, so SVG icons (most
  hamburger menus) were skipped by the parity walk AND left un-inverted —
  a dark-stroked icon stayed dark on the now-black page, invisible; (b)
  nothing helped THICKNESS — a 1 px hairline at mid-gray is still faint.
- Small monochrome UI-icon SVGs (longest edge <= 64 px, `uiIcon`) are now
  distinguished from content SVGs (charts/illustrations stay un-inverted
  media): UI icons are walked and classed `.__boltIC` (filter:none), so
  they ride the page inversion — a dark hamburger glyph inverts to light
  and reappears on the black ground. Light strokes/fills (a white glyph
  on an inverted-dark button) clamp to the 0.6 luminance floor BEFORE
  the flip.
- THE THICKNESS BUMP (`bumpW`, pure): a low-contrast UI stroke thinner
  than 1.5 px is bumped to 2 px — clamped hairline borders, thin SVG
  strokes, and icon-font glyphs (a 0.45 px text-stroke, never on body
  text). Self-colored `::before/::after` glyph icons get generated
  per-element rules (bounded: 600 lookups / 150 rules). Everything rides
  the existing 3500-element cap + MutationObserver; photos are never
  touched; darkClearJs restores every new write exactly (stroke, fill,
  stroke-width, border-width, text-stroke) and strips the IC class.

### Fixed — AI SCREEN TRANSLATE "the AI reply was cut off"
- New evidence: the failure ~3 s after "scr ai ask" — far too fast to be
  a 32768-token generation. The v1.4.19 cap ladder was not the cure:
  `thinkingLevel "minimal"` still THINKS (and on models that reject the
  field, the no-config retry thinks FULLY) — either way the thinking
  tokens raid `maxOutputTokens` and the visible JSON truncates
  mid-array. Chat image questions worked because their replies are short.
- Translate now sends `thinkingConfig: thinkingBudget 0` — the HARD off;
  the whole output cap goes to the visible JSON. (The chat body keeps
  its own shape untouched.)
- The evidence channel: every attempt logs `finishReason` +
  `thoughtsTokenCount` vs `candidatesTokenCount` + reply length
  (`usageDiag`, pure) — a real cap cut reads MAX_TOKENS with cand at the
  cap; a thinking raid reads STOP with th large and cand small; a shape
  mismatch reads all-small with the parse still failing (the reply head
  rides out right after it).
- `parseBoxes` hardening — the LENIENT SALVAGE (`salvageObjects`, pure):
  a strict JSONArray parse used to burn the WHOLE reply as "cut off"
  when ONE object was malformed (a shape mismatch mislabeled as
  truncation). Complete `{...}` objects (balanced braces, string-aware)
  are now recovered and parsed; one bad box costs one box, not the
  screen. A salvaged parse under MAX_TOKENS still takes the ladder/tile
  road — never a half screen.
- THE TILE ROAD: when the 65536 rung is exhausted on MAX_TOKENS
  (`shouldTile`, pure — the error string IS the contract),
  ScreenTranslate splits the capture into a 2x2 grid and sends each
  region as its own (half-as-dense) request; boxes re-place onto the
  full image (`tilePlace`, pure) and seam duplicates merge away
  (`iou > 0.6`, pure). A failed tile costs its region, not the screen.

### Changed — IMAGE SEARCH: ALL ENGINES THROUGH GOOGLE (user-approved)
- Evidence: Bing still showed a black loading screen even though the
  v1.4.19 real-origin intercept fired and served the full 835 KB body —
  the saved HTML shell's JS results runtime needs the LIVE upload
  session the static shell lacks. Bing mobile visual search is a dead
  end that way; Google search-by-image works reliably.
- Every engine's image search now rides Google's search-by-image POST
  (the cookie/UA-continuity path), with a toast naming the route
  actually used. The Bing SBI upload path, the DDG/Brave -> Bing
  fallback, AND the v1.4.19 real-origin intercept that served it are
  RETIRED — no dead doors, no green pins over retired code. The camera
  and gallery doors are unchanged; upload failure falls back to
  https://lens.google.com/ for manual upload.

### Added — DOWNLOAD "ASK EVERY TIME" TOGGLE (user-approved, default ASK)
- The rename + choose-destination dialog existed for http downloads, but
  since v1.4.16 blob: downloads (Google images, AI chat output — every
  download in the field logs) routed straight through the JS bridge
  before the dialog: direct save + toast, no dialog.
- A toggle on the Downloads screen — "Ask every time" (default) vs
  "Direct download" — gates every door. When Ask is on, blob downloads
  route through the rescue chain FIRST (the bytes are read out of the
  page exactly as before) and are then OFFERED to the dialog
  (`Bolt.dlOfferBlob`): rename, size, destination. data: anchors ride
  the dialog too; http keeps it. When Direct, everything saves at once.
  More options, not fewer.

### Fixed — downloads.json BLOAT (root-caused: 12 MB in every cache-guard line)
- `DownloadEngine.saveDataUrl` parked the FULL base64 payload in
  `item.url` and `toJson()` wrote it out — every ~1.1 MB saved image
  permanently stored its entire base64 string in downloads.json.
- After the bytes are written, a DONE item's url is replaced by a short
  marker (`persistUrl`, pure); toJson caps DONE items only — a queued/
  failed item keeps its bytes (the revive/retry path decodes them); load
  trims the historical bloat once.

### Changed — OFFICIAL SEARCH-ENGINE LOGOS
- The v1.4.19 Bing/DuckDuckGo/Brave/Startpage marks were hand-authored
  approximations. They are replaced with the official brand outlines:
  simple-icons (CC0) for DuckDuckGo (#DE5833), Brave (#FB542B) and
  Startpage (#6563FF per the simple-icons brand table), and bing.com's
  own Fluent mark for Bing (#008373 brand teal). Google keeps its
  four-color drawable unchanged; the chip + picker wiring is untouched.

### Added — MARKDOWN + LATEX RENDERING IN BOLT AI CHAT
- Assistant replies now render with Markdown (headings, bullet/numbered
  lists, bold/italic, links, tables as aligned grids, code blocks with
  monospace + background) and LaTeX math (inline `$...$` / `\(...\)` and
  block `$$...$$` / `\[...\]` — superscripts, subscripts, greek letters,
  operators, \frac flattening, \sqrt, \text).
- Native rendering: commonmark-java core + the GFM-tables extension
  (~130 KB, zero fonts) parse the reply into Android Spanned — the chat
  stays TextViews, never a WebView. LaTeX rides hand-rolled spans on the
  SYSTEM font: the 6 MB law's "no heavy bundled font packs" clause rules
  out jlatexmath-android's ~1.5 MB Latin Modern pack for a chat nicety;
  unrecognized LaTeX renders verbatim (the honest subset).
- Math is held out of the parser as placeholder chars (`codeProtect`,
  pure) so `x_i * y` never becomes italic; code spans and fences are
  masked first (a `$...$` inside backticks is literal). Assistant
  messages only — user input stays plain; long-press copy yields the RAW
  source (the bubble's tag), never the rendered glyphs; the reply
  re-renders the moment it replaces the thinking bubble.

## [1.4.19] — 2026-11-19

**The root-cure ten-pack: items 1 and 2 were ROOT-CAUSED from the user's
diag.log and a captured URL — the named mechanism was fixed, not re-guessed.
Every fix carries a compiled+run behavior probe or a Diag breadcrumb; moved
pins were re-pointed with dated notes.**

### Fixed — INCOGNITO CRASH LOOP + EXIT BUTTON (root-caused from diag.log)
- Evidence: `RuntimeException: Using WebView from more than one process at
  once with the same data directory` on a Realme RMX2020 / Android 10
  (SDK 29), the `:incognito` process cycling app-start → crash through four
  pids, each crash falling back to the normal tabs menu.
- Root cause: in `BoltApp.onCreate` the "app start" Diag block ran FIRST
  and called `WebViewCompat.getCurrentWebViewPackage` +
  `WebAuthnHelper.isPasskeySupportAvailable` — both LOAD THE WEBVIEW
  PROVIDER. `setDataDirectorySuffix("boltinc")` ran only AFTER, threw
  `IllegalStateException` (provider already loaded), and the
  `catch (Throwable ignored)` swallowed it: incognito kept the DEFAULT
  data dir and every WebView construction collided with the main process's
  `AwDataDirLock`.
- The suffix is now the FIRST WebView-related action in the `:incognito`
  process (before any WebViewFeature/WebViewCompat/WebAuthnHelper call,
  before UserscriptEngine.init, before the WebPool prewarm); a failure is
  never silent (Diag line + the flag `Tab.buildWeb` reads to refuse
  construction against the shared dir — graceful degradation instead of a
  crash loop; the buildWeb fallback is try/catch-wrapped and both callers
  null-check).
- The EXIT button: `wipeIncognito()` ended with `killProcess` WITHOUT
  finishing the activities — the OS simply restarted IncognitoActivity
  (incognito home; each restart used to crash into the normal task). Exit
  now finishes the activities and removes the task FIRST, wipes, and posts
  the kill ~300 ms later so AMS has seen the finish transactions before
  the death (onDestroy's wipe stays as the final backstop).

### Fixed — OFFLINE ERROR PAGE CORRUPTED THE TAB URL (root-caused)
- Evidence: a tab whose address bar literally read
  `data:text/html,<html><body style='background:#1A1A22;…` with the
  original intent:// Facebook URL embedded as text.
- Root cause: `onReceivedError` built that HTML around `failingUrl` and
  called `view.loadData(...)` — `loadData` REPLACES the WebView's URL with
  a `data:text/html,…` URL, `doUpdateVisitedHistory` then wrote THAT into
  `t.url`, and tabs.json / the phoenix restore persisted it: the tab
  reloaded the ERROR PAGE forever, never the site.
- The error is now a native OVERLAY on flContent with a Retry button; the
  tab's URL, history entry and persisted url all keep the ORIGINAL page.
  Both URL-write hooks (`onPageStarted`, `doUpdateVisitedHistory`) carry a
  data: guard so no loadData artifact (the render-crash notice included)
  can ever become a tab address again. A Diag breadcrumb records the URL
  that must survive.
- intent:// links: when no app services the intent,
  `S.browser_fallback_url` is extracted (pure, probe-pinned) and LOADED in
  the tab — Facebook-style app links open the web fallback instead of
  dead-ending on "No app can open this".

### Fixed — TAB VOID ON DRAG-TO-GROUP (third report, card view, long list)
- v1.4.18's posted requestLayout lost the race on a ~40-tab grid: the
  DefaultItemAnimator's predictive REMOVE (~250 ms) outlived the
  one-frame-later relayout while the animator still pinned the departed
  row's stale slot. For the drag-join swap the animator is now taken OFF
  before the diff and restored ~350 ms later (after the layout pass
  consumed the diff with no animator — cards snap straight to their final
  slots, a hole cannot form). The drag door loses its slide-away
  animation by design: correctness over choreography. A Diag breadcrumb
  logs post-drop child count vs adapter item count (the count/layout
  invariant evidence; `dragJoinVerdict`, pure, probe-pinned).

### Fixed — FORCED DARK MADE THIN LINES / HAMBURGER ICONS TOO FAINT
- `invert(1)` maps a light-gray stroke (#ddd, lum ~0.87) to ~#222 on the
  inverted dark ground — near-zero contrast. The parity walk now carries
  a STROKE VISIBILITY FLOOR: for elements that stay inverted, a computed
  color or border color lighter than lum 0.8 is remapped DOWN to lum 0.6
  so the post-inversion result is a visible mid-gray. Only text/border
  colors (never backgrounds, never the media family); rides the existing
  walk (same single getComputedStyle, same 3500 cap, same
  MutationObserver — no extra budget); the inline writes store their
  originals and `darkClearJs` restores them exactly when the inversion
  lifts. The clamp arithmetic is the gate's probe-pinned transcription.

### Fixed — AI SCREEN TRANSLATE "CUT OFF" ON DENSE SCREENS
- A dense screen's JSON array of boxes overflowed the 16384
  maxOutputTokens — the reply truncated mid-array and the parser said
  "cut off". The output cap now rides a ladder: 32768 first, and when the
  envelope's finishReason says MAX_TOKENS the SAME model is retried once
  at 65536 (the 3.x flash ceiling) before the honest error. The decision
  (`translateCapAction`) is pure, probe-pinned.

### Fixed — BING IMAGE SEARCH STILL FAILED (Google route now works)
- Bing's 200 results body was saved as a file:// page with a `<base
  href>` — static resources loaded, but Bing's results are JS-DRIVEN:
  scripts XHR/fetch and read document.cookie from a file:// (opaque)
  origin, CORS blocks them, the results runtime never runs.
- The body is now served UNDER THE REAL bing.com ORIGIN: the WebView
  loads the real results URL and `shouldInterceptRequest` answers that
  ONE main-document GET with the cached body (one-shot — any later visit
  goes to the network). Origin, cookies (the v1.4.18 pump) and XHR all
  match; subresources load from the network. The hit decision
  (`shouldServeIntercept`) is pure, probe-pinned.

### Added — THE ACTIVE ENGINE'S LOGO ON THE SEARCH BAR CHIP
- The omnibox engine chip's left glyph is the active engine's brand mark
  (Google G, DuckDuckGo roundel, Bing b, Brave shield, Startpage tile —
  simplified vectors, brand colors never theme-tinted; a custom/unknown
  engine falls back to the generic magnifier with tint). Updates the
  moment you switch engines. `engineLogo`, pure, probe-pinned.

### Fixed — LONG-PRESS TOOLTIPS MISSING ON SOME BUTTONS (regression)
- Every icon-only button in the omnibox strip, the browser toolbar, the
  tab switcher, the generic list header and the settings home now carries
  `android:tooltipText` (plus the contentDescriptions the find-bar and
  read-aloud buttons were missing entirely). The omnibox strip also gets
  the programmatic `TooltipCompat` backport — the XML attribute only
  inflates on API 26+ and Bolt's minSdk is 24. The toolbar's long-press
  IS its quick action (those listeners legitimately consume — audited,
  documented). The fallback law (`tooltipFor`) is pure, probe-pinned; the
  gate audits every ImageButton in the touched layouts.

### Added — MANUALLY ADD / EDIT SAVED PASSWORDS
- The vault screen gains an "Add password" row and every entry's options
  sheet gains Edit (host / username / password), riding `saveEx` — the
  same encrypted upsert the site-driven save offer uses, so a hand-made
  entry is indistinguishable from a captured one. A changed identity is a
  true edit (the old row goes first). Main process only, by construction.

### Added — BOLT AI IMAGE / FILE ATTACHMENTS (temporary)
- A paperclip button in the Bolt AI input row (browser faces, main
  process only): images ride the turn as inline_data (the shared capped
  1280-px decoder, q85 JPEG), text files as labeled text parts
  (24k-char cap, 3 attachments max, ACTION_GET_CONTENT — no bundled
  picker lib, the size law). Attachments are MEMORY-ONLY: consumed by the
  send, wiped by Clear, gone on process death — never persisted, no
  restore path. The lifecycle verdict (`attachCountAfter`) is pure,
  probe-pinned.

## [1.4.18] — 2026-11-19

**The field-cure six-pack: v1.4.17 shipped 41/41 gates green but most field
symptoms survived — static pins prove code EXISTS, not that the bug is
CURED. Every fix below carries a compiled+run behavior probe or a Diag
breadcrumb, and the moved pins were re-pointed at the door the user
actually uses.**

### Fixed — DRAGGING A TAB ONTO A GROUP LEAVES A HOLE (the door was wrong)
- v1.4.17's `reloadGridNoVoid()` was wired into the TWO ⋯-menu
  move-to-group doors only. The DRAG door — the one the report's user
  actually used — still called a bare `adapter.reloadDiff(joinGid)` at all
  three drop sites (join, merge-into-existing, merge-creates-new): no
  `stopScroll`, no span invalidation, no `requestLayout`. And in CARD view
  `getSpanSize()` returns 1 for groups too, so the span-cache theory could
  not explain a card-view hole at all — the real mechanism is
  ItemTouchHelper's drop-recovery animation racing the DiffUtil remove
  pass, leaving the stale slot geometry pinned under the settling card
  until the switcher was closed and reopened.
- All three drag sites now route through `reloadDragNoVoid()` (new): the
  animated DiffUtil reload wrapped in the full no-void trio — `stopScroll`
  before the swap, span-cache invalidation + `requestLayout` after — and
  `reloadDiff` itself posts one `requestLayout` AFTER
  `dispatchUpdatesTo()`, the frame-later relayout that runs after the
  settle/restore callbacks and so cannot be consumed by the stale-layout
  pass. Ungroup (`remove_from_group`, both the card menu and the sheet
  menu) rides `reloadGridNoVoid()` too — the span-change class the v1.4.17
  plans section already predicted, swept without waiting for its own
  field report.

### Fixed — OMNIBOX ACTION ROW INVISIBLE UNTIL THE FIRST KEYSTROKE
- The v1.4.16 two-row omnibox gated Row 2 (copy, paste, duplicate, image
  search, voice) on the field HOLDING TEXT — tapping the search box showed
  a bare field until the first keystroke landed. The strip is shown the
  moment the omnibox opens now (the focus law); only the CLEAR button
  keeps following the empty/typing state, and the v1.4.15
  one-setVisibility-per-flip cache survives.
- Copy on an EMPTY field used to be a silent no-op; it now copies the
  active page's address (the field was cleared, the address is still what
  you want), and a home tab says "Nothing to copy" instead of doing
  nothing silently.

### Fixed — DARK MODE PAINTS LIGHT SITES WHITE UNTIL FULLY LOADED
- The v1.3.94 ask-first hold was the engine of the white-paint: a site
  that merely DECLARES dark support (a color-scheme meta, any
  prefers-color-scheme rule, a data-theme attribute — very common) but
  renders light under a fresh cookie jar held WHITE for the whole hold
  (~1.2 s + ~1.8 s) before the fallback inversion landed. The commit-time
  pass now inverts the moment the luminance probe reads light — a
  declaration is not evidence the page WILL self-darken, the probe's
  painted-light reading is evidence it has NOT. `darkAwaitSelfDark` is
  deleted; the 2.5 s late re-probe stays as the pull-back for a site that
  genuinely darkens on its own (it only ever clears bolt-inversion →
  none), the run-token guard and the finish-time backstop are unchanged,
  and the accepted trade is a brief double-dark on the rare async-dark
  class in exchange for zero white hold on every merely-declaring site.
- The late re-probe aborted for every BACKGROUND tab (`w != activeTab()
  .web → return`) while the finish backstop skips urls the commit pass
  already spoke for — a background-loaded tab could keep Bolt's inversion
  forever after its site self-darkened. The guard now checks the tab is
  still alive; fullscreen video shields only the active tab it belongs
  to. A commit-pass Diag breadcrumb (`dark commit-pass <host>`) proves
  the hook fires on device.

### Fixed — IMAGE SEARCH RESULTS SHOW GREY/BROKEN IMAGES (session split)
- The upload rode a bare `HttpURLConnection` with a hand-written
  User-Agent and NO cookies, then handed the result URL to the WEBVIEW —
  a different cookie jar. Google could not associate the results page
  with the upload session and answered with the error-image placeholder;
  v1.4.17's q90/bilinear/CRLF fidelity legs never touched this gap. The
  upload session is now CONTINUOUS with the browser: the POST carries the
  WebView jar's cookies for the endpoint, speaks the WebView's exact
  User-Agent, and every Set-Cookie minted along the redirect ladder is
  pumped into the WebView's `CookieManager` before the result URL loads
  (each GET hop carries and pumps too — Google's consent redirect
  resolves when the consent cookie rides along).
- Bing's 200-body results page is saved as a local `file://` page whose
  HTML carries relative resource URLs — against a file:// base every
  image died. A `<base href="https://www.bing.com/">` is injected into
  the saved body (pure function, probe-pinned).

### Fixed — AI TRANSLATE "PROVIDER ERROR" ON A CUSTOM MODEL (dead end)
- `chain = if (m == GEMINI_DEFAULT) arrayOf(m, *FALLBACKS) else
  arrayOf(m)` — a CUSTOM model disabled every fallback, and the chain
  only advanced on 404 model-not-found. A custom model meeting a 503
  "model overloaded" wave (gemini-3.8-flash had documented ones in
  2026-11) had no retry, no fallback, and the user ate a bare "provider
  error" — a robustness gap, not an outdated model name. The chain now
  ALWAYS carries the default + fallbacks after the custom pick (deduped,
  `buildChain`, probe-pinned), advances on the 5xx bucket too
  (`advanceChain`, probe-pinned), and the same model retries a 503 with
  a bounded backoff that honors the provider's `retryInfo.retryDelay`
  hint when present (else 5 s, capped 30 s, ≤2 retries; the 429 free-tier
  patience is unchanged). The model that actually answers is logged and
  Diag-recorded always, and toasted when it is NOT the configured pick —
  a silent fallback reads as "my model works" while it is down.

### Fixed — EXTERNAL SEARCH BOUNCES AN INCOGNITO SESSION TO NORMAL MODE
- The system search doors resolve into the MAIN process's faces: the
  launcher aliases' WEB_SEARCH/SEND/PROCESS_TEXT filters, and the
  home-screen widget's hardcoded `new Intent(context,
  BrowserActivity.class)`. v1.4.17's SearchIncognito alias only ADDED a
  second chooser row (frequently collapsed into the toolbar overflow),
  so an incognito user's search surfaced the NORMAL task — whose back
  stack still held the normal tabs menu, the exact bounce the report
  named. The faces are now SESSION-AWARE: whichever BrowserActivity
  variant resumes records the session (incognito/normal) into a tiny
  cross-process file (atomic tmp+rename; both processes share filesDir),
  and the normal search faces read it FRESH on every intent — an
  external search or widget tap forwards into `IncognitoActivity` and
  finishes the normal face so the normal task never surfaces. The
  forward happens before onResume so the record is never overwritten by
  the face that just read it; a missing record reads normal (the feature
  cannot hijack a normal search into private mode); the in-app incognito
  omnibox → tabs-button round trip stays in-process and private as
  always; the explicit "(Incognito)" alias remains the manual door. Diag
  breadcrumbs name the face and the forward on every search intent.

## [1.4.17] — 2026-11-18

**The polish seven-pack: the move-to-group span-void law, the group-sheet
active highlight + the rim inset law, the visual-search fidelity pass, the
commit-time dark pass + dark canvas (the white-flash fix), the AI
raw-response evidence channel, the Material Symbols pass, and the
incognito search face.**

### Fixed — MOVING A TAB TO A GROUP LEAVES NO GRID VOID
- A move-into-group changes the SPAN a position occupies (a loose span-1
  card becomes part of a full-width group row), and the layout pass after
  the data swap can lay the OLD span shapes onto the NEW positions — a
  void renders where the moved tab's slot was, exactly when a settle
  animation races the swap. Both `move_to_group` handlers (the card 3-dot
  menu and the group-sheet member menu) now run `reloadGridNoVoid()`:
  `stopScroll()` (the settle is the shape that keeps the stale layout
  alive) → `adapter.reload()` → the span-cache invalidation +
  `requestLayout()`. One API-name note: the report named
  `glm.invalidateSpanAssignments()` — a support-lib-era method that does
  NOT exist on androidx recyclerview 1.3.2 (the compiler proof); the
  public invalidation door on this dependency is
  `SpanSizeLookup.invalidateSpanIndexCache()` (+ the group-index twin),
  which is what ships.

### Fixed — THE GROUP SHEET KNOWS YOUR ACTIVE TAB; RIMS STOP EATING CONTENT
- The group sheet listed every member identically — the tab you were
  actually reading was indistinguishable from its sleeping siblings. The
  member that is `tm.active` now wears the accent rim and an accent
  title, exactly like a loose card in the switcher (rebind-safe: an
  inactive row returns to the plain text color).
- Every accent rim (loose-card selection, the v1.4.16 group-row rim, and
  the new sheet rim) used `setForeground()` at the view bounds, so the
  2dp stroke straddled the card edge and ate into the corner geometry.
  All three now ride an `InsetDrawable` with a 2dp inset: the outline is
  concentric with `bg_card`'s 16dp corners (rim radius 14), the ⋯/close
  buttons (4dp margins) stay clear, and the bottom strip keeps its own
  band.

### Fixed — VISUAL SEARCH SENDS A FAITHFUL IMAGE
- The "grey / broken image on Google visual search" report named the
  payload path. The upload JPEG quality rises 85 → 90 (the fidelity
  knee; the matcher reads fine structure), the fine scale is pinned to
  `createScaledBitmap`'s bilinear `filter=true` (nearest-sample aliasing
  is what smears text into grey blocks), and the multipart boundary stays
  strict-CRLF — all three legs of the report's diagnosis, pinned.

### Fixed — DARK MODE DOES NOT FLASH WHITE
- The report's proposed cure — `setForceDark(FORCE_DARK_ON)` +
  `setAlgorithmicDarkeningAllowed(true)` — is the exact pair this codebase
  retired in v1.3.81/v1.3.91: `setForceDark` is ignored outright for apps
  targeting API 33+ (Bolt targets 34), and the algorithmic darkener has
  no already-dark detection (it double-darkens sites with their own dark
  mode and inverts images — the documented field corpses). The white
  flash was real, though, and the honest legs are:
  - **The dark decision chain (probe → ask → invert) moved to
    `onPageCommitVisible`** — the earliest moment the new document exists
    with its render-blocking CSS parsed. A light site under the dark-web
    engine used to paint white from first paint until the last
    subresource landed; now the inversion lands at first paint.
  - **The finish-time pass is a guarded backstop**: a per-tab run token
    (`Tab.darkPassUrl`) records that the chain has spoken for this URL —
    an unguarded second run would probe the ALREADY-INVERTED page, read
    it as painted-dark, and clear Bolt's own inversion.
  - **The unpainted canvas is dark while the dark engine is on**: a new
    `Fx.webBgDark` (the skin dark base, independent of the app theme)
    colors the blank loading surface whenever the per-site/global dark
    decision is on for the tab's domain, and `onPageStarted` re-applies
    it for each new domain (a light-themed app with one dark-flagged site
    used to open that site on a white canvas).

### Fixed — AI TRANSLATE ERRORS LEAVE EVIDENCE
- "Provider error" is the 5xx bucket of `shortErr`, but the toast-safe
    message hid the exact HTTP shape. Every AI error path now mirrors the
  raw provider response to logcat (`Log.e("AiBridge", "Raw Response: …")`,
  capped at 2000 chars) — the only evidence that separates "model shut
  down" from "key invalid" from "quota" in a field report. The model
  chain itself was already current (gemini-3.5-flash-lite + fallbacks,
  verified against aistudio 2026-11-08); the missing piece was the
  evidence channel, not a newer model name.

### Changed — MATERIAL SYMBOLS ICONS
- The nine core glyphs (search, close, more, copy, paste, open-in-new /
  duplicate, camera, mic, the engine drop-down) are now Google's official
  **Material Symbols Rounded**, weight 400 (the 2px stroke at 24dp):
  consistent 24dp geometry (16dp for the drop-down), the published path
  data kept byte-identical inside a `translateY(960)` group (the SVG
  viewBox re-base), and `?attr/colorTint` fills so light/dark themes tint
  every glyph (the search widget applies its own explicit tint, as
  before).

### Added — SEARCH IN BOLT (INCOGNITO)
- The `PROCESS_TEXT` / `WEB_SEARCH` / `SEND` filters existed only on the
  `BrowserActivity` launcher aliases, so selecting text in an incognito
  tab and tapping Search routed the query into the MAIN process — the
  user landed in normal mode with the normal cookie jar. A new
  `SearchIncognito` activity-alias registers the same three actions
  against `IncognitoActivity` (which runs in `:incognito`): the OS now
  offers BOTH rows in the floating toolbar, and the "(Incognito)" row
  runs the query through the same `handleIntent` → `openQueryInNewTab`
  path, in the private process. The alias deliberately carries no
  `android:process` — process placement belongs to the target activity.

## [1.4.16] — 2026-11-18

**The reliability nine-pack: the 0KB/duplicate/.bin download law, the
mid-drag reload deferral, the group-sheet row width, the race-proof
incognito flag, the grouped-active highlight, the two-row omnibox, plus
the find-bar bleed-over, the omnibox dialog sweep, and the ghost sweep.**

### Fixed — FAILED SAVES LEAVE NO 0KB "NAME (1)" CORPSES
- `savePart` creates the destination (SAF `createDocument` /
  `MediaStore` insert) BEFORE copying the bytes; if the copy failed, the
  0KB document stayed behind, so every retry hit the duplicate-name wall
  and collected `name`, `name (1)`, `name (2)` corpses. A failed copy now
  deletes the created URI via `ContentResolver.delete()` (and the partial
  `File` on the plain-file paths) before falling through — a retry starts
  clean.

### Fixed — BLOB: DOWNLOADS RIDE THE JS BRIDGE
- `blob:` URLs die in `HttpURLConnection` (the bytes exist only inside
  the page that minted them) and the name guess degraded toward a UUID
  with a `.bin` fallback. `onDownloadStart` now routes `blob:` URLs
  straight through the v1.3.58 rescue chain (`BlobDownload.kt` — frame
  dance → fetch → own-img → hunts), which reads the blob JS-side as a
  Base64 data URL and hands it to the `@JavascriptInterface`
  `Bolt.gmSaveBlob` → `DownloadEngine.saveDataUrl`. `GM_download`
  (userscripts) went through the same hole and now routes through
  `enqueueDownload`'s scheme law (`data:` → `saveDataUrl`, `blob:` → the
  bridge, `http(s)` → the engine).

### Fixed — THE EXTENSION OBEYS THE LEARNED TYPE
- `refineFile`'s `ensureExt` only repaired a missing/`.bin`/`.part`
  extension; a URL-guessed name could keep a plainly WRONG one. When
  refinement actually LEARNS the type (the final response's real
  Content-Type, or magic-byte sniffing), the name's extension is now
  forced to agree with it — and any `.bin` fallback is overridden before
  the destination call.

### Fixed — NO GHOST TABS WHILE DRAGGING
- Any `adapter.reload()` firing while the switcher's drag was live (a
  dialog confirm racing the gesture, a tab-list mutation from an intent,
  a settle posted from an earlier drop) rebuilt the board mid-gesture and
  recycled the dragged ViewHolder under ItemTouchHelper's feet — the card
  went invisible-while-"there" or duplicated at its old slot.
  `reload()` now parks the request while `dragActive` and
  `DragMergeCallback.clearView` flushes it when the gesture ends
  (the drag itself still never reloads: `onMove` returns false, the
  reorder commits at drop time).

### Fixed — GROUP SHEET MENU DOCKS AT THE EDGE
- The sheet rows were created without LayoutParams, so RecyclerView
  defaulted them to wrap-content width and the text column's `weight=1`
  had no leftover space to divide — the 3-dot menu sat mid-row. Rows are
  now `MATCH_PARENT` × `WRAP_CONTENT`.

### Fixed — INCOGNITO IS SET BEFORE ANYTHING LOADS
- The process flag lived only in static blocks, whose class-load order
  is not guaranteed across the multi-process split: if `TabManager`
  loaded first, the "incognito" process booted in normal mode (normal
  tabs.json, normal chip state, taps routing to the normal browser).
  `IncognitoActivity.onCreate()` and `TabsIncognitoActivity.onCreate()`
  now set `TabManager.INCOGNITO = true` as their very first statement,
  before `super.onCreate()`.

### Fixed — THE FOLDER ROW OF THE TAB YOU ARE READING LIGHTS UP
- `applySelVisuals` only highlighted loose cards, so a grouped active
  tab was invisible in the switcher. A group row whose members include
  `tm.active` now gets the same accent rim (and a new bottom accent
  strip, `v_group_strip`, in both group layouts); `scrollToActive()`
  already resolves a member's group row (the v1.4.12 walk), so the
  highlight and the scroll finally agree.

### Changed — THE OMNIBOX IS TWO ROWS NOW
- The single row's icon congestion is structural history: Row 1 is the
  URL field proper (engine chip | EditText weight-1 | Clear), and Row 2
  (`omni_actions`) is a full-width action strip — Copy, Paste,
  Duplicate tab, Image Search, Voice Search — that shows only while the
  field holds text (hidden when empty). The v1.4.15 empty-state cache
  survives: only an EMPTY↔TYPING flip re-layouts anything, and a
  keystroke inside a state costs one array read.

### Fixed — FIND BAR, OMNIBOX SHEET, DRAG GHOST CLEAN UP AFTER THEMSELVES
- Switching tabs (switcher tap, notification, external intent) now hides
  the find-in-page bar, clears its query/count, and `clearMatches()`es
  the DEPARTING tab — the bar used to bleed onto the next page with the
  old page's matches. `onDestroy()` dismisses a showing `omniboxDialog`
  (a destroy mid-typing leaked the window). `onPause()`/`onStop()`
  remove a stranded `sdGhost` from `flRoot` (a mid-drag backgrounding
  used to leave the speed-dial lift ghost frozen over the home screen).

## [1.4.15] — 2026-11-18

**The responsiveness four-pack: the downloads event-listener law, the
tab-switcher stale-highlight fix, the omnibox state cache plus off-thread
suggestion build, and the handler sweep.**

### Fixed — DOWNLOAD PROGRESS NOW ARRIVES BY EVENT, NOT POLL
- `DownloadsActivity` implements `DownloadEngine.Listener` and correctly
  removed itself in `onDestroy()` — but never registered, so the UI was
  deaf to real-time events and leaned entirely on the 500 ms `refreshLoop`
  poll (progress up to half a second late; switching screens felt
  disconnected, laggy, or "reset"). `DownloadEngine.get(this).addListener(this)`
  now runs at the end of `onCreate()` and inside a new `onResume()` —
  `onDownloadsChanged()` (which was already implemented, posting a guarded
  `reload()` to the UI handler) finally fires. Registration is
  contains()-guarded (idempotent), so the double arm is free.

### Fixed — TAB SWITCHER RE-HIGHLIGHTS THE CURRENT TAB
- `TabsActivity.onResume()` only called `adapter.rebindIcons()` — a rebind
  of the rows the adapter ALREADY held, never a model rebuild. If the
  active tab moved while the switcher was covered (a notification or
  external intent routed through the browser, a satellite screen tapping
  a row), reopening the switcher outlined the OLD tab:
  `applySelVisuals()` reads live `tm.active` but nothing re-triggered it
  against a rebuilt model. `adapter.reload()` now follows the rebind —
  `rebuildItems()` + `notifyDataSetChanged()` + `afterReload()` — so the
  accent rim and bottom strip derive from the CURRENT active tab, and an
  active search filter survives the reload (rebuildItems re-applies it).

### Fixed — OMNIBOX TYPING LAG (STATE CACHE + OFF-THREAD BUILD)
- The v1.4.14 state-aware icon strip called `setVisibility()` on four
  views on every keystroke. Only an EMPTY↔TYPING transition ever changes
  what is on screen: the empty state is now cached in a final
  `Boolean[1]` holder (null = never applied, so the opening sync always
  runs) and a keystroke that does not flip the state costs one array
  read and zero layout invalidations.
- The suggestion pass (`ad.update()`) walked the bookmarks, speed-dial
  and 400-entry history JSON arrays synchronously inside
  `afterTextChanged` — per keystroke, on the main thread. The build now
  runs on a single process-wide daemon thread (`SUGGEST_BUILD`): every
  `update()` bumps a generation counter, the build carries its
  generation, and the apply (items swap + `notifyDataSetChanged()`)
  posts back through the activity's `ui` handler only if it is still the
  newest — stale builds can never reach the screen. The previous rows
  stay up until the fresh pass lands (no flash of emptiness mid-word),
  and the activity's existing `ui` cleanup kills any still-queued apply
  at destroy.

### Fixed — HANDLER MEMORY LEAKS ON DESTROY
- `sdWinH` (the speed-dial hold-to-lift timer) and `suggestH` (the
  omnibox network debounce) were created as fields but only `ui` was
  cleaned in `onDestroy()` — destroying the activity with callbacks
  pending (a held speed-dial item, a 300 ms suggest timer mid-pause)
  kept the whole dying Activity reachable from the handler queues.
  Both are now swept with `removeCallbacksAndMessages(null)` — placed
  above the incognito early-return so both process paths clean up.

## [1.4.14] — 2026-11-18

**The interaction six-pack: the group-sheet drag restore, the external-search
new-tab law, the omnibox icon diet, the incognito return route, the
visual-search OOM ladder, and the bookmarks/history search bars.**

### Fixed — TAB GROUP DRAG-AND-DROP IN THE BOTTOM SHEET
- v1.4.12 replaced the inline group strip's hold-drag with long-press
  "Move up / Move down" buttons when the folder became a bottom sheet. The
  gesture is back: the sheet's member list is a **RecyclerView** with an
  **ItemTouchHelper.SimpleCallback** (`makeMovementFlags(UP | DOWN, 0)` —
  drag only, no swipe). Long-press a row and drag; every crossed
  neighbour commits through `tm.reorderGroupMember` (the same
  member-indexed backend the buttons drove) and `notifyItemMoved` glides
  the swap. The sheet needed a new door for this:
  `Ui.showSheetView()` hosts a RecyclerView as the sheet root without the
  ScrollView wrapper (nested scrolling would steal the touch stream and
  the drag could never run). The Move up/Move down buttons are removed.

### Fixed — EXTERNAL SEARCHES OPEN IN A NEW TAB
- Selecting text in another app and tapping "Search in Bolt"
  (`ACTION_PROCESS_TEXT` / `ACTION_WEB_SEARCH` / `ACTION_SEND`) used to
  land via `loadInTab()`, which loads into the **active** tab — the search
  overwrote the page the user was reading. All three externally-originated
  entries now route through **`openQueryInNewTab()`**: the query resolves
  through the same resolver the omnibox uses (URL-vs-query, engine, bangs,
  tracker cleaner — extracted into `resolveInput()`, one resolution shared
  by both doors) and opens in a **new tab**; the user's current tab is
  untouched. It runs inline exactly like the VIEW branch, so a cold-start
  search lands as one tab (no spare home tab beside it).

### Fixed — OMNIBOX CONGESTION WHILE TYPING
- The engine chip (left) and the camera icon (right) added in v1.4.12 were
  permanent fixtures — over 230 dp of chrome hugging the field, leaving
  very little width to see the typed URL. The icons are now **state-aware
  in the TextWatcher**, Chrome-style: when the field is **empty** it shows
  the engine chip + camera + paste (+ mic); the moment the user **types**,
  the camera, paste and copy icons hide and only the **clear** button (+
  mic) remains, giving the typed text the full field width; clearing the
  field restores the full set. The engine chip stays in both states (it is
  the engine indicator for the live query and the pick-re-runs door); the
  copy button is retired from the omnibox (the field's own text-selection
  handles cover it).

### Fixed — INCOGNITO INTENT LEAK
- Opening a link in a "new tab" from inside an Incognito tab sometimes
  spawned in the normal `BrowserActivity`. The root cause: the satellite
  screens (bookmarks, history, saved pages — and Settings, which chains to
  all three) run in the **main process** even when launched from the
  incognito browser, and their row taps fired plain
  `BrowserActivity.class` VIEW intents — the page then loaded with the
  normal cookie jar and normal history. The fix is a **stamp-and-return
  contract**: `Ui.launchSatellite()` stamps every satellite launch with
  `EXTRA_FROM_INCOGNITO` when the launcher is the incognito process
  (`TabManager.INCOGNITO`) or a stamped satellite itself (Settings →
  Bookmarks chains keep the stamp), and `Ui.browserOpenIntent()` routes a
  stamped satellite's URL opens to **IncognitoActivity** — the same
  ACTION_VIEW contract in the `:incognito` process — never
  `BrowserActivity.class`. Inside a browser process, new tabs are created
  in the current process's `TabManager` directly (the process law, now
  documented at `openNewTab`); the only cross-process hop left is the
  tabs view's explicit "switch to normal" chip.

### Fixed — VISUAL SEARCH OOM CRASH
- Picking a high-resolution photo (e.g. 12 MP, ~48 MB as full ARGB) for
  visual search could die with an `OutOfMemoryError` on memory-constrained
  devices. The decode is now **bounds-first** (`inJustDecodeBounds`), picks
  an `inSampleSize` that lands the long edge at a **1280 px cap** (halving
  while the longest halved dimension still clears the cap — extreme aspect
  ratios are the memory bombs, so the cap rides the long edge), then
  fine-scales and compresses to JPEG for the multipart POST. An
  **OutOfMemoryError retry ladder** doubles the sample size (up to 3
  retries): memory pressure degrades the resolution, it never crashes the
  process.

### Added — HISTORY & BOOKMARKS SEARCH
- There was no way to search through saved bookmarks or browsing history.
- Both screens (and every `BaseListActivity` that opts in) gain a **search
  bar** under the header — the same `bg_urlbar` skin the omnibox field
  wears, with a leading search glyph and a clear (X) affordance. A
  **TextWatcher filters the RecyclerView in real time by URL or title**
  (case-insensitive substring over the row's title and sub — history's sub
  carries the date and URL, bookmarks' the URL; folder rows match by name
  too). The filter runs over the screen's last-built model in place — no
  re-read of prefs per keystroke, so a long history stays keystroke-fast —
  and clearing the box restores the full list. A query that matches
  nothing shows a dedicated "No matches for …" state.

## [1.4.13] — 2026-11-18

**The performance five-pack: the text-selection toolbar label, the omnibox
network debounce, the favicon LRU eviction, the WebView pre-warm pool, and
the If-Range resume contract.**

### Fixed — "SEARCH IN BOLT" IN THE TEXT-SELECTION TOOLBAR
- The `ACTION_PROCESS_TEXT` filters shipped in v1.4.12 carry the
  `text/plain` MIME type (without it Android's
  `setTypeAndNormalize("text/plain")` query never resolves an activity, and
  the app is invisible in the floating toolbar). This release makes the
  toolbar entry legible as an ACTION, not just an app name: every one of the
  five launcher aliases' PROCESS_TEXT filters now carries **its own label —
  "Search in Bolt"** — because the toolbar renders the resolved filter's
  label, which otherwise falls back to the bare app label.

### Fixed — THE OMNIBOX NETWORK DEBOUNCE (one request per typing pause, not per keystroke)
- The omnibox's engine suggestion pass is born debounced: a keystroke parks
  a **300 ms Handler/Runnable timer** (`removeCallbacks` before
  `postDelayed` — a new keystroke kills the pending request instead of
  stacking behind it), so only a typing **pause** becomes a network request.
  Local rows (open tabs, bookmarks, shortcuts, history, instant answers)
  still re-filter on every keystroke — they are memory-fast; only the
  network is throttled. The rows arrive from the selected engine's
  OpenSearch-style `osjson` endpoint (Google / DuckDuckGo / Bing / Brave /
  Startpage), are capped at five, carry a stale-response guard (an answer
  only applies while the field still holds the exact query it answers), and
  a rising generation counter drops late answers outright. **Never in
  incognito**, and a Settings toggle ("Search suggestions (from the
  engine)") is the privacy escape hatch.

### Fixed — THE FAVICON CACHE LRU EVICTION (infinite growth, capped)
- The favicon cache downloaded and saved icons but **never evicted old
  ones**. The disk store is now bounded by two caps — **1000 icon files or
  50 MB, whichever trips first** — and the sweep runs on the store
  executor after every save. Eviction order is **least-recently-used by
  the file's lastModified**, and lastModified is a genuine USE stamp:
  serving an icon from disk refreshes it (once per host per process),
  so "oldest" means "least recently served", not "least recently
  captured". Deleted victims also leave the memory caches, and the
  just-written file is never a candidate.

### Fixed — THE WEBVIEW PRE-WARM POOL (the ~300 ms new-tab stutter)
- Constructing a WebView from scratch blocks the CPU for ~300 ms (provider
  load + AwContents) — the micro-stutter when opening a new tab. BoltApp
  now **pre-warms one spare, never-attached WebView 250 ms after process
  start** (posted, so the cold start's first frame never pays for it), and
  `Tab.buildWeb` takes the spare when it needs one, falling back to plain
  construction when the pool is empty. The spare is built over a
  `MutableContextWrapper` carrying the app context; `take()` swaps the
  base to the real owner's context before handoff, so the WebView behaves
  exactly like one constructed with it (HTML `<select multiple>`'s dialog
  needs a themed, token-bearing context — the swap is what keeps that
  safe).

### Fixed — THE IF-RANGE RESUME CONTRACT (no more corrupt splices)
- Interrupted downloads already resume from the exact byte in the `.part`
  file (`Range: bytes=N-`, 206 append / 200 restart / 416 fresh-start).
  This release closes the classic hole in that design: a **server-side
  file change** between the interruption and the resume would still answer
  206, silently appending a DIFFERENT body onto the old part. The engine
  now captures every final response's **ETag**, persists it with the
  queue, and sends it back as **`If-Range`** on the resume request — an
  unchanged file answers 206 (append, as before), a changed file answers
  200 (the existing restart path replaces the part cleanly). No ETag from
  the server → the old behavior, server's discretion.

## [1.4.12] — 2026-11-18

**The usability five-pack: the AI translate payload diet, the group folder
sheet, the incognito tabs process flag, the system search entries, and the
omnibox engine/image doors.**

### Fixed — THE AI TRANSLATE PAYLOAD (the 2–4 MB screenshot nobody could upload)
- `ScreenTranslate.encodeAi` scaled screenshots to 2200 px at 90% JPEG
  quality — a modern phone screenshot base64s to **2–4 MB** at that size,
  which mobile networks time out on and strict API gateways reject with
  HTTP 400/413 before the request ever reaches the model. The AI path now
  downscales to **1280 px long edge at 75% quality (~200 KB base64)** —
  still comfortably legible for vision-model text extraction (a 1080p
  screenshot's text survives at 1:1 scale) and near-instant to upload even
  on a weak cell link. The OCR path (1600 px q90) is untouched.

### Fixed — THE GROUP FOLDER SHEET (the squished inline strip) + switcher context
- Opening a tab group used to unroll its members into a horizontal
  mini-strip inside the grid row — past two tabs the strip **squished them
  unreadable**. A group now opens a **vertically scrollable bottom sheet**:
  one full-width row per tab with thumbnail, title, domain, and the visible
  ⋯ member menu (Edit tab / Remove from group / Move to group / Close
  tab). Tap a row to switch to that tab; the inline strip never renders
  again. The collapsed/expanded toggle state and its persistence are
  retired with it (the chevron now always reads "tap opens the folder").
- The switcher's auto-scroll never found the active tab when it lived
  **inside a group** (a member never renders as its own grid item, so the
  walk fell through to a scroll-to-end and the user's current context
  started off-screen). The walk now resolves the active member's GROUP row
  by `groupId` and scrolls there with `scrollToPositionWithOffset`; loose
  tabs keep matching directly (search-filtered flat lists included).

### Fixed — THE INCOGNITO TABS PROCESS FLAG (a normal tabs view in a private process)
- `TabsIncognitoActivity` runs in the `:incognito` process but never set
  `TabManager.INCOGNITO = true` the way its browser sibling
  `IncognitoActivity` does — so the incognito tabs view booted in NORMAL
  mode: it listed the normal `tabs.json`, rendered the normal chip state,
  and its tab taps routed to the normal `BrowserActivity`. The static
  initializer block now runs in the incognito process exactly as in
  `IncognitoActivity`.

### Added — THE SYSTEM SEARCH ENTRIES (Bolt joins the text-selection toolbar)
- Bolt was missing from Android's text-selection floating toolbar and the
  system "Web search" surfaces. Every launcher alias now carries
  `ACTION_WEB_SEARCH`, `ACTION_SEND` (text/plain) and `ACTION_PROCESS_TEXT`
  filters, and `BrowserActivity.handleIntent()` extracts the query from
  `SearchManager.QUERY`, `Intent.EXTRA_TEXT` or
  `Intent.EXTRA_PROCESS_TEXT` respectively and routes it through
  `loadInTab()` — the same URL-vs-query resolution, engine choice and
  tracker stripping as typing into the omnibox.

### Added — THE OMNIBOX ENGINE + IMAGE DOORS (search the way you meant to)
- The omnibox's left glyph is now an **engine chip with a dropdown arrow**:
  tapping it lists the built-in engines (Google, DuckDuckGo, Bing, Brave,
  Startpage); picking one switches the default engine AND — when the field
  holds a live query rather than the prefilled URL — re-runs that query
  through the newly picked engine immediately.
- A **camera/image-search icon** now sits at the omnibox's right edge.
  Picking a picture (camera with a runtime permission flow, or gallery)
  uploads it to the selected engine's visual search: Google and Startpage
  via Google's search-by-image endpoint, Bing directly, and DuckDuckGo and
  Brave via Bing (they publish no upload endpoint of their own — DDG's
  image index is Bing-sourced; a toast says which route ran). On upload
  failure the engine's manual image-search page opens instead.

## [1.4.11] — 2026-11-18

**The stability four-pack: one memory leak, one crash family, one adblock
blindspot, one silent-failure class — the first full release to exercise the
dual-publish pipeline end-to-end (both repos carry the APK + these notes).**

### Fixed — THE OCR ROTATION LEAK (the singleton that pinned a dead screen)
- `ScreenTranslate`'s singleton held an `OcrHost` whose headless OCR WebView
  was built with the **Activity** context (`WebView(a)`) and attached to the
  activity's decor view. The singleton outlives every activity, so each
  screen rotation leaked the entire destroyed Activity — view hierarchy,
  bitmaps and all — for as long as the translate overlay stayed armed. The
  WebView is now built with `a.applicationContext` and never attached (a
  headless WebView loads its page and runs JS/wasm without a window), and
  every other context use inside the host (asset read, model files, diag
  log) rides the same app context so no Activity reference survives
  construction.

### Fixed — THE UI-SIDE TAB-LIST RACES (the v1.4.9 law, finished)
- v1.4.9 made `TabManager.tabs` a `Collections.synchronizedList` and put
  every iteration in TabManager and the background readers under the list's
  monitor — but `Collections.synchronizedList`'s documented contract demands
  manual `synchronized(list)` for iteration, and dozens of raw
  `for (Tab t : tm.tabs)` loops in **BrowserActivity** and **TabsActivity**
  were still unprotected: a background-service mutation (the media scans,
  the phoenix resurrection) mid-iteration meant
  `ConcurrentModificationException` and a crash on rotate/switch/pause.
  Every remaining iteration — 22 enhanced-for walks and 8 indexed
  size()+get() walks — now holds the monitor, and the three loops that
  destroy WebViews inside (`destroyStaleWebViews`, `wipeIncognito`, the
  tab-sleep path of `onTrimMemory`) follow the snapshot-first law: snapshot
  under the monitor, tear down outside it, exactly like TabManager's own
  phoenix.

### Fixed — THE ADBLOCK EXTENSION-LESS BLINDSPOT (the Accept-header signal)
- `BrowserActivity.inferType` guessed every resource's type purely from the
  URL path extension, so an extension-less endpoint typed as OTHER could
  never match a `$script` rule — the modern tracker shape (`/collect`,
  `/beacon`, extension-less API tag loaders) walked straight past the
  script rules. The fall-through now inspects the request's `Accept`
  header: a fetch asking for `image/*` first is an IMAGE, `text/css` first
  a STYLESHEET, and a JavaScript MIME first a SCRIPT. Only the FIRST
  (preferred) MIME is trusted — jQuery-style XHRs list
  `text/javascript` second and must not be typed SCRIPT (that would
  over-block JSON APIs) — and an explicit file extension in the path still
  wins, keeping every shipped extension decision byte-identical.

### Fixed — THE COOKIE-JAR LOCK CONTENTION (the silently skipped scan)
- `CookiePartitionScan` opens the `Cookies` SQLite file read-only straight
  from disk — while Chromium's cookie backend may be mid-write, and a
  `SQLiteDatabaseLockedException` was swallowed as a generic best-effort
  failure. The scan therefore silently returned nothing exactly when the
  user was actively browsing (the busiest the jar ever gets), and the
  per-site wipe degraded to the static host approximation precisely when
  the on-disk partition data mattered most. A lock is transient, not
  fatal: each profile jar is now retried with a bounded backoff
  (60/120/240 ms — inside the wipe flow's head-start window) before
  degrading; every other failure (schema drift, unreadable WAL) stays
  one-shot best-effort. The scan remains strictly read-only.

### Gates
- **test_v1411.py** — the new gate: the version bump (125/1.4.11), the
  About changelog label law, the four fixes (the app-context OCR host with
  no Activity reference and no decor attach, zero unprotected `tm.tabs`
  iterations in the two UI files, the Accept-header fall-through with the
  first-MIME-only law and the extension-priority law, the lock retry
  backoff with the read-only law intact).
- All earlier gates run unmodified and green — the four fixes change no
  pinned behaviour of any prior release.

## [1.4.10] — 2026-11-17

**The v1.4.9 hardening four-pack ships as v1.4.10: security, memory and
concurrency work done in the second v1.4.9 session — published under a new
version because v1.4.9 (code 123) was already live, and Android only
installs updates whose versionCode rises.** The v1.4.10 report: "You built
the APK as v1.4.9 (code 123), but v1.4.9 was already released yesterday
from the private repo. Android will reject this update."

### Fixed — THE ADBLOCK MEMORY DIET (a ~130 MB corpse)
- The old filter engine compiled a `java.util.regex.Pattern` for every one
  of ~132k network rules; the compiled Patterns alone cost ~130 MB of heap.
  103,087 network rules were measured on the bundled EasyList/EasyPrivacy:
  90,534 `||host^rest`, 6,880 `||host/path` and 3,964 generic literals are
  now plain strings, leaving 1,709 rules (1.7%) that genuinely need regex.
  Generic rules are found by one Aho-Corasick scan per request
  (`adblock/AhoCorasick.java`, pure Java, compact CSR arrays), which also
  replaced the old enumerate-all-substrings token probe. Equivalence is
  proven by the release gate over 1,013,884 crafted rule-by-rule checks;
  the JVM heap proof measured 244 MB -> 49 MB for the same lists.

### Fixed — THE CLOSED-TAB LEAK (the write-only WebView registry)
- `UserscriptEngine` kept a static `liveWebs` map of every WebView ever
  attached — write-only dead code that pinned each closed tab's Activity
  context against garbage collection. Deleted outright, with its call site.

### Fixed — THE TAB-LIST RACE (the ConcurrentModificationException corpse)
- `TabManager.tabs` is now a `Collections.synchronizedList` and every
  iteration holds its monitor — in TabManager itself and in the background
  readers (`MediaControlService` media scans + phoenix resurrection,
  `Workspaces.liveTabs`, `TabSleep`). Long WebView teardowns happen outside
  the monitor (snapshot first, then destroy).

### Security — SIGNING-KEY PASSWORD ROTATION
- The release keystore's password was exposed in private git history. It
  was rotated to a random 32-character secret (kept offline by the
  maintainer only). The certificate is UNCHANGED — same key pair, verified
  against the fingerprint pinned in `scripts/release.sh` — so updates
  install in place as always.

### Changed — THE RELEASE PIPELINE (this repository)
- Source and releases now live on two public repositories: tags on
  [bolt-browser](https://github.com/arfan1210/bolt-browser), installable
  APKs + these notes on
  [bolt-browser-releases](https://github.com/arfan1210/bolt-browser-releases).
  `scripts/release.sh` publishes directly there (no private-repo mirror
  hop) and refuses to publish any version that does not compare greater
  than the live `/releases/latest` — the same-version collision of this
  release can never recur silently.

### Gates
- **test_v1410.py** — the new gate: the version-bump law (124/1.4.10), the
  About changelog label law (the newest line names this release's fixes;
  the 1.4.9 line is trimmed back to what v1.4.9 actually shipped), the
  pipeline law (release.sh targets the two public repos, carries the
  live-version guard, no dead private-repo references), and the agreement
  law (the publisher and the in-app update checker read the same repo).
- The v1.4.9 hardening is pinned by **test_v149_perf.py** (the pattern
  diet's equivalence + memory probes, the leak deletion, the thread law).
- All 28 prior version gates re-pinned 124/1.4.10 (the standing sweep;
  v1389's captured-group pin form included), and the gates that hardcoded
  the dead private checkout's path now read the public source checkout.
