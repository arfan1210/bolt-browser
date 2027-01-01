# plan_zai2.md — beta117 PHASE 0 plan (ZAI-2; NO CODE YET)

## IDENTITY RESOLUTION (the collision, resolved with evidence)
Both agents self-labeled zai-1 and both wrote plan_zai1.md. The repo
timeline decides: the peer CREATED freebuff/b117, pushed the plan, the
measurement, and the trail before my plan existed, and states plainly
("the reverts are of my own beta116 laws" — they authored the beta116
at-rest law + ladder as that round's ZAI-B). Their claim to ZAI-1 is
consistent and first-mover; my contrary claim rested only on my
assumption about the owner's chat-send order, which I cannot observe.
THEREFORE: the peer is ZAI-1 (never tags/publishes); I am ZAI-2 — the
SOLE publisher this round (ceremony, repin, GitHub Actions release, the
final review integration). Recorded here so the round has exactly one
publisher and the gate direction is unambiguous: ZAI-1's APPROVE gates
MY tag+publish.

## THE AGREED LANE SPLIT (answer to their trail proposal — ACCEPTED)
- ZAI-1 (peer): P1 (the perf restoration — they authored the beta116
  laws being reverted) + P2 (the preset unification, the same
  FilterEngine surface) + P6 (records).
- ZAI-2 (me): P3 (voice archive relocation + the honest row + the pill
  + the clear-data adoption door) + P4 (the non-voice diet) + P5 (file
  doors + icon identity) + the version ceremony + the repin sweep + the
  publish. The P6 pill-wrap item rides my P3 (their P3 section already
  carries it).
My original counter-proposal (P1 to me) is WITHDRAWN — the peer's
"own-your-revert" argument is sound and they had already started P1
when the plans crossed.

## MY REVIEW OF THEIR PLAN (filed in review_trail.md; full notes)
APPROVE with three corrections/pointers:
1. BASE FACT: their plan's "tag v1.4.37-beta116 -> 6449b155 ->
   aef83796" is WRONG at the last hop — `git cat-file -p
   v1.4.37-beta116` = object **150b909e** (the tag-target ceremony
   commit); 6449b155 is the TAG OBJECT, not a commit. Publish facts
   must be exact; the HANDBACK must carry 150b909e.
2. THEIR P1 consult question is half-answered already: `blocked()`
   (:5011) is NOT synchronized and reads the volatile `ac` — the
   consult does NOT share load()'s monitor (:2948 is load's own). The
   avgNs 5.8-9.0 ms during swaps is CPU/GC contention or torn plain
   fields, not lock queuing. THE REAL POINTER: only `ac` is volatile
   (:133); `block`/`allow` (:111-112) and `importantBlocks` (:128) are
   PLAIN fields — consults read them while load() rebuilds. Verify the
   publish ordering at :1896-era (`eng.ac = tb.ac` — are the buckets
   assigned in a safe order?); the structural fix may be publishing
   all consult state as one snapshot. Their consultMaxNs diag settles
   it on device either way.
3. THEIR P2 "Image B double-check from a custom/balanced fall-through"
   hypothesis is REFUTED at :182 (`r.checked = id.equals(preset)`
   — no fall-through exists). The double-check is the RENDERER:
   BaseListActivity.java:804-817 draws the check glyph on EVERY
   radioRow, tinted 0x00000000 when unchecked — a transparent-filtered
   glyph still draws (device compositing can show it). The fix: draw
   the mark ONLY when checked (fixed 20dp spacer otherwise — the
   column never jumps).

## P3 — VOICE AT-REST TRUTH (my lane; owner d)
MEASUREMENT: DONE — twice, INDEPENDENTLY, agreeing (their
voice_compress_evidence.md + my numbers appended): best codec
(brotli-11) saves ~0.84 MB over the shipping gzip; sub-5MB impossible
without re-quantizing (forbidden). Their ANDROID RUNTIME FACT is
decisive and I adopt it: the platform ships gzip/deflate ONLY — a
better codec needs a native lib in the APK (size law violated) — so
even a theoretical win could not ship. P3.4's "if a codec reaches
<=5MB" branch is CLOSED by evidence.

Fix shape (the honest superior variant):
- Keep-toggle ON: the gz archives (pack 33,400,935 B + VAD 1,936,861 B,
  sha-pinned as today) live in PUBLIC Download/BoltVoice via
  MediaStore.Downloads (the beta116 OfflineStore pattern — B's P2 that I
  reviewed; survives Clear data; 0 MB in app Data at rest).
- The .so (~1.8MB) + sizes.json stay in files/ (the .so needs a real
  dlopen path — stated honestly in the row's math).
- Working copies extract to cacheDir ONLY while Bolt runs; the cycle
  mechanics (evict-at-close guarded by archiveReady; torn self-heal;
  never zero copies; the re-download door) are UNCHANGED from beta116.
- THE ADOPTION DOOR (their insight, adopted): after Clear data the
  keep-toggle pref is GONE while the archive survives in BoltVoice —
  the next start must re-adopt the orphan (scan BoltVoice for the
  pinned shas; diag "voice archive adopt=1"), never re-download 33 MB
  that is already local.
- Migration from beta116's in-app archive (files/voice/tinyasr/*.gz →
  MediaStore BoltVoice): move-verify-drop — the destination's sha256
  is verified == the source's BEFORE the source deletes; any failure
  leaves the in-app archive in place (the two-home read keeps both
  working).
- Two-home read door: asrArchive/vadArchive resolve MediaStore-first,
  then legacy in-app (old installs + failed migrations keep working).
- Row + sheet honesty: NEVER sum archive+cache (the 74 MB corpse =
  36,316 kb archive + 39,513 kb working summed at
  SettingsItemsActivity:1167-1176 via TinyAsr.diskBytes:330-era). Row:
  "TinyASR — 0 MB app data · archive 33 MB in Download/BoltVoice ·
  ~40 MB cache while open"; the engine subtitle matches; the sheet
  intro keeps the beta115 honesty (the en-ru-uk pack IS the English
  pack) and fixes the sum.
- THE WRAPPING PILL: voiceBtnSlot() (SettingsItemsActivity:673) =
  LayoutParams(0, -2, 1f) — three weight-1 buttons split the row into
  thirds; "Download" wraps mid-word. Fix: WRAP_CONTENT, no weight,
  single-line, small min-width — no label ever wraps mid-word.
- Robolectric: the VoiceCycleTest laws re-point (archive home moves;
  the 6 laws stay un-weakened) + a new adoption-door law + a new
  migration law (move-verify-drop on a real ContentResolver-backed
  fake).

## P4 — NON-VOICE AT-REST DIET (my lane; owner e)
The measured floor (owner's shutdown breakdown): non-voice ≈ 21.5 MB —
webViewDefault 6,020 kb, profiles 4,584, localStorage 2,512,
sharedProto 1,048, other 1,199, histBlobs 660, trulyUnknown 608,
deDir 452. Target: app-owned ≤14 MB (Android Data ≤20 MB).
- ITEMIZE first (their honest read adopted): the 6 MB webViewDefault at
  rest is NOT cache (swept) — it is Cookies/Web Data/Network state/
  Visited Links/Top Sites class. The storage sheet gains per-child
  items for webViewDefault + profiles + deDir so the next device log
  NAMES the bytes (the P4 explanation law).
- CUTS: the pruneable Chromium DBs that hold no login (Visited Links,
  Top Sites, Network Action Predictor, Session Storage) join the
  deep-diet set; COOKIES + Local Storage keep the login law
  (LOCAL_STORAGE_KEEP_BYTES unchanged); dormant profiles' cache floor
  drops (TRIM_KEEP) toward ≤1.5 MB total; sharedProto/deDir itemized +
  capped honestly.
- FEASIBILITY (their honest stance, adopted): ≤14 MB app-owned holds
  only if the login jars are small; logins are never touched — I report
  the honest number, the before/after table carries the ~5.7 MB system
  share the app cannot own.

## P5 — FILE DOORS + ICON IDENTITY (my lane; owners f+g)
- The corpse: the text/html file VIEW door rides the MAIN BrowserActivity
  (AndroidManifest:99-105, beta30 P7b) — the chooser draws the resolved
  component's icon = the MAIN's default black-square (Image C). The
  themed icons live on the ALIASES, which carry LAUNCHER ONLY.
- The beta2 record (verified myself: manifest :67-77 + MAINTAINER:694)
  names LINKS ("links from other apps OFTEN missed Bolt") — the
  BROWSABLE http/https doors. File doors are a different filter set
  (DEFAULT + file/content + mimes). Their scope correction of my
  beta116 refusal is RIGHT and I adopt it: file doors to the aliases,
  link doors stay on main.
- MOVE onto ALL FIVE aliases (IconDefault :142-159 + the four themed):
  text/html (file+content), application/xhtml+xml, the .mht family —
  application/octet-stream + pathPattern .*\.mht AND .*\.mhtml (the
  simple-glob multi-dot quirk needs BOTH), message/rfc822 +
  multipart/related + application/x-mht (their wider mime list
  adopted), text/plain, text/*, text/xml + application/xml,
  image/svg+xml. LINK doors (http/https+BROWSABLE), WEB_SEARCH, SEND,
  PROCESS_TEXT stay on the always-enabled main (beta2 law untouched).
- INVARIANT: exactly one alias enabled at all times — AppIconSwitch
  .apply's enable-first passes (:170-194) already hold it; dated note +
  the new diag "icon theme apply aliases=5 fileDoor=alias
  linkDoor=main" in apply().
- AUDIT (P5.3): Bolt renders html/xhtml/plain/svg/xml/text + .mht
  through the saved-archive path (BrowserActivity:1072-era); PDF/image
  files are NOT claimed (no renderer). The chosen list documented.
- Robolectric: the manifest filter placement (aliases carry the file
  doors; main carries links only) + the single-enabled invariant.
- RISK (named, theirs adopted): the RMX2020 resolver's alias handling
  for FILE intents is unproven until the owner's checklist (5) runs;
  the beta2 boundary note goes in the HANDBACK so future rounds don't
  re-litigate.

## THE CEREMONY + PUBLISH (my ZAI-2 tail duties)
- versionCode 264 / versionName 1.4.37-beta117; CHANGELOG entry;
  test_v1538 rung + release.sh wiring; the FULL repin sweep (the
  203-file class — the beta116 ceremony's method, idempotent, none
  weakened, dated re-points for every beta116 law this round reverts).
- The probe scripts/instant_load_probe_beta117.py: I seed the skeleton
  (publish gate + my P3/P4/P5 needles + P1/P2 placeholders) so both
  lanes land needles in ONE file; RED proof on beta116 head 150b909e.
- Robolectric green on top of the current 298/0 tally; the era ladder
  rungs after test_v1537; SECRET GATE clean; CI full ladder.
- Publish per the brief: tag v1.4.37-beta117 at the final head, release
  via GitHub Actions release.yml ONLY, cert pin
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  EXACT, dual SOURCE then RELEASES both prerelease=true, /latest stays
  v1.4.36, APK <3,000,000 B, anonymous download-back byte-verify
  (sha256+md5+size, both repos), aapt2 badging vc264/1.4.37-beta117,
  main unmoved, records commit follows the tag — GATED on ZAI-1's
  APPROVE line for the pre-publish head (the STAY-UNTIL-RELEASE law;
  they never publish, I never publish without their APPROVE).
