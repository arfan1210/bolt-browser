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

**v1.4.37-beta9 — era row** (test_v1437j.py the 101st rung; the fifth
recycle ate the workspace, the toolchain survived on the persistent
share; the 100-rung ladder ALL GREEN): the TOP-BAR RELOAD/STOP (the
true cache-bypass hardReload), the SURFACE CARDS, THE SWIPE-DISMISS
LAW (SwipeDismissLayout on every zen sheet), the LIGHTNING UPGRADE,
THE AUTO-CLOSE LAW, the 4-LAYER MENU HIERARCHY

**v1.4.37-beta8 — era row** (test_v1437i.py the 100th rung): the bottom
bar re-shape (the inline strip retired, the numbered tabs badge), THE
UNIVERSAL ARC-PULSE, THE MOTION LAW (one speed pref scaling every
transition), THE SETTINGS OVERHAUL, six verified bug fixes + the
stock-dialog retirement; the ladder 99/99 + the 100th rung,
Robolectric 57/57, the signed APK 3,576,066 B.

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
2026-11-24 — era-compressed 2026-12-02; the six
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
dated gates).** The QR + app-era rows — the 4:3 stream + letterbox preview;
the dual-prior measured solve; the convergence retry; the swap nomination; the quarter-leg dense-dot codes;
the portrait-lock (display=0, zero-tap upright); the chooser opens a NEW TAB;
no black/white scroll strip; the door-matrix; `perf nav inj=`;
the passkey ceremony; the Web chip; the popups — ride their
gates; the beta24 acceptance list above owns the live rows.

**v1.4.37-beta25 (era row, compressed 2026-12-13)** — THE ORPHANED-WRAP
REPAIR + THE README SPLIT (the fifty-fourth-and-a-half session,
2026-12-12; full mechanics: test_v1445.py the 117th rung + CHANGELOG
[1.4.37-beta25]; versionCode 172): the add-to-home corpse (beta8's
stock-dialog retirement left the shortcut name field with TWO parents
— addShortcut() threw IllegalStateException inside a catch-all and died
SILENTLY, both doors dead for seventeen betas; the dead wrap went, the
ZEN sheet owns the field, AddHomeGateTest drives the REAL round-trip
RED-proven with exactly the two-parent exception) + the README split
(the short front page: features + Download up top; the full log in
MAINTAINER.md; 14 gates re-pointed, test_v1443's front-page @match pin
stays on README.md) + the beta24 tunnel round folded in (its commit
landed, its release did not). PUBLISHED on BOTH repos (SOURCE id
479562787 + RELEASES id 479562854, prerelease=true, the APK 2,546,448 B
live and byte-identical on download-backs, badge 172 / 1.4.37-beta25,
cert-verified bcd57eb4…8ae4; the 116-command ladder ALL GREEN incl.
test_v1445, Robolectric 75/75; /latest keeps 150/1.4.36). THE
PUBLISHER'S LESSON (a live catch): the release NAME must carry NO
inner double quotes — bash expands `\"` inside the variable into a RAW
quote that breaks the -d JSON ("Problems parsing JSON").

**v1.4.37-beta26 — THE WEB-KILLER ROUND** (the fifty-fifth session,
2026-12-13; full mechanics: test_v1446.py the 118th rung + CHANGELOG
[1.4.37-beta26]; versionCode 173, FIELD-FIRST pre-release on BOTH
repos, /latest keeps 150/1.4.36). P1 — THE STRICT-OPTION TRUTH (the
field report: "the new adblock now stop any search result from
loading"). THE CORPSE, REPRODUCED LIVE: the beta24/25 tunnel refused
EVERY CONNECT — google.com, github.com, facebook.com, superadblocktest
.com itself — a few seconds after launch (fail-open held the first
seconds; the timeline fits the engine's parse completing), every page
after died with "offline fail code=-1" and commit=0. THE METHOD (the
round's own law, worth keeping forever): drive the REAL compiled
FilterEngine + AhoCorasick over the REAL LIVE-DOWNLOADED lists on the
JVM (stub android/Prefs/Fx; the filters dir as builtin_<key>.txt
files; the same refuseFor question the tunnel asks) — the seven
defaults piped clean, but the field ran "all the filters" and the
CATALOG set (ublockprivacy live line 1964:
"*$strict3p,ipaddress=0.0.0.0,domain=~localhost|~127.0.0.1|…" — the
0-0-0-0-day localhost-API protection, uBO semantics: block third-party
requests RESOLVING to 0.0.0.0 except on localhost pages) degraded,
under the beta21-era "unknown option: ignore, keep rule" fallthrough,
into a CATCH-ALL .* REGEX with a deny-only domain list — every request
on every non-localhost page BLOCKED. THE STANDING LESSON (the third
corpse of this family — beta20's $app= allow-all, beta21's
$removeparam github.com, now $strict3p's web-killer): a rule naming a
world the engine cannot live in is SKIPPED, never approximated; the
unknown-option fallthrough is a corpse factory. THE FIX, two layers:
(a) THE STRICT-OPTION TRUTH — unknown option => skipRule (uBO's own
behavior); (b) THE BARE-STAR BLOCK GUARD — a BLOCK rule with a bare
"*" pattern and no domAllow dies at parse (no single list line can
ever block the whole web, whatever its options say). The same
fallthrough was degrading AdGuard's "||bing.com^$cookie=ABDEF" (a
cookie STRIP) into a whole-host bing block — both corpses die now.
THE BARS, re-measured over today's live lists on the REAL engine:
tunnel-root 92% (bar >= 88), full verdict 92% (bar >= 90) — the
strength holds; 3,474 dishonest rules skipped. THE NEGATIVE-SPACE
GATES (the forever-law, the reason this round's gates would have
caught the corpse): the fixture snapshots refreshed to TODAY's lists
+ the six CATALOG lists added as fixtures (the field's maximum state
— the gates only ever seeded the defaults); TestFilterSeed
.seedCatalog; TunnelBlockGateTest's third test drives the everyday web
(google.com, z.ai, github.com, superadblocktest.com, …) through
refuseFor over the all-thirteen set with every foreground — the
everyday web NEVER dies at the tunnel. P2 — THE COUNTER-TRUTH PARITY
(the field: "it still inverts images like news article thumbnails…
this thumbnail inversion was fixed in an older version so refer to
that" — the v1.4.27 picture>img era): the beta24 odd-count laws
exempted media under exactly ONE counter-inverted container; the news
masonry stacks TWO (a photo tile inside a photo card — the pin pass
stacked .__boltNI on .__boltNI, html x NI x NI = 3, the x-ray
thumbnail) and a FOURTH shape hid in the parity walk (a LIGHT tile on
a photo card takes the DK re-invert; media under html x NI x DK read
3). THE LAW (v1.4.27 generalized to the CHAIN): a counter never stacks
on a counter (inCounter walks the ancestors at both pin sites); the
parity walk knows NI (an NI element's children recurse at face value,
no DK on top); ancInv toggles on NI too; and a media leaf under TWO
counters gets the NEW .__boltMC counter-restore class (the CSS ladder
out-specifies every exemption) — a photo's pixels ALWAYS keep their
true colors, whatever the chain above. The parity probe
(scripts/dark_parity_probe.py — the REAL extracted darkSmartJs over a
news-site DOM, the v1.4.26-harness shape) pins it 14/14. P2b — THE SPA
ROUTE RE-DECIDE (the field: "the darkmode still does not force all
websites… like zai"): the per-document verdict froze dark-shell SPAs
at their first route (z.ai's dark shell read native-dark; the LIGHT
chat route never re-decided); a same-document url change now re-decides
through the bolt-aware darkSpaProbeJs ("skip" when Bolt's own
inversion is live — the probe cannot tell site-dark from bolt-dark;
no flash, no double-dark; else the honest verdict, light => invert).
P3 — THE STABLE IME SIGNAL (the field: "the bottom toolbar still does
not hide when typing"): the beta24 detector compared the root height
against the visible frame, but adjustResize resizes the WINDOW ITSELF
(h=1544 -> h=1054 in the field log), the post-resize pass read
kb=FALSE mid-IME and the bar popped back — the beta24 law NEVER
worked in the field. THE LAW: the RESIZE ITSELF is the signal — the
largest-seen-height high-water mark (reset per width; the legacy
visible-frame diff stays as the OR leg); keyboardOpen() rides the same
signal. P4 — THE VOICE ROUND: THE ENGINE CHOOSER (the field: "allow to
change/choose audio input type… bolt's built-in one or google or
their phone's built in one") — the voiceEngine pref (auto/bolt/google
/phone) + the four-row picker in the Voice input sheet + the overlay's
engine line names the choice (google = the quicksearchbox component
inside Bolt's card, falling to the plain service; phone = the OEM
service as shipped, online allowed); THE RESUME LAW (the field: "the
download of the voice model still fails every time", reproduced from
the sandbox: one un-resumed GET per file — the 20 MB decoder dies
mid-body over a weak link, everything fetched thrown away, ~11 MB
stuck forever; plus the hf-mirror leg answered 308, which
HttpURLConnection does NOT auto-follow — a silent dud mirror): every
file downloads in 2 MB RANGE CHUNKS (each its own connection; a stall
loses one chunk), bytes append to the .part AS THEY ARRIVE (the
resume point across attempts, mirrors and app restarts), redirects
302/303/307/308 followed MANUALLY with the Range carried across hops,
progress rides real bytes against the Content-Range total. VERIFIED
live from the sandbox: the 20 MB decoder lands in ten chunks (8.1 s),
the 308 walk works, the gzip small-file leg works. P5 — THE README
POINTER (the maintainer's ask: "refer in the readme that the main
history for reference has been moved to maintainer.md") — the
Documentation section names the move plainly. THE FIELD-FIRST GATE
(the honest bars for this round): THE WEB LOADS (google.com, github,
facebook, z.ai — the every-host refusal is DEAD; the diag line
"tunnel refuse host=" must only ever name AD hosts now), THE SCORE
(superadblocktest reads ~92 with all thirteen lists on — the honest
engine number), THE THUMBNAILS (news thumbnails keep their pixels
inside photo cards + photo tiles inside photo cards), THE z.AI DARK
(the chat route darkens after the shell), THE KEYBOARD (the bottom bar
actually hides now — type in the omnibox AND in page fields), THE
VOICE (the sheet's four engines; the download resumes — pull the
diag "voice dl" lines if anything still fails).

**Plans / candidates for future versions (the beta26 edition,
2026-12-13):**
- THE LAUNCH LAW stays forever.
- THE BETA26 FIELD RE-TEST (the acceptance list): THE WEB LOADS (the
  web-killer is dead — browse google/github/facebook/z.ai with all
  thirteen lists on; "tunnel refuse host=" must only name ad hosts),
  THE SCORE (superadblocktest ~92 with everything on; if it reads low,
  check Filter Lists — the strict-option law skips ~3.5k dishonest
  rules), THE THUMBNAILS (news sites: photo tiles inside photo cards
  keep their pixels), THE z.AI DARK (the chat route darkens after the
  dark shell), THE KEYBOARD (the bottom bar hides in BOTH typing
  shapes), THE VOICE (the engine picker + the resuming download —
  "Continue download" carries the .part forward).
- THE TUNNEL'S NEXT LEGS (carried): the on-page "why is this blocked?"
  row; the block-log surface for tunnel refusals; the metered-data
  guard on the first-run seven-list fetch.
- THE LIVE-LIST GATE (the round's own lesson, worth institutionalizing
  next time): a scheduled re-run of the negative-space bars against
  the LIVE lists (not just snapshots) — today's corpse came from list
  drift a frozen fixture cannot see; the JVM harness (the real engine
  + the stubbed android) is the shape.
- THE VOICE LADDER'S NEXT LEGS (carried): streaming partials; the
  find bar + the AI chat input as mic surfaces.
- THE BREAKTHROUGH QoL CANDIDATES (carried): the command palette,
  split view, ask-this-page, session rewind, the follow reader,
  prefetch-on-intent.
- (carried) THE uBO FOLLOW-UPS: the trusted-scriptlet family,
  json-prune; uBO's per-site SWITCHES pane.
- (carried) THE AUDIT'S REMAINING LOW ITEMS: DownloadEngine's
  per-attempt cleanup on thrown paths; the 2s warm-latch.


**THE PUBLISHED STATE (the beta26 addendum):** the pre-release is LIVE
on BOTH repos (SOURCE id 480023412 + RELEASES id 480023453, both
prerelease=true, the APK 2,547,700 B live, md5 c4e1d19334a77937c9aa
240fc01ae197 byte-identical on the download-backs AND the anonymous
live downloads on BOTH; /latest keeps serving 150/1.4.36 on BOTH; the
badge reads 173 / 1.4.37-beta26, cert-verified against the pinned
bcd57eb4…8ae4; sha256 2180dfd4…7161). The full verification: the
117-command ladder ALL GREEN (the 118th rung included — the runner
extracts release.sh's own gate block), the Robolectric suite 76/76
(negative-space leg + the refreshed-snapshot bars at 92/92), the
parity probe 14/14, the voice downloader verified LIVE from the
sandbox (the 20 MB decoder in ten 2 MB chunks, 8.1 s). The beta26 wip
bundle re-saved to download/ at the final head.

**v1.4.37-beta27 — THE POPUP-AD ROUND** (the fifty-sixth session,
2026-12-13; full mechanics: test_v1447.py the 119th rung + CHANGELOG
[1.4.37-beta27]; versionCode 174, FIELD-FIRST pre-release on BOTH
repos, /latest keeps 150/1.4.36). P1 — THE POPUP-AD GATE (the field:
"still it could not block pop up ads in the daily star website").
THE CORPSE: the parser skipRule'd every $popup option wholesale —
uBO's own popup-blocker family (2,761 rules in today's EasyList
alone) never parsed; an ad popup's only defense was the
OAuth-vs-ordinary classification that SHOWED the same-base shape (a
first-party ad URL read as a consent chain and rode a visible child)
and prompted for the rest. THE LAW: (a) THE POPUP BUCKET — $popup
rules live in their own bucket consulted ONLY by popupBlocked() (uBO
semantics: the rule matches the URL the popup is ABOUT TO OPEN,
scoped by the OPENER host through domain=; the rule never touches
the network path — the window dies, the page never does; popupOnly
skips them on the shared automaton); (b) THE POPUP-AD GATE in
BrowserActivity, consulted BEFORE any classification in both the
child's override hook and the onPageStarted belt-and-braces: an AD
popup (a $popup rule hit, or a target host the tunnel itself would
refuse) dies SILENTLY — no window, no tab, no prompt; the diag line
popup ad blocked host= rides the evidence law. $all joins both
worlds (every type + the popup shape). The Robolectric gate
(popup_laws_block_ad_popups_only) carries the separation witness
(getgx.net — a $popup-only host: popup-blocks while its requests
PIPE). P2 — THE HONEST OPTIONS (the field: "the adblock test score
84%, so could be improved further"): the strict-option law skipped
four families this engine CAN live in honestly — strict1p/strict3p
map EXACTLY to 1p/3p (uBO's strict variants differ only through
CNAME un-cloaking, which this engine judging by literal hostnames
never does); $important takes its uBO precedence (an important BLOCK
beats @@ exceptions, a small flat list consulted before the allow
bucket); $all = every type + popup; the negated $~type family opts
OUT of a type. 420 skipped rules now live (659,760 -> 660,180 over
today's lists); ~important and match-case keep skipping honestly.
THE BARS, re-measured live over TODAY's lists (the beta26 JVM method,
scripts/measure_beta27.py preserved in the session sandbox):
all-thirteen 95/95 (tunnel-root/full-verdict, 461/482), seven-default
92/92, CLEAN HOSTS 0 — the beta26 tree measures the same on today's
lists (list drift, not regression); the popup layer is the genuinely
new capability (8/10 popup networks die at the gate vs 0/10 on
beta26, everyday web 14/14 clean). P3 — THE DARK MASTER-SWITCH (the
field: "the dark mode to light mode switch don't properly take place
even after I restart bolt"): webDark() honors an EXPLICIT webDark key
over the skin forever, and every quick tile / Appearance toggle WRITES
that explicit key — the mode flip never re-aligned the web. THE LAW:
resetWebDarkOverride() rides every mode-flip site (Appearance chips,
the quick theme picker) — webDark() follows the skin again; a user
who wants dark-web-under-light-skin re-toggles it after the flip.
P4 — THE LIVE SWEEP (the field: "a lot of the changes don't take
place until browser refresh"): Fx.webGen (the web-pref generation)
+ a STATIC seen-mark in BrowserActivity (static so the mark survives
the recreate a mode flip itself triggers) + sweepWebPrefsAll() —
dark apply/clear (the honest probe chain / darkClearJs, no reload,
no flash) and textZoom re-apply for EVERY live tab; the quick webdark
tile sweeps directly (it used to reload ONLY the active tab); the
Appearance dark-web row and the font slider bump the channel. P5 —
THE PIXEL-TRUTH LOGO LAW (the field: "the google profile logo gets
inverted, review the inversion for logos png and svg and to do it
smartly"): monoOf's IMG half guessed by SHAPE and SIZE (a remote
avatar at 96x96 intrinsic read icon-asset) and a colorful un-vetoed
element RODE the inversion. THE LAW: (a) a 24x24 canvas sample
measures saturation directly — >= 8% saturated pixels = COLORFUL =
content, never inverted (budgeted 48/walk, cached per src in
window.__boltPixCache; an empty/tainted sample reads UNKNOWN, never
mono); (b) THE MARKER FALLBACK for tainted canvases
(googleusercontent / .jpg / .webp / avatar / profile / photo / logo
in src/alt/aria-label = content); (c) THE COLORFUL-NEVER-RIDES LAW:
mono is the ride's one and only ticket. The parity probe grows the
avatar/logo fixtures (THE GOOGLE AVATAR saturated, THE TAINTED
AVATAR, THE COLORFUL SVG LOGO, THE GRAY SVG ICON, THE PIXEL-GRAY
GLYPH, THE SMALL .JPG PHOTO) — 20/20 GREEN; the census grows pix=N.
P6 — THE VOICE 416-COMPLETION LAW (the field: "the voice engine
download does not fail now but it does never move up from 0%
downloaded"): THE CORPSE, verified live from the sandbox — the
moonshine encoder's true size is EXACTLY 7,937,661 bytes; the
field's .part already held the whole file, but the mirror answered
the big-body ranges with NO total, the loop kept asking, the server
answered 416 (a range at the file end is unsatisfiable) and
fetchChunk read it as a failure — 24 attempts of "short at=7937661/
0" on a COMPLETE file, progress pinned at 0% (percent only fired
with a known total). THE LAWS: the COMPLETE sentinel (a 416 on a
from>0 range, its Content-Range naming the truth when carried); the
ONE-BYTE TOTAL PROBE (Range: bytes=0-0 reads Content-Range bytes
0-0/TOTAL — verified live on both mirrors, the 308/302 walk
included); THE MOVING BAR (progress rides real bytes under an
unknown total, at-least-floor scaling capped at 99); THE HONEST
TOTAL (a gzip body's Content-Length is the COMPRESSED length and
never feeds the total — a truncated body could pass its floor).
THE FIELD-FIRST GATE (the honest bars for this round): THE POPUPS
(the Daily Star and its kin — pop-up ads die before they open; pull
the diag popup ad blocked host= lines), THE SCORE (superadblocktest
with all thirteen lists on reads the engine's bars, 95/95 measured
live), THE SWITCH (dark -> light takes EVERY open page light; the
sweep runs on return, a restart re-reads the fresh mode), THE LOGO
(the Google profile avatar keeps its pixels; colored SVG logos keep
their colors; the dark icons census line grows pix=N), THE VOICE
(the download moves on real percent and finishes; the voice dl diag
never reads a stuck at=N/0 ladder again).

**Plans / candidates for future versions (the beta27 edition,
2026-12-13):**
- THE LAUNCH LAW stays forever.
- THE BETA27 FIELD RE-TEST (the acceptance list): THE POPUPS (the
  Daily Star: pop-up ads die before they open — pull the diag popup
  ad blocked host= lines), THE SCORE (superadblocktest ~95 with all
  thirteen lists on), THE SWITCH (dark -> light in Appearance takes
  every open page light, even after a restart), THE LOGO (the Google
  avatar keeps its pixels in dark mode; pix=N rides the census), THE
  VOICE (the download moves and finishes — no stuck at=N/0 ladder).
- THE POPUP GATE'S NEXT LEGS (carried): the popup-block counter
  surface (a blocked-ads toast/row for popups); the "why is this
  blocked?" row extending to popup kills; a per-site popup-always
  already exists (popupAllow) — the ad gate must respect it in the
  field re-test (it consults the site prefs' noAds/adblock gates
  today; popupAllow overrides are for ordinary popups, which keep
  the prompt path).
- THE LIVE-LIST GATE (carried from beta26 — now half-institution-
  alized): the measure_beta27.py JVM harness (the real engine +
  stubbed android over the LIVE downloaded lists) should ride a
  scheduled re-run; today's re-measure caught the list-drift truth
  (92 -> 95 on both trees — the bars move with the lists, the
  negative space holds).
- THE DARK-LOGO LONG TAIL (carried): the pixel law covers same-
  origin + CORS-friendly images and the marker fallback covers the
  tainted tails (googleusercontent, jpg/webp, avatar/logo names);
  the gap left: tainted canvases with NO marker (an unlabeled
  colorful cross-origin logo) — the deferred re-eval + the CSS-law
  family may need a leg there if the field still reports one.
- THE VOICE LADDER'S NEXT LEGS (carried): streaming partials; the
  find bar + the AI chat input as mic surfaces.
- THE BREAKTHROUGH QoL CANDIDATES (carried): the command palette,
  split view, ask-this-page, session rewind, the follow reader,
  prefetch-on-intent.
- (carried) THE uBO FOLLOW-UPS: the trusted-scriptlet family,
  json-prune; uBO's per-site SWITCHES pane; $csp (the interceptor
  CAN rewrite response headers for documents — a real uBO feature
  the score probes may read).
- (carried) THE AUDIT'S REMAINING LOW ITEMS: DownloadEngine's
  per-attempt cleanup on thrown paths; the 2s warm-latch.
