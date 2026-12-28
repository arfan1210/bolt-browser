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

## THE BETA91 ROUND RECORD (2026-12-28, zai — Round 4: THE SETTINGS-SEARCH PERF + THE CONTAINER CORNER DOT + THE OPEN-MY-GROUP-FIRST DOOR + THE WORKSPACES FULL-FIDELITY RESTORE + THE SETTINGS-HOME FONT LAW + THE CONTAINER COOKIE SEED-ONCE + THE TESTER-PROBE HARDENING; v1.4.37-beta91 vc238 LIVE, the ELEVENTH GitHub-built beta — THE LAST MAJOR ROUND before stable)

**PUBLISHED**: SOURCE 500613456 + RELEASES 500613591 (prerelease=true BOTH, the order held), APK 2,876,047 B under the 3,000,000 B law (HEADROOM 123,953 B — the runner's own line), the asset Bolt-v1.4.37-beta91.apk sha256 19b4ed80e1a44223a8be915309ae6025e23791e11ee0b0a506d19ff0a0bbc40a IDENTICAL on both repos' download-backs (this session's own independent download-back — both APKs byte-identical, md5 6dd8e1067e40946a36b827a58facce10) and the signer cert PINNED on the downloaded-back APK (apksigner: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT); /latest keeps v1.4.36 on BOTH; main UNMOVED (bolt-browser 3db44398; the releases repo's own main c87a9d2a). THE RUN TRAIL: ONE corpse run FIRST (52260520021 — it died at the Robolectric smoke with a 98/98 fast-fail on a suite that read 98/0/0/3 GREEN on the same tree minutes before the push, AND the workflow's per-test capture died on a LATENT beta88-era indentation corpse before it could name one cause: the inline python3 -c body sat two columns deeper than the YAML block-scalar base — the capture only runs on the failure path, so beta89/90 never exposed it. THE FIX: scripts/robolectric_capture.py, the tracked column-0 capture called by BOTH byte-identical workflow copies + release.sh — the one-source law); NOTHING published on the corpse run (the pipeline law held). The tag re-pointed; THE GREEN RUN 52262788494 at the tag v1.4.37-beta91 = the head f584b597 — ALL GREEN: the cert pins FIRST, GATE SLICE [1..190] ALL GREEN (rung #184 = test_v1512, the run_gates extraction count), ROBOLECTRIC TALLY 98/0/0/3 (the exact baseline; the 98/98 did NOT recur — the environmental cache-restore class, the named suspect in the run-1 record), the live-version guard OK ("live v1.4.36 < releasing v1.4.37-beta91"), the /latest law OK, the runner's download-backs OK, the secret gate CLEAN.

**THE BRAIN'S CORRECTION, MADE LAW** (the round's headline learning): WebView's CookieManager.getCookie() INCLUDES HttpOnly cookies (Chromium's GetCookieListAsyncHelper builds the list CookieOptions::MakeAllInclusive — include_httponly set). The intermittent container-login failure was NEVER an API wall — it was (1) the construction-time retry re-seeding after the first nav, (2) every copy-open re-cloning over the container's own jar, (3) the blanket "Path=/; Secure" copy writing __Host- cookies WITH attributes Chromium rejects (a __Host- cookie written with a Domain attribute is DROPPED — the Google GAPS class died there). THE SEED-ONCE LAW now governs: a container's jar seeds EXACTLY ONCE (the copy-main clone or the fresh clear), the seed completes BEFORE the first navigation (the bounded <=1500ms wait at BOTH load doors — loadInTab the omnibox funnel + showTab's restore block), NO clone thread writes after the first nav commits (the onPageStarted marker + the skip lines), and the copy carries honest attributes (__Host-/__Secure- host-only + Secure; other names Domain=<base> once per name-family; every copy Path=/ + SameSite=None; Secure so the OAuth legs send them). The proving lines ride every leg: "container seed once=1 cookies=N hosts=M", "container seed skip=already-seeded|jar-on-disk|nav-committed", "container seed wait=<ms> state=", "container clone=manager cookies=N hosts=M httponly=- retry=1 attrs=domain+ss".

**THE GATES**: rung #184 test_v1512 (sections A-I) wired after test_v1511 + instant_load_probe_beta91 (RED 63 on the pristine beta90 worktree — scripts/v1437b91/red_settings_dot_workspaces_seed_probe.txt) + repin_gates_1512 (159 files 237->238, IDEMPOTENT; the F-run family onto the beta91 probe; the dated re-points: v1511 B1/B3 rims->dot + v1456's census selector + the teal message + the CHANGELOG-top "NAME in FILE" shape the 1511 sweep had never met) + the beta87 AND beta88 records MOVED to MAINTAINER-ARCHIVE.md (the size policy's own application — this round's own record grew the file past 60 KB, so the TWO oldest live records moved; the live file 54,663 B) + THE SECRET GATE'S OWN PLACEHOLDER LAW (secret_scan.py's R1 loader hunted the scaffolded local.properties placeholder ASK_THE_OWNER as a literal — 12 false hits on a fresh sandbox; the R3 whitelist now gates the loader, the scanner's own P0 commit). THE EVIDENCE: the FULL ladder 190/190 ALL GREEN (the fresh chunked runs; the two mid-run corpses — v1456's census pin + v1511's CHANGELOG-top shape — killed inside the round), compileDebugKotlin + compileDebugJavaWithJavac + assembleRelease BUILD SUCCESSFUL (the local APK 2,876,047 B, headroom 123,953 B; the signer cert PINNED on the local artifact; the keystore file SHA-256 0eadc7c2...edec3948 EXACT, the LEGACY password opens the store — the rotated offline value FAILS again, the store-password rotation question stays OPEN), ROBOLECTRIC 98/0/0/3 (scripts/v1437b91/robolectric_tally.txt). THE TOOLCHAIN RECALL: the recycle ate the JDK/Gradle/SDK trees + the canonical checkout AGAIN — the branch-first order law held (the local stale repos/ clone was left untouched; the canonical /home/z/my-project/bolt-browser rebuilt from local objects then fast-forwarded to 1af59cfe), setup_toolchain rebuilt the rest, and the gradle TRANSFORMS cache needed its own wipe (the metadata.bin corpse — a sibling of the workerMain law, now recorded).

**THE ROUND'S OWN DISAGREEMENTS + CATCHES** (the full set rides HANDBACK.md §6): the task book's "card-options reopen-in-container" door DOES NOT EXIST in the live tree (the seed gates ride the two REAL load doors — recorded so the next premise rides the tree); the P5 "+1sp (NOT 1.5)" reads as old+0.5f+boost (EXACTLY +1sp at the default slider); the probe-splice corpse (the first tjs replacement ate the evaluate callback — rebuilt from git's pristine); the v1460 pin break (the attrs= suffix closed the pinned literal — the concatenation keeps both); the half-applied MultiEdit on the group-row region; the two Kotlin compile corpses; the fresh-clear callback fragility; THE RUN-1 PUBLISH CORPSE (the workflow's latent capture indentation — fixed as the tracked scripts/robolectric_capture.py, the run-2 green + the 98/98 non-recurrence named in the PUBLISHED trail).

**NEXT FIELD READ** (the acceptance list): THE SEARCH READ (fast typing = no lag, ~120ms settle; the "+N more" affordance; every setting still finds); THE FONT READ (the main menu +1sp; the slider moves it); THE DOT READ (the container card's small muted dot — NO rim, NO teal underline; the folder + sheet rows join the dot language; active = halo AND dot); THE GROUP-OPEN READ (a grouped active tab opens the switcher INSIDE its folder sheet — default ON; the Appearance toggle off = the grid); THE SWITCH READ (space A with grouped + container + home tabs -> B -> back: folders, container isolation, home tabs + the last-active tab survive; "workspace switch tabs=N groups=M home=K container=L active=I"); THE CONTAINER READ (the owner's exact race: copy-open -> IMMEDIATE Google sign-in -> the login carries; the second copy-open keeps the first session; Fresh stays clean); THE TESTER READ (adblock-tester + turtlecute read numeric scores; the reason ladder names not-run/dom-empty/regex-miss/rows=0/eval-null). **ROADMAP**: THE STABLE v1.4.37 ROUND (the final regression + the About array's first 1.4.37 entries — the STABLE-ONLY law's own completion; main moves at the stable merge); the two standing owner decisions (the .so ABI set — 81,572 B; the git-history purge at c8cf8a0); the store-password rotation question; the warm-cache round; the OfflinePages batch; the next round moves beta89's record to the archive (beta87 + beta88 moved this round).

## THE BETA92 ROUND RECORD (2026-12-28, zai — Round 4 HOTFIX: THE __Secure- DOMAIN-SCOPE FIX + THE JAR-ON-DISK PROBE HARDENING + THE HANDBACK §3 REPAIR; v1.4.37-beta92 vc239, the TWELFTH GitHub-built beta)

**PUBLISHED**: SOURCE 500905196 (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta92) + RELEASES 500905245 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta92) — the order held, prerelease=true BOTH (draft=false BOTH); the APK 2,876,047 B under the 3,000,000 B law (HEADROOM 123,953 B — the runner's own line), the asset Bolt-v1.4.37-beta92.apk sha256 cb3b6fa0d0235da2be3fe443cfe7ebe4cf1fbb9be62aafd324bc327eb296bfd5 IDENTICAL on both repos' download-backs (this session's own independent anonymous download-backs — both APKs byte-identical, md5 983dfe1b34a5b5d20152ad4a60814a87 = the runner's own) and the signer cert PINNED on the downloaded-back APK (apksigner: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT; aapt2: versionCode 239 / versionName 1.4.37-beta92); /latest keeps v1.4.36 on BOTH (the endpoints redirect to the stable — a prerelease never hijacks it); main UNMOVED (bolt-browser 3db44398; the releases repo's own main c87a9d2a). THE GREEN RUN 52301343773 at the tag v1.4.37-beta92 = the head a70ac74c — ONE run, ZERO corpses: the keystore file hash PINNED + the keytool cert PINNED FIRST (before any build/sign), the live-version guard OK ("live v1.4.36 < releasing v1.4.37-beta92"), GATE SLICE [1..191] ALL GREEN (rung #185 = test_v1513, the run_gates extraction count), ROBOLECTRIC TALLY 113/0/0/3 (the runner's own line — the new baseline; the 98/0/0/3 class is dead), the secret gate CLEAN (the release body scanned too), the runner's download-backs OK, the /latest law OK. The repo-verifiable trail: scripts/v1437b92/ci_run_52301343773_trail.txt. THE SIZE POLICY'S OWN APPLICATION, TWICE: the beta89 record moved before the tag (59,589 B); this publish paragraph pushed the live file past 60 KB again, so the beta90 record moved to MAINTAINER-ARCHIVE.md too (a stub line stays).

**THE ROUND** (the brain's beta91 review of 2026-12-28, base beta91 vc238 = the head b22759c021 — ONE user-visible bug; the seed-once state machine, the conditional retry, the bounded await and the mid-flow ban UNTOUCHED, the rung pins them): (P1) THE __Secure- DOMAIN-SCOPE FIX — beta91's copyCookiesToJar forced BOTH __Host- AND __Secure- names host-only (`if (hostPrefix || securePrefix)`); __Host- must be host-only (Secure + Path=/ + no Domain), __Secure- requires only Secure, and Google's __Secure-1PSID / 3PSID / 1PAPISID / 3PAPISID are Domain=.google.com — a host-only copy reached ONE host and the cross-subdomain sign-in broke (the owner's exact symptom; beta91's own fix left it alive). The branch is `if (hostPrefix)`; __Secure- AND ordinary names ride the EXISTING Domain=<base> leg (its Secure satisfies the prefix) + Path=/ + SameSite=None, deduped per (name, base); the __Host- leg, the dedup, the attrs and the read loop are byte-identical. THE TREE'S OWN OLDER RULE ALREADY HAD IT: expireCookies (the v1.3.52 machinery) splits `secureOnly` (__Secure- OR __Host-) from `hostOnly` (__Host- only) — the beta91 copy loop had diverged from the repo's own law. The per-leg counts ride a per-THREAD tally (the pinned copyCookiesToJar signature never changed — the v1460 + v1512 era pins); both clone legs log "container copy attrs domain=<N> hostonly=<M>" (counts only — a big hostonly= that swallows the __Secure- family names the corpse). (P2) THE JAR-ON-DISK PROBE — beta91's cross-restart clobber guard could NEVER fire, and fixing only its paths would have been UNSAFE. THE UPSTREAM FACTS (android_webview, read at main + the M119/M126 tags): AwBrowserContextStore::CreateNewContext names a NON-DEFAULT profile dir `StrCat({"Profile ", NumberToString(number)})` — an auto-incremented creation-order counter (profile.counter; never reused), NOT the profile name — and records name -> dir in the WebView registry `<data dir>/pref_store` under the list pref `profile.list` ([{"name","path"}]); the jar is `Profile <n>/Cookies`. THE TWO DEFECTS: (1) the guessed bolt-container-N paths are no Chromium layout (the brain's suspicion CONFIRMED — and stronger: the dir is NOT derivable from the id at all, so a path guess is impossible by construction); (2) `file.length() > 0` never proved a non-empty jar — Chromium's cookie backend creates the Cookies SQLite file (schema and all) for a ZERO-cookie jar (an INFERENCE by honest label — the backend's table-init source was not fetched this round; SQLite's own behaviour is the verified leg), so a Fresh container leaves a multi-KB file; the path fix alone would have risked the exact false positive the brief calls WORSE (skipping a needed first seed). THE PROBE'S LAWS: the dir comes from the registry ONLY (any path not exactly "Profile <digits>" is refused — a Default, an absolute or a traversing path never resolves; every app_webview* root reads its own registry); non-empty = the cookies TABLE HAS ROWS (opened READ-ONLY); ANY doubt answers FALSE (a false negative only re-seeds as beta91 always did); a declined probe NAMES its reason: "container jar probe=no-registry|unregistered|no-jar|empty|unreadable". (P3) THE HANDBACK §3 REPAIR — every verbatim-code block in the beta91 handback was an UNFILLED placeholder (build_handback_beta91.py computed its slices and substituted ONLY the trail keys, closing each fence on the placeholder line): the brain's code-review channel shipped empty. scripts/build_handback_beta92.py re-slices the twenty beta91 regions + eleven beta92 regions and CANNOT repeat the defect (every anchor must resolve; every slice non-empty, newline-terminated and BOUNDED; every key substituted; it exits without writing while any placeholder or a malformed/unbalanced fence survives).

**THE GATES**: rung #185 test_v1513 (sections A-F) wired after test_v1512 + SimContainerJar (the house compile-and-run Sim: the beta92 law and the retired beta91 law fed the SAME input) + instant_load_probe_beta92 (RED 16 on the pristine beta91 worktree — scripts/v1437b92/red_container_cookie_probe_beta92.txt) + ContainerCookieJarTest (the V4 law — Robolectric behaviour probes over the REAL copy loop + the REAL jar probe, a REAL SQLite jar, a Chromium-shaped registry: 5 of 13 RED on the beta91 CODE, 15/15 GREEN here) + repin_gates_1513 (the 238->239 sweep; the F-run family onto the beta92 probe; the dated G13 re-point; IDEMPOTENT). THE ROBOLECTRIC BASELINE MOVES: 98 -> 113 (+15 behaviour probes). THE SIZE POLICY'S OWN APPLICATION: the beta89 record MOVED to MAINTAINER-ARCHIVE.md (a stub line stays).

**THE EVIDENCE**: THE PRISTINE BASELINE — the FULL ladder on the UNTOUCHED beta91 tree read 190/190 (185 green in the first pass + the 5 zxing/commonmark jar-reachability gates a fresh sandbox pays until its first Gradle resolve). THE FINAL TREE — the FULL ladder 191/191 ALL GREEN (the run_gates extraction count; rung #185 = test_v1513); ROBOLECTRIC 113/0/0/3 — the exact new baseline (scripts/v1437b92/robolectric_tally.txt, counted from the result XMLs; the 3 skipped are CanvasPairTest's, unchanged); assembleRelease BUILD SUCCESSFUL: the local APK 2,876,047 B, HEADROOM 123,953 B under the 3,000,000 B law (the hard 6,000,000 B cap PASS) — the SAME byte count as beta91 by a ZIP-ALIGNMENT COINCIDENCE, verified entry by entry against the published beta91 asset (its own sha256 19b4ed80...bbc40a confirmed by download-back): classes.dex GREW +891 B compressed (AndroidManifest +1, the two baseline profiles +1 each = +894 B of entries) and the entry padding absorbed it (the central directory starts at the identical offset 2,832,244 in both) — sha256 ed67c6fe388f7037..., a DIFFERENT artifact; the signer cert PINNED on the local artifact (apksigner: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT); versionCode/versionName 239/1.4.37-beta92 inside the APK; secret_scan CLEAN on every push.

**THE ROUND'S OWN DISAGREEMENTS + CATCHES** (the full set rides HANDBACK.md §6): P2's frame was too narrow — the brief allowed the conservative fallback "if the mapping is not reliably resolvable"; it IS resolvable (the registry), so the probe is real, and the brief did not name the file-length fallacy (the path fix alone was unsafe); the brief's "__Secure- ... MUST flow across ... youtube.com" is imprecise (youtube.com is a different registrable domain — the fix restores the .google.com subdomains; a YouTube sign-in rides the accounts.google.com leg); removing the securePrefix local left test_v1512's G13 GREEN-VACUOUS (an unrelated expireCookies line keeps the substring — a pin that cannot fail is not a pin; re-pointed dated); THE SWEEP'S OWN CATCH: the G13 dated re-point's first literal lost the gate's backslashes, so the sweep ran "idempotent" while applying NOTHING — caught by reading the gate after the sweep, never by the count alone; THE BUILDER'S OWN CATCH: its first run shipped a RUNAWAY slice (an end anchor with the wrong indent matched a try 300 lines below) — slices are BOUNDED now and the bound is set from a report of every slice's size; Robolectric 4.13's RoboCookieManager has NO notion of a Domain attribute (it matches a cookie by endsWith on the setting host — it even returns a subdomain's host-only cookie for the parent URL, which real Chromium never does), so the P1 probes assert on the LINES the real loop emits and evaluate their scope by the spec's domain-match; THE SIGNING: the keystore hash 0eadc7c2...edec3948 + the cert BC:D5:7E:B4...:8A:E4 EXACT before any signing; the LEGACY password opens the store, the rotated offline value FAILS keytool (the standing open question; the brief's named "Bolt Signing Backup from ZAi" file was not in this sandbox's upload — the value named in the session's own caveat opened it). THE ENVIRONMENT LESSONS (a fresh sandbox): build.gradle wires the Aliyun Robolectric mirror ONLY when /home/z/my-project/robolectric-deps EXISTS — the first testDebugUnitTest run fetched from Maven Central and died on HTTP 429 ("Failed to fetch maven artifact ... android-all-instrumented"); the mkdir IS the manual step recipe #5 lacks; and the zxing/commonmark jar-reachability class (5 baseline gates) clears on the first Gradle resolve.

**THE HONEST LIMITS**: P2's DEVICE leg is not device-verified (no device/emulator here): the registry layout is upstream-read + the owner's own cache-guard line ("Profile 2=" is a real directory on the RMX2020) + a real SQLite file under Robolectric; what only the field answers is whether the DEVICE's SQLite opens Chromium's cookie file READ-ONLY while WebView holds it — a "no" lands as "container jar probe=unreadable" and costs only the beta91 behaviour (a re-seed), never a false skip. The copy loop still widens a HOST-ONLY __Secure- cookie of main to Domain=<base> in the container (the public getCookie exposes no scope — the same treatment every ordinary name always got).

**NEXT FIELD READ** (the acceptance list, the owner's direct read on the RMX2020): THE CONTAINER READ (signed in to Google in MAIN -> "Copy of main" -> IMMEDIATELY accounts.google.com or a Google sign-in site -> www.google.com: the session carries ACROSS the subdomains, no cookie-error loop; the log: "container seed once=1 cookies=N hosts=M" then "container copy attrs domain=<N> hostonly=<M>" with the SMALL hostonly count); THE CROSS-RESTART READ (use the container, kill the app from recents, reopen, "Copy of main" on the SAME container: "container seed skip=jar-on-disk", the session survives; "container jar probe=unreadable" names the device's SQLite class; "unregistered" names Chromium's registry lag; "empty" is the honest first seed); THE FRESH READ ("Fresh" stays clean — "container seed once=1 fresh=1"; a later copy-open on that id seeds). **ROADMAP**: THE STABLE v1.4.37 ROUND (the owner's two reads + any corpse each diag names; the About array's first 1.4.37 entries — the STABLE-ONLY law's own completion; main moves at the stable merge); the two standing owner decisions (the .so ABI set — 81,572 B; the git-history purge at c8cf8a0); the store-password rotation question (re-issue the offline backup to match whichever value the owner means); the warm-cache round; the OfflinePages batch.

## THE BETA93 ROUND RECORD (2026-12-29, zai — Round 4 HOTFIX 2: THE SETTINGS-SEARCH CRASH + THE GOOGLE CONTAINER FIX; v1.4.37-beta93 vc240, the THIRTEENTH GitHub-built beta)

**THE ROUND** (the brain's beta92 review of 2026-12-29, base beta92 vc239 =
the head a1575978 — the owner's RMX2020 passed beta92's B/C/D/E; TWO real
bugs remained. The seed-once machine, the conditional retry, the bounded
await and the mid-flow ban are UNTOUCHED (the brain's own fence; the
beta92 rung pins them, the new rung re-pins the head).

**P1 THE SETTINGS-SEARCH CRASH — THE ROOT CAUSE**:
SettingsHomeActivity.bindResultRow keyed its pooled rows with FRAMEWORK
ids (android.R.id.icon / title / text1). View.setTag(int, Object) refuses
any key whose package byte is not 0x7f ("The key must be an
application-specific resource id") — the FIRST pooled-row rebind (the
first settings-search keystroke) threw IllegalArgumentException. THE LAW:
a keyed tag's key is ALWAYS an application id (res/values/ids.xml:
sh_pool_icon / sh_pool_title / sh_pool_cat), setTag and getTag AGREE, and
the pool's no-reinflate behaviour stays. WHY beta92's green run missed it:
the gate built the activity but never typed a SECOND keystroke — a pooled
rebind was never driven. THE GATE NOW DRIVES IT: SettingsSearchPoolTest
(2/2) binds a pooled row, rebinds the same slot, reads the tags back, and
shows the framework ids throwing.

**P2 THE GOOGLE CONTAINER FIX — THE TWO-MECHANISM FINDING**: (a) beta92's
file-level DB clone was INERT — it wrote `Profiles/<name>` and `<name>`
under the WebView root, dirs no Chromium layout reads, so a container
never held a faithful Google set and the lossy loop's guessed copies
were all it had. The clone is now REGISTRY-AWARE: the profile is
registered BEFORE the clone; the destination is the REAL `Profile <n>`
dir — the pref_store registry for an existing profile, else exactly ONE
fresh unregistered `Profile <n>` dir numbered counter+1 (the registry
lags ~1 s behind a brand-new profile); it runs ONLY when the destination
has NO live Cookies DB and ONLY for a Copy-of-main open (allowDbClone /
withdrawDbClone, one-shot — a Fresh open never clones), under a
read-only SQLite read transaction (-journal + -wal copied, never -shm).
(b) Google's auth cookies are HttpOnly and Chromium REFUSES an app
setCookie over an HttpOnly cookie (upstream cookie_monster.cc,
MaybeDeleteEquivalentCookieAndUpdateStatus: skip_httponly && IsHttpOnly ->
EXCLUDE_OVERWRITE_HTTP_ONLY) — an expire-line "clear Google auth cookies"
could NEVER work. THE LAW: the recovery clear is a ROW DELETE on the
container's own jar BEFORE its WebView constructs (the jar is not loaded
yet), once per container per version; the CookieManager sweep stays as the
non-HttpOnly belt; a fresh clone is marked never wiped; a locked jar is
never marked (retries). And the lossy copy SKIPS the Google family
(isGoogleAuthBase: google.<tld> + youtube.com) — every other site keeps
its carryover. PROOF: ContainerCloneTest 18/18 on REAL SQLite jars +
Chromium-shaped registries; ContainerCookieJarTest 16/16. THE LOOP
REVIEW'S TWO CATCHES (zai's own first cut, fixed before the tag): the
sweep fell back to the DEFAULT profile's CookieManager when the
container's own was unavailable — it could have expired Google cookies
in the user's MAIN jar (now: no profile manager -> no sweep); and the
two-label base rule missed ccTLDs such as google.com.pe (now a host-level
predicate rides the skip).

**THE ROUND'S OWN DISAGREEMENTS + CATCHES** (the full set rides
HANDBACK.md §6): (1) the brief's leg 3 rode the CookieManager — refuted
with the upstream source + the Robolectric probe (the shadow refuses the
delete too); (2) the brief's clone was unconditional on a Copy-open — a
Fresh open would have received main's cookies when the cleared jar's file
appeared late (the want gate); (3) the registry cannot resolve a
brand-new profile synchronously (the fresh-dir rule, never a wait/guess);
(4) the brief's test_v1460 pin literal named the retired clone's shape —
a DATED re-point in repin_gates_1514, the law unchanged.

**THE HONEST LIMITS**: the Google RED->GREEN on the DEVICE is the owner's
run (no device/emulator here): the registry layout is upstream-read +
the owner's own "Profile 2=" cache-guard line; the HttpOnly wall is
upstream-read, not device-measured. A live Chromium context that already
holds a container's jar in memory keeps its HttpOnly cookies until the
process restarts (the rows on disk are gone; the next load is clean).

**NEXT FIELD READ** (the acceptance list, the owner's direct read on the
RMX2020): (1) settings: type a search — no crash, rows rebind; (2) Google:
signed in to Google in MAIN -> "Copy of main" -> accounts.google.com shows
the SIGNED-IN state, a sign-in completes and STICKS across a restart;
(3) a Fresh container starts with NO Google session; (4) other sites
carry over as before; (5) the DevLog carries `container clone=db
files=<N> dir=Profile <n> how=<reason> lock=<0|1>`, `container copy
google-skipped=1 hosts=<N>`, `container recovery google n=<n>
cloned=<0|1> db=<rows> swept=<N> marked=<0|1>`, `container jar
probe=<reason>`.

**PUBLISHED**: SOURCE 501214979 (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta93) + RELEASES 501215044 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta93) (prerelease=true BOTH, the order held), APK 2,892,563 B under the 3,000,000 B law (HEADROOM 107,437 B — the runner's own line), the asset Bolt-v1.4.37-beta93.apk sha256 677b12b6ed31c330420f284c23f2d299a8a23518f43760066f6955004c88651b IDENTICAL on both repos' download-backs (zai's own anonymous download-backs byte-identical, md5 1f099b1c3fe06dab2638b87357fdfaba = the runner's own; the signer cert PINNED on the downloaded-back APK: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT; aapt2: 240/1.4.37-beta93); /latest keeps v1.4.36 (vc150) on BOTH; main UNMOVED (bolt-browser 3db44398). THE CI RUN 52344395279 at the tag = the head 470934a2 — ONE run, ZERO corpses: the keystore file hash PINNED + the keytool cert PINNED before any build/sign, GATE SLICE [1..192] ALL GREEN, ROBOLECTRIC TALLY 134/0/0/3, APK HEADROOM 107,437 B, the /latest law OK. THE GATES: rung #186 test_v1514 (A-G) wired after test_v1513 + instant_load_probe_beta93 (RED 12 on the pristine beta92 worktree) + repin_gates_1514 (162 files; idempotent 0) + Sim none this round (the behaviour rides Robolectric). The repo-verifiable trail: scripts/v1437b93/ci_run_52344395279_trail.txt (the local legs: ladder_192_final_470934a2.txt, robo_134.txt, local_build_240.txt; the pristine REDs: red_probe_beta93_pristine_a1575978.txt, red_robo_pristine_settings_google.txt, red_robo_pristine_clone_compile.txt). THE TAG rides at 470934a2; this records commit follows it (the beta92 convention).
