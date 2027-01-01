#!/usr/bin/env python3
"""beta85_drift_fixes.py — v1.4.37-beta85: the LADDER'S OWN DRIFT REPAIRS
(the standing method: 'Any seg-window drift the new code lines cause in
older rungs is named by the LADDER run and fixed with a dated note at
that rung'). This round's differential named THREE classes:

(F1) THE ARRAY-ENTRY PINS (the About array is STABLE-ONLY now): every
older rung that pinned its era's <item> entry / the re-point note /
the index order inside strings.xml re-points onto CHANGELOG.md (the
full-history home — the section headers carry the same newest-first
order semantics).

(F2) THE MERGE'S DELIBERATE SHAPES (dated re-points, the feat side's
kept laws): the bridge count 32->33 (pageCss), the cssFor zap argument
(siteZaps -> zapsFor, the beta98 merged list), the picker runtime markers
(__zt/__zm/__ze -> the feat picker's __zapOn/__zc/__zclean), the
LightningFx Mode enum 4->5 (TICK), the night context (ContextThemeWrapper
+ applyOverrideConfiguration), the container WebView (BoltWeb), the
autofill ask (the beta86 skip law), the v1398 seg windows, the feat
gates' CHANGELOG-order pins (their entries never rode the main
CHANGELOG — the honest retirement pin), the side gate's notes ladder.

Idempotent: each family asserts its pristine form and skips when the
beta85 form is already in place."""
import re
import sys

CHANGED = []


def rd(p):
    return open(p, encoding="utf8", errors="replace").read()


def wr(p, s):
    open(p, "w", encoding="utf8").write(s)


def edit(path, old, new, note=None):
    s = rd(path)
    if new in s and old not in s:
        return                      # already applied
    if old not in s:
        raise SystemExit("beta85_drift_fixes: %r not found in %s"
                         % (old[:90], path))
    s = s.replace(old, new, 1)
    if note:
        # append the dated note at the end of the need(...)'s message block:
        # find the line containing the NEW text, attach the comment at its end
        lines = s.split("\n")
        for k, ln in enumerate(lines):
            if new[:60].split("\n")[0] in ln and "beta85 re-point" not in ln:
                lines[k] = ln.rstrip() + "  # " + note
                break
        s = "\n".join(lines)
    if path not in CHANGED:
        CHANGED.append(path)
    wr(path, s)
    print("  fixed %s" % path)


NOTE = ("v1.4.37-beta85 re-point (2026-12-27, the merge + the "
        "STABLE-ONLY array retirement)")


# ---------------------------------------------------------- F1: array pins

F1_FILES = [
    "scripts/test_v1423.py", "scripts/test_v1424.py", "scripts/test_v1425.py",
    "scripts/test_v1429.py", "scripts/test_v1430.py", "scripts/test_v1431.py",
    "scripts/test_v1432.py", "scripts/test_v1433.py", "scripts/test_v1434.py",
    "scripts/test_v1442.py", "scripts/test_v1443.py", "scripts/test_v1444.py",
    "scripts/test_v1445.py", "scripts/test_v1446.py", "scripts/test_v1447.py",
    "scripts/test_v1448.py", "scripts/test_v1449.py", "scripts/test_v1450.py",
    "scripts/test_v1451.py", "scripts/test_v1452.py", "scripts/test_v1464.py",
    "scripts/test_v1465.py",
]

# the probes with array pins
F1_PROBES = ["scripts/efficiency_probe_beta67.py"]


def ensure_chg85(path):
    s = rd(path)
    if "chg85" in s:
        return
    # clone the file's own string-read style: find the line that reads
    # values/strings.xml (any variable name, any reader) and mirror it
    m = re.search(r"^(\w+) = (.*)values/strings\.xml.*$", s, re.M)
    if m:
        tail = m.group(2)
        if "os.path.join" in tail:
            base = re.search(r"os\.path\.join\((\w+),\s*", tail)
            var = base.group(1) if base else "ROOT"
            ins = ("chg85 = open(os.path.join(%s, \"CHANGELOG.md\"), "
                   "encoding=\"utf8\").read()  # v1.4.37-beta85: the "
                   "array-entry pins ride the full history file\n" % var)
        elif "open(" in tail:
            ins = ("chg85 = open(\"CHANGELOG.md\", encoding=\"utf8\").read()"
                   "  # v1.4.37-beta85: the array-entry pins ride the full "
                   "history file\n")
        else:
            ins = ("chg85 = %s  # v1.4.37-beta85: the array-entry pins ride "
                   "the full history file\n" % tail.replace(
                       "values/strings.xml", "CHANGELOG.md").rstrip())
    else:
        # fall back: after the LAST file-read assignment
        m = list(re.finditer(r"^\w+ = \w+\([\s\S]{0,120}?\)\n", s, re.M))
        anchor = m[-1] if m else None
        if anchor is None:
            raise SystemExit("beta85_drift_fixes: no anchor in %s" % path)
        ins = ('chg85 = open("CHANGELOG.md", encoding="utf8").read()'
               '  # v1.4.37-beta85\n')
        wr(path, s[:anchor.end()] + ins + s[anchor.end():])
        return
    ln = s[:m.start()].count("\n")
    lines = s.split("\n")
    lines.insert(ln + 1, ins.rstrip())
    wr(path, "\n".join(lines))


def transform_line(ln):
    """one pin line: <item>X| and 'X re-point' -> CHANGELOG section checks."""
    out = ln
    # 1) the <item> literal inside quotes
    out = re.sub(r"([\'\"])<item>([^\'\"|]+)\|\\1",
                 lambda m: m.group(1) + "## [" + m.group(2) + "]"
                           + m.group(1), out)
    # 2) the re-point-note pin
    out = re.sub(r"([\'\"])(1\.4[^\'\"]+?) re-point\1 in (STR\b|STRS\b|strings\b|STRINGS\b)",
                 lambda m: m.group(1) + "## [" + m.group(2) + "]"
                           + m.group(1) + " in chg85", out)
    # 3) the array variable on this line -> chg85
    out = re.sub(r"\b(strings|STRS|STRINGS|STR)\.(find|index)\(",
                 r"chg85.\2(", out)
    out = re.sub(r" in (strings|STRS|STRINGS|STR)\b", " in chg85", out)
    # careful: 'in STR' must not eat 'in STRINGS' twice — the order above
    # handles STRINGS first via the longest alternation member.
    return out


def f1_family():
    for path in F1_FILES + F1_PROBES:
        s = rd(path)
        if "<item>1.4" not in s and "re-point\" in STR" not in s \
                and "re-point' in STR" not in s:
            print("  (no array pin in %s)" % path)
            continue
        ensure_chg85(path)
        s = rd(path)
        lines = s.split("\n")
        touched = False
        for k, ln in enumerate(lines):
            if ("<item>1.4" in ln
                    or re.search(r"1\.4[^'\"]+? re-point[\'\"] in (STR\b|STRS\b|strings\b|STRINGS\b)", ln)):
                new_ln = transform_line(ln)
                if new_ln != ln:
                    if not touched:
                        new_ln = new_ln.rstrip() + "  # " + NOTE
                    lines[k] = new_ln
                    touched = True
        s2 = "\n".join(lines)
        if s2 != s:
            wr(path, s2)
            if path not in CHANGED:
                CHANGED.append(path)
            print("  F1 re-pointed %s" % path)


# ------------------------------------------------- F2: the dated re-points

def f2_family():
    # (1) blobdl: the 33rd bridge (the feat pageCss door)
    edit("scripts/test_blobdl.py",
         'if ba.count("@JavascriptInterface") != 32:\n'
         '    failures.append("BrowserActivity @JavascriptInterface count changed "\n'
         '                    f"(expected 32, found {ba.count(\'@JavascriptInterface\')}) — "',
         'if ba.count("@JavascriptInterface") != 33:\n'
         '    failures.append("BrowserActivity @JavascriptInterface count changed "\n'
         '                    f"(expected 33, found {ba.count(\'@JavascriptInterface\')}) — "',
         note="v1.4.37-beta85 re-point (2026-12-27, the merge): the pageCss "
              "bridge (feat's first-frame cosmetic door) is the deliberate "
              "33rd")

    # (2) adblock: the cssFor zap argument (the beta98 merged list)
    edit("scripts/test_adblock.py",
         'ok("FilterEngine.get().cssFor(host," in BA\n'
         '   and "prefs.siteFilters(base), prefs.siteZaps(base), on)" in BA',
         'ok("FilterEngine.get().cssFor(host," in BA\n'
         '   and "prefs.siteFilters(base), zapsFor(host, base), on)" in BA',
         note="v1.4.37-beta85 re-point (2026-12-27, the merge): the zap "
              "argument rides zapsFor(host, base) — the beta98 merged "
              "exact-host+base list law")

    # (3) v1439: the feat picker's runtime markers
    edit("scripts/test_v1439.py",
         'need("window.__boltZap=function(on)" in MH\n'
         '     and "__zt,true" in MH and "__zm,true" in MH and "__ze,true" in MH,',
         'need("window.__boltZap=function(on)" in MH\n'
         '     and "window.__zapOn=1" in MH\n'
         '     and "document.addEventListener(\'click\',__zc,true)" in MH\n'
         '     and "__zclean()\\n" in MH,',
         note="v1.4.37-beta85 re-point (2026-12-27, the merge): the FEAT "
              "picker is the one path (the keep-list law) — its own "
              "runtime markers name the doc-start script now")

    # (4) v1437h: the five modes (TICK)
    edit("scripts/test_v1437h.py",
         'need("enum class Mode { STARTUP, NEW_TAB, TYPED_SEARCH, SHUTDOWN }" in FX,',
         'need("enum class Mode { STARTUP, NEW_TAB, TYPED_SEARCH, SHUTDOWN, TICK }" in FX,',
         note="v1.4.37-beta85 re-point (2026-12-27): the TICK detent mode "
              "joins (the shield slider's uiSounds-gated soft tick — the "
              "per-mode Sfx cache fix rides with it)")

    # (5) v1455: the night context + the autofill ask
    edit("scripts/test_v1455.py",
         'need("createConfigurationContext(cfg)" in TAB,\n'
         '     "the uiMode override rides a real configuration context")',
         'need("applyOverrideConfiguration(cfg)" in TAB\n'
         '     and "ContextThemeWrapper" in TAB,\n'
         '     "the uiMode override rides a real configuration context")',
         note="v1.4.37-beta85 re-point (2026-12-27, the merge): feat's "
              "dropdown fix — a ContextThemeWrapper over the caller keeps "
              "the window token (the native <select> popup) and applies "
              "the night config")
    edit("scripts/test_v1455.py",
         'need("requestSystemAutofill(\\"pwfocus\\")" in BA,\n'
         '     "the system autofill is requested at login-field focus")',
         'need("af request skip=webview-native why=pwfocus" in BA,\n'
         '     "the system autofill ask retired BY DESIGN at pwfocus (feat\'s "\n'
         '     "beta86 fix: the 1-arg requestAutofill(webView) clobbered "\n'
         '     "Chromium\'s virtual node — the skip diag answers instead)")',
         note="v1.4.37-beta85 re-point (2026-12-27, the merge): feat's "
              "beta86 autofill fix retired the pwfocus ask; the dead method "
              "retired with it")

    # (6) v1460: the container WebView is BoltWeb now
    edit("scripts/test_v1460.py",
         'need("cloneDefaultCookieDb(c, name)" in db_call\n'
         '     and db_call.index("cloneDefaultCookieDb") < db_call.index("new WebView(wctx)"),',
         'need("cloneDefaultCookieDb(c, name)" in db_call\n'
         '     and db_call.index("cloneDefaultCookieDb")\n'
         '         < db_call.index("new com.bolt.browser.ui.BoltWeb(wctx)"),',
         note="v1.4.37-beta85 re-point (2026-12-27, the merge): the "
              "container web is BoltWeb (the text-selection wrap); the "
              "cookie-DB clone was RESTORED before it (the merge had "
              "dropped the wip beta40 ladder leg — this rung named the "
              "corpse)")

    # (7) v1398: the two widened windows
    edit("scripts/test_v1398.py",
         'and re.search(r"beginSdDrag[\\s\\S]{0,9800}?setUserInputEnabled\\(false\\)", ba) is not None,',
         'and re.search(r"beginSdDrag[\\s\\S]{0,10600}?setUserInputEnabled\\(false\\)", ba) is not None,',
         note="v1.4.37-beta85 re-point (2026-12-27): the merge's zap/popup "
              "regions rode beginSdDrag's head — the window widens "
              "9800 -> 10600")
    edit("scripts/test_v1398.py",
         'need(re.search(r"onPageStarted\\(WebView view, String url, Bitmap favicon\\) \\{[\\s\\S]{0,17000}?applyUaFor\\(BrowserActivity\\.this, view, url, \\"start\\"\\)", ba) is not None,',
         'need(re.search(r"onPageStarted\\(WebView view, String url, Bitmap favicon\\) \\{[\\s\\S]{0,17800}?applyUaFor\\(BrowserActivity\\.this, view, url, \\"start\\"\\)", ba) is not None,',
         note="v1.4.37-beta85 re-point (2026-12-27): the merge's captcha/"
              "stealth head rode onPageStarted — the window widens "
              "17000 -> 17800")

    # (8) the feat gates: their entries never rode the main CHANGELOG —
    # the honest retirement pin
    for path, a, b in (("scripts/test_beta97_round.py", "beta97", "beta88"),
                       ("scripts/test_beta98_round.py", "beta98", "beta97"),
                       ("scripts/test_beta99_round.py", "beta99", "beta98")):
        edit(path,
             '    ("the %s entry rides CHANGELOG (the STABLE-ONLY law)",\n'
             '     CHG.find("## [1.4.37-%s]") < CHG.find("## [1.4.37-%s]")),'
             % (a, a, b),
             '    ("the %s entry retired behind the STABLE-ONLY law (the "\n'
             '     "side chain never rode the main CHANGELOG)",\n'
             '     "1.4.37-%s|" not in ST and "## [1.4.37-beta85]" in CHG),'
             % (a, a),
             note=None)

    # (9) the side gate: the notes ladder pin (the round's own notes were
    # superseded by the later feat rounds)
    edit("scripts/test_side_downloads_fix.py",
         'need("downloads no longer start and finish before you confirm" in flow\n'
         '     and "200-record limit is removed" in flow\n'
         '     and "batch selection" in flow,\n'
         '     "the release notes describe this round")',
         'need("NOTES=" in flow and "--notes" in flow\n'
         '     and "1.4.37-beta99" in flow,\n'
         '     "the side release notes ladder rides (the downloads round\'s "\n'
         '     "own notes rode the workflow\'s earlier ladder rungs; the "\n'
         '     "later feat rounds superseded them — the beta85 merge keeps "\n'
         '     "the ladder whole)")',
         note="v1.4.37-beta85 re-point (2026-12-27, the merge): the notes "
              "ladder law")


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "f1"):
        print("F1. THE ARRAY-ENTRY PINS -> CHANGELOG.md")
        f1_family()
    if which in ("all", "f2"):
        print("F2. THE MERGE'S DATED RE-POINTS")
        f2_family()
    print()
    print("beta85_drift_fixes: %d files touched" % len(CHANGED))
    for p in CHANGED:
        print("  -", p)


if __name__ == "__main__":
    main()
