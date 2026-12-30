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
## THE BETA98 ROUND RECORD (2026-12-29, zai — Round 4 HOTFIX 7: THE CLOBBER GUARD — the carried jar is sealed; v1.4.37-beta98 vc245, the EIGHTEENTH GitHub-built beta) — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy (the beta101 round's own application, ordered by the brief); its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA99 ROUND RECORD (2026-12-29, zai — Round 4 HOTFIX 8: THE SHARED JAR — a Copy-of-main container shares main's LIVE cookie jar; v1.4.37-beta99 vc246, the NINETEENTH GitHub-built beta) — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy (the beta102 round's own application, ordered by the brief); its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA100 ROUND RECORD (2026-12-29, zai — Round 4 HOTFIX 9: THE FILE-CLONE SEED — the owner's law restored; v1.4.37-beta100 vc247, the TWENTIETH GitHub-built beta) — the record MOVED to MAINTAINER-ARCHIVE.md per the size policy (the beta103 round's own application, ordered by the brief); its laws ride THE PRESERVATION LIST and the era rungs)

## THE BETA101 ROUND RECORD (2026-12-29, freebuff — Round 4 HOTFIX 10: THE WHOLE-PROFILE SEED + THE NEW PROFILE NAMESPACE; v1.4.37-beta101 vc248, the TWENTY-FIRST GitHub-built beta)

**THE ROUND** (the owner's beta100 field log, base beta100 vc247 = the head
effddce4). THE FIELD FACT: `container open n=2 mode=copy jar=seeded
multiprofile=1` → `container seed wait=1502 state=cap` → `container seed
clone skip=unresolved` → `webview= door=container name=bolt-container-2
active=bolt-container-2` → `container seed readback google=35 accounts=42
chess=55`; Google showed "problem with your cookies" and chess.com "Looks
like you're logged out!". ROOT CAUSE (confirmed, two parts): (a) the open
reused the slot's old beta92-98 profile name "bolt-container-2" — its
"Profile <n>" dir pre-existed, so the dir-diff saw no new dir, and
pref_store's profile.list is flushed lazily (no entry in-session) → the
seed skipped and the tab attached to the POISONED half-filled jar; (b) a
Cookies-only copy is not a login — Google and chess.com bind the session
to Local Storage / IndexedDB state too, and CHIPS/attributes only survive
a store-level copy.

**THE FIX** —
(P1) THE NEW PROFILE NAMESPACE: every container open (Copy AND Fresh)
allocates a brand-new WebView profile name `bolt-cv2-<slot>-<gen>`
(Tab.allocContainerProfileName), persisted per slot in SharedPreferences
`bolt_container_profiles` (key `p<n>`, commit). Chromium's
PrepareNewContext creates a brand-new "Profile <n>" dir for a new name
synchronously → the seed's dir-diff ALWAYS resolves the dest. Tab.
cookieManagerFor(n) resolves the slot's mapped name from the static
CONTAINER_PROFILE_NAMES map (legacy `bolt-container-<n>` stays as the
fallback and the pinned line stays byte-exact); clearContainerProfile
uses the mapped name; containerSeedReadback reads the mapped manager
(containerJarReadback untouched, dead history). Legacy poisoned jars are
never reused; a restored legacy container tab lazily allocates a clean
new profile (allocContainerProfileName). buildWeb's line
`CookieManager cm = cookieManagerFor(profileId);` stays byte-exact.
(P2) THE WHOLE-PROFILE SEED: after getOrCreateProfile(name) and BEFORE
the WebView constructs, seedContainerFromMain copies main's WHOLE login
state: copyCookieSnapshot (Cookies + -wal + -shm under the read-only
cursor — unchanged) PLUS copyProfileStorage: recursive copy of Local
Storage, Session Storage, IndexedDB, databases, Service Worker,
blob_storage, shared_proto_db from Default/ into the new profile dir
(bounded 4000 files, 24 MB/dir, 48 MB total; LOCK/LOG/LOG.old skipped;
classic streams, API 24-safe; never a half-copied dir). The gate is
unchanged (never a populated jar; only our own zero-row jar in a
session-new dir is replaced); failure deletes the partial seed
(deleteSeedCopy) and leaves the container EMPTY + isolated. The diag
line gains `store=<files>`; outcome array widened to 6 elements
{files, dir, via, lock, reason, store-files}.
THE PROBES: ContainerSeedTest +3 (wholeProfileSeed_copiesStorageDirsBeside
Cookies, containerProfileNames_areNewNamespace_uniqueAndPersisted,
unmappedSlot_allocatesANewNamespaceProfile) → Robolectric baseline
140/0/0/3; SimSeedClone rewritten to model the new namespace + whole-
profile copy (ALL GREEN); the new gate test_v1522 (A–F); the
RED->GREEN instrument instant_load_probe_beta101 (RED on pristine
beta100 effddce4); repin_gates_1522 sweeps the 247/beta100 pins to
248/beta101, re-points every live rung's probe invocation onto
instant_load_probe_beta101, and relabels both CI copies' Robolectric
baseline. No About-index slide (stable-only array law).

**PUBLISHED**: SOURCE 502819667 (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta101) + RELEASES 502819785 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta101) (prerelease=true BOTH, the order held), APK 2,876,127 B under the 3,000,000 B law (HEADROOM 123,873 B), the asset Bolt-v1.4.37-beta101.apk sha256 32fe194abc2e4f7f4fe6fee6c1038f7d38e0598f531c308b0906abd71e6485fe (md5 6940416eaa1164c928a9d62192bf2eb4; anonymous download-back byte-identical on BOTH repos; aapt2 badging versionCode 248 / versionName 1.4.37-beta101); the signer cert PINNED on the downloaded APK: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT (apksigner, verified on the download-back); /latest keeps v1.4.36 (vc150); main UNMOVED. THE CI RUN 52581256215 (the tag v1.4.37-beta101 at the head 5ec553ef) completed SUCCESS. GATE SLICE [1..200] ALL GREEN + Robolectric 140/0/0/3 + the launch smoke before the release (scripts/v1437b101/: release_run.txt, trail_extract.txt, publish_meta.json, red_probe_beta101_pristine_effddce4.txt, ladder_pretag.txt, robo_tally.txt, apk_local.txt, cert_pin.txt, probe_green_worktree.txt). THE TAG rides at 5ec553ef; this records commit follows it (the standing convention — the wip push carries both). TAG TRAIL: the tag was created at 5ec553ef by the one-off tag-bootstrap workflow on the temporary branch ci/mktag-b101 (GITHUB_TOKEN tag push + workflow_dispatch with input tag=v1.4.37-beta101); the wip tree and the tag tree carry no trace of it.

## THE BETA102 ROUND RECORD (2026-12-30, freebuff — Round 4 HOTFIX 11: THE ORPHAN SWEEP + THE NO-WAIT DOOR; v1.4.37-beta102 vc249, the TWENTY-SECOND GitHub-built beta)

**THE ROUND** (the owner's beta101 field log — "Everything seems to work
fine"; base beta101 vc248 = the head 5ec553ef). THE FIELD LOG: `container
open n=2 mode=copy jar=seeded multiprofile=1` → `container seed wait=1501
state=cap` → `container seed clone files=20 dir=Profile 6 via=new-dir
lock=1 store=19` → `webview= door=container name=bolt-cv2-2-my9182sv-1` →
`container seed readback google=17 accounts=24 chess=30`. Logins carry over
and stay isolated (owner-confirmed). THE TWO COSTS THE ROUND NAMED: (a)
every container open allocates a brand-new profile dir and a Copy open
seeds up to ~48 MB into it; the previous dir is never deleted — app
storage grows with every open; (b) the first navigation burned the full
1500 ms seed-wait cap for a copy seed that had not started yet (its clone
runs synchronously inside the WebView construction that follows).

**THE FIX** —
(P1) THE ORPHAN SWEEP: Tab.pruneContainerProfiles(Context) sweeps
registered `bolt-cv2-*` profiles (pref_store profile.list, path matching
"Profile <k>") whose name no slot maps. Kept = every persisted p<n> in
SharedPreferences "bolt_container_profiles" + the in-memory cache. Legacy
`bolt-container-*`, foreign names, Default, unregistered dirs and every
mapped profile stay untouched; a missing/big/unparsable registry skips that
root (never a guess); 512 entries / 32 deletions per sweep; a daemon thread
scheduled by allocContainerProfileName; diag `container profiles prune
removed=<N>`. The registry is NOT rewritten (Chromium holds it in memory —
an edit would be undone; a stale entry whose dir is gone is harmless).
(P2) THE NO-WAIT DOOR: Tab.seedCopyArmed(int) reads the one-shot copy want;
awaitContainerSeed returns at once while the copy seed is still ARMED (no
WebView exists yet to navigate — the clone lands synchronously in buildWeb
→ createContainerWeb before the WebView + the first load). The 1500 ms
latch still bounds the fresh clear (async).

**PROBES/GATES**: ContainerSeedTest +3 (Robolectric 143/0/0/3, 28 classes):
orphanedContainerProfiles_arePruned_mappedOnesKept,
prune_skipsUnreadableRegistry_neverDeletes,
seedCopyArmed_tracksTheOneShotWant; rung #195 test_v1523 (A-F);
instant_load_probe_beta102 (RED 9 on pristine beta101 5ec553ef, GREEN
here); repin_gates_1523 (idempotent; 248/beta101 → 249/beta102; probe
re-points; CI Robolectric label 143/0/0/3 on both byte-identical workflow
copies); HANDBACK.md rebuilt (anchor-sliced); the beta99 record archived.

**PUBLISHED**: SOURCE 502883107 (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta102) + RELEASES 502883203 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta102) (prerelease=true BOTH, the order held), APK 2,876,127 B under the 3,000,000 B law (HEADROOM 123,873 B), the asset Bolt-v1.4.37-beta102.apk sha256 e9c423185e2fab961651c34c4700c772ca406265833d937583c5400a7983a841 (md5 385fd60504dddd15569675f1c15c986a; the anonymous download-back byte-verified on BOTH repos), aapt2 badging versionCode 249 / versionName 1.4.37-beta102; the signer cert PINNED on the staged APK: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT (apksigner, verified after); /latest keeps v1.4.36 (vc150) on BOTH; main UNMOVED (bolt-browser 3db44398). THE CI RUN 52590867456 at the tag = the head d252b23b, completed SUCCESS (started 2026-12-29T18:56:05Z, finished 19:05:58Z; the full gate ladder + Robolectric steps passed on the runner). LOCAL LADDER 190/201 pass, the 11 diffs env-only; Robolectric 143/0/0/3 over 28 classes; SECRET GATE CLEAN. THE TAG rides at d252b23b; this records commit follows it (the standing convention — the wip push carries both). EVIDENCE: scripts/v1437b102/ (red_probe_beta102_pristine_5ec553ef.txt [RED 9], ladder_pretag.txt, robo_tally.txt, apk_local.txt, probe_green_worktree.txt, secret_scan.txt, release_run.txt, trail_extract.txt, apk_sha256.txt, apk_md5.txt, cert_pin.txt, publish_meta.json).

## THE BETA103 ROUND RECORD (2026-12-30, freebuff — Round 4 HOTFIX 12: THE API-24 SAFE ROUND + THE IMPORT KEEP; v1.4.37-beta103 vc250, the TWENTY-THIRD GitHub-built beta)

**THE ROUND** (base beta102 vc249 = the head d252b23b; an audit of the whole
tree for daily-use, performance and compatibility bugs before the stable).
THE FINDING (minSdk 24 — Android 7.0/7.1 — and NO core library desugaring):
the live source still called library APIs that only exist from API 26+, so
on Android 7.x they throw at runtime — java.nio.file.Files.readAllBytes
(Diag tail + lastSessionSummary → copied log empty), java.nio.file.Files.move
(BoltApp backup-import apply; PasswordVault save → every password save
failed), java.nio.file.Files.copy (CookieDb jar copy), String.join
(FilterEngine $badfilter canon; BrowserActivity spec preconnect diag),
java.time.LocalTime (NightScreen.scheduled → night schedule threw),
ThreadLocal.withInitial (containerCopyAttrs), ConcurrentHashMap.newKeySet
(ShieldCompat CAPTCHA_PAGES), bare startForegroundService (MediaWatchdog +
MediaControlService). AND a daily-use data-loss bug: BoltApp.applyStagedImport
always deleted the staging tree after the moves, so any file skipped/refused
in a backup import was silently dropped.

**THE FIX** —
(P1) THE API-24 SAFE FORMS: Diag.readFileBytes (classic streams) + rotate
marker respects a refused rename + APPCTX null-safe; BoltApp.moveFileReplace
(renameTo first, stream copy fallback); CookieDb.copyBytes; PasswordVault
tmp.renameTo(target) + stream fallback; FilterEngine join loop;
BrowserActivity TextUtils.join + anonymous ThreadLocal initialValue;
NightScreen Calendar clock; ShieldCompat Collections.newSetFromMap;
ContextCompat.startForegroundService in both media callers.
(P2) THE IMPORT KEEP: moveTree tracks a failed flag; staging is deleted ONLY
when every file moved; a refused file stays staged for the next start; diag
"(some stayed staged)".

**PROBES/GATES**: CompatSafeTest +3 (Robolectric 146/0/0/3, 29 classes):
diagTail_returnsWrittenLine, nightScreenScheduled_resolvesWithoutThrowing,
shieldCaptcha_notesFirstSeenOnly; rung #196 test_v1524 (A-F) with a
repo-wide sweep for API-26+ calls in non-comment code; instant_load_probe_beta103
(RED 14 on pristine beta102 d252b23b, GREEN here); repin_gates_1524
(idempotent; 249/beta102 → 250/beta103; probe re-points; the Files.move /
String.join gate pins dated-re-pointed; CI Robolectric label 146/0/0/3 on
both byte-identical workflow copies); HANDBACK.md rebuilt (anchor-sliced);
the beta100 record archived.

**PUBLISHED**: SOURCE 503321677 (https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta103) + RELEASES 503321703 (https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta103) (prerelease=true BOTH, the order held), APK 2,876,127 B under the 3,000,000 B law (HEADROOM 123,873 B), the asset Bolt-v1.4.37-beta103.apk sha256 d38b083d49ff0b24e2902f0810b0817b6b3c66fd922ba0f8cca826ce8cd66e28 (md5 9bcd1ae073c3266a5b034ff77d66021e; the anonymous download-back byte-verified, sha256 + md5 + size), aapt2 badging versionCode 250 / versionName 1.4.37-beta103; the signer cert PINNED on the downloaded APK: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 EXACT (apksigner, verified on the download-back); /latest keeps v1.4.36 (vc150) on BOTH; main UNMOVED (bolt-browser 3db44398). THE CI RUN 52661629344 at the tag = the head 990d2059, completed SUCCESS (run #37; the full gate ladder 202 commands + Robolectric 146/0/0/3 + launch smoke + size/cert/notes + publish steps all passed on the runner). LOCAL LADDER 191/202 pass, the 11 diffs env-only (sitewipe, reloadgate, fs, notifsync, test_v1435, v1437, v1437d, v1437e, v1475, v1481, v1482); Robolectric 146/0/0/3 over 29 classes; SECRET GATE CLEAN. THE TAG rides at 990d2059; this records commit follows it (the standing convention — the wip push carries both). EVIDENCE: scripts/v1437b103/ (probe_beta103_RED_beta102.txt [RED 14], probe_beta103_green.txt, ladder_pretag.txt, robo_tally.txt, apk_meta.txt, secret_scan.txt, release_run.txt, publish_meta.json, apk_sha256.txt, apk_md5.txt, cert_pin.txt). TAG TRAIL: the tag was created at 990d2059 by the one-off tag-bootstrap workflow on the temporary branch ci/mktag-b103 (GITHUB_TOKEN tag push + workflow_dispatch with input tag=v1.4.37-beta103); the wip tree and the tag tree carry no trace of it.

## THE BETA104 ROUND RECORD (2026-12-30, freebuff — Round 4 HOTFIX 13: PERSISTENT CONTAINER IDENTITY + LEGACY RECLAIM + WORKSPACE HISTORY + ANDROID 12–14 COMPAT; v1.4.37-beta104 vc251, the TWENTY-FOURTH GitHub-built beta)

**THE ROUND** (base beta103 vc250; the remaining audit items). Fixes:
(A1) close+reopen a container lost its own account; (A2) a workspace
switch could swap two containers' jars; (A3) ~43 MB of abandoned legacy
`bolt-container-*` profiles remained; (A4) workspace switch dropped its
back-history; and the Android 12–14 compatibility sweep (C1–C13).

**THE FIX** —
(A1/A2) PERSISTENT CONTAINER IDENTITY: every container tab carries its own
persistent profile name (`cpn`, a `bolt-cv2-*` name) in tabs.json and
workspaces.json. `Tab.hasContainerProfile` separates a reopen of an
existing slot from a new slot; a reopen reattaches the slot's own jar
(no new profile, no re-seed from main). A workspace switch restores each
tab's own `cpn`; `nextFreeContainerId` reserves pids across saved
workspace tabs. TabManager parses `cpn` on both restore paths (streaming +
legacy) and buildWeb registers the tab's cpn before the container build.
(A1 fix, review HIGH data-loss): a Fresh open on a reused slot must never
wipe the saved account. `Tab.freshContainerSlot` + `nextFreshContainerId`
route Fresh to a new slot/profile without a persisted identity; the
`clearContainerProfile` call is guarded `!shared && !existingProfile`;
`isolateLoginNow` also picks a fresh slot; when all 20 slots hold saved
logins Fresh refuses with a toast instead of wiping. The picker labels a
reused slot as Reopen/New and keeps the Copy-of-main door (a new slot);
the reopen toast/diag now say "reattached its
own saved session" / `copy jar=reattached`, and only a genuine first copy
says "seeded from main's logins" / `copy jar=seeded`.
(A3) LEGACY RECLAIM: `Tab.pruneContainerProfiles` now also deletes
registered legacy `bolt-container-*` profile dirs (skipping paths owned
by kept mappings); `Tab.sweepContainerProfiles` runs at app start from
BoltApp so the old corpses are reclaimed without waiting for a new open.
(A4) WORKSPACE BACK-HISTORY: `Workspaces.liveTabJsons` captures the live
WebView history before a snapshot and `Workspaces.restoreTabIdentity`
restores `hist` (+ `cpn`) on switch.
(C1–C13) ANDROID 12–14 COMPAT: MediaControlService's screen + noisy
receivers use `ContextCompat.registerReceiver(..., RECEIVER_NOT_EXPORTED)`;
its foreground start uses `ServiceCompat.startForeground` with the
explicit mediaPlayback type; `armWatchdog` checks `canScheduleExactAlarms()`
(Android 12+) and falls back to inexact; `SCHEDULE_EXACT_ALARM` declared.
The gate sweeps targetSdk 34, explicit manifest exported, immutable
PendingIntents, POST_NOTIFICATIONS request, ServiceCompat foreground
starts, zero bare startForegroundService/registerReceiver calls, MediaStore
RELATIVE_PATH/IS_PENDING on API 29+, and named notification channels.

**PROBES/GATES**: ContainerSeedTest +3 (legacy reclaim, persistent
identity incl. Fresh-slot skip + identity intact, cpn JSON) +
WorkspacesTabTest +1 (workspace hist/cpn restore); rung #197 test_v1525
(A–F) with the C1–C13 sweep + B2b/B2c/B2d Fresh guard and honest-toast
pins; instant_load_probe_beta104 (RED on pristine beta103 vc250, GREEN
here); repin_gates_1525 (250/beta103 → 251/beta104, CI label 150/0/0/3);
dated gate re-points for test_v1389 (versionName), test_screen
(SCHEDULE_EXACT_ALARM allowed) and test_v1514 G5 (beta104 markers);
HANDBACK.md REBUILT as the beta104 edition by scripts/build_handback_beta104.py
(one current-round header, anchor-sliced standing + beta104 code, no
append); integration branch is wip/v1437 without tag-bootstrap.yml.

**PUBLISHED**: PENDING — not built/published yet (no beta104 tag/run).

## THE BETA105 ROUND RECORD (2026-12-30, freebuff — Round 4 HOTFIX 14: THE SPLIT-VIEW REPAIR + THE VOICE SEARCH COMMIT; v1.4.37-beta105 vc252, the TWENTY-FIFTH GitHub-built beta)

**THE ROUND** (base beta104 vc251; the owner's two named features).
(P1) SPLIT VIEW: beta34's split read `Tab.homeView` for the fresh bottom
home tab — never populated (the start page is the activity's shared
`homeView` singleton) — so the bottom view was always null and split
ALWAYS answered "Can't split this tab" after leaking a new tab. Now
`splitViewOf` returns the shared home view; a home top tab is refused
BEFORE creating the fresh tab; any failure closes the fresh tab; focus
rides `SplitPane.dispatchTouchEvent` (the old `setOnTouchListener(null)`
wiped the WebView touch recorder); pair members are tracked by OBJECT
(`splitTopTab`/`splitBotTab`) and validated in `showTab`; view changes
remount via the ordinary `showTab` pass (`remountSplitFor`); `exitSplitView`
detaches pane children first (home tab `addView` no longer throws);
`showTab`'s home branch detaches the singleton before adding; bottom-pane
omnibox navigation builds the web INTO the bottom pane.
(P2) VOICE TO SEARCH: Tier A (phone recognizer) Done/Song called
`stopAndDecode()`, saw `capture == null` and closed the card — the spoken
words were lost. Now `commitNow()` routes Done/Song: Tier B finalizes the
capture, Tier A `finishSys()` stops the recognizer and commits its final
or best live partial (2.5 s watchdog), else retries; no-match/timeout
retries the phone engine up to two misses (`sysNoMatch`) instead of
jumping to the download offer; `startSys` resets `wantsWasm`; the
Fast-live chip uses `capture.cancel()` (no blocking stop on UI).
`assets/voice.html` gains `__buildPipe()`; a rejected build resets `pipe`
+ the warm flag so later decodes rebuild instead of failing forever.

**PROBES/GATES**: SplitViewTest +4 Robolectric probes (154/0/0/3);
rung #198 test_v1526 (A-F); instant_load_probe_beta105 (RED on pristine
beta104 vc251, GREEN here); repin_gates_1526 (251/beta104 -> 252/beta105,
CI label 154/0/0/3); HANDBACK.md rebuilt as the beta105 edition by
scripts/build_handback_beta105.py; integration branch wip/v1437.

**PUBLISHED**: PENDING — not built/published yet (no beta105 tag/run).

## THE BETA106 ROUND RECORD (2026-12-30, freebuff — Round 4 HOTFIX 15: THE STORAGE-TRUTH + ADJUSTABLE-SPLIT ROUND; v1.4.37-beta106 vc253, the TWENTY-SIXTH GitHub-built beta)

**THE ROUND** (base beta105 vc252): STORAGE RECLAMATION + CACHE BUDGET on
the true measurement + honest reclaim + caps + one-time deep reclaim;
draggable persisted split divider.
Expands the first beta106 pass (reopen removal + close reclaim helpers).

(P1.1/P1.6) `StorageTruth.kt`: bounded off-UI breakdown (webViewDefault,
webViewProfiles, httpCache, snaps, histBlobs, filtersDerived, dbs, prefs,
vault, downloads, other, total, cacheClass); total excludes top-level
cache/code_cache like Android Data; logged at startup, SHUTDOWN and each
container close; reclaim lines report measured before/after bytes.
(P1.2) `CacheGuard.enforceBudget`: true cache-class evict-to 64 MB /
warn 96 MB (`Prefs.storageEvictToMB/storageWarnMB`); Settings ->
Privacy `Storage budget` row + settings search entry (Balanced 64/96,
Tight 48/72, Relaxed 96/128); diag `storage budget total=... over=...
cacheClassMB=...`.
(P1.3) close diag is exact: `container close n=N profile=... delete=1
freedBytes=... via=close ms=...`; Close Bolt logs `wipe=1 ... via=shutdown`.
(P1.4) `StorageTruth.deepReclaim` once (marker `.storage_deep_253`) from
`BoltApp.onCreate`; evicts cache-class, over-cap snaps/hist/filter derived,
orphan/legacy container profiles; preserves vault, bookmarks, history db,
tabs/workspaces records, live cookies/logins, downloads.
(P1.5) caps: HTTP 32 MB rolling, snaps 20 files + 8 MB, hist 64 KB/tab +
4 MB total, filter derived 16 MB; SHUTDOWN clears HTTP cache + derived.
(P2) `BrowserActivity.SplitHandle`: >=28 dp band, 3-bar grip, live drag,
120 dp min panes, 30/50/70 presets on long-press, `applySplitRatio`
persists/restores `prefs.splitRatio`, diag `split ratio top=.. bot=..
src=drag|preset|restore`, rotation re-clamp, enter/remount/exit ratio.

**ROOT CAUSE of beta105 `delete=0 via=none`**: beta105's old close path
(6e384568 TabManager.close lines 788-844) never called deletion; old prune
kept mapped profiles so `removed=0`. Beta106 adds the off-UI reclaim hook
+ stale sweep; old `via=none` lines cannot appear from this tree.

**PROBES/GATES**: ContainerSeedTest 6 total (+3 storage: breakdown true
total, deep reclaim preservation, 64 MB cache-class evict); SplitViewTest
+2 divider probes; rung #199 test_v1527 (re-pointed label 162/0/0/3);
rung #200 test_v1528 (A-G storage + split-ratio); probe
instant_load_probe_beta106 RED 18 on pristine beta105 (6e384568), GREEN
here; HANDBACK rebuilt as ONE beta106 edition.

**PUBLISHED**: PENDING — not built/published (no release key in this run).
Local ladder 191/205 pass (14 env-only) before test_v1528 added; Robolectric
162/0/0/3; device acceptance owner-run.
