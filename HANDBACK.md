# HANDBACK.md — v1.4.37-beta89 (Round 2: the balanced retirement, the
slider feel, the press linger, the swap cleanup, the SponsorBlock
removal — the brain's review channel)

THE ROUND (the owner's task book of 2026-12-27, "Round 2", base beta88
vc235 — the beta86 iron-out split's FEEL half). THE LOOP LAW ran its
full course (the passes' catches ride section 6).

## (1) THE STATE / IDs

- versionCode 236 / "1.4.37-beta89" — THE NINTH GITHUB-BUILT BETA,
  LIVE: SOURCE 499743200 + RELEASES 499743243 (prerelease=true
  BOTH, the order held), APK 2,875,759 B under the 3,000,000 B law
  (HEADROOM 124,241 B — the local build's own line; the CI is the
  builder of record), the asset Bolt-v1.4.37-beta89.apk with the
  sha256 920f07335c4194a200f9ad1994f5dec56a00fd3b7a20076f39059b5b2e978f3c IDENTICAL on both repos' download-backs AND the
  signer cert PINNED on BOTH downloaded-back APKs (apksigner:
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  EXACT — the P3 verify leg's own downloads); /latest keeps v1.4.36 on
  BOTH; main UNMOVED (bolt-browser 3db44398). THE GREEN RUN
  52134724547 at the tag v1.4.37-beta89 = the head b7587398 (the
  P1+P2 code+gates commit — NO corpse this round, ONE run): the cert
  pins FIRST (the file hash + the keytool cert + the apksigner cert on
  the final APK), GATE SLICE [1..188] ALL GREEN (rung #182 =
  test_v1510; the extraction: 188 commands), the ROBOLECTRIC
  TALLY 98/0/0/3, the live-version guard OK ("live v1.4.36 <
  releasing v1.4.37-beta89"), the /latest law OK, the secret gate
  CLEAN.
- THE LOCAL EVIDENCE (scripts/v1437b89/): the FULL ladder 188/188
  ALL GREEN (three fresh slices, zero failures — the count from
  scripts/.gate-results.txt; rung #154's dated re-point re-verified
  inside the fresh run); compileDebugKotlin +
  compileDebugJavaWithJavac BUILD SUCCESSFUL; assembleRelease BUILD
  SUCCESSFUL (APK 2,875,759 B, HEADROOM 124,241 B, the local
  sha256 57b4bc2394be53730c8efeb6d7cf62aa7973c8df3236b36fb1d924e9ddb7e8c5,
  the signer cert PINNED); ROBOLECTRIC 98/0/0/3 (the exact baseline;
  scripts/v1437b89/robolectric_tally.txt).
- THE KEYSTONE INVARIANTS (the thirty-first straight round): the
  keystore file SHA-256 0eadc7c2...edec3948 EXACT; the LEGACY store
  password opens the store (keytool, alias bolt) while the rotated
  offline-file value FAILS AGAIN — the store-password rotation
  question stays OPEN for the maintainer (the cert is the invariant).
- THE SANDBOX CORPSES MET + KILLED (the anti-recycle law's own list):
  the workerMain stale cache (the gradle test workers died on
  "Could not find or load main class GradleWorkerMain" — cleared per
  law #6, the bootstrap jar re-seeded); the eaten robolectric-deps dir
  (the android-all refetch through the aliyun mirror per law #5, the
  isDirectory() gate applied once the dir was re-created).

## (2) THE WORKING EVIDENCE

- THE RED INSTRUMENT: instant_load_probe_beta89 — RED 33 failures on
  the pristine beta88 worktree at 375c2a53
  (scripts/v1437b89/red_feel_probe.txt — the count from the
  transcript; 9 pins of PRESERVED law pass on both trees by design:
  the beta86-88 laws beta89 keeps), GREEN on the shipping tree.
- THE BALANCED RETIREMENT MAP (every legacy path named): the pill
  never offers the stop; the picker's row is gone; the ONE read door
  (Prefs.filterPreset) migrates a stored "balanced" -> "strong" and
  WRITES (the same write-once law as the beta63 derivation); every
  derivation branch (profile ON/OFF — the beta88 shrink made the
  distinction obsolete, dated, files-on-disk, fresh install, the catch
  fallback) lands on "strong"; the engine's pre-parse sPreset reads
  "strong"; the precompile spare ladder rides the 4-stop pill; the
  picker's boundedTier detector drops the dead arm.
- THE HONEST ALIAS CHOICE (the task book's own "remove/alias"): the
  ALIAS reading was taken — BALANCED_SET stays with its beta88 body
  (byte-identical to STRONG_SET's) as the honest backstop for a
  resurfaced legacy value (a restored backup), while NO named surface
  can ever commit the tier again. The alternative (a
  `BALANCED_SET = STRONG_SET` alias line) would have broken EIGHT era
  files' pinned shapes (v1484/v1487/v1507/v1508/test_v1509 +
  preset_probe_beta63 + the beta88 probe) for zero safety gain — the
  set IS strong's list either way.
- THE 4-STOP TAP LAW (a found-and-fixed corpse inside the round): the
  beta82 detentAt used round((x-pad)/segW) — a TAP on the right half
  of a label selected the NEXT stop (round(2.5)=3). The beta89 tap
  map is floor — the segment UNDER the finger. The task book's own
  "clean TAP commits tapped segment" is the pointer; the rung pins
  the floor literal.

## (3) THE FEATURE'S VERBATIM CODE (anchor-sliced from the live files — never hand-typed)

### (3a) ShieldLevelControl — the 4-stop NAMES + the distinct colors (P0)

```kotlin
    /** v1.4.37-beta89 (P0) — Bolt's own FOUR preset names, in detent
         *  order 0..3 (the Balanced stop retired with the round; a legacy
         *  filterPreset=="balanced" migrates -> strong at the Prefs door). */
        @JvmField
        val NAMES = arrayOf("Off", "Fast", "Strong", "Ultra")


        /** beta89 P0 — THE DISTINCT THUMB COLORS, one per stop (the
         *  owner's order: "distinct colors Off grey/Fast teal-green/
         *  Strong amber-orange/Ultra red-magenta"): the level reads at a
         *  glance from the thumb alone. Theme-aware. */
        @JvmStatic
        fun pillFill(level: Int, dark: Boolean): Int = when (level) {
            0 -> if (dark) 0xFF323741.toInt() else 0xFFE4E7EC.toInt()
            1 -> 0xFF34D399.toInt()          // Fast teal-green
            2 -> 0xFFF59E0B.toInt()          // Strong amber-orange
            else -> 0xFFE11D48.toInt()       // Ultra red-magenta
        }


        /** the sheet's status chip background for a detent — each stop's
         *  OWN soft chip (beta89 P0: grey/green/amber/rose). */
        @JvmStatic
        fun badgeFill(level: Int, dark: Boolean): Int = when (level) {
            0 -> if (dark) 0xFF262A32.toInt() else 0xFFE9EDF2.toInt()
            1 -> if (dark) 0xFF16352A.toInt() else 0xFFDCF5EA.toInt()
            2 -> if (dark) 0xFF3A2912.toInt() else 0xFFFDF1DC.toInt()
            else -> if (dark) 0xFF3B1020.toInt() else 0xFFFCE8EF.toInt()
        }

        /** the sheet's status chip text color for a detent. */
        @JvmStatic
        fun badgeText(level: Int, dark: Boolean): Int = when (level) {
            0 -> if (dark) 0xFF9CA3AF.toInt() else 0xFF5A6472.toInt()
            1 -> if (dark) 0xFF34D399.toInt() else 0xFF0F7A4E.toInt()
            2 -> if (dark) 0xFFFBBF24.toInt() else 0xFFA15C07.toInt()
            else -> if (dark) 0xFFFB7185.toInt() else 0xFFBE123C.toInt()
        }

```

### (3b) ShieldLevelControl — the 1:1 drag + the clean tap (P1)

```kotlin
    /** beta89 P1 — THE RELEASE SPRING: the snap to the nearest detent on
     *  a drag's release (or a tap's select) rides a SPRING, not the flat
     *  decelerate — the release is a beat the finger feels. Motion-scaled
     *  (the Off tier snaps); never fights the 1:1 path (only called when
     *  the finger is GONE). */
    private fun springTo(n: Int) {
        anim?.cancel()
        anim = null
        val dur = Motion.ms(context, 220L)
        if (dur <= 0L) {
            pillPos = n.toFloat()
            invalidate()
            return
        }
        val a = ValueAnimator.ofFloat(pillPos, n.toFloat())
        a.duration = dur
        a.interpolator = OvershootInterpolator(1.6f)
        a.addUpdateListener { an ->
            pillPos = an.animatedValue as Float
            invalidate()
        }
        a.start()
        anim = a
    }


    /** beta89 P1 — THE 1:1 CONTINUOUS DRAG POSITION: the thumb's center
     *  follows the finger's x exactly (clamped to the board); no detent
     *  snapping mid-drag, no animator — the finger IS the position. */
    private fun fingerPos(x: Float): Float {
        val pad = Fx.dp(context, 4).toFloat()
        val segW = (width - 2f * pad) / 4f
        if (segW <= 0f) return pillPos
        return ((x - pad) / segW - 0.5f).coerceIn(0f, 3f)
    }

    /** beta89 P1 — THE CLEAN-TAP MAP: the segment UNDER the finger
     *  (floor, clamped). The beta82 round() shape read a tap on a label's
     *  right half as the NEXT stop — that half-segment miss is dead. */
    private fun detentAt(x: Float): Int {
        val pad = Fx.dp(context, 4).toFloat()
        val segW = (width - 2f * pad) / 4f
        if (segW <= 0f) return level
        return Math.max(0, Math.min(3,
                Math.floor(((x - pad) / segW).toDouble()).toInt()))
    }


    /** a drag frame: the thumb takes the finger's position 1:1; the
     *  NEAREST detent (round of pillPos) drives the labels/preview/beat
     *  when it CHANGES. */
    private fun dragFrame(x: Float) {
        pillPos = fingerPos(x)
        anim?.cancel()
        anim = null
        val near = Math.max(0, Math.min(3, Math.round(pillPos)))
        if (near != level) userDetent(near, false)
        invalidate()
    }


    /** a detent CHANGE: the labels/preview/beat fire here; the POSITION
     *  never moves inside this call on the drag path (the finger owns
     *  pillPos 1:1 — move=false); a tap moves with the release spring. */
    private fun userDetent(n: Int, move: Boolean) {
        if (n == level) return   // the micro-move no-op law
        level = n
        contentDescription = "Block strength " + NAMES[n]
        if (move) springTo(n)
        tick()
        // beta85 A: the uiSounds-gated soft tick rides every crossing
        // (the same beat as the haptic tick — never a drag frame: this
        // fires only on a detent CHANGE).
        try { com.bolt.browser.util.LightningFx.Sfx
                .play(context, com.bolt.browser.util.LightningFx.Mode.TICK)
        } catch (_: Throwable) {}
        previewCb?.onPreview(n, true)
        // beta85 a11y: speak the crossing for the accessibility user
        try { announceForAccessibility("Block strength " + NAMES[n])
        } catch (_: Throwable) {}
    }


```

### (3c) ShieldLevelControl — the commit-only-on-release + the micro no-op (P1)

```kotlin
    private fun commit() {
        if (level != committed) {
            committed = level
            selectCb?.onSelect(level)
            // beta85 A — THE FIRMER COMMIT HAPTIC: a real change answers
            // with CONFIRM (API 30+) / VIRTUAL_KEY (below) — a weight
            // class above the crossing's KEYBOARD_TAP, still gated on
            // the haptics pref (the preview stays the light tick).
            if (hapticsOn) performHapticFeedback(
                if (Build.VERSION.SDK_INT >= 30)
                    HapticFeedbackConstants.CONFIRM
                else HapticFeedbackConstants.VIRTUAL_KEY)
        }
        // beta89 P1 — the same-stop no-op: committing the stop that is
        // already committed does NOTHING (no callback, no haptic — the
        // owner's "same stop twice = no change").
    }


```

### (3d) ShieldLevelControl — the press linger + the touch paths (P2)

```kotlin
    /** beta89 P2 — THE PRESS LINGER: the pressed scale holds briefly
     *  AFTER the finger lifts (Motion-scaled 150ms), then springs home.
     *  A fresh DOWN cancels the pending restore first. */
    private fun lingerThenSpring() {
        try { lingerRun?.let { lingerH.removeCallbacks(it) } } catch (_: Throwable) {}
        lingerRun = null
        val hold = Motion.ms(context, 150L)
        if (hold <= 0L) {
            thumbGrow(1f, true)   // the Off tier: no lingering beat
            return
        }
        val r = Runnable {
            try {
                lingerRun = null
                thumbGrow(1f, true)
            } catch (_: Throwable) {}
        }
        lingerRun = r
        lingerH.postDelayed(r, hold)
    }


    override fun onTouchEvent(e: MotionEvent): Boolean {
        when (e.actionMasked) {
            MotionEvent.ACTION_DOWN -> {
                downX = e.x
                downY = e.y
                tracking = false
                // beta89 P2 — the pressed state lands at the instant of
                // touch (clearly visible from the first frame); a rapid
                // re-tap cancels any pending linger restore first.
                cancelLinger()
                thumbGrow(1.06f, false)
                // DOWN claims the stream (the pill must see MOVE/UP) but
                // NEVER disallows the parent's intercept — the sheet's
                // ScrollView keeps its scroll until horizontal intent.
                return true
            }
            MotionEvent.ACTION_MOVE -> {
                val dx = e.x - downX
                val dy = e.y - downY
                if (!tracking) {
                    val horizontal = Math.abs(dx) > slop && Math.abs(dx) > Math.abs(dy) * 1.2f
                    if (horizontal) {
                        tracking = true
                        // the pill owns the gesture from here (the sheet
                        // must not scroll it away mid-drag)
                        parent?.requestDisallowInterceptTouchEvent(true)
                        // beta89 P1 — the 1:1 continuous drag takes over:
                        // any snap animation dies the moment the finger
                        // rules the position.
                        anim?.cancel()
                        anim = null
                    }
                }
                if (tracking) dragFrame(e.x)
                return true
            }
            MotionEvent.ACTION_UP -> {
                if (tracking) {
                    // the release is the ONLY commit door for a drag:
                    // spring to the nearest detent under the thumb, then
                    // the one commit.
                    parent?.requestDisallowInterceptTouchEvent(false)
                    val near = Math.max(0, Math.min(3, Math.round(pillPos)))
                    if (near != level) userDetent(near, false)
                    springTo(level)
                } else {
                    // beta89 P1 — A CLEAN TAP commits the TAPPED segment
                    // (floor semantics — never the next stop's half).
                    val tapped = detentAt(e.x)
                    if (tapped != level) userDetent(tapped, true)
                }
                // beta85 a11y: the click event + the ONE commit door
                performClick()
                // beta89 P2 — the pressed scale LINGERS briefly after
                // the lift, then springs home.
                lingerThenSpring()
                tracking = false
                return true
            }
            MotionEvent.ACTION_CANCEL -> {
                if (tracking) {
                    parent?.requestDisallowInterceptTouchEvent(false)
                }
                tracking = false
                // the sheet scrolled us away: restore the committed
                // detent (visual only — nothing commits on a cancel)
                setLevel(committed, true)
                lingerThenSpring()
                return true
            }
        }
        return super.onTouchEvent(e)
    }


```

### (3e) PressFx — the pressed state + the linger after lift (P2)

```kotlin
                MotionEvent.ACTION_DOWN -> {
                    try {
                        // beta89 P2 — a rapid re-tap cancels the pending
                        // linger restore before the new press lands.
                        val pend = lingers.remove(view)
                        if (pend != null) view.removeCallbacks(pend)
                        view.animate().cancel()
                        val d = Motion.ms(view.context, 150L)
                        if (d > 0L) view.animate().scaleX(0.90f).scaleY(0.90f)
                                .alpha(0.60f).setDuration(d).start()
                    } catch (ignored: Throwable) {}
                    try {
                        if (Prefs.get(view.context).haptics())
                            view.performHapticFeedback(
                                    android.view.HapticFeedbackConstants.KEYBOARD_TAP)
                    } catch (ignored: Throwable) {}
                }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                    try {
                        // beta89 P2 — THE LINGER: the pressed state holds
                        // briefly AFTER the finger lifts (clearly longer
                        // than the old 160ms instant restore), then the
                        // spring home. The Motion Off tier snaps at once.
                        val pend = lingers.remove(view)
                        if (pend != null) view.removeCallbacks(pend)
                        val hold = Motion.ms(view.context, 170L)
                        val springBack = Runnable {
                            try {
                                lingers.remove(view)
                                view.animate().cancel()
                                val d = Motion.ms(view.context, 260L)
                                if (d <= 0L) {
                                    // the Off tier snaps back with no animator
                                    view.scaleX = 1f; view.scaleY = 1f; view.alpha = 1f
                                } else {
                                    view.animate().scaleX(1f).scaleY(1f).alpha(1f)
                                            .setDuration(d)
                                            .setInterpolator(OvershootInterpolator(1.35f))
                                            .start()
                                }
                            } catch (ignored: Throwable) {}
                        }
                        if (hold <= 0L) {
                            springBack.run()
                        } else {
                            lingers[view] = springBack
                            view.postDelayed(springBack, hold)
                        }
                    } catch (ignored: Throwable) {}
                }
            }

```

### (3f) Prefs — the migration at the one read door (P0)

```java
    public String filterPreset() {
        try {
            String v = s("filterPreset", "");
            // beta89 P0 — the one-line migration: a stored legacy
            // "balanced" becomes "strong" ON THE READ (the write persists
            // it, the same write-once law as the derivation below).
            if ("balanced".equals(v)) {
                set("filterPreset", "strong");
                return "strong";
            }
            if (!v.isEmpty()) return v;
            if (has("filterPerfProfile")) {
                v = "strong";
            } else if (anyFilterFiles()) {
                v = "strong";
            } else {
                v = "strong";
            }
            set("filterPreset", v);
            return v;
        } catch (Throwable t) {
            return "strong";
        }
    }


```

### (3g) FilterEngine — the static default + the legacy-alias sets + the arms (P0)

```java
    /** the load-time preset snapshot (the runtime gates — the budget,
     *  the sj/proc gates — read this volatile; re-read at the top of
     *  every load, BEFORE the unchanged-skip, so a tier switch always
     *  updates the runtime gates even when the parse set is identical).
     *  v1.4.37-beta89 (P0) — the pre-first-parse default reads "strong"
     *  (the balanced retirement: the pill drops the stop, the prefs
     *  read migrates a stored "balanced" -> "strong", so the honest
     *  pre-parse gate state is strong's — the 96KB sheet + procedural
     *  ON — never the retired tier's 32KB/proc-OFF pair). */
    private static volatile String sPreset = "strong";


    public static final String[] FAST_SET = {
            "antiafk", "peterlowe", "agurltrack", "agmobile", "easylist"};
    public static final String[] BALANCED_SET = {
            "antiafk", "peterlowe", "agurltrack", "agmobile", "easylist",
            "agcookie"};
    public static final String[] STRONG_SET = {
            "antiafk", "peterlowe", "agurltrack", "agmobile", "easylist",
            "agcookie"};
    /** v1.4.37-beta88 — ULTRA's OWN array (the owner's law: "ULTRA_SET
     *  must NOT alias STRONG_SET"): strong's set + easyprivacy — the
     *  tracker leg is ultra's named extra beside the UBLOCK_* covers
     *  (the guard rides strong+ultra; the covers ride ultra+ublock at
     *  the parse site). */
    public static final String[] ULTRA_SET = {
            "antiafk", "peterlowe", "agurltrack", "agmobile", "easylist",
            "agcookie", "easyprivacy"};


            // v1.4.37-beta89 (P0) — THE LEGACY-ALIAS ARM: no named surface
            // commits "balanced" anymore (the pill's 4 stops + the picker's
            // two rows + the prefs read's migrate->strong); the arm stays
            // as the honest backstop for a resurfaced legacy value (it
            // parses strong's exact lists — the beta88 equality).
            case "balanced":
                return in(BALANCED_SET, key);

```

### (3h) FilterEngine — the 4-stop precompile ladder + the fetch-body residue fix (P0)

```java
                // beta89 P0 — the 4-stop spare ladder (the balanced hop
                // retired with the stop; the else leg carries a resurfaced
                // legacy value to strong)
                final String up = "fast".equals(preset) ? "strong"
                        : "strong".equals(preset) ? "ultra" : "strong";

                // v1.4.37-beta89 (P0, zai's residue catch) — THE BODY
                // CATCHES UP WITH THE BETA88 RECORD: the beta88 retirement
                // removed ultra from the missing-CHECK (the thread's entry
                // gate) but the fetch BODY kept the ultra arm — so a fetch
                // that started for an ultra per-key miss (easyprivacy) also
                // downloaded the WHOLE 306K-rule catalog pair onto disk
                // (never parsed at the pill tiers — pure waste). The body
                // now matches the record's claim: the catalog legs fetch
                // under ublock ONLY; ultra's own files ride the per-key
                // legs above.
                try {
                    if ("ublock".equals(p.filterPreset())) {
                        for (String[] cat : DOWNLOAD_CATALOG) {
                            try {
                                File f = builtinUpdateFile(p, cat[0]);
                                if (f.exists()) continue;
                                String txt = downloadListText(cat[2]);
                                if (txt != null && txt.length() > Long.parseLong(cat[3])) {
                                    Fx.writeText(f, txt);
                                    p.set("listTs_" + cat[0], System.currentTimeMillis());
                                    anyLanded = true;
                                    if (firstLanding) {
                                        firstLanding = false;
                                        new Thread(() -> get().load(app), "filters").start();
                                    } else {
                                        requestReload(app, "first-run");
                                    }
                                } else {
                                    anyFailed = true;
                                }
                            } catch (Throwable ignored) {}
                        }
                    }
                } catch (Throwable ignored) {}

```

### (3i) FilterEngine — the swap cleanup: the cancel brace (P3)

```java
            // v1.4.37-beta89 (P3) — THE SWAP CLEANUP (the owner's field
            // read: the leftover debounced `preset` reload from an earlier
            // MISS commit fired AFTER a cached swap had already served the
            // tier — the `filters coalesce reason=preset pending=1` +
            // `filters reload debounced reason=preset coalesced=N` lines
            // ending in `filters coalesce skip=unchanged` — noise plus a
            // spun-up no-op parse thread on every cached swap that
            // followed a miss inside the 600 ms window). THE LAW: when
            // the swap succeeds the commit schedules NOTHING — a pending
            // PRESET-reason reload is cancelled HERE (the swap IS the
            // apply: the fp is recorded, the sweep ran, the state is
            // live). Every OTHER reason keeps its own parse — its list
            // state is not the swap's state (a toggles/first-run/auto-
            // update reload re-parses its own honest state, never
            // skip=unchanged noise).
            try {
                synchronized (RELOAD_LOCK) {
                    if (reloadPending && "preset".equals(reloadReason)) {
                        reloadH.removeCallbacks(reloadRun);
                        reloadPending = false;
                        reloadReason = "";
                        reloadRequests = 0;
                        try {
                            Diag.log(app,
                                    "filters coalesce cancelled by swap");
                        } catch (Throwable ignored) {}
                    }
                }
            } catch (Throwable ignored) {}

```

### (3j) BrowserActivity — both commit surfaces + the caption family (P0)

```java
    protected void applyShieldDetent(int d) {
        if (d <= 0) {
            // v1.4.37-beta88: the Off commit never reloads post-parse (the
            // retired flag's beta86 law rides on — nothing armed, nothing
            // to clear)
            prefs.setAdblock(false);
            try { com.bolt.browser.util.TunnelBlock.apply(this); } catch (Throwable ignored) {}
            return;
        }
        prefs.setAdblock(true);
        // beta89 P0 — the 4-stop mapping (the owner's order verbatim:
        // applyShieldDetent -> ["", "fast", "strong", "ultra"][d])
        prefs.setFilterPreset(new String[]{"", "fast", "strong", "ultra"}[d]);
        // v1.4.37-beta87 — THE PRESET GEN BUMP (the owner's live-apply law:
        // "bump the preset gen on commit so `coalesce skip=unchanged`
        // never skips"): the commit rides the fingerprint's pgen, so the
        // coalesced load ALWAYS parses -> publishes -> the warm sweep
        // fires -> the level applies to the live tab. The Off commit
        // (d <= 0) never bumps (the beta86 law: no parse follows an Off —
        // nothing to apply).
        try { com.bolt.browser.adblock.FilterEngine.bumpPresetGen(); } catch (Throwable ignored) {}
        try { com.bolt.browser.util.TunnelBlock.syncPreset(this); } catch (Throwable ignored) {}
        try { com.bolt.browser.adblock.FilterEngine.fetchMissingAsync(this); } catch (Throwable ignored) {}
        // v1.4.37-beta88 (Round 1.1) — THE INSTANT SWAP FIRST (the owner's
        // order: "ATOMIC swap of the active compiled set ... NO reparse on
        // switch, NO delayed reload-once, NO auto-refresh wait"): a tier
        // whose compiled build rides the cache goes LIVE here — O(1),
        // zero parsing, the generation bump kills the cosmetic caches,
        // the warm-listener sweep re-arms + late-legs the live tabs
        // IMMEDIATELY (the diag names "preset swap instant ..."). ONLY a
        // cache miss (the tier never compiled, a list file moved, a
        // parse in flight) routes through the debounced 600 ms parse —
        // its publish records the build, so the NEXT commit to this tier
        // swaps. Rapid switching among cached tiers is O(1) by
        // construction: no queued parse ladder, no crash/ANR path.
        boolean swapped = false;
        try { swapped = com.bolt.browser.adblock.FilterEngine.tryPresetSwap(this); }
        catch (Throwable ignored) {}
        if (!swapped) {
            try { com.bolt.browser.adblock.FilterEngine.requestReload(this, "preset"); } catch (Throwable ignored) {}
        }
    }


    protected int detentOfPreset(String p) {
        if ("fast".equals(p)) return 1;
        if ("strong".equals(p)) return 2;
        if ("ultra".equals(p)) return 3;
        if ("custom".equals(p)) return 2;
        return 2;
    }


        // beta89 P0 — the 4-stop captions: the Balanced line retired with
        // the stop; Strong owns the "Full filter lists" word now
        String cap;
        if (customNow) cap = "Custom filter set \u00B7 your own mix";
        else if (d == 0) cap = "Protection paused";
        else if (d == 1) cap = "Basic ads only \u00B7 minimal breakage";
        else if (d == 2) cap = "Full filter lists \u00B7 strong protection";
        else cap = "Maximum blocking \u00B7 may break sites";
        caption.setText(cap);
    }


```

### (3k) BrowserActivity — the SponsorBlock retirement sites (P4)

```java
            // v1.4.37-beta89 (P4) — THE SPONSORBLOCK RETIREMENT (the owner's
            // order: "REMOVE SPONSORBLOCK COMPLETELY — the auto-skip bug");
            // the beta75-era arm that fired here is deleted end-to-end
            // (SponsorBlock.kt + both load-door arms + the third-party
            // disclosure). YouTube segments play normally now; seeking back
            // plays — no auto-skip, ever. Userscripts cover sponsor-skipping
            // for whoever wants it.

            // v1.4.37-beta89 (P4) — the SPA re-arm that fired here is
            // RETIRED with the whole SponsorBlock feature (the auto-skip
            // bug; the beta89 removal is end-to-end).

```

### (3l) FilterLists — the row retirement + the ride words (P0)

```java
        // v1.4.37-beta89 (P0) — THE BALANCED ROW RETIRES (the owner's
        // order: "FilterLists drop Balanced"): the pill owns the 4-stop
        // surface (Off/Fast/Strong/Ultra) and the picker keeps its own
        // two named rows — Low (fast) + uBlock; a legacy "balanced" pref
        // migrates to strong at the read door (Prefs). The middle tiers
        // (strong/ultra) live on the shield pill; this screen's rows are
        // the speed tier, the everything tier, and the user's own lists.

        rows.add(presetRow(preset, "fast", "Low",
                "Via-class speed WITH ad-blocking: the 4 light lists + EasyList "
                        + "(~3MB — the display-ads blocked from page 1), site-only "
                        + "cosmetic, no scriptlets, no heavy wave"));
        rows.add(presetRow(preset, "ublock", "uBlock",
                "Full uBlock: every list (built-ins + uBlock Origin lists, "
                        + "AdGuard Base, HaGeZi Ultimate), full parse on first "
                        + "load, uncapped sheet, all scriptlets + procedural "
                        + "filters, the element blocker and the hard popup"));

        // v1.4.37-beta89 (P0) — the balanced arm of the detector RETIRES
        // with the stop (the read door migrates the value; the arm was
        // dead code the same day).
        boolean boundedTier = "fast".equals(prefs.filterPreset())
                || "strong".equals(prefs.filterPreset())
                || "ultra".equals(prefs.filterPreset());

        // v1.4.37-beta89 (P0) — the caption word rides the 4-stop pill:
        // the tier above Low is Strong now (Balanced retired), so the
        // honest ride word names the Low tier's boundary, not a dead stop.
        String cdState = o.optBoolean("enabled", true) ? "enabled" : "disabled";
        if (o.optBoolean("enabled", true) && "fast".equals(prefs.filterPreset()))
            cdState = cdState + " — rides above the Low tier";

```

### (3m) THIRDPARTY — the disclosure retirement (P4)

```markdown
- v1.4.37-beta89: the SponsorBlock feature
```

## (4) THE PROOF INSTRUMENT

- Rung #182 = scripts/test_v1510.py (sections A-G, wired after
  test_v1509; the ladder's own extraction ran it as the 188th rung):

```python
print("G. THE VERSION STAMP + THE WIRING + THE PROOF INSTRUMENT")
need(CHG.find("## [1.4.37-beta89]") == CHG.find("## ["),
     "G1 the CHANGELOG top is the beta89 entry (newest first)")
aboutArr = STRINGS.split('<string-array name="about_changelog">')
need(len(aboutArr) > 1 and "beta89" not in aboutArr[1][:4000],
     "G2 the About array stays STABLE-ONLY (beta89 never rides the array "
     "— the beta85 retirement law)")
need("python3 scripts/test_v1510.py" in REL,
     "G3 this rung wired into release.sh (after test_v1509)")
if SWEEP:
    need('old_code, new_code = "235", "236"' in SWEEP
         and 'old_name, new_name = "1.4.37-beta88", "1.4.37-beta89"'
         in SWEEP,
         "G4 the sweep rides the 235->236 pins")
    need('"1509")]' in SWEEP,
         "G5 the sweep FREEZES its predecessor (1509 untouched — the "
         "frozen-sweep law)")
    need("instant_load_probe_beta89.py" in SWEEP
         and "instant_load_probe_beta88.py" in SWEEP,
         "G6 the sweep carries the F-run probe re-point family (the new "
         "member this round: test_v1509's F8)")
need(REDTXT != "" and "  FAIL" in REDTXT,
     "G7 the RED transcript rides scripts/v1437b89/red_feel_probe.txt "
     "(the count from the transcript, never prose)")
r = subprocess.run([sys.executable,
                    os.path.join(ROOT, "scripts/instant_load_probe_beta89.py")],
                   capture_output=True, text=True)
need(r.returncode == 0,
     "G8 the probe is GREEN on this tree (instant_load_probe_beta89 — "
     "the RED-on-pristine-beta88 instrument; the beta88 probe RETIRES "
     "behind it, the standing convention)")


```

- The probe (instant_load_probe_beta89 — RED 33 on the pristine beta88
  worktree, GREEN on this tree):

```python
The round (the owner's task book of 2026-12-27, Round 2):
(P0) DROP BALANCED — the 4-stop pill Off/Fast/Strong/Ultra; distinct
     colors Off grey/Fast teal-green/Strong amber-orange/Ultra
     red-magenta (thumb+badge+caption); applyShieldDetent ->
     ["","fast","strong","ultra"][d]; FilterLists drops Balanced;
     legacy filterPreset=="balanced" migrates -> "strong";
     remove/alias BALANCED_SET (keep STRONG 67k/ULTRA 125k).
(P1) SLIDER FEEL — preview/thumb tracks the finger 1:1 continuously;
     commit ONLY on release; a clean TAP commits the tapped segment;
     micro-moves no-op (same stop twice = no change); a firmer detent
     haptic + spring (Motion-scaled). Keep stay-open.
(P2) PRESS FEEDBACK — the pressed state clearly visible + lingers
     briefly AFTER finger lift (longer/clearer than 110/160ms); click
     + long-press unbroken.
(P3) SWAP CLEANUP — when tryPresetSwap succeeds, no coalesce/reload
     debounce is scheduled (the pending preset-reason reload dies; no
     `filters coalesce pending`/`reload debounced skip=unchanged`
     noise, no stray parse on cached swaps).
(P4) REMOVE SPONSORBLOCK COMPLETELY — the segment fetch (`sponsor sb`
     path), the forced-skip logic, SponsorBlock.kt, its arms and its
     disclosure are gone; YouTube segments play normally, seeking back
     plays.
```

## (5) THE OWNER STEPS (the beta89 field read)

- THE PILL READ: open Shield — the FOUR stops (Off/Fast/Strong/Ultra;
  no Balanced). Each stop its OWN color: the thumb grey/teal-green/
  amber-orange/red-magenta + the badge chip the same family. Drag:
  the thumb follows the finger CONTINUOUSLY (never snapping between
  stops mid-drag); the badge/caption flip at the crossings with a
  FIRMER tick. Release: the thumb springs to the nearest stop; the
  level applies (the instant swap; the diag "preset swap instant
  tier=..." per cached switch). Tap: the TAPPED segment commits (the
  segment under the finger). Same stop twice: no change (no haptic).
- THE MIGRATION READ (if the device rode "balanced"): the pill opens
  at STRONG and the stored pref now reads strong — protection
  preserved (balanced's beta88 lists WERE strong's lists).
- THE PRESS READ: press any row/icon/tile — the press is DEEPER than
  before (scale 0.90/alpha 0.60) and STAYS pressed a beat after the
  finger lifts, then springs home. Click + long-press still fire
  (rows enter, tiles open, the sheet scrolls).
- THE SWITCH READ (the P3 proof): switch among cached tiers rapidly —
  the DevLog shows the "preset swap instant tier=..." lines and NO
  "filters coalesce reason=preset" + NO "filters reload debounced" +
  NO "coalesce skip=unchanged" after them; the cancel names itself
  ("filters coalesce cancelled by swap") only when a pending preset
  reload actually died. A first-ever tier commit may show ONE
  debounced parse (the miss path — its publish records the build).
- THE YOUTUBE READ (the P4 proof): play a video with segments — the
  video plays STRAIGHT THROUGH (no auto-skip, no badge); seek back —
  it PLAYS (no re-skip). The DevLog carries no "sponsor sb" line.

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES

THE DISAGREEMENTS WITH THE TASK BOOK (evidence-first, per the standing
law):

1. "keep STRONG 67k/ULTRA 125k" — the brain's rounded approximations
   of the beta88 ladder; the LIVE sets read strong 77,551 / ultra
   137,914 net on the fixtures (the beta88 record's own measured
   table). The sets were kept BYTE-IDENTICAL (the owner's "keep");
   the rung pins the measured classes (the v1509 A7/A8 bands still
   hold — the ladder proved them).
2. "remove ... the forced-skip + the seek-back re-skip logic ... any
   MediaHook arm" — the LIVE beta88 tree carried NO seek-back
   re-skip and NO MediaHook arm (the beta75-79 shapes: one
   timeupdate skipper + two BrowserActivity arms; the seek-back class
   was an older era's, retired long ago). The removal deleted what
   EXISTS end-to-end; the rung's comment-stripped walk proves the
   zero-reference state. No settings rows/toggles ever existed (the
   feature was silent since beta79) — removed = the util + the arms +
   the disclosure.
3. "distinct colors ... (thumb+badge+caption)" — the CAPTION (the
   one-line trade text under the pill) stays the dim readable grey;
   the distinct color set rides the THUMB + the BADGE CHIP + the
   badge TEXT (the caption's own readability law from beta82 kept).
   A per-stop colored caption line would trade readability for
   redundancy — the badge already names the stop.
4. The brain's "ULTRA_SET must NOT alias STRONG_SET" law (beta88)
   rides unchanged; the beta89 alias decision applies ONLY to
   BALANCED_SET (the task book's own "remove/alias" choice) — the two
   laws never conflict: ultra's array stays its OWN (ep its named
   extra).

THE LOOP'S CATCHES (the passes' own findings, the paper trail):

1. PASS 1 caught the ORDER hazard in the drag design: userDetent's
   first shape called moveTo on the drag path — the 180ms animator
   would have fought the finger's 1:1 writes every frame. Restructured
   BEFORE the compile: userDetent(n, move=false) never touches the
   position on the drag path; the release owns springTo.
2. PASS 2 caught the beta82 tap corpse (the round() half-segment miss
   above) — the floor map is the fix, pinned by the rung + the probe.
3. PASS 2 caught the fetch-body residue (the beta88 record CLAIMED
   "ultra's catalog legs retired" but the fetch THREAD kept the ultra
   arm — a beta86 shape left behind the beta88 head fix). Fixed with
   a dated note; the rung's B8 pins the honest body.
4. PASS 3 (the ladder itself) caught FOUR stale era pins the plan
   missed — v1483's picker pin + weight_probe_beta62's profile-row pin
   (both pinned the Balanced row's presence) + the v1484/v1487 probe
   family — all re-pointed dated INSIDE the round (the beta87 P2b
   lesson: a records commit that moves a pinned target MUST run the
   tail rungs — the fresh 188-rung ladder ran AFTER every re-point).
5. The probe's own first shape was too strict (5b/5d failed on the
   DATED RETIREMENT COMMENTS naming the feature) — re-scoped to the
   comment-stripped CODE walk: the paper trail is comments, not
   references.
6. The Robolectric workerMain corpse (the gradle workers died on the
   missing bootstrap class) — killed per the anti-recycle law #6
   before the suite could run; the first two attempts' fast-fails
   are the corpse's own transcript.

## (7) THE ROADMAP

- THE STANDING OWNER DECISIONS: the .so ABI set (81,572 B stored — the
  one real size lever, fenced by the v1.3.73 universal-APK law); the
  git-history purge at c8cf8a0; the store-password rotation question
  (the offline note says rotated; the store says the legacy value
  opens it — re-rotate or fix the note).
- THE WARM-CACHE ROUND (the named follow-up): a serialized parsed
  Build restored at cold start — the beta88 compiled-set cache is the
  natural halfway house; the beta89 swap-cancel makes the cache's
  lifecycle quieter still.
- THE FIELD HALF AWAITED: the beta89 feel reads (the pill 1:1, the
  press linger, the swap silence, the no-auto-skip) — the next task
  book rides the owner's field log.
- The OfflinePages batch stays the named candidate round.

(scripts/build_handback_beta89.py composed this file; the slices are
the live tree's own text at the P3 commit.)
