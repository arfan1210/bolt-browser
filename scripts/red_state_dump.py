#!/usr/bin/env python3
"""RED-state dumper: runs the real darkSmartJs over the beta44 fixture
and prints the pinned classes per shape (the evidence for the handback)."""
import json, re, subprocess, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
text = (ROOT / "app/src/main/java/com/bolt/browser/media/MediaHook.java").read_text(encoding="utf-8")
m = re.search(r"public static String darkSmartJs\([^)]*\)\s*\{", text)
body = text[m.end():]
end = body.index("\n    }")
parts = re.findall(r'"((?:[^"\\]|\\.)*)"', body[:end])
js = "".join(parts).replace('\\"', '"').replace("\\\\", "\\").replace("\\n", "\n")

PY = Path(ROOT / "scripts/parity_probe_beta44.py").read_text(encoding="utf-8")
h = PY[PY.index('HARNESS = r"""') + len('HARNESS = r"""'):]
h = h[:h.index("let ok = 0, bad = 0;")]          # fixture + walk (JS only)
tail = PY[PY.index("let ok = 0, bad = 0;"):]
tail = tail[:tail.index("console.log('beta44 parity probe:")]   # assertions (JS only)
dump = """
function cls(e){const a=[];e._classListSet&&e._classListSet.forEach(c=>a.push(c));return a.join(',');}
console.log('DUMP inlineWrap=' + cls(inlineWrap));
console.log('DUMP s1Tile=' + cls(s1Tile) + ' s1Img=' + cls(s1Img));
console.log('DUMP s2Card=' + cls(s2Card) + ' s2Tile=' + cls(s2Tile) + ' s2Img=' + cls(s2Img));
console.log('DUMP s3Tile=' + cls(s3Tile) + ' s3Pic=' + cls(s3Pic) + ' s3Img=' + cls(s3Img));
console.log('DUMP s4Tile=' + cls(s4Tile) + ' s4Img=' + cls(s4Img));
console.log('DUMP s5Card=' + cls(s5Card) + ' s5White=' + cls(s5White) + ' s5Img=' + cls(s5Img));"""
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as fh:
    fh.write("const DARK_PAYLOAD = " + json.dumps(js) + ";\n")
    fh.write(h + dump + tail + "\nconsole.log('parity probe: ' + ok + ' ok, ' + bad + ' bad');process.exit(bad ? 1 : 0);\n")
r = subprocess.run(["node", fh.name], capture_output=True, text=True)
print(r.stdout)
print(r.stderr[:800])
