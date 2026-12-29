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

## THE BETA94 ROUND RECORD (2026-12-29, zai — Round 4 HOTFIX 3: THE FAITHFUL DB-CLONE REFRESH — lossy = complete fallback + the readback diag; v1.4.37-beta94 vc241, the FOURTEENTH GitHub-built beta)

**THE ROUND** (the brain's beta93 review of 2026-12-29, base beta93 vc240 =
the head 81e22996). THE DECISIVE FINDING (brain-verified, upstream-read):
WebView's cookie encryption uses a FIXED, process-wide key — Chromium's
PosixKeyProvider (PBKDF2 "peanuts"/"saltysalt", the v10 tag), initialized
once in AwBrowserProcess and shared by ALL profiles — so a raw Cookies-DB
clone between profiles decrypts perfectly and carries EVERY cookie with
its original attributes. THE LAW: the faithful DB clone IS the carryover;
the lossy CookieManager copy is an attribute-guessing hack and a COMPLETE
FALLBACK only. beta93 had strangled the faithful path three ways: its
clone refused to overwrite an existing dest (the owner's mangled
container never got the faithful jar), its lossy copy skipped Google, and
its recovery clear deleted Google rows.

**P1 — THE ONE-TIME DB REFRESH**: on a Copy-of-main open (the one-shot
want), an EXISTING dest Cookies DB refreshes ONCE per container per
version (marker ctrDbRefresh241 in the app prefs) and ONLY when no
sibling tab of this container holds a live WebView (TabManager tabs:
profileId==n && web!=null; otherwise how=exists-live, never marked — it
retries once the sibling is gone). The old Cookies/-wal/-journal/-shm are
deleted BEFORE main's snapshot lands; the marker follows the snapshot.
NEVER a live DB. A brand-new container clones as before; a restore and a
Fresh never clone.

**P2 — THE LOSSY = COMPLETE FALLBACK**: the beta93 Google-skip block,
the Google predicates and the whole recovery clear are DELETED (the
methods too — a dead Google-only wipe is a loaded footgun); the fallback
carries every visited site. createContainerWeb records a carried clone
(Tab.DB_CLONED, dbCloneCarried); the lossy call site then SKIPS the
lossy copy and resolves the seed DONE + counts the latch
("container seed skip=db-clone"); the pinned beta91 seed line stays
byte-exact. A Fresh open withdraws the flag.

**P3 — THE READBACK DIAG**: "container jar readback google=N accounts=N
chess=N via=<db-clone|lossy|retry>" — the container's OWN profile
CookieManager (resolved on the UI thread; the three reads on a background
thread — CookieManager has no async getCookie), three FIXED hosts,
cookie-NAME counts only, written logSync. It rides all three seed lanes.

**THE ROUND'S OWN DISAGREEMENTS** (the full set rides HANDBACK.md §6):
(1) THE REFRESH CANNOT TELL MANGLED FROM FINE — beta91's law "a seeded
container NEVER re-clones (the clobber is dead)" is suspended ONCE by
this version: every existing container's own session is replaced by
main's jar at its next Copy-open, including containers that held a
deliberately different account. The brief's explicit order; the owner's
decision to live with. (2) the sibling check cannot see a Chromium context
still closing after its last WebView died (teardown is async) — a copy
racing that final flush is the honest limit; lock=0 names a copy taken
without the read lock. (3) test_v1514's retired pins (the skip, the
recovery clear) got DATED re-points in repin_gates_1515 — never
green-vacuous pins. (4) the seed machine's own toast ("keeping its
existing logins") still fires for a jar-on-disk Copy-open while the
refresh replaces that jar — cosmetic; the seed machine is NOT touched.

**THE HONEST LIMITS**: the device RED->GREEN is the owner's run (no
device/emulator here): the fixed-key claim is upstream-read (the brain's
finding) + the owner's own field evidence; the refresh is proven on a
REAL SQLite file under Robolectric (a stale dest replaced byte-exact, a
live sibling refused), never on the device's live WebView.

**NEXT FIELD READ** (the owner's direct read on the RMX2020): (1) a
Copy-of-main open of the EXISTING container (2): the DevLog carries
`container clone=db files=1 dir=Profile <n> how=refresh lock=<0|1>`,
`container seed skip=db-clone`, `container jar readback google=<N> accounts=<N>
chess=<N> via=db-clone` with N > 0 — Google AND chess.com signed in with
NO re-sign-in, and still signed in after a restart; (2) a FRESH
container: no clone line / how=nowant, readback all zeros; (3) other
sites carry as before; (4) a second Copy-open of the same container:
how=exists (refreshed once, then left alone).

**PUBLISHED**: SOURCE 501831300 (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta94) + RELEASES 501831339 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta94) (prerelease=true BOTH, the order held), APK 2,876,175 B under the 3,000,000 B law (HEADROOM 123,825 B — the runner's own line), the asset Bolt-v1.4.37-beta94.apk sha256 4522d73f87c529b40a4a2f0938c70b1b84d998a38e80f5cfa69a239b4dddddd5 IDENTICAL on both repos' download-backs (zai's own anonymous download-backs byte-identical, md5 9bc379a1de91bdc44ac3c23243b331c5 = the runner's own; the signer cert PINNED on the downloaded-back APK: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT; aapt2: 241/1.4.37-beta94); /latest keeps v1.4.36 (vc150) on BOTH; main UNMOVED (bolt-browser 3db44398). THE CI RUN 52442056748 at the tag = the head 09acf156 — ONE run, ZERO corpses: the keystore file hash PINNED + the keytool cert PINNED before any build/sign, GATE SLICE [1..193] ALL GREEN, ROBOLECTRIC TALLY 131/0/0/3, APK HEADROOM 123,825 B, the /latest law OK. THE GATES: rung #187 test_v1515 (A-F) wired after test_v1514 + instant_load_probe_beta94 (RED 10 on the pristine beta93 worktree) + repin_gates_1515 (162 files; idempotent 0; test_v1514's retired skip/recovery pins onto ABSENCE pins, test_v1460's exists-gate onto the refresh gate). THE LOOP REVIEW'S CATCH (the first full ladder's ONE failure): test_v1514 G2 still expected the RETIRED recovery slice in the handback — a dated re-point, and the handback now carries the beta93 search-crash fix as STANDING slices (§3.0). The repo-verifiable trail: scripts/v1437b94/ci_run_52442056748_trail.txt (the local legs: ladder_193_final_09acf156.txt, robo_131.txt, local_build_241.txt; the pristine REDs). THE TAG rides at 09acf156; this records commit follows it (the standing convention).

## THE BETA95 ROUND RECORD (2026-12-29, zai — Round 4 HOTFIX 4: THE FAITHFUL DECRYPT-COPY; v1.4.37-beta95 vc242, the FIFTEENTH GitHub-built beta)

**THE ROUND** (the brain's beta94 review of 2026-12-29, base beta94 vc241 =
the head 01671bf5). THE DECISIVE FIELD FACT: the owner's beta94 log read
"container jar readback … via=lossy" with NO "container clone=db" line —
the file-level DB clone never fired on the device (its dest-dir resolution
failed: "jar probe=unregistered"), so the lossy getCookie copy ran, and
getCookie returns name=value only: it can NEVER carry HttpOnly / Domain /
SameSite faithfully. Google AND chess.com were mangled again.

**P1 — THE FAITHFUL DECRYPT-COPY (core/CookieDb, the PRIMARY carryover)**:
main's own Cookies SQLite DB (the reliable location: Default/Cookies, then
the root Cookies, every app_webview* root) is copied with -wal + -shm to a
private temp dir, read row by row, every value DECRYPTED with WebView's
FIXED OSCrypt key — upstream posix_key_provider.cc: tag "v10", key =
PBKDF2-HMAC-SHA1(1, "peanuts", "saltysalt") = fd621fe5a2b402539dfa147ca9272778,
AES-128-CBC, IV = 16 spaces, PKCS padding (crypto/aes_cbc.cc); a v24 row's
SHA256(host_key) prefix is VERIFIED ON THE RAW BYTES then skipped
(sqlite_persistent_cookie_store.cc); current Chromium's empty-password
decrypt fallback rides too — and every live cookie is re-set into the
CONTAINER's own profile CookieManager as a real Set-Cookie line built from
the columns (Path / Domain / Secure / HttpOnly / SameSite / Expires). THE
LAWS THIS ROUND LEARNED: (a) the hash prefix is raw bytes — decoding it
as UTF-8 text BEFORE comparing mangles it (zai's own first cut failed its
own round-trip test on exactly that); (b) CookieManager.setCookie(url,
line) returns VOID — the boolean verdict exists only on the callback form
(the copy issues it and ONE bounded latch answers every verdict); (c) the
temp copy opens READWRITE (ours), so SQLite may rebuild a stale wal-index.
The lossy getCookie copy is the LAST RESORT only (DB absent/unreadable or
nothing decrypted); the mid-flow ban asks every 32 rows and an ABORT
writes nothing, not even the fallback.

**P2 — THE FRAGILE PATHS RETIRED**: the file-level dest-dir clone
(cloneDefaultCookieDb / freshProfileDir / the beta94 refresh / the want
doors / the carried flag) is deleted from Tab + its wiring; the decrypt-
copy needs no directory at all. The seed-once skip (already-seeded /
jar-on-disk) stays.

**P3 — THE READBACK**: "container jar readback google=N accounts=N
chess=N via=<decrypt|lossy>" + "container decrypt rows=N set=M fail=K
skip=N chips=N dbver=V why=<word> ms=N" — counts only.

**THE ROUND'S OWN DISAGREEMENTS** (the full set rides HANDBACK.md §6):
(1) THE OWNER'S EXISTING MANGLED CONTAINER IS NOT REPAIRED by beta95: the
seed-once jar-on-disk skip keeps it as is (the brief keeps that skip on
purpose); the fix reaches a NEW Copy-of-main container (or the old one
after a Fresh clear + an app restart). (2) CHIPS rows are SKIPPED, not
written with a bare "Partitioned" (the brief's shape): the partition key
cannot be set from the app, so the write would land in the wrong
partition or be refused. (3) the beta94 one-time refresh — the only
mechanism that repaired an EXISTING container — is gone with the clone.
(4) six older rungs (test_v1460..v1463 in spirit, v1514, v1515) pinned
the retired clone as law: dated ABSENCE re-points, never green-vacuous.

**THE HONEST LIMITS**: the device RED->GREEN is the owner's run (no
device/emulator here); the crypto is upstream-read + proven on a REAL
SQLite jar the test encrypts itself; whether the DEVICE's setCookie path
honours HttpOnly from the app is the brain's upstream reading
(cookie_manager.cc, MakeAllInclusive) — the readback + a Google sign-in
that STICKS is the proof. The temp copy of a LIVE WAL database can race
Chromium's own checkpoint (a torn copy answers why=unreadable, then the
lossy fallback).

**NEXT FIELD READ**: a NEW Copy-of-main container: the DevLog carries
`container decrypt rows=<~800> set=<N> fail=<small> dbver=<V> why=ok`,
`container mode=copy … verdict=decrypt`, and `container jar readback
google=<N> accounts=<N> chess=<N> via=decrypt` with N > 0 — Google AND
chess.com signed in with NO re-sign-in, and still signed in after a
restart; a Fresh container stays clean; other sites carry.

**PUBLISHED**: SOURCE 501974616 (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta95) + RELEASES 501974672 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta95) (prerelease=true BOTH, the order held), APK 2,892,559 B under the 3,000,000 B law (HEADROOM 107,441 B — the runner's own line), the asset Bolt-v1.4.37-beta95.apk sha256 d67e33fe9eba8e07caf9d827d53d7e413f0aeea52b0975362f7e8c30fc3ea688 IDENTICAL on both repos' download-backs (zai's own anonymous download-backs byte-identical, md5 6c6d3347aa16336100a57537d9ccca13 = the runner's own; the signer cert PINNED on the downloaded-back APK: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT; aapt2: 242/1.4.37-beta95); /latest keeps v1.4.36 (vc150) on BOTH; main UNMOVED (bolt-browser 3db44398). THE CI RUN 52464789397 at the tag = the head e46194f0 — ONE run, ZERO corpses: the keystore file hash PINNED + the keytool cert PINNED before any build/sign, GATE SLICE [1..194] ALL GREEN, ROBOLECTRIC TALLY 127/0/0/3, APK HEADROOM 107,441 B, the /latest law OK. THE GATES: rung #188 test_v1516 (A-F, SimDecrypt compiled + run by E4) wired after test_v1515 + instant_load_probe_beta95 (RED 17 on the pristine beta94 worktree) + repin_gates_1516 (idempotent 0; THREE older rungs' clone sections onto ABSENCE pins — test_v1460, test_v1514, test_v1515). THE LOOP REVIEW'S CATCH (P4): locateMainDb could read a suffixed (incognito) root's jar as main's — the PLAIN app_webview root now wins, with a test. The repo-verifiable trail: scripts/v1437b95/ci_run_52464789397_trail.txt (the local legs: ladder_194_final_e46194f0.txt, robo_127.txt, local_build_242.txt; the pristine REDs). THE TAG rides at e46194f0; this records commit follows it (the standing convention).
