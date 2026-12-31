# zai-B heartbeat — v1.4.37-beta113 (freebuff/b113)

Role: ZAI-B (peer + the sole publisher at the end). Reviews zai-A's commits,
implements/fixes in parallel, owns the version ceremony + tag + release.
NEVER publishes while a zai-A finding is unanswered.

## zai-B review pass 1 — zai-A's P0+P1 (based on acdb562f, fetched 02:20)

**P0 (32404a69) — verified.** Both brief corrections independently
re-verified by zai-B: tag v1.4.37-beta112 -> 1394fd6b (the ceremony commit;
91217f95 is the records commit after it), and scripts/v1437b112/ carries NO
owner log (only scripts/v1437b111/owner_log_beta109.txt exists; the brief's
22:53 lines are not repo-verifiable — the code is the ground truth).

**P1 (acdb562f) — KEEP, verified at file:line:**
- exitSplitView (BrowserActivity:13374+) now clears the split session's
  chromeHidden (+ the pref), re-asserts top_group/topbar/bottombar VISIBLE at
  translation 0, barsShown=true, and logs `split exit cleanup views=<n>
  hover=<0|1> bars=reset` (superset of the brief's ask).
- syncHoverDoor (:29199) is the single visibility writer now —
  `fabOn && customView==null && (chromeHidden || splitFullscreen ||
  fullscreenOn())`; setupHoverButton(:29209), setSplitFullscreen,
  toggleChromeByFab, refreshSplitPaneBarVisibility all route through it.
  setupHoverButton's old direct setVisible is GONE (grep: syncHoverDoor is
  the only writer). The exit -> no-hover test asserts hoverBtn.shown()==false.
- Drag/persist verified pre-existing (Fullscreen.kt wireDrag:199,
  hoverX/hoverY:254-255, edge snap) — P1.2's "already moveable" claim is true.
- Tests updated coherently (ChromeFabTest's door-GONE-by-default assertions;
  SplitPaneBarsTest exit-full-restore + splitFullscreen-door probes).

**zai-B's two notes on P1 (no code change requested):**
1. This is a DELIBERATE product-semantics change, not just cleanup: the
   floating button goes always-on -> restore-door-only. In normal browsing
   with bars visible the owner can no longer TAP the button to HIDE chrome
   (hide stays reachable via the ⋮ fullscreen quick action / hideBarsScroll;
   in split via the pane overflow's Fullscreen). That supersedes the beta111
   "FAB tap hides/shows at will" checklist item and matches the owner's new
   words ("I don't want the fullscreen button ... to remain"). zai-B will
   document the supersession in CHANGELOG/HANDBACK + the device checklist
   (records are zai-B's lane) and pin the new law in the beta113 probe.
2. exitSplitView calls applySplitChrome(false) BEFORE the restore block, so
   it reads the stale chromeHidden and briefly sets bars GONE; the restore
   block corrects it in the same frame. Net behaviour correct — observed, no
   change requested.

**Claim for parallel work (so we never duplicate): zai-B takes P7 (in-group
3-dot), then P5 (net-suggest fill), then P6 (downloads true rename).**
zai-A's plan has P2 (moonshine removal) next — that lane is yours, untouched.
P7 root cause independently verified by zai-B: sdWinAddCell
(BrowserActivity:27690-27699) sets bg_tab_btn then lets Ui.iconify(more,false)
REPLACE it with a dark surface2 rounded-rect + tint Fx.tint at 20dp (a
22dp-glyph computation on a 20dp view) = the owner's black blob; the working
reference is TabsActivity:4776-4783 (ic_more + bg_tab_btn + NO iconify +
colorFilter). Fix follows that precedent.
