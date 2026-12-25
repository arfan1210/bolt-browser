#!/usr/bin/env python3
"""gitdata_push.py — the standing API push recipe (blob -> tree ->
commit -> update ref, force=false), from the CURRENT DISK state of the
named files. THE LAWS: the PAT rides the runtime env / $BASE/.ghtoken
(NEVER a remote URL, never committed — the TOKEN LAW);
scripts/secret_scan.py runs FIRST and must exit 0 (the HARD pre-push
gate — a hit means NO push); force=false (the ref never moves
backwards). usage: python3 scripts/gitdata_push.py "<commit message>"
<repo-relative-file> [<file>...]"""
import base64
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = "arfan1210/bolt-browser"
BRANCH = "wip/v1437"
API = "https://api.github.com/"


def die(msg):
    print("gitdata_push: " + msg)
    sys.exit(1)


def token():
    for env in ("GHTOKEN", "GITHUB_TOKEN", "GH_TOKEN"):
        v = os.environ.get(env)
        if v:
            return v
    p = "/home/z/my-project/.ghtoken"
    if os.path.isfile(p):
        return open(p).read().strip()
    die("no token (env GHTOKEN/GITHUB_TOKEN/GH_TOKEN or "
        "/home/z/my-project/.ghtoken)")


def api(method, path, body=None, die_on=None):
    cmd = ["curl", "-s", "-X", method, API + path,
           "-H", "Authorization: Bearer " + TOK,
           "-H", "Accept: application/vnd.github+json",
           "-H", "X-GitHub-Api-Version: 2022-11-28"]
    if body is not None:
        # the body rides a TEMP FILE (curl -d @file) — a large blob/commit
        # message as one argv element dies with E2BIG on this sandbox.
        bf = "/tmp/gitdata_body.json"
        with open(bf, "w", encoding="utf8") as fh:
            json.dump(body, fh)
        cmd += ["-d", "@" + bf]
    else:
        cmd += ["-d", "{}"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
    except Exception:
        j = {"_raw": r.stdout[:400], "_err": r.stderr[:200]}
    if die_on and isinstance(j, dict) and j.get("message") and die_on in str(j.get("message")):
        die("api %s %s -> %s" % (method, path, str(j)[:300]))
    return j


def main():
    if len(sys.argv) < 3:
        die("usage: gitdata_push.py \"<message>\" <file> [...]")
    message = sys.argv[1]
    files = sys.argv[2:]
    for f in files:
        if not os.path.isfile(os.path.join(ROOT, f)):
            die("missing file: " + f)

    # 0. THE HARD SECRET GATE (zero hits or NO push)
    scan = subprocess.run([sys.executable, "scripts/secret_scan.py"],
                          cwd=ROOT, capture_output=True, text=True)
    if scan.returncode != 0:
        print(scan.stdout[-2000:])
        print(scan.stderr[-500:])
        die("SECRET GATE: hits -> the push DIES (fix the flagged files first)")
    print("SECRET GATE: CLEAN")

    # 1. the branch head (the parent)
    ref = api("GET", "repos/%s/git/ref/heads/%s" % (REPO, BRANCH))
    if "object" not in ref:
        die("no ref: " + str(ref)[:200])
    head = ref["object"]["sha"]
    commit = api("GET", "repos/%s/git/commits/%s" % (REPO, head))
    base_tree = commit["tree"]["sha"]
    print("parent %s (tree %s)" % (head[:10], base_tree[:10]))

    # 2. blobs from the disk state
    tree = []
    for f in files:
        raw = open(os.path.join(ROOT, f), "rb").read()
        b = api("POST", "repos/%s/git/blobs" % REPO,
                {"content": base64.b64encode(raw).decode(),
                 "encoding": "base64"})
        if "sha" not in b:
            die("blob failed for " + f + ": " + str(b)[:200])
        tree.append({"path": f, "mode": "100644", "type": "blob",
                     "sha": b["sha"]})

    # 3. the tree (base_tree keeps every other file)
    t = api("POST", "repos/%s/git/trees" % REPO,
            {"base_tree": base_tree, "tree": tree})
    if "sha" not in t:
        die("tree failed: " + str(t)[:300])

    # 4. the commit
    c = api("POST", "repos/%s/git/commits" % REPO,
            {"message": message, "tree": t["sha"], "parents": [head]})
    if "sha" not in c:
        die("commit failed: " + str(c)[:300])

    # 5. update the ref, force=false
    u = api("PATCH", "repos/%s/git/refs/heads/%s" % (REPO, BRANCH),
            {"sha": c["sha"], "force": False})
    if "object" not in u or u.get("object", {}).get("sha") != c["sha"]:
        die("ref update failed: " + str(u)[:300])
    print("pushed %s -> %s @ %s (%d files)"
          % (BRANCH, c["sha"][:10], message.splitlines()[0][:80], len(files)))


if __name__ == "__main__":
    TOK = token()
    main()
