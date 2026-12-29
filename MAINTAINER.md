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

## THE BETA87 ROUND RECORD (2026-12-27, zai — THE ADBLOCK ENGINE PERF + LIVE-APPLY ROUND: the catalog scoped to the top tier, the core wave, the 5 s fullwait retired, the preset gen bump; v1.4.37-beta87 vc234 LIVE, the SEVENTH GitHub-built beta — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy (the beta91 P3 round’s own application); its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA88 ROUND RECORD (2026-12-27, zai — Round 1.1: THE TIER SHRINK + THE PRE-COMPILED INSTANT SWAP + THE YOUTUBE ULTRA/STRONG WHITELIST + THE MEMORY BOUNDS; v1.4.37-beta88 vc235, the EIGHTH GitHub-built beta — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy (the beta91 P3 round’s own application, the second move that round); its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA89 ROUND RECORD (2026-12-27, zai — Round 2: THE 4-STOP PILL + THE SLIDER FEEL + THE PRESS LINGER + THE SWAP CLEANUP + THE SPONSORBLOCK REMOVAL; v1.4.37-beta89 vc236, the NINTH GitHub-built beta — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy (the beta92 round's own application); its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA90 ROUND RECORD (2026-12-27, zai — Round 3: THE NOTIF NEXT/PREV + THE CONTAINER-IN-GROUP BORDER + THE HOME-BLANK KILL + THE PRESS LINGER-2 + THE ARM SCOPING + THE STRAY-COALESCE KILL; v1.4.37-beta90 vc237 LIVE, the TENTH GitHub-built beta — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy (the beta92 records commit's own application: the publish trail pushed the live file past 60 KB); its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA91 ROUND RECORD (2026-12-28, zai — Round 4: THE SETTINGS-SEARCH PERF + THE CONTAINER CORNER DOT + THE OPEN-MY-GROUP-FIRST DOOR + THE WORKSPACES FULL-FIDELITY RESTORE + THE SETTINGS-HOME FONT LAW + THE CONTAINER COOKIE SEED-ONCE + THE TESTER-PROBE HARDENING; v1.4.37-beta91 vc238 LIVE, the ELEVENTH GitHub-built beta — THE LAST MAJOR ROUND before stable) — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy (the beta94 round's own application, ordered by the brief: the live file stood at 59,699 B); its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA92 ROUND RECORD (2026-12-28, zai — Round 4 HOTFIX: THE __Secure- DOMAIN-SCOPE FIX + THE JAR-ON-DISK PROBE HARDENING + THE HANDBACK §3 REPAIR; v1.4.37-beta92 vc239, the TWELFTH GitHub-built beta) — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy (the beta95 round's own application, ordered by the brief: the live file stood at 58,573 B); its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA93 ROUND RECORD (2026-12-29, zai — Round 4 HOTFIX 2: THE SETTINGS-SEARCH CRASH + THE GOOGLE CONTAINER FIX; v1.4.37-beta93 vc240, the THIRTEENTH GitHub-built beta) — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy (the beta96 round's own application, ordered by the brief: the live file stood at 52,782 B); its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA94 ROUND RECORD (2026-12-29, zai — Round 4 HOTFIX 3: THE FAITHFUL DB-CLONE REFRESH — lossy = complete fallback + the readback diag; v1.4.37-beta94 vc241, the FOURTEENTH GitHub-built beta) — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy (the beta97 round's own application, ordered by the brief); its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA95 ROUND RECORD (2026-12-29, zai — Round 4 HOTFIX 4: THE FAITHFUL DECRYPT-COPY; v1.4.37-beta95 vc242, the FIFTEENTH GitHub-built beta) — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy (the beta98 round's own application, ordered by the brief); its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA96 ROUND RECORD (2026-12-29, zai — Round 4 HOTFIX 5: THE MERGE-COPY; v1.4.37-beta96 vc243, the SIXTEENTH GitHub-built beta) — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy (the beta99 round's own application, ordered by the brief); its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA97 ROUND RECORD (2026-12-29, zai — Round 4 HOTFIX 6: THE SYNC MERGE-WRITE; v1.4.37-beta97 vc244, the SEVENTEENTH GitHub-built beta) — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy (the beta100 round's own application, ordered by the brief); its laws ride THE PRESERVATION LIST and the era rungs)
## THE BETA98 ROUND RECORD (2026-12-29, zai — Round 4 HOTFIX 7: THE CLOBBER GUARD — the carried jar is sealed; v1.4.37-beta98 vc245, the EIGHTEENTH GitHub-built beta)

**THE ROUND** (the brain's beta98 review of 2026-12-29, base beta97 vc244 =
the head 607adeb2). THE FIELD FACT: the owner's beta97 log read "container
merge rows=2104 set=1781 … verdict=merge" — the beta97 sync merge-write
CARRIED 1781 faithful cookies (the round-6 fix worked) — then "container
clone=manager cookies=444 … retry=1" and "container jar readback …
via=retry": the construction-time LOSSY retry ran OVER the carried jar.

**THE ROOT CAUSE — VERIFIED IN THE LIVE CODE (the loop law's (a) read (b)
confirm (c) candidates)**: the clone thread's seed resolution
`seedOk = "ok".equals(v2) && !held` accepted only the word "ok". Git
archaeology: beta91 introduced the line with a lossy-only clone (verdict
stayed "ok" on success — the law worked); beta95 gave the carried verdict
its own word ("decrypt"), beta96 renamed it ("merge") and added
"fallback-lossy" — nobody updated seedOk. So a CARRIED merge resolved the
seed FAILED; the construction-time retry's guard (wantsCopy && seedState
== SEED_FAILED) passed; retryContainerManagerClone resolved the manager
(it existed — the merge used it) and ran the LEGACY LOSSY copy
(copyCookiesToJar — guessed attributes: Domain=<base> blanket, blanket
Secure/SameSite) over the 1781 faithful cookies → duplicate rows with
wrong attributes → "problem with cookies" / "logged out".

**THE FIX (P1)**: (1) THE SEED LAW RESTORED — `seedOk = !held &&
!"threw".equals(v2)`: any completed copy (merge carried, fallback, even
0 cookies — the beta91 law) resolves DONE, only a throw fails; (2) THE
CARRIED BRANCH SEALS THE JAR — seed DONE + the wants flag retired + the
new containerCarried flag; (3) the construction-time retry guard skips a
carried container; (4) retryContainerManagerClone's own HEAD no-ops for
a carried jar or a DONE seed; (5) THE RETRY'S LEGITIMATE CLASS LIVES —
a container whose OPEN-TIME PROBE failed (the manager materializes only
after a WebView attaches — the beta40/91 ordering law's device class)
keeps the retry as its only leg (no merge ever ran there; the jar is
empty). The brief's stated preference — removing the retry call
outright — was REFUTED by the live code (HANDBACK §6.2): the open-time
fallback never runs when the probe failed (dst == null returns early),
so removal would regress that class to NO seed at all.

**THE SECONDARY (readValues' dup=359)**: NOT changed. The collision needs
a host-only and a domain cookie sharing bare(host)|name; getCookie's
answer ("SID=a; SID=b") cannot be attributed to either row — the API's
own limit — so re-keying cannot fix what it cannot see; not proven to
mis-carry (values usually identical). Recorded, not guessed (§6.5).

**THE GATES**: rung #191 test_v1519 (A-F) wired after test_v1518 +
instant_load_probe_beta98 (RED 9 on the pristine beta97 worktree 607adeb2)
+ SimRetryGuard (the state machine transcribed: the beta97 corpse
reproduced — the carried merge resolved FAILED, the retry fired over it;
the beta98 law seals; the probe-failed class keeps the retry; a throw
still owns the retry) + the Robolectric clobber-guard probe
(ContainerCookieJarTest 17 -> 18: the carried no-op, the DONE no-op, and
the CONTROL — the retry still runs for its own class, so the no-op is
never green-vacuous). THE ROBOLECTRIC TALLY rides 128/0/0/3.

**THE HONEST LIMITS**: the device RED->GREEN is the owner's run; the
state-machine law is pinned statically + by the Sim + by the Robolectric
probe, but the full open->clone->retry choreography (the real profile
store, the real latch timing) is the device's. The in-memory carried flag
dies with the process — aligned with the in-memory seed machine (the
jar-on-disk probe covers the restart). The beta96 §6.1 law rides: the
owner's EXISTING container is not repaired; a NEW Copy-of-main container
is the acceptance test.

**NEXT FIELD READ**: a NEW Copy-of-main container: `container merge
rows=<N> set=<M> … verdict=merge` with M > 0, then `container mode=copy
cookies=<M> … verdict=merge` (the seed DONE line) and the readback
`google=<N> accounts=<N> chess=<N> via=merge` — and NO "container
clone=manager … retry=1" line anywhere after the merge; Google AND
chess.com signed in with NO re-sign-in, still signed in after a restart;
a Fresh container stays clean. via=retry can now only appear for a
container whose open-time probe failed (no merge ran).

**PUBLISHED**: SOURCE 502415127 (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta98) + RELEASES 502415323 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta98) (prerelease=true BOTH, the order held), APK 2,892,563 B under the 3,000,000 B law (HEADROOM 107,437 B — the runner's own line), the asset Bolt-v1.4.37-beta98.apk sha256 2acc1b17bb85b15b1c5ccccc5db64c9ad6ee50cf5a320de1c90f77cf9b419e44 (md5 198de0989311080012d4bcea0d9ffee7; zai's own anonymous download-back byte-identical); the signer cert PINNED on the staged APK: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT (apksigner, verified before + after); /latest keeps v1.4.36 (vc150) on BOTH; main UNMOVED (bolt-browser 3db44398). THE CI RUN 52528587687 at the tag = the head 3dff16d1. THE GATES: rung #191 test_v1519 (A-F) wired after test_v1518 + instant_load_probe_beta98 (RED 9 on the pristine beta97 worktree 607adeb2) + SimRetryGuard (the transcribed state machine: the corpse reproduced, the law seals, the class lives) + repin_gates_1519 (166 files; idempotent 0; the four retry-guard pins + test_v1516's seedOk pin dated-re-pointed; THE KEYWORD WART RETIRED — the three era-record F5 pins title-anchored; the Robolectric baseline label 127/0/0/3 → 128/0/0/3 on both CI copies). THE LOOP REVIEW'S CATCHES: (1) the sweep's first run re-committed the beta97 round's comma-before-`and` corpse in the guard re-point — caught by the py_compile-over-everything convention (the beta97 lesson held); (2) the ladder caught TWO MORE guard-pin shapes the sweep missed (test_v1512 G5 + test_v1513 D4 — the need-leading shape) — both dated-re-pointed, and the sweep now carries the second shape; (3) the Sim's leg-A message contains the honest word "FAILED", which trips a naive `"FAIL" not in stdout` check — test_v1519's E2 pins the precise failure marker ("FAIL:"). The repo-verifiable trail: scripts/v1437b98/ (release_run.txt, trail_extract.txt, red_probe_beta98_pristine_607adeb2.txt, ladder_pretag.txt, robo_tally.txt, apk_local.txt, cert_pin.txt). THE TAG rides at 3dff16d1; this records commit follows it (the standing convention).

## THE BETA99 ROUND RECORD (2026-12-29, zai — Round 4 HOTFIX 8: THE SHARED JAR — a Copy-of-main container shares main's LIVE cookie jar; v1.4.37-beta99 vc246, the NINETEENTH GitHub-built beta)

**THE ROUND** (the brain's beta99 review of 2026-12-29, base beta98 vc245 =
the head e7ef7f31). THE FIELD FACT: the owner's beta98 log read "container
merge rows=2104 set=1776 … verdict=merge" — the beta97/98 fixes
DEMONSTRABLY worked (1776 faithful cookies, real attributes, read-back
verified, NO retry clobber) — and Google AND chess still rejected them.
The verdict: a SNAPSHOT copy of a live, rotating session can never stay
valid; the copying MODEL is the corpse. The correct model for "Copy of
main = keep my logins" is to SHARE main's LIVE jar. Isolation belongs
ONLY to Fresh.

**THE ARCHITECTURE (P1, verified against the live code before any edit)**:
Tab's own profileId doc states the law — "0 = the default profile (the
ordinary cookie jar every tab shares)" — so a container WebView built
WITHOUT setProfile shares main's jar by construction. (1)
`Tab.containerIsCopy`: TRUE for a copy container — it keeps profileId > 0
(the dot + grouping key) but buildWeb SKIPS the container branch (the
`!containerIsCopy` clause; the default-profile construction — the same
path main tabs ride, the WebPool take included — IS main's jar) and the
cookie-manager line resolves the DEFAULT manager (the static
cookieManagerFor stays byte-exact for the Fresh path — its ONE caller is
buildWeb). (2) The flag persists ("cic" in tabs.json, BOTH restore
paths). (3) The copy open retires the bookkeeping: seed DONE, wants/
carried/nav cleared — containerWantsCopy loses its only producer, so the
construction-time retry can never arm. The clone machinery stays on the
tree byte-exact — DEAD for copy mode, pinned history. (4) The diag:
"container open n= mode=copy jar=shared" / "mode=fresh jar=isolated";
the copy toast reads "sharing main's logins (always current)". BONUS:
the shared jar needs NO profile API — copy mode now works on every
WebView build (the old multiprofile wall only ever bound Fresh).

**THE CANDIDATES (HANDBACK §6.1)**: (1) CHOSEN — the per-tab share flag
(the brief's P1): skip setProfile for copy tabs + persist the flag.
PROS: the live jar by construction (nothing to go stale); the smallest
diff that kills the whole corpse class; the dot/grouping untouched;
works on non-multiprofile WebViews. CONS: the share is not isolated (any
site in the copy container sees main's cookies — WHICH IS THE MODEL).
(2) Overload the profile id's sign (negative = copy) — REJECTED: pid is
the persisted grouping key; overloading its sign is fragile and the
brief names the per-tab boolean. (3) Keep profiles + continuous re-sync
— REJECTED: the beta91-98 history IS that class (a rotating session
cannot be tracked by copies; races + staleness are the corpse).

**THE GATES**: rung #192 test_v1520 (A-F) wired after test_v1519 +
instant_load_probe_beta99 (RED 11 on the pristine beta98 worktree
3dff16d1) + SimCopyShare (the model probe: the snapshot goes STALE while
the share stays LIVE; the copy tab never setProfile; a Fresh tab still
does; the flag round-trips; a pre-beta99 save keeps its era; the copy
open retires the clone/seed/retry) + TabCopyFlagTest (the REAL Tab.toJson
+ the REAL TabManager restore, 2 tests — the Robolectric tally rides
130/0/0/3).

**THE HONEST LIMITS**: a pre-beta99 save (profileId>0, no "cic") keeps
its era's behavior — the owner's EXISTING copy containers stay
isolated-with-stale-jar; a NEW Copy-of-main container is the acceptance
test. The share means a copy container is NOT isolated (any site there
reads/writes main's cookies) — the requested model, recorded plainly.
The device RED->GREEN is the owner's run. buildWeb's branch law is
pinned statically + by the Sim; asserting the live profile under
Robolectric (WebViewCompat.getProfile on a shadow WebView) is not
reliable — not attempted (§6.6).

**NEXT FIELD READ**: a NEW Copy-of-main container — the DevLog's
`container open n=<N> mode=copy jar=shared multiprofile=<0|1>` (and NO
merge/clone/readback lines — there is nothing to copy), Google AND
chess.com signed in with NO re-sign-in, STILL signed in after a restart
(flag persistence) and after main rotates a token (any main-tab Google
activity); the container dot still shows; a Fresh container clean and
isolated (a second account works there).

**PUBLISHED**: SOURCE 502549810 (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta99) + RELEASES 502550000 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta99) (prerelease=true BOTH, the order held), APK 2,876,127 B under the 3,000,000 B law (HEADROOM 123,873 B — the copy-branch retirement SHRANK the APK 16 KB), the asset Bolt-v1.4.37-beta99.apk sha256 6b82053ae1fa1cf19eb66ddc350eb67a4cd940b5be0de4fae997fdfabe8c1871 (md5 7e23208e17d9d740eb9176928733a042; zai's own anonymous download-back byte-identical); the signer cert PINNED on the staged APK: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT (apksigner, verified before + after); /latest keeps v1.4.36 (vc150) on BOTH; main UNMOVED (bolt-browser 3db44398). THE CI RUN 52546428494 at the tag = the head f45a0d27. THE GATES: rung #192 test_v1520 (A-F) wired after test_v1519 + instant_load_probe_beta99 (RED 11 on the pristine beta98 worktree 3dff16d1) + SimCopyShare + TabCopyFlagTest (the REAL Tab.toJson + TabManager restore) + repin_gates_1520 (167 files; idempotent 0; the copy-clone seed line retired to absence pins across the eight rungs that pinned it + the beta98 probe; the seed-once skip legs retired in test_v1512/1513; test_v1506's cookieManagerFor call-site pin onto the copy-branch law; the Robolectric baseline 128/0/0/3 → 130/0/0/3). THE LOOP REVIEW'S CATCH: the seven era gates' F2 pins demand their standing slices in every HANDBACK — the beta99 builder now carries the beta92/97/98 fence slices (§3.0b) beside the new P1 code; GATE SLICE [1..198] ALL GREEN + Robolectric 130/0/0/3 before the release. The repo-verifiable trail: scripts/v1437b99/ (release_run.txt, trail_extract.txt, red_probe_beta99_pristine_3dff16d1.txt, ladder_pretag.txt, robo_tally.txt, apk_local.txt, cert_pin.txt). THE TAG rides at f45a0d27; this records commit follows it (the standing convention).

## THE BETA100 ROUND RECORD (2026-12-29, zai — Round 4 HOTFIX 9: THE FILE-CLONE SEED — the owner's law restored; v1.4.37-beta100 vc247, the TWENTIETH GitHub-built beta)

**THE ROUND** (the brain's beta100 review of 2026-12-29, base beta99 vc246 =
the head 8344a0e0). THE OWNER'S LAW (the feature; beta99 violated it): a
container tab is an ISOLATED cookie jar — different accounts on the same
site in parallel. "Copy of main" = the isolated jar is SEEDED ONCE with
main's logins at creation, then evolves independently; "Fresh" = isolated,
empty. beta99's shared default jar made a Copy container BE main — the
isolation was gone, and with it the feature. The arc's full corpse list:
beta95's AES decrypt failed every row; beta96's merge wrote via the
callback form (Looper-less thread, set=0); beta97's sync merge carried
1781 faithful cookies and Google/chess still refused them; beta98 sealed
the carried jar — the COPY STILL WENT STALE; beta99 shared the jar and
killed the isolation. The ONE model never tried: a byte-exact FILE copy
of main's own Cookies DB into the container's profile — Chromium's own
store, Chromium's own encryption, nothing re-set through any API.

**THE ARCHITECTURE (P1 the revert — verified against the live code
before any edit)**: (1) Tab.containerIsCopy + the "cic" persistence
(toJson + BOTH TabManager restore paths) are GONE; (2) buildWeb's
container branch rides for EVERY container (`profileId > 0 && !
incognito && containerProfilesSupported(c)`); (3) the cookie-manager
line is `cookieManagerFor(profileId)` again (the static byte-exact);
(4) createContainerWeb ALWAYS setProfile("bolt-container-N") — no
container ever rides the default profile. THE ARCHITECTURE (P2 the seed):
Tab.seedContainerFromMain runs INSIDE createContainerWeb between the
profile registration and the WebView construction — list the
app_webview*/"Profile <n>" dirs BEFORE getOrCreateProfile and AFTER
(exactly ONE new dir → the dest, via=new-dir; else pref_store's
profile.list name→path, via=registry, a bounded <=3s poll for a fresh
flush; ambiguity/unresolved → an honest skip, never a guess). THE GATE:
dest absent, or a ZERO-ROW Cookies in a profile created THIS session
(only our own empty jar is ever replaced; a populated jar is sacred).
THE CLONE: main's Cookies + -wal + -shm under a read-only SQLite cursor
on the source (beta93/94's copyCookieSnapshot revived, -shm added per
beta97's readable-siblings proof). THE RESOLUTION: openContainerTab's
copy branch arms the one-shot want (Tab.armSeedClone + seedSet PENDING +
armSeedLatch); the first construction consumes it, and showTab's
seed-resolution block takes the outcome (seedSet DONE + seedCountdown +
the readback through the container's OWN manager). FAILURE = CLEAN: any
skip leaves the container EMPTY + isolated (sign-in works). The lossy
copy + merge call sites for seeding are RETIRED (zero callers;
cloneMainCookiesIntoContainer / retryContainerManagerClone / CookieDb
stay on the tree byte-exact as dead pinned history).

**THE CANDIDATES (HANDBACK §6)**: (A) CHOSEN — the full revert + the
construction-time file clone with the deterministic dir-diff (the
brief's P1+P2). PROS: the owner's law holds (isolation by construction
— setProfile for every container); the seed is the STORE itself
(byte-exact, no API round-trip, no decrypt — the whole beta95-98 corpse
class is unreachable); the dest resolution is deterministic (beta93's
registry-never-flushed corpse is sidestepped by the dir-diff for FIRST
constructions); the gate protects the container's own session (seed
once, then sacred). CONS: the OSCrypt-key question (below); the registry
leg still depends on Chromium's flush for re-constructions. (B) REFUTED —
keep beta99's share + a detach button: violates the owner's law (the
jar is main's while shared — no parallel accounts), and a detach is
another copy at heart. (C) REFUTED — keep the isolated jar + merge
seeding (beta96-98): the proven-stale corpse; a snapshot re-set through
the API can never track a rotating session.

**THE GATES**: rung #193 test_v1521 (A-F) wired after test_v1520 +
instant_load_probe_beta100 (RED 20 on the pristine beta99 worktree —
git worktree at the tag; scripts/v1437b100/) + SimSeedClone (the model
probe: every container setProfile; the byte-exact clone; the dir-diff;
the gate; the registry leg; failure=clean; the one-shot want; THE
ISOLATION PROOF — a different account inside the container never touches
main, and main's rotation never leaks in) + ContainerSeedTest (the REAL
Tab.seedContainerFromMain under Robolectric against REAL Chromium-shaped
SQLite jars — 9 tests: the dir-diff lands a byte-identical clone; a
populated dest is never overwritten; our own zero-row session jar is
replaced; a foreign zero-row jar is not; the registry leg re-seeds an
absent jar; ambiguity skips; not-armed returns null; no-source skips;
the want is one-shot) — the Robolectric tally rides 137/0/0/3 (130 - 2
TabCopyFlagTest + 9 ContainerSeedTest).

**THE SWEEP (repin_gates_1521, 168 files, idempotent 0 after the fix)**:
the eight beta99-era rung shapes (test_v1512 G4, test_v1513 D2,
test_v1514 G7, test_v1515 C5, test_v1516 C5, test_v1517 C5, test_v1518
C5, test_v1519 C5) moved onto the arm-the-seed law (Tab.armSeedClone +
seedSet PENDING); the retry CALL pins (test_v1512 G5, test_v1513 D3/D4,
test_v1515 E3, test_v1516 E4, test_v1517 F3, test_v1518 F3, test_v1519
B5/B6) onto ABSENCE pins with dated notes; test_v1506 A6 back onto the
restored `cookieManagerFor(profileId)` line; THE PREDECESSOR RUNG
(test_v1520) flipped wholesale onto the beta100 law with dated notes
(the shared-jar pins became the revert pins, the TabCopyFlagTest/
SimCopyShare probes became ContainerSeedTest/SimSeedClone); the
Robolectric baseline label 130/0/0/3 → 137/0/0/3 on both CI copies
(byte-identical, test_v1505). THE LOOP REVIEW'S CATCHES: (1) py_compile
over every modified file caught the sweep's comma-swallowed-by-comment
corpse (three gates — the beta98-era failure class, fixed by moving the
comma before the # comment); (2) the header-note insert doubled on
re-run (the anchor survived its own replacement — guarded); (3) the
Sim's own before-snapshot bug (an empty before-set made "Default" read
as the new dir — the model now transcribes the real order: list →
register → seed → setProfile).

**THE SANDBOX CORPSE (recorded for the next recycle)**: the sandbox
recycled between rounds and ate the JDK graft again (the system JDK is
headless-trimmed: java but no javac). The standing recipe re-ran: apt-get
download openjdk-21-jdk-headless → dpkg-deb -x → graft the runtime (bin/
java+keytool, lib/modules + jrt-fs.jar + jvm.cfg + tzdb.dat + *.so +
server/ + security/ + jfr/ + jspawnhelper, conf/) — AND this time the
graft went into the PINNED layout /home/z/jdk21/usr/lib/jvm/
java-21-openjdk-amd64 (release.sh's JDK_DIR + every gate's _javac
fallback path) so the recycle cannot break the pinned paths again.

**THE HONEST LIMITS (the device decides)**: (a) THE OSCRYPT-KEY
QUESTION — the container profile must decrypt main's cloned blobs with
the same key material; if the profile's key differs, the clone lands
unreadable and the readback names it (files=N with google=0 accounts=0
chess=0) — the field log decides; (b) the beta99-era copy containers
(no jar in their profile dirs) restore EMPTY + isolated after this round
— the honest cost of un-sharing (their owners re-open a NEW Copy
container); (c) the registry leg on a re-construction depends on
Chromium's pref_store flush (the <=3s poll covers the fresh case; an
unresolved registry names itself in the skip diag — never a guess);
(d) buildWeb's branch law is pinned statically + by the Sim; asserting
the live profile under Robolectric is not reliable — not attempted
(§6.6, the standing note).

**NEXT FIELD READ**: a NEW Copy-of-main container — the DevLog's
`container open n=<N> mode=copy jar=seeded multiprofile=<0|1>` then
`container seed clone files=<N> dir=Profile <K> via=new-dir|registry
lock=<0|1>` (or `container seed clone skip=<reason>` — a skip is EMPTY +
isolated, sign-in works) then `container seed readback google=<N>
accounts=<N> chess=<N>`; Google AND chess.com signed in with NO
re-sign-in; THE ISOLATION PROOF — signing into a DIFFERENT account
inside the container leaves main's account untouched, and main's later
rotation never leaks in; Fresh stays empty; restart keeps the
container's OWN session (its jar on disk).

**PUBLISHED**: SOURCE 502664061 (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta100) + RELEASES 502664253 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta100) (prerelease=true BOTH, the order held), APK 2,876,127 B under the 3,000,000 B law (HEADROOM 123,873 B), the asset Bolt-v1.4.37-beta100.apk sha256 5e84459bfdc1c338450d8d7b159a0c02c7178234612e945170b2e1f5ead50d38 (md5 93d85ba07a12c70f375114bb7b9c7d52; the anonymous download-back byte-verified on BOTH repos); the signer cert PINNED on the staged APK: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT (apksigner, verified before + after); /latest keeps v1.4.36 (vc150) on BOTH; main UNMOVED (bolt-browser 3db44398 — the pipeline's own main push is the verified no-op). THE CI RUN 52561967219 at the tag = the head b4dd5280, completed SUCCESS. GATE SLICE [1..199] ALL GREEN + Robolectric 137/0/0/3 + the launch smoke before the release (scripts/v1437b100/: release_run.txt, trail_extract.txt, red_probe_beta100_pristine_8344a0e0.txt [RED 20], ladder_pretag.txt, robo_tally.txt, apk_local.txt, apk_sha256.txt, cert_pin.txt, probe_green_worktree.txt). THE TAG rides at b4dd5280; this records commit follows it (the standing convention — the wip push carries both).
