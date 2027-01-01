#!/usr/bin/env python3
# beta61_p1_ba_mac_diag.py — the P1 code leg part 2: BrowserActivity
# (the scrollLive latch + the live guard + the fps derive),
# MediaAwareContent (the PTR DOWN stand-down + the MOVE guards + the
# ptrChainArmed/chain=skip word), DiagSummary (fpsFromSamples).
# BoltWeb.kt needs NOTHING: the existing webScrollListener ->
# onContentScrolled is the hook the brief wanted (setOnScrollChangeListener
# rides WebView.onScrollChanged) — simpler than briefing a new Kotlin hook.
import sys

BA = '/home/z/my-project/bolt-browser/app/src/main/java/com/bolt/browser/ui/BrowserActivity.java'
MAC = '/home/z/my-project/bolt-browser/app/src/main/java/com/bolt/browser/ui/MediaAwareContent.java'
DS = '/home/z/my-project/bolt-browser/app/src/main/java/com/bolt/browser/util/DiagSummary.java'

# ---------------- BrowserActivity ----------------
text = open(BA, encoding='utf8').read()
def sub_ba(old, new, what=""):
    global text
    assert text.count(old) == 1, 'BA anchor x%d: %s' % (text.count(old), what)
    text = text.replace(old, new)

# 1. the scrollLive field + the idle clearer (beside the sampler fields)
sub_ba('''    private volatile boolean frameSamplingOn = false;
    private long lastFrameAtMs = 0;
''',
    '''    private volatile boolean frameSamplingOn = false;
    private long lastFrameAtMs = 0;
    /** v1.4.37-beta61 — THE SCROLL-LIVE LATCH: the sampler's fourth arm.
     *  onContentScrolled (every WebView scroll delta — the v1.3.33
     *  scroll-to-hide listener's own door) sets it + arms the sampler;
     *  a ~150 ms idle postDelayed clears it so the callback self-stops
     *  after the fling ends (the beta4 storm-free law: nothing is posted
     *  between gestures; the clear rides the ui Handler). */
    private volatile boolean scrollLive = false;
    private final Runnable scrollLiveIdle = () -> scrollLive = false;
''')

# 2. the live guard gains || scrollLive
sub_ba('''                boolean live = edgeNavTracking || tswipeArmed
                        || (flContent instanceof MediaAwareContent
                                && ((MediaAwareContent) flContent).isPtrTracking());''',
    '''                // v1.4.37-beta61 — || scrollLive: a plain page scroll/fling
                // arms the sampler for the first time (the addendum's
                // measurement gap: the sampler never watched scroll, so
                // every browsing session read fpsMin=n/a)
                boolean live = edgeNavTracking || tswipeArmed || scrollLive
                        || (flContent instanceof MediaAwareContent
                                && ((MediaAwareContent) flContent).isPtrTracking());''')

# 3. the latch at the head of onContentScrolled
sub_ba('''    protected void onContentScrolled(int delta, int scrollY) {
        try {
            // v1.4.33 — THE STALE-BACKDROP MARK: every scroll event marks''',
    '''    protected void onContentScrolled(int delta, int scrollY) {
        try {
            // v1.4.37-beta61 — THE SAMPLER SCROLL ARM (the addendum's root
            // 2a): latch scrollLive + arm the Choreographer sampler + re-post
            // the 150 ms idle clear (the latch outlives the fling by design —
            // the self-stop keeps the storm-free law)
            scrollLive = true;
            frameSamplerArm();
            try {
                ui.removeCallbacks(scrollLiveIdle);
                ui.postDelayed(scrollLiveIdle, 150L);
            } catch (Throwable ignored) {}
            // v1.4.33 — THE STALE-BACKDROP MARK: every scroll event marks''')

# 4. the fps derive in emitSessionSummary
sub_ba('''            if (com.bolt.browser.ui.QrScanActivity.cFpsN == 0) {
                kv.put("fpsMin", "n/a");
                kv.put("fpsAvg", "n/a");
            } else {''',
    '''            if (com.bolt.browser.ui.QrScanActivity.cFpsN == 0) {
                // v1.4.37-beta61 — THE FPS DERIVE (the addendum's root 2b):
                // the scanner never ran -> derive REAL browsing fps from the
                // SAME frameSamples series (scroll/swipe/PTR frames) instead
                // of the n/a placeholder; ftJank (deltas > 32 ms) + ftN ride
                // beside; the empty-series leg keeps the honest n/a shape.
                int[] fs = null;
                try {
                    Integer[] boxed = frameSamples.toArray(new Integer[0]);
                    int[] s = new int[boxed.length];
                    for (int i = 0; i < boxed.length; i++) s[i] = boxed[i];
                    fs = com.bolt.browser.util.DiagSummary.fpsFromSamples(s);
                } catch (Throwable ignored) {}
                if (fs != null) {
                    kv.put("fpsAvg", String.valueOf(fs[0]));
                    kv.put("fpsMin", String.valueOf(fs[1]));
                    kv.put("ftJank", String.valueOf(fs[2]));
                    kv.put("ftN", String.valueOf(fs[3]));
                } else {
                    kv.put("fpsMin", "n/a");
                    kv.put("fpsAvg", "n/a");
                }
            } else {''')

open(BA, 'w', encoding='utf8').write(text)
print('BrowserActivity: 4 edits landed')

# ---------------- DiagSummary ----------------
text = open(DS, encoding='utf8').read()
old = '''    /** the percentile of a sample array (sorted copy; linear scan —
     *  512 samples max, trivial). Returns int[2] = {p50, p95}; null
     *  when there are no samples. */'''
new = '''    /** v1.4.37-beta61 — the browsing-session fps from the SAME frame-time
     *  series the percentiles read (the addendum's root 2b: the summary
     *  printed fpsMin/fpsAvg = n/a for every session that never opened the
     *  QR scanner — a smoothness win we cannot prove is a win we cannot
     *  see). PURE math on the deltas: fpsAvg = round(1000/mean(delta)),
     *  fpsMin = round(1000/max(delta)) (the SLOWEST frame caps the
     *  achievable rate), ftJank = the count of deltas > 32 ms (a missed
     *  vsync at 60 Hz), ftN = the sample count. Returns int[4] =
     *  {fpsAvg, fpsMin, ftJank, ftN}; null when there are no samples. */
    public static int[] fpsFromSamples(int[] samples) {
        try {
            if (samples == null || samples.length == 0) return null;
            long sum = 0;
            int max = 0, jank = 0, n = samples.length;
            for (int s : samples) {
                if (s <= 0) continue;
                sum += s;
                if (s > max) max = s;
                if (s > 32) jank++;
            }
            if (sum <= 0 || max <= 0) return null;
            int fpsAvg = (int) Math.round(1000.0 * n / sum);
            int fpsMin = (int) Math.round(1000.0 / max);
            return new int[]{fpsAvg, fpsMin, jank, n};
        } catch (Throwable t) {
            return null;
        }
    }

    /** the percentile of a sample array (sorted copy; linear scan —
     *  512 samples max, trivial). Returns int[2] = {p50, p95}; null
     *  when there are no samples. */'''
assert text.count(old) == 1, 'DS anchor'
text = text.replace(old, new)
open(DS, 'w', encoding='utf8').write(text)
print('DiagSummary: fpsFromSamples landed')

# ---------------- MediaAwareContent ----------------
text = open(MAC, encoding='utf8').read()
def sub_mac(old, new, what=""):
    global text
    assert text.count(old) == 1, 'MAC anchor x%d: %s' % (text.count(old), what)
    text = text.replace(old, new)

# 1. the ptrChainArmed field beside ptrChainAnswered
sub_mac('''    private volatile boolean ptrChainAnswered = false;''',
    '''    private volatile boolean ptrChainAnswered = false;
    /** v1.4.37-beta61 — the probe's ARMED flag: chainDiagWord says "skip"
     *  when the probe never fired (the beta16 pref gate made the probe
     *  conditional — the word "timeout" lied about a skip ever since; the
     *  field's own diag reads ptrChainArmed). */
    private volatile boolean ptrChainArmed = false;''')

# 2. probeChainAt sets the armed flag
sub_mac('''    private void probeChainAt(float x, float y) {
        ptrChainInner = null;
        ptrChainN = -1;
        ptrChainAnswered = false;''',
    '''    private void probeChainAt(float x, float y) {
        ptrChainInner = null;
        ptrChainN = -1;
        ptrChainAnswered = false;
        ptrChainArmed = true;   // v1.4.37-beta61 — the skip word's truth''')

# 3. chainDiagWord: answer | timeout | skip
sub_mac('''    /** v1.4.37 wip5 (P1) — the probe's diag word (answer|timeout). */
    private String chainDiagWord() {
        return ptrChainAnswered ? "answer" : "timeout";
    }''',
    '''    /** v1.4.37 wip5 (P1) — the probe's diag word (answer|timeout).
     *  v1.4.37-beta61 — +skip: the probe NEVER FIRED (the beta16 pref
     *  gate stood it down at DOWN) — the field log's 26x 'ptr veto=pref
     *  chain=timeout' was a lie about a skip; the word now tells the
     *  truth so the evidence channel stays self-describing. */
    private String chainDiagWord() {
        if (ptrChainAnswered) return "answer";
        return ptrChainArmed ? "timeout" : "skip";
    }''')

# 4. the DOWN reset + THE STAND-DOWN
sub_mac('''                ptrDownAtMs = android.os.SystemClock.uptimeMillis();
                // v1.4.37 wip5 (P1) — the nested authority's per-gesture
                // evidence resets (the child's own dispatch re-arms it)
                nestedEngaged = false;
                nestedConsumedAny = false;
                ptrLastVelY = 0f;
                if (ptrVelocity == null) ptrVelocity = android.view.VelocityTracker.obtain();
                ptrVelocity.clear();
                ptrVelocity.addMovement(ev);''',
    '''                ptrDownAtMs = android.os.SystemClock.uptimeMillis();
                // v1.4.37 wip5 (P1) — the nested authority's per-gesture
                // evidence resets (the child's own dispatch re-arms it)
                nestedEngaged = false;
                nestedConsumedAny = false;
                ptrLastVelY = 0f;
                // v1.4.37-beta61 — the probe's armed flag resets with the
                // gesture (the skip word is per-gesture truth)
                ptrChainArmed = false;
                // v1.4.37-beta61 — THE TOUCH-DOOR STAND-DOWN (the addendum's
                // root 3): when the pref is already a decisive veto (or the
                // home surface owns the gesture), the touch door stands down
                // AT DOWN — the per-MOVE VelocityTracker work + the veto
                // consults below never run (zero per-move PTR work on
                // ptr-off surfaces during the scroll; the pref decides
                // VETO_PREF before any of it could matter). The nested
                // authority keeps its own pref-gated arm — untouched.
                if (!livePullPref() || homeShown) {
                    ptrTouchActive = false;
                }
                if (ptrVelocity == null) ptrVelocity = android.view.VelocityTracker.obtain();
                ptrVelocity.clear();
                ptrVelocity.addMovement(ev);''')

# 5. the MOVE velocity block guards on ptrTouchActive
sub_mac('''            if (act == android.view.MotionEvent.ACTION_MOVE) {
                // v1.4.37 wip5 (P1) — the tracker feeds on EVERY move
                // (the nested authority's velocity gate reads it even
                // when the touch door stands down)
                if (ptrVelocity != null && !ptrTracking) {''',
    '''            if (act == android.view.MotionEvent.ACTION_MOVE) {
                // v1.4.37 wip5 (P1) — the tracker feeds on EVERY move
                // (the nested authority's velocity gate reads it even
                // when the touch door stands down)
                // v1.4.37-beta61 — the stand-down guard: on a ptr-off/home
                // surface the door stood down at DOWN, so the per-move
                // tracker + velocity work never runs (the addendum's root
                // 3 corpse: pure UI-thread work during the scroll); on a
                // ptr-on surface ptrTouchActive is live until a decision
                // retires it — the nested authority's reads stay fed.
                if (ptrTouchActive && ptrVelocity != null && !ptrTracking) {''')

open(MAC, 'w', encoding='utf8').write(text)
print('MediaAwareContent: 5 edits landed')
