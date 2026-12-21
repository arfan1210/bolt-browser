# HANDBACK.md — v1.4.37-beta62 (the brain's review channel)

ONE OWNER-BUNDLED BETA (the brain's REVISED beta62 brief e91cabc — the
crisis redirect: crashes + speed outrank dark polish, the bake-off slides
to beta63; the owner's 22:00 beta61 field log: "Bolt has some unexpected
stutters and crashes very often... via is still about 2 times faster 80%
of the time... I need bolt to be faster and smoother than via otherwise
this project is a failure." — vc209). THE ROOTS, all confirmed live
against the beta61 tree before a line was written: (a) THE CRASH ROOT
(code-anchored, definitive — BrowserActivity applyRendererPolicies):
`boolean waive = anyMedia && !media && !visible;` — the NO-MEDIA case
(the log's own vector, `rendererPolicies media anyMedia=false`) NEVER
waived ANY tab: all 113 tabs' renderers sat at (IMPORTANT, waived=false)
= platform MAX, and under trimMemory level=15 lmkd killed them with the
deaths reading didCrash=TRUE prioAtExit=2 (the log's 22:13:59 sequence:
trim 15 -> rendererGone tab=1/0/5/4 ALL didCrash=true -> app restart
22:14:06) while the rendererGone guard ESCALATES true crashes (3rd
death -> cache wipe, >4 -> crash-notice) — a memory kill masquerading
as a crash loop; (b) THE FILTER WEIGHT: `filters ready rules=666208
ms=10220` + ~11 MB resident across 8 lists (hzpro alone 5.3 MB) — the
FIRST parse was ~10 s of CPU contending the renderer and the resident
set fed the pressure; (c) THE COSMETIC DOCSTART: ~107 KB parsed+executed
per NEW document on the renderer main thread (chat.qwen 107474, google
110115). THE HONEST FRAME (the brain's own, kept): beta61 WON the
scroll battle (fpsAvg=60 fpsMin=59 ftJank=0); Via is faster largely
because it DOES LESS; the privacy-vs-speed tradeoff is the OWNER's
explicit call, never a silent default cut.

## (1) VERSION / IDs

PUBLISHED (v1.4.37-beta62, 2026-12-22): SOURCE release id 491547032 +
RELEASES release id 491547241, prerelease=true BOTH (verified live via
the API after the publish); /latest stays v1.4.36 (the live verify
line + the independent API read-back — the checker endpoint keeps the
stable); main UNMOVED f60b4f0 (ls-remote verified after the publish —
local main == origin/main, the release's `git push main` moved nothing).
APK 2,666,972 B (the 3,000,000 B law), md5 0939f651cbfc019965cda31cee
29ee48, cert bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee4608
2938ae4 — keytool-verified FIRST with the LEGACY store password (the
rotated offline value stale the EIGHTH round running; the cert
fingerprint is the invariant and it matched), apksigner-verified on the
staged artifact, BOTH download-backs anonymous + md5-matched, and
vc209/1.4.37-beta62 read back from INSIDE the APK (aapt: package:
name='com.bolt.browser' versionCode='209'
versionName='1.4.37-beta62'). release.sh exit 0 end-to-end — the chain
completed in ONE invocation over the PRE-STAMPED gates+smoke phases
(the full 154-rung ladder had already run green THIS SESSION on THIS
EXACT TREE via run_gates.py slices — scripts/.gate-results.txt, all 154
PASS — plus Robolectric 97/0/3 read from the results XML; the release
then ran build -> tag -> stage -> pubsrc -> pubrel, every phase exactly
once; the secret gate ran its FOUR passes along the way, all CLEAN).
THE TAG v1.4.37-beta62 pushed at the wip P2 head 162ea59 BEFORE the
release creation (ls-remote verified: the tag = the P2 head, not
main, not the handback commit-to-be). THE LADDER: 154 rungs, ALL GREEN
(v1483=#154, counted from the run_gates extraction; 153 live -> 154).

THE CHAIN: 3f681c2 (THE CHANGELOG FIRST — the standing law, the
field-reconciliation table rides CHANGELOG.md) + 7639abc (P1 the three
fixes: the waive belt + the two-wave warm + the weight table + the
profile + the cosmetic diet + the composition line + the weight-budget
keys; the compile leg green BEFORE the push — gradle
compileReleaseJavaWithJavac over the grafted JDK) + 162ea59 (P2 the
infra: rung #154 + THE PROBE + the standing sweep 157 files + the two
dated re-points + the version pins + the About entry) + this handback
commit.

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

Every root-claim was read against the live beta61 source BEFORE the fix
was written (the brief's own anchors re-checked, then measured where a
number existed to measure):

- THE WAIVE GATE: BrowserActivity L9719/L9732 both read
  `boolean waive = anyMedia && !media && !visible;` — the no-media case
  provably waives ZERO tabs (the decision-table sim over the owner's
  own 113-tab vector: RED leg 1, 0 waived). The crash-guard's
  escalation ladder (L15205-15220) confirmed byte-frozen — only
  didCrash=true deaths count toward the cache wipe / crash-notice, so
  the fix needs NO change there (the belt makes the trim-15 kills read
  didCrash=false, which the guard already treats as a non-event).
- THE MONOLITHIC WARM: warmAsync -> one `load()` over ALL enabled
  lists; the real fixture sizes measured from the repo itself:
  easylist 2132KB + easyprivacy 1493KB + hzpro 5272KB + agcookie 1010KB
  + agmobile 576KB = ~10.5 MB of giant text between process start and
  ready, vs the light trio (antiafk 71KB + peterlowe 70KB bundled +
  agurltrack 107KB) = 249 KB — the light wave carries 2.4% of the
  monolith's bytes (RED leg 2's own number).
- THE SHEET WEIGHT: the REAL budgeted generic selector set walked from
  the actual bundled/fixed lists in parse order (antiafk first): 1586
  selectors admitted by the 96_000/+48 budget walk; the beta61
  per-selector emitter emits 102,984 B (100.6KB) of sheet text — the
  dominant ~96% of the ~107KB docstart payload (RED leg 3's own
  number).
- THE PROC FIRST PASS: PROC_JS_TEMPLATE called run() synchronously at
  document-start (an essentially empty DOM — waste on the first-paint
  path), while the scriptlet runtime's own DOM family already rode
  DOMContentLoaded (the shape to copy).

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor slicing)

3a. THE WAIVE BELT (BrowserActivity.applyRendererPolicies — the doc
comment + both compute sites + the waive-vector diag; the apply walk
also counts tabs/med/vis and hands the vector to the summary via
`lastPolicyCounts = diagCounts;`):

```java
     * v1.4.37-beta62 — THE WAIVE BELT (the weight round's crash root,
     * the owner's 22:00 log: trimMemory 15 -> rendererGone didCrash=true
     * prioAtExit=2 x4 -> app restart). THE CORPSE: the old gate was
     * `waive = anyMedia && !media && !visible` — the NO-MEDIA case
     * (anyMedia=false, the overwhelmingly common one) NEVER waived ANY
     * tab, so every hidden renderer sat at (IMPORTANT, false) = the
     * platform MAX; under real pressure (level 15) lmkd killed those
     * max-priority renderers and the deaths read didCrash=TRUE — the
     * crash-guard's escalation ladder (3rd death -> cache wipe, >4 ->
     * crash-notice) then treated a MEMORY RECLAIM as a crash loop.
     * THE LAW: waive = !media && !visible — every HIDDEN NON-MEDIA
     * renderer rides (IMPORTANT, waived-when-hidden) ALWAYS, the
     * platform's documented sacrifice mode; under pressure lmkd then
     * reclaims the hidden renderers GRACEFULLY (didCrash=false -> the
     * v1.4.21 phoenix rebuild on next show, no escalation, no app
     * death). The visible tab and every media-holding tab keep (IMPORTANT,
     * false) = never waived = the maximum protection.
     * CRITICAL DISTINCTION (the frozen sleep laws stand): waive != sleep
     * — it only lowers the priority so the OS MAY reclaim under REAL
     * pressure; it never proactively kills a tab and never touches the
     * sleep decision table (TabManager's recent-4/idle-10m/level-15
     * thumbnail-only laws are byte-untouched). While media plays, the
     * media case keeps its exact v1.3.25 shape.
     ...
                    boolean waive = !media && !visible;   // (x2: the sig walk + the apply walk)
     ...
            try {
                com.bolt.browser.util.Diag.log(this, "rendererPolicies " + why
                        + " anyMedia=" + anyMedia
                        + " tabs=" + diagCounts[0] + " med=" + diagCounts[1]
                        + " vis=" + diagCounts[2] + " waive=" + diagCounts[3]);
            } catch (Throwable ignored) {}
```

The rendererGone guard stays byte-untouched (repair only inside
`if (detail.didCrash()) {` — a didCrash=false reclaim never counts).

3b. THE STAGED WARM (FilterEngine.warmAsync — the once-latch + the
heavy-pending no-op + the two thread arms; `load(c, false)` keeps the
old fp-guarded path for every later warm):

```java
    public static void warmAsync(Context c) {
        final Context app = c.getApplicationContext();
        try { fetchMissingAsync(app); } catch (Throwable ignored) {}
        boolean stage = false;
        synchronized (FilterEngine.class) {
            FilterEngine eng = get();   // the singleton + its fingerprint (reentrant lock)
            if (!lightWarmStarted && !heavyWarmPending && eng.lastParsedFp.isEmpty()) {
                lightWarmStarted = true;
                stage = true;
            } else if (heavyWarmPending) {
                return;   // wave 2 is already scheduled — the full parse is coming
            }
        }
        if (stage) {
            new Thread(() -> get().loadLight(app), "filters").start();
        } else {
            new Thread(() -> get().load(app), "filters").start();
        }
    }
```

3c. THE LOAD BOOKKEEPING (load(c, lightStage) head — the weight-table
reset, the profile re-read, the full-load-supersedes law; and the tail
— the never-fp law + the stage/pss ready words + the weight line +
the wave-2 schedule):

```java
        try { LIST_WEIGHTS.clear(); } catch (Throwable ignored) {}
        sPerfProfile = perfProfile(c);
        if (!lightStage) {
            synchronized (FilterEngine.class) {
                if (heavyWarmPending) { heavyWarmPending = false; heavyWarmCtx = null; }
            }
        }
     ...
            if (fullParse && !lightStage) lastParsedFp = fp;
     ...
                Diag.log(c, "filters ready rules=" + ruleCount
                        + " ms=" + (System.currentTimeMillis() - t0)
                        + " gen=" + generation + pssMb()
                        + (lightStage ? " stage=light" : ""));
     ...
                Diag.log(c, weightLine());
     ...
        if (lightStage) {
            try { scheduleHeavyWarm(c); } catch (Throwable ignored) {}
        }
```

3d. THE LIGHT-WAVE JOB FILTER (loadInner's jobs — the pinned per-key
builtinList shapes survive verbatim inside the addBuiltinJob calls; the
hzpro line carries the profile's named cut; the catalog + the custom
lists ride `if (!lightStage) { ... }`; the ladder workers get
THREAD_PRIORITY_BACKGROUND when !lightStage):

```java
            if (p.listEnabled("antiafk"))
                addBuiltinJob(jobs, lightStage, builtinList(c, p, "antiafk"), "Anti-adblock killer");
            ...
            if (p.listEnabled("hzpro") && !sPerfProfile)   // the profile's named cut
                addBuiltinJob(jobs, lightStage, builtinList(c, p, "hzpro"), "HaGeZi Multi PRO");
     ...
    private static void addBuiltinJob(java.util.List<Object[]> jobs,
            boolean lightStage, String text, String source) {
        try {
            if (lightStage && (text == null || text.length() > LIGHT_WAVE_MAX)) return;
            jobs.add(new Object[]{text, source});
        } catch (Throwable ignored) {}
    }
```

3e. THE IDLE GATE (FilterEngine statics — the frozen-law note rides the
code; the tick fires on 10 s idle OR the 45 s cap, the full parse at
background priority; BrowserActivity.dispatchTouchEvent stamps the
clock at every ACTION_DOWN):

```java
    private static final long WAVE2_IDLE_MS = 10_000L;
    private static final long WAVE2_CAP_MS = 45_000L;
     ...
    public static void noteUserActivity() {
        try { lastUserActivityMs = android.os.SystemClock.uptimeMillis(); }
        catch (Throwable ignored) {}
    }
     // heavyWarmTick: idle/cap -> "filters heavy warm fire idle=<0|1> cap=<0|1>"
     // -> new Thread("filters-heavy") at THREAD_PRIORITY_BACKGROUND -> get().load(c)
```

3f. THE WEIGHT TABLE (parse()'s record — the bucket delta across THIS
parse; the weight line: per-list rules/KB + the totals + profile=1):

```java
        final long wRules0 = bb != null ? bb.block.count + bb.allow.count : 0L;
        final long wT0 = System.currentTimeMillis();
     ... the line walk ...
        try {
            if (bb != null) {
                recordWeight(source, bb.block.count + bb.allow.count - wRules0,
                        text.length(), System.currentTimeMillis() - wT0);
            }
        } catch (Throwable ignored) {}
```

3g. THE GROUPED SHEET (cssFor's emit + the budget ternary — the walk
byte-identical, only the bar moved into the profile's ternary; the
sanity walk isolates suspects):

```java
            final int budget = sPerfProfile ? 32_000 : 96_000;
            int gen = 0;
            for (String s : globalSelectors) {
                if (gen >= budget) break;
                gen += s.length() + 48;   // + the injected rule body
                all.add(s);
            }
     ...
        java.util.List<String> chunk = new ArrayList<>();
        for (String s : all) {
            if (!selectorSane(s)) {
                sb.append(s).append(RULE_BODY);
                continue;
            }
            chunk.add(s);
            if (chunk.size() >= GROUP_CHUNK) {
                emitGroup(sb, chunk);
                chunk.clear();
            }
        }
        if (!chunk.isEmpty()) emitGroup(sb, chunk);
     ...
    private static final String RULE_BODY =
            "{display:none!important;visibility:hidden!important;}\n";
    private static final int GROUP_CHUNK = 32;
```

3h. THE LAZY PROC FIRST PASS (PROC_JS_TEMPLATE — the scriptlet family's
own shape; the MO sweep + the 60 s window unchanged):

```js
// v1.4.37-beta62 — THE LAZY FIRST PASS (the cosmetic diet's per-page CPU
// leg): the first run rides DOMContentLoaded ... A document already past
// loading runs IMMEDIATELY (the readyState check — same as the scriptlet
// family).
function first(){try{run();}catch(e){}}
if(document.readyState==='loading'){try{document.addEventListener('DOMContentLoaded',first);}catch(e){}}
else first();
var tm=null;
```

3i. THE COMPOSITION LINE + THE WEIGHT-BUDGET KEYS + THE PROFILE ROW
(BrowserActivity's arm-site diag; the summary's fMB/cKB/awake;
FilterListsActivity's profileRow — the switch that names its own trade
+ the weight rows):

```java
                    int[] cp = lastCosmeticParts;
                    lastCosmeticBytes = payload.length();
                    com.bolt.browser.util.Diag.log(BrowserActivity.this,
                            "cosmetic docstart host=" + base
                                    + " bytes=" + payload.length()
                                    + " css=" + cp[0] + " proc=" + cp[1]
                                    + " sj=" + cp[2] + " riders=" + cp[3]);
     ...
                long fB = com.bolt.browser.adblock.FilterEngine.weightBytes();
                if (fB > 0) kv.put("fMB", ...);
                if (lastCosmeticBytes > 0) kv.put("cKB", ...);
                int[] pc = lastPolicyCounts;
                kv.put("awake", String.valueOf(pc[1] + pc[2]));
     ...
        r.title = "Performance profile";
        r.sub = "Skips HaGeZi PRO (5.3MB) + trims the generic cosmetic sheet (96→32KB)
                 — Via-class speed. Lists stay individually switchable; turn off anytime.";
        r.checked = prefs.b("filterPerfProfile", false);
```

## (4) THE RED->GREEN PROBE OUTPUT

scripts/weight_probe_beta62.py — RED on the pristine beta61 worktree
(git worktree at tag v1.4.37-beta61) / GREEN on this tree. The weight
numbers ARE the evidence:

RED (beta61):
```
  ok:   1 RED (beta61): the no-media vector waives ZERO of 113 — every renderer at platform MAX (the crash root)
  ok:   2 RED (beta61): one monolithic load — every list on the critical path, ready only after the full parse
  ok:   2 RED (beta61): the same split exists on disk — 10.2MB of lists sat between the process start and ready
  ok:   3 RED (beta61): the per-selector emitter — the 49-byte body rides EVERY selector
  ok:   3 RED (beta61): the budgeted sheet weighs 103KB (~103KB of the ~107KB docstart payload)
  ok:   4 RED (beta61): the proc pass runs at document-start (the empty-DOM waste)
  ok:   4 RED (beta61): no composition line (the payload's halves were invisible)
  ok:   4 RED (beta61): no performance profile — no owner switch, no named trade
  ok:   4 RED (beta61): no weight table — the lists' costs were unreadable
  weight_probe_beta62 (RED confirmed on beta61): ALL GREEN
```

GREEN (beta62):
```
  ok:   1 GREEN: the no-media vector (113 tabs, 1 visible) waives 112 — the hidden-tab belt
  ok:   1 GREEN: the media case keeps its exact v1.3.25 shape (111 of 113 hidden tabs waived)
  ok:   1 GREEN: the crash-guard escalation ladder stays inside the didCrash branch (no-escalation for reclaims)
  ok:   2 GREEN: the idle gate (10 s no-touch + the 45 s hard cap + the fire/schedule diags)
  ok:   2 GREEN: the heavy wave parses at background priority (the renderer keeps the CPU)
  ok:   2 GREEN: the real split — the light wave 249KB vs the giants 10MB (>10x off the critical path)
  ok:   3 GREEN: the budgeted generic set is real (1586 selectors, antiafk first)
  ok:   3 GREEN: the grouped sheet emits 23KB vs the per-selector 103KB — 4.37x fewer bytes at the SAME selectors
  ok:   3 GREEN: the grouping rides the live emitter (the chunk cap + the sanity walk + the shared body)
  ok:   4 GREEN: the composition line (cosmetic docstart bytes css= proc= sj= riders=)
  ok:   4 GREEN: the performance profile — the owner's switch, default OFF
  ok:   4 GREEN: the profile's hzpro skip is keyed to the pref (never a silent cut)
  weight_probe_beta62 (beta62): ALL GREEN
```

The gate (scripts/test_v1483.py, rung #154) ran inside the full
154-rung ladder: ALL GREEN. Robolectric 97/0/3 (read from the results
XML). The sweep (repin_gates_1483.py): 157 files re-pointed, the
idempotence check re-ran 0.

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

NEXT FIELD LOG MUST CARRY (the round's own diag set — each fix ships
with the line that PROVES it):
- `rendererPolicies <why> anyMedia=0 tabs=113 med=0 vis=1 waive=112` —
  the waive vector (the crash fix's own proof: the no-media case now
  waives; a trim-15 storm under this vector must print
  `rendererGone ... didCrash=false` lines — the graceful reclaims
  replacing the didCrash=true storms; any didCrash=true line left is a
  TRUE crash, a different corpse class, name it and it gets its own
  round).
- `filters ready rules=<small> ms=<hundreds> gen=1 pss=<MB> stage=light`
  seconds into the session, then `filters heavy warm scheduled
  idle=10000ms cap=45000ms`, then at idle (or the cap)
  `filters heavy warm fire idle=1|0 cap=0|1` followed by the full
  `filters ready rules=666208 ms=<n> gen=2 pss=<MB>` — the two-wave
  warm's own trail (pss drops against beta61's ~11MB-class reads when
  the profile is ON; the light line's ms must read HUNDREDS vs the
  beta61 ~10220).
- `filters weight el=63612/2134KB ep=... hz=... total=666208/10.9MB` —
  the per-list weight table (the owner's keep-or-cut data; hzpro named
  with its own numbers).
- `cosmetic docstart host=<base> bytes=<n> css=<n> proc=<n> sj=<n>
  riders=<n>` — the diet's proof (css must read ~25KB-class vs beta61's
  ~103KB; the payload's bytes= correspondingly lower per family).
- `perf nav commit=<ms> finish=<ms> inj=... bytes=...` — the per-page
  load timings (the existing line; the diet + the lighter first wave
  should show in finish= against beta61's reads).
- The session summary's tail: `fMB=10 cKB=25 awake=2` beside
  fpsAvg/fpsMin/ftJank (fps must stay >=55 — the beta61 envelope
  rides; any regression outranks this round's wins, per the brief).
ACCEPTANCE (RMX2020): the crash storm ends under memory pressure
(hidden tabs reclaim gracefully, no app restart, no crash-notice);
startup feels materially faster (the hosts block blocks early, the
first pages load against the light wave); the scroll stays at the
beta61 feel. The Via stopwatch + the owner's eye decide; the DECISION
THE OWNER OWNS: which heavy lists stay (the weight table + the
per-list rows) and whether the Performance profile ships ON (it rides
OFF by default).

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

- BRAIN'S ESTIMATE vs THE MEASURED DIET: the brief sized the cosmetic
  payload at ~107KB and the grouping win at an implicit ~half; the
  MEASURED budgeted sheet at the beta61 tree is 102,984 B over 1586
  real selectors, and the grouped emitter emits 23KB — 4.37x fewer
  bytes, not ~2x (the real selector set's average length is longer
  than the 30-char model, so the shared body amortizes more). The
  estimate was conservative; the shipped win is bigger, and the probe
  + the composition line carry the measured numbers (the evidence, not
  the estimate).
- THE BRAIN'S WAVE-1 CHOICE, REFINED: the brief named "the hosts block
  immediate"; the shipped light wave is SIZE-DECIDED (every enabled
  built-in <= 400 KB), which puts antiafk + Peter Lowe + agurltrack on
  the critical path (249KB) and leaves every giant to wave 2 — the
  parse-order law (antiafk first) survives wave 1 because the jobs
  keep the exact list order, and wave 2's full parse reproduces the
  byte-identical monolithic containers (the light re-parse at idle is
  the price, paid off the critical path). This is the honest reading
  of the brief's own "hosts-block immediate" — no protection state
  ships that the full parse does not reproduce exactly.
- THE IDLE GATE is a PARSE-THREAD clock, not a sleep: the brief's
  frozen-law note demanded the sleep table untouched; the idle gate
  schedules ONLY the filter parse thread (the code comment says so in
  the code's own words); the touch stamp is one volatile write in
  dispatchTouchEvent. No tab, no renderer, no sleep decision was
  touched.
- THE FIRST-LANDING PIN DRIFT (this round's own corpse, caught by the
  gate before the push): test_v1483's first draft pinned
  `boolean firstLanding` inside `FE.split("fetchMissingAsync")[1]
  [:1200]` — the first "fetchMissingAsync" occurrence is the warmAsync
  CALL, and the staged warmAsync grew ~20 lines of doc this round, so
  the 1200-char window no longer reached the method body. Fixed by
  anchoring the split on `public static void fetchMissingAsync` (the
  method definition). The gate failed once, was fixed in the gate
  (not by moving code) — the beta22 progressive law's own leg is
  byte-untouched in the code.
- THE WARMASYNC SINGLETON NULL (caught in-round, before any run): the
  first draft read `instance != null && instance.lastParsedFp...` —
  at the process-start warm the singleton does not exist yet (get()
  never ran), so every first warm would have taken the OLD monolithic
  path and the staging would never have fired. Fixed by calling
  get() inside the synchronized block (reentrant) first. The probe
  pins the staged arm, the gate pins the loadLight line.
- THE STALE TRANSFORMS CACHE + THE LEGACY PASSWORD (the sandbox
  recycle set, paid again): the fresh sandbox's first gradle run died
  on "Could not read workspace metadata" (the recycled transforms
  cache — wiped per the beta61 law: transforms + workerMain + the
  journal); the keystore opened with the LEGACY password the EIGHTH
  round running (the rotated file value stale — the CERT fingerprint
  is the invariant, keytool-verified FIRST, matched exactly).
- THE GATE'S OWN SYNTAX WART: the sweep's dated re-point appends its
  note after the `need(...,` line — inside an open call, a legal
  Python comment slot (the v1.4.37-beta33 precedent's own shape);
  the two re-pointed gates (v1451's budget ternary + v1457's
  light-stage fingerprint law) re-ran green immediately after.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta63 = THE DARK-ENGINE BAKE-OFF (the deferred brief, MAINTAINER
  5679): E1 filter (baseline) vs E2 gated Chromium algorithmic
  darkening (the safe Via hybrid, re-test the v1.3.90 corpses on
  WebView 159) vs E3 Dark Reader Dynamic (MIT, 354KB, heavy) —
  lab-first + device truth, ship the measured winner behind the
  verdict/toggle gate, E1 frozen fallback.
- beta64 = the element picker; the diagnostics round after.
- Deferred with this round's numbers now in hand: the bar-inset probe,
  the switch-snap budget probe, the per-request tunnel-lookup cost
  (the weight table gives the owner the list levers; a lighter
  automaton is a future round if the field log still names it).
- The device log is the owner's to export and send the brain directly
  (the app never uploads logs — the privacy law); if it arrives,
  commit a privacy-safe copy as scripts/v1437/field_log_beta62_
  evidence.txt.
