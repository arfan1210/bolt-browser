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

**v1.4.37-beta8 — GEMINI'S DECLUTTER + MOTION** (the thirty-eighth
session, 2026-12-10; full mechanics: test_v1437i.py the 100th rung +
CHANGELOG [1.4.37-beta8]). The maintainer passed Gemini's SECOND audit
(the beta7 tree) to Zai ("Think carefully and do every step correctly
and review properly to ensure the final version has no errors.").
THE BOTTOM BAR RE-SHAPE (§1): the inline tab strip RETIRED (pills, the
kinetic rail, halo + insets all left with it — tab switching owns ONE
numbered badge); the NUMBERED TABS BUTTON rides the bar directly right
of Home (tap = the switcher, long-press = the remappable tabs slot; the
capsule's count pill retired — no duplicates); the surface trigger
wears the clean 3-bar menu glyph (ic_menu_3bars — the fullscreen
chevrons stay where they belong); the bar reads back/forward/home/tabs/
bars = QuickActions.BUTTONS exactly. THE UNIVERSAL ARC-PULSE (§2): the
stray active-tab underline GONE (BoltTabHighlightDrawable is the only
active indicator); the halo rides the active LOOSE card + the GROUP
card holding the active tab + the active member row inside an open
group sheet; the multi-instance LIFECYCLE — a view→drawable map owns
one drawable per attached view, each with a detach listener that stops
+ clears it, onPause stops every instance, onResume restarts only the
attached ones. THE MOTION LAW (§3): util/Motion.kt — ONE Animation-speed
pref (Off/Fast/Normal/Slow, default Normal) scaling EVERY transition;
activity opens read 380ms Normal XMLs (+220/560 pairs, Off snaps 0/0)
routed through startActivity choke points + the back doors; sheets
340/260; the grid's 28ms stagger cap 280 + 320ms glide; the halo's
tiered orbit with the CLEAN STATIC ARC on Off; LightningFx honors the
tier; the browser's bar slides, veil, settles, crossfade + odometer all
Motion-scaled; the setting lives in the surface sheet + Appearance →
Motion & feedback + the Search index. THE SETTINGS OVERHAUL (§4):
Appearance's four segregated groups (Buttons & bars / Surface & chrome /
Motion & feedback / Start page & cards); the bars button opens the
SURFACE SETTINGS SHEET (Theme/Fullscreen/Glass/Speed quick toggles over
the category tiles — every tile explains itself on hold); the hub is a
compact 4-column category grid + ONE switch card (Fullscreen + Ad
shield); the overflow's Settings tile retired; every moved row
re-pointed in the Search index. THE SIX VERIFIED BUGS (§5): TabTrash's
reversed-index restore (restores match by url+timestamp — prune-proof),
WatchLater's inverted read/unread sort, FullShot's inverted Y stitch,
EnginesActivity's unbraced template + dead explainer + error-path input
loss, WallpaperAdjust's SHARED LayoutParams, BoltHintPopup's listener
leak. THE STOCK-DIALOG RETIREMENT (§4C): ~70 stock AlertDialogs retired
across every audited surface — Ui.askSheet/inputSheet/noticeSheet/
showFormSheet (the FormSave gate keeps typed input on validation
failure). THE REVIEW PASS (this session): TWO GAPS caught where the P3/
P5 commit messages claimed fixes the diffs lacked (BrowserActivity's
startActivity choke point carried the comment but not the
Motion.applyActivityOpen call; FullShot's +yOff stitch was never in the
P5 file list); the reload-gate compliance — adaptive glass rides the
LIVE noteGlassLum channel (a bar repaint on resume, never a recreate;
glassAdaptiveSeen tracker), the surface sheet's fullscreen tile rides
toggleFullscreenMode (the in-window door — the old copy bumped skinGen
and did nothing to the live window), the notch row de-duplicated out of
SettingsItems (One Element = One Place); the repin-sweep suffix-chain
repaired (30 message-string tails collapsed; the sweep's loop order
fixed longest-first so it never compounds again); NINE dated gate
re-points (test_v1378's tabs entry, test_v1395's fallback rows,
test_v146's snackbar window, test_v149's tabOptions window, the
reload-gate budget, test_v1437c's gesture census, test_v1437d's hub
grid, test_v1437f/g's count-pill retirement, test_v1437h's strip/
halo/hub families). VERIFIED: the FULL ladder 99/99 ALL GREEN
(test_v1437i the 100th rung); the FULL Robolectric suite 57/57; the
APK signed with the maintainer's key, 3,576,066 B (+19,741 B over
Electric beta7; the size law holds), sha256 `231f0400…`.

**v1.4.37-beta7 — ELECTRIC ZEN** (the thirty-seventh session, 2026-12-10;
full mechanics: test_v1437h.py the 99th rung + CHANGELOG [1.4.37-beta7]).
The maintainer passed Gemini's full-codebase audit of the wip/v1437 tree
to Zai ("work on these for next release"). THE THUMB-ZONE LAW: a sleek
horizontally-scrollable BOTTOM TAB STRIP rides directly above the bottom
bar (2+ tabs; the favicon pills, tap = switch in place, the 3dp KINETIC
RAIL gliding on Overshoot 1.2f springs + scroll tracking; the strip
slides with the bottom chrome group in BOTH bar layouts, rides the
content-inset math, and never animates a hidden/paused screen) + the
bottom bar's END grows the 3-bar SURFACE SETTINGS trigger (QuickActions'
NEW remappable "bars" slot — additive; stored mappings untouched).
THE COMPACT MENU GRID (CompactMenuGrid.kt): the zero-scroll 4-column
icon grid (14dp tiles + hairline, 74dp minimum, 11.5sp single-line
ellipsized labels, the 18ms stagger) — the overflow sheet reads
[toggles] over [the 16 daily tiles] + the Reload row + the grouped tail;
the rows that became tiles retired (One Element = One Place; the
Desktop row retired — the tier-1 toggle owns it; reachability law kept).
THE ARC-PULSE HALO (BoltTabHighlightDrawable.kt): the SweepGradient
spark (#FFE4C4 / #E9D5FF private) orbiting the active tab on a 3.2s loop
+ the ~15% ambient wash; the strip pill's background AND the deck card's
transparent-center foreground; THE BATTERY LAW (paused screens animate
nothing, recycled cards stop their animators). THE TITLE-ONLY SURFACE +
BoltHintPopup (the anchored non-focusable hold-to-explain card; every
inline description retired from the surface rows — real states only).
THE FONTSCALE LAWS (match-width labels in weighted pills, the 62/74/92dp
minimums, includeFontPadding=false, the 118dp chip cap, the weighted
text columns); WallpaperAdjustActivity migrated onto ZenSubActivity.
THE LIGHTNING FX (LightningFx.kt, pure Canvas + BlurMaskFilter, zero
deps/assets): IGNITION STRIKE (520ms, once per process, non-blocking),
ARC WARP (310ms, every new tab), STATIC COLLAPSE (340ms before the
ordered exit — the wipe law untouched); sounds SILENT by default
(uiSounds; synthesized 90ms WAV in cacheDir — ZERO APK bytes — SoundPool
sonification, 0.10f, ringer-law muted, never requests focus).
THE MICRO-INTERACTIONS: the SPRING PRESS (0.92f/80ms + the 160ms
overshoot release) everywhere, the tab-counter odometer, Ui.morphSheet
(PathInterpolator 0.2/0.9/0.2/1 + the 0.55 scrim) on every zen sheet,
the glass CROSSFADE (TransitionDrawable 220ms + the paint-signature
guard), the hover button's magnetic edge snap, the warm wallpaper inks,
the exit ask's stock AlertDialog retired. ENVIRONMENT: the THIRD recycle
ate the checkout + toolchain + download APKs (the bundles + the branch
push survived — the anti-recycle law held; the platform android.jar
needed the zombie-dir removal — rm -rf platforms/android-34 then
reinstall, the stale package.xml convinced sdkmanager it was installed);
the TRANSFORMS cache + workerMain lock recipes re-paid for themselves.
VERIFIED: the FULL ladder 99/99 ALL GREEN (test_v1437h the 99th rung;
the dated re-points: test_v1437g's D-section tile re-shape + the spring
press, test_v149's grid-tier ordering, the repin sweep 153->154 +
beta6->beta7 names incl. the escaped-regex + group-compare shapes older
sweeps missed); the FULL Robolectric suite 57/57; the APK signed with
the maintainer's key, 3,556,325 B — a mere +1,212 B over the calm beta6
(the whole motion round fits in a kilobyte; the size law holds).

**v1.4.37-beta6 wip7 — THE ZEN CALM REFACTOR** (the thirty-sixth
session, 2026-12-09; full mechanics: test_v1437g.py + CHANGELOG
[1.4.37-beta6] WIP 7). The maintainer's revised Gemini spec (the calm,
frameless, single-surface Zen minimalism, a whole-codebase consistency
pass) re-tuned the wip6 neon round the same day. NEW `util/ZenTokens.kt`
— the single source of truth: the WARM NEUTRAL palette (canvas
#131315/#F6F5F2, card #1C1C1F/#FFFFFF, elevated #252529/#ECEAE4,
hairlines 9%-white/8%-black, text #F2F1EE/#1A1A1C, ONE calm accent
#E8846B/#D4644A, private violet #A78BFA) + the spatial law (16dp screen /
16x14dp cards / 8dp items / 20dp sections / 16-24-999dp radii / 0dp
elevation — hairlines are the ONLY separator); the neon cyan, the indigo
pair and the icy blue-blacks are GONE from the tree (Volt.kt delegates;
the gradient paints SOLID). THE DE-DUPLICATED CAPSULE (One Element = One
Place): the top bar IS the capsule — shield / domain / tab count /
overflow; the tune/reload/more buttons, the bottom tabs square and the
settings satellite RETIRED (Reload rides the overflow's top row + PTR via
zenReload — the v1.4.35 laws verbatim; the shield never swaps to the
incognito hat; QuickActions merges menu+more into "overflow").
BoltArcMenu.kt DELETED — the ZEN QUICK SHEET (the rebuilt main menu): the
4-toggle quick grid (Ad Shield / Reader / Desktop / Night) over the clean
action list + the grouped tail (every retired card home-ported as a row —
reachability is law; MenuCards.explain = a non-modal toast). THE ZEN
DECK: [ Tabs / Workspaces ] | [ Private ] segments, the floating dock
[ Trash | + New Tab | More ], 16dp cards + 1px hairline + the 1.5dp
accent outline on the active tab; THE TAB-TRASH FIX: the ambiguous combo
button (only ever ran restoreAll) became Restore All + Empty Trash
(choice-sheet confirmed). THE SUB-SCREEN SYSTEM: NEW ui/ZenSubActivity
(0dp bar + 1px hairline + 18sp title + canvas); the seven generic-list
screens migrated; the nested card strips retired; BaseListActivity
aligned — ONE column of GROUPED INSET CARDS, FULL clear titles (the
Opera tiles + TileTitles' abbreviations RETIRED); the WORKSPACES
CONSOLIDATION (Profiles + Sessions under the ONE door); THE POPUP
ELIMINATION (every stock AlertDialog in the spec's named files → the zen
sheets; THE SHEET-DISMISS LAW: capture Ui.showSheet's returned Dialog —
a walk-up-the-view-chain helper can never reach it). THE SILENT-BREAK FIX
(inherited): the wip6 P7 README compression had quietly broken the
v1432/1433/1434 read-back pins AFTER that round's 97/97 verification —
found red on arrival, re-pointed honestly. VERIFIED: the FULL ladder
98/98 ALL GREEN (test_v1437g.py the 98th rung + the dated re-points:
v1437f wholesale, v1437e, v1435b, v149, v1391/1393/1395, v1386, v1378,
v1432/33/34; repin_gates_1437g.py — versionCode only 152→153); the FULL
Robolectric suite 57/57; the release APK re-signed with the maintainer's
key (apksigner-verified bcd57eb4…8ae4 BEFORE the publish): 3,555,113 B —
1,944 B LIGHTER than the neon beta6 (the size law holds). The beta6
PRE-RELEASE on BOTH repos is REPLACED with the 153 build; /latest keeps
serving 150/1.4.36; the real 1.4.37 still waits on the re-test GREEN.

**v1.4.37-beta6 — THE NEON UI-OVERHAUL ROUND** (the thirty-fifth
session, 2026-12-09, wip6; superseded same-day by the wip7 ZEN re-tune
above — full mechanics: test_v1437f.py + CHANGELOG [1.4.37-beta6]). The
maintainer's Gemini "Obsidian Voltage / Daylight Paper" master spec made
real: Voltage the SIXTH skin (id 5) + the NEW DEFAULT (`i("skin", 5)`;
SKIN_IDS decoupled so the stored pref never renumbers); every exact
token/spring/gesture in `util/Volt.kt` (the springs 0.78/400 +
0.65/1500 + 0.68/400 + the 25ms stagger on a native Euler runner, ZERO
new dependencies); THE BOLT CAPSULE (the floating glass pill: the
gradient bolt trigger, THE DOMAIN LAW + "Search or enter URL", the
counter chip, the 2.5dp sparkline, the 50dp->34dp scroll collapse
>24dp down/>12dp up on the smooth spring — the bars-hide laws untouched,
bars return EXPANDED; the swipe scrub 0.28x clamped 120dp + the snappy
spring home); THE BOLT ARC (the 5-node radial quick-menu, mirrored
DOWN-RIGHT for the top-docked capsule, every node an EXISTING handler —
the site-adblock toggle law verbatim, the per-host desktop override,
openReader, the satellites; Back owns dismissal); THE VOLT TAB DECK (the
obsidian canvas, the SpaceChip law 14% white, the gradient +New-Tab pill
with the SAME handler, the 20dp glass cards, the spec's swipe law:
rotation dX/28 ±12°, alpha 1-|dX|/500 floor 0.25 — Volt only); THE VOLT
START PAGE (the ambient glow NEVER over a custom wallpaper, the gradient
BOLT wordmark, THE SHIELD TELEMETRY PILL — the REAL blocked count via
VoltStats' two network-veto arms + the LABELED ~15KB/request ESTIMATE, a
zero counter never fakes a number; the 6x7 paged matrix geometry
UNCHANGED). ENVIRONMENT LESSONS: THE LIBCURL EXTRAHEADER CORPSE (never
set git http.<url>.extraheader here — the push URL with credentials is
the working transport), THE RECYCLED TRANSFORMS CACHE (delete
.gradle-home/caches/8.9/transforms when the recycle eats its
metadata.bin), THE VERSIONCODE PIN SHAPES (sweeps must cover the regex +
comparison forms). THE KEYSTORE NOTE: the re-attached "rotated" password
note describes a DIFFERENT copy — the re-uploaded keystore is
byte-identical to the beta5 signer and the beta5 password opens it.
Gates: test_v1437f.py (the 97th rung) + repin_gates_1437f.py (61 files).
VERIFIED: the ladder 97/97; the suite 57/57; the APK 3,557,057 B signed
with the maintainer's key; the pre-releases live on BOTH repos (source id
474268424 + releases id 474268508, both prerelease=true; /latest keeps
serving 150/1.4.36).

**v1.4.37-beta5 — THE RELEASE-PREP ROUND** (the thirty-fourth
session, 2026-12-02, wip5). Ten fixes off the beta4 read-back; the
youtube row was the SECOND STRIKE (a new mechanism, never constants).
THE VERIFICATION RECORD: scripts/v1437e/VERIFICATION.md (file:line on
the beta4 tree c67bdb0 BEFORE any fix; the maintainer's P2 suspects
rechecked — the band math is width-independent, the rects are
view-local, the dock rides the layout listener, the z-order is
unchanged since beta3: the corpse is the PLATFORM'S bottom-200dp
exclusion rule, counted from the BOTTOM edge) + probe_v1437e.py
(22/22 RED on the pristine beta4, 22/22 GREEN; the evidence committed
WITH the probes). The fixes: P1 the NESTED-SCROLL AUTHORITY (the pane's
nested dispatch decides the pull — unknown NEVER vetoes; the probe is
a positive-answer secondary veto; the touch door is the fallback);
P2 the BOTTOM-ANCHORED exclusion request + the reclaim belt (focus/
showTab/insets) + the DOWN-level diag; P3 the cosmetic DOC-START
MECHANISM SWITCH (the doors + the consult + CosmeticGuard deleted; the
payload rides addDocumentStartJavaScript per host family — Chromium
injects once per NEW document, same-document hops inherit the style,
Java never evaluates the payload again); P4 the FULL-VIEWPORT snap
(w/2 x h/2 — the view's own aspect) + the restore-commit capture + the
THEMED SKELETON; P5 the THEMED link sheet (host chip + favicon, icon
rows, accent press states, the 24dp floor, the spring); P6 the
OPERA-STYLE TILES (TileTitles' pinned <=2-word alternatives, the
vertical 96dp tile, the width law, the 320/360/411dp Robolectric
probe); P7 the diag hygiene (the summary clears after emit, fps n/a,
site=blank). The carried law-gaps: green_v1437d_evidence.txt committed;
ALL branch commits aligned to arfan1210 <arfan1210@users.noreply.github.com>;
the setup_toolchain SELF-CLONE TRAP documented (above). Gates:
test_v1437e.py (the 96th rung) + the dated re-points + the 59-file
beta5 repin sweep. VERIFIED: the FULL ladder 96/96 ALL GREEN; the FULL
Robolectric suite 57/55+2 BUILD SUCCESSFUL; the FIELD-FIRST GATE holds
— the beta5 APK publishes as a PRE-RELEASE asset only; the real 1.4.37
runs ONLY after the maintainer's quick re-test (PTR both ways, the
left-edge back, youtube inj/bytes over 5 hops + 3 fresh docs, the
switch fade screenshots, the settings tile screenshot).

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
2026-12-01, wip3). Ten fixes off the beta2 read-back; the accepted rows
(qr live+gallery, the external-link duplication, the launch law, the
warm pool) touch NOTHING. THE FIELD-FIRST GATE governs as before: the
beta3 APK is a PRE-RELEASE ASSET on the releases repo ONLY (versionCode
stays 151, versionName "1.4.37-beta3"), no tag on main until the
maintainer's read-back. THE VERIFICATION RECORD:
scripts/v1437c/VERIFICATION.md (file:line on the beta2 tree 65f090c
BEFORE each fix; TWO task hypotheses refuted — P2's "pref default OFF"
reads default ON and the pane had NO interception — and ONE premise
refuted: P7's MAIN intent CANNOT spawn a tab, the field's "act=MAIN
tab=new" line was the diag's own lie, the real creep hole is the OEM's
cold re-delivery of a base VIEW intent without the history flag).

- P1 THE ONE OWNER of the page-layer transform (one writer; every
  attach/park/trim path resets; a 300 ms idle watchdog — util/SlideReset).
- P2 THE PTR TOUCH-ARM: the pane intercepts a vertical-down drag at the
  top BEFORE the child consumes it (util/PtrTouchGate); the nested leg
  stays as belt.
- P3 THE SYSTEM-GESTURE EXCLUSION LAW: both edge bands request
  exclusion (util/EdgeExclusion — 22 dp, re-applied per layout).
- P4 THE ANCHOR COORDINATES DOOR: both resolvers build for EVERY
  long-press; the primary door resolves by touch coordinates
  (util/AnchorResolve).
- P5 THE PAGE-MARKER COSMETIC GUARD (the NEW mechanism): the
  once-per-document guard lives IN THE PAGE (window.__boltCosmeticArmed,
  dies with the document); the Java gen token retired.
- P6 THE RETAINED SWITCH-SNAP STORE: a downscaled snap captured BEFORE
  any trim drop, exempt from the diet (util/SwitchSnapStore, LRU 20,
  <= ~4 MB).
- P7 THE INTENT DOOR: the spawn diag fires ONLY at the spawn points;
  the COLD REPLAY VETO; every cold start logs tabs cold=N.
- P8 THE COLD EXTERNAL PREWARM: an external door prewarms
  SYNCHRONOUSLY before handleIntent.
- P9 THE DIAG PRIVACY SWEEP: Fx.diagHost (base domain + path hash)
  rides EVERY URL-carrying emitter.
- P10 THE SETTINGS HUB: nine stable sections; the three named fixtures
  inline; the search synonyms pinned; no pref key changed.

Gates: test_v1437c.py (the 94th rung, 74 checks) + the dated re-points
(test_v1431/1433/1435b/1437 the page-marker consult; test_v1418 the
renamed breadcrumb; test_adblock the cosmeticInjectOnce payload;
test_reloadgate the hub's dock-flip recreate; test_v1389 + twenty
escaped pins — repin_gates_1437c.py); the FULL ladder 94/94 ALL GREEN;
the FULL Robolectric suite BUILD SUCCESSFUL. RED/GREEN: probe_v1437c.py
— 24/24 RED on the pristine beta2 commit + 24/24 GREEN, the compiled
decision-class rows included (PURE, zero Android imports). The beta3
read-back (12-01) came back MIXED — the accepted rows above held, and
the ten new corpses it named ARE the beta4 round's input (below). Two
consecutive failed read-backs on one symptom = switch strategy, not
constants (the rule fired on launch + fps in beta4).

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

**v1.4.37 — THE PROVEN-ENGINE ROUND** (the thirtieth session,
2026-12-01). Seven fixes off the v1.4.36 field read-backs; the FIELD-FIRST
GATE governs P1-P4: the WIP APK publishes as a pre-release asset on the
releases repo ONLY, the maintainer returns the diag lines + screenshots,
and the real release waits for that GREEN (two consecutive failed
read-backs on the same symptom switch strategy — CameraX to the official
Camera2 configureTransform or back — never constants). wip/v1437 pushed
after every problem + a bundle per problem in download/ (the ANTI-RECYCLE
law, now a standing README section).

- P1/P3/P4 — THE PROVEN ENGINE: the scanner's hand-rolled Camera2
  transform stack (the producer probe, the stripe calibration, the
  marker leg, the qrMeasRot.* persistence, the undo modes, the hand
  matrix, the stream pickers, the pad math) is RETIRED from the live
  path and androidx.camera (1.3.4) owns it — PreviewView FIT_CENTER
  (the letterbox law by construction), ImageAnalysis rotationDegrees
  per frame feeding the decode through the upright crop
  (QrCore.rotateCropY, gate-compiled at every quarter-turn), the
  analyzer callback copying Y + U/V into reused buffers and closing the
  ImageProxy IMMEDIATELY, the decode on a dedicated executor behind a
  one-snapshot guard. Both dated migrations ride every open. The proof
  on the committed real photo (the aimed shape): frame 1 HIT 211 ms
  plan=plain,green-half, frame 2 HIT 53 ms with the memory riding.
- P2 — THE CROP + THE HALF-RES GREEN FIRST + THE STATS: the viewfinder
  square (+15%) is the only region the legs run; the coloured branch
  jumps straight to LEG_GREEN_HALF (the morphology on 1/4 the pixels,
  the floor reading the half plane's own max); the live greenness stats
  diag (max/p99out/band/floor) ships for the next floor tuning. P2e's
  emulator replay was unavailable — the half-res-first order ships and
  the FIELD-FIRST GATE carries the floor verification.
- P5 — THE SPLIT LAW: verified (not fixed) — every DATA-wipe leg keys
  on the base domain while the SETTINGS stay exact-host first; the gate
  pins both halves and the sheet copy documents the split in neutral
  words.
- P6 — THE STANDING LAW: the README "Anti-recycle / sandbox-wipe
  protection" section (per-problem pushes, the bundle index + restore,
  the keystore re-verification, the toolchain rebuild, the robolectric
  refetch, the workerMain cleanup).
- P7 — THE PERF ROUND: the redirect double-injection corpse (the finish
  backstop now marks its gen), the dark verdict cache (per host + flags,
  LRU 64, the 2.5 s late re-probe stays the net), the prefetch-restore
  (the likely-next tab warms at idle; retired FIRST under trim), the
  startup audit verdict, and the perf budget (the structural law
  gate-pinned; the device ceilings ride the read-back).

Gates: test_v1437.py (the 92nd rung) + the dated re-points across the
thirteen scanner-era gates (absence-pins are the strongest form: the
retired stack is asserted GONE, CameraX asserted PRESENT); the probe
suite scripts/v1437/probe_v1437.py — 20/20 RED on the shipped v1.4.36
tree (scripts/v1437/red_v1437_evidence.txt) and 20/20 GREEN here
(scripts/v1437/green_v1437_evidence.txt). OPEN READ-BACKS (the
FIELD-FIRST GATE's ask): `qr open engine=camerax`; `qr fps=` >= 24 held
30 s; `qr legs plan=/winner=/ms=` on a chess.com scan (winner=green,
ms <= 300, scan <= 2 s); held-vertical upright + sideways-following
screenshots; `qr green stats max=/p99out=/band=/floor=` on a hard
scene; `perf nav inj=/bytes=` across 5 youtube SPA hops; `tab prefetch
idx=`. The release rows (ids/bytes/sha256) land after the read-back.

**v1.4.36 — THE STOCK-CAMERA PREVIEW ROUND** (the twenty-ninth session,
2026-12-01). Four fixes off the v1.4.35 field reports, no feature work;
wip/v1436 pushed after every problem + a bundle per problem in download/
(the ANTI-RECYCLE law). Evidence: the ~253 px rotated strip screenshot
(the +270 badge), the +90-deg-CW read-back, the chess.com slow-decode,
the desktop-mode hop corpse, the sibling-contamination settings.

- THE NET ROTATION LAW (P1a): the preview's upright dims/letterbox ride
  the NET displayed rotation netDisplayed(producer, theta) — theta alone
  drops the producer's baked turn and the dims mis-swap on half the
  quarter-turns (the 720x540 box / the ~540x720 strip). net is producer-
  INDEPENDENT: content=720x960 at EVERY producer turn, identical across a
  gallery round-trip.
- THE POSTURE LAW (P1b): a gravity-rounded OrientationEventListener is
  the display input — the portrait-locked activity's getRotation() is
  pinned at 0 and the classic formula lost the hold. Held vertical ->
  upright; turned sideways -> the video turns WITH the phone; the UI
  stays portrait-locked.
- THE MEASURED ROTATION CORRECTION (P1c): the stripe pattern grew an
  ASYMMETRY MARKER (a blue rect — the old grid was centrosymmetric, 90
  vs 270 was unmeasurable); markerArrival names the producer's TRUE
  effect, rotCorrection=(read-arrival)%360 is the per-device quarter-
  turn, PERSISTED ONCE per (model, sensor) under qrMeasRot.* and applied
  (the field corpse read 270 / effect 0 -> thetaApplied 180 -> 90, the
  scene upright). Always-fill undo + the JPEG formula remain the
  fallback; the session-only rotate button stays. The producer probe
  now runs BEFORE the calibration solve (the pattern frame is often the
  first frame).
- THE LIVE LEG PLAN (P2): decodeLiveFrame orchestrates the leg kit — the
  session memory first, plain+invert, then ONE lazy U/V extraction and
  the SPREAD BRANCH: spread >= 8 = COLORED CODE -> JUMP STRAIGHT to
  greenness, close-full/quarter SKIPPED on coloured frames. Per-leg ms
  diag ("qr legs plan=/winner=/ms=/total="). Measured: shipped order
  523.9 ms/frame -> the plan's jump 170.9 ms (3.1x lower, same machine);
  both real-photo fixtures stay GREEN through both ladders.
- THE UA WRITE LEFT THE CLICK PATH (P3): shouldOverrideUrlLoading no
  longer calls applyUa — a desktop->mobile hop flipped the UA mid-click
  and Chromium reloads the CURRENT page (the target never opened). noJs
  + zoom stay; the heal owns UA changes from
  onPageStarted/onPageCommitVisible.
- THE EXACT-HOST-FIRST LAW (P4): site prefs resolve the EXACT host first
  with the base fallback, and the toggles WRITE the exact host — one
  subdomain's toggle no longer hits its siblings; shared-base groups
  keep the shared behavior unless a per-host entry exists; no migration.
  block3rd's compare + the site-data wipe stay base-scoped on purpose.
- The Robolectric suite grew UaHopTest + PrefsSiteHostTest (the V4
  behavioral probes, example-host fixtures). The release gate rung is
  scripts/test_v1436.py; the RED/GREEN suite is scripts/v1436/
  probe_v1436.py — 20/20 RED on the v1.4.35 tag, 20/20 GREEN here.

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
compressed 2026-12-09 under the 60 KB law — their full mechanics live in
the dated gates).** The standing QR-era asks (send the diag lines when
they fire): the 4:3 stream + letterbox preview (`qr active 1600x1200`,
pad=1.000, MISMATCH absent); the dual-prior measured solve
(`qr calib ok mode=measured … verdict=cover`) + the contaminated-capture
fail chain; the convergence retry (`qr calib retry attempt=2 …`); the
swap nomination (`qr calib swap red=cols green=rows …`); the quarter-leg
dense-dot codes; the portrait-lock (display=0, zero-tap upright). The
carried app rows: the chooser opens a NEW TAB (never the overlay chip);
no black/white scroll strip on light AND dark sites, glass and non-glass;
the door-matrix (no exit line on recents hops; a real close lands
door=destroy deep=1); `perf nav inj=` stays <= 2, bytes <= ~2 KB on a
YouTube session, a stray fallback names itself; no `cache guard exit
deep=1` while in use (the trim storm keeps the four recent tabs,
policy=idle10m-recent4); the live passkey ceremony through the <= 3 KB
bootstrap; the Web chip's cited table answer + the once-per-run confirm
(never incognito); the wide-table + popup-prompt exercises.

**Plans / candidates for future versions (v1.4.30 edition):**
- THE LAUNCH LAW stays forever.
- The producer-transform law wants more device read-backs: does the
  producer rotation actually explain the Realme's 90° (the diag's
  `producer=` value tells us instantly), or was it the sensor
  mis-report (the user offset then carries it — and the read-back
  tells us which)?
- The grounding quota behavior wants one deliberate read-back: a free
  Gemini key driven past its grounding quota — confirm the bare-retry
  → keyless → honest-error ladder fires exactly as gated.
- The popup return watchdog wants its timing read-back on a slow
  network (6 s is a guess that must meet real consent pages; the door
  lines will say whether the watchdog fires before the RP's own
  window.close).
- (carried) The jlatexmath optional pack lands at ~289 KB one-time;
  the EasyList/EasyPrivacy snapshots remain the next APK-size lever.
- (carried) The engine-chip logo could still mirror on the toolbar
  URL-bar glyph and the home search widget.
- (carried) ACTION_VIEW links from other apps still resolve into
  whichever face the OS picked.
- (carried) The bundled EasyList/EasyPrivacy snapshot refresh stays a
  candidate.


## License

GPL-3.0 — see [LICENSE](LICENSE).

Third-party components and their licenses: [THIRDPARTY.md](THIRDPARTY.md).
