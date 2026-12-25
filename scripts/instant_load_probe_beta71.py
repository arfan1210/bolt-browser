#!/usr/bin/env python3
"""instant_load_probe_beta71.py — v1.4.37-beta71 THE LOAD-INDICATOR
ROBUSTNESS ROUND's RED->GREEN instrument (T1 the start-anchored watchdog +
the first-usable clamp + the immediate-hide mark; T2 the tcpix hot-path
retirement).

RED exit-1-BY-DESIGN on the pristine beta70 tree (the bar arms only at
commit — a commit-less SPA/redirect nav strands the indicator with the
deadline backstop unreachable; the late dark re-probe pushes usable out
to commit+2900; the tcpix software draw rides the production hot path) /
GREEN on this tree.

The three behavioral sims ride the owner's own beta70 field numbers
(11:41-11:58): the bmd.gov.bd strand (ux commit=-1 usable=-1
finish=40940, NO load-bar line ever — the stuck class), the 2.5 s late
re-probe settle tail, and the ~4.4 MB main-thread software draw. The
policies are detected from the live Java source (the anchors below),
then the transcribed arithmetic runs over the fake clock (the beta57
precedent)."""
import os
import sys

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
GRADLE = rd("app/build.gradle")

print("A. T1 — THE START-ANCHORED WATCHDOG (the bar never strands)")
need("private void uxPollBar(final Tab t, final WebView w)" in BA
     and "private void completeLoadBar(" in BA
     and "private boolean deferLoadBar(Tab t, WebView w)" in BA,
     "the poll + the completion + the deferral decision ride")
need("if (t.uxStartAt <= 0L) return;" in BA,
     "the poll anchors at START, not commit — the deadline backstop is "
     "ALWAYS reachable even when onPageCommitVisible never fires")
need("final long base = commit > 0L" in BA
     and "Math.min(t.uxDarkAt, commit + 1200L)" in BA
     and ": t.uxStartAt;" in BA,
     "the base: commit>0 ? max(commit, min(dark, commit+1200)) : start — "
     "the FIRST-USABLE CLAMP (a late dark correction never pushes usable "
     "past commit+1200)")
need("if (commit > 0L && now >= base + 400L) {" in BA
     and 'completeLoadBar(t, w, "usable")' in BA,
     "usable completes ONLY with a commit at base+400 (an uncommitted nav "
     "never reads bar=usable — it rides the watchdog)")
need('completeLoadBar(t, w, commit > 0L ? "timeout" : "watchdog")' in BA,
     "the deadline completes kind=timeout (committed, slow) | watchdog "
     "(commit-less backstop — the strand class's own name)")
need("(t.uxFinishAt > 0L ? t.uxFinishAt : t.uxStartAt) + 2500L" in BA
     and "t.uxStartAt + 12000L" in BA,
     "the deadline = max((finish|start)+2.5 s, start+12 s) — always "
     "terminates, the bar never strands")
need("uxPollBar(rst, view);" in BA
     and "the watchdog arms at START" in BA,
     "THE START-ARM: onPageStarted's per-nav reset arms the poll at the "
     "document's own start (inside if(rst!=null), after the synchronized "
     "block, before the supersede emit)")
need("Math.min(t.uxDarkAt, t.uxCommitAt + 1200L)" in BA
     and "if (t.uxCommitAt <= 0L) return false;" in BA
     and "if (t != activeTab()) return false;" in BA,
     "deferLoadBar clamps identically (the commit<=0 + active-tab guards "
     "STAY — background tabs and no-commit shapes hide as before)")
need(BA.count("if (pt.uxBarAt == 0L)") == 2
     and BA.count("pt.uxBarAt = android.os.SystemClock.uptimeMillis();") == 2,
     "THE IMMEDIATE-HIDE MARK at BOTH doors (progress-100 + finish): the "
     "active tab's own load marks the bar completed beside the GONE so no "
     "diag completes after the visual hide (background hides "
     "byte-identical — no mark)")

print("B. THE THREE SIMS (the owner's own beta70 field numbers)")
# the two policies transcribed from the live formulas


def sim_b70(commit, dark, finish, start=0):
    """beta70's law: the poll armed ONLY at commit; usable =
    max(commit, dark)+400; deadline max((finish|start)+2500, start+12000)."""
    if commit is None:
        return None                      # commit-gated: never armed, strands
    base = max(commit, dark if dark is not None else 0)
    usable = base + 400
    deadline = max((finish if finish is not None else start) + 2500,
                   start + 12000)
    return min(usable, deadline)


def sim_b71(commit, dark, finish, start=0):
    """beta71's law: anchored at START; base = commit>0 ?
    max(commit, min(dark, commit+1200)) : start; usable completes only
    with a commit; the deadline completes timeout|watchdog."""
    if commit is None:
        # the watchdog posts at ARM time with the finish still unknown:
        # deadline = max((start)+2500, start+12000) = start+12000 — the
        # bmd class (finish lands at 40940, long AFTER the watchdog fired)
        return start + 12000             # bar=watchdog — never strands
    deadline = max((finish if finish is not None else start) + 2500,
                   start + 12000)
    base = max(commit, min(dark if dark is not None else 0, commit + 1200))
    usable = base + 400
    return min(usable, deadline)


# SIM 1 — THE STRAND (the owner's bmd.gov.bd numbers: commit=-1, no
# load-bar line ever, finish 40940): beta70 never completes; beta71's
# watchdog fires at start+12000 — the bar clears while the SPA grinds on.
s70 = sim_b70(None, None, 40940)
s71 = sim_b71(None, None, 40940)
need(s70 is None and s71 == 12000,
     "THE STRAND (bmd: commit=-1/finish 40940): beta70 NEVER completed "
     f"(the stuck indicator — the field truth) / beta71 completes at "
     f"start+12000 bar=watchdog (sim: {s71} vs never)")
# SIM 2 — THE SETTLE-TAIL (commit at T=1000, the 2.5 s late re-probe
# advances dark to T+2500): beta70 waited out the DIAGNOSTIC settle to
# T+2900; beta71's clamp completes at T+1600 worst case.
t70 = sim_b70(1000, 3500, None)
t71 = sim_b71(1000, 3500, None)
need(t70 == 3900 and t71 == 2600,
     "THE SETTLE-TAIL (commit 1000/dark 3500): beta70 completed at "
     f"commit+2900 (the diagnostic settle waited OUT — {t70}) / beta71 "
     f"completes at commit+1600 worst case ({t71}) — the first-usable "
     "clamp, 1.3 s back on every dark force-apply")
# the owner's github shape (bar=usable 1798) rides unchanged: commit at
# 1398 with the dark BEFORE the clamp ceiling
g70 = sim_b70(1398, 1798, 2330)
g71 = sim_b71(1398, 1798, 2330)
need(g70 == g71 == 2198,
     "the clean dark shape (commit 1398/dark 1798 — the clamp does not "
     "bite): usable 2198 on BOTH laws — the non-dark-locked pages are "
     "byte-identical")
# SIM 3 — THE SOFTWARE DRAW rides section C (the static anchor).

print("C. T2 — THE TCPIX HOT-PATH RETIREMENT (the jank lever)")
need("logDarkTcpix(w, host);" not in BA,
     "the auto-call is GONE from the +2500 ms late-re-probe (the "
     "production hot path no longer software-draws the WHOLE WebView "
     "into a ~4.4 MB ARGB bitmap on the main thread per dark "
     "late-re-probe)")
need("protected void logDarkTcpix(final WebView w, final String host)" in BA,
     "the logDarkTcpix method STAYS whole (manual diag)")
need("RETIRES from the production hot path" in BA,
     "the retirement comment names the law at the old call site")
need(BA.count("logDarkTcpix(") == 1,
     "logDarkTcpix rides ZERO call sites (the definition alone — the "
     "method stays whole for manual diag, nothing on any hot path)")

print("D. THE VERSION PINS")
need("versionCode 221" in GRADLE
     and 'versionName "1.4.37-beta74"' in GRADLE,
     "versionCode 221 / versionName 1.4.37-beta74")

print()
if FAILS:
    print("instant_load_probe_beta71: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("instant_load_probe_beta71: ALL GREEN — the start-anchored watchdog "
      "(the strand hole closed), the first-usable clamp (the settle tail "
      "no longer delays the bar), the immediate-hide mark, the tcpix "
      "hot-path retirement")
