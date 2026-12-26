# HANDBACK.md — v1.4.37-beta82 (the shield segmented-pill + the tab-swipe
list-order + the fresh-install defaults round — the brain's review channel)

THE ROUND (the task book of 2026-12-26, GitHub CI LIVE since beta81): THREE
asks, one beta, built+signed+published by the GitHub pipeline (the second
GitHub-built beta; release.sh stays the local fallback). THE LOOP LAW ran
its full course (plan from the live tree + MAINTAINER + HANDBACK -> produce
-> review -> re-review -> the local full-gate differential -> the runner's
own THREE corpse runs, each caught BEFORE anything published -> the green
run 51947265561).

## (1) THE STATE / IDs

- versionCode 229 / "1.4.37-beta82" — THE SECOND GITHUB-BUILT BETA (run
  51947265561 green, 12:24:08Z -> 12:36:35Z, ~12.5 min wall). SOURCE release
  id 498396405 (12:36:30Z) then RELEASES 498396437 (12:36:33Z) — the publish
  order held; prerelease=true on BOTH; APK 2,918,839 B (the 3,000,000 B law;
  +796 B over beta81 — the pill) named Bolt-v1.4.37-beta82.apk (23 chars,
  the 256 law); md5 2c888f8f5f49c62cb5f03d09cd615240 matched on the
  runner's own download-backs AND zai's independent ANONYMOUS download-back;
  versionName "1.4.37-beta82" read back from INSIDE the downloaded APK's
  manifest (the AXML string pool); /latest keeps v1.4.36 on BOTH (SOURCE
  464296160 / RELEASES 464296257 — the stable never moved); main UNMOVED at
  3db4439. THE HONEST LIMIT (named, as beta81 did): the versionCode int
  read-back has no local aapt2 this recycle — it rides the workflow's own
  versionName equality guard (a real tag asserts it before building) + the
  tagged tree's build.gradle pin (229) + the run log's build line.
- THE CHAIN on wip/v1437: 96966e12 (P0 CHANGELOG-FIRST) -> d1c16863 (P1 the
  pill) -> 608c1afd (P2 the swipe walk) -> b1b57f81 (P3 the defaults + the
  test_v1439 drift re-point) -> 0d57c24 (P4 the gates + the sweep + the
  version pins) -> 393b303 (P4b the build corpse: the ViewParent receiver)
  -> 73af327 (P4c the ladder's own catch: the v1.4.11 monitor law) = THE TAG
  v1.4.37-beta82 at 73af327 (the P4c head; code-tree-identical to the
  feature). The bundles: download/bolt-wip-v1437-beta82-{p0,p1,p2,p3,p4,
  p4b,p4c}.bundle (one per problem, the anti-recycle law).
- THE KEYSTONE INVARIANTS verified FIRST by the RUNNER (the workflow's own
  pins, before any build/sign): the keystore file hash PINNED OK + the
  keytool cert PINNED OK (bcd57eb4...8ae4) + the apksigner cert PINNED OK on
  the final APK. The four Actions secrets stay live (never tracked; the
  if:always hygiene step rm's the decoded store).

## (2) THE WORKING EVIDENCE (what was proven this session)

- THE RUNNER LADDER: GATE SLICE [1..175] ALL GREEN — rung #175 IS
  test_v1503 (this round's gate; the count from the run_gates extraction,
  175 live) + the Robolectric XML tally 98/0/0/3 (the exact local baseline)
  + the secret gate CLEAN + the live-version guard (v1.4.36 < beta82).
- THE LOCAL FULL-GATE DIFFERENTIAL (pre-push): every rung run on BOTH the
  pristine beta81 worktree and the feature tree — ZERO DRIFT (47 identical
  failures = the environmental subset the sandbox lacks javac/gradle-cache
  for; the CI runner covers them, proven 175/175 above).
- THE THREE CORPSE RUNS (the pipeline working EXACTLY as designed — a red
  rung publishes nothing, each corpse named with its fix):
  1. run 51943940480 — the BUILD died at ShieldLevelControl.kt:203/212/222
     "Unresolved reference: requestDisallowInterceptTouchEvent" — the touch
     claim rode the WRONG RECEIVER (View does not declare it; ViewParent
     does). FIX (P4b): parent?.requestDisallowInterceptTouchEvent(...) at
     the three sites. THE LESSON: the sandbox has no javac this recycle —
     the compile-shape proofs could NOT have caught it; the CI red did,
     before a single byte shipped.
  2. run 51944921759 — the LADDER died at rung #66 (test_v1411, the beta11
     thread law): the new walk's folder-member inline iterated tm.tabs
     WITHOUT the monitor. FIX (P4c): the inline rides synchronized
     (tm.tabs) — the house pattern at every compliant site.
  3. run 51946218579 — the BUILD died on maven.aliyun.com answering 502 on
     androidx.core:core-ktx resolution (42 identical failures) — a TRANSIENT
     mirror blip, no code corpse. FIX: the tag re-push (a fresh runner +
     the restored gradle cache) — run 4 green.
- THE PROBE: instant_load_probe_beta82 — RED 27 failures on the pristine
  beta81 worktree (the transcript scripts/v1437b82/red_shield_pill_probe.txt
  — the count from the transcript, never prose; the first RED run CRASHED
  at an unguarded split — the probe's own bug, fixed to FAIL CLEANLY before
  any commit) / ALL GREEN here.

## (3) THE FEATURE (anchor-sliced verbatim — extracted from the live files
by scripts/build_handback_beta82.py, never hand-typed)

### 3a. THE SEGMENTED PILL (ShieldLevelControl.kt — the class head, the
touch law, the palette)

```kotlin
class ShieldLevelControl(
    c: Context,
    private val dark: Boolean,
    private val hapticsOn: Boolean,
    initial: Int,
) : View(c) {

    /** the preview callback: every VISUAL detent change fires it (drag
     *  crossings + taps) so the sheet's badge + caption ride LIVE. */
    fun interface PreviewListener {
        fun onPreview(level: Int, fromUser: Boolean)
    }

    /** the commit callback: fires ONLY on release/tap, only when the
     *  level moved off the last committed value — the preset apply NEVER
     *  rides a drag frame. */
    fun interface SelectListener {
        fun onSelect(level: Int)
    }

    private var previewCb: PreviewListener? = null
    private var selectCb: SelectListener? = null

    fun setPreviewListener(l: PreviewListener?) { previewCb = l }
    fun setSelectListener(l: SelectListener?) { selectCb = l }

    private var level: Int = Math.max(0, Math.min(4, initial))
    private var committed: Int = level
    private var pillPos: Float = level.toFloat()
    private var anim: ValueAnimator? = null

    private val slop = ViewConfiguration.get(c).scaledTouchSlop
    private var downX = 0f
    private var downY = 0f
    private var tracking = false

    private val rect = RectF()
    private val fillPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val strokePaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val pillPaint = Paint(Paint.ANTI_ALIAS_FLAG)
    private val textPaint = Paint(Paint.ANTI_ALIAS_FLAG)

    private val trackRadius = Fx.dp(c, 14).toFloat()
    private val pillRadius = Fx.dp(c, 10).toFloat()
    private val strokeW = Math.max(1f, Fx.dp(c, 1).toFloat())
    private val labelPx = TypedValue.applyDimension(
        TypedValue.COMPLEX_UNIT_SP, 11.5f, c.resources.displayMetrics)

    init {
        fillPaint.style = Paint.Style.FILL
        strokePaint.style = Paint.Style.STROKE
        strokePaint.strokeWidth = strokeW
        pillPaint.style = Paint.Style.FILL
        textPaint.style = Paint.Style.FILL
        textPaint.textAlign = Paint.Align.CENTER
        contentDescription = "Block strength " + NAMES[level]
    }


```

```kotlin
    override fun onTouchEvent(e: MotionEvent): Boolean {
        when (e.actionMasked) {
            MotionEvent.ACTION_DOWN -> {
                downX = e.x
                downY = e.y
                tracking = false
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
                    }
                }
                if (tracking) userDetent(detentAt(e.x))
                return true
            }
            MotionEvent.ACTION_UP -> {
                if (tracking) {
                    userDetent(detentAt(e.x))
                    parent?.requestDisallowInterceptTouchEvent(false)
                } else {
                    // a plain TAP: select the tapped segment + commit
                    userDetent(detentAt(e.x))
                }
                commit()
                tracking = false
                return true
            }
            MotionEvent.ACTION_CANCEL -> {
                if (tracking) parent?.requestDisallowInterceptTouchEvent(false)
                tracking = false
                // the sheet scrolled us away: restore the committed detent
                setLevel(committed, true)
                return true
            }
        }
        return super.onTouchEvent(e)
    }


```

```kotlin
    companion object {
        /** Bolt's own five preset names, in detent order 0..4. */
        @JvmField
        val NAMES = arrayOf("Off", "Fast", "Balanced", "Strong", "Ultra")

        /** the sliding pill's fill for a detent (theme-aware). */
        @JvmStatic
        fun pillFill(level: Int, dark: Boolean): Int = when (level) {
            0 -> if (dark) 0xFF323741.toInt() else 0xFFE4E7EC.toInt()
            4 -> if (dark) 0xFFF59E0B.toInt() else 0xFFF59E0B.toInt()
            else -> if (dark) 0xFF34D399.toInt() else 0xFF34D399.toInt()
        
```

### 3b. THE SHEET HEADER (BrowserActivity.shieldPillHeader + the badge
painter — the header row, the chip, the caption, the counter, the wiring)

```java
    protected View shieldPillHeader(long all, String saved) {
        String preset = "balanced";
        try { preset = prefs.filterPreset(); } catch (Throwable ignored) {}
        final boolean masterAtOpen = prefs.adblockEnabled();
        final boolean customPreset = masterAtOpen && "custom".equals(preset);
        final int start = masterAtOpen ? detentOfPreset(preset) : 0;
        final boolean darkUi = com.bolt.browser.util.Prefs.get(this).isDark();

        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        int ph = Fx.dp(this, 8);
        box.setPadding(ph, Fx.dp(this, 4), ph, 0);

        // THE HEADER ROW: "Ad shield" left + the status chip right
        LinearLayout headRow = new LinearLayout(this);
        headRow.setOrientation(LinearLayout.HORIZONTAL);
        headRow.setGravity(Gravity.CENTER_VERTICAL);
        TextView label = new TextView(this);
        label.setText("Ad shield");
        label.setTextSize(15.5f);
        label.setTypeface(com.bolt.browser.util.Ui.medium());
        label.setTextColor(Fx.txt(this));
        LinearLayout.LayoutParams llp = new LinearLayout.LayoutParams(0, -2, 1f);
        headRow.addView(label, llp);
        final TextView badge = new TextView(this);
        badge.setTextSize(12);
        badge.setTypeface(com.bolt.browser.util.Ui.medium());
        badge.setGravity(Gravity.CENTER);
        badge.setPadding(Fx.dp(this, 10), Fx.dp(this, 2), Fx.dp(this, 10), Fx.dp(this, 2));
        badge.setMinHeight(Fx.dp(this, 24));
        headRow.addView(badge, new LinearLayout.LayoutParams(-2, -2));
        box.addView(headRow);

        // THE SEGMENTED PILL (44dp, full width — the 5 stops ARE the
        // preset detents 0..4; the sliding active pill + the theme-aware
        // palette live in ShieldLevelControl)
        final com.bolt.browser.util.ShieldLevelControl pill =
                new com.bolt.browser.util.ShieldLevelControl(
                        this, darkUi, prefs.haptics(), start);
        LinearLayout.LayoutParams plp = new LinearLayout.LayoutParams(-1, Fx.dp(this, 44));
        plp.topMargin = Fx.dp(this, 6);
        box.addView(pill, plp);

        // THE CAPTION (one line under the pill, live per detent)
        final TextView caption = new TextView(this);
        caption.setTextSize(12);
        caption.setTextColor(Fx.dim(this));
        caption.setMaxLines(2);
        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(-1, -2);
        clp.topMargin = Fx.dp(this, 6);
        box.addView(caption, clp);

        // THE COUNTER (the beta81 law kept: the all-time blocked + the
        // saved estimate ride under the control)
        TextView sub = new TextView(this);
        sub.setTextSize(12.5f);
        sub.setTextColor(Fx.dim(this));
        sub.setText(String.format(java.util.Locale.US,
                "%,d blocked all time, %s saved (estimate) \u2014 the change "
                        + "applies when you let go. Per-site rules live in "
                        + "the site menu.",
                all, saved));
        box.addView(sub);

        final boolean[] touched = {false};
        pill.setPreviewListener((d, fromUser) -> {
            if (fromUser) touched[0] = true;
            paintShieldBadge(badge, caption, d, !touched[0] && customPreset, darkUi);
        });
        pill.setSelectListener(d -> {
            // the EXISTING preset callback — COMMIT-ONLY (never a drag
            // frame — the beta81 apply-per-frame corpse this round kills)
            applyShieldDetent(d);
            // the master-state crossing reloads ONCE on release (the old
            // master switch's reload-to-apply law; a pure tier slide
            // re-arms via requestReload — the picker's own behavior)
            if (prefs.adblockEnabled() != masterAtOpen) reloadIfLive();
        });
        // the initial chip + caption paint (before any callback fires)
        paintShieldBadge(badge, caption, start, customPreset, darkUi);
        return box;
    }

    /** v1.4.37-beta82 (P1) — the live STATUS CHIP + CAPTION paint: the
     *  chip's fill/text ride the theme-aware ShieldLevelControl palette
     *  (Off neutral, the strength tiers soft green, Ultra amber; Custom
     *  reads the neutral chip + the accent text — beta81's honest law);
     *  the caption names what the level does. */
    protected void paintShieldBadge(TextView badge, TextView caption, int d,
            boolean customNow, boolean darkUi) {
        final String[] names = com.bolt.browser.util.ShieldLevelControl.NAMES;
        int bg, fg;
        if (customNow) {
            bg = darkUi ? 0xFF262A32 : 0xFFE9EDF2;
            fg = Fx.accentText(this);
        } else {
            bg = com.bolt.browser.util.ShieldLevelControl.badgeFill(d, darkUi);
            fg = com.bolt.browser.util.ShieldLevelControl.badgeText(d, darkUi);
        }
        android.graphics.drawable.GradientDrawable g =
                new android.graphics.drawable.GradientDrawable();
        g.setCornerRadius(Fx.dp(this, 999));
        g.setColor(bg);
        badge.setBackground(g);
        badge.setTextColor(fg);
        badge.setText(customNow ? "Custom" : names[d]);
        String cap;
        if (customNow) cap = "Custom filter set \u00B7 your own mix";
        else if (d == 0) cap = "Protection paused";
        else if (d == 1) cap = "Basic ads only \u00B7 minimal breakage";
        else if (d == 2) cap = "Balanced ad & tracker blocking";
        else if (d == 3) cap = "Full filter lists \u00B7 strong protection";
        else cap = "Maximum blocking \u00B7 may break sites";
        caption.setText(cap);
    }


```

```java
    protected void paintShieldBadge(TextView badge, TextView caption, int d,
            boolean customNow, boolean darkUi) {
        final String[] names = com.bolt.browser.util.ShieldLevelControl.NAMES;
        int bg, fg;
        if (customNow) {
            bg = darkUi ? 0xFF262A32 : 0xFFE9EDF2;
            fg = Fx.accentText(this);
        } else {
            bg = com.bolt.browser.util.ShieldLevelControl.badgeFill(d, darkUi);
            fg = com.bolt.browser.util.ShieldLevelControl.badgeText(d, darkUi);
        }
        android.graphics.drawable.GradientDrawable g =
                new android.graphics.drawable.GradientDrawable();
        g.setCornerRadius(Fx.dp(this, 999));
        g.setColor(bg);
        badge.setBackground(g);
        badge.setTextColor(fg);
        badge.setText(customNow ? "Custom" : names[d]);
        String cap;
        if (customNow) cap = "Custom filter set \u00B7 your own mix";
        else if (d == 0) cap = "Protection paused";
        else if (d == 1) cap = "Basic ads only \u00B7 minimal breakage";
        else if (d == 2) cap = "Balanced ad & tracker blocking";
        else if (d == 3) cap = "Full filter lists \u00B7 strong protection";
        else cap = "Maximum blocking \u00B7 may break sites";
        caption.setText(cap);
    }


```

### 3c. THE FLATTENED SWIPE WALK (BrowserActivity.tabSwipeOrder)

```java
    private List<Tab> tabSwipeOrder() {
        try {
            // the displayed rows, exactly as TabsActivity.rebuildItems
            // builds them (both placements, the one-memory-two-views law)
            List<Object> rows = new ArrayList<>();
            if (prefs.groupsOnTop()) {
                for (org.json.JSONObject g : tm.groupsInFirstMemberOrder()) rows.add(g);
                for (Tab t : tm.sortedForDisplay(prefs.tabsSort())) {
                    if (t.groupId == 0) rows.add(t);
                }
            } else {
                rows.addAll(tm.followRowOrder());
            }
            // THE FLATTENING: a folder row inlines its members contiguously
            // at its displayed position; a loose tile rides as-is
            List<Tab> walk = new ArrayList<>();
            for (Object o : rows) {
                if (o instanceof Tab) { walk.add((Tab) o); continue; }
                long gid = ((org.json.JSONObject) o).optLong("id", 0L);
                if (gid == 0L) continue;   // an empty folder: no members to inline
                // v1.4.37-beta82 (P4c) — the member inline rides the monitor
                // (the v1.4.11 thread law: every tm.tabs iteration holds it;
                // the runner's ladder named this corpse — run 51944921759)
                synchronized (tm.tabs) {
                    for (Tab t : tm.tabs) if (t.groupId == gid) walk.add(t);
                }
            }
            if (walk.size() > 1) return walk;
            // the degenerate fallback (a single visible tile): the sorted
            // walk, then the raw list — never a crash, never a wrap
            List<Tab> order = tm.sortedForDisplay(prefs.tabsSort());
            if (order.size() > 1) return order;
            return tm.tabs;
        } catch (Throwable t) {
            return tm.tabs;
        }
    }


```

### 3d. THE FRESH-INSTALL DEFAULTS (QuickTiles — the twelve + the chain)

```java
    public static final String[] DEFAULT = {
            "theme", "fullscreen", "webdark", "night",
            "adshield", "barpos", "desktop",
            "qr", "ai",
            "bookmarks", "history", "downloads",
    };


```

```java
        // the dated default-upgrade chain (the migration law): the beta11
        // -> beta12 rewrite first (its own comparison key), then the
        // beta12..17 fifteen -> the beta18 eleven, then the beta82
        // twelve-join — a store still holding ANY earlier DEFAULT verbatim
        // is a store the user never re-picked — re-write (an explicitly
        // reordered list never matches any joined default)
        try {
            StringBuilder old11 = new StringBuilder();
            for (String id : DEFAULT_BETA11) {
                if (old11.length() > 0) old11.append(',');
                old11.append(id);
            }
            StringBuilder old17 = new StringBuilder();
            for (String id : DEFAULT_BETA17) {
                if (old17.length() > 0) old17.append(',');
                old17.append(id);
            }
            StringBuilder old81 = new StringBuilder();
            for (String id : DEFAULT_BETA81) {
                if (old81.length() > 0) old81.append(',');
                old81.append(id);
            }
            if (raw.equals(old11.toString()) || raw.equals(old17.toString())
                    || raw.equals(old81.toString())) {
                out.clear();
                for (String id : DEFAULT) { Tile t = byId(id); if (t != null) out.add(t); }
                save(c, Arrays.asList(DEFAULT));
            }

```

## (4) THE PROOF INSTRUMENT (what the next rounds read)

- THE GATE: test_v1503 = rung #175 — pins the pill arrival (the util
  package, the five PRESET stops, the 44dp/14dp/10dp/4dp geometry, the
  theme-aware palette, the Motion-scaled anim, the haptics-gated tick, the
  a11y, the gesture law, the snap), THE COMMIT-ONLY LAW (applyShieldDetent
  fires from the select listener alone — count==1 + position-checked; the
  preview path carries NO apply), the header (the chip 24dp/999dp/10dp/12sp,
  the caption table, the counter law, the reload law inside the select
  listener, the honest Custom chip), the this-site law carried, the
  flattened walk (the reconstruction + the inlining + the untouched
  direction/clamp), the fresh-install twelve (the DEFAULT_BETA81 key + the
  chain + the never-clobber), the preservation list (the beta69-81 laws +
  the CI byte-identity), the version pins + the wiring + the sweep + the
  RED transcript count (27) + the probe GREEN run.
- THE DIAG SURFACE this round adds: NONE by design (a visual/UX round — the
  standing lines all ride unchanged); the pill's own proving line is the
  owner's eye + the gates.
- THE SWEEP: repin_gates_1503 — 147 files re-pointed 228/1.4.37-beta81 ->
  229/1.4.37-beta82, idempotent (the second run repins 0), the About index
  slid one slot; THE ONE dated re-point family: test_v1502's slider pins
  re-pointed onto the ShieldLevelControl pill shapes (the beta81 gate now
  pins the CURRENT feature surface — its F-run probe invocation re-pointed
  to instant_load_probe_beta82; the beta81 probe RETIRES behind it, the
  standing convention — the file stays as history, unused). test_v1439's
  shield-sheet re-point rode P3's own push (the ladder's local run caught
  it in-round).

## (5) THE ACCEPTANCE / THE OWNER STEPS (the exact resume point)

THE OWNER (phone-only): install the beta82 APK OVER the installed beta81
(the release: github.com/arfan1210/bolt-browser-releases/releases/tag/
v1.4.37-beta82 — the same com.bolt.browser + the same pinned cert, so it
updates IN PLACE). THEN THE FIELD READS (the owner's EYE):
1. THE PILL: the shield sheet (quick-settings shield tile -> the sheet) —
   the segmented pill under the "Ad shield" row: tap a segment (it selects
   + commits when you lift), or drag the pill left/right (the colored chip +
   the one-line hint under it update LIVE while dragging; the strength
   applies ONLY when you let go — the beta81 corpse fixed); the color rises
   Off grey -> Fast/Balanced/Strong green -> Ultra amber; a tick per stop;
   the counter line still under it;
2. THE CUSTOM READ: with a custom filter set standing, the chip reads
   "Custom"; moving off it re-derives the named tier;
3. THE SWIPE: on the address bar, swipe left/right — the tab order now
   follows EXACTLY what the tab board shows (folders included — swiping
   into and out of a folder's members); the edges still stop (no wrap);
4. THE FRESH-INSTALL DEFAULTS: needs a CLEAN INSTALL to see (the update
   path keeps the standing layout by design — only a store still holding
   the old default VERBATIM rewrites once): Desktop site joins the default
   board beside the standing eleven.

IF ANY FIELD READ FAILS: report to the brain with the export DevLog — the
gates pin all of this statically, so a field failure names the code path.

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

DISAGREEMENTS with the task book's letter (evidence-backed):
1. "test_v1502 rung#173" — REFUTED against the live tree (the SAME error
   class the beta81 round caught): test_v1502 IS beta81's own gate at rung
   #174; the new gate is test_v1503 at rung #175 (the extraction is the
   law — 175 counted live before the tag).
2. "replacing the SeekBar+5 label TextViews" — the live beta81 sheet
   carries the SeekBar + ONE level TextView (no five labels); the pill
   replaces those two + the title row becomes the "Ad shield" + chip row.
3. The PART 2 premise "NOT creation/recency order" — HALF-REFUTED: the
   live walk was NOT creation/recency — it already rode the v1.3.46
   renderedWalk (the DISPLAYED loose-tile order); the REAL gap was that
   the walk carried only LOOSE tiles (folder members were invisible to
   the swipe except the same-group fallback). The fix = the flattened
   displayed walk (folders inlined contiguous). The claim's intent
   (follow the displayed list) is honored; its diagnosis of the old
   behavior was wrong — recorded here as the brain's numbering/diagnosis
   drift this round.
4. The gemini hexes are dark-only (the brain's own correction) — honored:
   the pill + the chip carry the dark set + LIGHT equivalents; the
   caption rides Fx.dim (the standing theme token — the correction's
   "or Fx tokens" allowance).
5. "instant_load_probe_beta82 RED-on-pristine-beta81" — honored with a
   twist the loop caught: the probe's first RED run CRASHED (an unguarded
   split on the pristine tree — a dishonest RED); the extraction guards
   landed before any commit (a crashing probe is not a failing probe).

THE LOOP'S CATCHES (the paper trail — what the reviews caught before any
publish):
1. THE VIEWPARENT RECEIVER CORPSE (the runner caught it; the loop's own
   compile-risk review had flagged the no-local-javac gap honestly but
   could not catch the specific error) — run 1 died at the Build step.
2. THE MONITOR LAW (the ladder caught it at rung #66 — the v1.4.11 thread
   law: every tm.tabs iteration rides the monitor; my flattening loop
   violated it; the local differential could NOT see it because the
   sandbox's environmental subset masks test_v1411's javac leg —
   NAMELY: the 47 local failures include this gate for environmental
   reasons, so the drift rode through the local differential. The runner
   ladder is the FULL truth. A named lesson for the next sandboxed round:
   when a gate fails locally for environmental reasons, re-read the gate's
   OTHER legs against the diff by hand).
3. THE ALIYUN 502 TRANSIENT (run 3) — not a code corpse; the re-push
   healed it.
4. The MultiEdit sequential-application trap (the beta41 class AGAIN —
   QuickTiles edits landed half-applied; the follow-up single Edits
   completed them; verified by re-read).
5. The probe's three own pin bugs (the D7 direction truth-table error —
   my own authoring mistake, A2's window, B5's window — all caught by the
   GREEN run before any commit) + the crash-guard fix above.
6. The E2BIG-adjacent push timeout (the 154-file P4 push exceeded the
   120s tool window — re-ran with the full timeout; the remote was
   untouched by the killed push, verified by the ref read).

## (7) THE ROADMAP (queued)

- THE BETA82 FIELD READ (the owner's EYE — the four asks above) + the
  follow-ups it names.
- THE STANDING beta80+ QUEUE: the element picker; the BATCH-SELECTION UX
  (the owner's ask); the E2 verdict-gated native design refinements.
- THE DIAGNOSTICS ROUND (version-stamp + the MAINTAINER compression +
  the sweep-docstring chain + the chain-debt doubles + the Robolectric
  counts line — now riding the CI's XML tally).
- THE PIPELINE'S NEXT HARDENING (a candidate for the diagnostics round):
  the aliyun mirror's 502 transient suggests a RETRY or a mavenCentral
  fallback in the build step (the sandbox's health-flip adaptation runs
  on the runner too); not urgent — one re-push healed it.

THE LOOP LAW binds the next prompt.
