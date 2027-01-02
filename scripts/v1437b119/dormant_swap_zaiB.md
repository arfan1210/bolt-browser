THE DORMANT INSTANT SWAP — an OPEN ITEM found by the beta119 diagnostics (zai-B, 2027-01-02)
================================================================================================
WHAT: FilterEngine's instant tier swap (tryPresetSwap, beta88 "Round 1.1") and the idle
spare-tier precompile have been SILENT MISSES on any device that never ran "Update
built-ins" — i.e. the default install.

THE EVIDENCE CHAIN (every line at the named site):
1. tierStateKey() (FilterEngine.java, "private static String tierStateKey") returns
   null when a list the tier derives has no update file:
       java.io.File f = builtinUpdateFile(p, k);
       if (!f.exists()) return null;   // the missing-file guard
   builtinUpdateFile(p, k) = filtersDir/builtin_<key>.txt.
2. "peterlowe" is ON in EVERY tier (FAST_SET/STRONG_SET and presetListOn's arms) and
   is the ONE list bundled in the APK (app/src/main/assets/filters/peterlowe.txt,
   72,431 B). builtin_peterlowe.txt is written only by the update paths ("Update
   built-ins" / the auto-update); builtinList() reads the asset when the file is
   absent — so the engine works fine from the asset ("pl=asset" in every field log,
   including the owner's beta114 log in this brief).
3. Therefore tierStateKey is null for every tier on such a device -> the publish tail's
   `if (k != null && ac != acBefore) recordTierBuild(...)` never records ->
   TIER_BUILDS stays empty -> tryPresetSwap returns false -> pillTierCached false ->
   every tier switch pays the 600 ms debounced parse; the precompile returns at
   `if (key == null) return;`. Observed in the first run of CompatDiagTest's swap law:
   after REAL parses under low and strong the cache read "active=null, no keys" and the
   swap returned false.
4. No test touched tryPresetSwap / TIER_BUILDS before this round (grep over
   app/src/test: zero hits) — the path has zero field miles AND zero unit miles.
   The owner's beta114 log carries no "preset swap instant"/"preset precompile" line
   across its five loads — consistent.

WHY IT IS NOT FIXED IN beta119: enabling a never-field-tested path to every user
inside a compatibility hotfix is the "half-wired engine" risk in its sharpest form
(the swap re-points the live containers off the UI thread's commit door). It needs
its own round + the owner's device check.

THE FIX SHAPE (for the next round): in tierStateKey, a list with no update file is
PRESENT when the APK bundles it — append ":asset" instead of returning null
(the asset is a stable identity for the build: it changes only with the APK);
keep returning null for a download-only list that is missing (that guard is right).
Then land CompatDiagTest's swap law as the first regression pin (it already drives
the door end to end once the file exists) and verify the switch feel on the device.

WHAT beta119 DOES ABOUT IT: the miss is NAMED — tryPresetSwap logs
`preset swap miss tier=<t> why=state-key-null (...)`, so every field log now shows
why the swap never fires; and the P2.1 switch line always reads `via=parse` on such
a device (never `via=swap`) — the dormancy is visible in the next exported log.
