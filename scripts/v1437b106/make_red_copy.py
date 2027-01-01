#!/usr/bin/env python3
"""The behavioural RED instrument for beta106: a copy of ContainerRegistryTest
that still COMPILES on the pristine beta105 tree (the three probes that call
beta106-only methods — recordContainerProfileDir, readProfileList, pruneExtra —
are dropped; the five that ride beta105-present APIs stay byte-identical).
Usage: make_red_copy.py <pristine worktree>   (writes the copy into its test tree)"""
import re, sys
src = open('app/src/test/java/com/bolt/browser/core/ContainerRegistryTest.java', encoding='utf8').read()
lines = src.split('\n')
out, skip = [], False
for ln in lines:
    if re.match(r'    /\*\*.*\*/\s*$', ln) is None and ln.startswith('    /**'):
        # a javadoc opening: look ahead is not possible line-wise; handled below by method name
        pass
    out.append(ln)
src = '\n'.join(out)
# drop whole test methods by name (javadoc above each stays harmless)
def drop(text, name):
    i = text.index('public void ' + name + '(')
    # back up to the preceding '@Test' (and its javadoc if any)
    j = text.rfind('@Test', 0, i)
    k = text.rfind('/**', 0, j)
    if k != -1 and text[k:j].count('*/') == 1 and text[k:j].strip().endswith('*/'):
        j = k
    # forward to the method's closing brace at 4-space indent
    m = re.compile(r'\n    }\n').search(text, i)
    return text[:j] + text[m.end():]
for n in ('record_writtenFromTheDirDiff', 'readProfileList_acceptsBothShapes'):
    src = drop(src, n)
# the untracked sweep probe: drop only its pruneExtra assertion (the method is beta106)
src = re.sub(r'\n        String x = Tab\.pruneExtra\(\);\n        assertTrue\(x, x\.contains\("untracked=1"\) && x\.contains\("registry=nested"\)\);', '', src)
assert 'pruneExtra' not in src and 'recordContainerProfileDir' not in src and 'readProfileList' not in src
dst = sys.argv[1] + '/app/src/test/java/com/bolt/browser/core/ContainerRegistryTest.java'
open(dst, 'w', encoding='utf8').write(src)
print('RED copy written:', dst, 'tests:', src.count('@Test'))
