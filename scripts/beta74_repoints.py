#!/usr/bin/env python3
"""beta74_repoints.py — THE DATED RE-POINTS the ladder named (the
standing method: the run's drift caught by the ladder's own run, fixed
with dated notes; the LAW unchanged — only the pin's shape follows the
code). The drift: noteNetTally's signature gained the T2 tail-ring
args (reqBase + mainFrame) — the beta66/beta67-era pins on the 2-arg
form ('noteNetTally(WebView view, boolean blocked)' + the ';'-terminated
call forms) re-pointed to the 4-arg comma forms. The per-tab law each
pin asserts is UNCHANGED (the beta74 signature still keys by the view's
own tab; the ring rides the same monitor)."""
import sys

FILES = {
    "scripts/test_v1487.py": [
        ("""need('private void noteNetTally(WebView view, boolean blocked)' in BA
     and 'netTallyBlocked' not in BA,
     "the PER-TAB counters + the IO-safe note (beta67 dated re-point: "
     "the counters live on Tab, keyed by the view — the activity "
     "globals RETIRED)")""",
         """need('private void noteNetTally(WebView view, boolean blocked,' in BA
     and 'netTallyBlocked' not in BA,
     "the PER-TAB counters + the IO-safe note (beta67 dated re-point: "
     "the counters live on Tab, keyed by the view — the activity "
     "globals RETIRED; beta74 re-point: the signature gained the "
     "tail-ring args — the per-tab law unchanged)")"""),
        ("""need('devAllow(request); noteNetTally(view, false)' in BA,
     "the early-exit allows count per tab (adblock off / noAds / site "
     "disabled — beta67: the view-keyed note)")""",
         """need('devAllow(request); noteNetTally(view, false,' in BA,
     "the early-exit allows count per tab (adblock off / noAds / site "
     "disabled — beta67: the view-keyed note; beta74 re-point: the "
     "call rides the new ring args — the law unchanged)")"""),
        ("""need('if (rd == null) noteNetTally(view, false);' in BA
     and 'noteNetTally(view, true);' in BA,
     "the engine verdict counts both ways per tab (the pass and the "
     "refused — the tunnel-defer too)")""",
         """need('if (rd == null) noteNetTally(view, false,' in BA
     and 'noteNetTally(view, true,' in BA,
     "the engine verdict counts both ways per tab (the pass and the "
     "refused — the tunnel-defer too; beta74 re-point: the 4-arg "
     "comma forms — the per-tab law unchanged)")"""),
    ],
    "scripts/test_v1488.py": [
        ("""need('private void noteNetTally(WebView view, boolean blocked)' in BA,
     "the note is keyed by the view's own tab (IO-safe)")""",
         """need('private void noteNetTally(WebView view, boolean blocked,' in BA,
     "the note is keyed by the view's own tab (IO-safe; beta74 "
     "re-point: the signature gained the tail-ring args — the "
     "per-tab law unchanged)")"""),
        ("""need('noteNetTally(view, false);' in BA and 'noteNetTally(view, true);' in BA,
     "every verdict site counts per tab (allows + blocks)")""",
         """need('noteNetTally(view, false,' in BA and 'noteNetTally(view, true,' in BA,
     "every verdict site counts per tab (allows + blocks; beta74 "
     "re-point: the 4-arg comma forms — the law unchanged)")"""),
        ("""need('noteNetTally(view, true);\\n                    return FilterEngine.blockedResponse();' in BA
     or 'noteNetTally(view, true);' in BA.split('isAdultHost')[1][:400]
     if 'isAdultHost' in BA else False,
     "the adult-host block leg counts (a refused request the tally never saw)")""",
         """need(('noteNetTally(view, true, Fx.baseDomain(u.getHost()),'
      '\\n                            request.isForMainFrame());'
      '\\n                    return FilterEngine.blockedResponse();') in BA
     or 'noteNetTally(view, true,' in BA.split('isAdultHost')[2][:600]
     if 'isAdultHost' in BA else False,
     "the adult-host block leg counts (a refused request the tally "
     "never saw; beta74 re-point: the 4-arg comma form, the window "
     "re-anchored on the interceptor's own isAdultHost — the law "
     "unchanged)")"""),
    ],
    "scripts/recovery_probe_beta66.py": [
        ("""    need('private void noteNetTally(WebView view, boolean blocked)' in BA
         and '"net tally host="' in BA,
         "4 GREEN: the counters + the per-page tally line (beta67 "
         "dated re-point: the note is view-keyed — the per-tab law)")""",
         """    need('private void noteNetTally(WebView view, boolean blocked,' in BA
         and '"net tally host="' in BA,
         "4 GREEN: the counters + the per-page tally line (beta67 "
         "dated re-point: the note is view-keyed — the per-tab law; "
         "beta74 re-point: the signature gained the tail-ring args)")"""),
    ],
    "scripts/efficiency_probe_beta67.py": [
        ("""    need('private void noteNetTally(WebView view, boolean blocked)' in BA,
         "3 GREEN: the note is keyed by the view's own tab")""",
         """    need('private void noteNetTally(WebView view, boolean blocked,' in BA,
         "3 GREEN: the note is keyed by the view's own tab (beta74 "
         "re-point: the signature gained the tail-ring args)")"""),
        ("""    need('noteNetTally(view, true);' in BA and 'noteNetTally(view, false);' in BA,
         "3 GREEN: every verdict site counts (allows, blocks, the adult "
         "leg)")""",
         """    need('noteNetTally(view, true,' in BA and 'noteNetTally(view, false,' in BA,
         "3 GREEN: every verdict site counts (allows, blocks, the adult "
         "leg; beta74 re-point: the 4-arg comma forms — the law "
         "unchanged)")"""),
    ],
}


def main():
    for path, pairs in FILES.items():
        s = open(path, encoding="utf8").read()
        changed = 0
        for old, new in pairs:
            if old in s and new not in s:
                s = s.replace(old, new, 1)
                changed += 1
        open(path, "w", encoding="utf8").write(s)
        print("re-pointed %d pin(s) in %s" % (changed, path))


if __name__ == "__main__":
    main()
