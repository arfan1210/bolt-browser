#!/usr/bin/env python3
"""instant_load_probe_beta75.py — v1.4.37-beta75 THE EDGE-NAV TAP FIX +
THE REDIRECT-BAR CONSOLIDATION + THE PRECONNECT PROBE round's
RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta74 tree (the tag
v1.4.37-beta74 = 3b3e5d6b: the edgeNav overlay CONSUMES in-band downs
('return tracking;' — the WebView never sees the DOWN, pon=0), no
redirect-hop consolidation, no SERP preconnect, the version pins
221/beta74) / GREEN on this tree.

The sims ride the owner's own beta74 field log (the 09:59-10:19 read:
'touch drop host=qwen.ai kb=0 load=done renderer=idle clickable=1
fling=0 pon=0 downToClick=-1' x3 + 'edgeNav down=1 side=left x=33
band=37' — the input NEVER dispatched to the page; the double-load:
'10:00:32 src=link start=196, then 10:00:37 src=link start=661' — the
auth chain; the tail: cricinfo top=hscicdn.com x15 / qwen
top=alicdn.com x32 — the page's OWN CDN resources, not ads)."""
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    with open(os.path.join(ROOT, p), encoding="utf8", errors="replace") as fh:
        return fh.read()


BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
PR = rd("app/src/main/java/com/bolt/browser/util/Prefs.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
REL = rd("scripts/release.sh")
CH = rd("CHANGELOG.md")
STRS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")
GRADLE = rd("app/build.gradle")


def node_check(name, js):
    """the standing syntax law (beta48): every new JS payload that rides
    evaluateJavascript is node-checked before it ships."""
    p = os.path.join(tempfile.gettempdir(), name + ".js")
    open(p, "w", encoding="utf8").write(js)
    r = subprocess.run(["node", "--check", p], capture_output=True, text=True)
    return r.returncode == 0


def node_run(name, js):
    p = os.path.join(tempfile.gettempdir(), name + ".js")
    open(p, "w", encoding="utf8").write(js)
    r = subprocess.run(["node", p], capture_output=True, text=True)
    return r.stdout + r.stderr


def extract_serp_js():
    r"""extract the REAL assembled serpJs literal from BrowserActivity
    (the check_dark_js extractor law: string-concat joins, comment-lines
    stripped; the block runs from the assignment to the evaluateJavascript
    call — a bare non-greedy stop at the first closing paren would
    truncate inside the JS body)."""
    m = re.search(r"final String serpJs =(.*?)view\.evaluateJavascript\(serpJs",
                  BA, re.S)
    if not m:
        return None
    body = m.group(1)
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    js = "".join(parts).replace('\\"', '"').replace("\\\\", "\\")
    return js


SERP_JS = extract_serp_js()
BETA75_DISPATCH = "edgeNavTracking = edgeNavObserveDown(e);" in BA
BETA74_DISPATCH = "return tracking;" in BA

print("A. T1 — THE EDGE-NAV OBSERVE-ON-DOWN / INTERCEPT-ON-MOVE LAW")
need("edgeNavView = new View(this);" in BA,
     "THE PLAIN OVERLAY: the touch-consuming anonymous OnTouchListener is "
     "RETIRED — the overlay is the exclusion-rects host only; a plain "
     "View never consumes, the WebView beneath receives the touch")
need("edgeNavView = new View(this) {" not in BA
     and "return tracking;" not in BA,
     "the OLD DOWN-CONSUMER is GONE (the class that returned TRACKING "
     "on every in-band DOWN — the pon=0 dispatch-drop root)")
need("private boolean edgeNavObserveDown(android.view.MotionEvent e)" in BA
     and BETA75_DISPATCH,
     "THE OBSERVER (edgeNavObserveDown): the activity-level DOWN leg — "
     "arms the gesture state, FALLS THROUGH (the DOWN is never consumed)")
need("private boolean edgeNavOwnsPoint(android.view.MotionEvent e)" in BA
     and "an overlay above owns this point" in BA,
     "THE Z-FAITHFUL HIT TEST (edgeNavOwnsPoint): arms only where the old "
     "overlay was hit-tested — no view above it in flRoot contains the "
     "point; chrome/FAB/sheets keep their touches")
_obs = BA.split("private boolean edgeNavObserveDown")
need(len(_obs) > 1
     and "((BoltWeb) ct.web).actionModeActive" in _obs[1][:2600],
     "the selection-actionMode arm veto KEPT (the beta2 P5 law)")
need('"edgeNav down=1 side=" + side' in BA
     and '"edgeNav arm=1 door=bolt side="' in BA
     and '"edgeNav commit=" + (go' in BA,
     "the down=/arm=/commit diag lines keep their exact shapes")
need(BA.count("super.dispatchTouchEvent(c);") == 2,
     "THE INTERCEPT: the synthetic ACTION_CANCEL pushed through "
     "super.dispatchTouchEvent — TWICE now (the toolbar-swipe's own + the "
     "edgeNav's own) — aborts the WebView's pending click/scroll")
need("Math.abs(dx) > Fx.dp(this, 14)" in BA
     and "Math.abs(dx) > Math.abs(dy) * 1.5f" in BA,
     "the old overlay's own slop (dx>14dp AND dx>dy*1.5) — the interception "
     "gate; a plain tap NEVER qualifies")
need("edgeSlide(dx);" in BA
     and "showEdgeIndicator(enLeftEdge, dx);" in BA
     and "edgeSpringBack(go);" in BA,
     "the peek/indicator/spring machinery rides the new site (the "
     "parallax/translate laws unchanged)")
need("BrowserActivity.this, et.web, 1)" in BA,
     "the forward leg (HistoryNav.step) rides the new UP body — the "
     "back/forward commits byte-shaped")
need("boolean live = edgeNavTracking || tswipeArmed || scrollLive" in BA,
     "edgeNavTracking stays the armed flag the sampler's live guard reads")

print("B. T2 — THE REDIRECT-BAR CONSOLIDATION (one bar per user tap)")
need("public boolean uxBarHop = false;" in TAB,
     "THE HOP FLAG on Tab (per-document; reset at the nav)")
need("boolean srcOk = rst.uxSrc == 0 || rst.uxSrc == 2;" in BA,
     "gate (a): the hop's own src is none (a JS/meta/30x redirect) or "
     "link (the auth chain's return hop) — a tap/typed/restore nav NEVER "
     "consolidates")
need("<= 6000L;" in BA
     and "nowH - Math.max(oStart," in BA,
     "gate (b): the chain window — the new hop began within ~6 s of the "
     "previous hop's start-or-commit (the qwen auth chain's 4.65 s rides)")
need("uxLastDownAt <= oStart" in BA,
     "gate (c): NO user DOWN between the hops (a fresh tap is a NEW "
     "logical load — the rapid-tap case keeps its bar)")
need("pb.equals(nb)" in BA
     and "Tab.isAuthRequestUrl(newU)" in BA
     and "Tab.isAuthResponseUrl(newU)" in BA,
     "gate (d): the host family — the same base domain (www->m, the auth "
     "return) OR an auth-shaped URL (the AUTH-HOLD law's own classifiers)")
need("rst.uxBarHop = srcOk && windowOk && noUserDown" in BA,
     "THE VERDICT: all four gates required together")
need("if (!(t != null && t.uxBarHop && barVisualHidden())) {" in BA,
     "the onPageStarted show-site gate: a flagged hop skips ONLY the "
     "GONE->VISIBLE re-show")
need("if (!(bt != null && bt.uxBarHop && barVisualHidden())) {" in BA,
     "the onProgressChanged show-site gate: the same GONE->VISIBLE rule "
     "(a showing bar keeps updating — one continuous indicator)")
need("private boolean barVisualHidden()" in BA
     and "vSpark == null || vSpark.getVisibility() != View.VISIBLE" in BA,
     "barVisualHidden (Volt reads the sparkline, the classic strip "
     "otherwise)")
need("completeLoadBar(t, w, \"usable\")" in BA,
     "the per-hop MEASUREMENT lines stay honest (completeLoadBar still "
     "emits per doc — only the visual consolidates)")

print("C. T3 — THE PRECONNECT PROBE (Via parity; NO blocking change)")
need("private void specPreconnectSerp(WebView view, String url)" in BA,
     "THE SERP LEG: the search-results preconnect method")
need("specPreconnectedBases" in BA
     and "private final java.util.HashSet<String> specPreconnectedBases =" in BA,
     "the bases set (the hit test's own index)")
need("spec preconnect serp top=" in BA
     and "hosts=" + '" + String.join(",", bases)' in BA,
     "THE SERP LINE: 'spec preconnect serp top=<n> hosts=<bases>' (base "
     "domains only — the no-secret-diag law)")
need("spec preconnect hit host=" in BA
     and "specPreconnectedBases.contains(hb)" in BA,
     "THE HIT LINE: 'spec preconnect hit host=<base>' on a tap/link nav "
     "to a warmed base — the ux-nav tap->commit deltas carry the proof")
need("if(h.indexOf('/url?')===0)" in BA
     and "h.match(/[?&]q=([^&]+)/)" in BA
     and "decodeURIComponent(m2[1])" in BA,
     "the /url?q= redirect form decoded in the extraction (the SERP's own "
     "anchor shape)")
_sp = BA.split("private void specPreconnectSerp")
need(len(_sp) > 1 and "WebViewFeature.PRECONNECT))" in _sp[1][:900],
     "the same feature gate the engine leg rides")
need('"spec preconnect host=" + origin' in BA
     and '"spec preconnect skip reason=feature"' in BA,
     "the beta65 engine leg stays byte-identical (the frozen spec leg)")

print("D. THE FROZEN SET (the round touched NOTHING else)")
need('public boolean darkEngineE2() { return b("darkEngineE2", true); }'
     in PR,
     "the E2 default stays ON (the beta72 promotion)")
need('"dark e2 host=" + host + " engine=algdark"' in BA,
     "the E2 per-host diag line stays")
need('String pageHost = Fx.hostOf(' in BA
     and "tabOf(view)" in BA,
     "the beta69 consult fix stays (the tab-derived pageHost)")
need("adprobe blocked=" in FE,
     "the ad-probe stays")
need("if (t.uxStartAt <= 0L) return;         // beta71: anchor at START"
     in BA,
     "the beta71 watchdog bar stays")
need("usableD = Math.max(0L, Math.max(uxCommitAt, uxDarkAt) - ref) + 400L"
     in BA,
     "the unclamped measurement layer stays")
need(BA.count("noteUxDark(") == 16,
     "noteUxDark count == 16")
need("logDarkTcpix(w, host);" not in BA,
     "the tcpix retirement stays")
need("private void touchDropRepair(long myDown)" in BA
     and "window.__boltTD" in BA
     and '"touch repair kb-click host=" + tdropHost' in BA,
     "the beta74 keyboard-open click fix stays byte-identical")
need("window.__boltClickN=0;window.__boltClickAt=0;window.__boltPon=0;"
     in MH
     and MH.count("window.__boltPon++") == 2,
     "the beta73 click-registration counter stays")
need("public final java.util.ArrayDeque<String> netTailRing =" in TAB
     and '"ux tail host=" + host' in BA,
     "the beta74 tail-request breakdown stays")

print("E. THE VERSION PINS + THE WIRING")
need("versionCode 223" in GRADLE
     and 'versionName "1.4.37-beta76"' in GRADLE,
     "build.gradle: versionCode 223 / versionName 1.4.37-beta76")
need(chg85.find("## [1.4.37-beta75]") < chg85.find("## [1.4.37-beta74]")  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta74]") < chg85.find("## [1.4.37-beta73]"),
     "the About changelog order (beta75 at [0], beta74 slid to [1])")
need("test_v1496.py" in REL,
     "the gate is wired into release.sh (rung #167 — 166 live before)")

print("F. THE BEHAVIORAL SIMS")
# ---- F1. THE DISPATCH-POLICY SIM (node): both eras, the owner's own
# numbers (x=33 < band=37 on a 720-wide screen).
SIM = r'''
var BAND = 37, W = 720;
function mkWebView() {
  return { pon: 0, clickN: 0, cancelled: 0, scrolling: 0 };
}
function mkActivity(policy) {
  return {
    armed: false, horizontal: false, leftEdge: false, downX: 0, downY: 0,
    commits: 0, cancels: 0,
    dispatch: function (e, web) {
      var act = e.act;
      if (act === 'DOWN') {
        this.horizontal = false;
        var inBand = e.x <= BAND || e.x >= W - BAND;
        this.armed = policy.armOnDown ? inBand : false;
        if (this.armed) { this.downX = e.x; this.downY = e.y;
            this.leftEdge = e.x <= BAND; }
        if (policy.consumeDown && inBand) return true;  // the OLD world
        // beta75: the DOWN falls through -> the WebView receives it
        web.pon += 1;
        return false;
      }
      if (act === 'MOVE') {
        if (this.horizontal) { return true; }  // we own it
        if (this.armed) {
          var dx = e.x - this.downX, dy = e.y - this.downY;
          if (Math.abs(dx) > 14 && Math.abs(dx) > Math.abs(dy) * 1.5) {
            this.horizontal = true;
            if (policy.intercept) { this.cancels += 1; web.cancelled += 1; }
            return true;
          }
        }
        if (policy.consumeDown) { return true; }  // the OLD world ate it all
        return false;
      }
      if (act === 'UP') {
        if (this.horizontal) {
          var dx2 = e.x - this.downX;
          var go = Math.abs(dx2) >= 48 && (this.leftEdge ? dx2 > 0 : dx2 < 0);
          if (go) this.commits += 1;
          this.armed = false; this.horizontal = false;
          return true;
        }
        if (this.armed) { this.armed = false; }
        // the tap completes to the WebView ONLY if it took the DOWN (the
        // beta75 world); the beta74 world's overlay ate the whole gesture
        if (web.pon > 0) { web.clickN += 1; }
        return false;
      }
    }
  };
}
function tapEdgeClickable(policy) {
  var web = mkWebView(), a = mkActivity(policy);
  a.dispatch({act: 'DOWN', x: 33, y: 400}, web);
  a.dispatch({act: 'UP', x: 33, y: 400}, web);
  return web;
}
function tapCenter(policy) {
  var web = mkWebView(), a = mkActivity(policy);
  a.dispatch({act: 'DOWN', x: 360, y: 400}, web);
  a.dispatch({act: 'UP', x: 360, y: 400}, web);
  return web;
}
function swipeEdge(policy) {
  var web = mkWebView(), a = mkActivity(policy);
  a.dispatch({act: 'DOWN', x: 10, y: 400}, web);
  a.dispatch({act: 'MOVE', x: 80, y: 402}, web);
  a.dispatch({act: 'MOVE', x: 160, y: 403}, web);
  a.dispatch({act: 'UP', x: 180, y: 403}, web);
  return a;
}
var POLICY_BETA74 = { armOnDown: true, consumeDown: true, intercept: false };
var POLICY_BETA75 = { armOnDown: true, consumeDown: false, intercept: true };
var out = [];
(function () {
  // THE HEADLINE: the edge-band tap on a clickable element
  var w74 = tapEdgeClickable(POLICY_BETA74);
  out.push('beta74 tap: pon=' + w74.pon + ' clickN=' + w74.clickN);
  var w75 = tapEdgeClickable(POLICY_BETA75);
  out.push('beta75 tap: pon=' + w75.pon + ' clickN=' + w75.clickN);
  // no regression: the center tap both eras
  var c75 = tapCenter(POLICY_BETA75);
  out.push('beta75 center: pon=' + c75.pon + ' clickN=' + c75.clickN);
  // no regression: the edge swipe commits both eras
  var s74 = swipeEdge(POLICY_BETA74);
  out.push('beta74 swipe: commits=' + s74.commits + ' cancels=' + s74.cancels);
  var s75 = swipeEdge(POLICY_BETA75);
  out.push('beta75 swipe: commits=' + s75.commits + ' cancels=' + s75.cancels);
})();
console.log(out.join('\n'));
'''
sim_out = node_run("b75_dispatch_sim", SIM)
print(sim_out.strip())
if BETA75_DISPATCH:
    need("beta74 tap: pon=0 clickN=0" in sim_out
         and "beta75 tap: pon=1 clickN=1" in sim_out,
         "THE DISPATCH-POLICY SIM: the beta74 world CONSUMES the edge-band "
         "tap (pon=0 — the WebView never saw the DOWN, the drop line "
         "fires); the beta75 world delivers it (pon=1, clickN=1 — the "
         "click synthesizes, the drop line STOPS for the class)")
    need("beta75 center: pon=1 clickN=1" in sim_out,
         "the center tap is byte-identical both eras (no regression)")
    need("beta74 swipe: commits=1" in sim_out
         and "beta75 swipe: commits=1" in sim_out
         and "beta75 swipe: commits=1 cancels=1" in sim_out,
         "the edge swipe still COMMITS back both eras (no regression) + "
         "the beta75 intercept pushed exactly one CANCEL")
else:
    need(False,
         "THE DISPATCH-POLICY SIM: the beta75 observer marker is absent "
         "on this tree (the RED outcome — the overlay still consumes)")

# ---- F2. THE REDIRECT-HOP TRUTH TABLE (the detector logic replicated;
# the owner's own log numbers).
BASE = 100000  # an absolute-ish uptime for the previous hop's start


def detector(src, dt, commit_dt, lastDown, prevBase, newBase,
             prevAuth, newAuth):
    now = BASE + dt
    oStart = BASE
    oCommit = BASE + commit_dt if commit_dt > 0 else 0
    lastDownAt = BASE + lastDown if lastDown > 0 else 0
    srcOk = src in (0, 2)
    windowOk = oStart > 0 and (now - max(oStart, oCommit if oCommit > 0
            else oStart)) <= 6000
    noUserDown = lastDownAt <= 0 or lastDownAt <= oStart
    family = prevBase is not None and newBase is not None \
            and prevBase == newBase
    auth = prevAuth or newAuth
    return srcOk and windowOk and noUserDown and (family or auth)


print("  -- the redirect-hop truth table (the owner's own cases)")
cases = [
    # (name, src, dt-from-start, commit-from-start, lastDown-from-start,
    #  prevBase, newBase, auth, EXPECTED)
    ("qwen auth chain (the owner's 10:00:32->10:00:37, 4650ms, both "
     "src=link, same base)", 2, 4650, 1200, 0, "qwen.ai", "qwen.ai",
     False, True),
    ("youtube www->m (400ms, src=none, same base)", 0, 400, 0, 0,
     "youtube.com", "youtube.com", False, True),
    ("the auth hop THROUGH the idp (different base, auth-shaped)", 0,
     900, 300, 0, "qwen.ai", "accounts.google.com", True, True),
    ("freebuff restore->tap (minutes apart + a user DOWN)", 1, 120000,
     119000, 119500, "freebuff.com", "freebuff.com", False, False),
    ("the rapid second tap on google results (a DOWN between)", 1, 1500,
     1400, 1450, "google.com", "google.com", False, False),
    ("the omnibox typed nav (src=typed)", 3, 800, 700, 0, "a.com",
     "a.com", False, False),
    ("a cross-base non-auth hop", 0, 500, 400, 0, "a.com", "b.com",
     False, False),
    ("a same-base JS auto-nav 30s later (outside the window)", 0, 30000,
     1000, 0, "a.com", "a.com", False, False),
]
for (name, src, dt, commit_dt, lastDown, pb, nb, auth, exp) in cases:
    got = detector(src, dt, commit_dt, lastDown, pb, nb, False, auth)
    need(got == exp, "hop verdict: %s -> %s" % (name, "HOP" if exp
         else "no-hop"))

# the bar-visual gate over the two-site rule: one flash per user tap
def shows_for(hopFlagged, barHiddenAtHop):
    return not (hopFlagged and barHiddenAtHop)
need(shows_for(True, True) is False and shows_for(True, False) is True
     and shows_for(False, True) is True,
     "the show-site gate: a flagged hop with a hidden bar does NOT "
     "re-show; a flagged hop with a showing bar (or an unflagged hop) "
     "updates normally — one flash per user tap")

# ---- F3. THE SERP EXTRACTION SIM (node, the REAL assembled JS over a
# mock DOM) + the syntax law.
if SERP_JS:
    need(node_check("b75_serp_js", SERP_JS),
         "node --check on the REAL assembled extraction JS (the standing "
         "beta48 syntax law)")
    harness = (
        "var window = globalThis;\n"
        "window.location = { href: 'https://www.google.com/search?q=x', "
        "hostname: 'www.google.com' };\n"
        "var document = { querySelectorAll: function (sel) { return ANCHORS; } };\n"
        + "var ANCHORS = [\n"
        "  { getAttribute: function () { return "
        "'https://www.dhakatribune.com/health/1234'; } },\n"
        "  { getAttribute: function () { return "
        "'https://www.thedailystar.net/news/page'; } },\n"
        "  { getAttribute: function () { return "
        "'/url?q=https%3A%2F%2Fwww.cricinfo.com%2Fmatch%2F1&sa=U'; } },\n"
        "  { getAttribute: function () { return "
        "'https://www.google.com/settings'; } },\n"
        "  { getAttribute: function () { return "
        "'http://insecure.example.com/x'; } },\n"
        "  { getAttribute: function () { return "
        "'https://www.dhakatribune.com/other'; } },\n"
        "  { getAttribute: function () { return "
        "'https://chat.qwen.ai/login'; } },\n"
        "  { getAttribute: function () { return "
        "'https://accounts.google.com/signin'; } }\n"
        "];\n"
        + "console.log(" + SERP_JS + ");\n")
    got = node_run("b75_serp_sim", harness).strip().replace('"', "")
    print("  -- the SERP extraction over the mock anchors: " + got)
    need(got == "www.dhakatribune.com,www.thedailystar.net,"
                "www.cricinfo.com,chat.qwen.ai,accounts.google.com",
         "THE SERP EXTRACTION: the first FIVE distinct external hosts — the "
         "/url?q= form decoded, the engine's own host skipped, the "
         "insecure http form skipped, the duplicate host deduped")
else:
    need(False, "the serpJs extraction failed (the literal not found)")

print()
if FAILS:
    print("instant_load_probe_beta75: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("instant_load_probe_beta75: ALL GREEN — THE EDGE-NAV TAP FIX (the "
      "plain overlay + the observer + the intercept) + THE REDIRECT-BAR "
      "CONSOLIDATION (the detector + the two-site gate) + THE PRECONNECT "
      "PROBE (the SERP extraction + the hit line)")
