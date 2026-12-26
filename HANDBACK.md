# HANDBACK.md — v1.4.37-ci (the CI-migration infra round, the brain's review channel)

THE ROUND (the task book of 2026-12-26): GitHub becomes the
builder/signer/publisher — release.yml doing build + gates + the pinned-key
signing + the dual prerelease publish; future betas = brain/zai push code +
tag only; release.sh stays the FALLBACK until a test beta passes. THE
HONEST STATE AT HANDBACK: the migration is STAGED, not live — the round ran
into TWO PAT-permission walls (the evidence below); the activation is
ONE OWNER ACTION + one next-session script. The LOOP LAW ran its full
course (plan → produce from the live tree + MAINTAINER + release.sh →
review → re-review → 3 consecutive clean reviews → push).

## (1) THE STATE / IDs

- No version bump, NO APK, nothing published: versionCode 227 /
  "1.4.37-beta80" (the arena visual merge) stands as the release of
  record; /latest keeps v1.4.36 on BOTH repos; main UNMOVED at 3db4439
  (API-verified this session).
- The chain on wip/v1437: f9cf117a (P2c beta80) → c5ea752b (P1a: the
  run_gates.py JAVA_HOME fix — the one code edit; the local FULL ladder
  re-run after the edit: 173/173 ALL GREEN, the extraction count unchanged
  from scripts/v1437b39/ladder_173.txt) → THIS commit (the staging: 
  scripts/ci/release.yml + scripts/ci/activate_ci.py + the docs).
- THE KEYSTONE INVARIANTS re-verified FIRST (and again after the
  mid-session recycle): the keystore file SHA-256 == 0eadc7c2…edec3948;
  the LEGACY store password opens the store (keytool, alias bolt — the
  27th straight round; the rotated offline file value stays STALE); the
  cert SHA-256 == BC:D5:…:8A:E4. Nothing was signed this round — the
  invariants gate the FUTURE CI signing.
- THE TWO 403s (the differential evidence): (a) the git-data tree creation
  carrying a .github/workflows path died 403 "Resource not accessible by
  personal access token" while the SAME PAT + SAME API pushed
  scripts/run_gates.py clean minutes earlier (c5ea752b) — the PAT lacks
  "Workflows: read/write"; (b) GET /actions/secrets/public-key died 403
  the same way — the PAT lacks "Secrets: read/write"; (c) the MCP GitHub
  plugin's App also has NO access to this repo ("Resource not accessible
  by integration") — the owner could add the repo to the App's scope in
  Settings → Applications, but the PAT grants are the round's recommended
  path. NO secret rode any tracked file; the values ride
  download/bolt-ci-secrets-setup.txt (chat-transfer only, NEVER committed).

## (2) THE WORKING EVIDENCE (what was proven this session)

- The run_gates.py edit is behavior-preserving: the local FULL 173-rung
  ladder re-ran ALL GREEN after the edit; no test_v* pins run_gates.py
  content (chain-debt audit) — no re-point needed.
- The gate-script sandbox-path audit (the CI-safety ask): every javac site
  is the JAVA_HOME-first fallback chain; the zxing/commonmark readers carry
  ~/.gradle candidates + aliyun mirrors; the android.jar gates take the
  staged sdk symlink; the photo legs disarm by their own dated note; the
  Robolectric cache block self-skips when its sandbox dir is absent. THE
  DESIGN: the workflow stages the sandbox layout as SYMLINKS on the
  runner — zero gate edits, zero weakening.
- The workflow validation: YAML parses (24 steps), every run block passes
  bash -n, zero secret bodies, the secret_scan over the whole tree CLEAN
  (the same scan gates the staging push — the law's `scan && push` shape).

## (3) THE WORKFLOW — the structure (the full file rides scripts/ci/release.yml)

24 steps, mirrors release.sh leg by leg: resolve-tag (push tags v* +
dispatch; the ci-test dry-smoke shape) → checkout-at-tag (never moves
refs) → temurin JDK 21 → setup-android + platforms;android-34 +
build-tools;34.0.0 → gradle 8.9 (NO wrapper in-tree — the named deviation)
+ the ~/.gradle cache → THE SANDBOX-LAYOUT SYMLINK STAGING → the
preconditions (the version pin, ci-test-exempt; THE SECRET GATE) → the
four-secrets presence guard (named corpse; ci-test → dry smoke) →
decode-keystore + the file-sha pin → the keytool cert-pin FIRST → the
live-version guard (release.sh's comparator) → the gradle build with the
BOLT_* env signing (unsigned in dry smoke by build.gradle's own
file(sf).exists() law) → the zipalign+apksigner fallback sign → THE FULL
LADDER (run_gates.py — the rung count from the extraction) → Robolectric
+ the XML tally → verify (the apksigner cert pin, the 3,000,000 B law,
the 256-char name) → the notes extraction + the body's secret gate →
SOURCE publish (GITHUB_TOKEN) → RELEASES publish (RELEASES_PAT) → the
download-back md5 + the /latest law → the dry-smoke verdict → hygiene (rm
bolt.keystore, if: always()).

## (4) THE PROOF INSTRUMENT (what the ci-test runs will prove)

- THE DRY SMOKE (v1.4.37-ci-test1, secrets absent — the next session's
  first run): trigger + checkout-at-tag + JDK + SDK + gradle + the symlink
  staging + the preconditions + the SECRET GATE + the unsigned build +
  the FULL 173-rung ladder ON CI + Robolectric — all green, NOTHING
  signed/published. THE LIMITS named honestly: the sign/publish legs stay
  unproven until the secrets exist.
- THE FULL TEST (v1.4.37-ci-test2, secrets present): decode + pins +
  signed build + the ladder + dual prereleases + the download-back md5 +
  /latest stays v1.4.36 + main UNMOVED; then delete the test tag/releases
  and record the cutover. The FIRST REAL BETA after the cutover is the
  standing test-beta-gates-the-cutover law.

## (5) THE ACCEPTANCE / THE OWNER STEPS (the exact resume point)

THE OWNER: grant the standing PAT the two repository permissions (one
settings screen): Settings → Developer settings → Fine-grained tokens →
the standing PAT → Repository permissions → Workflows: Read and write +
Secrets: Read and write → Update. (The manual no-grant fallback — the four
secrets pasted by hand + the workflow file pasted from
download/release.yml via the web editor — rides
download/bolt-ci-secrets-setup.txt.)

THEN THE NEXT ZAI SESSION: scripts/ci/activate_ci.py (sets the 4 secrets
sealed-box + creates .github/workflows/release.yml from the staged copy +
self-verifies) → v1.4.37-ci-test1 (dry smoke) → v1.4.37-ci-test2 (full
sign+publish, verified) → cleanup → the cutover record (MAINTAINER +
README) → the next beta rides the CI pipeline. THE BETA80 FIELD READ
(the owner's EYE — the five visual asks) still stands open from the
beta80 round.

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

DISAGREEMENTS with the task book's letter (evidence-backed):
1. "./gradlew testDebugUnitTest" — NO WRAPPER exists in the tree; the
   workflow installs Gradle 8.9 (the local distro's exact version) and
   mirrors release.sh's `gradle --no-daemon -q -p …` invocation.
2. Gates-then-build order (release.sh) vs build-then-gates (the workflow):
   the build warms ~/.gradle FIRST so the cache-reading gates (v1435's
   zxing need, v1423/26-28's jar readers) resolve on the cold runner —
   the sandbox's persistent .gradle-home made the ordering invisible
   there. The ladder itself is unchanged.
3. "--prerelease" unconditionally (the letter) vs prerelease for EVERY
   NON-STABLE (the shipped shape): a stable v1.4.37 must take /latest
   (the in-app checker law) while beta/ci-test/rc must NEVER hijack it —
   release.sh's own *-beta* case extended by the /latest law's intent.
4. The /latest stable check is a soft WARN (vs release.sh's hard assert):
   first-seconds propagation lag could false-fail a legitimate stable
   release; the /latest beta law (the hard part) stays a hard assert.
5. The task assumed the PAT could set the secrets (API path) — REFUTED
   live (the 403 + the differential push evidence); the round produced
   the owner setup file + the activation script instead.
6. THE CI-SAFE GATE PATHS: the letter asked for gate-path fixes; the audit
   found the gates already CI-safe modulo the environment — the
   symlink-staging achieves the goal with ZERO gate edits (zero risk of
   the 173-rung semantics drifting); only run_gates.py needed the
   JAVA_HOME fallback (the letter's own "one code edit").

THE LOOP'S CATCHES: the two yaml iterations (the colon-in-step-name
scalars; the flush-left python -c blocks breaking the block scalars —
both caught by the yaml+bash-n validator BEFORE any push); THE
MID-SESSION RECYCLE (the sandbox lost the clone + the token file + the
root keystore BETWEEN tool calls — every durable artifact had been pushed
to the remote first, so nothing was lost: the c5ea752b push + the
rebuild-from-remote; the anti-recycle law paid mid-round); the .gh_pat
re-staging; the MCP-plugin access corpse (its own error names the fix —
the App's repo scope).

## (7) THE ROADMAP (queued — DO NOT TAKE before the activation completes)

- THE ACTIVATION SEQUENCE (the standing next round: the two grants →
  activate_ci.py → ci-test1 dry smoke → ci-test2 full → cleanup → the
  cutover record in MAINTAINER + README).
- The beta80 field read (the owner's EYE) + the visual follow-ups.
- The MAINTAINER compression (the <60KB law vs ~700KB — the standing
  deferral, a doc-surgery round of its own).
- The diagnostics round (version-stamp, sweep-docstring chain,
  chain-debt doubles, dual-python deps, the Robolectric counts line).
- The standing beta80+ queue: the element picker; the BATCH-SELECTION UX
  (the owner's ask); the E2 verdict-gated native design refinements.

THE LOOP LAW binds the next prompt.
