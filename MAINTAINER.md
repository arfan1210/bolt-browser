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

## THE CI-MIGRATION ROUND RECORD (2026-12-26, zai — THE INFRA ROUND: GitHub becomes the builder/signer/publisher; STAGED and BLOCKED on two owner permission grants; no version bump, no APK, /latest untouched, main UNMOVED at 3db4439)

THE KEYSTONE INVARIANTS, re-verified FIRST in this session (and again
after the mid-session recycle, from upload/bolt.keystore): the file
SHA-256 == the 0eadc7c2…edec3948 pin; the LEGACY store password opens the
store (keytool, alias bolt — the TWENTY-SEVENTH straight round; the
rotated offline file value stays STALE); the cert SHA-256 == the
BC:D5:…:8A:E4 invariant.

LANDED (the remote branch is the record): scripts/run_gates.py env_jdk now
resolves from JAVA_HOME when the sandbox JDK tree is absent (commit
c5ea752b) — the sandbox run byte-identical: the local FULL ladder re-run
AFTER the edit — 173/173 ALL GREEN (the extraction count unchanged from
scripts/v1437b39/ladder_173.txt); the chain-debt audit: NO test_v* pins
run_gates.py content — no re-point needed. THE GATE-SCRIPT SANDBOX-PATH
AUDIT (the task's CI-safety ask): the test_v files that reference /home/z
paths were read live — every javac site is the JAVA_HOME-first fallback
chain (CI-safe as-is); the zxing/commonmark jar readers carry ~/.gradle
candidates + the aliyun mirror fallbacks (CI-safe once the gradle cache is
warm); v1437d/e's android.jar is an absolute sdk path (CI-satisfied by the
staged symlink); the real-photo legs disarm by their own dated
environmental note. THE DESIGN THEREFORE: the workflow STAGES the sandbox
layout on the runner as symlinks (jdk21→JAVA_HOME, sdk→ANDROID_HOME,
.gradle-home→~/.gradle, bolt-browser→the workspace; robolectric-deps
deliberately ABSENT so build.gradle's own conditional cache block
self-skips and Robolectric uses its default fetch) — ZERO gate scripts
edited, ZERO weakening.

THE WORKFLOW (scripts/ci/release.yml, 24 steps, the tracked STAGED copy):
mirrors release.sh leg by leg — the preconditions (the version-pin guard,
ci-test-exempt by design; THE SECRET GATE over the tree + the release
body), the live-version guard (release.sh's exact comparator), the gradle
8.9 build with the BOLT_* env signing path (build.gradle's own
env-or-local.properties law) + the zipalign/apksigner fallback sign, the
FULL ladder via run_gates.py + the Robolectric suite with the XML tally
line, the apksigner cert pin + the 3,000,000 B size law + the 256-char
name law, gh dual-publish SOURCE-then-RELEASES with prerelease for EVERY
non-stable version (the /latest beta law), the download-back md5 + the
/latest law, and the hygiene step (the keystore is rm'd, if: always()).
THE DRY-SMOKE MODE: a *-ci-test* tag with the secrets absent runs
build+gates+Robolectric UNSIGNED and publishes NOTHING (the migration's
own proving run); any real tag without secrets DIES at the named-corpse
presence guard. THE LOOP LAW ran its full course before the staging push:
3 consecutive clean reviews (the requirements-vs-task-book checklist; the
full-file re-read; the yaml + bash -n validation — 24 steps, every run
block bash -n clean, zero secret bodies) + the secret_scan CLEAN over the
whole tree.

THE TWO BLOCKERS (the round's own find, the differential test names the
evidence): (1) THE PAT LACKS "Workflows: read/write" — the git-data tree
creation carrying a .github/workflows path died 403 "Resource not
accessible by personal access token" while the SAME PAT + the SAME API
pushed scripts/run_gates.py clean minutes earlier (c5ea752b): the
permission is the only variable. (2) THE PAT LACKS "Secrets: read/write" —
GET /actions/secrets/public-key died 403 the same way, so the four
secrets could not be set. (3) ALSO: the MCP GitHub plugin's App has NO
access to this repo (its push died "Resource not accessible by
integration" — the owner would need to add the repo to the App's scope in
Settings → Applications; not a path for this round). NO secret ever rode
any tracked file; the owner-side values ride
download/bolt-ci-secrets-setup.txt (the chat-transfer channel only — the
file is NEVER committed).

THE STAGED ACTIVATION (this commit): scripts/ci/release.yml (the tracked
copy — byte-identical to the reviewed workflow, awaiting the one-move
activation) + scripts/ci/activate_ci.py (the next-session one-shot:
re-verifies the keystone invariants, sets the FOUR Actions secrets via the
sealed-box API, creates .github/workflows/release.yml from the staged copy
via the git-data API force=false, self-verifies; every value reads from
out-of-band homes per THE SECRET LAW — zero literals inside). THE RESUME
POINT (the next zai session, AFTER the owner grants the PAT
Workflows+Secrets write): run scripts/ci/activate_ci.py → verify the 4
secrets + the workflow file at the ref → push the throwaway tag
v1.4.37-ci-test1 at the wip head → watch the DRY SMOKE run green
(trigger/checkout/JDK/SDK/gradle/staging/preconditions/SECRET GATE/unsigned
build/the FULL ladder/Robolectric — NOTHING published) → delete the tag →
push v1.4.37-ci-test2 for the FULL sign+publish path (verify: the cert pin
on the download-back APK, the size law, dual prereleases, /latest stays
v1.4.36, main UNMOVED) → delete the test tag + releases → record the
cutover (MAINTAINER + README: GitHub is the primary
builder/signer/publisher; release.sh the FALLBACK) → the next beta rides
the CI pipeline.

THE OWNER STEPS (the two grants, one settings screen each): Settings →
Developer settings → Fine-grained tokens → the standing PAT → Repository
permissions → "Workflows: Read and write" + "Secrets: Read and write" →
Update. (The manual fallback — NO grants — rides
download/bolt-ci-secrets-setup.txt: the four secrets pasted by hand at
repo Settings → Secrets and variables → Actions, plus the workflow file
pasted from download/release.yml via the web file editor.)

THE ROUND'S OWN CORPSES (the paper trail): THE MID-SESSION RECYCLE — the
sandbox lost the working clone + the local token file + the root keystore
BETWEEN tool calls mid-round (the round's artifacts were all on the
REMOTE: the c5ea752b push; the workflow content rebuilt from the
transcript; the canonical clone re-created from the public remote, the
bundle re-cut); the two yaml iterations (the colon-in-name scalars; the
flush-left python -c blocks) — caught by the validator before any push;
the .gh_pat loss + re-staging; the MCP-plugin access corpse.


## THE BETA81 ROUND RECORD (2026-12-26, zai — THE CI CUTOVER IS LIVE + THE QUICK-SETTINGS SHIELD SLIDER; versionCode 228, the first beta the GitHub pipeline built, signed and published)

THE KEYSTONE INVARIANTS, verified FIRST as always (from upload/bolt.keystore —
the real binary; the mojibake twin never touched): the file SHA-256 ==
0eadc7c2…edec3948; the LEGACY store password opens the store (keytool, alias
bolt — the TWENTY-EIGHTH straight round; the rotated offline file value
stays STALE); the cert SHA-256 == BC:D5:…:8A:E4.

THE ACTIVATION (scripts/ci/activate_ci.py, one shot, self-verifying — the
owner's PAT Workflows+Secrets grants were live, the two 403s of the CI
round GONE): the FOUR Actions secrets set via the sealed-box API
(BOLT_KEYSTORE_BASE64 / BOLT_STORE_PASSWORD / BOLT_KEY_PASSWORD /
RELEASES_PAT) + .github/workflows/release.yml created BYTE-IDENTICAL from
scripts/ci/release.yml at 5ca3aa33 (the git-data API, force=false). THE
SECRETS ARE NEVER TRACKED — the four names ride the workflow as
secrets.* references only; the keystore decodes at runtime, passes the
file-hash pin + the keytool cert-pin FIRST (before any build/sign), and
the if:always hygiene step rm's it at the end (proven live, run #5).

THE PROVING RUN (the throwaway tag v1.4.37-ci-test1 at the wip head, the
FULL sign+publish path — the task book's own supersession of the dry smoke:
the secrets exist). FOUR runner-image corpses, each fixed with a dated note
riding the workflow itself (the diagnosis AND the fix, the standing law):
1. run 51927256567 — setup-android@v3's default `packages: tools
   platform-tools` died "Warning: Failed to find package 'tools'" (the
   legacy tools package is GONE from the current sdkmanager repo; the
   license-accept leg itself ran fine — the differential). FIX: the action
   step REMOVED — ubuntu-latest preinstalls ANDROID_HOME +
   cmdline-tools/latest (Pkg.Revision 20.0) and the pinned-platform step
   installs exactly platforms;android-34 + build-tools;34.0.0 with a
   defensive `yes | sdkmanager --licenses`.
2. run 51927713730 — "sdkmanager: command not found" exit 127 (the image
   does NOT put sdkmanager on PATH; the action used to add it). FIX: the
   absolute binary resolved (PATH -> cmdline-tools/latest -> the glob) +
   ANDROID_HOME + the bin dir exported via $GITHUB_ENV for every later
   step (the symlink staging, gradle, the apksigner verify).
3. run 51928094337 — the FULL ladder died on exactly THREE rungs (#146
   test_v1475 + #152 test_v1481 + #153 test_v1482 — the beta55/61
   Playwright gates; the other 170 ALL GREEN on the runner — the JAVA_HOME
   + sdk-symlink staging carried the javac rungs the recycled sandbox no
   longer could). FIX: a dedicated step before the ladder —
   pip install --break-system-packages playwright==1.57.0 pillow +
   playwright install chromium --with-deps (pinned to the sandbox's own
   era, chromium-1200).
4. run 51929425926 — "Playwright does not support chromium on
   ubuntu26.04-x64": ubuntu-latest had DRIFTED to Ubuntu 26.04. FIX: the
   runner image is now PINNED — runs-on: ubuntu-24.04 — the same pinning
   culture the pipeline already applies to the JDK (21 temurin), gradle
   (8.9), the platform (android-34), the build-tools (34.0.0) and
   playwright (1.57): the image is toolchain, not a moving target.

THE GREEN RUN (51930005408, ~8.5 min wall): the gradle build SIGNED via
the BOLT_* env (the existing release.sh path — the fallback sign never
fired); GATE SLICE [1..173] ALL GREEN on the runner; the Robolectric XML
tally 98/0/0/3 (the exact local baseline); the apksigner cert pin on the
final APK; the size law 2,917,335 B; the dual prerelease publish (SOURCE
498263265 then RELEASES 498263299 — first-time creates; the
"exists — refreshing" legs stay for re-runs); the download-back md5
e0ce7344127a6c8d07ec7a5c3697a470 matched on BOTH repos AND on zai's
independent download (the chain of custody; the APK carries NO v1 JAR
signature — v2/v3 only, no META-INF/*.RSA — so the local cert proof rides
the runner's own apksigner verify + the md5 chain, named honestly); the
/latest law OK (v1.4.36 on both); main UNMOVED at 3db4439. THE CLEANUP:
the tag + both releases + the RELEASES marker tag deleted (404s verified;
/latest untouched). THE CUTOVER RECORD: the README's "The release pipeline
(the 2026-12-26 CI cutover)" section; release.sh stays the local FALLBACK.

THE SHIELD SLIDER (the owner's pick over cards — beta81 P1): the binary
master switch in the quick-settings shield sheet is REPLACED by a discrete
5-stop slider (Off / Fast / Balanced / Strong / Ultra) riding the
sheet-header slot directly under the title — the level-name TextView ABOVE
the slider (live, re-painted per snap), the tint ESCALATING with strength
(the palette's own accent_mono/green/accent/orange/pink on track AND
thumb), the integer detent snap (SeekBar max=4: round on change, the exact
re-set on stop), the CLOCK_TICK haptic per crossing, the contentDescription
announcing the level. INITIAL POSITION from the live state: adblock off
-> 0; else the preset's detent (custom rides the strong slot with the
honest "Custom" label — moving off it re-derives a named tier). THE LIVE
APPLY: Off = the beta24 master law byte-identical (setAdblock off + the
tunnel clear); a tier = master on + setFilterPreset + the FilterLists
picker's own channel (TunnelBlock.syncPreset — fast clears the loopback
override, the beta64 tier law — + fetchMissingAsync + the debounced
requestReload("preset")); the master-state crossing reloads ONCE on
release (the old master switch's reload-to-apply law; a pure tier slide
re-arms via requestReload — the picker's own behavior). THE THIS-SITE
RETIREMENT: the per-site row is GONE from the quick-settings shield ONLY
(it duplicated the top-left site menu; showSiteSettings untouched — every
per-site escape survives, pinned by the gate). THE COUNTER LAW KEPT: the
all-time blocked + saved estimate now ride under the slider.

THE GATES: rung #174 test_v1502 (the slider arrival + the snap + the name
+ the tint + the haptic + the a11y + the live-apply channel + the
persistence + the this-site retirement + the site-menu survival + the
ten-law preservation list + the version pins 228/beta81 + the CI-cutover
pins — the workflow byte-identity + the corpse fixes) +
instant_load_probe_beta81 (RED 18 failures on the pristine beta80 tree —
the transcript scripts/v1437b81/red_shield_slider_probe.txt — GREEN on the
feature tree) + repin_gates_1502 (the 227->228 sweep: 146 files,
idempotent; the ONE dated pair re-points test_v1439's beta19-era
shield-sheet pin onto the slider shape — the ladder-named drift this round;
the beta79 probe's version pin re-pointed surgically, the retired-probe
law). THE LOCAL FULL-GATE DIFFERENTIAL: ZERO DRIFT — every test_v* gate
run on both the pristine beta80 tree and the feature tree; the ONLY
failure-set difference is test_v1502 itself (RED on pristine BY DESIGN);
the 39 failures identical on both trees are the environmental subset
(the javac/gradle-cache rungs the recycled sandbox no longer carries —
the CI ladder covers them, 173/173 GREEN live at ci-test1 + 174/174 at
beta81). THE COMPPILE-SHAPE PROOFS: Math.round(int) + the anonymous-class
capture shape compile-verified live via java's single-file source launcher
(the sandbox has no javac — named honestly).

THE PUBLISH TRAIL (beta81, THE FIRST GITHUB-BUILT BETA — run 51932242337,
green): SOURCE 498281971 then RELEASES 498282011, prerelease=true BOTH,
published 10:17:00 / 10:17:04; APK 2,918,043 B (+708 over beta80 — the
slider) md5 021ad96665016f315eefe3c6758cc9e3 sha256
fe418d2c945b4ac24b1ae2ff2932fca8af58aa678a6adc9bdcb9fd7e4c1f94df —
matched on the download-backs AND zai's independent anonymous download;
GATE SLICE [1..174] ALL GREEN (rung #174 = the shield-slider gate live on
the runner); Robolectric 98/0/0/3; the signer cert PINNED on the final
APK; the version-pin guard active (a real tag: versionName equality
asserted); /latest stays v1.4.36 on both; main UNMOVED at 3db4439.

THE FIELD ASKS (the owner's EYE): install beta81 OVER beta80 — the
physical half of the CI-cutover proof (same com.bolt.browser + the same
cert, machine-verified on the runner; the in-place update + the open is
the owner's confirmation) + the slider read: the level name on top, the
color rising with strength, the snap, the haptic tick, the this-site row
gone from the shield sheet (still every escape in the site menu) — and
whether Fast feels faster on the usual sites vs Ultra's heavier shield.

THE SIDE-BUILD COEXISTENCE (not this round's work, on the record so the
records never confuse them): the owner's own experiments ran DURING the
round — the arena-beta-apk.yml "Side build" workflow (on main, event:
release) + the newer .github/workflows/side-release.yml on the
feat/features-fixes branch (event: push) — producing the
side-20261226-run32/33/34 prereleases in the SOURCE repo. None of them
touch wip/v1437, the release.yml pipeline, or /latest (v1.4.36 throughout).

THE ROUND'S OWN CORPSES (the paper trail): the mid-round poll of the WRONG
RUN ID (51927713730 = corpse #2's run, re-checked — the runs list keyed by
head_sha named the real one); the probe's three self-inflicted pin bugs
(A3's sb-vs-s parameter name; C1/C2's split spans hitting comments and
call sites instead of the method bodies — all caught by the RED/GREEN
runs BEFORE any commit); the release-notes grep artifact ("SOURCE:
release exists" was the ECHOED SCRIPT text, not execution — the actual
leg was a clean first-time create; the created_at timestamps mirror the
tag commits' dates, not the publish moment).

## THE BETA82 ROUND RECORD (2026-12-26, zai — THE SHIELD SEGMENTED-PILL + THE TAB-SWIPE LIST-ORDER + THE FRESH-INSTALL DEFAULTS delivered; v1.4.37-beta82 vc229 LIVE, the SECOND GitHub-built beta)

**PUBLISHED**: SOURCE 498396405 + RELEASES 498396437 (prerelease=true BOTH, the pipeline's own PATCH legs; publish order held, 12:36:30 / 12:36:33), APK 2,918,839 B under the 3 MB law (+796 B over beta81 — the pill), md5 2c888f8f5f49c62cb5f03d09cd615240 matched on the runner's download-backs AND zai's independent ANONYMOUS download-back; versionName "1.4.37-beta82" read back from INSIDE the downloaded APK's manifest; /latest keeps v1.4.36 on BOTH (464296160 / 464296257); main UNMOVED at 3db4439; the green run 51947265561: the keystone pins FIRST (the file hash + the keytool cert + the apksigner cert on the final APK — all PINNED OK), GATE SLICE [1..175] ALL GREEN (rung #175 = test_v1503, the count from the extraction — 174 live before), the Robolectric XML tally 98/0/0/3 (the exact local baseline), the secret gate CLEAN, the live-version guard OK. The tag v1.4.37-beta82 at the P4c head 73af327 (code-tree-identical). The honest limit: no local aapt2 this recycle — the versionCode 229 read-back rides the workflow's own versionName guard + the tagged tree's build.gradle pin + the run's build line.

**THE ROUND** (the task book of 2026-12-26, under THE LOOP LAW): (1) THE SHIELD SEGMENTED-PILL — ShieldLevelControl.kt (NEW, com.bolt.browser.util — Bolt is Android views in code): the 44dp full-width five-stop segmented pill whose stops ARE Bolt's own presets (0=Off..4=Ultra — renamed NOTHING; the preset/filter-reload/persistence logic + the existing applyShieldDetent callback untouched), the theme-aware palette (the dark set the spec drew + light equivalents — the brain's own correction honored), the sliding active pill (10dp radius, 180ms decelerate scaled by Motion.ms — the Off tier snaps by Motion's own law), tap + horizontal drag with snap-to-detent (the nearest stop), the CLOCK_TICK per crossing GATED on prefs.haptics(), the a11y contentDescription, the gesture law (DOWN never steals the sheet's scroll — the horizontal claim rides the PARENT's requestDisallowInterceptTouchEvent; CANCEL restores the committed detent). THE COMMIT-ONLY LAW (the behavior fix): the drag PREVIEWS (the badge + the caption live); the EXISTING preset callback fires ONLY on release/tap and only when the level moved off the committed value — beta81 applied the tier on EVERY drag frame; this round kills that corpse. The sheet header: the "Ad shield" row + the status chip (24dp/999dp/10dp hpad/12sp; Off neutral, the strength tiers soft green, Ultra amber; Custom = the neutral chip + the accent text — the honest law), the pill, the one-line caption table, the beta81 COUNTER law kept. (2) THE TAB-SWIPE LIST-ORDER — tabSwipeOrder is now the FLATTENED DISPLAYED walk: reconstructed from the SAME model TabsActivity.rebuildItems renders from (groups-on-top -> folders first + the loose tiles in the sort; in-order -> followRowOrder), every folder row INLINES its members contiguously (tm.tabs order, under the v1.4.11 monitor — the runner's ladder named the bare iteration); the direction (lesson 32) + the NO-WRAP clamp byte-untouched; the v1.3.46 loose-only renderedWalk consult RETIRED. (3) THE FRESH-INSTALL DEFAULTS — QuickTiles.DEFAULT gains DESKTOP SITE beside the standing eleven (downloads/fullscreen/bookmarks already rode) = the TWELVE; the DEFAULT_BETA81 comparison key joins the migration chain (a never-re-picked store rewrites ONCE; a customized store is NEVER clobbered — the v1.4.33 pattern); fresh installs read the twelve directly; the dock untouched.

**THE GATES**: rung #175 test_v1503 + instant_load_probe_beta82 (RED 27 on the pristine beta81 worktree — scripts/v1437b82/red_shield_pill_probe.txt, the count from the transcript — GREEN here) + repin_gates_1503 (the 228->229 sweep: 147 files, idempotent; the ONE dated re-point family re-points test_v1502's slider pins onto the pill shapes + its F-run probe invocation onto the beta82 probe — the beta81 probe RETIRES behind it) + the local full-gate differential ZERO DRIFT (47 identical environmental failures on both trees; the CI covers them 175/175).

**THE THREE CORPSE RUNS (the pipeline's own catches — each named, each fixed, NOTHING published on any of them)**: (1) run 51943940480 — ShieldLevelControl's touch claim rode the WRONG RECEIVER: requestDisallowInterceptTouchEvent is a ViewParent method, not a View method — the Kotlin compiler answered "Unresolved reference" x3 (the sandbox has NO javac this recycle; the compile-shape proofs could not have caught it; the CI red did, before a byte shipped). FIX: parent?.requestDisallowInterceptTouchEvent(...) — the null-safe Kotlin form. (2) run 51944921759 — the ladder's rung #66 (test_v1411, the v1.4.11 thread law): the walk's folder-member inline iterated tm.tabs WITHOUT the monitor. FIX: synchronized (tm.tabs) around the inline — the house pattern. THE NAMED LESSON: this gate was among the local environmental failures, so the local differential masked the drift — when a gate fails locally for environmental reasons, re-read its OTHER legs against the diff by hand. (3) run 51946218579 — maven.aliyun.com answered 502 on androidx.core resolution (42 identical) — a transient mirror blip, no code corpse; the tag re-push healed it (run 4 green). THE PIPELINE LAW HELD: a red rung publishes NOTHING, every corpse was caught pre-publish, and the tag never moved after a published state (all three tags were unpublished at their deaths).

**THE LOOP'S CATCHES** (the full record rides HANDBACK section 6): the MultiEdit sequential-application corpse (the beta41 class again — QuickTiles half-edited, completed with single Edits); the probe's three own pin bugs (the D7 direction truth-table error + two windows) + the CRASHING-first-RED bug (an unguarded split — a crashing probe is not a failing probe; the guards landed before any commit); the 154-file push timeout (the killed push left the remote untouched — verified by the ref read before the re-run).

**NEXT FIELD READ** (the acceptance list): install beta82 OVER beta81 (in place) — the pill (the tap + the drag, the live chip + caption, the color rising, the tick per stop, the tier applying when you let go); the custom chip on a standing custom set; the swipe following the tab board's exact order (folders included, the edges still stopping); a CLEAN INSTALL for the fresh defaults (the update path keeps a customized layout by design — only a verbatim-old-default store rewrites once).

**ROADMAP**: the beta82 field read + its follow-ups; the element picker; the BATCH-SELECTION UX (the owner's standing ask); the diagnostics round (version-stamp + the MAINTAINER compression + the sweep-docstring chain + the chain-debt doubles + the aliyun-retry candidate the 502 transient named); the E2 refinements.

## THE BETA83 ROUND RECORD (2026-12-26, zai — THE UNIVERSAL PRESS RESTORE + THE SHARED BATCH/MULTI-SELECT + THE DOWNLOAD CAPS RETIRED + THE PER-SITE DESKTOP MANAGER; v1.4.37-beta83 vc230 LIVE, the THIRD GitHub-built beta)

**PUBLISHED**: SOURCE 498483796 + RELEASES 498483834 (prerelease=true BOTH, 14:10:55Z / 14:11:02Z — the order held), APK 2,936,103 B under the 3,000,000 B law (63,897 B headroom LEFT — the tightest yet, named for roadmap #5), md5 a03cecb3f807032a690f6dc12f520fd4 matched on the runner's download-backs AND zai's independent ANONYMOUS download-back; /latest keeps v1.4.36 on BOTH; main UNMOVED at 3db4439; the green run 51957914345: the cert pins FIRST (the file hash + the keytool cert + the apksigner cert on the final APK), GATE SLICE [1..176] ALL GREEN (rung #176 = test_v1504), Robolectric 98/0/0/3 (the exact local baseline), the live-version guard OK. THE CORPSE RUN 51957187488 (died at Build, NOTHING published — the pipeline law held a THIRD round running) named THREE Java/Kotlin interop corpses, each fixed in P8c: (a) DownloadEngine.deleteWithFile called getContentResolver() on the engine (it HOLDS a Context field); (b) DownloadsActivity (Java) touched the Kotlin DlAdapter properties with field syntax ("has private access" x4) — the generated accessors ride now; (c) the live-count lambda rode a Kotlin function type ("bad return type in lambda") — java.util.function.IntConsumer answers. THE NAMED LESSON: no local javac this recycle again — the interop shapes (Java->Kotlin property syntax; the Unit-returning function types) are the classes the sandbox cannot pre-verify; write Java callers against Kotlin objects in ACCESSOR form on sight.

**THE ROUND** (the task book of 2026-12-26, under THE LOOP LAW): (0) THE UNIVERSAL PRESS RESTORE — util/PressFx.kt: ONE observe-only press helper (scale 0.92 + alpha 0.72 on DOWN, the OvershootInterpolator-1.35 spring restore, Motion-scaled 110/160ms, the KEYBOARD_TAP gated on prefs.haptics(), the listener RETURNS FALSE) wired through the listener-less funnels (the five Ui sheet builders + iconify + the BaseListActivity/DlAdapter row holders + the DlSheet body + zenRowCard + the Appearance column + BrowserActivity's reserved attachTree(flRoot) + the omnibox); THE CLOBBER LAW (the codebase's twice-documented corpse) honored: the house press listeners WIN — pressFxBar/pressFxTabCell/pressFx (the showSheetMenu rows), MenuCards.press (zenTile/zenBarTile/actionSheet), the FAB drag, the pill (ShieldLevelControl + SwipeDismissLayout SELF-RESERVE; the nine bar buttons + the FAB reserved at wireViews; EditTexts skipped). THE HONEST FINDING on the premise: the bar buttons + the sheet-menu rows already pressed — the real gap was the lists/rows/chips/arena surfaces; this round covers exactly those. (1) THE SHARED BATCH LAW — util/BatchBar.kt (the bottom bar: the LIVE count + SELECT ALL/CLEAR + the confirm-gated DELETE) + the BaseListActivity machine (Row.key, the check-mark shape, the header Select door, the long-press entry ONLY where no menu lived, the clean exit, THE SINGLE-TAP LAW pinned — the normal wiring never overwrites the toggle listener). (2) THE DOWNLOADS — the 200-entry history cap RETIRED (it dropped the OLDEST tail; nothing ever hid a newer download — recorded honestly; NO per-day/per-session limit exists in the live tree); deleteWithFile (entry + partial + THE STORED FILE — the old single delete left the file on disk); the adapter selection + the header Select + select-all-then-delete as the asked clear-all. (3) THE PER-SITE DESKTOP MANAGER — SiteDesktopActivity (NEW, under Appearance beside the per-site dark row) + Prefs.removeSiteKey (the return-to-default door; an emptied site object never lingers). (4) THE PER-SITE DARK BATCH (the switch rows byte-identical when not selecting). (5) Bookmarks/History/WatchLater/TabTrash all opted in; TabTrash gained the ONE-CYCLE removeEntries batch door (the beta17 write-behind law); OfflinePages deliberately deferred (the soft-delete/undo machine — its own round).

**THE GATES**: rung #176 test_v1504 + instant_load_probe_beta83 (RED 41 on the pristine beta82 tree — scripts/v1437b83/red_press_batch_probe.txt, the count from the transcript) + repin_gates_1504 (the 229->230 sweep: 148 files, idempotent; THE DATED FAMILY re-pointed BOTH live F-run rungs — test_v1502 AND test_v1503 — onto the current probe, a convention EXTENSION recorded in the sweep's docstring: every live F-run rung rides the current probe, else the older one goes stale on the new pins; the 230s band joined test_v1390 with its dated note) + the local full-gate differential ZERO DRIFT (47 identical environmental failures on both trees; the CI covers them 176/176).

**THE LOOP'S CATCHES** (the full record rides HANDBACK section 6): the MultiEdit sequential-application corpse a THIRD round in a row (the Ui.java batch aborted mid-sequence — completed with single Edits; the standing method now: never MultiEdit more than two edits at once); the sweep generator's pair-tail quoting mangle (broke test_v1503's syntax — the ladder's own #175 FAIL named it); the retired-probe chain staleness; the versionCode band drift; the plural bug in the new Appearance row; the DlSheet attachTree-before-rows placement; the click-wiring overwrite; the WatchLater early-return row.

**NEXT FIELD READ** (the acceptance list): install beta83 OVER beta82 (in place); the press read (presses visibly register + clicks unchanged); the batch read (Downloads with the files leaving; Bookmarks; History; Watch later; Recently closed); the per-site reads (the new Desktop sites row under Appearance; the dark batch); the cap read (the registry no longer trims).

**ROADMAP**: the beta83 field read + its follow-ups; the OfflinePages batch; the downloads newer-items diagnosis if the field still names it; THEN roadmap #3 (the diagnostics/hygiene round — the version-stamp, the MAINTAINER compression, the sweep-docstring chain, the chain-debt doubles, the aliyun-retry candidate) + #5 (THE TAP-REGISTRATION FIX, the history-purge decision, THE SIZE HEADROOM — 63,897 B left, the next size-bearing round diets first). The element picker rides GPT/feat; the visual layer is done/merged.

