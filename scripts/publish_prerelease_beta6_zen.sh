#!/bin/bash
# publish_prerelease_beta6_zen.sh — the v1.4.37-beta6 FIELD-FIRST GATE
# publish, WIP 7 EDITION (THE ZEN CALM REFACTOR — the SECOND beta6
# refresh, versionCode 153). The maintainer's ask: the SAME beta6
# pre-releases on BOTH repos are REFRESHED — the tag moves to the wip7
# head, the APK asset replaced with the calm build, both stay
# prerelease=true (so /latest keeps serving 150/1.4.36 — the in-app
# checker untouched); main stays UNMERGED (the real 1.4.37 still waits
# on the re-test GREEN). Mechanics: the beta6 publisher verbatim (the
# upsert path already handles the existing releases; only the NAME
# changed).
#
# Same law as beta5 with ONE widening the maintainer asked for explicitly
# ("execute the release pipeline to push the tag and APK to BOTH repos
# simultaneously"): the beta6 pre-release publishes on BOTH repos'
# releases pages — SOURCE first, RELEASES last (the dual-publish order
# law) — and BOTH are prerelease=true, so:
#   - /latest keeps serving 150/1.4.36 on BOTH repos (the in-app update
#     checker endpoint is untouched — pre-releases never feed /latest)
#   - the source repo gets the BRANCH PUSH + the v1.4.37-beta6 TAG at the
#     wip/v1437 head + its own pre-release; main stays UNMERGED (the real
#     1.4.37 still waits on the maintainer's quick re-test GREEN)
#   - the release body is the CHANGELOG [1.4.37-beta6] section
#
# PREREQUISITES:
#   1. GHTOKEN  — export GHTOKEN=... (or /home/z/my-project/.ghtoken)
#   2. the REAL signed APK at $BASE/download/Bolt-v1.4.37-beta6.apk — build:
#        cd $BASE/bolt-browser && git status --porcelain must be EMPTY
#        JAVA_HOME=/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64 \
#        GRADLE_USER_HOME=$BASE/.gradle-home PATH=$JAVA_HOME/bin:$PATH \
#          $BASE/gradle-8.9/bin/gradle --no-daemon -p $BASE/bolt-browser assembleRelease
#      then cp app/build/outputs/apk/release/app-release.apk \
#            $BASE/download/Bolt-v1.4.37-beta6.apk
#      (the keystore cert must verify bcd57eb42ca770a340f78ad64b56999d62
#      38f88ab194cc8c787ee46082938ae4 BEFORE any signing — the script
#      refuses a wrong-cert or wrong-version APK by the pinned checks)
set -e
BASE=/home/z/my-project
REPO=$BASE/bolt-browser
TOK="${GHTOKEN:-$(cat $BASE/.ghtoken 2>/dev/null || true)}"
[ -n "$TOK" ] || { echo "ERROR: no GitHub token (GHTOKEN or $BASE/.ghtoken)"; exit 1; }
AUTH="Authorization: Bearer $TOK"
ACC="Accept: application/vnd.github+json"
API="https://api.github.com/repos/arfan1210/bolt-browser-releases"
SRC_API="https://api.github.com/repos/arfan1210/bolt-browser"
SRC_PUSH="https://x-access-token:${TOK}@github.com/arfan1210/bolt-browser.git"
TAG="v1.4.37-beta6"
VER="1.4.37-beta6"
NAME="Bolt 1.4.37-beta6 — THE ZEN CALM REFACTOR (FIELD TEST — do not treat as a release)"
CERT_EXPECT="bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4"

cd $REPO
[ -z "$(git status --porcelain)" ] || { echo "ERROR: uncommitted changes"; exit 1; }

# ---- 1. push the BRANCH + the TAG (the maintainer's BOTH-repos ask; main stays unmerged) ----
echo "== pushing wip/v1437 + tag $TAG (no main merge — the FIELD-FIRST GATE) =="
git push "$SRC_PUSH" wip/v1437
git tag -f "$TAG" 2>/dev/null || true
if git push -q "$SRC_PUSH" "$TAG" 2>/dev/null; then echo "tag pushed to the source repo"; else
  # the tag may exist pointing at an older commit — force-move it to HEAD
  git tag -f "$TAG" HEAD
  git push -qf "$SRC_PUSH" "$TAG"
  echo "tag force-moved to HEAD on the source repo"
fi

# ---- 2. the REAL signed APK ----
APK="$BASE/download/Bolt-$TAG.apk"
[ -f "$APK" ] || { echo "ERROR: $APK missing — build with the maintainer's key first (see the header)"; exit 1; }
A=/home/z/my-project/sdk/build-tools/34.0.0
CERT=$($A/apksigner verify --print-certs "$APK" 2>/dev/null | grep -o 'SHA-256 digest: [a-f0-9]*' | cut -d' ' -f3)
[ "$CERT" = "$CERT_EXPECT" ] || { echo "ERROR: cert mismatch: $CERT — refusing to publish"; exit 1; }
SIZE=$(stat -c%s "$APK"); [ "$SIZE" -le 6000000 ] || { echo "ERROR: size law: $SIZE > 6000000"; exit 1; }
BADGE=$($A/aapt dump badging "$APK" 2>/dev/null | grep -o "versionName='[^']*'" | head -1)
[ "$BADGE" = "versionName='1.4.37-beta6'" ] || { echo "ERROR: APK says $BADGE"; exit 1; }
CODE=$($A/aapt dump badging "$APK" 2>/dev/null | grep -o "versionCode='[^']*'" | head -1)
echo "APK OK: $SIZE B, cert pinned, $BADGE $CODE"

# ---- 3. the release body (the CHANGELOG section) ----
BODY=$(python3 - <<'PYEOF'
import json, re
txt = open('CHANGELOG.md', encoding='utf8').read()
m = re.search(r'^## \[1\.4\.37-beta6\].*?(?=^## |\Z)', txt, re.M | re.S)
print(json.dumps(m.group(0).strip()))
PYEOF
)

# ---- 4. publish_upsert: the pre-release on ONE repo's API ----
publish_upsert() {
  local RAPI="$1" TARGET="$2" LABEL="$3"
  curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/tags/$TAG" > /tmp/b6rel.json
  if python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b6rel.json')) else 1)" 2>/dev/null; then
    RELID=$(python3 -c "import json;print(json.load(open('/tmp/b6rel.json'))['id'])")
    echo "[$LABEL] release $TAG exists (id $RELID) — refreshing"
    curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
      -d "{\"name\":\"$NAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b6rel.json
  else
    curl -s -X POST -H "$AUTH" -H "$ACC" "$RAPI/releases" \
      -d "{\"tag_name\":\"$TAG\",\"target_commitish\":\"$TARGET\",\"name\":\"$NAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b6rel.json
    RELID=$(python3 -c "import json;print(json.load(open('/tmp/b6rel.json'))['id'])" 2>/dev/null) || { echo "ERROR: release create failed"; python3 -c "import json;print(json.load(open('/tmp/b6rel.json')).get('message'))"; exit 1; }
    echo "[$LABEL] created pre-release id $RELID (target $TARGET)"
  fi
  # upload/replace the APK asset
  UPURL=$(python3 -c "import json;print(json.load(open('/tmp/b6rel.json'))['upload_url'].replace('{?name,label}',''))")
  for AID in $(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID/assets" | python3 -c "import json,sys;print(' '.join(str(a['id']) for a in json.load(sys.stdin) if a['name']=='Bolt-$TAG.apk'))"); do
    curl -s -X DELETE -H "$AUTH" "$RAPI/releases/assets/$AID" || true
  done
  curl -s -X POST -H "$AUTH" -H "Content-Type: application/vnd.android.package-archive" \
    --data-binary "@$APK" "$UPURL?name=Bolt-$TAG.apk" \
    | python3 -c "import json,sys;d=json.load(sys.stdin);print(' [$LABEL] uploaded:',d.get('name'),d.get('size'),'bytes')"
  echo $RELID > /tmp/b6relid
}

# ---- 5. THE DUAL-PUBLISH LAW: SOURCE first, RELEASES last ----
publish_upsert "$SRC_API" "wip/v1437" "SOURCE   (bolt-browser)"
SRC_RELID=$(cat /tmp/b6relid)
publish_upsert "$API" "main" "RELEASES (bolt-browser-releases)"
RELID=$(cat /tmp/b6relid)

# ---- 6. verify: download-back md5 on BOTH repos + /latest UNTOUCHED + prerelease flags ----
sleep 2
verify_dl() {
  RAPI="$1"; LBL="$2"
  AID=$(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/tags/$TAG" | python3 -c "import json,sys;print(next(a['id'] for a in json.load(sys.stdin)['assets'] if a['name'].endswith('.apk')))")
  curl -sL -H "$AUTH" -H "Accept: application/octet-stream" "$RAPI/releases/assets/$AID" -o /tmp/b6verify.apk
  [ "$(md5sum "$APK" | cut -d' ' -f1)" = "$(md5sum /tmp/b6verify.apk | cut -d' ' -f1)" ] && echo "[$LBL] download-back md5 OK" || { echo "ERROR: [$LBL] download-back differs"; exit 1; }
}
verify_dl "$SRC_API" "bolt-browser"
verify_dl "$API" "bolt-browser-releases"
LATEST=$(curl -s -H "$AUTH" -H "$ACC" "$API/releases/latest" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('tag_name'), d.get('prerelease'))")
echo "/latest (releases repo) serves: $LATEST  (must stay v1.4.36 / False — the checker endpoint untouched)"
LATEST2=$(curl -s -H "$AUTH" -H "$ACC" "$SRC_API/releases/latest" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('tag_name'), d.get('prerelease'))")
echo "/latest (source repo) serves:   $LATEST2"
curl -s -H "$AUTH" -H "$ACC" "$API/releases/tags/$TAG" | python3 -c "import json,sys;d=json.load(sys.stdin);print('beta6 [releases]: prerelease='+str(d['prerelease'])+' assets='+str(len(d['assets'])))"
curl -s -H "$AUTH" -H "$ACC" "$SRC_API/releases/tags/$TAG" | python3 -c "import json,sys;d=json.load(sys.stdin);print('beta6 [source]:   prerelease='+str(d['prerelease'])+' assets='+str(len(d['assets'])))"
echo
echo "DONE — the pre-release is live on BOTH repos:"
echo "  https://github.com/arfan1210/bolt-browser-releases/releases/tag/$TAG"
echo "  https://github.com/arfan1210/bolt-browser/releases/tag/$TAG"
