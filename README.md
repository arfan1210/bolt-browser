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

**v1.4.37-beta13 — THE DOCK-TILE ROUND: the three-tile last line + the
customizable middle button, the square-ish tiles, the in-sheet grid
editor, the fast-scroll fix + the skin-accordance law** (the
forty-third session, 2026-12-11; full mechanics: test_v1437n.py the 105th
rung + CHANGELOG [1.4.37-beta13]; versionCode 160, the FIELD-FIRST
pre-release on BOTH repos, /latest keeps 150/1.4.36). P1 — THE
THREE-TILE LAST LINE: the fixed dock is three zenTiles (All settings /
THE CUSTOM SLOT / CLOSE BOLT — the red destructive arm); the middle
slot is CUSTOMIZABLE (QuickTiles "qsDockTile", default the new
"newtab" tile; the picker opens from the edit-mode middle tile AND the
editor's row). P2 — THE SQUARE-ISH GEOMETRY: the peek trims 32→24dp +
the page padding 16→12dp (the "empty space on the right" corpse), the
tile width derives from the leftover space (cols grow 4→6 past the
100dp ceiling), the height targets the same number, and the sheet
height is DERIVED from the tile, clamped into the 60-70% band. P3 —
THE IN-SHEET GRID EDITOR: the Customize tile re-renders the sheet into
EDIT MODE (Done on the top bar); util/QsEditor.kt is the ONE grid
editor (tap-remove with the × badge, the launcher-style 4-way drag
with per-swap commits, tap-add, the dock row, Reset) — hosted by the
sheet AND QuickTilesActivity (zenScroll=false). P4 — THE FAST-SCROLL
FIX, found by reasoning: the at-top gate was snapshotted at DOWN on
the DIRECT child, so a MID-LIST gesture could never arm; THE
LIVE-CONTENT LAW walks the descendant under the finger on every move,
and the velocity tracker rides every event. P5 — THE COLOUR-ROW WIDTH
FIX (a plain-View trailing under wrap_content measures to the full row
width, a stretched oval; it now gets an explicit 22dp square) +
SWIPE-TO-DELETE in the group sheet (the same tm.close + trash-rest +
undo backend). P7 — THE BOLT-ZOOM FAMILY: the rings retired — the
launcher's own bolt glyph (a hand-built Path, zero assets) zooms in
from the exact center and back out, three layered fills, the baselines
+ Motion + the cross-fade law kept. P6 — THE SKIN-ACCORDANCE LAW + THE
CANONICAL TILE SIDE: Ui.tileSide sizes every button tile (the site
sheet's cards render through zenTile now); ZenTokens' readers paint
the LIVE SKIN'S OWN hue family (Aura violet everywhere — the
warm-neutral-sheets corpse; the glass capsule + the Aura bars follow;
the Zen default byte-identical). The sweep (repin_gates_1437n.py, 76
files) + dated re-points in test_v1437f/g/h/j/k/l/m.

**v1.4.37-beta12 — THE MATRIX ROUND: the 4x4 quick settings + the
flicker fix + the radial animations + the one-menu dedup** (the
forty-second session, 2026-12-10; full mechanics: test_v1437m.py the 104th
rung + CHANGELOG [1.4.37-beta12]). The maintainer's seven field asks.
P3 — THE 4x4 MATRIX: every quick-settings page is a 4-column x 4-row
grid (weighted rows, the tiles scale to the area); THE 66% RISE WINDOW
(PRE-SIZED before show + sliding UP — THE WRAP-THEN-CUT CORPSE: the
wrap-content window let the weighted grid grab the whole height, then
the post-layout cap cut it back — THAT read as "slides from up to
down"); the new dock + THE PINNED CUSTOMIZE TILE (always the very last
matrix tile). P1 — THE REGISTRY GROWS 14 → 22 (the library family +
Bolt AI + Duplicate; QR promoted to the default = 15 user tiles; the
dated beta11→beta12 default migration). P4 — THE FLICKER FIX: the
swipe-dismiss tracked LOCAL getY() into translationY — local Y shifts
with the view's OWN translation, so every event solved T_new = D −
T_prev, a PERIOD-2 OSCILLATION; THE RAW-COORDINATES LAW (1:1 tracking)
+ the arm-point rebase + the dominant-downward-axis guard. P5 — THE
GROUP-DESTINY TOGGLES (both default ON): TabManager.duplicate (ONE
backend, the copy joins the source's folder) + TabManager.addTabInGroup
(the hold-tabs shortcut opens inside the folder being read) + the two
Tabs settings rows. P7 — THE RADIAL EMBER FAMILY: every lifecycle
animation paints from the EXACT CENTER (bloom / pulse / ember; eased
cubics + pure cross-fade exits; the jagged top-down bolt retired —
itself retired by beta13's bolt-zoom below). P2 — THE UNIFIED TILE LAW:
Ui.zenTile owns every button tile. P6 — THE ONE-MENU DEDUP: the QS
owns the browser-wide toggles + the library + AI + QR + the power
door; the SITE SHEET owns every per-site setting; the 3-DOT keeps only
this-page actions. VERIFIED: the full ladder + the
Robolectric suite + the signed APK in this session's release run.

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

**v1.4.37-beta10 — THE MAINTAINER'S FOUR-TASK ROUND** (the fortieth
session, 2026-12-10; full mechanics: test_v1437k.py the 102nd rung +
CHANGELOG [1.4.37-beta10]). Four field asks, every one inspected-first.
P1 — THE HOME-FOOTPRINT LAW: beta9's soft ring REVERSED (the 2dp
full-brightness stroke back in applyGlassGlyphs, the XML fallback 1.5dp)
and the badge's box shrunk to the home glyph's 26dp footprint (a 10dp
inset pair, painter + XML; the numeral 13sp / 11.5sp at "99+") — the
badge matches the bar marks' weight. P2 — THE ONE SURFACE MENU: the two
redundant settings menus (the 3-bar's surface sheet + the opera-style
hub) merged onto the one sheet — the Search pill opens the hub FOCUSED
(it is the searchable index now, never an intermediate menu), the
quick-toggle strip + the two cards stay, THREE LABELED GRIDS (Customize
/ Categories / Library) carry every tile from both menus de-duplicated
(the four Appearance-group tiles collapsed — they opened the same
screen), All-settings goes STRAIGHT to the deep tree, the quiet Exit
row re-homes the hub's exit door; launchStamped(Intent) carries the
satellite stamp for intent-bearing doors; the merged sheet rides
showSheetView = SwipeDismissLayout (closable by scrolling down, the
beta9 T3 law). P3 — THE THEME-ACCORDANCE LAW: ZenTokens.accent reads
the LIVE resolved accent (Fx.accent) + onAccent delegates to the
contrast-aware reader, and the halo's spark head + the lightning's core
DERIVE from the accent (blendARGB 0.62 toward white) — the whole zen
family follows the browser's theme (the Zen skin's look byte-identical;
the incognito violet untouched). P4 — THE ZEN ACTION SHEET
(Ui.actionSheet: glyph wells + the grouped inset card + the destructive
red tail + the filled primary row) re-homes the group/member/card menus
(handlers byte-identical; choiceSheet stays the picker family) and THE
NEW-TAB-IN-GROUP DOOR lands (two doors, one handler: the folder 3-dot's
primary + the group sheet's filled row; seeded, inserted after the
folder's last member, active, opened). DATED RE-POINTS: test_v1437j D/E
(the derived core + the reversed ring), test_v1437h E (the spark
derivation) + the grid-tier shape (the surface tiles renamed), v1414's
stamped settings door; the sweep repin_gates_1437k.py (70 files to
157/beta10). ENVIRONMENT: the sixth recycle ate the toolchain —
setup_toolchain.sh rebuilt it lossless (the checkout survived; the JDK
regrafted from the Debian debs, Gradle + SDK re-fetched). VERIFIED:
assembleDebug green on every problem; the full ladder + the Robolectric
suite + the signed APK in this session's release run.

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

**Plans / candidates for future versions (the beta13 edition, 2026-12-11):**
- THE LAUNCH LAW stays forever.
- THE BETA13 FIELD RE-TEST (the quick re-test list): the three-tile last
  line (the middle button's swap from the editor + from the edit-mode
  tile); the square-ish tiles on a real device (the wider geometry —
  no dead band on the right; the 60-70% window holding at fontScale
  1.3); the in-sheet grid editor (the Customize tile -> edit mode, the
  tap-remove, the 4-way drag reorder, Done); the fast-scroll fix (a
  FAST downward flick from MID-LIST on any menu — it must close every
  time); the colour row (the swatch a small dot, not a wide oval); the
  group sheet's swipe-to-delete (the undo snackbar, the count update,
  the last member emptying the sheet); the bolt-zoom animations (the
  bloom / the center bolt / the ember — the glyph rising from the
  screen's center); the skin-accordance pass on Aura + the other skins
  (the sheets, the tiles, the capsule + the bars in the skin's own
  hues).
- (carried) RE-UPLOAD the QR field photo (upload/IMG20261121144850.jpg)
  — the v1.4.35/36 gates' real-photo legs still SKIP environmental.
- (carried) The Tier-2 INLINE SLIDERS (a live-value badge + a
  tap-to-reset, the numeric rows like text zoom + the hibernate timer).
- (carried) The deep settings' search growing the per-ROW deep-links.
- (carried) The quick sheet's tile pool growing the per-site rows
  (site-specific toggles like JS/cookies may follow).
- (carried) The producer-transform + grounding-quota + popup-watchdog
  read-backs; the jlatexmath pack + the filter snapshot refresh stay
  the APK-size levers.


## License

GPL-3.0 — see [LICENSE](LICENSE).

Third-party components and their licenses: [THIRDPARTY.md](THIRDPARTY.md).
