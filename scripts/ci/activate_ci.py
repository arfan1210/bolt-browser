#!/usr/bin/env python3
"""activate_ci.py — THE CI-MIGRATION ACTIVATION ONE-SHOT (the exact resume
point of the 2026-12-26 CI round; run it from the wip/v1437 checkout root in
a session AFTER the owner grants the standing PAT the Workflows + Secrets
repository permissions — see MAINTAINER.md's CI-migration record).

WHAT IT DOES (idempotent, safe to re-run):
  1. Re-verifies the keystone invariants from OUT-OF-BAND homes only
     (THE SECRET LAW — no literal rides this tracked file): the keystore
     file SHA-256 pin + the keytool cert-pin (alias bolt, colon form).
  2. Sets the FOUR GitHub Actions secrets on arfan1210/bolt-browser via
     the sealed-box API (libsodium): BOLT_KEYSTORE_BASE64 (base64 of the
     keystore file), BOLT_STORE_PASSWORD, BOLT_KEY_PASSWORD (PKCS12: the
     key rides the store password), RELEASES_PAT (the standing PAT itself —
     the workflow's cross-repo publish credential).
  3. Creates .github/workflows/release.yml on wip/v1437 from the STAGED
     copy scripts/ci/release.yml via the git-data API
     (blob -> tree -> commit -> update ref, force=false) — requires the
     PAT's "Workflows: read/write" permission (the round's 403 evidence).
  4. Verifies: the secrets API lists all four; the workflow file exists at
     the ref; prints the ci-test tag sequence that follows.

WHERE THE VALUES COME FROM (out-of-band, per THE SECRET LAW):
  - the PAT: env GHTOKEN/GH_TOKEN, or /home/z/my-project/.ghtoken, or
    /home/z/my-project/scripts/.gh_pat
  - the keystore: env BOLT_KEYSTORE, or /home/z/my-project/upload/bolt.keystore,
    or /home/z/my-project/bolt.keystore
  - the store/key password: env BOLT_STORE_PW, or the gitignored
    local.properties bolt.storePassword line
Nothing is ever printed (names + sizes only). Requires PyNaCl (the script
best-effort pip-installs it if missing).
"""
import base64
import json
import os
import subprocess
import sys
import tempfile

REPO = "arfan1210/bolt-browser"
BRANCH = "wip/v1437"
API = "https://api.github.com/"
KEYSTORE_SHA_PIN = "0eadc7c27a60a8f72a7b4fd54fd590a49e12aeaae42b658ee0f5f370edec3948"
CERT_PIN = "BC:D5:7E:B4:2C:A7:70:A3:40:F7:8A:D6:4B:56:99:9D:62:38:F8:8A:B1:94:CC:8C:78:7E:E4:60:82:93:8A:E4"
SECRETS = ["BOLT_KEYSTORE_BASE64", "BOLT_STORE_PASSWORD", "BOLT_KEY_PASSWORD", "RELEASES_PAT"]


def die(msg):
    print("activate_ci: " + msg)
    sys.exit(1)


def token():
    for env in ("GHTOKEN", "GH_TOKEN"):
        v = os.environ.get(env)
        if v:
            return v
    for p in ("/home/z/my-project/.ghtoken",
              "/home/z/my-project/scripts/.gh_pat"):
        if os.path.isfile(p):
            return open(p, encoding="utf8").read().strip()
    die("no token (env GHTOKEN/GH_TOKEN or the known homes)")


TOK = None
def api(method, path, body=None, want=(200, 201, 204)):
    global TOK
    cmd = ["curl", "-s", "-X", method, API + path,
           "-H", "Authorization: Bearer " + TOK,
           "-H", "Accept: application/vnd.github+json",
           "-H", "X-GitHub-Api-Version: 2022-11-28"]
    if body is not None:
        bf = "/tmp/activate_ci_body.json"
        with open(bf, "w", encoding="utf8") as fh:
            json.dump(body, fh)
        cmd += ["-d", "@" + bf]
    r = subprocess.run(cmd, capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
    except Exception:
        j = {"_raw": r.stdout[:300]}
    if isinstance(j, dict) and j.get("message") and "401" not in str(j.get("_raw", "")):
        pass  # messages are checked by the callers
    return j


def set_secret(name, value):
    """sealed-box encrypt + PUT the Actions secret; returns True on 201/204."""
    pk = api("GET", "repos/%s/actions/secrets/public-key" % REPO)
    if "key" not in pk:
        return False, "public-key: " + str(pk.get("message", pk))
    from nacl import encoding, public
    sealed = public.SealedBox(public.PublicKey(pk["key"], encoding.Base64Encoder()))
    enc = base64.b64encode(sealed.encrypt(value.encode())).decode()
    r = subprocess.run(
        ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-X", "PUT",
         API + "repos/%s/actions/secrets/%s" % (REPO, name),
         "-H", "Authorization: Bearer " + TOK,
         "-H", "Accept: application/vnd.github+json",
         "-d", json.dumps({"encrypted_value": enc, "key_id": pk["key_id"]})],
        capture_output=True, text=True)
    code = r.stdout.strip()
    return code in ("201", "204"), "HTTP %s" % code


def find_keystore():
    for p in (os.environ.get("BOLT_KEYSTORE", ""),
              "/home/z/my-project/upload/bolt.keystore",
              "/home/z/my-project/bolt.keystore"):
        if p and os.path.isfile(p):
            return p
    die("no keystore (env BOLT_KEYSTORE or the known homes)")


def find_store_password():
    v = os.environ.get("BOLT_STORE_PW", "")
    if v:
        return v
    lp = "local.properties"
    if os.path.isfile(lp):
        for line in open(lp, encoding="utf8", errors="replace"):
            if line.strip().startswith("bolt.storePassword"):
                return line.split("=", 1)[1].strip()
    die("no store password (env BOLT_STORE_PW or local.properties bolt.storePassword)")


def verify_keystore(ks_path, pw):
    import hashlib
    h = hashlib.sha256(open(ks_path, "rb").read()).hexdigest()
    if h != KEYSTORE_SHA_PIN:
        die("keystore sha256 %s != the pin — the WRONG keystore" % h)
    with tempfile.NamedTemporaryFile("w", suffix=".pw", delete=False) as fh:
        fh.write(pw)
        pwf = fh.name
    os.chmod(pwf, 0o600)
    r = subprocess.run(["keytool", "-list", "-keystore", ks_path,
                        "-storepass:file", pwf], capture_output=True, text=True)
    os.unlink(pwf)
    out = r.stdout
    if CERT_PIN.lower() not in out.replace(" ", "").lower():
        die("keytool cert-pin check failed (wrong password or a different cert)")
    print("keystone invariants: PINNED OK (sha256 + keytool cert pin, alias bolt)")


def main():
    global TOK
    if not os.path.isfile("scripts/ci/release.yml"):
        die("run from the wip/v1437 checkout root (scripts/ci/release.yml missing)")
    TOK = token()
    ks = find_keystore()
    pw = find_store_password()
    verify_keystore(ks, pw)

    # 1. pynacl
    try:
        import nacl  # noqa: F401
    except ImportError:
        r = subprocess.run([sys.executable, "-m", "pip", "install", "--quiet", "pynacl"],
                           capture_output=True, text=True)
        if r.returncode != 0:
            die("pynacl install failed — pip install pynacl first")

    # 2. the four secrets (values printed as NAME+len only)
    ks_b64 = base64.b64encode(open(ks, "rb").read()).decode()
    vals = {"BOLT_KEYSTORE_BASE64": ks_b64,
            "BOLT_STORE_PASSWORD": pw,
            "BOLT_KEY_PASSWORD": pw,
            "RELEASES_PAT": TOK}
    for name in SECRETS:
        ok, note = set_secret(name, vals[name])
        if not ok:
            die("secret %s failed (%s) — the PAT needs the Secrets: read/write permission" % (name, note))
        print("secret %s set (%d bytes)" % (name, len(vals[name])))

    # 3. the workflow file from the staged copy (git-data API, force=false)
    staged = open("scripts/ci/release.yml", "rb").read()
    blob = api("POST", "repos/%s/git/blobs" % REPO,
               {"content": base64.b64encode(staged).decode(), "encoding": "base64"})
    if "sha" not in blob:
        die("blob failed (the PAT's Workflows permission?): " + str(blob)[:300])
    ref = api("GET", "repos/%s/git/ref/heads/%s" % (REPO, BRANCH))
    if "object" not in ref:
        die("no branch ref: " + str(ref)[:200])
    head = ref["object"]["sha"]
    base_tree = api("GET", "repos/%s/git/commits/%s" % (REPO, head))["tree"]["sha"]
    t = api("POST", "repos/%s/git/trees" % REPO,
            {"base_tree": base_tree, "tree": [
                {"path": ".github/workflows/release.yml", "mode": "100644",
                 "type": "blob", "sha": blob["sha"]}]})
    if "sha" not in t:
        die("tree failed (the PAT needs Workflows: read/write): " + str(t)[:300])
    c = api("POST", "repos/%s/git/commits" % REPO,
            {"message": "P1b v1.4.37-ci (THE CI MIGRATION, activation): "
                        ".github/workflows/release.yml created from the staged "
                        "scripts/ci/release.yml (byte-identical) — the owner "
                        "granted the PAT Workflows+Secrets write; activate_ci.py "
                        "set the four Actions secrets (sealed box) and created "
                        "this commit. The ci-test tag sequence follows.",
             "tree": t["sha"], "parents": [head]})
    if "sha" not in c:
        die("commit failed: " + str(c)[:300])
    u = api("PATCH", "repos/%s/git/refs/heads/%s" % (REPO, BRANCH),
            {"sha": c["sha"], "force": False})
    if "object" not in u or u.get("object", {}).get("sha") != c["sha"]:
        die("ref update failed: " + str(u)[:300])
    print("workflow pushed: .github/workflows/release.yml @ %s" % c["sha"][:10])

    # 4. verify
    listed = api("GET", "repos/%s/actions/secrets" % REPO)
    names = [s["name"] for s in listed.get("secrets", [])] if "secrets" in listed else []
    missing = [n for n in SECRETS if n not in names]
    wf = api("GET", "repos/%s/contents/.github/workflows/release.yml?ref=%s" % (REPO, BRANCH))
    wf_ok = "sha" in wf
    print("verify: secrets=%s workflow=%s" % (", ".join(SECRETS) if not missing else
                                               "MISSING " + ",".join(missing),
                                               "present" if wf_ok else "ABSENT"))
    if missing or not wf_ok:
        die("verification incomplete — fix the missing pieces above")
    print("\nACTIVATION COMPLETE. The test sequence (the CI-migration record):")
    print(" 1. push the throwaway tag v1.4.37-ci-test1 at the wip head")
    print(" 2. watch the DRY SMOKE (build+gates+Robolectric, NOTHING published)")
    print(" 3. push v1.4.37-ci-test2 -> the FULL sign+publish path")
    print(" 4. delete both tags + any ci-test releases; record the cutover")


if __name__ == "__main__":
    main()
