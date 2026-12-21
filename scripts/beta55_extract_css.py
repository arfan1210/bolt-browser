#!/usr/bin/env python3
# v1.4.37-beta55 — extract the LIVE darkFallbackCss sheet (the Java string
# literal concatenation) into a .css file so the lab measures the REAL
# production sheet, never a hand-copied approximation.
import re, sys
SRC = '/home/z/my-project/bolt-browser/app/src/main/java/com/bolt/browser/media/MediaHook.java'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/beta55lab4/prod.css'
lines = open(SRC, encoding='utf-8').read().split('\n')
start = next(i for i, l in enumerate(lines) if 'public static String darkFallbackCss()' in l)
css = []
i = start
while i < len(lines):
    l = lines[i]
    if i > start and l.startswith('    }'):
        break
    if i > start and l.strip().startswith('//'):
        i += 1
        continue
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"', l):
        s = m.group(1)
        s = s.replace('\\"', '"').replace('\\\\', '\\').replace('\\n', '\n')
        css.append(s)
    i += 1
sheet = ''.join(css)
import os
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(sheet)
print('darkFallbackCss lines %d-%d -> %d bytes -> %s' % (start + 1, i, len(sheet), OUT))
