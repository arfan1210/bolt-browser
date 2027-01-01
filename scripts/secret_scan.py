#!/usr/bin/env python3
"""secret_scan.py — THE PRE-PUSH SECRET GATE (v1.4.37-beta40, G0 — the
SECRET LAW's enforcement arm; the law text rides MAINTAINER.md).

THE LAW (the beta38/39 corpse: a keytool note pasted the working store
password into MAINTAINER twice — the branch is publicly readable): ZERO
secret hits or the push DIES. Secrets live ONLY in the gitignored
local.properties, the BOLT_*/GHTOKEN env at RUN TIME, and the OFFLINE
Bolt-Keystore-Password.txt — never in any tracked file, commit message,
release body, or bundle.

WHAT IT SCANS (targets):
  T1  every TRACKED file's content (git ls-files)
  T2  the STAGED diff's added lines (git diff --cached)
  T3  the COMMIT MESSAGES in flight (default: HEAD's message; --pre-push:
      the stdin ref-lines' remote_sha..local_sha ranges)
  T4  the RELEASE BODY file (--release-body FILE), when given

WHAT IT LOOKS FOR (rules; the report NEVER prints the secret itself —
file:line + the rule name + a 4-char redacted prefix only):
  R1  LITERAL secrets, loaded at RUN TIME from OUT-OF-BAND sources only
      (this file is TRACKED — it must never embed the values): env
      BOLT_STORE_PW / BOLT_OLD_PW / GHTOKEN / GITHUB_TOKEN / GH_TOKEN,
      the gitignored local.properties bolt.storePassword/keyPassword
      values, the machine-local .ghtoken, the OFFLINE
      Bolt-Keystore-Password.txt (Store password:/Key password: lines)
      at the known sandbox spots.
  R2  GitHub token SHAPES with real bodies: github_pat_[A-Za-z0-9_]{22,}
      and gh[poushr]_[A-Za-z0-9]{20,} (the law's own prose mentions the
      prefixes without bodies — those are classes, not secrets, and do
      not match).
  R3  credential assignments with a value in a TRACKED file: the
      storePassword / keyPassword keys (groovy or properties dialects)
      where the value is NOT a known placeholder (ASK_THE_OWNER, <pass>,
      <password>, <REAL>, CHANGEME, xxxx, ${...}, $VAR, the empty
      string, or a pointer word). The setup scaffolds ride placeholders;
      a real value riding a tracked file is the corpse class.
  R4  keystore/certificate base64 magic: MII[A-Za-z0-9+/=]{80,} (the
      DER SEQUENCE 30 82 ... base64s to exactly "MII…" — a dumped
      PKCS12/cert).
  R5  raw hex blobs >= 128 chars (a dumped DER/key as hex; the pinned
      fingerprints ride at 64 hex chars / 32 pairs and stay under it).
  R6  -----BEGIN ... PRIVATE KEY----- blocks.

MODES:
  default                 tree + staged + HEAD message
  --pre-push              the same + the stdin ref-lines' commit ranges
                          (the git pre-push hook shape)
  --release-body FILE    the same + the file's content
  --repo PATH            run against another repo (the gate's synthetic
                          test uses this)
Exit code 0 = CLEAN (push may proceed); 1 = hits (the push DIES); 2 =
the scanner itself could not run (fail CLOSED — the push dies too).

This gate is pinned by scripts/test_v1460.py (the synthetic-repo
detection leg: a planted secret of every rule class must FAIL the scan;
a clean tree must PASS; the placeholders the scaffolds write must PASS).
"""

import os
import re
import subprocess
import sys

BASE = "/home/z/my-project"  # the sandbox root (out-of-band secret homes)

# ---------------------------------------------------------------- args ---
MODE_PRE_PUSH = "--pre-push" in sys.argv
RELEASE_BODY = None
REPO = None
args = sys.argv[1:]
i = 0
while i < len(args):
    a = args[i]
    if a == "--release-body":
        i += 1
        RELEASE_BODY = args[i] if i < len(args) else None
    elif a == "--repo":
        i += 1
        REPO = args[i] if i < len(args) else None
    i += 1
if REPO is None:
    REPO = os.getcwd()


def git(*a):
    """git in the target repo; returns stdout or None on failure."""
    try:
        r = subprocess.run(["git", "-C", REPO] + list(a),
                           capture_output=True, text=True, timeout=60)
        if r.returncode == 0:
            return r.stdout
    except Exception:
        pass
    return None


# ------------------------------------------------- out-of-band secrets ---
def load_literal_secrets():
    """R1's ammunition — the values this scanner will hunt. Loaded ONLY
    from out-of-band homes at RUN TIME; never embedded, never printed."""
    found = {}

    # v1.4.37-beta91 (P0) — THE PLACEHOLDER LAW, R1'S OWN: a scaffolded
    # local.properties rides ASK_THE_OWNER-class placeholders (R3's own
    # whitelist — "the setup scaffolds ride placeholders; a real value
    # riding a tracked file is the corpse class"). The loader used to
    # hunt the PLACEHOLDER as if it were the secret, flagging every
    # tracked file that DOCUMENTS the placeholder (12 false R1 hits on a
    # freshly scaffolded sandbox — the beta91 push's own catch). The same
    # whitelist now gates what R1 loads; a REAL value still rides every
    # hunt unchanged.
    _PLACEHOLDER_SKIP = {
        "ASK_THE_OWNER", "<pass>", "<password>", "<REAL>", "<PW>", "<PASS>",
        "CHANGEME", "changeme", "xxxx", "XXX", "*", "...", "…", "—",
    }
    _RE_SKIP_VAR = re.compile(r"^[$@]\{?[A-Za-z_]")

    def add(tag, val):
        if val and isinstance(val, str):
            v = val.strip()
            if len(v) >= 6:  # a secret shorter than 6 chars is noise
                if v in _PLACEHOLDER_SKIP or _RE_SKIP_VAR.match(v):
                    return   # a placeholder/scaffold is not a secret (R3's law)
                found.setdefault(v, tag)

    for env_name in ("BOLT_STORE_PW", "BOLT_OLD_PW", "GHTOKEN",
                     "GITHUB_TOKEN", "GH_TOKEN"):
        add("env:" + env_name, os.environ.get(env_name, ""))

    # the gitignored local.properties (the machine's own signing creds)
    lp = os.path.join(REPO, "local.properties")
    try:
        if os.path.isfile(lp):
            for line in open(lp, encoding="utf-8", errors="replace"):
                m = re.match(r"\s*bolt\.(store|key)Password\s*=\s*(.+)",
                             line)
                if m:
                    add("local.properties", m.group(2))
    except Exception:
        pass

    # the machine-local token file (outside the repo, never tracked)
    for tok in (os.path.join(BASE, ".ghtoken"),):
        try:
            if os.path.isfile(tok):
                add(".ghtoken", open(tok, encoding="utf-8",
                                     errors="replace").read())
        except Exception:
            pass

    # the OFFLINE password file (the rotated-backup home the maintainer
    # holds; both known sandbox upload spots are checked)
    for cand in (os.path.join(BASE, "upload", "Bolt-Keystore-Password.txt"),
                 os.path.join(BASE, "download",
                              "Bolt-Keystore-Password.txt")):
        try:
            if os.path.isfile(cand):
                for line in open(cand, encoding="utf-8",
                                 errors="replace"):
                    m = re.match(r"\s*(Store|Key) password\s*:\s*(.+)", line)
                    if m:
                        add("offline-file", m.group(2))
        except Exception:
            pass
    return found


LITERALS = load_literal_secrets()

# ------------------------------------------------------------- rules ---
RE_GH_PAT = re.compile(r"github_pat_[A-Za-z0-9_]{22,}")
RE_GH_OCT = re.compile(r"gh[poushr]_[A-Za-z0-9]{20,}")
RE_CRED_ASSIGN = re.compile(
    r"(storePassword|keyPassword)\s*[=:]\s*(['\"]?)([^'\"\s\\]+)\2")
PLACEHOLDERS = {
    "ASK_THE_OWNER", "<pass>", "<password>", "<REAL>", "<PW>", "<PASS>",
    "CHANGEME", "changeme", "xxxx", "XXX", "*", "...", "…", "—",
}
RE_PLACEHOLDER_VAR = re.compile(r"^[$@]\{?[A-Za-z_]")
RE_MII_BLOB = re.compile(r"MII[A-Za-z0-9+/=]{80,}")
RE_HEX_BLOB = re.compile(r"[0-9a-fA-F]{128,}")
RE_PRIV_KEY = re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")

# the tracked-file extensions whose content is byte soup (icons, fonts,
# models) — a latin-1 decode of those trips nothing real; skipped for
# speed only, the rules would still not match
SKIP_EXT = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".ttf", ".otf",
            ".jar", ".keystore", ".jks", ".apk", ".bin", ".wasm",
            ".zip", ".onnx")


def rules_on(text, where, hits):
    """run every rule against one text; hits append (where, rule, redact)."""

    def hit(rule, match_text, lineno=None):
        pref = (match_text[:4] + "…[REDACTED]") if match_text else ""
        hits.append((where + ("" if lineno is None else ":%d" % lineno),
                     rule, pref))

    # R1 — the literal secrets (out-of-band loaded)
    for secret, tag in LITERALS.items():
        start = 0
        while True:
            p = text.find(secret, start)
            if p < 0:
                break
            # the matching line number for the report
            ln = text.count("\n", 0, p) + 1
            hit("R1-literal(" + tag + ")", secret, ln)
            start = p + len(secret)

    # R2 — token shapes with bodies
    for rx, name in ((RE_GH_PAT, "R2-github_pat"), (RE_GH_OCT, "R2-gh*_")):
        for m in rx.finditer(text):
            ln = text.count("\n", 0, m.start()) + 1
            hit(name, m.group(0), ln)

    # R3 — credential assignments with a real value
    for m in RE_CRED_ASSIGN.finditer(text):
        val = m.group(3)
        if val in PLACEHOLDERS or RE_PLACEHOLDER_VAR.match(val):
            continue
        ln = text.count("\n", 0, m.start()) + 1
        hit("R3-" + m.group(1), m.group(0), ln)

    # R4/R5/R6 — keystore / key material magic
    for rx, name in ((RE_MII_BLOB, "R4-MII-base64-blob"),
                     (RE_HEX_BLOB, "R5-hex-blob"),
                     (RE_PRIV_KEY, "R6-PRIVATE-KEY-block")):
        for m in rx.finditer(text):
            ln = text.count("\n", 0, m.start()) + 1
            hit(name, m.group(0)[:24], ln)


# ------------------------------------------------------------ targets ---
hits = []
scanned_files = 0

# T1 — every tracked file
tracked = git("ls-files")
if tracked is None:
    print("SECRET GATE: CANNOT RUN (git ls-files failed) — fail closed")
    sys.exit(2)
paths = [p for p in tracked.splitlines() if p.strip()]
for p in paths:
    if p.lower().endswith(SKIP_EXT):
        continue
    fp = os.path.join(REPO, p)
    try:
        with open(fp, encoding="utf-8", errors="replace") as fh:
            rules_on(fh.read(), p, hits)
        scanned_files += 1
    except Exception:
        pass

# T2 — the staged diff's added lines
staged = git("diff", "--cached", "--unified=0")
if staged:
    added = "\n".join(l[1:] for l in staged.splitlines()
                      if l.startswith("+") and not l.startswith("+++"))
    rules_on(added, "STAGED-diff", hits)

# T3 — commit messages in flight
msgs = []
if MODE_PRE_PUSH:
    # the git pre-push contract: lines of
    #   <local_ref> <local_sha> <remote_ref> <remote_sha>  on stdin
    ranges = []
    try:
        for line in sys.stdin.read().splitlines():
            parts = line.split()
            if len(parts) >= 4:
                lsha, rsha = parts[1], parts[3]
                if set(rsha) == {"0"}:          # a new branch/ref
                    ranges.append(["git", "-C", REPO, "show", "-s",
                                  "--format=%B", lsha])
                else:
                    ranges.append(["git", "-C", REPO, "log", "--format=%B",
                                   rsha + ".." + lsha])
    except Exception:
        pass
    for cmd in ranges:
        out = subprocess.run(cmd, capture_output=True, text=True,
                             timeout=60)
        if out.returncode == 0:
            msgs.append(out.stdout)
else:
    head = git("log", "-1", "--format=%B")
    if head:
        msgs.append(head)
for m in msgs:
    rules_on(m, "COMMIT-message", hits)

# T4 — the release body
if RELEASE_BODY:
    try:
        with open(RELEASE_BODY, encoding="utf-8", errors="replace") as fh:
            rules_on(fh.read(), "RELEASE-body", hits)
    except Exception as e:
        print("SECRET GATE: release body unreadable (%s) — fail closed"
              % type(e).__name__)
        sys.exit(2)

# ------------------------------------------------------------ verdict ---
if hits:
    print("SECRET GATE: FAIL — %d hit(s) (THE SECRET LAW: the push DIES)"
          % len(hits))
    seen = set()
    for where, rule, pref in hits:
        key = (where, rule)
        if key in seen:
            continue
        seen.add(key)
        print("  - %s: %s starts %r" % (where, rule, pref))
    sys.exit(1)

print("SECRET GATE: CLEAN (tracked files=%d scanned=%d literals=%d "
      "pre_push=%s body=%s)"
      % (len(paths), scanned_files, len(LITERALS), MODE_PRE_PUSH,
         bool(RELEASE_BODY)))
sys.exit(0)
