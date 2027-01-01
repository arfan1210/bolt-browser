#!/usr/bin/env python3
"""instant_load_probe_beta117.py — v1.4.37-beta112 (SPLIT-CHROME + VOICE-TRUTH).

RED->GREEN instrument for the beta112 round. RED on the published beta111
head (tag v1.4.37-beta111 -> 83eee0d6, vc258); GREEN on the fixed tree.

qwen owns the HARD-CORE sections:
  P1 — TinyASR single utterance (additive v10 finish, stale-partial kill,
       dedupe belt on EVERY deliver door incl. the bestLiveSaid fallback).
  P7 — online voice verdict (consent + honesty; filled by qwen).
zai owns P2–P6 (voice-sheet layout, quick-search, split-entry picker, split
chrome container hide + exit cleanup, recreation trigger) — those sections
are stubbed here for zai to fill (they do not fail until zai wires them).

The P1 mirror feeds the EXACT event shape that produced the owner's
`voice tinyasr finish mode=reset commits=43 words=0` + `result=committed
src=live len=89` (the doubled sentence) and asserts ONE sentence.

Usage: instant_load_probe_beta117.py [TREE]
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TREE = sys.argv[1] if len(sys.argv) > 1 else ROOT
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok:   " + what)


def rd(p):
    try:
        with open(os.path.join(TREE, p), encoding="utf8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def _slice(text, a, b, n=40000):
    if a not in text:
        return ""
    t = text.split(a, 1)[1]
    if b and b in t:
        t = t.split(b, 1)[0]
    return t[:n]


VS = rd("app/src/main/java/com/bolt/browser/util/VoiceSearch.kt")
TK = rd("app/src/main/java/com/bolt/browser/util/TinyAsr.kt")


# --------------------------------------------------------------- the mirror
def words_text(words):
    if isinstance(words, str):
        return words
    out = []
    for w in words or []:
        t = (w or {}).get("text", "")
        if not t:
            continue
        if out and (w or {}).get("join"):
            out[-1] += t
        else:
            out.append(t)
    return " ".join(out)


def parse_events(json_str):
    commits, replace, partial = [], None, ""
    eou = partial_events = 0
    try:
        arr = json.loads(json_str) if json_str else []
    except Exception:
        arr = []
    for o in arr:
        t = o.get("type", "")
        if t == "commit":
            s = words_text(o.get("words"))
            if s:
                commits.append(s)
        elif t == "replace":
            replace = words_text(o.get("words"))
        elif t == "partial":
            partial_events += 1
            op, ta = words_text(o.get("open")), words_text(o.get("tail"))
            partial = ta if not op else (op if not ta else op + " " + ta)
        elif t == "eou":
            eou += 1
    return {"commit": " ".join(commits), "partial": partial,
            "replace": replace, "eou": eou, "partialEvents": partial_events}


def word_count(text):
    t = (text or "").strip()
    return len([x for x in t.split() if x]) if t else 0


def norm_tok(s):
    return "".join(c for c in s.lower() if c.isalnum())


def dedupe_halves(text):
    """Mirror of TinyAsr.dedupeHalves (30% belt + beta112 prefix rule)."""
    t = (text or "").strip()
    if not t:
        return None
    words = [x for x in t.split() if x]
    n = len(words)
    if n < 6:
        return None
    for cut in (n // 2, (n + 1) // 2):
        other = n - cut
        if cut < 3 or other < 3 or abs(cut - other) > 2:
            continue
        a, b = words[:cut], words[cut:]
        an = [norm_tok(x) for x in a if norm_tok(x)]
        bn = [norm_tok(x) for x in b if norm_tok(x)]
        if len(an) < 3 or len(bn) < 3:
            continue
        denom = max(len(an), len(bn))
        dp = list(range(len(bn) + 1))
        for i in range(1, len(an) + 1):
            prev = dp[0]
            dp[0] = i
            for j in range(1, len(bn) + 1):
                tmp = dp[j]
                cost = 0 if an[i - 1] == bn[j - 1] else 1
                dp[j] = min(dp[j] + 1, dp[j - 1] + 1, prev + cost)
                prev = tmp
        if dp[len(bn)] * 10 <= denom * 3:
            sa, sb = " ".join(a), " ".join(b)
            return sb if len(sb) > len(sa) else sa
        if (len(an) >= 4 and len(bn) >= 4
                and an[0] == bn[0] and an[1] == bn[1]
                and an[2] == bn[2] and an[3] == bn[3]
                and dp[len(bn)] * 5 <= denom * 2):
            sa, sb = " ".join(a), " ".join(b)
            return sb if len(sb) > len(sa) else sa
    return None


class LiveMirror:
    """Mirror of VoiceSearch applyTinyEvents + buildTinyLive (beta112)."""

    def __init__(self):
        self.committed = ""
        self.partial = ""

    def apply(self, ev):
        if ev["commit"].strip():
            self.committed = (self.committed + " " + ev["commit"]).strip()
        if ev["replace"] is not None:
            self.committed = ev["replace"]
        if ev["partialEvents"] > 0:
            self.partial = ev["partial"]
        elif ev["commit"].strip() or ev["replace"] is not None:
            self.partial = ""

    def live(self):
        c, p = self.committed.strip(), self.partial.strip()
        if not c:
            return p
        if not p:
            return c
        return c + " " + p


def deliver_belt(said):
    """Mirror of VoiceSearch.deliver()'s beta112 dedupe door."""
    out = (said or "").strip()
    dd = dedupe_halves(out)
    return dd if dd is not None else out


def w(words):
    return [{"text": x} for x in words.split()]


def main():
    print("P1. TINYASR SINGLE UTTERANCE (qwen) — additive v10 finish + "
          "stale-partial kill + dedupe on every deliver door")
    _fin = _slice(VS, "TinyAsr.Engine.finish(session)", "voice engine=tinyasr stream=1")
    need("val streamed = tinyCommitted.length" in _fin
         and "applyTinyEvents(ev)" in _fin
         and "tinyCommitted.setLength(0)" not in _fin,
         "P1.1 finish is ADDITIVE — no reset of the streamed commits "
         "(v10: commit appends; replace only with tinypar, never loaded)")
    need("if (ev.partialEvents > 0) {\n                tinyPartial = ev.partial" in VS,
         "P1.2 stale-partial kill — the partial is assigned unconditionally "
         "when the batch carries partial events (an empty partial clears it)")
    _del = _slice(VS, "private fun deliver(said: String, src: String)", "close()")
    need("TinyAsr.dedupeHalves(out)" in _del and '"voice dedupe fired=1 src="' in VS,
         "P1.3 the dedupe belt runs in deliver() — EVERY lane incl. the "
         "bestLiveSaid fallback")
    need("dp[bn.size] * 5 <= denom * 2" in TK and "dp[bn.size] * 10 <= denom * 3" in TK,
         "P1.4 the prefix-anchored mis-hear rule is ADDITIVE (the 30% belt kept)")
    need("fun eventShape" in TK and '" raw=" + TinyAsr.eventShape(json)' in VS,
         "P1.5 text-stripped finish event-shape diag (privacy: no transcript text)")

    print("P1-M. THE OWNER'S EXACT commits=43/words=0 SEQUENCE -> ONE sentence")
    # The sentence froze during streaming (eou head at the pause): the
    # commits carry it, an empty partial clears the live tail, finish=[].
    rubik = "What is the fastest way to solve a Rubik's cube"
    m = LiveMirror()
    m.apply(parse_events(json.dumps(
        [{"type": "partial", "open": w("What is the fastest"), "tail": w("way")}])))
    m.apply(parse_events(json.dumps(
        [{"type": "partial", "open": w("What is the fastest way to solve"),
          "tail": w("a Rubik's cube")}])))
    preview_before = m.live()
    m.apply(parse_events(json.dumps([{"type": "commit", "words": w(rubik)}])))
    m.apply(parse_events(json.dumps([{"type": "partial", "open": [], "tail": []}])))
    m.apply(parse_events(json.dumps([{"type": "eou", "at": 3.1, "p": 0.93}])))
    live_after_commit = m.live()
    streamed_chars = len(m.committed)
    # finish: nothing left open -> [] (the owner's words=0 under the reset)
    m.apply(parse_events("[]"))
    final = m.live().strip()
    final = deliver_belt(final)
    print("      streamedChars=%d previewBefore=%r liveAfterCommit=%r final=%r"
          % (streamed_chars, preview_before, live_after_commit, final))
    need(word_count(live_after_commit) == 10,
         "P1.6 the LIVE preview after the commit is ONE sentence (10 words, "
         "got %d) — never committed+stale-partial doubled" % word_count(live_after_commit))
    need(final == rubik and word_count(final) == 10,
         "P1.7 finish-empty keeps the streamed sentence ONCE (10 words, got %d)"
         % word_count(final))
    need(dedupe_halves(final) is None,
         "P1.8 a single utterance does not trip the belt")

    # The fallback path: bestLiveSaid was the doubled 89-char string; the
    # deliver() belt must collapse it even though finalText was blank.
    doubled = ("What is the fastestry to solve Ruby's cube? "
               "What is the fastestry to solve a rubbery ski?")
    need(len(doubled) == 89,
         "P1.9 the owner's delivered string is 89 chars (got %d)" % len(doubled))
    collapsed = deliver_belt(doubled)
    need(collapsed != doubled and 7 <= word_count(collapsed) <= 9,
         "P1.10 the deliver() belt collapses the doubled fallback to one "
         "half (got %d words: %r)" % (word_count(collapsed), collapsed))
    # two distinct sentences are never collapsed
    two = "open the settings app today and check the storage page for the cache"
    need(deliver_belt(two) == two,
         "P1.11 distinct sentences pass the belt untouched")

    SI = rd("app/src/main/java/com/bolt/browser/ui/SettingsItemsActivity.java")
    UIJ = rd("app/src/main/java/com/bolt/browser/util/Ui.java")
    print("P7. ONLINE VOICE VERDICT (honest-fail — zai took the item over)")
    need('"System speech (the phone\'s own service)' in SI
         and 'Ui.badge(this, "System")' in SI
         and 'Ui.badge(this, "Online")' not in SI,
         "P7.1 the voice-sheet tier says what it IS (the phone's own service); "
         "the dead Online badge is retired")
    need("Why no online engine" in SI
         and "Web Speech API does not exist in WebView" in SI,
         "P7.2 the sheet carries the online verdict (no keyless cloud STT exists)")
    need('"voice sys fail sheet=1 reason="' in VS
         and '"System speech unavailable"' in VS
         and '"Open local engines"' in VS
         and '"pick", "voice_models"' in VS,
         "P7.3 a dead system lane fails ACTIONABLY: the notice sheet names "
         "the missing service + offers the local engines one tap away")
    need('Ui.noticeSheet(a, "Use the system speech service?"' in VS
         and '"voiceSysConsent"' in VS
         and "if (!Prefs.get(a).b(\"voiceSysConsent\", false))" in VS,
         "P7.4 the consent gate stays opt-in, never default (honest wording)")
    need("System (online)" not in SI and '"System (online) · 0 MB"' not in VS,
         "P7.5 no fake online label survives anywhere in the tier's UI")
    _vd = rd("scripts/v1437b112/online_voice_verdict.md")
    need("No honest keyless free cloud STT lane ships today" in _vd
         and "Puter.js" in _vd and "Web Speech API" in _vd,
         "P7.6 the research dossier is in the repo (candidates + reasons)")

    # ============================================================ zai P2-P6
    print("P2. THE VOICE-SHEET ENGINE ROWS (zai — owner e)")
    _svm = _slice(SI, "void showVoiceModels() {", "private void clearDataDialog() {")
    need("public static LinearLayout sheetBlock(Context c)" in UIJ,
         "P2.1 Ui.sheetBlock — the shared multi-line settings container")
    need(_svm.count("com.bolt.browser.util.Ui.sheetBlock(this)") >= 2,   # v1.4.37-beta113 (P2): TinyASR + System only
         "P2.2 every engine row rides the shared vertical block (>=2 sites)")
    need(_svm.count("com.bolt.browser.util.Ui.sheetRow(this)") >= 2   # v1.4.37-beta113 (P2): 2 label lines + 1 action line
         and _svm.count('Ui.badge(this, "Local")') >= 1
         and _svm.count('Ui.badge(this, "System")') >= 1,   # P7's honest badge; P2: TinyASR + System only
         "P2.3 the house style holds: label/badge lines + action lines are sheetRows with badges")
    need("lab.setMaxLines(2)" in _svm and "lab.setEllipsize" in _svm
         and "new LinearLayout.LayoutParams(0, -2, 1f)" in _svm,
         "P2.4 the label is the weighted child of ITS OWN line and ellipsizes "
         "(never the beta111 ~1ch vertical wrap)")
    # v1.4.37-beta117 re-point (2027-01-01, zai-2 P3.3): the owner's Image A
    # order — "Downlo ad" wrapped MID-WORD in the third-width slot — supersedes
    # the equal-thirds law: the slots are WRAP_CONTENT + single-line (no label
    # starves and none wraps mid-word).
    need("private LinearLayout.LayoutParams voiceBtnSlot()" in SI
         and "new LinearLayout.LayoutParams(-2, -2)" in _slice(
             SI, "private LinearLayout.LayoutParams voiceBtnSlot()", "v1.4.37-beta107 (P1.2)"),
         "P2.5 the action buttons size to content (the beta117 no-wrap law)")
    need("tlab.setMaxLines(2)" in _svm,
         "P2.6 the TinyASR engine row carries the same two-line card law")

    print("P3. THE REAL QUICK-SETTINGS SEARCH (zai — owner f)")
    SH = rd("app/src/main/java/com/bolt/browser/ui/SettingsHomeActivity.java")
    BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
    _qs = _slice(BA, "(1) SEARCH field", "(2) BOLT × WORKSPACES")
    need("public interface Sink" in SH and "static List<Entry> buildIndexFor(Context c, Sink sink)" in SH,
         "P3.1 the settings index is SHARED (the Sink + the shared builder)")
    need("Ui.launchSatellite(BrowserActivity.this,\n                                SettingsHomeActivity.class);" not in _qs
         and "final EditText shEt = new EditText(this);" in _qs
         and 'shEt.setHint(getString(R.string.settings_search_hint))' in _qs,
         "P3.2 the fake tap-through field is dead — a REAL EditText rides the QS sheet")
    need("SettingsHomeActivity.buildIndexFor(this, qsSettingsSink())" in _qs,
         "P3.3 the QS sheet searches the SAME shared index (one index, two consumers; "
         "81 entries at beta112, 82 since the beta114 hold-for-dark-fixes entry)")
    need('com.bolt.browser.util.Diag.log(this, "quick search len="' in _qs
         and '" results=" + found' in _qs and '" shown=" + shown' in _qs,
         "P3.4 the diag: quick search len=<n> results=<m> shown=<s> (privacy — never the query text)")
    need("private static final int QS_SEARCH_ROW_CAP = 8" in BA
         and "protected View qsSearchResultRow(final SettingsHomeActivity.Entry e)" in BA,
         "P3.5 the bounded results column + the shared row builder")
    need("protected SettingsHomeActivity.Sink qsSettingsSink()" in BA
         and 'deep("privacy", getString(R.string.adblock_master))' in BA,
         "P3.6 the QS sink answers every door (surface cards land on honest rows)")

    print("P4. THE SPLIT ENTRY PICKER (zai — owner d)")
    need("protected static final int REQ_SPLIT_ENTER = 1043;" in BA
         and 'i.putExtra("pick_enter", true);' in BA,
         "P4.1 the split ENTER rides a dedicated result + the entry flag")
    need("protected void enterSplitViaPicker()" in BA
         and "enterSplitViaPicker()" in BA.split("rows.add(row(R.drawable.ic_bars")[1][:1200],
         "P4.2 the menu door opens the picker (the auto new-tab enter is retired)")
    need("protected void enterSplitWithTab(Tab bot)" in BA
         and "a failed mount must NOT close it" in BA,
         "P4.3 the picked tab mounts below the current one and is NEVER closed")
    need('getBooleanExtra("new_blank", false)' in BA
         and '"split enter pick=menu second=new"' in BA,
         "P4.4 the explicit New blank tab marker answers through the legacy fresh-tab enter")
    need('"split enter pick=menu second=" + tid' in BA,
         "P4.5 the diag: split enter pick=menu second=<tid|new|top noop|stale>")
    TABS = rd("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
    need("out.putExtra(\"new_blank\", true)" in TABS
         and "Pick the 2nd split tab" in TABS,
         "P4.6 the tabs deck answers in entry mode (the dock's New tab = New blank tab)")

    print("P5. THE SPLIT CHROME (zai — owner a,b,c,g)")
    need("private void applyPaneBarInset(View v, boolean topPane)" in BA
         and "private boolean paneBarShown()" in BA
         and "private void syncPaneBarInsets()" in BA,
         "P5.1 the bar-inset law has a single owner (hide -> the page fills the pane)")
    need("syncPaneBarInsets();" in _slice(BA, "protected void refreshSplitPaneBarVisibility()",
                                          "v1.4.37-beta110 (P2.2)"),
         "P5.2 hiding the pane bars collapses the web insets in the same pass (the black bar dies)")
    need("android.view.Gravity.BOTTOM" in _slice(BA, "splitBotPane.addView(buildSplitPaneBar(true)",
                                                 "PressFx.reserve(splitTopBar)"),
         "P5.3 the bottom pane's bar anchors at the screen bottom (the bottom tab bar)")
    # v1.4.37-beta115 re-point (zai-B, the P3 audit): the stock PopupMenu
    # RETIRED onto the house choice sheet (the same LAW — the bottom pane's
    # overflow carries Settings + the Dark/Light door, <=2 taps — on the
    # house rows now; the audit's 17 retirement sites).
    need('opts.add("Settings");' in BA and 'opts.add("Dark / light toggle");' in BA
         and "protected void splitFlipTheme()" in BA
         and 'Ui.choiceSheet(this, botPane ? "Bottom pane menu"' in BA,
         "P5.4 the bottom bar's overflow carries Settings + the Dark/Light door (<=2 taps, the house choice sheet since beta115)")
    need("private int resetPaneMargins(FrameLayout pane)" in BA
         and '"split exit cleanup views=" + cleaned' in BA,
         "P5.5 exit cleanup resets the pane insets + the diag names it")
    need("resetPaneMargins(top); } catch (Throwable ignored) {}\n        try { resetPaneMargins(bot);" in BA
         or _slice(BA, "showTab(idx, false);", "if (tTop.isHome").count("resetPaneMargins") >= 2,
         "P5.6 the remount arm resets the insets BEFORE the ordinary single-pane pass")
    need('"Fullscreen uses notch area"' not in BA.split("case \"fullscreen\":")[1][:900]
         and "setSplitFullscreen(!splitFullscreen, \"pane\")" in BA,
         "P5.7 split fullscreen stays the pane-overflow door (both pane bars + grip hide)")

    print("P6. THE RECREATION TRIGGER (zai — the owner's gen=0->2 corpse)")
    _theme = _slice(BA, 'case "theme": {', 'case "anim": {')
    need("int prev = prefs.i(\"theme\", 1);" in _theme
         and "if (w == prev) { showQuickSettings(); return; }" in _theme,
         "P6.1 a VALUE-EQUAL theme re-pick never bumps skinGen (the no-change recreate dies)")
    _fs = _slice(BA, "protected void toggleFullscreenMode() {", "Fx.toast(this, now ?")
    need("skinGen" not in _fs,
         "P6.2 the fullscreen toggle's DEAD skinGen bump is removed (the live apply owns the window)")

    if FAILS:
        print("\nRED %d — the beta112 probe fails" % len(FAILS))
        sys.exit(1)
    print("\nALL GREEN — the beta112 contract holds (P1 + P2-P6 + P7)")


if __name__ == "__main__":
    main()