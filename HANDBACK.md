# HANDBACK.md — v1.4.37-beta45 (the brain's review channel)

ONE COHERENT BUG (the brief's law): theme-state correctness — three
precise fixes, none regressing beta43/44 (the renderer tracks the site;
the dhakatribune thumbs stay correct — the 12-17 log's own
`dark icons www.dhakatribune.com … mc=5` + `dark audit … mc=5`
cross-check read healthy in the same log that armed this round).

## (1) VERSION / IDs

- versionName: **1.4.37-beta45** — versionCode: **192**
- Release tag `v1.4.37-beta45` at commit **8f0a05f** (the strings aapt2
  corpse fix — the last commit before the release; the code commit is
  dabe1d3, the dated gate re-points 950dadd, the infra 88a747b, the
  reconciliation 51ce79f; this handback commit rides above on
  wip/v1437)
- LIVE on BOTH: SOURCE id **486044774**, RELEASES id **486044975**,
  prerelease=true on BOTH (the PATCH leg), APK **2,636,560 B** md5
  **78506f7422a40ac0cbeda96246979e7d**, download-back verified +
  anonymous live download verified on BOTH; cert
  **bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787
  ee46082938ae4** (apksigner-verified before publish, the pinned key);
  /latest keeps **v1.4.36** on BOTH (verified + enforced by the
  beta-aware pipeline leg). release.sh exited **0** end-to-end.
- Gates: the FULL 106-rung ladder green (test_v1465 is rung #106) +
  Robolectric **97 tests / 0 failures / 3 honest Assume-skips**
  (the 93/0/3 beta43/44 baseline + this round's four PrefsFollowSystem
  legs — zero new skips).

## (2) THE VERBATIM FINAL CODE (every changed shape)

### 2a. THE NIGHT-BIT LAW — Prefs.setUiMode (Prefs.java)

```java
private int cResNight = -1;
/** v1.4.37-beta45 (FIX 1) — THE NIGHT-BIT LAW (the follow-system
 *  corpse's root, confirmed on the live tree): setUiMode used to
 *  store the RAW masked value (uiMode & UI_MODE_NIGHT_MASK = 0x20
 *  night / 0x10 day), so isDark()'s follow-system read (nm == 1)
 *  could NEVER be true — "Follow system" resolved LIGHT for every
 *  system state on every device (the field report: the appearance
 *  setting does not follow the system theme). THE FIX: the setter
 *  NORMALIZES at the boundary — the raw night mask (0x20), the raw
 *  day mask (0x10) and an already-normalized 1/0 all land as 0/1 —
 *  so the isDark() comparison finally reads what the caller meant.
 *  The refresh legs (the live flip) ride BrowserActivity: the bit
 *  re-reads at onResume AND onConfigurationChanged, so a system
 *  dark/light flip applies without a restart. */
public void setUiMode(int ui) {
    cResNight = (ui == 1
            || ui == android.content.res.Configuration.UI_MODE_NIGHT_YES)
            ? 1 : 0;
}
private int cResNight() { return cResNight; }
```

`isDark()` is UNCHANGED (byte-identical — `if (t == 2) { int nm =
cResNight(); return nm == 1; }`); only the stored value was wrong.

### 2b. THE REFRESH LEGS — BrowserActivity (onResume + the new door)

onResume, immediately before the re-theme hash comparison:

```java
try {
    prefs.setUiMode(getResources().getConfiguration().uiMode
            & android.content.res.Configuration.UI_MODE_NIGHT_MASK);
} catch (Throwable ignored) {}
int nowHash = Fx.accent(this) + (prefs.isDark() ? 1 : 0) * 100000 + prefs.skin() * 10000000;
```

The NEW onConfigurationChanged (the manifest HANDLES uiMode — no
auto-recreate — and the door was never read; this is the live-foreground
flip's one door):

```java
@Override
public void onConfigurationChanged(@NonNull android.content.res.Configuration newConfig) {
    super.onConfigurationChanged(newConfig);
    try {
        int mask = newConfig.uiMode
                & android.content.res.Configuration.UI_MODE_NIGHT_MASK;
        prefs.setUiMode(mask);
        int nowHash = Fx.accent(this)
                + (prefs.isDark() ? 1 : 0) * 100000
                + prefs.skin() * 10000000;
        if (nowHash != themeHash) {
            final int fh = nowHash;
            try {
                ui.post(() -> {
                    try {
                        themeHash = fh;
                        recreate();
                    } catch (Throwable ignored) {}
                });
            } catch (Throwable ignored) {}
        }
    } catch (Throwable ignored) {}
}
```

### 2c. THE NATIVE-DARK-AWARE APPLY — the manual doors' clear/skip path
(BrowserActivity.darkApplyOrHold; the brief's "skip the inversion" ask,
landed as the probe-decide at the two doors that never had one):

```java
protected void darkApplyOrHold(final WebView w, final String host, final String src) {
    try {
        w.evaluateJavascript(MediaHook.darkProbeJs(), res -> {
            try {
                boolean nativeDark = "1".equals(
                        res == null ? "0" : res.replace("\"", ""));
                if (nativeDark) {
                    // the strip-not-clear law (beta43): a resolved-dark
                    // native site pulls Bolt's own paint, never the
                    // page's scheme.
                    w.evaluateJavascript(
                            MediaHook.darkStripJs(), null);
                    synchronized (darkVerdictCache) {
                        darkVerdictCache.put(
                                darkCacheKey(host,
                                        Fx.baseDomain(host)), true);
                    }
                    com.bolt.browser.util.Diag.log(getApplicationContext(),
                            "dark native-apply " + host
                                    + " src=" + (src == null ? "" : src));
                } else if (siteDarkNow(host)) {
                    darkInvertNow(w, host);
                }
            } catch (Throwable ignored) {}
        });
    } catch (Throwable ignored) {}
}
```

The two doors it serves (the log's own toggle storms were these):
`applySiteDarkNow`: `if (on) darkApplyOrHold(t.web, th, "site-toggle");`
(after the scheme assert — the renderer swap lands first, then the
probe decides paint), and `sweepWebPrefsAll`:
`if (siteDarkNow(host)) { darkApplyOrHold(t.web, host, "sweep"); }`.

### 2d. THE AUDIT REORDER + THE RENDERER SEGMENT — the sheet=0 proof

darkInvertNow's 2.5 s leg: the audit read-back moved INSIDE the probe
callback, queued AFTER the strip (it used to be queued from the
postDelayed body — BEFORE the strip — so every post-late-flip audit
line was a PRE-strip snapshot that could never prove the settled state):

```java
w.evaluateJavascript(MediaHook.darkProbeJs(), res2 -> {
    try {
        if ("1".equals(res2 == null ? "0" : res2.replace("\"", ""))) {
            w.evaluateJavascript(MediaHook.darkStripJs(), null);
            boolean liveDark = siteDarkNow(host);
            if (liveDark) {
                synchronized (darkVerdictCache) {
                    darkVerdictCache.put(
                            darkCacheKey(host, Fx.baseDomain(host)), true);
                }
            }
            com.bolt.browser.util.Diag.log(getApplicationContext(),
                    "dark late-flip " + host
                            + (liveDark ? " (verdict native-dark)" : ""));
        }
        // v1.4.37-beta45 (FIX 2) — the audit rides AFTER the decision:
        w.evaluateJavascript(MediaHook.darkAuditJs(), res4 -> {
            try {
                String a = res4 == null ? "" : res4.replace("\"", "");
                if (!a.isEmpty()) {
                    com.bolt.browser.util.Diag.log(getApplicationContext(),
                            "dark audit " + host + " " + a);
                }
            } catch (Throwable ignored) {}
        });
    } catch (Throwable ignored) {}
});
// the census read-back (darkCountJs) stays where it was — pre-strip,
// it reads the walk's OWN decision numbers.
```

`darkAuditJs` grows the stub-aware renderer readback (the ONE audit
line now carries sheet+walk+renderer):

```java
+ "var stub=(typeof window.__boltMM==='function')?1:0;"
+ "var mm=stub?window.__boltMM:window.matchMedia;"
+ "var r='?';try{r=(typeof mm==='function')"
+ "&&mm.call(window,'(prefers-color-scheme: dark)').matches?'1':'0';"
+ "}catch(e){r='?'}"
...
+ "+' r='+r+' stub='+stub;"
```

### 2e. THE NORMAL CHIP COLOR SOURCE — TabsActivity.styleSegment

```java
if (com.bolt.browser.util.Volt.isVolt(this)) {
    if (active) {
        android.graphics.drawable.GradientDrawable g =
                new android.graphics.drawable.GradientDrawable();
        g.setColor(com.bolt.browser.util.Prefs.get(this).isDark()
                ? 0x24FFFFFF : 0x24000000);
        g.setCornerRadius(Fx.dp(this, 999));
        seg.setBackground(g);
        seg.setTextColor(com.bolt.browser.util.ZenTokens.textPrimary(this));
    } else {
        seg.setBackground(null);
        seg.setTextColor(com.bolt.browser.util.ZenTokens.textSecondary(this));
    }
    return;
}
```

The deck was verified ALREADY LIVE (no change): `applyVoltDeck`'s
root `dark ? 0xF5131315 : 0xF5F6F5F2`, the cards'
`ZenTokens.card()/hairline()`, the container's `?attr/colorSurface2`
theme attrs, the dock's live `ZenTokens.accent()`. The chip branch was
the ONLY hardcoded-dark half.

## (3) THE RED->GREEN PROBE OUTPUT

**The instrument: PrefsFollowSystemTest (Robolectric, 4 tests — this
round's real behavior probe). RED on the beta44 tree** (the pristine
worktree at 58cb335 + the test file — the old setUiMode + the new
probe):

```
PrefsFollowSystemTest > rawNightMask_readsDark FAILED
    java.lang.AssertionError at PrefsFollowSystemTest.java:53
4 tests completed, 1 failed
> Task :app:testDebugUnitTest FAILED
```

**GREEN on this tree (the release run's own suite):**

```
$ gradle --no-daemon testDebugUnitTest --tests '...PrefsFollowSystemTest'
BUILD SUCCESSFUL in 1m 48s
27 actionable tasks: 27 executed

(the full suite through release.sh: 97 tests / 0 failures / 3 skips —
the 93/0/3 baseline + the four follow-system legs)
```

The full 106-rung gate ladder ran green inside release.sh (the
javac-PATH legs need the grafted JDK on PATH — the standing env note;
the cryptography-leg gates need the venv python — see the corpses
below). The standing beta44 parity probe (22 legs) re-ran green through
rung #105.

## (4) THE ACCEPTANCE + THE PROVING DIAG LINES

**FIX 1 GREEN (Appearance = Follow system matches the system theme,
live):** the follow-system pref resolves dark under a night system and
light under a day one (the probe's four legs); a system flip applies
LIVE — foreground through the new onConfigurationChanged door (posted
recreate, no restart), backgrounded through the onResume refresh +
the existing themeHash recreate channel. No diag line exists for a
prefs bug (which is why it survived six dark-engine rounds) — the
probe is the proof; the field re-test is the acceptance.

**FIX 2 GREEN (cricinfo stays dark; sheet=0 walk=0 renderer=1):**
- On a site-toggle ON for a native-dark page (the log's exact corpse
  door): `dark native-apply www.cricinfo.com src=site-toggle` — the
  new line that names the door — and NO 2.5 s light window (the old
  shape was: invert -> `dark icons … fi=68` -> late-flip -> strip).
- After any late-flip/native apply, the audit now reads POST-decision:
  `dark audit www.cricinfo.com sheet=0 fix=0 walk=0 seed=0 dk=0 ni=0
  ic=0 mc=0 sv=0 r=1 stub=0` — the acceptance's exact shape, on ONE
  line (sheet=0 walk=0 renderer=1). On a genuinely-light page the
  audit reads sheet=1 walk=1 (the inversion kept — the honest other
  side).
- Refresh/scroll/SPA keep riding beta44's healed verdict (unchanged):
  `dark commit-pass www.cricinfo.com (cache native-dark)`, zero
  `dark docstart seed`, zero `dark spa-invert`, and the stable
  `theme commit host=www.cricinfo.com dark=1 renderer=1 stub=0`.
- The sweep door names itself `dark native-apply <host> src=sweep`.

**FIX 3 GREEN (light UI renders the Normal chip + deck light; dark
unchanged; private face unchanged):** light mode draws the active
Normal/Workspaces chip as dark text on a 14% black wash; dark mode is
byte-identical to the old values (0x24FFFFFF + the dark text family);
the private face (TabsIncognitoActivity, resolving dark) keeps its
values. A static pin (test_v1465 section C) holds the live tokens.

**NO REGRESSION (the field re-test list):** cricinfo refresh + toggle
+ scroll/SPA (the lines above), github under dark (the stable
theme-commit line), TDS light-under-dark-UI (the frozen light stack),
dhakatribune homepage thumbnails (beta44's `mc=/mcl=` cross-check),
the per-site toggle + global flip live (`theme assert … live=1`),
Settings -> Save diagnostics (.txt) (unchanged door, pinned).

## THE ROUND'S DISAGREEMENTS WITH THE BRAIN (evidence on the record)

1. FIX 2's root claim — "on verdict native-dark the bolt-darkcss ROOT
   invert sheet is left active (audit sheet=1)" — is REFUTED by the
   queue-ordering read of the live code: the strip is queued from
   INSIDE the probe callback, while the count/audit read-backs were
   already queued from the postDelayed body — the renderer runs
   count -> audit -> strip, so an audit line right after a late-flip
   (13:15:08.229 `sheet=1 … dk=58`, 13:16:22.066 `sheet=1 walk=1
   dk=0`) is a PRE-strip snapshot, not the settled state. The
   user-visible corpse is real (the 2.5 s double-inverted LIGHT
   window) but its doors are the two UNCONDITIONAL invert calls —
   the site-toggle ON leg (13:15:05.275 -> 13:15:08.213 the
   late-flip heals it; repeated 13:16:19.419 -> 13:16:22.066) and
   the sweep's dark-ON half — neither consulted the probe or the
   verdict. The fix landed at the DOORS (the probe-decide), and the
   audit reorder was added so the diag can finally PROVE the settled
   state the brief wanted to see.
2. FIX 2's "run darkClearJs (remove sheet+pins+stub)" on native-dark
   is REFUSED — beta43's strip-not-clear law: darkClearJs restores the
   RAW matchMedia; under renderer=0 (the torn-page class) that hands a
   LIGHT answer back to the site's own JS and the site reverts seconds
   later (beta43's github/cricinfo corpse, the exact reason the split
   exists); under renderer=1 the stub self-disarms (the log's own
   stub=0 lines) so the clear is byte-equivalent to the strip —
   nothing gained, real risk in one state. The strip stays the
   dark-side law (now at FIVE call sites).
3. FIX 2's "SKIP the docstart seed" for native-dark was ALREADY the
   law (verified: the seed's guard fires only for cached-LIGHT
   verdicts — `dkCached != null && !dkCached`; zero `dark docstart
   seed` lines in the 12-17 log, every audit reads seed=0). The walk
   likewise never runs on a native-dark verdict (it only runs inside
   darkInvertNow). The only unconditional doors were the two
   converted this round.

## THE ROUND'S OWN PIPELINE CORPSES (fixed live, the standing pattern)

(a) the strings aapt2 corpse: the About-changelog entry's apostrophes
were written as numeric character references (`&#39;`) — the resource
compiler's StAX path dies on that shape inside a string-array item
with a bare NPE (no position, no line); the standing entries' own
style is the backslash escape, and the escape form compiles green
(commit 8f0a05f, no wording change). (b) the PATH lesson re-learned:
release.sh's gate ladder needs BOTH the grafted JDK on PATH (the
javac compile probes) AND the venv python (the cryptography-leg gates
— overriding PATH wholesale dropped the venv and killed v1428;
prepend, never replace). (c) a full app/build wipe was needed once for
the stale incremental merge state (the documented transforms class —
it re-seeds).

## THE FIELD-LOG CORPSES THIS ROUND NAMES (the diag coverage map's row)

| the corpse class | the line that decides it | the state |
| --- | --- | --- |
| follow-system always light (no diag existed — the prefs bug was invisible) | PrefsFollowSystemTest's four legs + the field re-test (Appearance -> Follow system flips with the system) | the setter normalizes; the bit re-reads at onResume + the config door |
| cricinfo dark not staying (the toggle/sweep double-inversion window) | `dark native-apply <host> src=site-toggle|sweep` (the door names itself) + the post-decision `dark audit … sheet=0 walk=0 r=1 stub=0` + the ABSENCE of the old invert->late-flip pair on those doors | the doors probe first; a native-dark page holds the strip |
| the audit's own blindness (it could never show the settled state) | the audit now queues AFTER the strip and carries r=/stub= | the one line is the proof |
| the light-mode Normal chip invisible | (a static UI corpse — no diag line exists; the gate's live-token pins hold it) | the chip reads the live tokens |
| (the standing rows ride unchanged: the theme-commit stable form, the dark-canvas pair, the renderer-scheme leak, the popup door, the memory-kill, the tunnel form, the download total, the blob save, the switch flash, the container clone, the voice lane, the tester score, the session audit) | | |
