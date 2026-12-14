# Bolt Browser — the detailed reference (maintainer log)

This file is the project's full engineering history and standing laws —
the future-reference edition split from the front page in v1.4.37-beta25
(the front `README.md` stays short: features, install, links). Read top
to bottom; the newest learnings are last. The per-version gates
(`scripts/test_v*.py`, run in order by `scripts/release.sh`) and
`CHANGELOG.md` carry the per-release mechanics.

## Project layout

```
app/src/main/java/com/bolt/browser/   single module, Java + Kotlin
app/src/main/java/com/bolt/browser/adblock/   FilterEngine + AhoCorasick (v1.4.9)
app/src/main/assets/filters/          EasyList / EasyPrivacy snapshots
app/src/main/assets/                  WebAuthn compat layer, OCR host page
scripts/                              test gates + release tooling
```

The `scripts/test_v*.py` files are version gates: each release must pass its
gate plus all earlier ones (`scripts/release.sh` runs them in order before
building). They are plain Python + static analysis — no device required
except where a gate spawns the emulator probes. Several gates compile and
RUN transcribed Java probes (the B sections) — they need `javac` on PATH
(see `scripts/setup_toolchain.sh`).

## Anti-recycle / sandbox-wipe protection

**A standing law, not a suggestion.** The workspace (checkout, toolchain,
keystore) can vanish between sessions; every recipe below has paid for
itself at least once (the v1.4.22 corpse was reconstructed from the shipped
APK's bytecode; v1.4.35/36 re-ran the FULL verification after two recycles).
Every future session — human or AI — follows this WITHOUT being told:

1. **Per-problem WIP pushes (wip/vNNNN).** The release branch is
   `wip/vNNNN` (vNNNN = the version without dots, e.g. `wip/v1437`),
   created from `main` before any work. The branch is PUSHED to the source
   repo immediately after every problem is completed (not at the end of
   the session — after EACH problem). Never work on `main`; `main` moves
   only at release (merge at release, per the ANTI-RECYCLE law).
2. **Bundle + patch backups into `download/`.** After every push, a
   `git bundle` of the branch lands in the persistent `download/` directory
   (`bolt-wip-vNNNN-pN.bundle`, one per problem), and before any risky
   operation (rewrites, repins, release pipeline) a `.patch` backup rides
   beside it. `download/BACKUP-INDEX.md` is the index: it names every
   bundle/patch, the commit it carries, and the restore recipe below.
   Restore: `git fetch /path/to/bundle wip/vNNNN:wip/vNNNN` then
   `git checkout wip/vNNNN` (or `git merge --ff-only` from the fetched
   head). A fresh sandbox is lossless if the bundles are intact.
3. **Keystore re-verification from backup BEFORE any signing.** The
   keystore (`bolt.keystore`) lives outside the repo; after any restore,
   verify it BEFORE the first signed build:
   `keytool -list -v -keystore bolt.keystore -storepass <pass> -alias bolt`
   must print SHA-256 `BC:D5:7E:B4:2C:A7:70:A3:40:F7:8A:D6:4B:56:99:9D:
   62:38:F8:8A:B1:94:CC:8C:78:7E:E4:60:82:93:8A:E4` — the app identity is
   pinned to that fingerprint; a different key is an uninstall-event for
   every user. Never commit the keystore or its passwords; signing creds
   ride the gitignored `local.properties`.
4. **Toolchain rebuild via `scripts/setup_toolchain.sh`.** The grafted
   toolchain (JDK 21 at `../jdk21`, Gradle 8.9 at `../gradle-8.9`, SDK 34
   at `sdk/`) is rebuilt with that one script; builds run with
   `JAVA_HOME` set and `GRADLE_USER_HOME=/home/z/my-project/.gradle-home`
   (the workspace-shared cache). The platform android-34 `android.jar`
   re-fetches on the first compile if the recycle ate it.
   **THE SELF-CLONE TRAP (wip5, dated 2026-12-02):**
   `setup_toolchain.sh` CLONES THE REPO ITSELF — when
   `$BASE/bolt-browser` is absent it runs
   `git clone https://github.com/arfan1210/bolt-browser.git` there
   (HEAD = origin/main) and scaffolds the gitignored
   `local.properties` with placeholder passwords. A restore that runs
   setup BEFORE fetching the work branch therefore lands on MAIN with
   the toolchain believing it restored — the wip5 session paid this
   exact corpse (the bundle's `wip/v1437` checkout was nested INSIDE
   the fresh clone and one `rm -rf` nearly ate the restored branch;
   lossless only because the bundle survived). THE ORDER IS THE LAW:
   clone/fetch the branch FIRST (or checkout `wip/vNNNN` right after
   the self-clone), then run setup, and never `rm -rf` inside
   `$BASE/bolt-browser` without checking for a nested checkout.
5. **Robolectric android-all jar refetch (the Aliyun mirror).** The
   ~150 MB `org.robolectric:android-all-instrumented` jar lives in the
   machine-local maven layout `/home/z/my-project/robolectric-deps`
   (`build.gradle` points `maven.repo.local` / `robolectric.dependency.
   repo.dir` there). If the recycle ate it, the FIRST `gradle
   testDebugUnitTest` run re-fetches it through the aliyun mirrors
   `settings.gradle` orders above mavenCentral (mavenCentral 429s this
   sandbox). No manual step needed — just budget the first run's download
   time.
6. **Gradle workerMain stale-lock cleanup.** A recycled sandbox can leave
   gradle's worker cache locked: a build hangs with
   `Timeout waiting to lock ... workerMain`. The fix is exact:
   `rm -rf $GRADLE_USER_HOME/caches/8.9/workerMain` (the bootstrap jar
   re-seeds on the next build). Also clear sibling stale locks
   (`caches/journal-1/*.lock`, `caches/8.9/*.lock`) only when the same
   timeout names them.

## Development notes (maintainer log)

This section is the running context for anyone (or any AI session) picking
the project up cold. Read top to bottom; the newest learnings are last.

**2026-11-24 (v1.4.30): THIS LOG WAS COMPRESSED.** The per-version
session narratives (v1.3.x through v1.4.29, ~2,400 lines) are summarized
into era histories below; the FULL mechanics of every historical round
live in its gate (`scripts/test_v<version>.py` — the dated re-point
notes inside those gates ARE the history) and in the per-release
CHANGELOG.md. Nothing load-bearing was dropped: every current law is
still named, every known-good number is still recorded, the
environment lessons and the wipe story survive.

**The workflow law.** Every behavioural change ships with its own gate
(`scripts/test_v<version>.py`) that pins it forever; older gates may be
re-pointed only with a dated note when a later change legitimately moves
their target. Before any release: ALL gates green (a sweep re-points
every prior gate to the current versionCode/versionName first — see
`scripts/repin_gates_<version>.py`), then the full Robolectric unit
suite incl. the launch smoke, then `release.sh <ver>` builds, checks
the APK size law (hard fail over 6,000,000 B), checks the signing cert
against the fingerprint baked into the script, and dual-publishes. The
signing key NEVER lives in this repo — credentials come from a
gitignored `local.properties` or `BOLT_*` env vars.

**THE TOKEN LAW.** The release pipeline's GitHub credential rides the
`GHTOKEN` environment variable (or a `.ghtoken` file) at RUN TIME ONLY:
never committed, never logged, never written to a tracked file, never
stored in a remote URL, never in a release body, never in a backup
bundle. Before every push: a zero-hit token scan over tracked files and
a clean-remote check. (The token rotates; chat exposure is accepted —
the only hard rule is that it never lands in either public repo.)

**The signing identity (pinned).** Keystore: PKCS12, alias `bolt`, DN
CN=Bolt Browser, OU=Bolt, O=Bolt, L=Dhaka, C=BD, valid 2026-10-26 →
2054-03-13. Certificate SHA-256
`BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4`
(the v1.4.8/v1.4.9 signer — the SAME cert verifies every release since;
`release.sh` hard-fails on any mismatch). Keystore file SHA-256
`0eadc7c2…edec3948`. Password history: the original leaked in private
chat and was rotated (v1.4.9 session, `keytool -storepasswd`; PKCS12
keys ride the store password); the current secret lives only in the
maintainer's workspace + offline backup.

**Known-good numbers (release builds, the size law budget 6,000,000 B):**

| Version | APK bytes | Notes |
| --- | --- | --- |
| v1.4.23 | 3,325,166 B | the critical rebuild; first release under the launch law |
| v1.4.24 | 3,037,761 B | the big size reclaim |
| v1.4.25 | 3,140,403 B | +102 KB = the CORE math font rebuy |
| v1.4.26 | 3,147,999 B | the four-fix round (buffer pin era) |
| v1.4.27 | 3,150,771 B | the four-fix round (CSS exemption + real grids) |
| v1.4.28 | 3,155,927 B | the security + visibility round |
| v1.4.29 | 3,158,499 B | the reachability round; sha256 `7f5e150c…3576f`; release ids 456367850 (source) / 456367966 (releases); /latest serves 143/1.4.29 |
| v1.4.30 | 3,165,467 B | the field round (+6,968 B: the QR producer probe + the rotate button + the return leg + the AI web legs + popup hardening + the table re-fill); sha256 `2449f992…1784c`; release ids 456744685 (source) / 456744818 (releases); /latest serves 144/1.4.30 |
| v1.4.31 | 3,177,569 B | the performance-and-quiet round (+12,102 B: the stripe calibration + the device table/seed, the three-door exit sweep, the trim-storm table, the single-injection rework, the passkey bootstrap + lazy full layer, the glass diet, the perf diag lines); sha256 `2b205f34…72cde`; release ids 457274128 (source) / 457274328 (releases); /latest serves 145/1.4.31 |
| v1.4.32 | 3,180,301 B | the orientation round (+2,732 B: the base-angle table + the user-offset split, the compound-anisotropy acceptance, the chroma + dual-binarizer ladder, the quiet pack); sha256 `6418f6c5…36281`; release ids 459465030 (source) / 459465230 (releases); /latest serves 146/1.4.32 |
| v1.4.33 | 3,184,821 B | the field round (+4,520 B: the portrait lock + the active-array read/pad compensation + the dot-closing legs + the chooser-is-not-consent decision + the stale-backdrop pair + the door/deep matrix + the per-hook fallback diag); sha256 `acd51a8f…ff652`; release ids 459763340 (source) / 459763480 (releases); /latest serves 147/1.4.33 |

Every release's signature verifies against the pinned cert above; every
release is md5/sha-verified on the download-back of BOTH repos and the
anonymous live downloads are re-checked before the release is declared.
Publish order is a LAW: the SOURCE repo first, the RELEASES repo last.

**The eras.**

*v1.3.x — the foundation.* Pure-Java app, zero Gradle dependencies for
years, then the deliberate adds (ZXing core for the authenticator, the
commonmark + JLatexMath pair for chat rendering). The standing UX
surface (tabs, workspaces, adblock, userscripts, translate, TOTP
authenticator, QR toolkit, offline page marks) and the first gate
files. The adblock engine's shape (Aho-Corasick literal scan + the
small regex remainder) was proven here with a 1,013,884-case
equivalence run and a 244 MB → 49 MB heap measurement. The v1.4.9
hardening four-pack (pattern diet, userscript leak delete, the
TabManager thread law, the keystore rotation) closed it.

*v1.4.0–14 — the feature era.* Screen translate pipelines, the AI
bridge (Gemini + OpenAI-compatible), media controls/PIP, the download
UI, the data saver, visual search, the QR scanner (v1.3.37) and its
gallery engine, workspaces/sleep, backup/restore. The gates grew to
match; `scripts/run_gates.py` runs the whole ladder.

*v1.4.15–22 — the reliability era.* The token-budget and free-tier
patience laws in the AI path, the chain law (a custom model still
carries default + fallbacks), the markdown/LaTeX chat renderer, the
translate-model picker, the attachment lifecycle, the body-carrier law
(a request with a body is a user action — never stubbed, never
blocked), the raw-response evidence channel, the 503 ladder. This era
ended in the CRITICAL REBUILD: the maintainer's workspace was wiped
and v1.4.22 was reconstructed from the shipped APK by decompiling R8
output — the launch law (v1.4.23) exists so that can never happen
silently again.

*v1.4.23–29 — the law era (the current regime).* Each round named its
laws; the list below is the CURRENT law set (name → the one line):

- THE LAUNCH LAW — the Robolectric launch smoke runs the real
  Application.onCreate into the first home render before anything
  signs; a FATAL EXCEPTION fails the release before any user does.
- THE GATE LAW — every behavioural change ships pinned; sweeps re-point
  prior gates with dated notes; dated re-points are the only honest way
  a target moves.
- THE SIZE LAW — the release APK stays under 6,000,000 B, hard-failed
  in the pipeline.
- THE CERT PIN — `apksigner` output must equal the pinned SHA-256 above
  or the release dies.
- THE TOKEN LAW — see above.
- THE NO-SECRET-DIAG LAW — no URL, code, state, token, cookie, API key
  or query text ever rides a Diag line, toast, or release report (the
  popup lines name lifecycle events + base domains only).
- THE BODY-CARRIER LAW — requests that carry a body (uploads, presigned
  PUTs, CORS preflights) are never stubbed or adblock-blocked.
- THE IDENTITY-AGREEMENT LAW — a popup/child carries the opener's UA +
  client-hints metadata; the IdP must see the same browser in both.
- THE BRIDGE-FREE CHILD LAW — a consent popup child is a plain
  WebView: no Bolt bridge, no hooks, no page-surface privileges.
- THE NETWORK-PASS-ONLY LAW (v1.4.30) — that child may ride the
  adblock ENGINE's network judgment only (no JS injection, no cosmetic
  engine, no userscripts; body carriers untouched).
- THE AUTH-HOLD LAW (v1.3.100, v1.4.29 public) — the OAuth URL-shape
  classifiers (`Tab.isAuthRequestUrl/isAuthResponseUrl`) are one law
  shared by the UA hold and the popup allowlist; they never drift.
- THE NO-SHRINK LAW (v1.4.29) — AI table cell type never scales down;
  a wide table overflows honestly and scrolls horizontally.
- THE VIEW-SPACE TRANSFORM LAW (v1.4.29) — TextureView.setTransform
  consumes view-local geometry: undo the implicit stretch FIRST, then
  rotate/cover/center.
- THE PRODUCER-TRANSFORM LAW (v1.4.30) — the HAL can bake a rotation
  into the preview picture (the SurfaceTexture producer transform
  TextureView already applies): probe it on the first frame + after
  every re-pin and SUBTRACT it; the user's rotate button adds last and
  persists per (sensor, display) pair.
- THE RETURN-LEG LAW (v1.4.30) — an OAuth popup child that committed
  the RP callback is flowCompleting: a ~6s watchdog, any left-RP
  commit, and ANY close (its own window.close included) all close the
  child and refresh the opener; the idle retire is navigation-aware.
- THE SECOND-POPUP LAW (v1.4.30) — a flowCompleting child is never
  retired by a fresh window.open (refuse + toast); ordinary children
  keep retire-and-replace.
- THE WEB-LEG LAWS (v1.4.30) — the AI web search is opt-in (Web chip,
  default OFF), confirmed once per process (the question + public page
  text leave the device, metered included), NEVER in incognito; the
  grounding tools ride the CHAT body only; refusals fall through the
  honest ladder (keyless retrieval → an explicit unavailable error);
  the key and the query never appear in any diag/toast.
- THE IDEMPOTENT RE-FILL LAW (v1.4.30) — a chat bubble re-fill clears
  first and preserves each table scroller's scrollX by table index;
  the grid never claims the copy gesture.
- THE MEASURED-IMPLICIT LAW (v1.4.31) — the QR preview's implicit
  buffer→view mapping is MEASURED once per scan session (a CPU stripe
  pattern through the session's own Surface, read back with
  getBitmap, solved per axis, whole-pattern-verified) and undone
  exactly; the device table (RMX2020 = cover-undo) and the fill-undo
  are the fallback chain; the RMX2020 (sensor=90, display=0) pair
  seeds the +270 rotation and the user's rotate button still wins.
- THE EXIT-SWEEP CADENCE LAW (v1.4.31) — CacheGuard.exit runs ONLY on
  true exits: onDestroy (door=destroy), a user request (door=user),
  or the 5-minute delayed onStop runnable (door=delayed, cancelled by
  onResume). Never at bare onStop.
- THE TRIM-STORM POLICY (v1.4.31) — a trim ≥60 sleeps ONLY background
  tabs idle >3 min; never the active/shown tab, never a media tab,
  never the two most recently used; thumbnails drop first.
- THE SINGLE-INJECTION LAW (v1.4.31) — one feature-detect per WebView:
  a successful document-start registration makes every
  evaluateJavascript twin a no-op; an unsupported WebView keeps ONE
  guarded fallback per document. Cosmetic CSS is cached per
  (host, list-generation) with commit as the injection moment and
  finish as the backstop; userscript phases share one executor.
- THE PASSKEY LAZY LAW (v1.4.31) — the ≤3 KB bootstrap rides document
  start (detection + parked ceremonies); the full ~55 KB layer loads
  once per WebView through Bolt.passkeyLoad on the first REAL
  credentials call and adopts the queue; popup children never load it
  (THE BRIDGE-FREE CHILD LAW, unchanged).
- THE WEB-CONTEXT LAW (v1.4.31) — the AI request always carries the
  standing MAX_TURNS history (Web ON or OFF); the retrieval query
  covers the conversation (current prompt + topic words from the
  previous two user turns + the last assistant reply); a bounded
  transcript (4 turns / 2k chars) rides above the SOURCES block; the
  web leg APPENDS, never replaces turns.
- THE BASE-ANGLE LAW (v1.4.32) — the scanner's upright angle is TWO
  additive pieces: the device base (a pure immutable table — RMX2020
  sensor=90 → (270 + display) % 360) and the user offset (the rotate
  button's own key, default 0). No button ever writes the base; the
  conflation that let a tap-cycle wrap delete the device default is
  gone (old qrRotOffset.* keys are never read again).
- THE COMPOUND-ANISOTROPY LAW (v1.4.32) — the calibration capture runs
  under setTransform(identity) and restores the real transform after
  the solve AND on the timeout path; net= reports the COMPOUND linear
  anisotropy (assumed implicit ∘ undo — the recipe's uniform part is
  isometric; 1.000 = square pixels); a measured solve is accepted only
  when the whole-pattern bijection passes AND the compound ratio against
  the chain prior sits in [0.98, 1.02] — a contaminated capture falls
  down the chain (measured → table → fill), never applied.
- THE CHROMA LADDER (v1.4.32) — every QR leg tries HybridBinarizer then
  GlobalHistogramBinarizer; after the full luma ladder fails, a final
  leg decodes the chroma-spread plane (|U−128|+|V−128|, half res — the
  live U/V extraction happens ONLY on that failure leg, the 4 fps
  budget holds); the gallery path rides the same legs at full res.
- THE QUIET PACK (v1.4.32) — the media core early-returns in non-top
  frames (ad iframes never own the notification/wake-lock); the passkey
  bootstrap's retry loop is bounded (≤10 tries, then parked ceremonies
  reject; the asset stays ≤3 KB); CacheGuard's destroy door is gated on
  isFinishing() (a skin/locale recreate never sweeps); the favicon +
  page-text evaluates ride a ~1200 ms idle pass cancelled by the next
  navigation; the trim-driven cache check re-measures at most once per
  5 minutes.
- THE PORTRAIT-ONLY LAW (v1.4.33) — the QR scanner activity is LOCKED
  portrait in the manifest: QR decoding is orientation-independent and
  the landscape preview path was pure liability. The base table keeps
  ONE portrait entry (RMX2020 sensor=90 display=0 → 270); display= in
  every diag is always 0.
- THE ACTIVE-ARRAY PADDING LAW (v1.4.33) — the camera buffer is
  stride-aligned (buf 1920x1088 carries a 1920x1080 ACTIVE image): the
  cover/undo math rides the ACTIVE dims and the transform applies
  postScale(buf/active) after the undo ops; net= is HONEST (a measured
  solve composes the measured implicit against the APPLIED undo — any
  other mode emits agree=unknown, never a fake 1.000).
- THE DOT-CLOSING LEG (v1.4.33) — the QR ladder's final leg closes the
  plane (close3x3 = max then min, 3x3) before the dual-binarizer core:
  ~50%-duty dot modules that mis-bin under BOTH binarizers seal into
  solid blobs; the live failure leg may ride dilate-only at half res
  (the frame budget); a hue-flat chroma plane (max spread < 8) is
  skipped, never decoded.
- THE CHOOSER-IS-NOT-CONSENT LAW (v1.4.33) — the popup overlay child
  exists ONLY for consent-shaped flows (the OAuth URL shape or an IdP
  consent path — popupDestination is PURE); every other classified
  popup (the Google account chooser included) opens a NEW TAB; a stored
  popupNewTab equal to the old default is reset (dated migration), an
  explicit override survives.
- THE STALE-BACKDROP LAW (v1.4.33) — a scroll marks the glass blur
  backdrops STALE: they paint the SOLID theme bar colour until the next
  snapshot lands; no snapshot is taken mid-scroll; after idle the first
  snapshot runs on the ~120 ms cadence. Plus the WebView leg:
  OVER_SCROLL_NEVER + setOffscreenPreRaster(true) (API 26+) — the
  bottom strip never shows unpainted canvas.
- THE DOOR/DEEP MATRIX (v1.4.33) — the delayed cache exit door is the
  cache-subtree sweep ONLY (deep=0, the line says so) and waits 10
  minutes of backgrounding; the DEEP site-data diet rides
  destroy(isFinishing-gated)/user/update alone — merely switching apps
  can never wipe logins-adjacent stores. Trim spares the FOUR most
  recent background tabs and idles the sleep threshold at 10 minutes
  (policy=idle10m-recent4).
- THE REPEATED-INJECTION GUARD (v1.4.33) — every hook fallback that
  actually fires names itself (`hook fallback name=<core|fh|shr>
  armed= feature=`); the once-per-document guards inside each script
  carry the law names (window.__boltCoreArmed / __boltFhArmed /
  __boltShrArmed) so any stray evaluate is a cheap no-op; the
  finish-time core/hook re-evaluation is gone (the cosmetic CSS keeps
  its commit-marker backstop only).

**Environment lessons (merged — every one paid for itself once).**

- THE SANDBOX RECYCLES. The workspace (checkout, toolchain, keystore)
  can vanish between sessions. Hence THE BACKUP LAW: before any risky
  operation, a `git bundle` + `.patch` of the current state goes to the
  persistent `download/` directory. Restore is `git fetch <bundle>` +
  `merge --ff-only`, `scripts/setup_toolchain.sh` rebuilds the grafted
  JDK 21 + Gradle 8.9 + Android SDK 34, and the keystore is re-verified
  against the file SHA-256 + cert fingerprint above BEFORE any use.
- The toolchain is grafted, not system: JDK 21 at `../jdk21`, Gradle
  8.9 at `../gradle-8.9`, the SDK at `sdk/`; `GRADLE_USER_HOME` is the
  workspace-shared cache (a fresh `~/.gradle` re-resolves every
  dependency); the gates that run `javac` or read the build cache need
  `$JAVA_HOME/bin` on PATH and `GRADLE_USER_HOME` exported (a bare run
  fails environmentally, not semantically).
- `settings.gradle` orders the aliyun mirrors above mavenCentral (the
  documented 2026-11 health-flip adaptation: repo.maven.apache.org 429'd
  every HEAD from here).
- Robolectric: the android-all jar is vendored under `robolectric-deps`;
  table geometry probes run detached (no window) — a view's post queue
  never drains there, and the shadow scroll APIs differ (the
  TableScrollTest documents the honest detached leg).
- APK size levers, in the order they were pulled: font subsetting, PNG
  → vector engine logos, the math-font core/split (the optional pack
  downloads on demand, ~289 KB). The snapshot refresh remains the next
  lever. The 30-minute rule for AI sessions: split the work, save, stop,
  let the maintainer say continue — a timed-out session saves nothing.

**The wipe story (one paragraph).** The v1.4.22 release was rebuilt
from the shipped APK: the workspace died mid-session and the round was
reconstructed by decompiling R8 bytecode back to source; it passed every
static gate and crashed on launch on the user's device. That corpse produced the launch law, the backup law (bundles +
patches in `download/` BEFORE risky ops), and the keystore discipline
(re-verify the file hash + cert fingerprint after any restore, before
any use). The v1.4.29 session then proved the recovery path end to
end in a fresh sandbox.

**v1.4.37-beta24 (era row, compressed 2026-12-13)** — THE TUNNEL-BLOCK
ROUND (the fifty-fourth session, 2026-12-12; full mechanics:
test_v1444.py the 116th rung + CHANGELOG [1.4.37-beta24]; versionCode
171, folded into the beta25 release): the loopback proxy
(127.0.0.1 + androidx.webkit ProxyController — an intercepted
response's headers reach the renderer before the first body read, so a
bare no-cors fetch resolves at headers and the probe sites count it
accessible; a refused CONNECT is the honest net::ERR_* a desktop uBlock
gives) with THE HONEST-LAYER SPLIT (host-root-stable blocks defer to
the tunnel, path rules stay with the interceptor's poison), THE
STRONG-DEFAULTS LAW (all seven lists default-on), THE SMART ISLAND
(the typing pair follows the field's own effective ground — no forced
ground ever), THE ODD-COUNT IMAGE LAW (media inside counter-inverted
containers; the picture>img law generalized) + THE PSEUDO-BG LAW + THE
AREA-WEIGHT probe, THE KEYBOARD-BAR LAW (the screen-bottom bar hides
for the IME session, the Appearance row toggles it), the voice MIRROR
LADDER + THE LIGHTNING SPECTRUM (104dp), and the beta23 @match mention
repair (releases-API patch). The beta26 lesson: this round's unknown-option
fallthrough bred the web-killer — the strict-option truth is its heir.

**v1.4.37-beta23 (era row, compressed 2026-12-13)** — THE
HONEST-ENGINE ROUND (the fifty-third session, 2026-12-12; test_v1444
pins; versionCode 170): the score theater retired (the 7s stream
stall held a Chromium worker per blocked request and starved the
whole WebView — a block now fails instantly; the honest poison read
13% on superadblocktest while the JVM engine held 74-92 — the
probe-methodology limit that birthed beta24's tunnel), THE
ESSENTIAL-DEFAULTS trio (easylist+easyprivacy+peterlowe; the
aggressive legs one tap away), z.ai loads again (the JS-layer fetch
tampering its verification read as a bot is retired), the dark-mode
input islands flip white-on-dark, the voice model diet (moonshine-tiny
~32 MB replaces whisper-tiny), the live wave spectrum.

**v1.4.37-beta22 — THE SIZE ROUND + HOST LAW + VOICE LADDER** (era row,
compressed 2026-12-13; mechanics: test_v1442.py). The APK back under
2.5 MB (the six big lists left the APK — first-run download + the
offline floor), the scroll-away-bar trio fixed, the on-device voice
ladder (system offline recognizer first, a compact local model
downloaded only on ask).

**v1.4.37-beta21 — THE NET-GUARD + PROBE-TRUTH + SERIAL-AUDIT ROUND**
(era row, compressed 2026-12-13; mechanics: test_v1441.py). The
net-guard family: the JS-side fetch/XHR wrapper aligning with the
network verdict, the URL-typing extension of the block verdict, the
serial audit of every remaining net path.

**v1.4.37-beta20 — THE AD-BLOCK VERDICT + SNAP-PANEL + DARK-INPUT
ROUND** (era row, compressed 2026-12-13; mechanics: test_v1440.py).
The ad-block verdict surface (the per-site exception net), the snap
panel, the dark-input law.

**v1.4.37-beta19/18 — era rows** (compressed 2026-12-13; mechanics:
test_v1439.py + test_v1438.py). The dev-tools net feed, the shield
center, the site-filters UI; the era's verdict refinements.

**v1.4.37-beta17 — era row** (the forty-seventh session, compressed
2026-12-13). The era's responsiveness family; the beta17 edition's
plans folded into beta18.

**v1.4.37-beta13..16 — THE DECONGESTION/RESPONSIVENESS/MATRIX ERA** (the
105th..108th rungs; versionCodes 160-163, FIELD-FIRST): beta16 the 20%
smaller tile + the Motion tiers; beta15 the SMALLER-TILE QS pass + the
dock bar; beta14 the VISUAL-AUDIT (one tile dimension); beta13 the
DOCK-TILE three-tile dock + the incognito fix.

**v1.4.37-beta12 — THE MATRIX ROUND** (era row, compressed 2026-12-13;
mechanics: test_v1437m.py the 104th rung). The concurrent fix of the
two-tap corpse (the intent-door pre-arm) and the era's UX matrix.

**v1.4.37-beta11 — THE GEMINI ROUND: QUICK SETTINGS + DEEP SETTINGS**
(era row, compressed 2026-12-13; mechanics: test_v1437l.py). The
Gemini-spec round: the quick-settings sheet, the deep-settings hub,
the one-menu dedup.

**v1.4.37-beta10 — era row** (test_v1437k.py the 102nd rung): the merged
ONE-SURFACE settings menu, the HOME-FOOTPRINT badge fix, the
theme-accordance law, the zen action sheet. ENVIRONMENT: the sixth
recycle — the toolchain rebuilt lossless.

**v1.4.37-beta9 — era row** (compressed 2026-12-13; mechanics:
test_v1437j.py; the fifth recycle). The reload/stop family + the era's
UI round; the 100-rung ladder ALL GREEN at its head.

**v1.4.37-beta8 — era row** (compressed 2026-12-13; mechanics:
test_v1437i.py): the bottom-sheet redesign era — the add-to-home
container corpse rode here (its fix landed in beta25). The sheet
family + the v1.4.27-style dark-input laws.

**v1.4.37-beta7 — ELECTRIC ZEN** (era-compressed 2026-12-13; full
mechanics: test_v1437h.py + CHANGELOG). Gemini's full-codebase audit
round: the thumb-zone bottom tab strip, the compact menu grid, the
arc-pulse halo (THE BATTERY LAW — paused screens animate nothing), the
title-only surface + hold-to-explain, the lightning FX (silent, zero
APK bytes), the spring press. VERIFIED: ladder 99/99; suite 57/57; APK
3,556,325 B.

**v1.4.37-beta6 (wip6+wip7) — THE UI-OVERHAUL ERA** (era-compressed
2026-12-13; full mechanics: test_v1437f/g.py + the CHANGELOG's beta6
sections). The Voltage skin (id 5, the new default) re-tuned into THE
ZEN REFACTOR (ZenTokens.kt, the de-duplicated capsule, the ZEN QUICK
SHEET, the seven migrated list screens, the sheet-dismiss law). Era
lessons: THE LIBCURL EXTRAHEADER CORPSE (never set git
http.<url>.extraheader), THE RECYCLED TRANSFORMS CACHE (delete
.gradle-home/caches/8.9/transforms when its metadata.bin dies). VERIFIED
(wip7): ladder 98/98; suite 57/57; APK 3,555,113 B.

**v1.4.37-beta5 — THE RELEASE-PREP ROUND** (era-compressed 2026-12-13;
full mechanics: test_v1437e.py + scripts/v1437e/VERIFICATION.md). Ten
fixes off the beta4 read-back (the youtube row was the SECOND STRIKE —
a new mechanism, never constants): the nested-scroll authority, the
bottom-anchored exclusion + reclaim belt, the cosmetic doc-start
mechanism switch, the full-viewport snap + themed skeleton, the themed
link sheet, the opera-style tiles, the diag hygiene. VERIFIED: ladder
96/96; suite 57/55+2.

**v1.4.37-beta4 — THE FIELD ROUND IV** (era-compressed 2026-12-13;
mechanics: scripts/v1437d/VERIFICATION.md + probe_v1437d.py 29/29 RED
on beta3, GREEN here). Ten fixes off the beta3 read-back; the
two-strikes rule FIRED (new mechanisms, never constants): the
letterbox switch overlay, the scroll-chain veto + per-site PTR
opt-out, the gesture prefs apply live (listener registry, never
recreate), anchor-first, background playback default off + the
per-site whitelist.

**v1.4.37-beta3 — THE FIELD ROUND III** (era-compressed 2026-12-13;
full mechanics: test_v1437c.py + scripts/v1437c/VERIFICATION.md). Ten
fixes off the beta2 read-back: the ONE OWNER of the page-layer
transform, the PTR touch-arm, the system-gesture exclusion law, the
anchor-coordinates door, the page-marker cosmetic guard, the retained
switch-snap store (LRU 20, ~4MB), THE INTENT DOOR, the cold external
prewarm, the diag privacy sweep (Fx.diagHost). VERIFIED: ladder 94/94;
probe 24/24 RED + 24/24 GREEN.

**v1.4.37-beta2 — THE FIELD ROUND II** (era-compressed 2026-12-13;
full mechanics: test_v1437b.py + scripts/v1437b/VERIFICATION.md). Ten
fixes off the wip1 read-back: the gallery orchestrator, the webpool
refill law, the surface law, the gesture upgrades (page slide + peek +
the PTR selection veto), THE CHOOSER LAW (exactly ONE exported VIEW
face), the reliable long-press sheet, the spawned-child back law, the
consumed-once intent law. VERIFIED: ladder 93rd rung; suite 29 -> 55;
18/18 RED on wip1 + 18/18 GREEN.

**v1.4.37 — THE PROVEN-ENGINE ROUND** (era-compressed 2026-12-13; full
mechanics: test_v1437.py + scripts/v1437/). The wip1 read-back's
corpses (the on-disk-host cache-miss loop, the double-cold relaunch,
the lossless QR hand-off, the cold Z-surface spawn) and the engine
laws (the no-fingerprint fetch, the typed-rule law, the honest
steady-state). VERIFIED: ladder 103/103; suite 55/55; APK 3,4xx,xxx B
era; the beta-parallel cadence began.

**v1.4.36 — THE STOCK-CAMERA PREVIEW ROUND** (the twenty-ninth session,
2026-12-01 — era-compressed 2026-12-10; the full
mechanics live in test_v1436.py + scripts/v1436/probe_v1436.py). Four
fixes off the v1.4.35 field reports: THE NET ROTATION LAW (the
preview's upright dims ride netDisplayed(producer, theta) —
producer-independent), THE POSTURE LAW (the gravity-rounded
OrientationEventListener as the display input), THE MEASURED ROTATION
CORRECTION (rotCorrection persisted once per (model, sensor) under
qrMeasRot.*; always-fill undo + the JPEG formula the fallback), the
LIVE LEG PLAN (decodeLiveFrame's memory-first leg kit — 523.9 ->
170.9 ms/frame), the UA write off the click path, THE
EXACT-HOST-FIRST LAW (site prefs resolve + write the exact host;
block3rd + the site-data wipe stay base-scoped on purpose). Era lesson: the measured-rotation era's guesses retired with the v1.4.37 engine.

**v1.4.35 — THE SCANNER-TRUST ROUND** (era-compressed 2026-12-13; the
laws live in the dated gate re-points). Six fixes off the v1.4.34 field
reports: the always-fill law, the greenness plane, the reload-to-X law
(the stall watchdog + the honest error overlays), the desktop viewport
from document start, the per-(WebView, document) injection token.
VERIFIED: ladder 90/90; the 18-probe suite 18/18 RED on v1.4.34, 18/18
GREEN here.

**v1.4.34 — THE SCANNER FIELD-OF-VIEW ROUND** (era-compressed
2026-12-13; the laws live in the dated gate re-points). Six scanner
fixes: the 4:3 STREAM law, the LETTERBOX law (retired from the live
path in v1.4.37), the DUAL-PRIOR camera-pitch law, the
CONVERGENCE RETRY leg, THE SWAP LEG + QUARTER-SCALE, the reader-mode
default. VERIFIED: ladder green; APK 3,187,393 B era.

**v1.4.33 — THE FIELD ROUND** (the twenty-sixth session, 2026-11-27 —
compressed to the era-history law 2026-12-01). The field fixes: the
dot-closing leg family (close3x3/dilate3x3/dilate5x5 + the chroma-spread
plane + the greenness isolation for coloured dot codes), the popup
chooser-is-not-consent law (account switch -> new tab), the bottom-flash
kill (OVER_SCROLL_NEVER + offscreen pre-raster), the trim-storm policy
(v1.4.31's trimSleepDecision: level>=60, never the recent four, idle
> 10 min — the cold-restore corpse class), the backdrop cadence, and the
cache doors. Era lesson: the dot-code decode class is the chroma class —
luma binarizers cannot see it.

**v1.4.32 — THE ORIENTATION ROUND** (the twenty-fifth session,
2026-11-26 — compressed to the era-history law 2026-12-01). The base-
angle table + the persisted qrUserOffset.* stack (THE CORPSE of this
era: guesses on guesses — the wrong cover prior rode the field device
and the preview painted a 252x540 strip) landed here and died in
v1.4.35's always-pure angle law; the quiet/perf pack (the projector
exit-sweep cadence, the boOffer churn gate) and the chroma ladder
machinery also landed. Era lesson: persisted per-device corrections
only exist to be deleted.

**v1.4.31 — THE PERFORMANCE-AND-QUIET ROUND** (the twenty-fourth
session, 2026-11-25 — compressed to the era-history law 2026-12-01).
The single-injection law (the core/fh/shr hooks ride document-start
once per WebView; the perf nav diag line carries commit/finish/inj/
bytes), the trim-storm table, the glass diet, the cacheguard cadence,
the web-context law. Era lesson: the injection budget is measured, not
assumed — the perf nav line is the evidence channel.

**v1.4.30 — THE FIELD ROUND** (era-compressed 2026-12-13; mechanics:
test_v1419.py). The round's field corpses (the masonry read-back, the
per-site dark exceptions manager, the reader defaults) and the era's
honesty laws. VERIFIED: ladder green at its head.

**v1.4.36 post-release (re-compressed 2026-12-14):** APK 3,196,494 B; the 91-rung ladder + 29-test suite + the cert-verified build re-ran in this environment after a recycle; dual-published (464296160/464296257), sha256 2973b6f3…4ade; /latest served 150/1.4.36 on both. Full narrative: CHANGELOG [1.4.36] + test_v1436.py.

**v1.4.35 post-release (compressed):** APK 3,192,162 B; the 90-rung
ladder + the 22-test suite + the cert-verified signed build;
dual-published (SOURCE 464171579, RELEASES 464171670); both /latest
served 149/1.4.35. The narrative lives in CHANGELOG [1.4.35] +
test_v1435.py.

**Open field read-backs (the acceptance list; the v1.4.30–34 era rows compressed 2026-12-09 under the 60 KB law; the diag lines live in the dated gates):** the QR/app-era rows — the 4:3 stream + letterbox preview, the dual-prior measured solve, the convergence retry, the swap nomination, the quarter-leg dense-dot codes, the portrait-lock (display=0, zero-tap upright), the chooser opens a NEW TAB, no black/white scroll strip, the door-matrix, `perf nav inj=`, the passkey ceremony — ride their gates; the beta24+ acceptance lists own the live rows.
**v1.4.37-beta25 (era row, re-compressed 2026-12-14 under the 60 KB law; full mechanics: test_v1445.py + CHANGELOG [1.4.37-beta25])** — the orphaned-wrap repair (the wip branch orphaned mid-round), the README split round, the add-to-home corpse, the beta25 field gates. versionCode 172.

**v1.4.37-beta26 (era row, compressed 2026-12-13 under the 60 KB
law; full mechanics: test_v1446.py the 118th rung + CHANGELOG
[1.4.37-beta26])** — THE WEB-KILLER ROUND. P1: the strict-option
truth + the bare-star guard (uBO privacy line 1964's
*$strict3p,ipaddress=0.0.0.0 degraded, under the unknown-option
fallthrough, into a catch-all .* regex that refused EVERY CONNECT
once the engine parsed — the method that caught it lives forever:
drive the REAL compiled engine over the LIVE downloaded lists on the
JVM and ask the tunnel's own refuseFor; unknown options now SKIP the
rule, and a bare-star unscoped BLOCK dies at parse — no list line can
ever block the whole web). The negative-space gates were made
forever-law: the everyday web never dies at the tunnel over the
all-thirteen set (TestFilterSeed.seedCatalog + the refreshed
fixtures). P2: the counter-truth parity (a media leaf under TWO
counter-inverted containers gets the __boltMC counter-restore class
— a photo's pixels ALWAYS keep their true colors, whatever the
chain; the parity probe pins 14/14) + the SPA route re-decide (a
same-document url change re-decides through the bolt-aware
darkSpaProbeJs). P3: the stable IME signal (the resize itself is the
keyboard signal — the high-water mark). P4: the voice engine chooser
(auto/bolt/google/phone + the picker) + the resume law (2 MB RANGE
chunks, the manual redirect walk). P5: the README pointer.
versionCode 173.

**THE PUBLISHED STATE (the beta26 addendum, era-compressed):** LIVE on BOTH repos (ids 480223229+480223252, prerelease=true; APK 2,522,412 B md5-matched; /latest kept 150/1.4.36; badge 173/1.4.37-beta26).

**v1.4.37-beta27 (era row, compressed 2026-12-13 under the 60 KB
law; full mechanics: test_v1447.py the 119th rung + CHANGELOG
[1.4.37-beta27])** — THE POPUP-AD ROUND. P1: THE POPUP-AD GATE (the
Daily-Star popups — uBO's $popup family never parsed; a dedicated
popup bucket consulted only by popupBlocked(), opener-scoped; the
BrowserActivity gate kills an ad popup silently before any
classification; the Robolectric gate carries the getgx.net separation
witness). P2: the honest options (strict1p/3p map to 1p/3p,
$important precedence, $all, the negated ~type family; 420 rules
live; the live-list bars: all-thirteen 95/95, seven-default 92/92,
clean hosts 0, popup networks 8/10 at the gate). P3: the dark
master-switch (resetWebDarkOverride rides every mode-flip site —
webDark() follows the skin again). P4: the live sweep (sweepWebPrefs
All — dark/font changes apply to every live tab without a refresh).
P5: the pixel-truth logo law (a 24x24 canvas saturation sample +
the marker fallback; mono is the ride's only ticket; the parity
probe 20/20). P6: the voice 416-completion law (the encoder was
COMPLETE on disk while the ladder burned 24 attempts at 416s; the
COMPLETE sentinel + the one-byte total probe + the moving bar).
versionCode 174.

**Plans / candidates for future versions (the beta27 edition, 2026-12-13 — COMPRESSED 2026-12-13 under the 60 KB law; every carried item lives on in the beta28/beta29 editions below):** the launch law, the beta27 field re-test (the popups/score/switch/logo/voice acceptance list), the score long tail, the dark long tail, the voice legs, the QoL candidates, the uBO follow-ups, the audit low items.

**v1.4.37-beta28 (era row, compressed 2026-12-13 under the 60 KB
law; full mechanics: test_v1448.py the 120th rung + CHANGELOG
[1.4.37-beta28])** — THE WARM-LAW ROUND: the process-start warm
(BoltApp.onCreate) + THE SIDE-BUILD reload (the live containers keep
serving the previous complete build while a fresh Build parses — the
allow-window retired, the crash floor scoped to the empty first load)
+ the fast line walk + the 72h list auto-update + the ready diag
line; THE USERSCRIPT DOCUMENT-START REGISTRATION (the @grant-none
start scripts ride the cosmetic payload's addDocumentStartJavaScript
— the shorts hider beats the page's own scripts, no reloads needed);
THE EXACT-HOST DARK LAW (the round's golden corpse: the site sheet
WROTE the exact host while the dark pass resolved by BASE domain —
the portals that would not darken and the Google page that would not
go light are one corpse) + the live site-dark toggle + the
off-clear law; THE EXACT-COUNTER CSS (every counter carries the EXACT
inverse F^-1 = contrast(0.9524) hue-rotate(-180deg) invert(1) — the
composition is identity, the avatar keeps its true pixels); THE
SCHEME ASK (a doc-start matchMedia patch answers the site's own
dark-mode questions before inversion); THE VOICE ROUND (the polite
backoff ladder + the per-leg code/mirror diag + the ask-first choice
row + the Song search leg); THE AUTOFILL VERIFY (the s0 native-setter
+ the read-back retry + the always-fresh focus + the press/gate
evidence); the undo-toast one-line thickness law; the snap evidence
lines; the 120-rung gate. versionCode 175.

**THE PUBLISHED STATE (the beta28 addendum, era-compressed):** LIVE on BOTH repos (ids 480297035+480297104, prerelease=true; APK 2,529,075 B md5-matched; /latest kept 150/1.4.36; badge 174/1.4.37-beta28; the five dated re-points).

**v1.4.37-beta29 (era row, compressed 2026-12-13)** — THE
WRITE-PATH + TEXT-TRUTH ROUND (the fifty-sixth session, 2026-12-13;
mechanics: test_v1449.py the 121st rung + CHANGELOG
[1.4.37-beta29]; versionCode 176): the voice write corpse (the .part
dot-prefix landed the onnx bodies in a HIDDEN .onnx/ dir while the
rename targeted a dir that never existed — a fully downloaded body
died at the last move; the same-directory part law + the final-parent
belt + the dot-name sweep), the tidy voice card (the song chip
inside the wave row, the two-pill action row), the dark text-truth
laws (the url-shape selector; the svg-text ride; the canvas pixel
truth; the clip-text ride; census svt/cvx/clip), the document-start
dark seed, the autofill auto-fill-up, the relay law (64 KB tunnel
buffers + the refuse-before-drain). The download fix finally let the
decode RUN — and woke the dormant Host-thread corpse (P5).

**The beta30 round (2026-12-13) — THE DEAD-HAND session (era row,
compressed 2026-12-14 under the 60 KB law; full mechanics: CHANGELOG
[1.4.37-beta30])** — the async-continuation kill (observer + chunk
loop die with __boltDKrun), the first logo ride (320 px), the border
truth, the active-tab error law, the voice host-thread law + the live
caption, the htm door, the dailystar ad family, the Google-password
door (the Credential-Manager ask), the see-it law, the flush-hop law,
the first rectangle kill. versionCode 177.

**Plans / candidates for future versions (the beta30 edition, 2026-12-13 —
SUPERSEDED 2026-12-14 by the beta31 edition below; every carried item
lives on there):** the launch law, the beta30 field re-test acceptance
list, the dark/autofill/voice/score long tails, the uBO follow-ups,
the QoL candidates.

**v1.4.37-beta30 (era row, compressed 2026-12-14 under the 60 KB law;
full mechanics: test_v1450.py the 122nd rung + CHANGELOG
[1.4.37-beta30])** — THE DEAD-HAND ROUND: the async-continuation kill
(observer + chunk loop die with __boltDKrun), the first logo ride
(320 px), the border truth, the active-tab error law, the voice
host-thread law + the live caption, the htm door, the dailystar ad
family, the Google-password door, the see-it law, the flush-hop law,
the first rectangle kill. versionCode 177.

**The beta31 round (2026-12-14) — THE EVIDENCE session (the field's
report + the mht/pdf handoff; verbatim quote: CHANGELOG
[1.4.37-beta31]).**

THE EVIDENCE METHOD (this round's own lesson, worth naming forever):
the field's PDF (what the user TRULY SEES) and the field's MHT (the
DOM at save time) are DIFFERENT witnesses of the same bug — the PDF
showed the OFF-state page inverted under a light header (pixel-identical
to the ON state below the header) while the MHT DOM was CLEAN (no
sheets, no classes, no pins). A renderer state that leaves no DOM
evidence is the residue class: the delayed legs. Forensics beats
hypothesis: the OFF/ON PDF diff by image bands, the MHT cid:css parts
(the injected CSSOM DOES serialize there — check them, not just the
HTML part), the headless re-render of the saved DOMs, the live capture
of the tester's own probe URLs from its own src JS.

P1..P8 (era-compressed 2026-12-14 under the 60 KB law; the full
mechanics live in CHANGELOG [1.4.37-beta31]): P1 the logo ride v2
(384/512-svg budget, remote srcs sample, transparency+mono verdict);
P2 the manual dark fixes (the +/x directive editor, the bolt-darkfix
sheet); P3 the off-residue kill (fire-time live-state re-reads + the
350 ms post-clear verify); P4 the voice quality tier (moonshine-base,
VOICE_RECOGNITION source, the 1 s caption beat); P5 the adlock round
(THE GENERIC-COSMETIC CORPSE — every empty-domain ##selector dropped
at parse since the public birth, 13,630 EasyList rules never ran; the
generic sheet with the 96 KB parse-order budget; the AAK stealth leg
default-on; the AdblockTesterGateTest rung); P6 the shortcut corpse
(the speeddialGen law); P7 the bar-dust particle law (the wipe rides
particles only); P8 the diag expansion (the dark audit / filters
state / voice decode / sd add lines).

**Plans / candidates for future versions (the beta31 edition,
2026-12-14 — era-compressed 2026-12-14 under the 60 KB law; every
carried item lives on in the beta32 edition below):** the launch
law; the beta31 field re-test acceptance list (the logo / the
fixes / the off-state / the voice / the score / the stealth / the
shortcut / the scroll); the score, dark, autofill, voice long
tails; the uBO follow-ups; the QoL candidates.

**THE PUBLISHED STATE (the beta29 addendum, era-compressed):** pre-release LIVE on BOTH repos (ids 480443395+480443440, prerelease=true; APK 2,551,904 B md5-matched on the anonymous re-downloads; /latest kept 150/1.4.36; badge 176/1.4.37-beta29).

**THE PUBLISHED STATE (the beta30 addendum, era-compressed):** pre-release LIVE on BOTH repos (ids 480553730+480553863, prerelease=true; APK 2,554,760 B md5-matched on BOTH; /latest kept 150/1.4.36; badge 177/1.4.37-beta30; wip/v1437 pushed f6a1bd5..bb9c80b; the beta-suffix release-guard crash fixed in-session).

**THE PUBLISHED STATE (the beta31 addendum):** the pre-release is LIVE on
BOTH repos (SOURCE id 480774366 + RELEASES id 480774416, both
prerelease=true; APK 2,573,028 B, md5 72f5ca2d…49c byte-identical on
the download-backs AND the anonymous live downloads on BOTH; /latest
keeps 150/1.4.36 on BOTH; badge 178 / 1.4.37-beta31, cert-verified
bcd57eb4…8ae4). The known-good numbers: the FULL 122-command ladder
ALL GREEN (the 123rd rung test_v1451.py + the dated re-points of the
seven drifted gates — the reloadgate homeGen disjunct, the adblock
generic addAll, the v1439 bar-dust base retirement, the v1442/1443
model pins, the v1444 seven-list fetch, the v1449 preseed call, the
v1450 voice beats), the Robolectric suite 80/80 (77 prior + the new
AdblockTesterGateTest 3 — every one of the tester's own probes blocks
over the seeded set), the repin sweep's own corpse caught in-session
(the generated NOTE replacement missed — the sweep skipped 18 slide
lines whose guard matched the stale beta30 note; fixed and re-run). The
field read-backs stay open and claimed nowhere.

**The beta32 round (2026-12-14) — THE RESIDUE ROUND (era-compressed
2026-12-14 under the 60 KB law; the full mechanics live in CHANGELOG
[1.4.37-beta32]; the field's verbatim report is quoted in the beta33
round above):** P1 THE MODEL-NAME LAW (the golden corpse — voice.html
hardcoded moonshine-tiny while the engine downloaded moonshine-base,
every model fetch 404'd, nothing ever decoded; the %%BOLTVOICEMODEL%%
token is the one source of truth + the voice fail diag twin); P2 THE
STALE-SCRIPT KILL (addDocumentStartJavaScript ADDS — the ON-era script
kept re-darkening after an OFF toggle; the previous registration is
REMOVED on payload change via ScriptHandler.remove()); P3 THE SWEEP'S
OWN VERIFY (the global toggle gains the per-site 350 ms post-clear
verify); P5 THE STROKE-TRUTH LAW (the tds hamburger's ink lives on the
CHILD paths' strokes — monoOf/darkSvgEl/the hairline bump read them;
NOTE the beta33 round: that law was DEAD CODE for lowercase svgs — the
case-truth corpse); P6 THE ELEMENT DARK PICKER (hold a non-text
element → Invert/Keep/Hide, live-applied); P7 THE ENGINE'S OWN
SITE-FIX SET (BOLT_SITE_FIXES parses at every load — a downloaded list
can never shadow the dailystar family); P8 THE 24 H LIST WINDOW + THE
TESTER-PROBE TRUTH (fresher lists + the engine-side score read-back);
P9 THE DEFERRED-INSET LAW (the scroll-driven hide defers the WebView
resize to scroll-idle — the white rectangle's true home); P10 THE
ORIGIN FALLBACK (the google-pw door retries without the origin).

VERIFIED (era-compressed): the FULL 123-command ladder ALL GREEN (the
124th rung test_v1452.py), the Robolectric suite 80/80, versionCode 179
/ 1.4.37-beta32, APK 2,575,144 B, cert bcd57eb4…8ae4.

**The beta33 round (2026-12-14) — THE CASE-TRUTH ROUND (the field's
verbatim report is quoted at the CHANGELOG [1.4.37-beta33] head; the
full per-problem mechanics live there — this log carries the laws and
the lessons).**

P1 — THE CASE-TRUTH LAW (the round's GOLDEN CORPSE — the tds
hamburger, pinned against the LIVE thedailystar.net DOM in a headless
browser this session): el.tagName for an SVG-namespace element in an
HTML document is THE CASE IT WAS WRITTEN IN — lowercase on every
real-world page — while every comparison in the dark engine read
==='SVG' (UPPERCASE). THE ENTIRE svg law family since beta27 (monoOf's
SVG branch, the svgTextDark ride, the beta32 child-stroke truth, the
child-hairline bump, the walk census, the rescue, the deferred
re-eval) was DEAD CODE for lowercase svgs — every svg classed CONTENT,
kept the media counter at face value, the hamburger's #040D33 strokes
invisible on the inverted dark page (the live harness read classes:
open-state, the counter filter, census mono=0). THE LAW: every tag
comparison reads (el.tagName||'').toUpperCase(); the live verification
read the hamburger svg classed __boltIC, filter none, census mono=11.
THE LESSON (named forever): a node-harness probe that builds its DOM
with uppercase tags can NEVER see a case corpse — dark-mode corpses
get hunted against the LIVE page from now on.

P2..P10 (compressed; full mechanics in CHANGELOG [1.4.37-beta33]):
P2 THE OWN-COUNTER SIGNATURE (the walk's filter guard mistook Bolt's
own tag counter for a site filter and bailed before the IC ride — the
counter's exact string is the CFLIP constant, the guard exempts it);
P3 THE LIGHT-MODE RESIDUE's two new homes (the scheme stub now saves +
restores the REAL matchMedia on toggle-off; the per-site toggle AND
the global sweep re-arm the doc-start registration ON THE SPOT — the
stale ON-era script dies at the toggle, not at the next load door);
P4 THE NOISE-GATE LAW (the voice wave draws RMS-above an adaptive
floor — silence reads flat; a silence-only capture answers null with
no decode burn; the live-caption beat fires only around speech; the
decode trims to the speech region + 240 ms pads); P5 THE AD-WAIT KILL
(the send-anywhere TransferAd countdown rides a 1 s setInterval whose
tick arrow carries autoCloseTime — killing it by name reproduces
uBlock's exact state: no timer, no skip row, transfer proceeds; the
##.TransferAd hide + the mirror host ride BOLT_SITE_FIXES); P6 THE
FULL-HOST EVIDENCE (the tunnel refuse line names the FULL host — the
refused d5nxst8fruw4z.cloudfront.net turned out to be the page's AD,
correctly blocked; the few-KB transfer death stays OPEN with the new
line riding the next report); P7 THE PARALLEL LIST LADDER (the list
jobs parse on <= 3 scratch-ENGINE lanes — instance-confined parse
methods make a scratch engine a private fragment with zero signature
changes; the sequential merge folds the fragments in the exact list
order so the parse-order law survives; the automaton keywords ride
the acKeywords channel through the load() drain; MEASURED 1.6 s /
358,695 rules with all 16 tester probe URLs blocking); P8 THE
SHOW-SIDE DEFER (the deferral owns BOTH directions — the scroll-up
show keeps the bars' arrival immediate and defers the WebView shrink
to scroll-idle); P9 THE GATE'S OWN LAUNCH GUARD (a thrown
confirm-credential launch fails OPEN with its own diag leg — the
field's log ended at gate=prompt with nothing after, the classic
swallowed-launch corpse; a cancel is named; the Google chip shows on
API 26+ and forces the SYSTEM autofill below 34); P10 THE PAGE-SIDE
SCORE READ-BACK (the tester page's OWN score + failed rows land in
the diag ~6 s in — the next "score reads N" report names the exact
lost points).

THE RECYCLE LESSONS (this session's own): (a) the self-clone trap
AGAIN — the sandbox recycled with the repo ABSENT and the working
clone landed at bolt-light-browser while EVERY script (release.sh,
reload/sitewipe/fs/notifsync gates) hardcodes the canonical
/home/z/my-project/bolt-browser path — the gates read the STALE
setup-toolchain self-clone (main-era code) and failed mysteriously
until the working tree MOVED to the canonical path; THE LAW: after
any restore, the work tree lives at the canonical path BEFORE any
gate run; (b) the android.jar corpse twice — platforms/android-34
loses android.jar on recycle and sdkmanager REFUSES to re-install it
while package.xml survives (rm the platform dir first, then install);
(c) the robolectric android-all i6 jar pre-seeded by hand AGAIN (curl
the aliyun mirror into robolectric-deps/org/robolectric/…); (d) the
live-DOM harness (agent-browser + the extracted darkSmartJs) is the
new evidence standard for dark-mode corpses — the node-harness
probes can never see case corpses.

VERIFIED: the FULL 124-command ladder ALL GREEN (the 125th rung
test_v1453.py + the dated re-points of v1390's versionCode band and
v1451's three drifted pins), the Robolectric suite 80/80,
versionCode 180 / 1.4.37-beta33, APK 2,586,064 B, cert
bcd57eb4…8ae4 (the pinned key).

**THE PUBLISHED STATE (the beta33 addendum — filled at publish):** the
pre-release goes LIVE on BOTH repos at the pipeline's end (this line
names the ids, the byte counts, the md5s and the badge when the
dual-publish lands).

**THE PUBLISHED STATE (the beta32 addendum):** the pre-release is LIVE on
BOTH repos (SOURCE id 480859490 + RELEASES id 480859537, both
prerelease=true; APK 2,575,144 B, md5 09f61cda…25c byte-identical on the
download-backs AND the anonymous live downloads on BOTH; /latest keeps
150/1.4.36 on BOTH; badge 179 / 1.4.37-beta32, cert-verified
bcd57eb4…8ae4; wip/v1437 pushed afb0c0b..8c0c071, tag v1.4.37-beta32 at
the head). The known-good numbers: the FULL 123-command ladder ALL GREEN
(the 124th rung test_v1452.py + the v1381 ghost-kill dated re-point for
the deferred-inset branch), the Robolectric suite 80/80, the 60 KB law
held (58,722 B after the beta30/31 era-row compression — the pinned-phrase
lesson: era compressions must re-check the gates' pinned phrases BEFORE
delivery, not after). The field read-backs stay open and claimed nowhere.

**Plans / candidates for future versions (the beta33 edition,
2026-12-14):**
- THE LAUNCH LAW stays forever.
- THE BETA33 FIELD RE-TEST (the acceptance list): THE HAMBURGER (the 3-bar
  menu reads clearly in dark — the case-truth law is the first svg fix
  that ever ran on a real page; the census line should read mono>0),
  THE LIGHT MODE (dark off goes fully light — the scheme stub now
  restores + the toggle re-arms the doc-start on the spot), THE VOICE
  (silence reads flat, speech decodes to text and searches; a no-speech
  capture says so honestly), THE AD-WAIT (send-anywhere: the countdown
  never starts, no skip needed), THE TRANSFER (the send-anywhere relay —
  the new tunnel refuse line names the FULL refused host in the next
  report), THE PW DOOR (the chip shows on the Android 10 device; the
  launch-fail/cancel legs name themselves; the autofill leg answers),
  THE SCROLL (no flashes in EITHER direction — inset defer applied
  show=1 rides the diag), THE SCORE (the tester page score line names
  the exact lost points).
- THE SEND-ANYWHERE TRANSFER (the open corpse): the refused cloudfront
  host was the page's AD (correct); the few-KB death is UNRESOLVED — the
  next report with the full-host refuse line + the WebRTC question (the
  P2P data channel through the tunnel proxy on WebView) is the evidence
  the next round starts from.
- THE SCORE LONG TAIL (carried): the page-side read-back names the lost
  points; a GA leg the tester itself may not be able to fail (GA is
  half-dead in 2026) is a page-side ceiling, not an engine gap — name
  it honestly when it appears.
- THE DARK LONG TAIL (carried): prefers-color-scheme CSS-level lever;
  the dark-cache TTL; the input-island parity under a light real scheme.
- THE AUTOFILL LONG TAIL (carried): the Jetpack androidx.credentials
  door (the real Google-password path below API 34 — a size-cost
  decision for a future round; the system-autofill leg is the honest
  interim).
- THE VOICE LONG TAIL (carried): streaming partials; the base model's
  field read-back now that the noise gate feeds it words.
- THE uBO FOLLOW-UPS (carried): trusted scriptlets, json-prune, the
  SWITCHES pane, $csp.
- THE PERF LONG TAIL (carried): the sheet-snap particle diet (the
  ~6MB raster + 1440-cap particles of a sheet close); the 91-tab
  trimMemory pressure; the second list mirror.
- THE BREAKTHROUGH QoL CANDIDATES (carried): the command palette,
  split view, ask-this-page, session rewind, the follow reader,
  prefetch-on-intent.
- (carried) THE AUDIT'S REMAINING LOW ITEMS: DownloadEngine's
  per-attempt cleanup on thrown paths; the 2s warm-latch.
