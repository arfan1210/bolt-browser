#!/usr/bin/env python3
"""beta80 (THE ARENA VISUAL MERGE) — the BrowserActivity hand-merge.

EXTRACT-ONTO-OURS: our beta79 file keeps every functional line; the arena's
33 visual hunks are applied on top with assert-first anchors (each edit
verifies its anchor occurs exactly the expected number of times BEFORE
replacing). The progress-runner visual rides INSIDE our completed-bar
guard (E15) — the beta75/77/79 bar laws are never replaced. The arena's
fileprovider getPackageName() hunk is deliberately NOT applied (our
authority literal + our manifest stay). Counts below were verified
against the pre-merge file: DEFAULT_BOLD 8, ic_launcher 3, MONOSPACE 6
(== base's counts == the arena's changed set — replace-all is exact).
"""
import sys
from pathlib import Path

F = Path(__file__).resolve().parents[1] / 'app/src/main/java/com/bolt/browser/ui/BrowserActivity.java'
s = F.read_text(encoding='utf-8')

EDITS = []

EDITS.append((
    r'''    protected View vProgress;
''',
    r'''    protected View vProgress;
    // v1.4.37-beta80 (arena merge) — the icon-matched progress runner
    // companions: one for the classic strip, one for the capsule pill.
    protected android.widget.ImageView ivProgressRunner, ivCapsuleRunner;
    private int lastProgressRunnerIcon = -1;
    private int lastProgressRunnerStep = -1;
''',
    1,
))

EDITS.append((
    r'''        vProgress = findViewById(R.id.v_progress);
''',
    r'''        vProgress = findViewById(R.id.v_progress);
        ivProgressRunner = findViewById(R.id.iv_progress_runner);
''',
    1,
))

EDITS.append((
    r'''        vSpark = findViewById(R.id.v_spark);
''',
    r'''        vSpark = findViewById(R.id.v_spark);
        ivCapsuleRunner = findViewById(R.id.iv_capsule_runner);
''',
    1,
))

EDITS.append((
    r'''setTypeface(android.graphics.Typeface.DEFAULT_BOLD)''',
    r'''setTypeface(com.bolt.browser.util.Ui.bold())''',
    8,
))

EDITS.append((
    r'''setImageResource(R.mipmap.ic_launcher)''',
    r'''setImageResource(com.bolt.browser.util.AppIconSwitch.selectedIconResource(this))''',
    3,
))

EDITS.append((
    r'''setTypeface(android.graphics.Typeface.MONOSPACE)''',
    r'''setTypeface(com.bolt.browser.util.Ui.mono())''',
    6,
))

EDITS.append((
    r'''                riv.setImageResource(icons[i][0]);
                int tint = Fx.txt(this);
''',
    r'''                riv.setImageResource(icons[i][0]);
                int tint = Fx.accentText(this);
''',
    1,
))

EDITS.append((
    r'''        int tint = Fx.tint(this);
''',
    r'''        // beta52 — sheet chrome leans on the runtime accent (3-dot + site
        // settings shared this renderer and read flat grey before)
        int tint = Fx.accentText(this);
''',
    1,
))

EDITS.append((
    r'''            com.bolt.browser.util.Ui.iconify(ic, false);
''',
    r'''            // beta52 — accent-soft container + accent glyph (was neutral
            // surface2 + grey tint — the "colour deaf" menu field)
            com.bolt.browser.util.Ui.iconify(ic, true);
''',
    1,
))

EDITS.append((
    r'''                Ui.launchSatellite(BrowserActivity.this, DeepSettingsActivity.class);''',
    r'''                Ui.launchSatellite(BrowserActivity.this, SettingsHomeActivity.class);''',
    1,
))

EDITS.append((
    r'''        if (percent >= 100) {
            vSpark.setVisibility(View.GONE);
            return;
''',
    r'''        if (percent >= 100) {
            vSpark.setVisibility(View.GONE);
            if (ivCapsuleRunner != null) ivCapsuleRunner.setVisibility(View.GONE);
            return;
''',
    1,
))

EDITS.append((
    r'''        vSpark.requestLayout();
''',
    r'''        vSpark.requestLayout();
        updateThemedProgressRunner(ivCapsuleRunner, vSpark, percent);
''',
    1,
))

EDITS.append((
    r'''    /** v1.3.46 — glyph color for a glass bar by its adaptive verdict. Dark''',
    r'''    /**
     * AI Studio's icon-matched progress companion. It follows the moving
     * progress head and uses short bounded theme-specific motion beats.
     */
    protected void updateThemedProgressRunner(android.widget.ImageView runner, View track, int percent) {
        if (runner == null || track == null || percent >= 100) {
            if (runner != null) runner.setVisibility(View.GONE);
            return;
        }
        try {
            int icon = Math.max(0, Math.min(4, prefs.appIcon()));
            runner.setImageResource(com.bolt.browser.util.AppIconSwitch.progressRunnerResource(icon));
            int width = track.getLayoutParams() != null && track.getLayoutParams().width >= 0
                    ? track.getLayoutParams().width : track.getWidth();
            int size = Fx.dp(this, 20);
            runner.setTranslationX(Math.max(0f, width - size / 2f));
            runner.setVisibility(View.VISIBLE);
            int step = percent / 5;
            if (icon == lastProgressRunnerIcon && step == lastProgressRunnerStep) return;
            lastProgressRunnerIcon = icon;
            lastProgressRunnerStep = step;
            runner.animate().cancel();
            runner.setRotation(0f);
            runner.setScaleX(1f);
            runner.setScaleY(1f);
            runner.setTranslationY(0f);
            switch (icon) {
                case 1: // Pika: squash-stretch hop
                    runner.setScaleX(1.08f);
                    runner.setScaleY(0.92f);
                    runner.animate().scaleX(0.96f).scaleY(1.06f).setDuration(110L)
                            .withEndAction(() -> runner.animate().scaleX(1f).scaleY(1f)
                                    .setDuration(110L).start()).start();
                    break;
                case 2: // Wizard: wand-star spin
                    runner.animate().rotationBy(90f).setDuration(180L).start();
                    break;
                case 3: // Frost: snowflake turn
                    runner.animate().rotationBy(60f).setDuration(220L).start();
                    break;
                case 4: // Neon: prism pulse
                    runner.setScaleX(0.88f);
                    runner.setScaleY(0.88f);
                    runner.animate().scaleX(1.12f).scaleY(1.12f).setDuration(150L)
                            .withEndAction(() -> runner.animate().scaleX(1f).scaleY(1f)
                                    .setDuration(110L).start()).start();
                    break;
                default: // Bolt: electric lift
                    runner.setTranslationY(-Fx.dp(this, 2));
                    runner.animate().translationY(0f).setDuration(150L).start();
                    break;
            }
        } catch (Throwable ignored) {
            runner.setVisibility(View.GONE);
        }
    }

    /** v1.3.46 — glyph color for a glass bar by its adaptive verdict. Dark''',
    1,
))

EDITS.append((
    r'''            if (newProgress >= 100) {
''',
    r'''            if (newProgress >= 100) {
                // v1.4.37-beta80 (arena merge) — both runner companions
                // retire at the all-resources instant, whichever skin owns
                // the bar (updateThemedProgressRunner self-hides at 100).
                if (ivProgressRunner != null) ivProgressRunner.setVisibility(View.GONE);
                if (ivCapsuleRunner != null) ivCapsuleRunner.setVisibility(View.GONE);
''',
    1,
))

EDITS.append((
    r'''                    setCapsuleProgress(pct);
                }
                // v1.4.37-beta15 (P8) — THE LOAD-PATH DIET (the responsiveness
''',
    r'''                    setCapsuleProgress(pct);
                    if (ivProgressRunner != null) ivProgressRunner.setVisibility(View.GONE);
                } else {
                    if (ivCapsuleRunner != null) ivCapsuleRunner.setVisibility(View.GONE);
                }
                // v1.4.37-beta15 (P8) — THE LOAD-PATH DIET (the responsiveness
''',
    1,
))

EDITS.append((
    r'''                if (vProgress.getLayoutParams().width != want) {
                    vProgress.getLayoutParams().width = want;
                    vProgress.requestLayout();
                }
                }
            }
        }

        @Override
        public void onReceivedTitle(WebView view, String title) {
''',
    r'''                if (vProgress.getLayoutParams().width != want) {
                    vProgress.getLayoutParams().width = want;
                    vProgress.requestLayout();
                }
                // v1.4.37-beta80 (arena merge) — the classic strip's themed
                // runner follows the progress head (icon-matched). It rides
                // INSIDE the completed-bar guard: a bar that completed for
                // this document never re-lights its companion either (the
                // beta79 guard law preserved through the visual merge).
                if (!com.bolt.browser.util.Volt.isVolt(BrowserActivity.this))
                    updateThemedProgressRunner(ivProgressRunner, vProgress, newProgress);
                }
            }
        }

        @Override
        public void onReceivedTitle(WebView view, String title) {
''',
    1,
))

EDITS.append((
    r'''            root.addView(top, new LinearLayout.LayoutParams(-1, -2));

            // ---- THE BODY: the GRID EDITOR (edit mode — P3) or the paged
''',
    r'''            root.addView(top, new LinearLayout.LayoutParams(-1, -2));

            // ---- v1.4.37-beta45 — THE FULL SETTINGS MENU ON THE 3-BAR SHEET
            // (field: "I want all the options I have in this image … in the
            // 3 bar menu" — the deep-settings category list). All nine
            // categories ride THIS sheet under a Settings label, same
            // destinations as DeepSettings/SettingsHome. Own try/catch.
            if (!qsEditing) {
                try {
                    // ---- v1.4.37-beta51 — ONE identity card (beta50's two rows
                    // merged per field): Bolt · workspace, tabs · sign-in,
                    // chevron → Workspaces. 3-dot strips stay scrollable
                    // but the default view never slices an icon.
                    // (1) SEARCH field
                    LinearLayout shSearch = new LinearLayout(this);
                    shSearch.setOrientation(LinearLayout.HORIZONTAL);
                    shSearch.setGravity(android.view.Gravity.CENTER_VERTICAL);
                    shSearch.setBackgroundResource(R.drawable.bg_settings_search);
                    shSearch.setPadding(Fx.dp(this, 14), 0, Fx.dp(this, 6), 0);
                    LinearLayout.LayoutParams shSlp = new LinearLayout.LayoutParams(
                            -1, Fx.dp(this, 44));
                    shSlp.leftMargin = Fx.dp(this, 16);
                    shSlp.rightMargin = Fx.dp(this, 16);
                    shSlp.topMargin = Fx.dp(this, 4);
                    shSlp.bottomMargin = Fx.dp(this, 14);
                    ImageView shSi = new ImageView(this);
                    shSi.setImageResource(R.drawable.ic_search);
                    shSi.setColorFilter(Fx.dim(this));
                    shSearch.addView(shSi, new LinearLayout.LayoutParams(
                            Fx.dp(this, 22), Fx.dp(this, 22)));
                    TextView shSt = new TextView(this);
                    shSt.setText(getString(R.string.settings_search_hint));
                    shSt.setTextSize(16f);
                    shSt.setTextColor(Fx.dim(this));
                    shSt.setSingleLine(true);
                    LinearLayout.LayoutParams shStlp = new LinearLayout.LayoutParams(
                            0, -2, 1f);
                    shStlp.leftMargin = Fx.dp(this, 10);
                    shSearch.addView(shSt, shStlp);
                    // tap the field → the real settings search (SettingsHome)
                    shSearch.setOnClickListener(v -> {
                        com.bolt.browser.util.Ui.tap(v);
                        closeQuickSettings();
                        Ui.launchSatellite(BrowserActivity.this,
                                SettingsHomeActivity.class);
                    });
                    root.addView(shSearch, shSlp);

                    // (2) BOLT × WORKSPACES — ONE card (beta51 field: "Merge the bolt
                    // and workspace into one in the quick settings"). Logo +
                    // "Bolt · <space>" + "N tabs · <sign-in>" + chevron,
                    // rounded surface, tap → Workspaces (the 1:1 image).
                    LinearLayout shCard = new LinearLayout(this);
                    shCard.setOrientation(LinearLayout.HORIZONTAL);
                    shCard.setGravity(android.view.Gravity.CENTER_VERTICAL);
                    shCard.setBackgroundResource(R.drawable.bg_card);
                    int shPad = Fx.dp(this, 14);
                    shCard.setPadding(shPad, Fx.dp(this, 12), shPad, Fx.dp(this, 12));
                    ImageView shLogo = new ImageView(this);
                    shLogo.setImageResource(com.bolt.browser.util.AppIconSwitch
                            .selectedIconResource(this));
                    shLogo.setBackgroundResource(R.drawable.bg_brand_tile);
                    shLogo.setPadding(Fx.dp(this, 6), Fx.dp(this, 6),
                            Fx.dp(this, 6), Fx.dp(this, 6));
                    shLogo.setScaleType(ImageView.ScaleType.FIT_CENTER);
                    shCard.addView(shLogo, new LinearLayout.LayoutParams(
                            Fx.dp(this, 48), Fx.dp(this, 48)));
                    LinearLayout shCol = new LinearLayout(this);
                    shCol.setOrientation(LinearLayout.VERTICAL);
                    TextView shTitle = new TextView(this);
                    String shAct;
                    int shTabs;
                    try {
                        shAct = com.bolt.browser.util.Workspaces.active(this);
                        shTabs = com.bolt.browser.util.Workspaces.liveTabs(this).size();
                    } catch (Throwable ignored) {
                        shAct = "Personal";
                        shTabs = 0;
                    }
                    // image copy: "Bolt · Personal workspace" for the default
                    // space; other spaces ride their own name after ·
                    String shSpaceLabel = "Personal".equalsIgnoreCase(shAct)
                            ? "Personal workspace" : shAct;
                    shTitle.setText("Bolt · " + shSpaceLabel);
                    shTitle.setTextSize(16f);
                    shTitle.setTypeface(com.bolt.browser.util.Ui.medium());
                    shTitle.setTextColor(Fx.txt(this));
                    shTitle.setMaxLines(1);
                    shTitle.setEllipsize(android.text.TextUtils.TruncateAt.END);
                    shCol.addView(shTitle, new LinearLayout.LayoutParams(-2, -2));
                    TextView shSub = new TextView(this);
                    String shProf = com.bolt.browser.util.Prefs.get(this).profileName();
                    String shSign = shProf.isEmpty() ? "Not signed in" : shProf;
                    shSub.setText(shTabs + " tabs · " + shSign);
                    shSub.setTextSize(13f);
                    shSub.setTextColor(Fx.dim(this));
                    shSub.setMaxLines(1);
                    shSub.setEllipsize(android.text.TextUtils.TruncateAt.END);
                    shCol.addView(shSub, new LinearLayout.LayoutParams(-2, -2));
                    LinearLayout.LayoutParams shColLp = new LinearLayout.LayoutParams(
                            0, -2, 1f);
                    shColLp.leftMargin = Fx.dp(this, 14);
                    shCard.addView(shCol, shColLp);
                    ImageView shCh = new ImageView(this);
                    shCh.setImageResource(R.drawable.ic_chevron);
                    shCh.setColorFilter(Fx.dim(this));
                    shCard.addView(shCh, new LinearLayout.LayoutParams(
                            Fx.dp(this, 18), Fx.dp(this, 18)));
                    shCard.setOnClickListener(v -> {
                        com.bolt.browser.util.Ui.tap(v);
                        closeQuickSettings();
                        launchStamped(new Intent(this, WorkspacesActivity.class));
                    });
                    LinearLayout.LayoutParams shCardLp = new LinearLayout.LayoutParams(
                            -1, -2);
                    shCardLp.leftMargin = Fx.dp(this, 16);
                    shCardLp.rightMargin = Fx.dp(this, 16);
                    shCardLp.bottomMargin = Fx.dp(this, 8);
                    root.addView(shCard, shCardLp);

                    // ---- v1.4.37-beta47 — the Settings label + 9-row menu
                    // under the header is REMOVED (field: red X over that
                    // portion). Header (search/id/workspaces) stays; full
                    // categories live on SettingsHome via the dock tile.

                } catch (Throwable ignored) {}
            }
            // ---- THE BODY: the GRID EDITOR (edit mode — P3) or the paged
''',
    1,
))

EDITS.append((
    r'''            int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)
                    + Fx.dp(this, 12) + Fx.dp(this, 64);
            int cap = Math.max(Math.min(want, (int) (sH * 0.62f)), (int) (sH * 0.48f));
''',
    r'''            int want = Fx.dp(this, 117) + 3 * (qsTileH + qsCellGapV)
                    + Fx.dp(this, 12) + Fx.dp(this, 64);
            // beta47: header only (menu removed) + TALLER rise window —
            // field: "make the surface setting taller to increase more space"
            // while the matrix keeps the pre-beta40 tile law (beta17/18
            // square side + capped gap; never retuned here).
            if (!qsEditing) want += Fx.dp(this, 230);  // search + identity + thin Workspaces
            int cap = Math.max(Math.min(want, (int) (sH * 0.74f)), (int) (sH * 0.56f));
''',
    1,
))

EDITS.append((
    r'''        et.setOnEditorActionListener((v, actionId, ev) -> {
            if (actionId == EditorInfo.IME_ACTION_GO) {
                loadInTab(et.getText().toString());
                omniboxDismiss(lay);
                return true;
            }
            return false;
        });
''',
    r'''        et.setOnEditorActionListener((v, actionId, ev) -> {
            if (actionId == EditorInfo.IME_ACTION_GO) {
                String target = et.getText().toString().trim();
                // AI Studio's typed_search trigger: animate queries, not URLs
                // or internal Bolt destinations.
                boolean looksLikeUrl = target.startsWith("bolt:")
                        || target.matches("(?i)^https?://.*")
                        || (!target.contains(" ")
                        && target.matches("(?i)^[a-z0-9.-]+\\.[a-z]{2,}([/:?#].*)?$"));
                if (!looksLikeUrl) {
                    try {
                        com.bolt.browser.util.LightningFx.play(this,
                                com.bolt.browser.util.LightningFx.Mode.TYPED_SEARCH, incognito);
                    } catch (Throwable ignored) {}
                }
                loadInTab(target);
                omniboxDismiss(lay);
                return true;
            }
            return false;
        });
''',
    1,
))

for i, (old, new, count) in enumerate(EDITS, 1):
    if old == 'SKIP':
        continue
    got = s.count(old)
    assert got == count, f'E{i}: anchor count {got} != {count}: {old[:70]!r}'
    s = s.replace(old, new)

# E18 — the span edit (the whole quickActionStrip method)
for start_m, end_m, repl in [(
    r'''    private View quickActionStrip(List<com.bolt.browser.util.CompactMenuGrid.Action> acts) {''',
    r'''    protected void showMainMenu()''',
    r'''    private View quickActionStrip(List<com.bolt.browser.util.CompactMenuGrid.Action> acts) {
        android.widget.HorizontalScrollView hs = new android.widget.HorizontalScrollView(this);
        hs.setHorizontalScrollBarEnabled(false);
        // beta50 — CENTERED FIELD (same law as MenuCards.cardStrip): the
        // side is re-fit against the REAL rendered gap so a five-tile row
        // lands inside the sheet, leftover centers it, and a measure-pass
        // re-centers against the live width — no mid-icon cut at rest.
        hs.setClipToPadding(false);
        hs.setOverScrollMode(View.OVER_SCROLL_NEVER);
        LinearLayout strip = new LinearLayout(this);
        strip.setOrientation(LinearLayout.HORIZONTAL);
        final int gap = Math.min(com.bolt.browser.util.Ui.gridGap(this), Fx.dp(this, 8));
        final int gapDp = Math.max(4, Math.round(gap / getResources().getDisplayMetrics().density));
        int side = com.bolt.browser.util.Ui.stripSide(this, acts.size(), 18, gapDp);
        final int avail = getResources().getDisplayMetrics().widthPixels - Fx.dp(this, 18) * 2;
        final int minSide = Fx.dp(this, 40);
        if (!acts.isEmpty()) {
            int fit = (avail - (acts.size() - 1) * gap) / acts.size();
            // beta51: ALWAYS take the fit when it clears the floor — a
            // five-tile row must land whole in the default view
            if (fit >= minSide) side = Math.min(side, fit);
            else side = Math.max(minSide, Math.min(side, fit));
        }
        final int sideF = side;
        final int content = acts.isEmpty() ? 0
                : acts.size() * sideF + (acts.size() - 1) * gap;
        int edge = Math.max(0, (avail - content) / 2);
        strip.setPadding(edge, Fx.dp(this, 2), edge, Fx.dp(this, 2));
        for (com.bolt.browser.util.CompactMenuGrid.Action act : acts) {
            LinearLayout pill = com.bolt.browser.util.Ui.zenTile(this,
                    act.iconRes, act.label, null, false, act.description,
                    act.onClick);
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(sideF, sideF);
            lp.setMarginStart(gap / 2);
            lp.setMarginEnd(gap / 2);
            strip.addView(pill, lp);
        }
        // beta51 — DEFAULT VIEW NEVER SLICES AN ICON: re-measure the real
        // scroller width and, when the five tiles overflow, shrink side
        // until the WHOLE row fits (still scrollable only if even the
        // floor cannot hold them — then rest at scroll 0 with whole
        // leading tiles; the cut stays in a gap, never on a glyph).
        hs.post(() -> {
            int w = hs.getWidth() - hs.getPaddingLeft() - hs.getPaddingRight();
            if (w <= 0 || acts.isEmpty()) return;
            int n = acts.size();
            int sideNow = sideF;
            int fitSide = (w - (n - 1) * gap) / n;
            if (fitSide >= minSide && fitSide < sideNow) {
                sideNow = fitSide;
                for (int i = 0; i < strip.getChildCount(); i++) {
                    View child = strip.getChildAt(i);
                    LinearLayout.LayoutParams clp =
                            (LinearLayout.LayoutParams) child.getLayoutParams();
                    clp.width = sideNow;
                    clp.height = sideNow;
                    child.setLayoutParams(clp);
                }
            }
            int contentNow = n * sideNow + (n - 1) * gap;
            if (contentNow <= w) {
                int e = (w - contentNow) / 2;
                strip.setPadding(e, strip.getPaddingTop(), e, strip.getPaddingBottom());
                hs.scrollTo(0, 0);
            } else {
                // even the floor overflows: whole leading tiles at rest
                strip.setPadding(0, strip.getPaddingTop(), 0, strip.getPaddingBottom());
                hs.scrollTo(0, 0);
            }
        });
        hs.addView(strip);
        return hs;
    }

''',
)]:
    i1 = s.find(start_m)
    assert i1 > 0, 'E18: quickActionStrip start not found'
    i2 = s.find(end_m, i1)
    assert i2 > i1, 'E18: showMainMenu end not found after start'
    s = s[:i1] + repl + s[i2:]

# ---- post-merge invariants (the preservation + the arrival, both pinned)
INV = {
    'ivProgressRunner': 7,
    'ivCapsuleRunner': 9,
    'updateThemedProgressRunner': 4,
    'Ui.bold()': 8,
    'Ui.mono()': 6,
    'selectedIconResource': 4,
    'SettingsHomeActivity.class': 2,
    'bg_settings_search': 1,
    'TYPED_SEARCH': 1,
    'uxBarAt != 0L': 5,
    'barVisualHidden()': 3,
    'capsuleFloorPct()': 2,
}
for k, v in INV.items():
    got = s.count(k)
    assert got == v, f'invariant {k!r}: {got} != {v}'
# the functional guard block itself is byte-intact
assert s.count('&& !(bt != null && bt.uxBarAt != 0L)) {') == 1
F.write_text(s, encoding='utf-8')
print(f'beta80_edits: {len(EDITS)} edits applied, invariants GREEN')
