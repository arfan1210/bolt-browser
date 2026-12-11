# Bolt Browser

A fast, private, Android-first WebView browser. No trackers, no bloat — the
whole app is a **~3.3 MB APK**.

- **Package:** `com.bolt.browser`
- **Requires:** Android 7.0+ (API 24)
- **Engine:** the system WebView (the app itself contains no Chromium fork —
  that is the point: light, and it inherits the WebView you already trust)

## Highlights

- **Tabs that behave** — tab groups (folders) with drag-to-arrange,
  workspaces, sleep-other-tabs, per-tab swipe actions; a speed-dial
  home screen with folders, drag to rearrange, per-item edit menus
- **Built-in content blocking** — EasyList + EasyPrivacy filter lists
  (see [THIRDPARTY.md](THIRDPARTY.md)), per-site allowlist
- **Userscripts** — a Tampermonkey-compatible engine (`GM_*` API, `@run-at`,
  `@match`, …) with a script manager
- **Passkeys in WebView** — a WebAuthn compatibility layer so passkeys
  work on sites that expect Chrome
- **Built-in authenticator** — TOTP 2FA with QR import/export (Google
  Authenticator transfer format); **password vault** — encrypted,
  per-site, with a save/fill chip
- **Media** — background audio playback with keep-alive,
  picture-in-picture, silence-skipper
- **Translate** — page translation plus on-device screen OCR translation
  (tesseract.js core downloaded on demand — nothing bundled)
- **Five themes × light & dark** — Classic, Aura (glass), Mono, Origins,
  Pulse; per-theme accents, corner radii and icon weights
- **Small extras** — QR share/scan, page outline, read-aloud, night
  screen, site zoom, desktop-site per host, Bolt Dash (an easter egg
  game — tap the version row in About seven times)

No accounts, no telemetry, no analytics, no push services. The app
never talks to any server except the sites you visit, the filter-list
update source, and the GitHub releases page when you tap "check for
updates".

## Install

Grab the latest signed APK from the
[releases page](https://github.com/arfan1210/bolt-browser-releases/releases)
and install it (enable "install unknown apps" for your file manager when
Android asks). Updates install in place — every release is signed with
the same key; only install APKs from that releases page. Since v1.4.10
every release is published on BOTH repos' releases pages (this one and
[bolt-browser](https://github.com/arfan1210/bolt-browser/releases)) but
the releases repo above stays the canonical download endpoint (what the
in-app update checker reads).

## Build from source

Requirements: JDK 17+ (21 tested), Android SDK 34, Gradle 8.9.

```
gradle assembleDebug
```

That is all — a debug build needs **no signing setup of any kind** (it uses
the standard Android debug key; a fresh clone builds with zero secret files
present). Output: `app/build/outputs/apk/debug/app-debug.apk`.

For a **release** build you need your own keystore; credentials are read
from a gitignored `local.properties` (template in `app/build.gradle`) or
`BOLT_STORE_FILE` / `BOLT_STORE_PASSWORD` / `BOLT_KEY_ALIAS` /
`BOLT_KEY_PASSWORD` environment variables. Without them `assembleRelease`
produces an unsigned APK on purpose. The project's official releases are
built and signed by the maintainer; the signing key is never in this repo.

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

**v1.4.37-beta20 — THE AD-BLOCK VERDICT + SNAP-PANEL + EDITABLE-DEVTOOLS +
DARK-INPUT + SMART-GROUPS/SITE-BOOST ROUNDS** (the fiftieth session,
2026-12-11; full mechanics: test_v1440.py the 112th rung + CHANGELOG
[1.4.37-beta20]; versionCode 167, the FIELD-FIRST pre-release on BOTH
repos, /latest keeps 150/1.4.36). P1 — THE AD-BLOCK VERDICT (the field
report: "the adblock test is still terrible, with all the filters on,
it only blocks 12%. Also peter lowe's don't turn on with others being
on. Harden the adblocking further … I want around 90+% block rate …
without the dns helping"). THE DIAGNOSIS (the lesson: measure the REAL
engine, never the assumption — a JVM harness ran the engine against the
test site's own 482-host probe script): bundled EasyList+EasyPrivacy
alone block 480/482 — the ENGINE was never the problem. THREE runtime
corpses: (1) THE ADGUARD-MOBILE BLINDER — the live 11_optimized list's
line 1585 `@@*$app=com.cinemark.mobile` is an AdGuard APP-scoped allow
rule; the parser ignored the unknown $app= option and kept `@@*` as an
allow-everything catch-all — that list ON = the engine blocking 0/482
(the silently-dead adblock; 12% was the cosmetic floor). THE
SCOPE-TRUTH LAW ($app=/$network/$dnstype/$dnsrewrite/$stealth/
$replace=/$csp/$permissions=/$extension=/$badfilter all SKIP the rule)
+ THE ALLOW-ALL BLANKET GUARD (an unscoped bare-star @@ dies). (2) THE
PETER LOWE GUARD — the live list is 70,939 B; the 100,000 B "error
page" guard rejected it on EVERY enable and the switch silently
flipped back off ("peter lowe's don't turn on"): guard 40,000 + the
honest failure toast + the catalog grows AdGuard Base (2_optimized)
and AdGuard Mobile Tracking (16_optimized). (3) THE CRASH-PROOF RELOAD
— load() cleared the live buckets before parsing; a mid-reload crash
left an EMPTY engine with a stale ready (dead forever): ready flips
false at the top, a Throwable re-parses the bundled floor. MEASURED:
all lists on = 478/482 (99%). P1b — THE DEAD-HOST LAW (the "90%
without the DNS" ask): beta19's throwing stream was honest but the
no-cors fetch probes still resolved; a block now answers gzip-poisoned
(Chromium's decoder fails the load) and the probe-shaped OTHER/XHR
requests STALL 7 s then throw — the probe's own AbortController fires
first, the row reads blocked, the DNS-blocker signal without the DNS;
THE STALL BUDGET caps 8 concurrent stalls (a beacon storm fails the
rest fast — never every Chromium worker). P2 — THE SNAP-PANEL ROUND
("disintegrates the entire screen many times instead of the specific
elements/menu. Make the disintegrated particles smaller"): THE FINER
DUST (the caps double 1440/560, the grain rides 0.30-0.55 of its
cell), THE PANEL-ONLY LAW (the anchor walks to the deepest visible
panel; veils/dims never raster), THE MEASURED-GEOMETRY LAW
(MATCH_PARENT params never propagate), the 650 ms bar-dust cooldown +
one-dust-per-parent. P3 — THE EDITABLE DEVTOOLS ("I want the
editable/executable inspect elements, it is only viewable now, also
darkmode clashes"): the $0 live handle (the pick stamps
data-bolt-pick, exposes window.$0 — Chrome's convention), the element
editor (live CSS, outerHTML replace, hide/unhide/remove, block forever,
run JS on $0), the DARK ACCORD (the DevTools surface paints on
ZenTokens.canvas — the beta19 light window was the clash). P4 — THE
DARK-INPUT ROUND ("sometimes it does not activate/apply properly,
makes black text on black background while typing in prompt boxes"):
THE INPUT ISLAND LAW (the typing layers — caret, IME spans, autofill
— read COMPUTED colors and can paint unfiltered on the inverted
field; every text field counter-inverts to a KNOWN white-ground/
dark-text pair, late SPA fields included) + THE CACHE HEAL (a
native-dark verdict that reads light at the 2.5 s re-probe was wrong:
invert + fix the entry). P6 — THE QoL ROUND ("from qol, smart tab
groups and site boost seems nice"): SMART TAB GROUPS (the tabs menu
row: site families >=2, then title keywords >=3 stopword-filtered,
previewed before anything moves, filed tabs untouched) + SITE BOOST
(the site sheet's no-code per-site CSS/JS editor: the CSS joins the
cosmetic payload + its cache key, the JS rides the same one-
registration document-start law, Apply-CSS-now paints live).
ENVIRONMENT: THE PATH LAW — release.sh (REPO_DIR) and several gates
read the checkout at $BASE/bolt-browser; the WORK CHECKOUT must live
there (a session that clones elsewhere, or lets setup_toolchain's
self-clone put MAIN there, finds the gates reading the wrong tree —
the wip5 trap sharpened). The publisher: beta20's dual-publish edition.

**v1.4.37-beta19 — THE SNAP-TRANSITION + BLANK-PAGE + FAILED-REQUEST +
SHIELD-CENTER + PICKER + DEVTOOLS ROUNDS** (the forty-ninth session,
2026-12-11, compressed to era form the same day under the 60 KB law;
full mechanics: test_v1439.py the 111th rung + CHANGELOG [1.4.37-beta19];
versionCode 166, FIELD-FIRST pre-release on BOTH repos, /latest keeps
150/1.4.36): the transition family (one pref `uiTransition`: Slide the
default / Fade / SNAP DISINTEGRATE the testing tier — rasterize once,
dust the rest, <=700 ms, wired into every close door + the bars' scroll
hide), the pre-raster retire (setOffscreenPreRaster FALSE — the
blank-until-scroll corpse), the failed-request law (a block answers a
throwing stream — the uBO/Brave net error — on all three network
surfaces) + the catalog's four uBO/AdGuard-Mobile lists, the shield
center (the QS shield tile opens the sheet), the uBO-style element
picker (drag highlights, tap locks, Block/Wider/Preview/Cancel), the
DevTools (DevLog's bounded rings + the four tabs: Console + eval,
network verdicts, elements picks, page facts; MAIN process only).

**v1.4.37-beta18 — THE 4×3 + FONTS + TAB-SAFETY + EASIER-CLOSE + uBO
ROUNDS** (era form, 2026-12-11; full mechanics: test_v1438.py the 110th
rung + CHANGELOG [1.4.37-beta18]; versionCode 165, FIELD-FIRST
pre-release on BOTH repos, /latest keeps 150/1.4.36): the 4×3 matrix
(the weighted-width ~72dp squares; eleven defaults + the pinned
Customize), the settings-font family (+0.5sp + the separate browser/site
pickers), the tab-safety round (close-others confirms + the
group-residue sweep), the easier-close law (10%-or-1200px/s), and the
uBO round (the ##+js() scriptlet families, the $redirect= neutered
resources + the verdict API, the ##^ skip, the download-only catalog,
the per-page block log).

**v1.4.37-beta17 — THE SQUARE-ER + ONE-RHYTHM + SECURITY + LAG-DIET +
VISUAL-AUDIT ROUND** (the forty-seventh session compressed to era form,
2026-12-11; full mechanics: test_v1437r the 109th rung + CHANGELOG
[1.4.37-beta17]; versionCode 164, FIELD-FIRST pre-release on BOTH
repos; the plans carried the beta17 edition): the square-er tiles + the one-rhythm lists (38/16), the
restore-clock dock glyph + "Remove folder", the security round (the GM
origin gate, the incognito wipe, the file VIEW gate, the favicon host
law), the lag diet (the off-main save, the trash batch, the refill
guard), the visual audits, the paste-and-go, the dead-panel purge.
APK 3,604,832 B (under beta16).

**v1.4.37-beta16 — THE DECONGESTION + DIET ROUND** (era, 2026-12-11;
full mechanics: test_v1437q the 108th rung + CHANGELOG
[1.4.37-beta16]; APK 3,607,144 B): the 20% smaller tile + the tighter
vertical rhythm, the list-group breathing, the dock bar fill, the
dock-defaults migration + the editability proof, the responsiveness
round (the Motion tiers, NEW_TAB 520ms).

**v1.4.37-beta15 — THE SMALLER-TILE + DOCK-BAR ROUND** (era,
2026-12-11; full mechanics: test_v1437p the 107th rung + CHANGELOG
[1.4.37-beta15]; versionCode 163, FIELD-FIRST pre-release on BOTH
repos): the responsiveness round ("the browser feels a bit sluggish…":
the press feedback at its designed 110/160ms again, the sheet morphs +
activity transitions stop dragging, only NEW_TAB trimmed to 520ms),
the dock-defaults migration, the QS suggestion pill family, the
surface-sheet re-render law.

**v1.4.37-beta14 — THE VISUAL-AUDIT ROUND** (era, 2026-12-11;
full mechanics: test_v1437o the 106th rung + CHANGELOG
[1.4.37-beta14]; versionCode 161, PUBLISHED, source id 475637619): the
one-dimension law (Ui.tileSide + zenTile everywhere), the
resolution-first even spread, the 42-tile catalog, the three-slot dock,
the sooner-commit dismiss, the read-the-mark pacing, the component-
family audit.

**v1.4.37-beta13 — THE DOCK-TILE ROUND** (era form; test_v1437n.py
the 105th rung; versionCode 160, PUBLISHED): the three-tile last line
(the customizable middle slot), the square-ish grid geometry, the
in-sheet grid editor.

**v1.4.37-beta12 — THE MATRIX ROUND** (era form; full mechanics:
test_v1437m.py the 104th rung + CHANGELOG [1.4.37-beta12]; versionCode
159): the 4×4 weighted matrix, the registry 14→22 tiles + the dated
migration, THE UNIFIED TILE LAW (Ui.zenTile), the wrap-then-cut RISE
corpse fixed (the pre-sized 66% window), the raw-coordinates FLICKER
fix, the group-destiny toggles + the one-menu dedup.

**v1.4.37-beta11 — THE GEMINI ROUND: QUICK SETTINGS + DEEP SETTINGS +
ONE-MENU** (the forty-first session, 2026-12-10 — compressed to the
era-history law 2026-12-10; the full mechanics live in test_v1437l.py
the 103rd rung + the CHANGELOG's [1.4.37-beta11] table). The maintainer's
four Gemini-spec asks: P1 — THE QUICK SETTINGS SHEET (the surface
settings rebuilt as the half-screen horizontally-paged 2x4 tile grid +
the QuickTiles registry (14 tiles: 9 default + a 5-pool) + the
QuickTilesActivity customizer (drag/x/+/Reset) + the six-audited-glyph
icon audit + the surfaceSheet->quickSheet rename); P2 — THE DEEP
SETTINGS TIER-1 (the LIVE-SUBTITLE law on every category row, the Quick
Settings row, the backup pill, THE HUB RETIREMENT — SettingsHomeActivity
deleted); P3 — THE COLOUR-ROW FIX + THE ONE-MENU LAW (Ui.choiceSheetColors
— all 8 dots on ONE line; every action-kind menu migrated to
Ui.actionSheet across 9 screens, the pickers stay choiceSheet); P4 — THE
DESTRUCTIVE FAMILY (Row.danger paints the wipe rows the muted red PER
BIND). THE SURGERY CORPSE (P1, dated): a walk-back anchor compared
strip()=='/**' against a single-line '/**' opener — 255 lines
swallowed; startswith() + post-conditions BEFORE the write is the law.

**v1.4.37-beta10 — THE MAINTAINER'S FOUR-TASK ROUND** (era form, 2026-12-10;
full mechanics: test_v1437k.py the 102nd rung + CHANGELOG
[1.4.37-beta10]): the merged ONE-SURFACE settings menu (the Search pill
opens the hub focused), the HOME-FOOTPRINT badge fix, the theme-accordance
law (ZenTokens.accent reads the live accent), the zen action sheet +
the new-tab-in-group door. ENVIRONMENT: the sixth recycle — the toolchain
rebuilt lossless via setup_toolchain.sh.

**v1.4.37-beta9 — GEMINI'S INTERACTION + HIERARCHY** (the thirty-ninth
session, 2026-12-10; full mechanics: test_v1437j.py the 101st rung +
CHANGELOG [1.4.37-beta9] — compressed to the era-history law 2026-12-10).
Gemini's THIRD audit, seven inspected-first tasks: the TOP-BAR
RELOAD/STOP returns right of the capsule (long-press = a TRUE
cache-bypass hardReload; the overflow row retired); the SURFACE CARDS
(Display & comfort + Browsing) + the prominent All-settings row; THE
SWIPE-DISMISS LAW (Ui.SwipeDismissLayout on every zen sheet —
top-of-scroll interception, the finger-tracked scrim, 28%-or-fling); the
LIGHTNING UPGRADE (full-screen, three layered strokes, the detach
cancel); the SOFT RING; THE AUTO-CLOSE LAW (menuAction); the 4-LAYER
MENU HIERARCHY (the site sheet's security header, the 3-dot's
quick-action strip + split grids with the de-dup pass, the deep tree's
seven families). The fifth recycle ate the whole workspace — the
toolchain survived on the persistent share. The full ladder 100 rungs
ALL GREEN; APK signed with the maintainer's key.

**v1.4.37-beta8 — GEMINI'S DECLUTTER + MOTION** (the thirty-eighth
session, 2026-12-10; full mechanics: test_v1437i.py the 100th rung +
CHANGELOG [1.4.37-beta8] — compressed 2026-12-11 under the 60 KB law;
every moved surface + re-point lives in the dated gate). Gemini's
SECOND audit on the beta7 tree: THE BOTTOM BAR RE-SHAPE (the inline
tab strip retired — one numbered tabs badge; the 3-bar surface
trigger); THE UNIVERSAL ARC-PULSE (BoltTabHighlightDrawable, the
per-view lifecycle); THE MOTION LAW (Motion.kt — one speed pref
scaling every transition, the 380ms Normal XMLs + tier pairs, the
choke points); THE SETTINGS OVERHAUL (Appearance's four groups, the
surface sheet, the compact hub); SIX verified bug fixes (TabTrash's
reversed restore, WatchLater's sort, FullShot's Y stitch, Engines'
template, WallpaperAdjust's shared params, BoltHintPopup's leak) +
the stock-dialog retirement (~70 AlertDialogs -> the zen sheets);
the review pass caught two commit-vs-diff gaps + the repin suffix
chain + NINE dated re-points. VERIFIED: the ladder 99/99 + the new
100th rung, Robolectric 57/57, the signed APK 3,576,066 B.

**v1.4.37-beta7 — ELECTRIC ZEN** (the thirty-seventh session, 2026-12-10;
full mechanics: test_v1437h.py the 99th rung + CHANGELOG [1.4.37-beta7] —
compressed to the era-history law 2026-12-10). Gemini's full-codebase
audit: THE THUMB-ZONE LAW (the horizontally-scrollable BOTTOM TAB STRIP
above the bottom bar — favicon pills on the kinetic rail, sliding with
the chrome group in both layouts; the 3-bar surface trigger at the
bar's end), THE COMPACT MENU GRID (CompactMenuGrid.kt — the zero-scroll
4-column icon grid; the rows that became tiles retired), THE ARC-PULSE
HALO (BoltTabHighlightDrawable — the orbiting spark on the active tab;
THE BATTERY LAW: paused screens animate nothing), THE TITLE-ONLY
SURFACE + BoltHintPopup (the anchored hold-to-explain; inline
descriptions retired), THE FONTSCALE LAWS (match-width labels,
includeFontPadding=false, the weighted columns), THE LIGHTNING FX
(LightningFx.kt, pure Canvas; sounds SILENT by default — synthesized
in cacheDir, ZERO APK bytes), the SPRING PRESS everywhere +
Ui.morphSheet on every zen sheet. The THIRD recycle ate the checkout +
toolchain (the bundles + the branch push survived; the zombie
platforms/android-34 dir needed rm -rf + reinstall). VERIFIED: the FULL
ladder 99/99 ALL GREEN; the suite 57/57; the APK 3,556,325 B.

**v1.4.37-beta6 (wip6+wip7) — THE UI-OVERHAUL ERA** (the thirty-fifth and
thirty-sixth sessions, 2026-12-09 — compressed to the era-history law
2026-12-10; the full mechanics live in test_v1437f.py + test_v1437g.py +
the CHANGELOG's beta6 sections). Gemini's "Obsidian Voltage / Daylight
Paper" spec made real as the SIXTH skin (id 5, the new default;
SKIN_IDS decoupled) — the Bolt capsule, the radial Bolt Arc, the Volt
deck + start page, the Volt.kt springs — then re-tuned THE SAME DAY by
the revised calm spec into THE ZEN REFACTOR: NEW util/ZenTokens.kt (the
warm-neutral palette + the spatial law: 16dp screen / 16x14dp cards /
hairline-only separators / 0dp elevation; the neon cyan + indigo pair
GONE), the de-duplicated capsule (the top bar IS the capsule —
shield/domain/count/overflow; BoltArcMenu.kt DELETED for the ZEN QUICK
SHEET), the zen deck + the tab-trash two-button fix, NEW
ui/ZenSubActivity + the seven migrated list screens, the Workspaces
consolidation, the stock-AlertDialog elimination + THE SHEET-DISMISS
LAW, and the silent-break fix (the wip6 README compression had broken
the v1432/33/34 read-back pins after that round's verification — found
red, re-pointed honestly). Era lessons: THE LIBCURL EXTRAHEADER CORPSE
(never set git http.<url>.extraheader here — the push URL with
credentials is the working transport), THE RECYCLED TRANSFORMS CACHE
(delete .gradle-home/caches/8.9/transforms when its metadata.bin dies),
THE VERSIONCODE PIN SHAPES (sweeps must cover the regex + comparison
forms), THE KEYSTORE NOTE (the re-attached "rotated" password note
describes a DIFFERENT copy — the re-uploaded keystore is byte-identical
to the beta5 signer and the beta5 password opens it). VERIFIED (wip7):
the ladder 98/98; the suite 57/57; the APK 3,555,113 B (-1,944 B under
the neon build); the beta6 pre-release on BOTH repos REPLACED with the
153 build; /latest keeps serving 150/1.4.36.

**v1.4.37-beta5 — THE RELEASE-PREP ROUND** (the thirty-fourth session,
2026-12-02, wip5 — compressed to the era-history law 2026-12-10; the
full mechanics live in test_v1437e.py + scripts/v1437e/VERIFICATION.md
+ probe_v1437e.py 22/22 RED + 22/22 GREEN). Ten fixes off the beta4
read-back (the youtube row was the SECOND STRIKE — a new mechanism,
never constants; the corpse was the PLATFORM'S bottom-200dp exclusion
rule counted from the BOTTOM edge): the nested-scroll authority, the
bottom-anchored exclusion + the reclaim belt, the cosmetic doc-start
mechanism switch (addDocumentStartJavaScript), the full-viewport snap +
the themed skeleton, the themed link sheet, the OPERA-STYLE TILES, the
diag hygiene. Gates: test_v1437e.py (the 96th rung) + the 59-file
sweep; the ladder 96/96; the suite 57/55+2.
**v1.4.37-beta4 — THE FIELD ROUND IV** (the thirty-third session,
2026-12-02, wip4). Ten fixes off the beta3 read-back (RMX2020); the
two-strikes rule FIRED (the launch law + the fps law each failed a
read-back — both fixes are NEW MECHANISMS, never tuned constants). The
record: scripts/v1437d/VERIFICATION.md + probe_v1437d.py (29/29 RED on
beta3, GREEN here). The laws: THE LETTERBOX SWITCH OVERLAY (FIT_CENTER
over the theme webBg; the crossfade starts on the destination's first
draw); THE SCROLL-CHAIN VETO (the pane probes the scrollable chain
under the finger AT DOWN — an inner-div chat keeps scrollY 0 forever)
+ the per-site PTR opt-out + the pull-distance row; THE GESTURE PREFS
APPLY LIVE (the same-process listener registry, never a recreate
channel); ANCHOR FIRST (the sync IMAGE early-exit moved behind the
probe, shadow-DOM aware); BACKGROUND PLAYBACK DEFAULT OFF + the
per-site opt-in whitelist (the dated migration retires the global ON).

**v1.4.37-beta3 — THE FIELD ROUND III** (the thirty-second session,
2026-12-01, wip3 — compressed to the era-history law 2026-12-10; the full
mechanics live in test_v1437c.py + scripts/v1437c/VERIFICATION.md). Ten
fixes off the beta2 read-back (versionCode 151, the pre-release asset on
the releases repo only): the ONE OWNER of the page-layer transform
(SlideReset, one writer + the 300ms idle watchdog), THE PTR TOUCH-ARM
(PtrTouchGate — the pane intercepts a vertical-down drag at the top
BEFORE the child), THE SYSTEM-GESTURE EXCLUSION LAW (EdgeExclusion, 22dp
bands re-applied per layout), the anchor-coordinates door
(AnchorResolve), the PAGE-MARKER COSMETIC GUARD (the once-per-document
guard lives IN THE PAGE — window.__boltCosmeticArmed), the retained
switch-snap store (LRU 20, ~4MB, exempt from the trim diet), THE INTENT
DOOR (spawn diag only at spawn points + the cold replay veto; the MAIN
premise refuted — the OEM's cold re-delivery was the creep), the cold
external prewarm, the diag privacy sweep (Fx.diagHost on every
URL-carrying emitter) and the settings hub's nine stable sections. TWO
task hypotheses + ONE premise refuted in the verification record. The
beta3 read-back came back MIXED — its ten new corpses became beta4's
input. Gates: test_v1437c.py (the 94th rung, 74 checks) + the dated
re-points; the ladder 94/94; probe_v1437c.py 24/24 RED + 24/24 GREEN.

**v1.4.37-beta2 — THE FIELD ROUND II** (the thirty-first session,
2026-12-01, wip2 — compressed to the era-history law 2026-12-02; the
beta3 read-back returned its open rows and the full mechanics live in
test_v1437b.py + scripts/v1437b/VERIFICATION.md + the CHANGELOG's beta2
table). Ten fixes off the wip1 read-back; the live scanner was GREEN in
the field and NOT reworked. The laws this round minted, one line each:
the GALLERY ORCHESTRATOR (decodeGalleryFrame — the ~2.6 MP first pass,
the probe-first chroma jump, EXIF pre-rotation, the true full-res pass
as a LATER rung), THE WEBPOOL REFILL LAW, THE SURFACE LAW (the blank
park + the home snap + the destination-correct overlay), the gesture
upgrades (SwipeNav's page slide + EdgeNav's peek + the PtrGate
selection veto — the VERIFY-ABSENCE law held: all three EXISTED), THE
CHOOSER LAW (exactly ONE exported VIEW face), THE RELIABLE LONG-PRESS
SHEET, THE SPAWNED-CHILD BACK LAW, and THE CONSUMED-ONCE INTENT LAW.
Gates: test_v1437b.py (the 93rd rung); the suite 29 -> 55; 18/18 RED on
the pristine wip1 + 18/18 GREEN.

**v1.4.37 — THE PROVEN-ENGINE ROUND** (the thirtieth session, 2026-12-01
— compressed to the era-history law 2026-12-10; the full mechanics live
in test_v1437.py + scripts/v1437/ + the CHANGELOG). Seven fixes off the
v1.4.36 read-backs under the FIELD-FIRST GATE (the WIP APK rides the
releases repo as a pre-release; the real release waits for the
maintainer's GREEN): THE PROVEN ENGINE — the hand-rolled Camera2
transform stack RETIRED from the live path (the producer probe, the
stripe calibration, the marker leg, qrMeasRot.*, the undo modes, the
stream pickers, the pad math) and androidx.camera 1.3.4 owns it —
PreviewView FIT_CENTER, ImageAnalysis rotationDegrees feeding the
decode through the upright crop, Y + U/V into reused buffers with the
ImageProxy closed immediately; the committed real photo: frame 1 HIT
211 ms, frame 2 HIT 53 ms with the memory riding; the viewfinder-square
crop + the half-res-green-first branch + the live greenness stats diag;
THE SPLIT LAW (DATA wipes key on the base domain, SETTINGS resolve
exact-host first); P6 the standing anti-recycle section; the P7 perf
round (the redirect double-injection backstop gen, the per-host dark
verdict cache LRU 64, the idle prefetch-restore, the structural perf
budget). Gates: test_v1437.py + the absence-pins across the thirteen
scanner-era gates; the probe suite 20/20 RED on v1.4.36 / 20/20 GREEN
here. OPEN READ-BACKS + the release rows live in the gates + CHANGELOG.

**v1.4.36 — THE STOCK-CAMERA PREVIEW ROUND** (the twenty-ninth session,
2026-12-01 — compressed to the era-history law 2026-12-10; the full
mechanics live in test_v1436.py + scripts/v1436/probe_v1436.py + the
CHANGELOG). Four fixes off the v1.4.35 field reports: THE NET ROTATION
LAW (the preview's upright dims ride netDisplayed(producer, theta) —
producer-independent: content=720x960 at every producer turn); THE
POSTURE LAW (a gravity-rounded OrientationEventListener is the display
input of the portrait-locked activity); THE MEASURED ROTATION
CORRECTION (the stripe pattern's asymmetry marker reads the producer's
true effect; rotCorrection persisted once per (model, sensor) under
qrMeasRot.*; always-fill undo + the JPEG formula the fallback); the
LIVE LEG PLAN (decodeLiveFrame's memory-first leg kit with the spread
branch jumping straight to greenness — 523.9 -> 170.9 ms/frame); the
UA write off the click path (shouldOverrideUrlLoading never applies a
UA; the heal owns changes); THE EXACT-HOST-FIRST LAW (site prefs
resolve + write the exact host; block3rd + the site-data wipe stay
base-scoped on purpose). Era lesson: every measured-rotation correction
of this era was a guess the v1.4.37 engine retired.

**v1.4.35 — THE SCANNER-TRUST ROUND** (the twenty-eighth session,
2026-11-30). Six fixes off the v1.4.34 field reports: THE ALWAYS-FILL LAW
(the preview geometry is the pure (sensor - display - producerRot) angle +
the ALWAYS (bufW/viewW, bufH/viewH) undo — the guesswork tables and the
persisted offsets deleted with the dated migration), THE GREENNESS PLANE
(the decode cracks green-dot-on-black codes on both ladders), the
RELOAD-TO-X LAW (the loading button stops the load; the ~25 s stall
watchdog retries once then surfaces the honest error overlay, and
TLS/HTTP failures surface it too), the desktop viewport holding width=1280
from document start, and a per-(WebView, document) token gating every
once-per-page injection. The gate rungs are scripts/test_v1435.py +
test_v1435b.py; the 18-probe RED/GREEN suite is scripts/v1435/
probe_v1435.py (18/18 RED on the v1.4.34 tag, 18/18 GREEN here).

**v1.4.34 — THE SCANNER FIELD-OF-VIEW ROUND** (the twenty-seventh
session, 2026-11-27 — compressed to the era-history law 2026-12-01; the
laws live in the dated gate re-points). Six scanner fixes: THE 4:3 STREAM
LAW (pickStream prefers the aspect-4:3 candidates under the 1920 cap for
BOTH streams — a chest-height code lands IN the decode plane; retired
from the live path in v1.4.37, the law rides the CameraX
ResolutionSelector), THE LETTERBOX LAW (min-fit + centered — the preview
shows every pixel the sensor delivers, aspect-true; retired from the live
path in v1.4.37 — FIT_CENTER is the same law by construction), THE
DUAL-PRIOR ACCEPTANCE (the measured solve accepted against EITHER
implicit model; contaminated captures reject against every model), THE
CALIBRATION CONVERGENCE RETRY (one wider-stripe re-arm; the 900 ms cap),
THE SWAP LEG (a rotated pattern logs, never applies), and THE
QUARTER-SCALE CLOSING LEG (the dense-dot class: halfLuma twice + close3x3
in both ladders). Era lesson: every scanner law of this era assumed the
producer transform tells the truth — v1.4.37 replaced the assumption
with an engine.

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

**v1.4.30 — THE FIELD ROUND** (the twenty-third session,
2026-11-24 — compressed to the era-history law 2026-12-02; the six
fixes' full mechanics live in test_v1430.py and the CHANGELOG): the
QR producer-transform compensation (L1 the getTransformMatrix
quarter-turn, subtracted from theta_eff) + the persisted per-device
rotate button (qrRotOffset.<sensor>.<degrees>); the OAUTH RETURN LEG
(a main-frame commit satisfying isAuthResponseUrl on the opener's base
arms the ~6s return watchdog — ANY close of a completing child
refreshes the opener); the BOLT AI WEB LEGS (the Web chip; Gemini
grounding with the Sources tail, else the keyless DDG/bing ladder +
the SOURCES block; the one confirm per process, never incognito); the
POPUP LIFECYCLE HARDENING (a flowCompleting child is never retired by
a second window.open; the same-site-popups pref, default OFF; the
child's minimal shouldInterceptRequest — the network-pass-only
posture); the CHAT TABLES (the idempotent fillMarkdown re-fill + the
per-table scrollX capture/restore + the grid pinned non-clickable);
THE README COMPRESSION (~159 KB -> <=60 KB, the era histories). Era
lesson: the injection budget is measured, not assumed — the perf nav
line is the evidence channel.

**v1.4.36 post-release (compressed 2026-12-02):** APK 3,196,494 B
(+4,332 B over v1.4.35); the 91-rung ladder + the 29-test Robolectric
suite + the cert-verified signed build re-ran in THIS environment after
a recycle; dual-published (SOURCE 464296160, RELEASES 464296257), sha256
`2973b6f3ccc30a7ef9de24196c88c74443410f966b41790cc8ebddc4f22f4ade`;
both /releases/latest endpoints served 150/1.4.36. The full narrative
lives in the CHANGELOG [1.4.36] section and test_v1436.py. Its field
read-backs came back inside the beta4 round's input.

**v1.4.35 post-release (compressed):** APK 3,192,162 B; the 90-rung
ladder + the 22-test suite + the cert-verified signed build;
dual-published (SOURCE 464171579, RELEASES 464171670); both /latest
served 149/1.4.35. The narrative lives in CHANGELOG [1.4.35] +
test_v1435.py.

**Open field read-backs (the acceptance list; the v1.4.30–34 era rows
compressed 2026-12-09 under the 60 KB law — the diag lines live in the
dated gates).** The QR asks: the 4:3 stream + letterbox preview;
the dual-prior measured solve; the convergence retry;
the swap nomination; the quarter-leg dense-dot codes;
the portrait-lock (display=0, zero-tap upright). The app rows:
the chooser opens a NEW TAB; no black/white scroll strip;
the door-matrix; `perf nav inj=` <= 2 / ~2 KB; the passkey ceremony;
the Web chip; the popups.

**Plans / candidates for future versions (the beta20 edition, 2026-12-11):**
- THE LAUNCH LAW stays forever.
- THE BETA20 FIELD RE-TEST: THE AD BLOCK (superadblocktest.com, ALL
  lists on from the Shield sheet -> Filter lists: the scope-truth law
  un-blinds AdGuard Mobile, Peter Lowe turns on, AdGuard Base + Mobile
  Tracking join; the host rows read blocked — the dead-host stall makes
  the probes time out like a DNS block; the test takes minutes because
  each blocked probe rides its 5 s window — that is the dead-host shape
  working, not a hang), THE SNAP (the menus close into finer dust that
  stays on the panel, never the whole screen; the bar dust fires once
  per bounce), THE DEVTOOLS EDITOR (pick an element, tap it in
  Elements: edit CSS/HTML live, Run JS on $0, the panel matches the
  dark theme), THE DARK PROMPT BOXES (type in any search box / login
  field under dark mode — the island keeps typed text, caret and
  autofill readable), SMART TAB GROUPS (tabs menu -> Smart group tabs:
  preview, Create), SITE BOOST (site sheet -> Site boost: CSS that
  applies now and rides every load).
- THE BREAKTHROUGH QoL CANDIDATES (the beta19 list minus the two now
  SHIPPED — smart tab groups + site boosts — and the standing rest):
  [1] THE COMMAND PALETTE (a long-press on the omnibox opens a
  Spotlight-style search across tabs, bookmarks, history AND settings
  rows + quick actions — on-device, one field, one tap); [2] SPLIT VIEW
  (two live tabs side by side; the media-carryover machinery already
  keeps multiple WebViews alive); [3] "ASK THIS PAGE" (Bolt AI grounded
  on the LIVE page — RAG over the reader's on-device extraction);
  [4] SESSION REWIND (a time slider over the switch-snap store + the
  session log); [5] THE FOLLOW READER (RSS/Atom discovery as a living
  speed-dial folder); [6] PREFETCH ON INTENT (a hard press on a
  speed-dial link pre-warms the target before the finger lifts — the
  WebPool machinery at link scope).
- (carried) THE uBO FOLLOW-UPS: the trusted-scriptlet family, json-prune;
  the "why is this blocked?" tap on a log row; uBO's per-site SWITCHES
  pane; the $csp approximation.
- (carried, NEW) THE AD-BLOCK FIELD VERDICT WINDOW: the dead-host stall
  is 7 s — if the field reads real pages lingering on blocked beacons
  (a load spinner), the levers are host-scoped stalls or a shorter
  window (5.5 s). Measure first (the Network panel shows which
  requests stalled).
- (carried) THE AUDIT'S REMAINING MED ITEMS (the cold-start round): the
  2s warm-latch timeout on slow storage + Prefs' synchronous first
  parse — both want the staging pattern the tabs.json restore rides.
- (carried) THE BETA16->17 GEOMETRY CARRY: the 3-dot page grid stays the
  fixed-side even spread — if the field reads it as tighter than the QS
  matrix, that is this trade.
- (carried) THE FONTSCALE FOLLOW-UP: the compact anatomy clips the
  sub's bottom at fontScale >=1.15 on the tightest screens; a
  fontScale-compensated side (capped x1.3) is the candidate fix.
- (carried) The QR field photo re-upload; the Tier-2 inline sliders; the
  deep settings' per-ROW search links; the filter snapshot refresh.

## License

GPL-3.0 — see [LICENSE](LICENSE).

Third-party components and their licenses: [THIRDPARTY.md](THIRDPARTY.md).
