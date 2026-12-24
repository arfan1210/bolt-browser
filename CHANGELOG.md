# Changelog

# Changelog

## [1.4.37-beta71] — 2026-12-24 (THE LOAD-INDICATOR ROBUSTNESS ROUND —
the loading indicator can never strand again; the first-usable clamp;
the dark-engine hot-path software draw retired)

versionCode 218 / "1.4.37-beta71". ONE owner-bundled beta (the brain's
beta71 brief — commit 417c092 in MAINTAINER, THE LOAD-INDICATOR
ROBUSTNESS ROUND; the owner's beta70 field log: Bolt 59 s vs Via 30 s
on the fair full-load stopwatch, the "refused to load any sites in
dark mode, stuck at a loading spot" report, and the anchors: bmd.gov.bd
commit=-1 usable=-1 finish=40940 with NO load-bar line ever — the
strand class itself; the bmd jank nav fpsAvg=40 fpsMin=29 ftJank=1).
THE LOOP LAW (MAINTAINER 9b5b3a4) governed every step: plan -> produce
from the live tree + MAINTAINER + the field log + the prompt -> review
-> re-review -> 3 consecutive clean reviews before any push/publish.

### T1 (HEADLINE) — THE START-ANCHORED WATCHDOG + THE FIRST-USABLE
CLAMP (BrowserActivity.java): THE STRAND HOLE — beta70's poll gated on
uxCommitAt and armed only at commit/dark/finish, so a SPA/redirect nav
where onPageCommitVisible never fires left the indicator stranded
with the deadline backstop unreachable (bmd: the spinner ground for
40 s with no bar line; Via's indicator never strands). THE LAW NOW:
(a) uxPollBar anchors at START — if (t.uxStartAt <= 0L) return; with
base = commit>0 ? max(commit, min(dark, commit+1200)) : start, so
the hard deadline max((finish|start)+2.5 s, start+12 s) is ALWAYS
reachable; usable completes ONLY when commit>0 at base+400
(completeLoadBar "usable"); the deadline completes kind=timeout
(committed, slow) | watchdog (the COMMIT-LESS backstop class — the
strand's own name on the diag line). THE FIRST-USABLE CLAMP: a late
dark correction (the +2.5 s re-probe / the confirm touch) never
pushes the usable point past commit+1200 — beta70's indicator
completed at commit+2900 on dark sites (a DIAGNOSTIC settle waited
out); beta71 completes at commit+1600 worst case — 1.3 s back on
every dark force-apply, and the bar's usable= may read EARLIER than
the ux-nav usable= on dark sites (INTENTIONAL: the bar is the
first-usable indicator, the timeline is the full-settle measurement —
the divergence is honest, do not "fix" it; the ux-nav measurement
layer is byte-identical, its usable= stays the unclamped
max(commit,dark)+400). (b) deferLoadBar clamps identically (the
commit<=0 and active-tab guards STAY — background tabs and no-commit
shapes hide exactly as before). (c) THE START-ARM: onPageStarted's
per-nav reset arms uxPollBar(rst, view) right after the synchronized
block, before the supersede emit — the watchdog is armed from the
document's own start. (d) THE IMMEDIATE-HIDE COMPLETION MARK at the
progress-100 door AND the finish door: when the hiding tab is the
active tab's own load, pt.uxBarAt is stamped (synchronized on
pt.netTallyMon) beside the GONE so the start-armed poll stops at the
visual hide — no diag completes AFTER the visual hide; background-tab
hides stay byte-identical (no mark, no diag). (e) completeLoadBar's
proving line prints bar=usable|timeout|watchdog now — bar=watchdog
names the commit-less backstop class on the record.

### T2 — THE TCPIX HOT-PATH RETIREMENT (the jank lever): the beta55
composited-pixel proof (logDarkTcpix, auto-called inside the +2.5 s
dark late-re-probe) software-drew the WHOLE WebView into a ~4.4 MB
ARGB_8888 bitmap on the MAIN THREAD per dark late-re-probe with
true-color clones — a diagnostic pixel proof riding the production
hot path on the 3 GB device (the bmd jank nav class). The auto-call is
GONE (retired with a comment at the old call site); the logDarkTcpix
method STAYS whole for manual diag; the verdict never depended on it
(a beta55 fix proof; no gate pins the auto-call — verified across
scripts/).

### THE E2-TRAP CATCH (the brain's own refutation, honored): do NOT
flip prefs.darkEngineE2() default — setAlgorithmicDarkeningAllowed
double-darkens native-dark sites AND inverts images/designs (the
v1.3.90/91 corpses), and under E2 the E1 verdict-learning cascade
stands down (the verdict never learns — a blind default would
double-dark every new native-dark host forever). E2 stays the GATED
device experiment behind the beta70 Appearance row; the robust path
is the leaner E1 + this round's indicator fix; the verdict-gated
native design follows the owner's E2 device read. The E2 gates, the
ad-probe, the beta69 consult fix, noteUxDark==16, the baseline guard
— the whole frozen set rides byte-identical (spot pins in the gate).

### THE PROBE (the RED->GREEN instrument):
scripts/instant_load_probe_beta71.py — the bar policy detected from
the live Java (the start-anchor/clamp/watchdog/mark anchors) + the
tcpix retirement anchors + three behavioral sims over the owner's own
field numbers: THE STRAND (bmd commit=-1/finish 40940: beta70 NEVER
completed / beta71 completes at start+12000 bar=watchdog), THE
SETTLE-TAIL (commit 1000/dark 3500: beta70 commit+2900 / beta71
commit+1600), and the clean-dark shape (the clamp does not bite —
usable identical on both laws). RED exit-1-by-design on the pristine
beta70 worktree (11 failures; the transcript rides
scripts/v1437b30/red_instant_load_probe.txt) / ALL GREEN on this
tree.

### THE ROUND'S EVIDENCE CHAIN (the loop law's paper trail)

CHANGELOG FIRST (this entry); P1 = the code (the compile leg GREEN
before any push: BUILD SUCCESSFUL, APK 2,675,940 B under the 3 MB law —
the exact-anchor edits ride scripts/beta71_edits.py, the
anti-recycle evidence); P2 = test_v1492 rung #163 (counted from the
run_gates extraction — 162 live before; wired into release.sh AFTER
test_v1491 BEFORE the single mark-gates close; pins the robust bar +
the tcpix retirement + the frozen set + version 218/beta71 + the
About order + the wiring) + instant_load_probe_beta71 +
repin_gates_1492 (the 217->218 sweep, idempotent; the About slide;
THE ONE dated re-point family: test_v1491's section-A bar pins
re-pointed to the beta71 shape + its section-G probe re-pointed to
instant_load_probe_beta71 — the beta70 probe RETIRED behind the beta71
probe per the brief's own option) + beta71_repoints (the standing
seg-window growth the round's code lines cause in older rungs, named
by the ladder run, fixed with dated notes); the full ladder (163
expected) + the Robolectric suite; release.sh exit 0 (the keytool
cert verify with the LEGACY password FIRST — the CERT fingerprint
BCD57EB4...8AE4 the invariant, the rotated offline file value stays
STALE; the <3,000,000 B size check; the 256-char name law; the tag
at the wip P2 head BEFORE the release creation, code-tree-identical;
dual-publish SOURCE then RELEASES prerelease=true BOTH; /latest
stays v1.4.36 (150); main UNMOVED by the release).
