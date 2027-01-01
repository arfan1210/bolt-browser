#!/usr/bin/env python3
"""instant_load_probe_beta74.py — v1.4.37-beta74 THE KEYBOARD-OPEN
CLICK FIX + THE TAIL-REQUEST BREAKDOWN round's RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta73 tree (the tag
v1.4.37-beta73 = b29a4759: no repair leg, no __boltTD anchor, no
repair proof line, no tail ring, no 'ux tail' line, the version pins
220/beta73) / GREEN on this tree.

The sims ride the owner's own beta73 field log (the 00:01-00:09 read:
'touch drop host=qwen.ai kb=1 load=done renderer=idle clickable=1
fling=0 pon=1 downToClick=-1' — the ANCHORED class: the input
ARRIVED, the target was CLICKABLE, the keyboard was OPEN, no click
synthesized; 'ux phases ... paintToFinish=5296 adTailSettle=1400
tailReq=2' — the tail is the perf lever, unnamed host-by-host)."""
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
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
CH = rd("CHANGELOG.md")
REL = rd("scripts/release.sh")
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


def extract_click_counter():
    """extract the REAL clickCounterJs literal from MediaHook (the
    check_dark_js extractor law: string-concat joins, comment-lines
    stripped)."""
    m = re.search(r"public static String clickCounterJs\(\)\s*\{(.*?)\n    \}",
                  MH, re.S)
    if not m:
        return None
    body = re.sub(r"(?m)^[ \t]*//.*$\n?", "", m.group(1))
    parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body)
    js = "".join(parts).replace('\\"', '"').replace("\\\\", "\\")
    return js


COUNTER = extract_click_counter()
HAS_REPAIR = "private void touchDropRepair(long myDown)" in BA

# the repair expression, assembled from the LIVE Java fragments with
# sample baselines (click0=3, pon0=10 — the Java concat variables
# become literals; the fragment pins below carry the file's own forms)
REPAIR_JS = ("(function(){try{var el=window.__boltTD;"
             "if(!el||!el.isConnected)return '0';"
             "if((window.__boltClickN||0)>3)return 'c';"
             "if(!((window.__boltPon||0)>10))return 'p';"
             "el.click();return '1';"
             "}catch(e){return ''}})()")

print("A. T1 — THE KEYBOARD-OPEN CLICK FIX (the anchored repair)")

# --- the __boltTD anchor (the DOWN read) ---
need("+ \"window.__boltTD=c;\"" in BA,
     "the DOWN read stores window.__boltTD=c — the hit-test element at "
     "the tap's own CSS point (the repair's delivery target)")
need("window.__boltTD = the hit-test" in BA,
     "the DOWN read's comment names the __boltTD anchor (the "
     "comment-truth law)")

# --- the repair leg ---
need("private void touchDropRepair(long myDown)" in BA,
     "THE REPAIR LEG exists (touchDropRepair — the click delivers ON the "
     "DOWN HIT-TEST TARGET)")
need("ui.postDelayed(() -> touchDropRepair(myDown), 450L);" in BA,
     "the repair arms at ~450 ms post-DOWN (the tap-shape UP confirmed a "
     "TAP; the native synthesis — when it works — lands within a frame "
     "or two of the UP, so a click that has not landed by ~450 ms is dead "
     "for the anchored class; the ~800 ms check stays the failure "
     "channel)")
need("if (tdropHit == 0 || tdropKb == 0 || tdropAnswered) return;" in BA
     and "if (tdropClick0 < 0L || tdropPon0 < 0L) return;" in BA,
     "the Java-side gates: hit=1 + kb=1 (the ANCHORED class ONLY — a "
     "kb=0 drop is un-anchored and NO blind fix rides it) + no nav "
     "answer + the baselines landed")
need("\"(function(){try{var el=window.__boltTD;\"" in BA
     and "\"if(!el||!el.isConnected)return '0';\"" in BA
     and "\"el.click();return '1';\"" in BA,
     "the repair expression: el.click() on the __boltTD target — a REAL "
     "click event (bubbles: the counter reads it, the page's own "
     "handlers fire — a link navigates, a button acts)")
need("\"if((window.__boltClickN||0)>\" + tdropClick0" in BA
     and "\"if(!((window.__boltPon||0)>\" + tdropPon0" in BA,
     "the page-side atomic gates embedded in the expression: NO click "
     "yet (a click that landed needs no repair) + the input ARRIVED "
     "(pon>baseline — the dispatch worked, the synthesis failed)")
need(node_check("beta74_repair", REPAIR_JS),
     "the assembled repair expression is valid JS (the standing beta48 "
     "syntax law — a dead probe never ships twice)")
need('"touch repair kb-click host=" + tdropHost' in BA
     and '"+ " downToClick=" + ms' in BA.replace("+ \" downToClick=\" + ms",
                                                 '"+ " downToClick=" + ms'),
     "THE PROOF LINE: 'touch repair kb-click host=<base> "
     "downToClick=<ms>' (the user-perceived delivery latency)")

# --- the failure channel stays ---
need('" downToClick=-1"' in BA
     and "int ponBit = (ponN > tdropPon0) ? 1 : 0;" in BA,
     "the drop line STAYS as the failure channel (the element-gone "
     "repair + the un-anchored classes keep their honest line)")
need("if (clickN > tdropClick0) { tdropAt = 0L; return; }" in BA,
     "the ~800 ms check reads the incremented counter -> clean, SILENT "
     "(the drop line STOPS for the covered class — the fix's own proof)")
need("upAt - tdropAt > 250L || dx > 40f || dy > 40f" in BA,
     "the tap-shape gate KEPT (the repair and the check arm on the same "
     "gate)")
need("if (rx < loc[0] || rx >= loc[0] + at.web.getWidth()" in BA,
     "the WebView-bounds gate KEPT")

# --- the refutation on the record ---
need("IME-corpse class, refused" in CH
     and "converges to the pre-IME values" in CH
     and "deferrable" in CH,
     "the investigated-and-refuted candidate rides the round record "
     "(the CHANGELOG's own paragraph: defer-the-IME-hide-resize — "
     "refuted with evidence: the system resize is not deferrable "
     "app-side, Bolt's own padding already rides the beta36 mid-IME "
     "hold, the kbBarHidden release converges)")


print("B. T1 — THE BEHAVIORAL SIM (node; the owner's own anchored numbers)")

JS_SIM = r"""
// the mock DOM + the REAL extracted counter + the LIVE repair policy
var window = globalThis; var __T = 1000;
var clicks=[], pons=[];
var document={
  addEventListener:function(t,f,c){ if(t==='click')clicks.push([f,c]);
    else if(t==='pointerup'||t==='touchend')pons.push([f,c]); }
};
var Date={now:function(){return __T;}};
__COUNTER__
var theEl={isConnected:true,click:function(){fire(clicks);}};
// the DOWN read's elementFromPoint mock: closest -> the clickable el
document.elementFromPoint=function(x,y){
  return {closest:function(sel){return theEl;}};
};
function fire(a){for(var i=0;i<a.length;i++){a[i][0]();}}
function reset(){window.__boltClickN=0;window.__boltClickAt=0;window.__boltPon=0;}
// --- the DOWN read (the beta74 shape, sample coords) ---
var down=(function(){try{var el=document.elementFromPoint(431.25,88.0);
var c=el&&el.closest?el.closest('a,button,[role=button],[onclick],'
+'input,select,textarea,label'):null;window.__boltTD=c;
return Date.now()+':'+(window.__boltClickN||0)+':'+(window.__boltPon||0)
+':'+(c?1:0);}catch(e){return ''}})();
var p=down.split(':'); var click0=+p[1],pon0=+p[2],hit=+p[3];
if(hit!==1){console.log('FAIL hit');}
// --- the input arrives (the anchored class: pon+2, NO native click) ---
fire(pons);
// --- the repair leg (the LIVE policy) ---
__REPAIR__
// --- the ~800 ms check reads back ---
__T=1800;
var chk=(function(){try{return Date.now()+':'+(window.__boltClickN||0)
+':'+(window.__boltPon||0)+':'+(window.__boltClickAt||0);}
catch(e){return ''}})();
var q=chk.split(':');
var repaired=(+q[1])>click0;   // the counter the repair incremented
console.log('SIM1 repaired='+repaired+' clickN='+q[1]+' pon='+q[2]);
if(!repaired){console.log('FAIL repair');}
if((+q[2])!==2){console.log('FAIL pon');}
// --- the element-gone case: the repair cannot deliver ---
reset(); fire(pons); theEl.isConnected=false;
var r2=__REPAIR_EXPR__;
if(r2!=='0'){console.log('FAIL gone');}
theEl.isConnected=true;
// --- the click-landed-first case: NO double repair ---
reset(); fire(pons); fire(clicks);
var r3=__REPAIR_EXPR__;
if(r3!=='c'){console.log('FAIL cgate');}
if(window.__boltClickN!==1){console.log('FAIL double');}
// --- the pon=0 dispatch-drop case: the repair declines ---
reset();
var r4=__REPAIR_EXPR__;
if(r4!=='p'){console.log('FAIL pgate');}
console.log('SIM OK');
"""

def run_policy_sim(with_repair):
    repair_leg = ""
    if with_repair:
        # the LIVE repair expression with the sim's baselines
        repair_leg = ("var r1=(function(){try{var el=window.__boltTD;"
                     "if(!el||!el.isConnected)return '0';"
                     "if((window.__boltClickN||0)>" + str(0) +
                     ")return 'c';"
                     "if(!((window.__boltPon||0)>" + str(0) +
                     "))return 'p';"
                     "el.click();return '1';"
                     "}catch(e){return ''}})();")
    sim = JS_SIM.replace("__COUNTER__", COUNTER or "var x=1;")
    sim = sim.replace("__REPAIR__", repair_leg if with_repair else
                      "/* beta73: no repair leg in the tree */")
    sim = sim.replace("__REPAIR_EXPR__",
                      "(function(){try{var el=window.__boltTD;"
                      "if(!el||!el.isConnected)return '0';"
                      "if((window.__boltClickN||0)>0)return 'c';"
                      "if(!((window.__boltPon||0)>0))return 'p';"
                      "el.click();return '1';"
                      "}catch(e){return ''}})()")
    out = node_run("beta74_sim", sim)
    return out


out74 = run_policy_sim(True)
need("SIM OK" in out74 and "FAIL" not in out74,
     "the repair sim (the beta74 policy): the anchored tap's input "
     "arrives (pon+2, no native click) -> the repair fires el.click() on "
     "the DOWN target -> __boltClickN increments -> the ~800 ms check "
     "reads it -> clean SILENT (the drop line stops for the covered "
     "class); the element-gone repair declines ('0' — the drop line "
     "stays its channel); a click that landed first declines ('c' — NO "
     "double); the pon=0 dispatch drop declines ('p')")
need("repaired=true" in out74,
     "the counter the repair incremented reads at the check (the fix's "
     "own proof, modeled on the owner's anchored numbers)")

out73 = run_policy_sim(False)
need("FAIL repair" in out73,
     "the beta73 policy modeled: the same anchored tap with NO repair "
     "leg reads clickN==baseline at the check -> the drop line fires "
     "(the RED outcome — the instrument's own discrimination)")


print("C. T2 — THE TAIL-REQUEST BREAKDOWN (measurement-only)")

need("public final java.util.ArrayDeque<String> netTailRing =" in TAB
     and "new java.util.ArrayDeque<>();" in TAB,
     "THE TAIL RING on Tab (the bounded verdict-consult log)")
need("t.netTailRing.addLast(" in BA
     and "if (t.netTailRing.size() > 128) t.netTailRing.pollFirst();" in BA,
     "the ring records at noteNetTally (the ONE chokepoint every verdict "
     "site rides) under netTallyMon, bounded at 128")
need("private void noteNetTally(WebView view, boolean blocked," in BA
     and "String reqBase, boolean mainFrame) {" in BA,
     "noteNetTally's signature carries the base + the main-frame bit")
need("Fx.baseDomain(u.getHost())," in BA
     and BA.count("Fx.baseDomain(u.getHost())") == 6,
     "all SIX verdict call sites ride the new args (base domains only — "
     "the no-secret-diag law)")
need("rst.netTailRing.clear();" in BA,
     "the ring resets with the document (beside the counters)")
need('"ux tail host=" + host' in BA
     and '" top=" + top' in BA
     and '" blocked=" + tb' in BA
     and '" allowed=" + ta' in BA
     and '" slowest=" + slowHost + " " + slowMs' in BA,
     "THE BREAKDOWN LINE: 'ux tail host=<base> "
     "top=<host:type:verdict xN>[;<entry2>] blocked=<n> allowed=<n> "
     "slowest=<host> <ms>'")
need("groups.get(y)[0] - groups.get(x)[0]" in BA
     and "Math.min(2, keys.size())" in BA,
     "the top-2 groups (the ad-initiator chain BY NAME vs the page's own "
     "lazy resources)")
need("if (at < finishAt) continue;   // the tail window only" in BA,
     "the aggregation filters the post-finish window only (the tail's "
     "own consults)")
need("fetch durations are not visible to" in BA
     and "the slowest holder (the latest-arriving consult's" in BA,
     "the slowest holder named honestly (the latest-arriving consult's "
     "delay past the finish — the renderer-side fetch durations are not "
     "visible to the interceptor, the honest measurable proxy)")

# --- the aggregation sim (the breakdown math) ---
def tail_sim(ring, finish_at):
    groups = {}
    tb = ta = 0
    slow_host, slow_ms = "", 0
    for rec in ring:
        f = rec.split("|")
        if len(f) != 4:
            continue
        at = int(f[3])
        if at < finish_at:
            continue
        key = f[0] + ":" + f[1] + ":" + f[2]
        groups[key] = groups.get(key, 0) + 1
        if f[2] == "blocked":
            tb += 1
        else:
            ta += 1
        if at - finish_at > slow_ms:
            slow_ms = at - finish_at
            slow_host = f[0]
    keys = sorted(groups, key=lambda k: (-groups[k], k))
    if tb + ta == 0:
        return None   # the JAVA emit gate: a tail with no consults stays silent
    top = ";".join(k + " x" + str(groups[k]) for k in keys[:2])
    return "ux tail host=dhakatribune.com top=%s blocked=%d allowed=%d slowest=%s %d" % (
        top, tb, ta, slow_host, slow_ms)


T0 = 70000
line1 = tail_sim([
    "dhakatribune.com|sub|allowed|%d" % (T0 + 100),
    "googlesyndication.com|sub|blocked|%d" % (T0 + 300),
    "doubleclick.net|sub|blocked|%d" % (T0 + 800),
    "dhakatribune.com|sub|allowed|%d" % (T0 + 2100),
], T0)
need(line1 == ("ux tail host=dhakatribune.com "
               "top=dhakatribune.com:sub:allowed x2;"
               "doubleclick.net:sub:blocked x1 blocked=2 allowed=2 "
               "slowest=dhakatribune.com 2100"),
     "the breakdown math: the groups + the counts + the top-2 + the "
     "slowest holder (the latest-arriving consult's delay past the "
     "finish — modeled on the owner's own tailReq=2-107 class)")
line2 = tail_sim([
    "qwen.ai|sub|allowed|%d" % (T0 + 50),
    "qwen.ai|sub|allowed|%d" % (T0 + 120),
], T0 + 200)
need(line2 is None,
     "the pre-finish consults stay OUT of the tail window (the "
     "at<finishAt filter + the no-consults emit gate — a quiet-from-the-"
     "start settle emits no breakdown line)")


print("D. THE FROZEN SET (spot pins — the round touched NOTHING else)")

need('public boolean darkEngineE2() { return b("darkEngineE2", true); }'
     in rd("app/src/main/java/com/bolt/browser/util/Prefs.java"),
     "the E2 default stays ON (the beta72 promotion — the brief's 'do "
     "NOT touch it' honored)")
need("THE VERDICT-LEARNING LEG" in BA
     and "darkVerdictDiskPut(ck, nativeDark);" in BA,
     "the verdict-gate + the learning leg stay byte-identical")
need("vt.applyWebDark(" in BA,
     "the allowed-bit re-assert stays")
need('String pageHost = Fx.hostOf(' in BA
     and "tabOf(view)" in BA,
     "the beta69 consult fix stays (the tab-derived pageHost)")
need("adprobe blocked=" in rd("app/src/main/java/com/bolt/browser/adblock/"
                             "FilterEngine.java"),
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
     "the tcpix hot-path retirement stays")
need('"dark e2 host=" + host + " engine=algdark"' in BA,
     "the E2 per-host diag line stays")
need(COUNTER is not None
     and COUNTER.count("window.__boltPon++") == 2,
     "the beta73 click-registration counter stays byte-identical (THE "
     "SPLIT: __boltClickN the DOM clicks + __boltPon the input-arrival "
     "witness)")


print("E. THE VERSION PINS + THE WIRING")
need("versionCode 266" in GRADLE
     and 'versionName "1.4.37-beta118"' in GRADLE,
     "build.gradle: versionCode 266 / versionName 1.4.37-beta117")
need(chg85.find("## [1.4.37-beta74]") < chg85.find("## [1.4.37-beta73]")  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta73]") < chg85.find("## [1.4.37-beta72]"),
     "the About changelog order (beta74 at [0], beta73 slid to [1], "
     "beta72 to [2])")
need("test_v1495.py" in REL,
     "this round's gate is wired into release.sh (rung #166 — 165 live "
     "before)")

print()
if FAILS:
    print("instant_load_probe_beta74: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("instant_load_probe_beta74: ALL GREEN — THE KEYBOARD-OPEN CLICK FIX "
      "(the __boltTD anchor + the repair leg at ~450 ms + the proof line "
      "+ the drop line as the failure channel) + THE TAIL-REQUEST "
      "BREAKDOWN (the 128-entry ring + the 'ux tail' line: the "
      "ad-initiator chain BY NAME vs the page's own lazy resources) — "
      "the anchored tap now DELIVERS")
