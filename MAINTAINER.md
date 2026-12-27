# Bolt Browser — the detailed reference (maintainer log)

This file is the project's full engineering history and standing laws —
the future-reference edition split from the front page in v1.4.37-beta25
(the front `README.md` stays short: features, install, links). Read top
to bottom; the newest learnings are last. The per-version gates
(`scripts/test_v*.py`, run in order by `scripts/release.sh`) and
`CHANGELOG.md` carry the per-release mechanics.

**SIZE POLICY (updated 2026-12-27, the beta84 hygiene round — SUPERSEDES
the 2026-12-15 uncapped policy; that policy is preserved in the archive):**
MAINTAINER.md is the AI-only deep reference (casual users read the short
front README.md) — now the LIVE reference: the standing laws, the
preservation list, the headroom audit, the round index and the live-era
records (the CI cutover + the GitHub-built betas). The FULL pre-CI
history rides MAINTAINER-ARCHIVE.md verbatim (same repo, same PAT) —
nothing is lost, it MOVES. The live file stays lean; a round that grows
it past ~60 KB moves its oldest live record into the archive. The front
README.md stays short for users.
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

## THE BRAINS + HANDS WORKFLOW (standing law, 2026-12-15)

Two agents, one pipeline. The maintainer routes each prompt by naming its
owner ("for Qwen" / "for zai"); these roles are the default when unnamed.

- **Qwen = BRAIN** (diagnosis + planning): full repo read via the PAT,
  static + live-web analysis; writes the fix plan, gate intent, diag specs.
  Does NOT build/sign/publish.
- **zai = HANDS** (build + sign + publish): owns toolchain + keystore +
  device runs; executes the brief, signs with the pinned key, dual-publishes.
- **CRITICAL REVIEW, NOT BLIND FOLLOW:** zai verifies EVERY brain claim
  against live code + a real run (ground truth). Where the brain is wrong or
  a hypothesis dies on device, zai says so WITH EVIDENCE, does it the better
  way, and reports the disagreement back.
- **DIAGNOSTICS-FIRST:** every fix ships with the diag that PROVES it or
  NAMES the next corpse (privacy-safe: base domains/hashes/counts/timings,
  never raw URLs/keys/passwords/cookies/keystrokes; the SAME DevLog the user
  exports). A fix without its proving diag is INCOMPLETE.
- **ONE beta per round:** finish -> publish -> handback; never stack
  unverified rounds.
- **HANDBACK = COMMIT, DON'T CHAT:** zai pushes to wip/vNNNN the CHANGELOG
  field-reconciliation (each issue -> PROVEN FIXED / STILL OPEN / REFUTED +
  deciding diag) + MAINTAINER learnings/disagreements/next plan. Qwen reads
  it via the PAT (no copy-paste). The DEVICE LOG is the user's to export and
  send Qwen directly (the app never uploads logs — privacy law).
- All other laws (wip-only, anti-recycle, gates, pinned key, dual-publish,
  TOKEN LAW) bind both agents. MAINTAINER.md size is UNCAPPED (AI-only deep
  reference, keep full history); the front README.md stays short for users.


## THE SIGNING INVARIANTS (standing; extracted from the old
development-notes intro by the beta84 compression)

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

## THE SECRET LAW (hardened 2026-12-16 — the maintainer's explicit order
after the beta38/39 password slip; supersedes/extends the TOKEN LAW)

The password is KEPT (no rotation) per the maintainer; the keystore FILE
never left the repo, so exposure stayed bounded to a password without its
keystore. The gate below prevents a recurrence. The cert fingerprint is
the invariant; a store-password rotation keeps it.

SECRET CLASSES: GitHub PAT/token; keystore store+key passwords; keystore
file bytes/base64; private-key blocks; any credential.

ONLY HOMES: gitignored local.properties; BOLT_*/GHTOKEN env at RUN TIME;
the OFFLINE Bolt-Keystore-Password.txt + Bolt Signing Backup. NEVER: any
tracked file (MAINTAINER/CHANGELOG/gates/release bodies/commit messages),
any Diag/toast/log/export, any remote URL, any bundle/patch.

THE PRE-PUSH SECRET GATE (hard, automated, EVERY push incl docs-only):
scripts/secret_scan.py (NEW) scans ALL tracked files + the staged diff +
the commit message + the release body for: the literal current AND old
store passwords; github_pat_/ghp_/gho_ shapes; storePassword/keyPassword
assignments carrying a value; PKCS12/base64 keystore magic (long MII…
base64 / 0x3082); -----BEGIN … PRIVATE KEY-----. ZERO hits or the push
DIES. Wired into release.sh step 0 AND every git push (pre-push hook or
the push wrapper). Pinned by test_v1460.

THE NARRATIVE LAW: reference secrets ONLY by POINTER (the offline file's
name, the pinned cert fingerprint), NEVER by value. A keytool-verification
note names the fingerprint + WHICH offline file opens the store — never
the password string. (The beta38/39 corpse: a keytool note pasted the
working password into MAINTAINER twice.)

THE HISTORY LAW: a secret that lands in a public repo compromises HISTORY,
not just HEAD: scrub HEAD AND rotate AND purge history; a HEAD-scrub alone
is insufficient. (This round the maintainer chose to KEEP the password
because the keystore FILE never left the repo; the gate prevents
recurrence.)

THE DIAG SECRET LAW: extends NO-SECRET-DIAG — the exported DevLog must
never carry passwords, keys, cookies, raw URLs or query text.


## THE LOOP LAW — 2026-12-23 (the owner's STANDING WORKFLOW DIRECTIVE: ALL future repo work, BRAIN and HANDS — effective immediately, beta66 onward)

(The owner's 12-23 directive, spelling normalized, otherwise his words:

"Follow the loop architecture. At first think deeply in steps to produce
a plan and possible outcome, then produce a result by going through the
relevant sources and following the prompt. Don't give me the result yet.
Review your produced outcome against the sources and my prompt again.
Re-review for errors, failure to meet the prompt conditions, flaw in
planning stage etc. then edit your response to regenerate. Follow this
cycle multiple times repeatedly until no more errors or flaws are being
discovered for 3 consecutive reviews. Then give me the final output."

THE LAW, binding Qwen/BRAIN and especially zai/HANDS:
1. PLAN FIRST — think deeply in steps; the plan + the possible outcomes
   exist BEFORE any result is produced.
2. PRODUCE FROM SOURCES — the result is built by going through the
   RELEVANT SOURCES (the live tree, MAINTAINER, HANDBACK, the field log,
   the owner's prompt) — never from memory alone. The cautionary case:
   the beta65 brief's "186B marker" premise, refuted by the live tree
   (the full sheet had ridden docstart since beta47) — a memory-first
   premise the loop's source review exists to catch.
3. REVIEW BEFORE OUTPUT — review the produced outcome against the
   sources AND the prompt; re-review for errors, unmet prompt conditions,
   planning-stage flaws; edit and regenerate.
4. TERMINATION — repeat the cycle until THREE CONSECUTIVE reviews
   discover no new errors or flaws. Only then is the output final.
5. SCOPE — every deliverable: the brain's briefs and replies; zai's
   CHANGELOG, P1, P2, probes, re-points, sweeps, the release pipeline,
   and the HANDBACK. For zai the loop runs BEFORE every push and BEFORE
   the release — the compile leg and the ladder are loop EVIDENCE, never
   substitutes for the review.
6. THE PROMPT LAW — EVERY prompt the brain writes for zai MUST carry the
   loop reminder (the verbatim block or a pointer to this law). A zai
   prompt without the loop reminder is a DEFECTIVE prompt; the brain
   re-issues it before the owner pastes it.
7. THE PAPER TRAIL — the HANDBACK names what the loop's reviews caught
   and fixed (alongside the §6 disagreements); the brain's replies name
   material self-corrections (the beta66 brief's refuted-premise
   correction is the precedent). A silent fix is a lost lesson.
)


## THE PRESERVATION LIST (standing since the beta83 gate; beta84 writes
it down as a section)

Every round must NOT revert these shipped laws — the current round's gate
pins each, the era rungs pin their own:

- the Native/Classic dark engine split + the dark-engine family
  (beta46-66 era; the E2 read validated the native lever)
- diagInstrument (the Diag coverage-map + evidence lines, beta36/37)
- completed-bar guard + consult fast-path + content-integrity + the diet
  diagnostics + the adblock consult fix (beta69/78/79)
- YT mobile rewrite + the redirect-chain collapse (beta76/77)
- SERP preconnect + the edge-tap fix (beta75)
- THE SHIELD PILL (ShieldLevelControl, beta82)
- the swipe list-order + the fresh-install defaults (beta82)
- THE BATCH SELECTION + the per-site manage lists + the download-cap
  retirement (beta83)
- THE PRESS FEEDBACK (PressFx, observe-only + the clobber law, beta83)
- THE NOTIFICATION MONOCHROME SET (ic_notif_*, beta84)
- the About nine-line law + the scattered changelog-array diet (the 18
  unpinned entries out; the era pins re-pointed to [63..73]) (beta84)

The element picker rides GPT/feat (the hands never touch it); the merged
visual layer is done (untouched).

## THE TAP-REGISTRATION CLOSURE (beta84, roadmap #5 — recorded, no blind fix)

The named residual classes: the keyboard-open click miss (REPAIRED at
beta74 — the kb-open el.click leg, its rung pins it) and the YT www->m
redirect-chain tap delay (REPAIRED at beta77 — the chain collapse + the
mobile rewrite, their rungs pin them). The owner's latest field report
(the beta82 report this round's brief carries) names NO new tap residual
— its whole content is the media-notification report beta84 fixes. The
synth/drop probes stay live (diet-gated). CLOSURE RECORDED: the residual
is covered by the shipped repairs. If the field names a fresh tap corpse
after beta84, it is a NEW class — its own probe first, then the anchored
fix; never a blind re-fix of a covered class.

## THE SIZE-HEADROOM AUDIT + THE OWNER DECISION POINTS (beta84, roadmap #5)

THE LAW: the base APK stays under 3,000,000 B; every build's log prints
the HEADROOM line (the workflow's size step + release.sh's mirror). The
beta84 diet — the 28,783 B scattered array trim — moves the headroom
from 63,897 B into the ~90 KB class; the CI's headroom line reports the
exact figure each build.

THE MEASURED AUDIT (beta83's shipped APK, the honest map — every lever
inspected): classes.dex 2,991,684 B raw / 1,440,463 B stored (R8 minify +
resource shrinking already on); resources.arsc 580,788 B (stored
uncompressed; no locale pool exists — values/ is single-locale, so a
resConfigs diet frees nothing; the pool is the arena's resource table, a
preserved visual round); the 4-ABI libimage_processing_util_jni.so
132,208 B stored (x86_64 46,200 + x86 35,372 + arm64-v8a 28,944 +
armeabi-v7a 21,692 — CameraX's image processing lib); the jlm core font
pack + descriptors (the v1.4.25 offline-math rebuy law);
assets/filters/peterlowe.txt 24,369 B stored (the builtin-list law);
webauthn_compat.js 16,208 B stored (the compat shim + its selftest gate);
the 7 UI TTFs in res/font (the beta80 subset set, the visual round's
typefaces). THE ABOUT ARRAY: a PINNED HISTORY STRUCTURE — 73 of 107
entries content-pinned by their era rungs, the 71 index pins at
[80..90]. The beta84 contiguous mid-region trim (~85 KB) was REFUTED by
the ladder's own local differential (50 era rungs went PASS->FAIL); the
diet that shipped: the 18 UNPINNED entries above the pin zone — 28,783 B
of raw string-pool text out of the arsc (arsc-stored 1:1), the pin zone
shifting -18 to [63..73] content-identical. The array's remaining ~76 KB
is pinned; the "array retirement" (re-pointing every era pin onto
CHANGELOG.md, then trimming) is the named FUTURE diet round — owner-
scoped, ~50 rungs' pins move.

OWNER DECISION POINTS (recorded; neither is done without the explicit
grant — the standing pattern: the hands record, the owner decides):

1. THE .so ABI SET: restricting the universal APK to the arm ABIs
   (arm64-v8a + armeabi-v7a) reclaims 81,572 B stored — the ONE real
   size lever left. FENCED by the v1.3.73 universal-APK law (no
   abiFilters; that law was written when the app carried no native code
   at all — CameraX brought the 4-ABI set). The x86/x86_64 pair serves
   emulators only. An owner grant flips the law; until then the honest
   diet answer is: no other safe diet exists on this tree. The next
   size-bearing round (the element picker or the OfflinePages batch)
   resolves this FIRST.
2. THE GIT-HISTORY PURGE: the legacy-password literal at c8cf8a0
   (bounded: the keystore FILE never left the offline copies; HEAD was
   scrubbed at f9cf117a). Default: ACCEPT the bounded exposure; a purge
   + force-push (with tag re-pointing on BOTH repos) happens only on the
   owner's EXPLICIT grant. If it ever happens, the SECRET LAW's history
   clause governs the full scrub-and-rotate ceremony.

## Development notes (maintainer log)

The running context for anyone (or any AI session) picking the
project up cold. THE FULL LOG (2026-11 through the pre-CI era)
rides MAINTAINER-ARCHIVE.md — the round index below maps it.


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


### THE ROUND INDEX (one line per record; the full bodies ride
MAINTAINER-ARCHIVE.md; the live era below stays verbatim)

- Development notes (maintainer log)
- THE beta40 HANDBACK (2026-12-16 — THE SECRET-GATE + MEMORY-KILL +
- THE SECRET LAW (hardened 2026-12-16 — the maintainer's explicit order
- The beta40 plan (2026-12-16 — the brain's beta39 field reconciliation;
- THE beta41 HANDBACK (2026-12-16 — THE RENDERER-SCHEME LEAK'S COMPLETION
- THE beta42 HANDBACK (2026-12-16 — THE DARK-CANVAS ROUND; versionCode
- THE beta43 HANDBACK (2026-12-16 — THE DARK-MODE-STICKS ROUND;
- THE beta44 HANDBACK (2026-12-16 — THE DARK-ENGINE POLISH ROUND;
- THE beta45 HANDBACK (2026-12-17 — THE THEME-STATE ROUND; versionCode
- THE beta46 HANDBACK (2026-12-17 — THE PRESENCE-vs-PAINT ROUND; versionCo…
- v1.4.37-beta47 (2026-12-18) — THE DARK-FIRST PAINT + CONTENT-PRESERVE
- v1.4.37-beta48 (2026-12-18) — THE NATIVE-DARK DETECTION + FULLSCREEN
- BRAIN REVIEW — 2026-12-18 (post-beta48): the stale-brief correction, the…
- BRAIN REVIEW + beta49 BRIEF — 2026-12-18 (post-beta48 field test): the b…
- v1.4.37-beta49 (2026-12-18) — THE BRAND-LOGO RASTER-DATA ROUND (the
- BRAIN REVIEW + beta50 BRIEF — 2026-12-18 (post-beta49 field test): the Y…
- beta50 — 2026-12-18: THE YOUTUBE RED-SVG RESIDUE ROUND (vc197) — the
- BRAIN REVIEW — 2026-12-18 (post-beta50 field test): colors ACCEPT; the S…
- BRAIN REVIEW + beta51 BRIEF — 2026-12-18 (post-beta50 re-test): the SVG-…
- beta51 — 2026-12-18: THE VECTOR-FIRST SVG ROUND (vc198) — the
- BRAIN REVIEW + beta52 BRIEF — 2026-12-19 (post-beta51): the inline-SVG c…
- THE beta52 HANDBACK (2026-12-19 — THE INLINE-SVG CHILD-FILL ROUND: the
- beta53 BRIEF — 2026-12-19 (the brain's, carried by the HANDS round
- THE beta53 HANDBACK (2026-12-19 — THE VERDICT-CAP WIDENING ROUND:
- BRAIN REVIEW + beta54 BRIEF — 2026-12-19 (post-beta53): the ROOT-PAINT d…
- beta54 — 2026-12-19: THE UNIVERSAL VIVID-CHILD VETO ROUND (vc201) — the …
- BRAIN REVIEW + beta55 BRIEF — 2026-12-19 (post-beta54): classification F…
- BRAIN REVIEW + beta56 BRIEF — 2026-12-20 (post-beta55): the VERDICT must…
- BRAIN REVIEW + beta57 BRIEF — 2026-12-20 (post-beta56): the PRE-THEME RA…
- v1.4.37-beta57 (2026-12-20) — THE PRE-THEME-RACE ROUND: settle before de…
- BRAIN REVIEW + beta58 BRIEF — 2026-12-21 (post-beta57): chess.com is CAC…
- v1.4.37-beta58 (2026-12-21) — THE APPLIED-THEME CONSULT ROUND: the verdi…
- BRAIN REVIEW + beta59 BRIEF — 2026-12-21 (post-beta58): dark STABILITY (…
- HANDS — v1.4.37-beta59 SHIPPED (2026-12-21): dark stability + grey depth…
- BRAIN REVIEW + beta60 BRIEF — 2026-12-21 (post-beta59): kill the white-b…
- v1.4.37-beta60 SHIPPED — 2026-12-21 (zai/hands' round entry; the full ve…
- BRAIN REVIEW + beta61 BRIEF — 2026-12-21 (post-beta60): THE TC DOC-ANCHO…
- BRAIN beta61 ADDENDUM — 2026-12-21 (the owner's 19:45–19:54 beta60 field…
- HANDS ROUND RECORD — v1.4.37-beta61 (2026-12-21, zai): THE TC DOC-ANCHOR…
- BRAIN beta62 BRIEF — 2026-12-21 (the owner's 21:53 beta61 field log): TH…
- BRAIN beta62 BRIEF (REVISED) — 2026-12-21 (the owner's 22:00 crash log):…
- HANDS ROUND RECORD — v1.4.37-beta62 (2026-12-22, zai): THE WEIGHT ROUND …
- BRAIN beta63 BRIEF — 2026-12-22 (the owner's 09:31 beta62 field log): TH…
- HANDS ROUND RECORD — v1.4.37-beta63 (THE PRESET ROUND, executed 2026-12-…
- BRAIN beta63 BRIEF — 2026-12-22 (focused): THE HONEST ASSESSMENT — Via g…
- BRAIN beta64 BRIEF — 2026-12-22 (the owner's 13:16 beta63 field log): MA…
- HANDS ROUND RECORD — v1.4.37-beta64 (MAKE FAST ACTUALLY FAST + SMOOTH CH…
- BRAIN beta65 BRIEF — 2026-12-22 (the owner's 23:14 beta64 field log): TH…
- THE beta65 HANDS' ROUND RECORD (2026-12-23, zai — THE CLEVER-WORKAROUND …
- BRAIN beta66 BRIEF — 2026-12-23 (the owner's 12:09 beta65 field log): TH…
- THE LOOP LAW — 2026-12-23 (the owner's STANDING WORKFLOW DIRECTIVE: ALL …
- THE beta66 HANDS' ROUND RECORD (2026-12-23, zai — THE REGRESSION-RECOVER…
- BRAIN beta67 BRIEF — 2026-12-23 (the owner's 16:35 beta66 field log): TH…
- HANDS beta67 RECORD — 2026-12-23 (THE EFFICIENCY ROUND delivered; v1.4.3…
- BRAIN beta68 BRIEF — 2026-12-23 (the owner's 18:43 beta67 field log): TH…
- HANDS beta68 RECORD — 2026-12-23 (THE REAL-IMPACT MEASUREMENT ROUND deli…
- BRAIN beta69 BRIEF — 2026-12-24 (the owner's 08:02 beta68 field log): TH…
- BRAIN beta70 BRIEF — 2026-12-24 (THE INSTANT-LOAD ROUND — carried by the
- THE beta70 HANDS' ROUND RECORD (2026-12-24, zai — THE INSTANT-LOAD
- BRAIN beta70 VERIFY — 2026-12-24 (the post-publish audit: the brain read…
- OWNER beta70 FIELD LOG — 2026-12-24 (the verdict: 59 s vs Via 30 s; the …
- BRAIN beta71 BRIEF — 2026-12-24 (THE LOAD-INDICATOR ROBUSTNESS ROUND — v…
- THE beta71 HANDS' ROUND RECORD (2026-12-24, zai — THE LOAD-INDICATOR
- OWNER beta71 FIELD LOG — 2026-12-24 (vc218 LIVE; the verdict: ~60 s vs V…
- BRAIN beta71 ANALYSIS — 2026-12-24 (the honest finding: the per-site met…
- OWNER beta71 LIGHT-MODE FIELD LOG — 2026-12-24 (the dark-off isolator: B…
- BRAIN beta71 LIGHT-MODE ANALYSIS — 2026-12-24 (the dark engine is ALREAD…
- OWNER beta71 E2 FIELD LOG — 2026-12-24 (the E2 gate PASSED; the complain…
- BRAIN beta72 BRIEF — 2026-12-24 (THE TOUCH-RESPONSIVENESS + E2-PROMOTION…
- OWNER beta71 LIGHT-MODE FIELD LOG — 2026-12-24 (dark OFF in both: Bolt 4…
- BRAIN beta72 BRIEF — 2026-12-24 (THE TOUCH-RESPONSIVENESS + E2-PROMOTION…
- OWNER beta71 E2-DEVICE-READ FIELD LOG — 2026-12-24 (THE NATIVE-DARK VALI…
- BRAIN beta72 BRIEF — 2026-12-24 (THE NATIVE-DARK PROMOTION + THE TOUCH-D…
- THE beta72 HANDS' ROUND RECORD (2026-12-24, zai — THE NATIVE-DARK
- OWNER beta72 FIELD LOG — 2026-12-24 (vc219 LIVE; times 15.66 / 9.32 / 14…
- BRAIN beta72 ANALYSIS — 2026-12-24 (the E2 promotion is CORRECT — no cod…
- BRAIN beta73 BRIEF — 2026-12-24 (THE TOUCH-CLICK REGISTRATION PINPOINT +…
- THE beta73 HANDS' ROUND RECORD (2026-12-24, zai — THE TOUCH-CLICK
- OWNER beta73 HEAD-TO-HEAD — 2026-12-25 (vc220 LIVE; Bolt 12.55 / 9.47 / …
- BRAIN beta73 ANALYSIS — 2026-12-25 (first paint is competitive; the gap …
- BRAIN beta74 BRIEF — 2026-12-25 (THE KEYBOARD-OPEN CLICK FIX + THE TAIL-…
- THE beta74 HANDS' ROUND RECORD (2026-12-25, zai — THE KEYBOARD-OPEN
- OWNER beta73/beta74 FIELD LOG — 2026-12-25 (scores 16.29 / 10.01 / 19.71…
- BRAIN beta74 ANALYSIS — 2026-12-25 (the edgeNav consumes edge-band TAPS;…
- BRAIN beta75 BRIEF — 2026-12-25 (THE EDGE-NAV TAP FIX + THE REDIRECT-BAR…
- THE beta75 HANDS' ROUND RECORD (2026-12-25, zai — THE EDGE-NAV TAP FIX +…
- OWNER beta75 FIELD LOG — 2026-12-25 (scores 18.30 / 15.79 / 14.32; missi…
- BRAIN beta75 ANALYSIS — 2026-12-25 (the load event waits on a hanging al…
- BRAIN beta76 BRIEF — 2026-12-25 (THE HANGING-RESOURCE LOAD-EVENT FIX + T…
- OWNER beta76 FIELD LOG — 2026-12-25 (scores 12.33 / 13.91 / 13.45 — IMPR…
- BRAIN beta76 ANALYSIS — 2026-12-25 (the double-progression is the bar WI…
- BRAIN beta77 BRIEF — 2026-12-25 (THE MONOTONIC REDIRECT-BAR FIX + THE TA…
- OWNER beta76 FIELD LOG — 2026-12-25 (scores 12.33 / 13.91 / 13.45 — Dhak…
- BRAIN beta76 ANALYSIS — 2026-12-25 (the double-load AND the perceived ta…
- BRAIN beta77 BRIEF — 2026-12-25 (THE REDIRECT-CHAIN COLLAPSE — vc224 / 1…
- THE beta77 HANDS' ROUND RECORD (2026-12-25, zai — THE MONOTONIC REDIRECT…
- OWNER beta77 FIELD LOG — 2026-12-25 (scores 16.47 / 14.67 / 22.16; THE A…
- BRAIN beta77 ANALYSIS — 2026-12-25 (THE BRAIN SELF-CORRECTION: the beta7…
- BRAIN beta78 BRIEF — 2026-12-25 (THE CONTENT-CUT REVERT + THE CONTENT-IN…
- HANDS ROUND RECORD — v1.4.37-beta78 (2026-12-25, zai — THE CONTENT-CUT R…
- OWNER beta78 FIELD LOG — 2026-12-25 (scores 15.14 / 15.62 / 16.35; the d…
- BRAIN beta78 ANALYSIS — 2026-12-25 (the FINAL perf round: the double-bar…
- BRAIN beta79 BRIEF — 2026-12-25 (THE FINAL PERF ROUND: THE DOUBLE-BAR ux…
- THE beta79 HANDS' ROUND RECORD (2026-12-26, zai — THE FINAL PERF ROUND: …
- OWNER ARENA VISUAL-MERGE REQUEST — 2026-12-25 (the perf saga CLOSED: spe…
- THE beta80 HANDS' ROUND RECORD (2026-12-26, zai — THE ARENA VISUAL MERGE…

---

## THE BETA82 ROUND RECORD (2026-12-26, zai — THE SHIELD SEGMENTED-PILL + THE TAB-SWIPE LIST-ORDER + THE FRESH-INSTALL DEFAULTS; v1.4.37-beta82 vc229 LIVE, the SECOND GitHub-built beta — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy; its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA83 ROUND RECORD (2026-12-26, zai — THE UNIVERSAL PRESS RESTORE + THE SHARED BATCH/MULTI-SELECT + THE DOWNLOAD CAPS RETIRED + THE PER-SITE DESKTOP MANAGER; v1.4.37-beta83 vc230 LIVE, the THIRD GitHub-built beta — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy (the beta87 P3 round's own application); its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA84 ROUND RECORD (2026-12-27, zai — THE MEDIA-NOTIFICATION FIX + #3 THE HYGIENE ROUND + #5 THE OPEN ITEMS; v1.4.37-beta84 vc231 LIVE, the FOURTH GitHub-built beta — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy (the beta88 P3 round's own application); its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA85 ROUND RECORD (2026-12-27, zai — THE feat->wip TRUE 3-WAY MERGE + THE TACTILE SHIELD SLIDER + THE STAY-OPEN COMMIT + THE STABLE-ONLY ABOUT ARRAY; v1.4.37-beta85 vc232, the FIFTH GitHub-built beta — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy (the beta89 P3 round's own application); its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA86 ROUND RECORD (2026-12-27, zai — THE IRON-OUT ROUND part 1: STABILITY + CORRECTNESS — the preset live-apply, the monotonic explicit tiers + ultra=uBlock-full, the ultra player guard, the first-frame full-ready, the home-blank phoenix fix; v1.4.37-beta86 vc233, the SIXTH GitHub-built beta — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy; its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA87 ROUND RECORD (2026-12-27, zai — THE ADBLOCK ENGINE PERF + LIVE-APPLY ROUND: the catalog scoped to the top tier, the core wave, the 5 s fullwait retired, the preset gen bump; v1.4.37-beta87 vc234 LIVE, the SEVENTH GitHub-built beta)

**PUBLISHED**: SOURCE 499434463 + RELEASES 499434558 (prerelease=true BOTH), APK 2,875,763 B under the 3,000,000 B law (HEADROOM 124,237 B — the runner's own line), the asset Bolt-v1.4.37-beta87.apk sha256 6e62cd2e05fa73c091d16152e29a6d792f1eab89a92e7905150b847ea3a85585 IDENTICAL on both repos' download-backs (this session's independent download-back — the beta88 round's PART T verify, both APKs byte-identical), the signer cert PINNED on BOTH downloaded-back APKs (apksigner: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT); /latest keeps v1.4.36 on BOTH; main UNMOVED (bolt-browser 3db44398; the releases repo's own main c87a9d2a). THE GREEN RUN 52095139335 at the tag v1.4.37-beta87 = the head ae3a75b7 — ONE run, ZERO corpses this round (the beta87 P2b's two ladder catches rode the tag): cert pins FIRST (the file hash + the keytool cert + the apksigner cert on the final APK), GATE SLICE [1..186] ALL GREEN (rung #180 = test_v1508), ROBOLECTRIC TALLY 98/0/0/3, the live-version guard OK ("live v1.4.36 < releasing v1.4.37-beta87"), the /latest law OK, the runner's own download-backs OK (md5 0d7a40c502a04284da7be98b19684c5a both repos), the secret gate CLEAN.

**THE ROUND** (the owner's task book of 2026-12-27, base beta86 vc233 — the beta86 roadmap's feel half moves to beta88; the owner redirected beta87 to the engine perf): (D1) CATALOG NOT EVERY TIER — the DOWNLOAD_CATALOG rows parse ONLY under ultra/ublock (derived) or an explicit custom-tier opt-in; balanced/strong/fast parse NONE (the beta64 "rides in Balanced+" half RETIRED, dated — it rode the owner's opted-in 306K-rule pair into every bounded tier, so strong parsed ~673K rules / the 10 s class / the 333MB-PSS read while its own built-ins are ~367K; the fixtures measured adguardbase 33,955 + hageziult 272,457 net). (D2) THE CORE WAVE + THE FULLWAIT RETIREMENT (the owner's order verbatim) — at every protection tier the light stage carries EASYLIST + AGMOBILE (wave 1 == the FAST_SET, fast4 + easylist = 70,737 net + ~24K cosmetic selectors; the core parses at process start, off the main thread, the ~1 s class); the 5 s fullwait block DELETED (the awaitFullReady method retired with both call sites); the first-doc CORE wait 1200 -> 1800 ms; the first-doc kick STAYS non-blocking ("THE KICK OUTLIVES ITS WAIT"); the honest one-shot non-blocking "filters asyncfull ... pending=1" line replaces the block; the pageCss bridge paces the CORE (400 ms). (D3) LIVE-APPLY — the preset gen bump: every tier COMMIT (the pill's applyShieldDetent + the FilterLists picker) bumps a process-local presetGen riding the list fingerprint, so `coalesce skip=unchanged` can NEVER skip a commit; the parse always publishes -> the warm sweep always fires; the sweep clears cssCache + cosmeticPartCache at every publish (a stronger->weaker switch provably serves the weaker sheet); the Off commit never bumps. (D4) RAPID SWITCHING + THE MEMORY BOUNDS — THE SUPERSEDE SKIP: a full parse whose list state moved while it ran re-reads the fingerprint post-parse and ABANDONS the whole build on mismatch (no stale-tier publish; the crash floor + the light stage exempt; the diag "filters parse superseded gen=N"); THE FRAGMENT RELEASE: the merge loop nulls frags[jx] as each fragment folds.

**THE GATES**: rung #180 test_v1508 (sections A-F, 45 pins) wired after test_v1507 + instant_load_probe_beta87 (RED 20 on the pristine beta86 worktree — scripts/v1437b87/red_perf_probe.txt) + repin_gates_1508 (155 files 233->234, idempotent; the F-run family — v1502/v1503/v1504/v1505-H5/v1506-F10/v1507-F7 — re-pointed onto the beta87 probe; the sweep FREEZES 1421..1507) + test_v1507's D2-D5 DATED RE-POINTS (the fullwait family, the owner's order) + P2b's own two catches (test_beta97_round's 1200->1800 re-point; test_v1505's C6 archive+live concatenation re-point) + the About array STAYS STABLE-ONLY (beta87 rides CHANGELOG.md only) + CHANGELOG beta87 at the top. THE EVIDENCE: the FULL ladder 186/186 ALL GREEN locally (the environmental pair green through the canonical-path symlink — the CI's own staging method), compileDebug + assembleRelease BUILD SUCCESSFUL (APK 2,875,763 B, the signer cert PINNED), ROBOLECTRIC 98/0/0/3.

**NEXT FIELD READ** (the acceptance list): THE CATALOG READ (the tester's score at strong no longer rides the owner's opted-in pair); THE CORE READ (the first read paces the ~1 s core — no 5 s block; "stage=core" at the protection tiers); THE LIVE-APPLY READ (a tier commit's parse applies without a restart — "preset apply reload-once"; rapid switching neither stalls nor crashes); THE ULTRA READ (the catalog fetches on the first switch; YouTube plays first load through the player guard). THE FIELD CAME BACK (the beta88 task book, Round 1.1): the 6-8 s parse + the 527MB PSS class STILL rides strong/ultra — hzpro (233,781 net rules on the fixtures) still rode STRONG_SET and ultra kept the full catalog derivation; the coalesce/debounce reparse left a queued 6-8 s parse on every switch and the delayed reload-once gated the apply. BETA88 (vc235) = the tier shrink (strong ~70K, ultra <=150K, NO hz/catalog in the defaults) + the pre-compiled instant swap + the YouTube ultra/strong whitelist + the memory bounds. **ROADMAP**: beta88 Round 1.1 (this record's next round); the feel half of the iron-out (the slider colors, the press linger, the notif next/prev, the settings search, the SponsorBlock retirement, the container border) — the beta86 split's P1, still awaiting its round; the two standing owner decisions (the .so ABI set — 81,572 B; the git-history purge at c8cf8a0); the OfflinePages batch; the warm-cache round (the serialized parsed Build — the named follow-up).

## THE BETA88 ROUND RECORD (2026-12-27, zai — Round 1.1: THE TIER SHRINK + THE PRE-COMPILED INSTANT SWAP + THE YOUTUBE ULTRA/STRONG WHITELIST + THE MEMORY BOUNDS; v1.4.37-beta88 vc235, the EIGHTH GitHub-built beta)

**PUBLISHED**: SOURCE 499597816 + RELEASES 499597877 (prerelease=true BOTH, the order held), APK 2,875,759 B under the 3,000,000 B law (HEADROOM 124,241 B), the asset Bolt-v1.4.37-beta88.apk sha256 88595d71b3fb1f88865ae2c8945457b5a526bf467b06cb628a4d8de497aa0a35 IDENTICAL on both repos' download-backs (this session's independent download-back — both APKs byte-identical) and the signer cert PINNED on BOTH downloaded-back APKs (apksigner: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT); /latest keeps v1.4.36 on BOTH; main UNMOVED (bolt-browser 3db44398). THE GREEN RUN 52116534120 at the tag v1.4.37-beta88 = the head c28511ca (the P2c corpse-capture commit): the cert pins FIRST, GATE SLICE [1..187] ALL GREEN (rung #181 = test_v1509), ROBOLECTRIC TALLY 98/0/0/3, the live-version guard OK, the /latest law OK, the runner's download-backs OK (md5 2df994c6071c8d186db3fa9210ba6cf8 both), the secret gate CLEAN.

**THE CORPSE RUN 52114806452** (run 1, at the code+gates head b1039596 — died at the Robolectric smoke with "98 tests completed, 98 failed" in ~15 s of test execution, NOTHING published, the pipeline law held): the -q gradle log ate every per-test cause AND the step's own set-e shape never reached its tally python on the failure path. THE P2C FIX (the diagnostics-first law): the Robolectric smoke's failure path now prints the FIRST per-test failure/error block from the result XMLs (bounded: two blocks, 700 chars, apostrophe-free), then still DIES — riding BOTH workflow copies (byte-identical) + release.sh's own mirror leg. RUN 2's clean 98/0/0/3 on a fresh runner named run 1's class: the android-all runtime fetch transient (the beta87 P2b corpse class, now met on the CI side — the ephemeral runner re-fetches the jar every run; a mid-fetch hiccup kills every test at sandbox boot).

**THE ROUND** (the owner's task book of 2026-12-27, "Round 1.1", base beta87 vc234 — "instant + small + no crash"): (F-1) SHRINK TIERS — hzpro (233,781 net rules on the fixtures) and the 300k catalog pair (adguardbase 33,955 + hageziult 272,457) leave EVERY named tier's DEFAULTS; THE MEASURED LADDER: fast 71,073 (unchanged, "as today"), balanced = fast + agcookie = 77,551, strong == balanced's set (NO hz — the ~70K target; the balanced/strong tier difference rides the runtime gates: the 32KB sheet + procedural OFF vs the 96KB sheet + procedural ON + the player guard; the ⊆ monotone law holds over the honest arrays), ultra = strong's set + easyprivacy + the UBLOCK_* covers = 137,914 net (inside the owner's own 100-150K band — ep is the only built-in that fills it; ULTRA_SET its OWN array, never the alias); presetCatalogOn ultra derives NOTHING and the parse-site brace rides ublock/custom ONLY (the owner's device carries the opted-in pair — honoring the toggle at the pill tiers would re-create the 448K class); fetchMissingAsync's ultra leg retired; the picker's catalog row re-pointed ("rides in Custom + uBlock tiers only"). (F-2/F-3) THE PRE-COMPILED INSTANT SWAP — each pill tier's finished Build + AhoCorasick rides the compiled-set cache (recorded at every full publish under the missing-file + automaton-freshness guards; the idle precompile = ONE 8s-delayed pass per publish, ONE build at a time, background priority, parseInFlight-gated, the SPARE = the stop above); ON COMMIT (the pill + the picker) tryPresetSwap answers FIRST: a cached tier goes live ATOMICALLY (publish + the automaton + the gen bump kill every cosmetic key; the sweep clears + re-arms + late-legs the live tabs IMMEDIATELY; the state fp records so a later no-change reload dedupes); NO reparse on switch, NO delayed `preset apply reload-once` (the beta86 flag + its arm + its sweep leg RETIRED by the owner's order), NO auto-refresh wait — weakening shows on the next MANUAL load; only a miss routes through the 600ms debounce; THE ANR GUARD: the swap runs UI-thread and NEVER takes the load() monitor (parseInFlight declines; the beta87 SUPERSEDE SKIP covers pre-commit parses). (F-4) YOUTUBE — the player guard rides strong+ultra (its own brace) + the innertube NEXT titles allow (videos+titles first try); the covers keep the ultra+ublock brace; allow-precedes-block intact. (F-5) MEMORY — the cache bound is ACTIVE + ONE spare (the owner's law; the eldest non-active drops, the running build never evicts); no gc/trim (no trim-storm); the fragment release rides the precompile's merge.

**THE INTERPRETATION NOTES** (recorded honestly; the full reasoning rides HANDBACK section 6): (1) the owner's "strong~70k" + "ultra 100-150k" bands + the monotone law admit exactly ONE ladder — balanced == strong in SET (the ~70K squeeze) with ep at ultra filling the band; (2) the catalog opt-ins at the pill tiers are IGNORED entirely (the owner's own device state would defeat the shrink otherwise); (3) the "active + spare" cache bound is followed LITERALLY (2 slots — rapid A<->B pairs stay O(1); a third-tier switch is ONE ~1-2.5s background parse that re-fills the spare).

**THE GATES**: rung #181 test_v1509 wired after test_v1508 + instant_load_probe_beta88 (RED 26 on the pristine beta87 worktree — scripts/v1437b88/red_shrink_swap_probe.txt) + repin_gates_1509 (156 files 234->235, IDEMPOTENT; the F-run family — v1502/v1503/v1504/v1505-H5/v1506-F10/v1507-F7/v1508-F9 — re-pointed onto the beta88 probe; the sweep FREEZES 1421..1508) + the dated re-points at test_v1483 (the fetch window 1700->2100 — the beta88 comment pushed the pinned literal past the seg bound), test_v1484 + preset_probe_beta63 (the beta88 arms + the MB-band sim — the beta66 fast law reflected in the sim at last; the RED leg reads the whole fixture set), test_v1487, test_v1507 (A9-A11 the reload family RETIRED; B1/B3/B4/B5 the shrunk sets + the ultra catalog scope; C2 the guard brace), test_v1508 (A1/A5/B7/D4/D6/E7/E8) + the About array STAYS STABLE-ONLY + CHANGELOG beta88 at the top.

**THE EVIDENCE** (scripts/v1437b88/): the FULL ladder 187/187 ALL GREEN (the rung-count extraction: 187); compileDebug + assembleRelease BUILD SUCCESSFUL (APK 2,875,759 B under the 3,000,000 B law, HEADROOM 124,241 B, the local sha256 5da651ce..., the signer cert PINNED); ROBOLECTRIC 98/0/0/3 (the exact baseline); the compile leg caught the long->int swap corpse (fixed in code); SECRET GATE CLEAN. THE TOOLCHAIN RECALL (the sandbox recycle between rounds): the setup_toolchain self-clone + the ae3a75b7 fetch order law held; the secret_scan --pre-push STDIN lesson (the hook shape blocks on an interactive stdin — run it closed).

**NEXT FIELD READ** (the acceptance list): THE SWITCH READ (drag the pill 20x rapidly — no stall, no crash, no queued parse; the diag's "preset swap instant tier=..." lines name the O(1) switches; a first-ever tier commit may show ONE debounced parse then swap forever); THE LIVE-APPLY READ (the level applies both directions WITHOUT a restart; NO auto-reload after a commit — the visible change rides the immediate cosmetic re-inject + the next MANUAL load; the sheet stays open); THE PARSE READ (a cold start's first read paces the ~1s core; strong's full parse is the ~70K class — the 6-8s class is DEAD; the PSS stays sane — no 527MB, no trim storms); THE ULTRA READ (YouTube videos AND titles load FIRST TRY at ultra AND strong); THE CATALOG READ (the picker's catalog rows name "rides in Custom + uBlock tiers only"; a custom-tier user keeps their opt-ins). **ROADMAP**: the feel half of the iron-out (beta86's P1: the slider's tier colors, the press linger, the notif next/prev, the settings search, the SponsorBlock retirement, the container border) — still awaiting its round; the two standing owner decisions (the .so ABI set — 81,572 B; the git-history purge at c8cf8a0); the store-password rotation question; the OfflinePages batch; the warm-cache round (a serialized parsed Build restored at cold start — the named follow-up; the beta88 cache is the natural halfway house).

## THE BETA89 ROUND RECORD (2026-12-27, zai — Round 2: THE 4-STOP PILL + THE SLIDER FEEL + THE PRESS LINGER + THE SWAP CLEANUP + THE SPONSORBLOCK REMOVAL; v1.4.37-beta89 vc236, the NINTH GitHub-built beta)

**PUBLISHED**: SOURCE 499743200 + RELEASES 499743243 (prerelease=true BOTH, the order held), APK 2,875,759 B under the 3,000,000 B law (HEADROOM 124,241 B), the asset Bolt-v1.4.37-beta89.apk sha256 920f07335c4194a200f9ad1994f5dec56a00fd3b7a20076f39059b5b2e978f3c IDENTICAL on both repos' download-backs (this session's own independent download-back — both APKs byte-identical) and the signer cert PINNED on BOTH downloaded-back APKs (apksigner: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT; the CI is the builder of record — the local build's own sha 57b4bc23... both cert-pinned); /latest keeps v1.4.36 on BOTH; main UNMOVED (bolt-browser 3db44398; the releases repo's own main c87a9d2a). THE GREEN RUN 52134724547 at the tag v1.4.37-beta89 = the head b7587398 — ONE run, ZERO corpses this round: the cert pins FIRST (the file hash + the keytool cert + the apksigner cert on the final APK), GATE SLICE [1..188] ALL GREEN (rung #182 = test_v1510; the run_gates extraction count), ROBOLECTRIC TALLY 98/0/0/3, the live-version guard OK ("live v1.4.36 < releasing v1.4.37-beta89"), the /latest law OK, the runner's download-backs OK, the secret gate CLEAN.

**THE ROUND** (the owner's task book of 2026-12-27, Round 2, base beta88 vc235 — the beta86 iron-out split's FEEL half): (P0) DROP BALANCED — the pill is the 4-STOP control (Off/Fast/Strong/Ultra), every stop its OWN distinct color (thumb + badge chip: Off grey / Fast teal-green / Strong amber-orange / Ultra red-magenta); applyShieldDetent -> the owner's own ["","fast","strong","ultra"][d]; FilterLists drops the Balanced row (Low + uBlock stay; the pill owns the middle tiers); the legacy migration at the ONE read door (Prefs.filterPreset writes + returns "strong" for a stored "balanced"; every derivation branch lands on strong; the engine's pre-parse sPreset reads "strong"); BALANCED_SET stays the NAMED LEGACY ALIAS (the "remove/alias" choice — the alias reading kept EIGHT era files' pins honest for zero safety cost; the strong/ultra SETS ride byte-identical: strong 77,551 / ultra 137,914 net); the precompile spare ladder rides the 4-stop pill; THE FETCH-BODY CATCH (zai's own, the beta88 record's residue): the missing-CHECK retired ultra's catalog leg but the fetch BODY kept it — a per-key miss under ultra downloaded the whole 306K-rule catalog pair to disk; the body now matches the claim (ublock ONLY). (P1) THE SLIDER FEEL — the thumb tracks the finger 1:1 CONTINUOUSLY (fingerPos, clamped, no mid-drag snap; the nearest detent drives labels/preview/beat on a CHANGE); COMMIT on release ONLY (the ONE performClick door); the CLEAN TAP commits the TAPPED segment (FLOOR semantics — the beta82 round() half-segment miss, a found-and-fixed corpse: a tap on a label's right half selected the NEXT stop); MICRO-MOVES NO-OP; the FIRMER crossing haptic (KEYBOARD_TAP above the old CLOCK_TICK; the commit keeps CONFIRM) + the Motion-scaled release spring; stay-open kept. (P2) THE PRESS LINGER — PressFx: 150ms press-in at scale 0.90/alpha 0.60, a 170ms hold AFTER the lift, the 260ms spring home (the house 1.35 overshoot); a fresh DOWN cancels the pending restore; the observer stays observe-only (click + long-press unbroken); the pill gets the same beat (the grow at DOWN + the delayed spring home). (P3) THE SWAP CLEANUP — a successful tryPresetSwap CANCELS the pending preset-reason reload inside the swap (the beta88 field noise: a leftover debounced `preset` reload from an earlier MISS fired after a cached swap served the tier — `filters coalesce pending` + `filters reload debounced` + `coalesce skip=unchanged` + the no-op parse thread; the diag "filters coalesce cancelled by swap" names the kill); other reasons keep their own parses; the miss path keeps the 600ms/unchanged-skip laws byte-identical. (P4) SPONSORBLOCK REMOVED COMPLETELY — SponsorBlock.kt DELETED, both BrowserActivity arms gone (the doc-start wire + the SPA re-arm), the THIRDPARTY section retired; YouTube segments play normally + seeking back plays — NO auto-skip, ever (userscripts cover the want; the task book's "seek-back re-skip" + "MediaHook arm" named shapes that the live beta88 tree no longer carried — the removal deleted everything that EXISTS, proven by the comment-stripped zero-reference walk).

**THE GATES**: rung #182 test_v1510 (sections A-G) wired after test_v1509 + instant_load_probe_beta89 (RED 33 on the pristine beta88 worktree — scripts/v1437b89/red_feel_probe.txt; 9 preserved-law pins pass on both trees by design) + repin_gates_1510 (157 files 235->236, IDEMPOTENT; the F-run family — v1502/v1503/v1504/v1505-H5/v1506-F10/v1507-F7/v1508-F9/v1509-F8, EIGHT members — re-pointed onto the beta89 probe; the sweep FREEZES 1421..1509) + the dated era re-points (v1483 + weight_probe_beta62 the picker rows; v1484 + preset_probe_beta63 the migration matrix; v1485 + fast_truth_probe_beta64 the ride words; v1487 the balanced row; v1502/v1503/v1506 the pill shapes; v1504 the press durations) + the About array STAYS STABLE-ONLY + CHANGELOG beta89 at the top.

**THE LOCAL EVIDENCE**: the FULL ladder 188/188 ALL GREEN (three fresh slices, zero failures; rung #154's dated re-point re-verified INSIDE the fresh run — the beta87 P2b lesson applied); compileDebugKotlin + compileDebugJavaWithJavac BUILD SUCCESSFUL; assembleRelease BUILD SUCCESSFUL (APK 2,875,759 B, the signer cert PINNED); ROBOLECTRIC 98/0/0/3 (the exact baseline; scripts/v1437b89/robolectric_tally.txt — the workerMain stale-cache corpse met + killed per the anti-recycle law #6, the android-all refetch per #5); the keystone invariants verified (the keystore file SHA-256 0eadc7c2...edec3948, the LEGACY password opens the store — the rotated offline value FAILS again, the cert BC:D5:7E:B4...:8A:E4). THE SIZE POLICY'S OWN APPLICATION: the beta85 record moved verbatim to MAINTAINER-ARCHIVE.md (a stub line stays).

**NEXT FIELD READ** (the acceptance list): THE PILL READ (the four stops, the distinct colors, the 1:1 drag, the floor tap, the no-op same-stop, the firmer crossings, the release spring); THE MIGRATION READ (a device that rode "balanced" opens at STRONG — protection preserved); THE PRESS READ (the deeper press + the beat-after-lift on every row/icon/tile; click + long-press unbroken); THE SWITCH READ (rapid cached switches show ONLY "preset swap instant" lines — no coalesce pending, no reload debounced, no skip=unchanged after them; the cancel line names itself only when a pending preset reload actually died); THE YOUTUBE READ (segments play straight through; seeking back PLAYS; no "sponsor sb" line). **ROADMAP**: the two standing owner decisions (the .so ABI set — 81,572 B; the git-history purge at c8cf8a0); the store-password rotation question; the warm-cache round (a serialized parsed Build restored at cold start — the beta88 cache the natural halfway house); the OfflinePages batch; the beta90 feel reads ride the owner's field log.


## THE BETA90 ROUND RECORD (2026-12-27, zai — Round 3: THE NOTIF NEXT/PREV + THE CONTAINER-IN-GROUP BORDER + THE HOME-BLANK KILL + THE PRESS LINGER-2 + THE ARM SCOPING + THE STRAY-COALESCE KILL; v1.4.37-beta90 vc237 LIVE, the TENTH GitHub-built beta)

**PUBLISHED**: SOURCE 499898260 + RELEASES 499898300 (prerelease=true BOTH, the order held), APK 2,875,763 B under the 3,000,000 B law (HEADROOM 124,237 B — the runner's own line), the asset Bolt-v1.4.37-beta90.apk sha256 7fbd8a92b9db37b5... IDENTICAL on both repos' download-backs (this session's own independent download-back — both APKs byte-identical) and the signer cert PINNED on the downloaded-back APK (apksigner: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT; the local build's own sha 6dc4af3160d45efa... both cert-pinned — the CI is the builder of record); /latest keeps v1.4.36 on BOTH; main UNMOVED (bolt-browser 3db44398; the releases repo's own main c87a9d2a). THE GREEN RUN 52155107281 at the tag v1.4.37-beta90 = the head 37f31992 — ONE run, ZERO corpses this round: the cert pins FIRST, GATE SLICE [1..189] ALL GREEN (rung #183 = test_v1511, the run_gates extraction count), ROBOLECTRIC TALLY 98/0/0/3, the live-version guard OK ("live v1.4.36 < releasing v1.4.37-beta90"), the /latest law OK, the runner's download-backs OK (md5 237d3024db1ccb96eb05b48def1ce3ea both repos), the secret gate CLEAN.

**THE ROUND** (the owner's task book of 2026-12-28, Round 3, base beta89 vc236): (P1) THE NOTIF NEXT/PREV — the notification's prev/next buttons AND the session skip callbacks (onSkipToNext/onSkipToPrevious — the SKIP_* action bits shipped at v1.3.39 made SystemUI's own prev/next + every BT/media-key next/prev route to callbacks that did NOTHING, unoverridden) drive the NEXT/PREVIOUS VIDEO: the LAYERED page attempt (the YouTube player object's own nextVideo()/previousVideo() -> the desktop .ytp-next-button, aria-disabled honored -> the honest 'none'), handled BEFORE __boltCmd's media-target early-return so a between-videos page still skips, with the privacy-safe outcome line "media skip dir=next via=api|dom|none" (the proving diag); the ±10 s seek is dead on the notif (it stays on the REWIND/FORWARD commands the media keys meant as seek). THE METADATA HARDENING: a track change whose duration has not loaded CLEARS the previous video's durMs (the stale-total corpse: the SPA autoplay switch reported playing->playing with dur=0 while loadedmetadata raced the play event — the old code kept the PREVIOUS total on the shade) + the paused branch adopts a changed title too + the page arms THE BOUNDED METADATA CHASE (1.2 s + 3.5 s re-reports on a title switch — the late durationchange lands even when the timeupdate beat clock is quiet). (P2) THE CONTAINER-IN-GROUP BORDER — a folder holding ANY container tab carries the container TEAL rim on its group row (the same inset-rim shape the loose card wears; the active halo keeps precedence) + the sheet member row carries the rim + the title suffix: the isolation reads everywhere the tab renders. (P3) THE HOME-BLANK KILL — the root cause found + closed at BOTH write doors: goHomeTab's BLANK park loads about:blank on the tab's KEPT web and the async page-start (BrowserActivity's OWN onPageStarted + doUpdateVisitedHistory — the beta86 http guard protected only the phoenix client) wrote url=about:blank + isHome=false back onto the just-parked HOME tab right after the park set isHome=true — the LIVE blank tab + scheduleSave's poisoned persist. THE LAW: an about: URL is a park/teardown artifact, never a navigation — neither door writes it. THE DISPLAY-DOOR HEAL (the beta86 parse heal's RUNTIME sibling): any live tab reading isHome=false + empty/about:blank goes HOME at showTab (BEFORE the PTR gate reads isHome — a healed tab never carries the pull gesture) with the bounded survivor diag "home heal live". (P4) THE PRESS LINGER-2 — the post-lift linger ~300 ms (400 on the RELOAD strong door), the pressed state scale ~0.85 / alpha ~0.5 + a brief accent tint (an ImageView's glyph flashes the theme accent; the ORIGINAL filter captured once per press-run, restored with the spring), Motion-scaled, across PressFx + every bar button (pressFxBar/pressFx/pressFxTabCell) + the pill's own beat (150->300 ms, the same-beat law); a fresh DOWN cancels the pending restore; click + long-press unbroken (reload's long-press keeps hardReload). (P5) THE ARM SCOPING — the UpFiles captcha/wall scriptlet arm scopes to upfilesgo.com ONLY (the new CosmeticDocStart.upfilesFixHost; the other family hosts ride the standard scriptlet pipeline again + stop re-arming on every preset swap; the popup door + the net-block witness KEEP the family); THE STRAY-COALESCE KILL — requestReload("preset") fires only on a TRUE cache-miss: a cached tier declined by an in-flight parse arms THE DEFERRED SWAP (a bounded 300 ms main-handler retry chain, 40 ticks; each tick re-reads the current preset + the master switch — a newer commit re-targets, an Off drops; the parse's own supersede skip abandons the stale build; the swap serves the cached build the moment the writer clears, ZERO parsing) + the door's requestReload reads pillTierCached and posts NOTHING ("filters coalesce preset-skip cached"); the give-up falls back to the honest coalesced parse; THE OFF COMMIT'S CANCEL (cancelPendingPresetReload) — a pending preset-reason reload + the retry chain never outlive an Off ("filters coalesce cancelled by=off"; the beta86 no-parse-after-Off law completed).

**THE GATES**: rung #183 test_v1511 (sections A-F) wired after test_v1510 + instant_load_probe_beta90 (RED 31 on the pristine beta89 worktree — scripts/v1437b90/red_notif_border_home_probe.txt; the one dual-pass pin: reload's preserved hardReload law) + repin_gates_1511 (158 files 236->237, IDEMPOTENT; the F-run family — v1502/v1503/v1504/v1505-H5/v1506-F10/v1507-F7/v1508-F9/v1509-F8/v1510-G8, NINE members — re-pointed onto the beta90 probe; the sweep FREEZES 1421..1510) + THE DATED ERA RE-POINTS (v1502+v1503 the Off-leg window 400->900; v1509 B6 the parseInFlight decline shape; v1504 A3/A4 + v1510 D1/D2/D5 the press-linger-2 shapes; v1509+v1510 the applyShieldDetent window 2600->3200; v1397 the pull-hook window 1400->2900; v1398 the onPageStarted UA window 17800->19200; v1412 the sheet-avatar window 2200->3500; v1416 the showTab fallback 6000->7000 — every pinned LAW itself unchanged) + the About array STAYS STABLE-ONLY + CHANGELOG beta90 at the top. THE EVIDENCE: the FULL ladder 189/189 ALL GREEN (three fresh local runs; the compile leg caught + killed the TabsActivity 'g' shadowing corpse); compileDebugKotlin + compileDebugJavaWithJavac + assembleRelease BUILD SUCCESSFUL (the local APK 2,875,763 B, the signer cert PINNED); ROBOLECTRIC 98/0/0/3 (the exact baseline; scripts/v1437b90/robolectric_tally.txt); the keystone invariants verified (the keystore file SHA-256 0eadc7c2...edec3948 EXACT, the LEGACY password opens the store — the rotated offline value FAILS again — the store-password rotation question stays OPEN, the cert BC:D5:7E:B4...:8A:E4). THE SIZE POLICY'S OWN APPLICATION: the beta86 record moved verbatim to MAINTAINER-ARCHIVE.md (a stub line stays; the live file 51,437 B + this record). THE TOOLCHAIN RECALL: the sandbox recycle between rounds ate the JDK/Gradle/SDK trees — the setup_toolchain rebuild + the branch-first fetch order law held; a stale beta85-era local checkout was stashed (never merged) + the branch fast-forwarded to c61e0a47 before any work.

**NEXT FIELD READ** (the acceptance list): THE NOTIF READ (the prev/next buttons + the SystemUI carousel's own arrows + a BT headset's next key all advance the actual video queue — the outcome line names the layer: via=api on YouTube; a via=none names the next corpse; the title + the seekbar total follow the switch — no stale total, no stale title, backgrounded included); THE GROUP READ (a folder holding a container tab carries the teal rim; the sheet's member row too); THE HOME READ (press Home on a web tab — the tab STAYS home with its shortcuts/wallpaper — never a blank page; restart keeps home tabs home; any survivor names itself "home heal live"); THE PRESS READ (a quick tap on any bar button leaves a clearly-visible ~300 ms pressed beat — the reload's ~400 ms is unmistakable; click + long-press intact); THE SWITCH READ (rapid cached switches show ONLY "preset swap instant" lines; a commit landing during a parse shows "preset swap retry armed" -> the instant swap with NO coalesce/reload/skip lines between; an Off after a miss shows "filters coalesce cancelled by=off"); THE ARM READ (a preset swap re-arms nothing on upfiles.com-class tabs — only upfilesgo.com carries the wall/captcha payloads). **ROADMAP**: the two standing owner decisions (the .so ABI set — 81,572 B; the git-history purge at c8cf8a0); the store-password rotation question; the warm-cache round (the serialized parsed Build — the beta88 cache the natural halfway house); the OfflinePages batch; the beta91+ feel reads ride the owner's field log.
