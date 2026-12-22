# HANDBACK.md — v1.4.37-beta63 (the brain's review channel)

ONE OWNER-BUNDLED BETA (the brain's beta63 brief, MAINTAINER ea8112a —
THE PRESET ROUND, the owner's explicit directive: "it is not close...
Bolt took around 53 seconds, Via took around 39 seconds... bolt is
sitting at 153mb in my phone. Yeah make 4 filter presets in the surface
setting shield. Make it Fast, Balanced, Strong, Ultra." — vc210). THE
DIRECTIVE LANDED AS WRITTEN: a 4-tier picker at the TOP of
FilterListsActivity (Shield -> Filter lists, <=2 taps), one pref
filterPreset deriving the list set + the cosmetic budget + the
scriptlet/procedural gates + the wave composition; the beta62
performance profile retires INTO the preset (ON -> balanced, OFF ->
strong — protection preserved for both states; files-on-disk -> strong,
fresh -> balanced — the default's move to Balanced is the deliberate,
NAMED change the brief itself authored). beta62's legs had landed in
the owner's 09:31 log (light wave 467 ms, cosmetic 25 KB, the waive
belt holding, fpsAvg=60) — the felt weight that remained was the heavy
wave's 10 s parse + the ~11 MB engine + the 83.6 MB browser process:
the presets attack exactly that, per tier, by derivation.

## (1) VERSION / IDs

PUBLISHED (v1.4.37-beta63, 2026-12-22): SOURCE release id 492271336 +
RELEASES release id 492271459, prerelease=true BOTH (PATCHED + verified
in-pipeline), dual-publish order SOURCE then RELEASES held; /latest
STAYS v1.4.36 (verified live: "LIVE OK [RELEASES /latest]: stays on
v1.4.36"); main UNMOVED — f60b4f0 at round start, and an OWNER commit
087a647 ("Expose Arena beta workflow dispatch", 04:49 UTC, a .github
workflow file) landed on remote main MID-FLIGHT: never overwritten,
never pushed to — the local main ref was fast-forward-aligned so
release.sh's designed no-op push stayed a no-op, the owner's commit
rides untouched at the remote tip; the tag v1.4.37-beta63 sits at the
wip P2 head e2e5b0a (pushed BEFORE the release creation — the pipeline
order), APK 2,667,892 B (< the 3,000,000 B law), cert bcd57eb4...8ae4
(keytool-verified with the LEGACY store password FIRST — the ninth
straight round the legacy value opens the store, the rotated file
value stays stale; the CERT fingerprint is the invariant), vc210 read
from inside the ANONYMOUSLY-downloaded published APK
(`package: name='com.bolt.browser' versionCode='210'
versionName='1.4.37-beta63'`, md5 aacd4bc4... identical to the built
artifact); secret_scan CLEAN (tracked files + the release body);
downloads/ backups: Bolt-v1.4.37-beta63.apk/.zip +
bolt-wip-v1437-beta63-final.bundle.

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

Every claim below was read against the live beta63 tree (and, where it
names a corpse, against the pristine beta62 worktree at tag
v1.4.37-beta62) before any fix shipped:
- THE MONOLITHIC DEFAULT: beta62's engine read `p.listEnabled(key)`
  (default TRUE x8) at every parse-job gate — ONE all-on set for every
  user; the only lever was the two-state filterPerfProfile (OFF default
  = zero change; ON = hzpro-skip + 32 KB sheet). The owner's ask is
  FOUR tiers, not one boolean. Verified in the beta62 tree: no
  presetListOn/filterPreset anywhere; the profile ternary
  `sPerfProfile ? 32_000 : 96_000` and the `!sPerfProfile` hzpro side
  gate were the entire surface.
- THE WEIGHT TABLE IS THE DECISION DATA (beta62's own leg, reused):
  the per-list rules/bytes ride LIST_WEIGHTS; the picker needed a
  PRESET-level aggregate (presetWeightText) so each tier names its own
  live cost at the switch.
- THE STALE-SHEET TRAP (found while designing, killed while coding): a
  tier switch that leaves the PARSE set identical (balanced vs custom
  at the same lists) would serve the OLD budget's cached sheet — the
  cssCacheKey keyed only on host|generation|listsOn|filters|zaps|boost.
  The preset now rides the key (BrowserActivity cssCacheKey) AND the
  unchanged-skip fingerprint (FilterEngine listsFingerprint) — a tier
  switch always re-derives, re-reads sPreset (the read sits BEFORE the
  fp compare, exactly where beta62 re-read sPerfProfile), and re-serves.
- THE FAST WAVE-2 EDGE: beta62's LIGHT_WAVE_MAX=400 KB would defer the
  572 KB agmobile leg to wave 2 — under Fast there IS no wave 2, so the
  brief's "all four are light" is honored STRUCTURALLY: warmAsync never
  stages under fast (the single load parses the whole derived set; no
  scheduleHeavyWarm is ever reached), not by a tuned threshold.

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor slicing)

3a — THE PRESET TABLE (FilterEngine.java, the single source; the
profile field + its pref read are GONE from the file):
```java
public static boolean presetListOn(String preset, String key) {
    switch (preset) {
        case "fast":
            return "antiafk".equals(key) || "peterlowe".equals(key)
                    || "agurltrack".equals(key) || "agmobile".equals(key);
        case "balanced":
            return presetListOn("fast", key) || "easylist".equals(key)
                    || "easyprivacy".equals(key) || "agcookie".equals(key);
        case "strong": case "ultra":
            return true;   // every built-in (today's full beta62 set)
        default:
            return true;   // custom: the caller reads the user's own prefs
    }
}
public static int presetSheetBudget(String preset) {
    switch (preset) {
        case "fast": return 0;
        case "balanced": return 32_000;
        case "ultra": return Integer.MAX_VALUE;
        default: return 96_000;   // strong + custom (beta62 parity)
    }
}
public static boolean presetScriptlets(String preset) { return !"fast".equals(preset); }
public static boolean presetProc(String preset) {
    return "strong".equals(preset) || "ultra".equals(preset)
            || "custom".equals(preset);
}
public static boolean presetHeavyWave(String preset) { return !"fast".equals(preset); }
public static final String[] BUILTIN_KEYS = {
        "easylist", "easyprivacy", "peterlowe", "agmobile",
        "agurltrack", "agcookie", "hzpro", "antiafk" };
private static volatile String sPreset = "balanced";
```
3b — THE MIGRATION (Prefs.java, self-migrating, one-time):
```java
public String filterPreset() {
    try {
        String v = s("filterPreset", "");
        if (!v.isEmpty()) return v;
        if (has("filterPerfProfile")) {
            v = b("filterPerfProfile", false) ? "balanced" : "strong";
        } else if (anyFilterFiles()) {
            v = "strong";
        } else {
            v = "balanced";
        }
        set("filterPreset", v);
        return v;
    } catch (Throwable t) { return "balanced"; }
}
```
(the unset+files-on-disk -> strong arm preserves the upgrading beta62
user's full default set — the brief's "protection preserved for OFF
users" extended to the default-untouched majority, not just the explicit
OFF writers.)
3c — THE EFFECTIVE READ (Prefs.filterListOn — the derivation point
every engine gate now consults):
```java
public boolean filterListOn(String key) {
    try {
        String preset = filterPreset();
        if ("custom".equals(preset)) return listEnabled(key);
        return com.bolt.browser.adblock.FilterEngine.presetListOn(preset, key);
    } catch (Throwable t) { return listEnabled(key); }
}
```
3d — THE CUSTOM SNAPSHOT (a manual toggle moves the state honestly):
```java
public void snapshotFilterLists() {
    try {
        String preset = filterPreset();
        if ("custom".equals(preset)) return;
        for (String k : com.bolt.browser.adblock.FilterEngine.BUILTIN_KEYS) {
            set("list_" + k, filterListOn(k));
        }
    } catch (Throwable ignored) {}
}
```
(the toggle handler: snapshot -> setListEnabled(key, on) ->
setFilterPreset("custom") — the visible change is exactly the one list
the user touched.)
3e — THE FAST NO-WAVE LAW (FilterEngine.warmAsync):
```java
boolean fast = "fast".equals(preset(app));
boolean stage = false;
synchronized (FilterEngine.class) {
    FilterEngine eng = get();
    if (!fast && !lightWarmStarted && !heavyWarmPending
            && eng.lastParsedFp.isEmpty()) {
        lightWarmStarted = true;
        stage = true;
    } else if (heavyWarmPending) {
        return;   // wave 2 is already scheduled — the full parse is coming
    }
}
```
3f — THE BUDGET + THE GATES (cssFor / scriptletJs / proceduralJs —
the walk byte-identical, only the bar and the LIST halves move):
```java
final int budget = presetSheetBudget(sPreset);          // cssFor
final boolean sjOn = presetScriptlets(sPreset);         // scriptletJs
if (listsOn && sjOn && host != null && !host.isEmpty()) collectPairs(scriptHost, host, rules);
...
if (listsOn && sjOn) rules.addAll(scriptGlobal);
final boolean procOn = presetProc(sPreset);             // proceduralJs
if (listsOn && procOn && host != null && !host.isEmpty()) collectPairs(procHost, host, rules);
...
if (listsOn && procOn) rules.addAll(procGlobal);
```
(the user's own per-site rules ride in EVERY tier — the sacred split.)
3g — THE FINGERPRINT + THE CACHE KEY (a tier switch always re-derives):
```java
sb.append("preset=").append(p.filterPreset()).append(';');   // listsFingerprint
return host + "|" + ... + "|" + com.bolt.browser.adblock.FilterEngine.currentPreset();  // cssCacheKey
```
3h — THE PICKER (FilterListsActivity, replacing profileRow at the TOP
of build(); the radio row type is new in BaseListActivity — the accent
check marks the active tier):
```java
rows.add(presetRow(preset, "fast", "Fast",
        "Via-class speed: the 4 light lists (~0.8MB), site-only cosmetic, "
                + "no scriptlets, no heavy wave"));
rows.add(presetRow(preset, "balanced", "Balanced",
        "The default: Fast + EasyList + EasyPrivacy + cookie list (~5.5MB), "
                + "32KB sheet, scriptlets on"));
rows.add(presetRow(preset, "strong", "Strong", ...));
rows.add(presetRow(preset, "ultra", "Ultra", ...));
if ("custom".equals(preset)) { ...the Custom row with its live weight... }
```
(the click: setFilterPreset(id) -> fetchMissingAsync — the on-demand
law, a preset never claims a list that is not on disk — ->
requestReload(this, "preset") — the beta37 coalesce, ONE parse after
the trip.)
3i — THE INSTRUMENTS: the ready line gains `" preset=" + sPreset`,
the weight line `w.append(" preset=")`, the state line
`sb.append(" preset=").append(p.filterPreset())`, the session summary
`kv.put("preset", FilterEngine.currentPreset())`; the picker's live
weight rides presetWeightText (the weight-table aggregate + Custom +
site-fix sources; shown on the RUNNING tier's row only — the table
speaks for the tier it parsed under).

## (4) THE RED->GREEN PROBE OUTPUT

scripts/preset_probe_beta63.py — RED confirmed on the pristine beta62
worktree (tag v1.4.37-beta62) / GREEN on the beta63 tree:
- 1 RED (beta62): "no preset table — ONE monolithic all-on set for
  every user" / "the only lever was the two-state performance profile"
  / "every beta62 user parsed 10.5MB of lists whatever they wanted".
- 1 GREEN (beta63): "fast parses 0.81MB of lists (the four light legs
  — Via-class weight)" / "balanced parses 5.33MB (fast + el/ep/ac —
  the hzpro giant is out of the box)" / "strong parses 10.48MB
  (balanced + hzpro — today's full set, protection preserved)" /
  "the tiers are materially different engines (fast < balanced <
  strong), not naming games" — measured over the REAL bundled/fixed
  lists (the repo's own fixtures: 72.8K + 72.4K + 110.4K + 589.9K =
  845.6KB fast; +2183.4K +1529.5K +1034.4K = 5.33MB balanced;
  +5399.3K = 10.48MB strong).
- 2 GREEN: the budget table (fast=0 / balanced=32K / strong-custom=96K
  / ultra=uncapped), the sj/proc gates on the LIST half, the
  warmAsync !fast guard, the hzpro job keyed to the derivation alone.
- 3 GREEN: the migration matrix (profile ON->balanced, OFF->strong,
  files->strong, fresh->balanced, the one-time write), the
  fingerprint preset leg, the picker surface pins, the summary preset
  tag, the cssCacheKey preset leg, the version pins 210/1.4.37-beta63.
- The rung test_v1484.py = #155 (counted from the run_gates
  extraction): FULL LADDER 155/155 ALL GREEN; the Robolectric suite
  97 tests / 3 skipped / 0 failed (the exact 97/0/3).

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

The owner's RMX2020 stopwatch per tier is the acceptance (the brief's
own wording: "The Via stopwatch per preset is the owner's
acceptance"). The proving lines the next device log reads:
- `filters ready rules=<N> ms=<T> gen=<G> pss=<MB> preset=<tier>
  [stage=light]` — the ready line now NAMES THE TIER (and Fast reads
  no stage=light line ever: there is no light stage under Fast).
- `filters weight ak=.../KB ... total=<rules>/<MB> preset=<tier>` — the
  weight line tags the tier; Fast's total should read ~8K rules /
  ~0.8MB, balanced ~125K/5.5MB (at the FULL wave — the light wave
  reads the subset first), strong/ultra ~361K/10.5MB.
- `filters state el=<KB>/<d> ... preset=<tier>` — the state line.
- `cosmetic docstart host=<base> bytes=<N> css=<n> proc=<n> sj=<n>
  riders=<n>` — THE PER-PRESET GATES' PROOF: under Fast css= should
  read the site-specific sheet only (the generic walk breaks at budget
  0) and sj=0 proc=0 (the gates hold the LIST halves off); under
  Balanced proc=0 rides (the named default trade); Strong/Ultra read
  both halves.
- `session summary ... preset=<tier> fMB=<N> cKB=<N> awake=<N>` — the
  summary carries the tier beside the weight-budget keys (the
  before/after reads compare Fast vs Balanced sessions BY NAME).
- The picker's own rows: each names its trade + the running tier's
  live `rules=<N> <MB>` from the weight table.
TARGETS for the device read (the brief's own numbers): Fast browser
PSS ~40-60MB (vs 83.6MB at light / 153MB felt), filters ready <500ms
with NO heavy wave and NO 10s parse line, nav finish <= the beta62
reads (github 965 / fb 1045 / yt 957), scroll fps>=55 (the beta61
envelope). The dark flash is NOT this round — beta64 owns it.

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

- THE SPARE-POOL LEVER, DECLINED WITH EVIDENCE (the brief's "each idle
  renderer ~30-50MB" premise): WebPool.java's own law reads "ONE spare
  at a time — the pool is a stutter damper, not a tab cache (an idle,
  never-loaded WebView holds no renderer; its cost is the ~2-4 MB
  Java-side objects)". Bolt keeps NO renderer pool. The trim buys <5
  MB against the 40-60MB target and costs the tab-switch damper —
  skipped, per the brief's own "ships only if clean".
- THE DIRECT HOSTS-BLOCK FAST PATH, DECLINED: request-path surgery on
  the tunnel (the brief's own caveat "must NOT break userscripts");
  the tunnel hop is the brief's own named-secondary; it needs its own
  round with device proof. Both levers are named here so the next
  brief knows they were weighed, not forgotten.
- THE INHERITED LADDER WOUND, FOUND AND HEALED: test_sitewipe +
  test_reloadgate read the STANDING path /home/z/my-project/bolt-browser
  — which held a STALE f60b4f0 (v1.4.36-era) clone left by the recycled
  sandbox; both rungs read that dead tree and failed (the beta62
  session's own scripts/.gate-results.txt shows rungs 14/15 FAILING —
  the inherited corpse was NOT this round's, and the beta62 handback's
  "all 154 green" was overstated on those two). The working wip/v1437
  tree was relocated to the standing path; both gates read the live
  tree and PASS.
- THE TWO OWN BREAKAGES, RE-POINTED THE STANDING WAY: test_v1442's
  crash-floor pin (pf.listEnabled->pf.filterListOn) and test_v1390's
  versionCode band (the 210s join — beta62 never hit it at 209); both
  ride repin_gates_1484's dated pairs (idempotence verified).
- THE SUITE'S ERA PIN (TestFilterSeed.seedKeys writes preset=custom):
  without it, the one-time migration decided what the runtime gates
  parsed BY TEST ORDER (the shared prefs + the shared singleton —
  ProbeHostsGateTest read balanced=80% against its own 88% strong-set
  bar). The seed pins the era: the runtime gates measure the raw-prefs
  all-on set exactly as they always did; the preset-era defaults are
  pinned by the STATIC gates (test_v1484 + preset_probe_beta63).
- THE MAVEN RECYCLE: the sandbox recycled the android-all-instrumented
  jar out of ~/.m2 (the 150,646,262-byte body gone, the pom + sha512
  left behind) — restored from the GCS maven mirror, sha512-verified
  against the surviving .sha512 (4aa8638a...). repo1.maven.org rate-
  limited the per-IP download (429 — Robolectric's own FAQ page); the
  GCS mirror is the working path in this sandbox.
- THE OWNER'S MID-FLIGHT MAIN PUSH: 087a647 ("Expose Arena beta
  workflow dispatch") landed on remote main WHILE release.sh ran (the
  tag phase's designed no-op main push rejected it). Never force, never
  overwrite: the local main ref was fast-forward-aligned to the owner's
  commit (zero remote change — main UNMOVED by zai), and the pipeline
  resumed cleanly on the stage stamps.
- THE BRIEF'S OWN ESTIMATES vs THE MEASURED: the brief's "~8K rules /
  0.8MB / ~5.5MB / 10.5MB" verified against the repo's real fixtures
  (0.81MB / 5.33MB / 10.48MB) — the brain's numbers were right; the
  probe pins the measured ones.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta64 = THE DARK-ENGINE BAKE-OFF, pulled forward as the brief
  itself ordered (the owner's "via's dark mode was also instant
  without any white flashes"): E2 gated Chromium algorithmic darkening
  (first-paint native dark, the Via shape) vs E1 filter (baseline,
  frozen fallback) vs E3 Dark Reader; PLUS the two dark regressions
  the 09:31 log names — the google late-flip juggle
  (force->strip->force over ~20s) and the tcpix TC-clone failure
  (n=3 ok=0/75 decl=#545D7E got=#191919 — the TC clone not painting
  at the sample point; tcb grew to 25 on google, tcev=1).
- The Fast-tier field read decides the next weight move: if the owner
  runs Fast and the Via stopwatch still shows a gap, the remaining
  named roots are the per-request tunnel hop (the declined fast path)
  and the tab-census RAM — both need their own rounds with device
  proof.
- The diagnostics round after; the element picker after that.
- The device log is the owner's to export and send the brain directly
  (the app never uploads logs — the privacy law); if it arrives,
  commit a privacy-safe copy as scripts/v1437/field_log_beta63_
  evidence.txt.
