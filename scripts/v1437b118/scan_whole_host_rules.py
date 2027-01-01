#!/usr/bin/env python3
"""Host-ROOT block rules (whole-host blocks) matching the given hosts."""
import sys, re
hosts = [h.strip() for h in open(sys.argv[1]) if h.strip() and not h.startswith("#")]
root = re.compile(r"^\|\|([a-z0-9.-]+)\^?(\$.*)?$")
plain = re.compile(r"^([a-z0-9.-]+\.[a-z]{2,})(\$.*)?$")
for path in sys.argv[2:]:
    name = path.rsplit("/", 1)[-1]
    hits = []
    for ln in open(path, encoding="utf-8", errors="replace"):
        s = ln.strip()
        if not s or s[0] in "![@[" or "##" in s or "#@#" in s or "#$#" in s: continue
        body = s
        if body.startswith("0.0.0.0 ") or body.startswith("127.0.0.1 "): body = body.split()[1]
        m = root.match(body) or plain.match(body)
        if not m: continue
        pat = m.group(1)
        for h in hosts:
            if h == pat or h.endswith("." + pat):
                hits.append((h, s))
    print("=== %s: %d whole-host hits" % (name, len(hits)))
    for h, s in hits: print("   %-32s %s" % (h, s[:140]))
