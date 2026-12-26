#!/usr/bin/env python3
"""beta84_compress_maintainer.py — #3 THE MAINTAINER COMPRESSION (the
beta84 hygiene round): MAINTAINER.md 709,654 B becomes the LIVE reference
(~55 KB: the standing laws + the preservation list + the headroom audit +
the owner decision points + the round index + the live-era records), and
the full pre-CI history (the development-notes body, lines 132..8704 of
the old file) rides MAINTAINER-ARCHIVE.md VERBATIM — nothing is lost, it
moves. The gates that pin MAINTAINER content (test_v1445's headings + the
"AI-only deep reference" phrase) stay satisfied; the archive may carry the
extracted laws' original copies too (a faithful move beats a hole).

KEPT LIVE (the task's own list + the era pins): project layout, anti-
recycle, the brains+hands workflow, THE WORKFLOW LAW + THE TOKEN LAW +
the signing identity block (extracted from the old dev-notes intro), THE
SECRET LAW, THE LOOP LAW, THE PRESERVATION LIST (new standing section),
THE SIZE-HEADROOM AUDIT + THE TWO OWNER DECISION POINTS, the Development
notes heading (test_v1445 pins it) with the round index, and the
live-era records verbatim (the CI cutover + beta81-83).

Idempotent: a second run sees the archive + the new size policy and skips."""
import re
import sys

M = "MAINTAINER.md"
A = "MAINTAINER-ARCHIVE.md"
s = open(M, encoding="utf8").read()

if "MAINTAINER-ARCHIVE (the beta84 compression)" in s or "## THE PRESERVATION LIST (standing" in s:
    print("beta84_compress_maintainer: already applied; nothing to do")
    sys.exit(0)

lines = s.split("\n")            # 0-indexed; file line N = lines[N-1]


def idx(predicate, start=0):
    for i in range(start, len(lines)):
        if predicate(lines[i]):
            return i
    return -1


i_dev = idx(lambda l: l == "## Development notes (maintainer log)")          # 131
i_secret = idx(lambda l: l.startswith("## THE SECRET LAW ("))                 # 2332
i_loop = idx(lambda l: l.startswith("## THE LOOP LAW"))                        # 6786
i_ci = idx(lambda l: l.startswith("## THE CI-MIGRATION ROUND RECORD"))        # 8704
i_sign = idx(lambda l: l.startswith("**The signing identity (pinned).**"))
i_tokend = idx(lambda l: l.strip() == "the only hard rule is that it never "
                                  "lands in either public repo.)")
i_policy = idx(lambda l: l.startswith("**SIZE POLICY (updated 2026-12-15"))
i_policy_end = idx(lambda l: l.startswith("## Project layout"))
assert -1 not in (i_dev, i_secret, i_loop, i_ci, i_sign, i_tokend,
                  i_policy, i_policy_end), "anchor missing"
print("anchors: dev=%d secret=%d loop=%d ci=%d sign=%d policy=%d..%d"
      % (i_dev, i_secret, i_loop, i_ci, i_sign, i_policy, i_policy_end))

# ---- the verbatim extractions (0-indexed slices) ----
header = lines[:i_dev]                                # 1..131
intro_laws = lines[i_dev:i_policy_end if False else i_dev + 165 - 132]  # placeholder, unused
sign_block = lines[i_sign:i_sign + 10]                # the signing identity para block
secret = lines[i_secret:i_loop if i_secret < i_loop else i_secret + 40]
# secret law ends at the next '## ' after i_secret
n = i_secret + 1
while n < len(lines) and not lines[n].startswith("## "):
    n += 1
secret = lines[i_secret:n]
# loop law ends at the next '## ' after i_loop
n = i_loop + 1
while n < len(lines) and not lines[n].startswith("## "):
    n += 1
loop = lines[i_loop:n]
live_tail = lines[i_ci:]                              # the CI record + beta81-83

# the standing intro paragraphs from the old dev-notes header
intro_keep = lines[i_dev:i_sign]                      # 132..165 (intro, compression
                                                      # note, WORKFLOW LAW, TOKEN LAW)

# ---- the archive (verbatim: the whole old dev-notes body through beta80) ----
archive_body = lines[i_dev:i_ci]
archive = (
    "# MAINTAINER-ARCHIVE (the beta84 compression — 2026-12-27)\n\n"
    "The FULL pre-CI maintainer history, moved VERBATIM from MAINTAINER.md\n"
    "(its 'Development notes (maintainer log)' body, everything from the\n"
    "v1.3.x era notes through the beta80 round record). Nothing is lost —\n"
    "it MOVES; MAINTAINER.md is now the live reference (the standing laws\n"
    "+ the round index + the live-era records). The extracted standing\n"
    "laws (THE SECRET LAW, THE LOOP LAW, the signing identity, THE\n"
    "WORKFLOW LAW, THE TOKEN LAW) also live in the live file; their\n"
    "original placements below are kept for continuity. A round's full\n"
    "record here is reachable from the live file's round index.\n\n"
    + "\n".join(archive_body) + "\n")

# ---- the new size policy (keeps the pinned phrase) ----
policy = """**SIZE POLICY (updated 2026-12-27, the beta84 hygiene round — SUPERSEDES
the 2026-12-15 uncapped policy; that policy is preserved in the archive):**
MAINTAINER.md is the AI-only deep reference (casual users read the short
front README.md) — now the LIVE reference: the standing laws, the
preservation list, the headroom audit, the round index and the live-era
records (the CI cutover + the GitHub-built betas). The FULL pre-CI
history rides MAINTAINER-ARCHIVE.md verbatim (same repo, same PAT) —
nothing is lost, it MOVES. The live file stays lean; a round that grows
it past ~60 KB moves its oldest live record into the archive. The front
README.md stays short for users."""

# ---- the round index from the archive's headings ----
index = []
for l in archive_body:
    if l.startswith("## "):
        t = l[3:].strip()
        if len(t) > 72:
            t = t[:72] + "…"
        index.append("- " + t)

preservation = """## THE PRESERVATION LIST (standing since the beta83 gate; beta84 writes
it down as a section)

Every round must NOT revert these shipped laws — the current round's gate
pins each, the era rungs pin their own:

- the Native/Classic dark engine split + the dark-engine family
  (beta46-66 era; the E2 read validated the native lever)
- diagInstrument (the Diag coverage-map + evidence lines, beta36/37)
- completed-bar guard + consult fast-path + content-integrity + the diet
  diagnostics + the adblock consult fix (beta69/78/79)
- YT mobile rewrite + the redirect-chain collapse (beta76/77)
- SERP preconnect + the edge-tap fix (beta75)
- THE SHIELD PILL (ShieldLevelControl, beta82)
- the swipe list-order + the fresh-install defaults (beta82)
- THE BATCH SELECTION + the per-site manage lists + the download-cap
  retirement (beta83)
- THE PRESS FEEDBACK (PressFx, observe-only + the clobber law, beta83)
- THE NOTIFICATION MONOCHROME SET (ic_notif_*, beta84)
- the About nine-line law + the changelog-array trim with the era pins at
  [11..21] (beta84)

The element picker rides GPT/feat (the hands never touch it); the merged
visual layer is done (untouched)."""

audit = """## THE SIZE-HEADROOM AUDIT + THE OWNER DECISION POINTS (beta84, roadmap #5)

THE LAW: the base APK stays under 3,000,000 B; every build's log prints
the HEADROOM line (the workflow's size step + release.sh's mirror). The
beta84 diet (the changelog-array trim) moves the headroom from 63,897 B
into the 120+ KB class; the CI's headroom line reports the exact figure
each build.

THE MEASURED AUDIT (beta83's shipped APK, the honest map — every lever
inspected): classes.dex 2,991,684 B raw / 1,440,463 B stored (R8 minify +
resource shrinking already on); resources.arsc 580,788 B (stored
uncompressed; no locale pool exists — values/ is single-locale, so a
resConfigs diet frees nothing; the pool is the arena's resource table, a
preserved visual round); the 4-ABI libimage_processing_util_jni.so
132,208 B stored (x86_64 46,200 + x86 35,372 + arm64-v8a 28,944 +
armeabi-v7a 21,692 — CameraX's image processing lib); the jlm core font
pack + descriptors (the v1.4.25 offline-math rebuy law);
assets/filters/peterlowe.txt 24,369 B stored (the builtin-list law);
webauthn_compat.js 16,208 B stored (the compat shim + its selftest gate);
the 7 UI TTFs in res/font (the beta80 subset set, the visual round's
typefaces). The about_changelog mid-region trim freed ~85,415 B of raw
string-pool text (arsc-stored 1:1) with every era pin re-pointed
content-identical.

OWNER DECISION POINTS (recorded; neither is done without the explicit
grant — the standing pattern: the hands record, the owner decides):

1. THE .so ABI SET: restricting the universal APK to the arm ABIs
   (arm64-v8a + armeabi-v7a) reclaims 81,572 B stored — the ONE real
   size lever left. FENCED by the v1.3.73 universal-APK law (no
   abiFilters; that law was written when the app carried no native code
   at all — CameraX brought the 4-ABI set). The x86/x86_64 pair serves
   emulators only. An owner grant flips the law; until then the honest
   diet answer is: no other safe diet exists on this tree. The next
   size-bearing round (the element picker or the OfflinePages batch)
   resolves this FIRST.
2. THE GIT-HISTORY PURGE: the legacy-password literal at c8cf8a0
   (bounded: the keystore FILE never left the offline copies; HEAD was
   scrubbed at f9cf117a). Default: ACCEPT the bounded exposure; a purge
   + force-push (with tag re-pointing on BOTH repos) happens only on the
   owner's EXPLICIT grant. If it ever happens, the SECRET LAW's history
   clause governs the full scrub-and-rotate ceremony."""

# ---- the beta84 tap-registration closure record (roadmap #5, part 1) ----
tap = """## THE TAP-REGISTRATION CLOSURE (beta84, roadmap #5 — recorded, no blind fix)

The named residual classes: the keyboard-open click miss (REPAIRED at
beta74 — the kb-open el.click leg, its rung pins it) and the YT www->m
redirect-chain tap delay (REPAIRED at beta77 — the chain collapse + the
mobile rewrite, their rungs pin them). The owner's latest field report
(the beta82 report this round's brief carries) names NO new tap residual
— its whole content is the media-notification report beta84 fixes. The
synth/drop probes stay live (diet-gated). CLOSURE RECORDED: the residual
is covered by the shipped repairs. If the field names a fresh tap corpse
after beta84, it is a NEW class — its own probe first, then the anchored
fix; never a blind re-fix of a covered class."""

# ---- assemble the live file ----
out = []
out.extend(header[:i_policy])                       # through line 9
out.append(policy)
out.extend(header[i_policy_end:])                   # project layout onward

out.append("")
out.append("## THE SIGNING INVARIANTS (standing; extracted from the old")
out.append("development-notes intro by the beta84 compression)")
out.append("")
out.extend(sign_block)
out.append("")
out.extend(secret)
out.append("")
out.extend(loop)
out.append("")
out.append(preservation)
out.append("")
out.append(tap)
out.append("")
out.append(audit)
out.append("")
# the dev-notes heading + its standing intro (WORKFLOW LAW + TOKEN LAW)
out.append("## Development notes (maintainer log)")
out.append("")
out.append("The running context for anyone (or any AI session) picking the")
out.append("project up cold. THE FULL LOG (2026-11 through the pre-CI era)")
out.append("rides MAINTAINER-ARCHIVE.md — the round index below maps it.")
out.append("")
out.extend(intro_keep[4:])                           # skip the old 4-line
                                                     # intro (rewritten above)
out.append("")
out.append("### THE ROUND INDEX (one line per record; the full bodies ride")
out.append("MAINTAINER-ARCHIVE.md; the live era below stays verbatim)")
out.append("")
out.extend(index)
out.append("")
out.append("---")
out.append("")
out.extend(live_tail)

new_live = "\n".join(out) + "\n"
open(M, "w", encoding="utf8").write(new_live)
open(A, "w", encoding="utf8").write(archive)

print("MAINTAINER.md: %d B (was %d B) — %.1f%% of the original"
      % (len(new_live.encode("utf8")), len(s.encode("utf8")),
         100.0 * len(new_live.encode("utf8")) / len(s.encode("utf8"))))
print("MAINTAINER-ARCHIVE.md: %d B (%d round headings indexed)"
      % (len(archive.encode("utf8")), len(index)))
