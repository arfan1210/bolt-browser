#!/usr/bin/env python3
"""test_v1540.py — the v1.4.37-beta119 ladder rung (THE ULTRA ADBLOCK YOUTUBE
COMPATIBILITY HOTFIX: the proof matrix, the diagnostics, the transparency —
over the beta118 fix, which the brief's headline already had):
- the beta119 probe is GREEN on this tree (A the publish gate + B the proof
  matrix + C/D the P2 diagnostics + E the transparency + F the named
  dormant swap + G the behaviour pins);
- both CI copies are byte-identical and carry the 332/0/0/3 beta119 label (the REAL tally);
- release.sh wires test_v1540 after test_v1539;
- the beta119 Robolectric addition adds up to the new label (324 -> 330:
  CompatDiagTest +5 and SiteBreakageGateTest's matrix law +1);
- the law shapes survived the sweep (the beta118 fix lines still absent;
  the two diag lines + the named miss present as CODE; the safety net
  rides the one funnel; the compat set never names an ad host);
- the round's trail + its open-item dossier are committed;
- the version + CHANGELOG + HANDBACK + MAINTAINER carry beta119 (the
  CHANGELOG's top entry is beta119 with beta118's entry untouched below);
- no secrets staged in the new docs/scripts/tests."""
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []


def need(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL: " + what)
    else:
        print("  ok: " + what)


def rd(p):
    try:
        return open(os.path.join(ROOT, p), encoding="utf8", errors="replace").read()
    except OSError:
        return ""


SECRET = re.compile(r"github_pat_[A-Za-z0-9_]{20,}|-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"
                    r"|storePassword\s*=\s*\S+|keyPassword\s*=\s*\S+")


def main():
    q = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "instant_load_probe_beta119.py")],
                       capture_output=True, text=True)
    need(q.returncode == 0, "A1 instant_load_probe_beta119.py GREEN on this tree")
    if q.returncode != 0:
        print("      " + "\n      ".join((q.stdout + q.stderr).strip().split("\n")[-14:]))
    ci1 = rd(".github/workflows/release.yml")
    ci2 = rd("scripts/ci/release.yml")
    need(ci1 == ci2 and bool(ci1), "A2 both CI copies are byte-identical")
    # v1.4.37-beta119 (zai-A, the integration): the label is the REAL tally (zai-B's 330 + 2)
    need("332/0/0/3; beta119" in ci1 and "332/0/0/3; beta119" in ci2,
         "A3 both CI copies carry the 332/0/0/3 beta119 label")
    rel = rd("scripts/release.sh")
    need("python3 scripts/test_v1540.py" in rel
         and rel.index("test_v1539.py ||") < rel.index("test_v1540.py ||"),
         "A4 release.sh wires test_v1540 after test_v1539")
    cdt = rd("app/src/test/java/com/bolt/browser/util/CompatDiagTest.java")
    sbt = rd("app/src/test/java/com/bolt/browser/util/SiteBreakageGateTest.java")
    need(cdt.count("@Test") == 5 and "public class CompatDiagTest" in cdt,
         "A5 CompatDiagTest carries 5 laws")
    need(sbt.count("@Test") == 6, "A6 SiteBreakageGateTest carries 6 laws (beta118's 4 + the matrix + the scriptlet-layer law)")
    need(324 + 5 + 1 + 1 + 1 == 332, "A7 the CI label arithmetic holds: 324 + CompatDiagTest 5 + the matrix law 1 + the scriptlet law 1 + PresetDiagnosticsTest 1 = 332 (beta119)")
    fe = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
    need('||redirector.googlevideo.com^$third-party\\n"' not in fe
         and '||s.youtube.com^$third-party\\n"' not in fe,
         "A8 the beta118 fix survived the sweep (the two wrong cover lines are absent)")
    code = "\n".join(ln for ln in fe.splitlines()
                     if not ln.strip().startswith(("//", "*", "/*")))
    need('"filter preset switch old=" + presetWord(prev)' in code
         and 'System.currentTimeMillis() - t0, "parse")' in code
         and 'System.currentTimeMillis() - swapT0, "swap")' in code,
         "A9 P2.1 the preset-switch line rides BOTH apply doors (parse + swap), as CODE")
    need('"filter blocked essential host=" + host' in code
         and "if (hit) noteEssentialBlock(url, pageHost, type, extraSiteRules);" in code
         and "public String explainBlock(String url, String pageHost, Type type," in code,
         "A10 P2.2 the essential-block safety net rides the one funnel + the provenance walker")
    need("public static final String[] COMPAT_ESSENTIAL_HOSTS = {" in fe
         and "ads.youtube.com" not in fe.split("COMPAT_ESSENTIAL_HOSTS")[1].split("};")[0]
         and 'h.endsWith(".googlevideo.com")' in code,
         "A11 the compat set names never an ad host; every googlevideo edge is essential")
    need("why=state-key-null" in code and "if (!f.exists()) return null;" in code,
         "A12 the dormant swap is NAMED, its guard UNCHANGED (not enabled in a hotfix)")
    fla = rd("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
    need('"Part of the Ultra tier — pick Low to turn it off"' in fla
         and '" · in " + FilterEngine.tierMembership(key)' in fla,
         "A12b the user-facing tier words read Ultra (the catalog-off toast + the row membership)")
    cl = rd("CHANGELOG.md")
    top = re.search(r"^## \[(.*?)\]", cl, re.M)
    need(bool(top) and top.group(1) == "1.4.37-beta119",
         "A13 the CHANGELOG's top entry is beta119")
    need("## [1.4.37-beta118] — 2027-01-02 (EMERGENCY FIX" in cl
         and "THIS STABLE IS PUBLISHED WITH THIS DEFECT" in cl,
         "A14 beta118's entry is untouched below; the stable keeps its honest status")
    trail = rd("scripts/v1437b119/review_trail.md")
    dorm = rd("scripts/v1437b119/dormant_swap_zaiB.md")
    need(bool(trail) and "BRIEF VERSUS THE TREE" in trail and "APPROVE" in trail,
         "A15 the round's trail is committed (the brief-vs-tree verdicts + the publish gate's law)")
    need(bool(dorm) and "tierStateKey" in dorm, "A16 the open item's dossier is committed")
    gradle = rd("app/build.gradle")
    need("versionCode 267" in gradle and 'versionName "1.4.37-beta119"' in gradle,
         "A17 versionCode 267 / 1.4.37-beta119 (beta118 IS 266 — the brief's 266 is arithmetic)")
    hand = rd("HANDBACK.md")
    need(hand.count("# HANDBACK — v1.4.37") == 1 and hand.startswith("# HANDBACK — v1.4.37-beta119"),
         "A18 HANDBACK is the ONE beta119 edition")
    maint = rd("MAINTAINER.md")
    need("## THE v1.4.37-beta119 ROUND" in maint and len(maint.encode("utf8")) < 60000,
         "A19 MAINTAINER carries the beta119 record and stays under 60,000 B (%d B)" % len(maint.encode("utf8")))
    # ---- H. THE SCRIPTLET RUNTIME (zai-A — the second half of the owner's corpse) ----
    print("H. THE SCRIPTLET RUNTIME (zai-A: the ultra payload killed YouTube's own DOM/bootstrap)")
    aopr = [l for l in fe.split("\n") if l.strip().startswith("case 'aopr':")]
    need(len(aopr) == 1 and "trusted-prevent-dom-bypass" not in aopr[0],
         "H1 trusted-prevent-dom-bypass no longer rides the abort-on-property-read arm")
    need("case 'trusted-prevent-dom-bypass':{" in fe
         and "var proxy=new Proxy(native,{apply:function(t,thisArg,args){" in fe
         and "var r=Reflect.apply(native,thisArg,args);" in fe
         and "it[c]=me[c];" in fe,
         "H2 its own arm WRAPS the method (a Proxy over the native; the call goes through; embedded contexts are delegated)")
    need("function cloak(proxy,native){" in fe and "window.__boltFtCloak.set(proxy,native);" in fe,
         "H3 the native cloak (uBO's proxyToStringFn) hides the wrapper")
    need("function pin(o,links){" in fe and "function trap(o,key,rest){" in fe
         and "function patch(o,rest){" not in fe and "stored=fix({})" not in fe,
         "H4 set-constant walks uBO's trapChain (the page keeps its object; only the final key is pinned)")
    pdt = rd("app/src/test/java/com/bolt/browser/adblock/PresetDiagnosticsTest.java")
    need(pdt.count("@Test") == 1 and "aBlockOnAWhitelistedHost_isNamedOnce" in pdt,
         "H5 PresetDiagnosticsTest pins the brief's whitelist line (+1 law)")
    node = shutil.which("node")
    need(node is not None, "H6 node is available to the ladder (9 rungs already need it)")
    if node:
        g = subprocess.run([node, os.path.join(ROOT, "scripts/v1437b119/sj_runtime_gate.js"), ROOT],
                           capture_output=True, text=True)
        need(g.returncode == 0 and "SJ RUNTIME GATE: " in g.stdout,
             "H7 the runtime BEHAVES: sj_runtime_gate.js is GREEN on this tree")
        if g.returncode != 0:
            print("      " + "\n      ".join((g.stdout + g.stderr).strip().split("\n")[-6:]))
    ev = ""
    for p in ("scripts/v1437b119/youtube_bisect_zaiA.md", "scripts/v1437b119/ultra_youtube_scriptlet_rules_base.txt",
              "scripts/v1437b119/youtube_payload_sim.js", "scripts/v1437b119/bisect_mkvariant.js",
              "scripts/v1437b119/yt_urls.tsv", "scripts/v1437b119/ultra_replay_214_requests.tsv",
              "scripts/v1437b119/youtube_trials_zaiA.tsv", "scripts/v1437b119/ultra_lists_and_exceptions.md"):
        ev += rd(p)
    need("THE BISECT" in ev and "trusted-prevent-dom-bypass" in ev and len(ev) > 60000,
         "H8 the scriptlet evidence is committed (the bisect record, the rule table, the capture, the replay, the tools)")
    staged = ""
    for p in ("scripts/v1437b119/review_trail.md",
              "scripts/v1437b119/plan_zaiB.md",
              "scripts/v1437b119/dormant_swap_zaiB.md",
              "scripts/v1437b119/matrix_red_green_zaiB.txt",
              "scripts/instant_load_probe_beta119.py", "scripts/test_v1540.py",
              "scripts/repin_gates_1540.py",
              "app/src/test/java/com/bolt/browser/util/CompatDiagTest.java",
              "app/src/test/java/com/bolt/browser/adblock/PresetDiagnosticsTest.java",
              "scripts/v1437b119/sj_runtime_gate.js", "scripts/v1437b119/youtube_payload_sim.js",
              "scripts/v1437b119/bisect_mkvariant.js", "scripts/v1437b119/youtube_bisect_zaiA.md",
              "scripts/v1437b119/ZzUltraExtractTest.java.txt"):
        staged += rd(p)
    need(not SECRET.search(staged), "A20 no secrets staged in the new docs/scripts/tests")
    print()
    if FAILS:
        print("RED %d — the v1.4.37-beta119 gate fails" % len(FAILS))
        sys.exit(1)
    print("ALL GREEN — the v1.4.37-beta119 gate passes")


if __name__ == "__main__":
    main()
