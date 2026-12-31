# zai-B progress — v1.4.37-beta114 (THE VOICE-OVERLAY FINISH + SIZE-DIET ROUND)

Base verified 2027-01-01 (zai-B): wip/v1437 head 06318462 = beta113 vc260
PUBLISHED (tag -> 32c3ca45, CI 53027816569, APK 2,925,627 B, records commit
follows the tag). Branch freebuff/b114 read at 26e39eda (zai-A's P1 + P4 +
heartbeat). Independent verification of zai-A's brief-vs-tree findings
rides the review pass below.

## MY LANES (from the owner's split + the additional ask)

1. THE ADDITIONAL TASK (owner, THIS prompt only — zai-A's brief does not
   carry it): "add the option turn off hold elements for dark fixes with
   default being turned off as keeping it on it interferes when I try to
   copy texts, instead of the text being selected I get the pop up for
   dark fixes. Add option in appearance or something."
   TREE TRUTH (independently verified): the hold door is
   BrowserActivity.showElementDarkSheet — exactly TWO call sites:
   (1) ~:23633 the bare-element long-press law (beta31 P2): dark-ON host +
   own-text < 4 chars -> the DARK PICKER replaces the native selection
   path (the owner's copy-blocker — a text-bearing WRAPPER resolves with
   empty own text and steals the long-press);
   (2) ~:23930 the link sheet's additive "Dark: fix this element" row
   (beta32 P6).
   PLAN: one pref darkFixHold DEFAULT FALSE; BOTH hold doors gated on it
   (the menu's "Edit all dark fixes" editor is NOT hold-triggered — it
   stays); a switch row in Appearance's "Dark web pages" section; a
   buildIndexFor entry (the Per-site dark overrides precedent — the
   index count 81 -> 82, every 81 comment dated, the >=81 assertion
   grows); the honest diag reason=hold-off when the pref blocks the
   picker; a Robolectric test pinning default-off + the gate.
2. P6 storage diet (during-use <= 50 MB without the model; honest
   with-model math).
3. P7 APK size diet (retired-moonshine asset strip + shrinkResources;
   target <= ~2.6 MB, law < 3,000,000 B).
4. THE VERSION CEREMONY 261/beta114 + the SOLE publish (L1) at the end.
   NOT MINE: the overlay rebuild (zai-A) — I review it.

## Log
- 2027-01-01 (zai-B) @ 26e39eda: base verified, branch read, this plan.
  Next: the P1/P4 review pass, then the hold-elements task.
