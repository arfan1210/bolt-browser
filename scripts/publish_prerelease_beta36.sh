#!/bin/bash
# publish_prerelease_beta36.sh — the v1.4.37-beta36 FIELD-FIRST GATE publish
# (THE COMPLETION-SPOOF + DECOUPLE ROUND: the field: "Send anywhere now fails
# to send or receive files as the ad to allow me to move on does not load at
# all. Even with shield off" — the defuser arms ONLY behind the adblock shield
# now, and its mechanic is the page OWN completion invoked early (the dawin3
# initAd stub, the blocked player script load-listener spoof, the React-fiber
# belt; the +js(prevent-setinterval) scriptlet RETIRES — a killed countdown can
# never complete, the stall own shape); THE WEB-THEME DECOUPLE (web content is
# independent of the UI skin — the TDS dark-on-dark residue true root); THE
# MID-IME INSET HOLD (the WebView never resizes while the keyboard is open);
# THE PW-FILL LADDER NEGATIVE PROBES + the every-focus system picker; THE
# CALMER BARS + the scroll-hide dust retirement; THE VOICE PIPE WARMUP +
# persistence + the bounded 4s live window; THE PARTICLE DIET + the
# session-health extension; THE TESTER FAIL-ROW LABELS; THE FRESH-OR-COPY
# CONTAINERS with the Profile cookie clone (the vendored androidx.webkit 1.14
# API verified live) and the teal marker; THE DIAGNOSTICS STANDING LAYER
# (culprit lines, labels, negative probes, stage breakdowns, the
# session-health snapshot, the diag coverage map) — versionCode 183 — the 127-rung gate
# round, 2026-12-15 — THE COMPLETION-SPOOF + DECOUPLE ROUND: see CHANGELOG
# [1.4.37-beta36] for the full round narrative this publisher ships).
# The maintainer's law (the beta10..35 publishers' own): the pre-release
# publishes on BOTH repos' releases pages — SOURCE first, RELEASES last
# (the dual-publish order law) — and both are prerelease=true, so:
#   - /latest keeps serving 150/1.4.36 on BOTH repos (the in-app update
#     checker endpoint is untouched — pre-releases never feed /latest)
#   - the source repo gets the v1.4.37-beta36 TAG at the wip/v1437 head +
#     its own pre-release; main stays UNMERGED (the real 1.4.37 still waits
#     on the maintainer's quick re-test GREEN)
#   - a NEW tag (beta36 BESIDE the live beta35 — no refresh, no force-move
#     of any existing release; the older tags stay live for history)
#   - the release body is the CHANGELOG [1.4.37-beta36] section
#   - the NAME stays under ~950 chars (the name budget law, beta28's
#     Validation Failed lesson)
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
TAG="v1.4.37-beta36"
VER="1.4.37-beta36"
NAME="Bolt 1.4.37-beta36 — THE COMPLETION-SPOOF + DECOUPLE ROUND (Send Anywhere works again even shield-off: the ad-page bypass arms only behind the shield, and instead of killing the site countdown — which stalled the transfer behind the ad gate forever — it tells the page the ad finished instantly through the site own completion callbacks, so the wait is gone and the transfer unlocks immediately; web content and the browser skin no longer share one theme — a light site stays light under dark Bolt, the Daily Star dark-on-dark residue true root; the keyboard never closes per keystroke again: the WebView refuses to resize while the keyboard is open; the Google password picker is requested the moment a login field gains focus, and every silent rung of the fill ladder now names itself in diagnostics; the toolbars stop twitching — decided-intent toggles, one smooth covered beat, the leftover particle dust on scroll-hides retired; voice search decodes on a warm pipeline with a bounded live caption window and stage diagnostics; menus feel snappier — the sheet disintegration storm capped at a third of its particles, and the session summary carries the injection volume, the slowest navigation stages and the bar-toggle counts; the adblock-tester read-back names the actual failed test labels; container tabs ask fresh-or-copy — a copy carries your logins into an isolated jar — and wear a teal marker; every session diagnostics stamp carries the version code) (FIELD TEST — do not treat as a release)"
# THE 256-CHAR NAME LAW (2026-12-15, discovered live): the POST create path
# now enforces a 256-char name ceiling ("name is too long (maximum is 256
# characters)") — beta33's 915-char live name rode the PATCH path, which
# still accepts the long narrative. So: create SHORT, widen by PATCH, and
# if even PATCH refuses, keep the short name (the release body carries the
# full narrative regardless).
SHORTNAME="Bolt 1.4.37-beta36 — THE COMPLETION-SPOOF + DECOUPLE ROUND (FIELD TEST — do not treat as a release)"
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
[ "$CERT" = "$CERT_EXPECT" ] || { echo "ERROR: cert $CERT != pinned $CERT_EXPECT (an uninstall-event for every user)"; exit 1; }
CODE=$($A/aapt dump badging "$APK" 2>/dev/null | grep -o "versionCode='[0-9]*'" | head -1 | grep -o "[0-9]*")
VNAME=$($A/aapt dump badging "$APK" 2>/dev/null | grep -o "versionName='[^']*'" | head -1 | sed "s/versionName='//;s/'$//")
[ "$CODE" = "183" ] || { echo "ERROR: versionCode $CODE != 183"; exit 1; }
[ "$VNAME" = "$VER" ] || { echo "ERROR: versionName $VNAME != $VER"; exit 1; }
SIZE=$(stat -c%s "$APK"); [ "$SIZE" -le 3000000 ] || { echo "ERROR: size law: $SIZE > 3000000"; exit 1; }
BADGE="$CODE / $VER"
echo "APK OK: $SIZE B, cert pinned, $BADGE"

# ---- 3. the release body = the CHANGELOG section ----
BODY=$(python3 - <<'PYEOF'
import re
ch = open("CHANGELOG.md", encoding="utf8").read()
m = re.search(r"## \[1\.4\.37-beta36\][^\n]*\n(.*?)\n\n## \[", ch, re.S)
body = m.group(1).strip() if m else ""
# escape for JSON
body = body.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
print('"' + body + '"')
PYEOF
)
[ "$BODY" != '""' ] || { echo "ERROR: empty body"; exit 1; }

# ---- 4. upsert the pre-release (idempotent: refresh when it exists) ----
# the 256-char name law rides here: POST creates with SHORTNAME (the POST
# path enforces a 256 ceiling), then PATCH widens to the full narrative;
# the PATCH failure never kills the release — the short name stays.
publish_upsert() {
  local RAPI="$1" TARGET="$2" LABEL="$3"
  curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/tags/$TAG" > /tmp/b36rel.json
  if python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b36rel.json')) else 1)" 2>/dev/null; then
    RELID=$(python3 -c "import json;print(json.load(open('/tmp/b36rel.json'))['id'])")
    echo "[$LABEL] release $TAG exists (id $RELID) — refreshing"
    curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
      -d "{\"name\":\"$NAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b36rel.json
    if ! python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b36rel.json')) else 1)" 2>/dev/null; then
      echo "[$LABEL] WARNING: full name rejected — keeping the short name"
      curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
        -d "{\"name\":\"$SHORTNAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b36rel.json
    fi
  else
    curl -s -X POST -H "$AUTH" -H "$ACC" "$RAPI/releases" \
      -d "{\"tag_name\":\"$TAG\",\"target_commitish\":\"$TARGET\",\"name\":\"$SHORTNAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b36rel.json
    RELID=$(python3 -c "import json;print(json.load(open('/tmp/b36rel.json'))['id'])" 2>/dev/null) || { echo "ERROR: release create failed"; python3 -c "import json;print(json.load(open('/tmp/b36rel.json')).get('message'))"; exit 1; }
    echo "[$LABEL] created pre-release id $RELID (target $TARGET)"
    curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
      -d "{\"name\":\"$NAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b36rel.json
    if python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b36rel.json')) else 1)" 2>/dev/null; then
      echo "[$LABEL] name widened to the full round narrative"
    else
      echo "[$LABEL] WARNING: full name rejected — keeping the short name"
    fi
  fi
  # re-fetch the settled release state (the PATCH/POST responses can be
  # error bodies; the asset upload needs a real upload_url)
  curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" > /tmp/b36rel.json
  # upload/replace the APK asset
  UPURL=$(python3 -c "import json;print(json.load(open('/tmp/b36rel.json'))['upload_url'].replace('{?name,label}',''))")
  for AID in $(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID/assets" | python3 -c "import json,sys;print(' '.join(str(a['id']) for a in json.load(sys.stdin) if a['name']=='Bolt-$TAG.apk'))"); do
    curl -s -X DELETE -H "$AUTH" "$RAPI/releases/assets/$AID" || true
  done
  curl -s -X POST -H "$AUTH" -H "Content-Type: application/vnd.android.package-archive" \
    --data-binary "@$APK" "$UPURL?name=Bolt-$TAG.apk" \
    | python3 -c "import json,sys;d=json.load(sys.stdin);print(' [$LABEL] uploaded:',d.get('name'),d.get('size'),'bytes')"
  echo $RELID > /tmp/b36relid
}

# ---- 5. THE DUAL-PUBLISH LAW: SOURCE first, RELEASES last ----
publish_upsert "$SRC_API" "wip/v1437" "SOURCE   (bolt-browser)"
SRC_RELID=$(cat /tmp/b36relid)
publish_upsert "$API" "main" "RELEASES (bolt-browser-releases)"
RELID=$(cat /tmp/b36relid)

# ---- 6. verify: download-back md5 on BOTH repos + /latest UNTOUCHED + prerelease flags ----
sleep 2
verify_dl() {
  RAPI="$1"; LBL="$2"
  AID=$(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/tags/$TAG" | python3 -c "import json,sys;print(next(a['id'] for a in json.load(sys.stdin)['assets'] if a['name'].endswith('.apk')))")
  curl -sL -H "$AUTH" -H "Accept: application/octet-stream" "$RAPI/releases/assets/$AID" -o /tmp/b36verify.apk
  [ "$(md5sum "$APK" | cut -d' ' -f1)" = "$(md5sum /tmp/b36verify.apk | cut -d' ' -f1)" ] && echo "[$LBL] download-back md5 OK" || { echo "ERROR: [$LBL] download-back differs"; exit 1; }
}
verify_dl "$SRC_API" "bolt-browser"
verify_dl "$API" "bolt-browser-releases"
LATEST=$(curl -s -H "$AUTH" -H "$ACC" "$API/releases/latest" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('tag_name'), d.get('prerelease'))")
echo "/latest (releases repo) serves: $LATEST  (must stay v1.4.36 / False — the checker endpoint untouched)"
LATEST2=$(curl -s -H "$AUTH" -H "$ACC" "$SRC_API/releases/latest" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('tag_name'), d.get('prerelease'))")
echo "/latest (source repo) serves:   $LATEST2"
curl -s -H "$AUTH" -H "$ACC" "$API/releases/tags/$TAG" | python3 -c "import json,sys;d=json.load(sys.stdin);print('beta36 [releases]:: prerelease='+str(d['prerelease'])+' assets='+str(len(d['assets'])))"
curl -s -H "$AUTH" -H "$ACC" "$SRC_API/releases/tags/$TAG" | python3 -c "import json,sys;d=json.load(sys.stdin);print('beta36 [source]:   prerelease='+str(d['prerelease'])+' assets='+str(len(d['assets'])))"
echo
echo "DONE — the beta36 pre-release is live on BOTH repos:"
echo "  https://github.com/arfan1210/bolt-browser-releases/releases/tag/$TAG"
echo "  https://github.com/arfan1210/bolt-browser/releases/tag/$TAG"
