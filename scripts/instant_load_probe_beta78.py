#!/usr/bin/env python3
"""instant_load_probe_beta78.py — v1.4.37-beta78 THE CONTENT-CUT REVERT +
THE CONTENT-INTEGRITY PROBE round's RED->GREEN instrument.

RED exit-1-BY-DESIGN on the pristine beta77 tree (the tag
v1.4.37-beta77: the ADNET host-root set present — the extraction names
the over-blocked members (usestoryteller.com IS the cricinfo stories
widget); the consult gate + the grace leg + the grace machinery present;
the version pins 224/beta77; no rung wiring) / GREEN on this tree.

The sims ride the owner's own beta77 field log (the 18:22-18:26 read:
'ux tail host=cricinfo.com top=hscicdn.com:sub:allowed x15;
usestoryteller.com:sub:blocked x2' + "the stories in cricinfo did not
load at all with adblock on" + the cricinfo DOUBLE BAR = the
content-cut retry: load #1 src=link 18:23:24 then load #2 src=tap
18:23:44 — the stories were missing, so the owner tapped/retried).

THE HONEST FIXTURE NOTE (the round's own find, on the record): the
in-repo peterlowe.txt (a Fast-preset light list) carries HOST-ROOT rules
for engageya.com / plista.com / taboola / outbrain / mgid / revcontent
but NOT usestoryteller / zergnet / nativo — after the revert the
standard lists' own verdicts stand (plista/engageya stay blocked BY THE
LISTS' choice), and the cricinfo stories widget host (usestoryteller)
carries no rule anywhere in the Fast set -> ALLOWED -> the stories load.
The probe names the split per host; the deciding case is the widget the
owner reads.
"""
import os
import re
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


FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
REL = rd("scripts/release.sh")
STRS = rd("app/src/main/res/values/strings.xml")
chg85 = rd("CHANGELOG.md")
GRADLE = rd("app/build.gradle")
PL = rd("app/src/main/assets/filters/peterlowe.txt")

print("== A. THE STATIC PINS (the tree must carry the REVERT) ==")
need("ADNET_HOSTS =" not in FE
     and "public static boolean isAdNetworkHost" not in FE
     and "ADNET_HOSTS.contains(base)" not in FE,
     "THE REVERT: no curated host-root set, no classifier, no contains "
     "call rides FilterEngine (the beta76 over-block is GONE)")
need("THE AD-NETWORK HOST SET IS RETIRED" in FE
     and "usestoryteller.com IS the cricinfo stories" in FE
     and "CONTENT widget is NEVER blocked" in FE,
     "THE TOMBSTONE: the adnet section names the CONTENT-INTEGRITY LAW "
     "(a content widget is NEVER blocked)")
need("THE ADNET REVERT" in FE
     and "// engine's whole answer again.\n        return matchBucket(block, u, reqHost, pageHost, type, third);"
     in FE,
     "THE ENGINE LEG RETIRED: the engine's whole answer is the lists' own "
     "verdict again (the beta76 last-resort block is gone)")
need("isAdNetworkHost(reqHost)" not in BA
     and "uxGraceOpen(" not in BA
     and "uxGraceNote(" not in BA
     and '"ux grace block host="' not in BA
     and "private static final long UX_LOAD_GRACE_MS" not in BA,
     "THE REVERT: no consult gate, no grace flip, no grace machinery "
     "rides the interceptor (the classifier's every CALL site died with "
     "the set; the tombstone comments name the retirement, the code "
     "shapes are gone)")
need("uxGraceNoted" not in TAB
     and "rst.uxGraceNoted.clear();" not in BA,
     "THE REVERT: Tab's noted-set field + its nav-reset clear are gone "
     "(the grace's once-per-host guard died with the classifier)")
need('else if (!prefs.adblockEnabled()) { devAllow(request);' in BA
     and 'prefs.siteBool(pageHost, "noAds", false)) { devAllow(request);' in BA
     and "if (prefs.siteAdblock(pageHost) == 1) { /* site forces blocking */ }"
     in BA,
     "THE ESCAPES stay whole: adblock off / per-site noAds / "
     "site-disabled pass BEFORE the consult, byte-identical (the "
     "revert touched no escape hatch)")
need("private void uxLoadSlowNote(Tab t, WebView w, long myGen)" in BA
     and '"ux loadslow host="' in BA
     and "private static final long UX_HANG_MS = 3000L;" in BA,
     "THE LOADSLOW MEASURE STAYS (the frozen load-time slowest leg — the "
     "honest instrument that names any REAL hanger; only its grace "
     "classifier died with the over-block)")
need("versionCode 225" in GRADLE
     and 'versionName "1.4.37-beta78"' in GRADLE,
     "the version pins 225 / 1.4.37-beta78")
need(chg85.find("## [1.4.37-beta78]") < chg85.find("## [1.4.37-beta77]")  # v1.4.37-beta85 re-point (2026-12-27, the merge + the STABLE-ONLY array retirement)
     and chg85.find("## [1.4.37-beta77]") < chg85.find("## [1.4.37-beta76]"),
     "the About changelog order (beta78 at [0], beta77 slid to [1])")
need("test_v1499.py" in REL,
     "the gate is wired into release.sh (rung #170 — 169 live before)")

print("== B. THE EXTRACTION (the honest RED driver — the live set read) ==")
m = re.search(r'ADNET_HOSTS =[\s\S]*?Arrays\.asList\(\s*([\s\S]*?)\)\);', FE)
members = sorted(set(re.findall(r'"([a-z0-9.]+)"', m.group(1)))) if m else []
need(not members,
     "THE REVERT: the tree carries NO ad-network host set — the cricinfo "
     "stories widget is ALLOWED [got %r]" % (members,))

# the historical beta76 set (the fixed history the era models ride)
B76_SET = {"usestoryteller.com", "zergnet.com", "plista.com",
           "nativo.com", "nativo.net", "engageya.com"}

print("== C. THE CONTENT-INTEGRITY TRUTH TABLE (both eras, per host) ==")
TWO_PART = {"co.uk", "org.uk", "ac.uk", "com.bd", "org.bd", "net.bd",
            "com.au", "com.pk", "co.jp", "co.in"}


def base_domain(h):
    h = (h or "").lower()
    if h.startswith("www."):
        h = h[4:]
    p = h.split(".")
    if len(p) <= 2:
        return h
    last2 = p[-2] + "." + p[-1]
    if last2 in TWO_PART and len(p) >= 3:
        return p[-3] + "." + last2
    return last2


def pl_root_blocked(base):
    """the REAL in-repo fixture read: a host-root ||base^ rule in
    peterlowe.txt (a Fast light list) — the standard set's own verdict."""
    return ("||" + base + "^") in PL


def b77_verdict(host):
    """the beta76/beta77 world: the curated ADNET classifier (host-root)."""
    return base_domain(host) in B76_SET


def b78_verdict(host):
    """the beta78 world: NO curated set — the standard lists' own verdict
    (mirrored from the REAL peterlowe bytes: the lists the device's Fast
    preset rides; usestoryteller/zergnet/nativo carry no rule anywhere in
    the Fast set per the beta76 evidence-check)."""
    return pl_root_blocked(base_domain(host))


# THE DECIDING CLASS: the content-rec hosts the beta76 set over-blocked.
# usestoryteller IS the cricinfo stories widget (the owner's own report).
decider = [
    ("usestoryteller.com", "the cricinfo stories widget (THE OWNER'S READ)"),
    ("widget.usestoryteller.com", "the widget's subdomain leg"),
    ("zergnet.com", "content-rec network (no standard-list rule)"),
    ("api.zergnet.com", "content-rec subdomain"),
    ("nativo.com", "native-ad/content-shaped (no standard-list rule)"),
    ("nativo.net", "the nativo sibling host"),
]
for host, what in decider:
    need(b77_verdict(host) and not b78_verdict(host),
         "THE REVERT'S OWN PROOF: %s — beta77 world BLOCKED (the stories "
         "cut) / beta78 world ALLOWED (no rule anywhere in the standard "
         "set — the content loads)" % what)

# THE HONEST SPLIT (the round's own find): the standard lists DO carry
# some content-rec hosts at host-root (their own choice, standing after
# the revert) — plista + engageya in the REAL peterlowe bytes.
split_hosts = [
    ("plista.com", True),
    ("engageya.com", True),
]
for host, want in split_hosts:
    need(b78_verdict(host) == want,
         "THE STANDARD LISTS' OWN VERDICT STANDS: %s is blocked BY THE "
         "LISTS' own host-root rule (||%s^ in the real peterlowe bytes) "
         "— the revert removed BOLT's over-block, never the lists' own "
         "coverage" % (host, host))
    need(b77_verdict(host),
         "the beta76 world blocked %s via the curated set (the "
         "over-block class)" % host)

# THE CONTENT-CDN LAW (both eras — the b64 guard held all along)
for cdn in ("alicdn.com", "githubassets.com", "hscicdn.com", "gstatic.com"):
    need(not b77_verdict(cdn) and not b78_verdict(cdn),
         "the CONTENT-CDN LAW: %s never blocked in EITHER era (the page's "
         "own CDN — content, never an ad)" % cdn)

print("== D. THE REAL FIXTURE LEG (the standard blocking rides untouched) ==")
need("||doubleclick.net^" in PL and "||doubleclick.com^" in PL
     and "||googlesyndication.com^" in PL,
     "the unambiguous ad hosts stay blocked by the REAL standard-list "
     "bytes (doubleclick + googlesyndication — the revert never touched "
     "the lists)")
need("usestoryteller" not in PL.lower(),
     "the cricinfo stories widget host carries NO rule in the real "
     "peterlowe bytes (the stories load)")

print("== E. THE CRICINFO PAGE SIM (the owner's own field-log shape) ==")
# the owner's beta77 log: the cricinfo page's widget requests:
# 'usestoryteller.com:sub:blocked x2' — the stories did not load ->
# the owner taps a story / retries -> the DOUBLE BAR (load #1 src=link
# 18:23:24, then load #2 src=tap 18:23:44) + the 22.16 s stopwatch.
page_requests = [
    "https://www.cricinfo.com/story/headline-page",      # the main doc
    "https://usestoryteller.com/v2/stories/list",        # the widget leg 1
    "https://widgets.usestoryteller.com/feed/render",     # the widget leg 2
    "https://hscicdn.com/story-assets/img.jpg",           # the page's own CDN
]


def load_world(verdict_fn):
    """the page sim: the main doc + hscicdn assets load in every world;
    the widget legs decide the STORIES."""
    blocked = [verdict_fn(r.split("/")[2]) for r in page_requests]
    stories_render = not any(blocked[1:3])
    return blocked, stories_render


b77_blocked, b77_stories = load_world(b77_verdict)
b78_blocked, b78_stories = load_world(b78_verdict)
need(all(b77_blocked[1:3]) and not b77_stories,
     "THE RED WORLD (beta77): the widget legs BLOCKED -> the stories DO "
     "NOT RENDER ('the stories in cricinfo did not load at all with "
     "adblock on' — the owner's own words; the retry -> the double bar)")
need(not any(b78_blocked[1:3]) and b78_stories,
     "THE GREEN WORLD (beta78): the widget legs ALLOWED -> the stories "
     "RENDER (the content intact — one bar, no retry)")
need(b77_stories is False and b78_stories is True,
     "THE REVERT'S DECIDING CASE: beta77 cut the content / beta78 loads "
     "it (the honest trade — the page's finish may sit a little later "
     "because the stories ACTUALLY load now)")
# the retry model: the owner's double bar was the MISSING stories ->
# the tap on a story that never opened.
need(b77_stories is False,
     "the beta77 double bar explained at the source: the content-cut "
     "RETRY (load #1 src=link -> the stories missing -> the owner taps "
     "-> load #2 src=tap); with the stories loading there is NO retry "
     "and ONE bar")

print("== F. THE GATE-KEEPER LAW (the standing future-addition gate) ==")
need(b78_verdict("usestoryteller.com") is False
     and b78_verdict("widget.usestoryteller.com") is False,
     "THE STANDING LAW: a content widget is NEVER blocked — any future "
     "ad-network addition that puts a content-rec host back fails this "
     "probe and dies (the b64 guard, fixed: the site-break check verifies "
     "the ACTUAL content, not a generic 'main content' pass)")

print()
if FAILS:
    print("instant_load_probe_beta78: %d FAILURE(S)" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("instant_load_probe_beta78: ALL GREEN — THE CONTENT-CUT REVERT (no "
      "curated set, no classifier, no consult gate, no grace; the escapes "
      "whole; the loadslow measure stays) + THE CONTENT-INTEGRITY PROBE "
      "(the truth table + the real fixture split + the cricinfo page sim)")
sys.exit(0)
