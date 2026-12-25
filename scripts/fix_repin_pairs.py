#!/usr/bin/env python3
"""fix_repin_pairs.py — the beta78 round's own tool-discipline catch: the
repin_gates_1499 pairs were authored through a bash heredoc and the
python-escape collapse struck AGAIN (the standing class): the pair old-texts
that must match the GATE FILES' literal bytes (backslash-n, backslash-quote
escapes inside their own string literals) lost one escape layer in transit.
This patch doubles the collapsed escapes so the pairs' PARSED VALUES equal
the gate files' bytes. Search/replace pairs below ride ONE escape layer
only (this file is the single honest layer)."""
p = "scripts/repin_gates_1499.py"
src = open(p, encoding="utf8").read()

fixes = [
    # pair 2 (the grace block): the rd=\"\" spot — the gate file carries
    # literal backslash-quote pairs; the repin source must carry \\\".
    ('the consult-time flip (rd=\\"\\"',
     'the consult-time flip (rd=\\\\"\\\\"'),
    # pair 3 (the section-B block): the three \\n spots — the gate file
    # carries literal backslash-n inside its string literals; the repin
    # source must carry \\\\n.
    ('need("if (!request.isForMainFrame()\\n"',
     'need("if (!request.isForMainFrame()\\\\n"'),
    ('     "                        && com.bolt.browser.adblock.FilterEngine\\n"',
     '     "                        && com.bolt.browser.adblock.FilterEngine\\\\n"'),
    ('     "                                .isAdNetworkHost(reqHost)) {\\n"',
     '     "                                .isAdNetworkHost(reqHost)) {\\\\n"'),
]
for old, new in fixes:
    n = src.count(old)
    assert n == 1, "anchor %r count=%d" % (old[:40], n)
    src = src.replace(old, new)
    print("  doubled [%r...]" % old[:44])

open(p, "w", encoding="utf8").write(src)

# verify: the pairs' parsed old-values must now appear in the gate files
import ast
tree = ast.parse(src)
pairs = None
for node in ast.walk(tree):
    if isinstance(node, ast.FunctionDef) and node.name == "dated_repoints":
        for stmt in node.body:
            if isinstance(stmt, ast.Assign) and stmt.targets[0].id == "pairs":
                pairs = ast.literal_eval(stmt.value)
t1497 = open("scripts/test_v1497.py", encoding="utf8").read()
t1498 = open("scripts/test_v1498.py", encoding="utf8").read()
for i, (old, new) in enumerate(pairs):
    where = "1497" if i in (2, 3) else ("1498" if i in (1, 4) else "1497")
    hay = t1497 if where == "1497" else t1498
    print("pair %d -> in test_v%s: old=%s" % (i, where, old in hay))
