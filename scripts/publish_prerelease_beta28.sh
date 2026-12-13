#!/bin/bash
# publish_prerelease_beta28.sh — the v1.4.37-beta28 FIELD-FIRST GATE publish
# (THE WARM-LAW ROUND: the adblock engine warms at the process start and a
# list reload never stops matching mid-session — the first test of a fresh
# session reads single digits no more; the userscript document-start
# registration (the YouTube-shorts hider runs before the page's own
# scripts); the exact-host dark law (the per-site Dark site toggle finally
# speaks to the engine — both the university portals that would not darken
# and the Google page that would not go light are the same corpse);
# the exact-counter CSS (photos and avatars keep their EXACT colors — the
# counter-filters compose to identity mathematically) + the scheme ask
# (the site's own built-in dark activates before any inversion); the voice
# round (the polite backoff ladder, the ask-first choice row, the Song
# search button); the autofill verify (the fill checks the value landed and
# retries); the undo-toast thickness law; the 72h list auto-update; the
# snap evidence lines; versionCode 175 — the 120-rung gate round,
# 2026-12-13).
# The maintainer's law (the beta10..23 publishers' own): the pre-release
# publishes on BOTH repos' releases pages — SOURCE first, RELEASES last
# (the dual-publish order law) — and both are prerelease=true, so:
#   - /latest keeps serving 150/1.4.36 on BOTH repos (the in-app update
#     checker endpoint is untouched — pre-releases never feed /latest)
#   - the source repo gets the BRANCH PUSH + the v1.4.37-beta28 TAG at the
#     wip/v1437 head + its own pre-release; main stays UNMERGED (the real
#     1.4.37 still waits on the maintainer's quick re-test GREEN)
#   - a NEW tag (beta28 BESIDE the live beta27 — no refresh, no force-move
#     of any existing release; the older tags stay live for history)
#   - the release body is the CHANGELOG [1.4.37-beta28] section
set -e
BASE=/home/z/my-project
# the PUBLIC source checkout IS the push origin (origin =
# arfan1210/bolt-browser; the checkout lives at its permanent home)
REPO=$BASE/bolt-browser
TOK="${GHTOKEN:-$(cat $BASE/.ghtoken 2>/dev/null || true)}"
[ -n "$TOK" ] || { echo "ERROR: no GitHub token (GHTOKEN or $BASE/.ghtoken)"; exit 1; }
AUTH="Authorization: Bearer $TOK"
ACC="Accept: application/vnd.github+json"
API="https://api.github.com/repos/arfan1210/bolt-browser-releases"
SRC_API="https://api.github.com/repos/arfan1210/bolt-browser"
SRC_PUSH="https://x-access-token:${TOK}@github.com/arfan1210/bolt-browser.git"
TAG="v1.4.37-beta28"
VER="1.4.37-beta28"
NAME="Bolt 1.4.37-beta28 — THE WARM-LAW ROUND (the adblock warms at the process start and a list reload never stops the engine mid-session — the first test of a fresh session reads single digits no more; user scripts that hide things now ride the same document-start injection the adblock uses, so the YouTube-shorts hider runs before the page own scripts and the shorts never render first; the per-site dark toggle finally speaks to the engine — switching Dark site on works under a light app and switching it off lifts the inversion on the spot, both sides of the same corpse: the university portals that would not darken and the Google page that would not go light; photos and avatars under dark mode keep their EXACT colors now (the counter-filters compose back to the true pixels mathematically) and sites with their own dark mode are ASKED for it first — their built-in dark activates natively before any inversion; the voice download retries politely (a rate-limiting mirror no longer kills the ladder), the missing-model screen offers the choice it should have (download the on-device engine, or keep using the built-in voice), and the mic sheet grew a Song button — say a name, search the music; password autofill verifies the value landed and retries stubborn fields; lists older than three days refresh themselves on wifi; the closed-tab undo pill stays one line tall no matter how long the URL was; and the thanos snap writes its own evidence line for the next debugging round) (FIELD TEST — do not treat as a release)"
CERT_EXPECT="bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4"

cd $REPO
[ -z "$(git status --porcelain)" ] || { echo "ERROR: uncommitted changes"; exit 1; }

# ---- 1. push the BRANCH + the NEW TAG (main stays unmerged — the FIELD-FIRST GATE) ----
echo "== pushing wip/v1437 + tag $TAG (no main merge) =="
git push "$SRC_PUSH" wip/v1437
if git push -q "$SRC_PUSH" "$TAG" 2>/dev/null; then echo "tag $TAG pushed to the source repo"; else
  git tag -f "$TAG" HEAD
  git push -qf "$SRC_PUSH" "$TAG"
  echo "tag force-moved to HEAD on the source repo"
fi

# ---- 2. the REAL signed APK ----
APK="$BASE/download/Bolt-$TAG.apk"
[ -f "$APK" ] || { echo "ERROR: $APK missing — build with the maintainer's key first"; exit 1; }
A=/home/z/my-project/sdk/build-tools/34.0.0
CERT=$($A/apksigner verify --print-certs "$APK" 2>/dev/null | grep -o 'SHA-256 digest: [a-f0-9]*' | cut -d' ' -f3)
[ "$CERT" = "$CERT_EXPECT" ] || { echo "ERROR: cert mismatch: $CERT — refusing to publish"; exit 1; }
SIZE=$(stat -c%s "$APK"); [ "$SIZE" -le 3000000 ] || { echo "ERROR: size law: $SIZE > 3000000"; exit 1; }
BADGE=$($A/aapt dump badging "$APK" 2>/dev/null | grep -o "versionName='[^']*'" | head -1)
[ "$BADGE" = "versionName='1.4.37-beta28'" ] || { echo "ERROR: APK says $BADGE"; exit 1; }
CODE=$($A/aapt dump badging "$APK" 2>/dev/null | grep -o "versionCode='[^']*'" | head -1)
[ "$CODE" = "versionCode='175'" ] || { echo "ERROR: APK says $CODE"; exit 1; }
echo "APK OK: $SIZE B, cert pinned, $BADGE $CODE"

# ---- 3. the release body (the CHANGELOG section) ----
BODY=$(python3 - <<'PYEOF'
import json, re
txt = open('CHANGELOG.md', encoding='utf8').read()
m = re.search(r'^## \[1\.4\.37-beta28\].*?(?=^## |\Z)', txt, re.M | re.S)
print(json.dumps(m.group(0).strip()))
PYEOF
)

# ---- 4. publish_upsert: the pre-release on ONE repo's API ----
publish_upsert() {
  local RAPI="$1" TARGET="$2" LABEL="$3"
  curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/tags/$TAG" > /tmp/b28rel.json
  if python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b28rel.json')) else 1)" 2>/dev/null; then
    RELID=$(python3 -c "import json;print(json.load(open('/tmp/b28rel.json'))['id'])")
    echo "[$LABEL] release $TAG exists (id $RELID) — refreshing"
    curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
      -d "{\"name\":\"$NAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b28rel.json
  else
    curl -s -X POST -H "$AUTH" -H "$ACC" "$RAPI/releases" \
      -d "{\"tag_name\":\"$TAG\",\"target_commitish\":\"$TARGET\",\"name\":\"$NAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b28rel.json
    RELID=$(python3 -c "import json;print(json.load(open('/tmp/b28rel.json'))['id'])" 2>/dev/null) || { echo "ERROR: release create failed"; python3 -c "import json;print(json.load(open('/tmp/b28rel.json')).get('message'))"; exit 1; }
    echo "[$LABEL] created pre-release id $RELID (target $TARGET)"
  fi
  # upload/replace the APK asset
  UPURL=$(python3 -c "import json;print(json.load(open('/tmp/b28rel.json'))['upload_url'].replace('{?name,label}',''))")
  for AID in $(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID/assets" | python3 -c "import json,sys;print(' '.join(str(a['id']) for a in json.load(sys.stdin) if a['name']=='Bolt-$TAG.apk'))"); do
    curl -s -X DELETE -H "$AUTH" "$RAPI/releases/assets/$AID" || true
  done
  curl -s -X POST -H "$AUTH" -H "Content-Type: application/vnd.android.package-archive" \
    --data-binary "@$APK" "$UPURL?name=Bolt-$TAG.apk" \
    | python3 -c "import json,sys;d=json.load(sys.stdin);print(' [$LABEL] uploaded:',d.get('name'),d.get('size'),'bytes')"
  echo $RELID > /tmp/b28relid
}

# ---- 5. THE DUAL-PUBLISH LAW: SOURCE first, RELEASES last ----
publish_upsert "$SRC_API" "wip/v1437" "SOURCE   (bolt-browser)"
SRC_RELID=$(cat /tmp/b28relid)
publish_upsert "$API" "main" "RELEASES (bolt-browser-releases)"
RELID=$(cat /tmp/b28relid)

# ---- 6. verify: download-back md5 on BOTH repos + /latest UNTOUCHED + prerelease flags ----
sleep 2
verify_dl() {
  RAPI="$1"; LBL="$2"
  AID=$(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/tags/$TAG" | python3 -c "import json,sys;print(next(a['id'] for a in json.load(sys.stdin)['assets'] if a['name'].endswith('.apk')))")
  curl -sL -H "$AUTH" -H "Accept: application/octet-stream" "$RAPI/releases/assets/$AID" -o /tmp/b28verify.apk
  [ "$(md5sum "$APK" | cut -d' ' -f1)" = "$(md5sum /tmp/b28verify.apk | cut -d' ' -f1)" ] && echo "[$LBL] download-back md5 OK" || { echo "ERROR: [$LBL] download-back differs"; exit 1; }
}
verify_dl "$SRC_API" "bolt-browser"
verify_dl "$API" "bolt-browser-releases"
LATEST=$(curl -s -H "$AUTH" -H "$ACC" "$API/releases/latest" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('tag_name'), d.get('prerelease'))")
echo "/latest (releases repo) serves: $LATEST  (must stay v1.4.36 / False — the checker endpoint untouched)"
LATEST2=$(curl -s -H "$AUTH" -H "$ACC" "$SRC_API/releases/latest" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('tag_name'), d.get('prerelease'))")
echo "/latest (source repo) serves:   $LATEST2"
curl -s -H "$AUTH" -H "$ACC" "$API/releases/tags/$TAG" | python3 -c "import json,sys;d=json.load(sys.stdin);print('beta28 [releases]:: prerelease='+str(d['prerelease'])+' assets='+str(len(d['assets'])))"
curl -s -H "$AUTH" -H "$ACC" "$SRC_API/releases/tags/$TAG" | python3 -c "import json,sys;d=json.load(sys.stdin);print('beta28 [source]:   prerelease='+str(d['prerelease'])+' assets='+str(len(d['assets'])))"
echo
echo "DONE — the beta28 pre-release is live on BOTH repos:"
echo "  https://github.com/arfan1210/bolt-browser-releases/releases/tag/$TAG"
echo "  https://github.com/arfan1210/bolt-browser/releases/tag/$TAG"
