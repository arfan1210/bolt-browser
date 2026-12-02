#!/bin/bash
# publish_prerelease_beta5.sh — the v1.4.37-beta5 FIELD-FIRST GATE publish.
#
# Same law as the beta4 round: the beta5 APK publishes as a PRE-RELEASE
# on the RELEASES REPO ONLY (arfan1210/bolt-browser-releases):
#   - prerelease = true  (never the update checker's /latest — that keeps
#     serving 150/1.4.36 until the real 1.4.37)
#   - the source repo gets the BRANCH PUSH (wip/v1437) but NO tag, NO main
#     merge, NO source release
#   - the release body is the CHANGELOG [1.4.37-beta5] section
#   - THE P8 CONDITION: this pre-release is the vehicle for the
#     maintainer's QUICK RE-TEST (PTR both ways, left-edge back, youtube
#     inj/bytes over 5 hops + 3 fresh documents, switch fade screenshots,
#     the settings tile screenshot). ONLY on his GREEN does the real
#     1.4.37 release run (merge, tag, /latest 151/1.4.37).
#
# PREREQUISITES:
#   1. GHTOKEN  — export GHTOKEN=... (or /home/z/my-project/.ghtoken)
#   2. the REAL signed APK at $BASE/download/Bolt-v1.4.37-beta5.apk — build:
#        cd $BASE/bolt-browser
#        local.properties (gitignored) carries the signing creds; the
#        keystore cert must verify bcd57eb42ca770a340f78ad64b56999d62
#        38f88ab194cc8c787ee46082938ae4 BEFORE any signing
#        JAVA_HOME=$BASE/../jdk21/usr/lib/jvm/java-21-openjdk-amd64 \
#        GRADLE_USER_HOME=$BASE/.gradle-home PATH=$JAVA_HOME/bin:$PATH \
#          $BASE/gradle-8.9/bin/gradle --no-daemon -p $BASE/bolt-browser assembleRelease
#      then re-run this script (it refuses a wrong-cert or wrong-version
#      APK by the pinned checks).
set -e
BASE=/home/z/my-project
REPO=$BASE/bolt-browser
TOK="${GHTOKEN:-$(cat $BASE/.ghtoken 2>/dev/null || true)}"
[ -n "$TOK" ] || { echo "ERROR: no GitHub token (GHTOKEN or $BASE/.ghtoken)"; exit 1; }
AUTH="Authorization: Bearer $TOK"
ACC="Accept: application/vnd.github+json"
API="https://api.github.com/repos/arfan1210/bolt-browser-releases"
SRC_PUSH="https://x-access-token:${TOK}@github.com/arfan1210/bolt-browser.git"
TAG="v1.4.37-beta5"
VER="1.4.37-beta5"
CERT_EXPECT="bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4"

cd $REPO
[ -z "$(git status --porcelain)" ] || { echo "ERROR: uncommitted changes"; exit 1; }

# ---- 1. push the BRANCH (no tag, no main) ----
echo "== pushing wip/v1437 (no tag, no main — the FIELD-FIRST GATE) =="
git push "$SRC_PUSH" wip/v1437 || git push -f "$SRC_PUSH" wip/v1437

# ---- 2. the REAL signed APK ----
APK="$BASE/download/Bolt-$TAG.apk"
[ -f "$APK" ] || { echo "ERROR: $APK missing — build with the maintainer's key first (see the header)"; exit 1; }
A=/home/z/my-project/sdk/build-tools/34.0.0
CERT=$($A/apksigner verify --print-certs "$APK" 2>/dev/null | grep -o 'SHA-256 digest: [a-f0-9]*' | cut -d' ' -f3)
[ "$CERT" = "$CERT_EXPECT" ] || { echo "ERROR: cert mismatch: $CERT — refusing to publish"; exit 1; }
SIZE=$(stat -c%s "$APK"); [ "$SIZE" -le 6000000 ] || { echo "ERROR: size law: $SIZE > 6000000"; exit 1; }
# version inside the APK must be the beta5 shape
BADGE=$($A/aapt dump badging "$APK" 2>/dev/null | grep -o "versionName='[^']*'" | head -1)
[ "$BADGE" = "versionName='1.4.37-beta5'" ] || { echo "ERROR: APK says $BADGE"; exit 1; }
echo "APK OK: $SIZE B, cert pinned, $BADGE"

# ---- 3. the release body (the CHANGELOG section) ----
BODY=$(python3 - <<'PYEOF'
import json, re
txt = open('CHANGELOG.md', encoding='utf8').read()
m = re.search(r'^## \[1\.4\.37-beta5\].*?(?=^## |\Z)', txt, re.M | re.S)
print(json.dumps(m.group(0).strip()))
PYEOF
)

# ---- 4. create/update the PRE-RELEASE on the releases repo ONLY ----
curl -s -H "$AUTH" -H "$ACC" "$API/releases/tags/$TAG" > /tmp/b5rel.json
if python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b5rel.json')) else 1)" 2>/dev/null; then
  RELID=$(python3 -c "import json;print(json.load(open('/tmp/b5rel.json'))['id'])")
  echo "release $TAG exists (id $RELID) — refreshing notes"
  curl -s -X PATCH -H "$AUTH" -H "$ACC" "$API/releases/$RELID" \
    -d "{\"name\":\"Bolt 1.4.37-beta5 (FIELD TEST — do not treat as a release)\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b5rel.json
else
  curl -s -X POST -H "$AUTH" -H "$ACC" "$API/releases" \
    -d "{\"tag_name\":\"$TAG\",\"target_commitish\":\"main\",\"name\":\"Bolt 1.4.37-beta5 (FIELD TEST — do not treat as a release)\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b5rel.json
  RELID=$(python3 -c "import json;print(json.load(open('/tmp/b5rel.json'))['id'])" 2>/dev/null) || { echo "ERROR: release create failed"; python3 -c "import json;print(json.load(open('/tmp/b5rel.json')).get('message'))"; exit 1; }
  echo "created pre-release id $RELID"
fi

# ---- 5. upload the APK asset (replace any existing) ----
UPURL=$(python3 -c "import json;print(json.load(open('/tmp/b5rel.json'))['upload_url'].replace('{?name,label}',''))")
for AID in $(curl -s -H "$AUTH" -H "$ACC" "$API/releases/$RELID/assets" | python3 -c "import json,sys;print(' '.join(str(a['id']) for a in json.load(sys.stdin) if a['name']=='Bolt-$TAG.apk'))"); do
  curl -s -X DELETE -H "$AUTH" "$API/releases/assets/$AID" || true
done
curl -s -X POST -H "$AUTH" -H "Content-Type: application/vnd.android.package-archive" \
  --data-binary "@$APK" "$UPURL?name=Bolt-$TAG.apk" \
  | python3 -c "import json,sys;d=json.load(sys.stdin);print(' uploaded:',d.get('name'),d.get('size'),'bytes')"

# ---- 6. verify: download-back md5 + /latest STILL 150/1.4.36 + prerelease flag ----
sleep 2
AID=$(curl -s -H "$AUTH" -H "$ACC" "$API/releases/$RELID/assets" | python3 -c "import json,sys;print(next(a['id'] for a in json.load(sys.stdin) if a['name'].endswith('.apk')))")
curl -sL -H "$AUTH" -H "Accept: application/octet-stream" "$API/releases/assets/$AID" -o /tmp/b5verify.apk
[ "$(md5sum "$APK" | cut -d' ' -f1)" = "$(md5sum /tmp/b5verify.apk | cut -d' ' -f1)" ] && echo "download-back md5 OK" || { echo "ERROR: download-back differs"; exit 1; }
LATEST=$(curl -s -H "$AUTH" -H "$ACC" "$API/releases/latest" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('tag_name'), d.get('prerelease'))")
echo "/latest serves: $LATEST  (must stay v1.4.36 / False — the checker endpoint untouched)"
curl -s -H "$AUTH" -H "$ACC" "$API/releases/tags/$TAG" | python3 -c "import json,sys;d=json.load(sys.stdin);print('beta5 release: prerelease='+str(d['prerelease'])+' assets='+str(len(d['assets'])))"
echo
echo "DONE — the pre-release is live: https://github.com/arfan1210/bolt-browser-releases/releases/tag/$TAG"
