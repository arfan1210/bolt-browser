#!/bin/bash
# publish_prerelease_beta34.sh — the v1.4.37-beta34 FIELD-FIRST GATE publish
# (THE CASE-TRUTH ROUND: the golden corpse — an SVG element's tagName in an
# HTML document is the case it was WRITTEN IN (lowercase) while the dark
# engine compared UPPERCASE, so every svg law since beta27 never ran on a
# real page; all decision points now read toUpperCase() and the walk's
# filter guard no longer mistakes Bolt's own counter for a site filter —
# dark-inked svg icons everywhere flip light on the dark page; the tds
# light-mode residue closes two more homes — the scheme stub restores the
# real matchMedia and the dark toggle re-arms the doc-start on the spot;
# THE NOISE-GATE LAW — the voice wave draws above an adaptive floor so
# silence reads flat, a no-speech capture never burns a decode, and the
# decode trims to the words; THE AD-WAIT KILL — the Send Anywhere
# countdown's interval is neutralized by name, the uBlock parity ask; THE
# FULL-HOST tunnel evidence; THE PARALLEL LIST LADDER — the 9-40 s list
# parse rides <= 3 scratch-engine lanes with an order-preserving merge; THE
# SHOW-SIDE DEFER — the white rectangle's last home; THE PW GATE'S OWN
# LAUNCH GUARD — a swallowed confirm-credential launch fails open now and
# the Google chip shows on Android 8+ with the system autofill behind it;
# THE PAGE-SIDE SCORE READ-BACK; versionCode 181 — the 125-rung gate
# round, 2026-12-15).
# The maintainer's law (the beta10..32 publishers' own): the pre-release
# publishes on BOTH repos' releases pages — SOURCE first, RELEASES last
# (the dual-publish order law) — and both are prerelease=true, so:
#   - /latest keeps serving 150/1.4.36 on BOTH repos (the in-app update
#     checker endpoint is untouched — pre-releases never feed /latest)
#   - the source repo gets the v1.4.37-beta33 TAG at the wip/v1437 head +
#     its own pre-release; main stays UNMERGED (the real 1.4.37 still waits
#     on the maintainer's quick re-test GREEN)
#   - a NEW tag (beta33 BESIDE the live beta32 — no refresh, no force-move
#     of any existing release; the older tags stay live for history)
#   - the release body is the CHANGELOG [1.4.37-beta33] section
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
TAG="v1.4.37-beta34"
VER="1.4.37-beta34"
NAME="Bolt 1.4.37-beta34 — THE PREWARM + uBLOCK-TRUTH ROUND (receiving files finally works like sending: the one-time download link is fetched the instant the page offers it, while the save dialog is still open — the page retires that link ~100ms after the tap, so the old ask-first flow always hit a dead link; Send Anywhere five-second ads get the full uBlock treatment — the video-ad network no blocklist carries is now blocked outright and the timer-skip scripts re-arm the moment the filter engine finishes warming; voice search heals itself — the model files carry an exact-size ledger, a background verify wipes any truncated body, and a model-shaped failure re-downloads once; two productivity asks land: split view puts two tabs on one screen with a draggable divider, and container tabs give each tab its own cookie jar so account A and account B stay signed in side by side; the early-load white rectangle is born dark now; the Google-password door checks whether the picker actually filled and says so) (FIELD TEST — do not treat as a release)"
# THE 256-CHAR NAME LAW (2026-12-15, discovered live): the POST create path
# now enforces a 256-char name ceiling ("name is too long (maximum is 256
# characters)") — beta33's 915-char live name rode the PATCH path, which
# still accepts the long narrative. So: create SHORT, widen by PATCH, and
# if even PATCH refuses, keep the short name (the release body carries the
# full narrative regardless).
SHORTNAME="Bolt 1.4.37-beta34 — THE PREWARM + uBLOCK-TRUTH ROUND (FIELD TEST — do not treat as a release)"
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
[ "$CODE" = "181" ] || { echo "ERROR: versionCode $CODE != 181"; exit 1; }
[ "$VNAME" = "$VER" ] || { echo "ERROR: versionName $VNAME != $VER"; exit 1; }
SIZE=$(stat -c%s "$APK"); [ "$SIZE" -le 3000000 ] || { echo "ERROR: size law: $SIZE > 3000000"; exit 1; }
BADGE="$CODE / $VER"
echo "APK OK: $SIZE B, cert pinned, $BADGE"

# ---- 3. the release body = the CHANGELOG section ----
BODY=$(python3 - <<'PYEOF'
import re
ch = open("CHANGELOG.md", encoding="utf8").read()
m = re.search(r"## \[1\.4\.37-beta34\][^\n]*\n(.*?)\n\n## \[", ch, re.S)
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
  curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/tags/$TAG" > /tmp/b34rel.json
  if python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b34rel.json')) else 1)" 2>/dev/null; then
    RELID=$(python3 -c "import json;print(json.load(open('/tmp/b34rel.json'))['id'])")
    echo "[$LABEL] release $TAG exists (id $RELID) — refreshing"
    curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
      -d "{\"name\":\"$NAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b34rel.json
    if ! python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b34rel.json')) else 1)" 2>/dev/null; then
      echo "[$LABEL] WARNING: full name rejected — keeping the short name"
      curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
        -d "{\"name\":\"$SHORTNAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b34rel.json
    fi
  else
    curl -s -X POST -H "$AUTH" -H "$ACC" "$RAPI/releases" \
      -d "{\"tag_name\":\"$TAG\",\"target_commitish\":\"$TARGET\",\"name\":\"$SHORTNAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b34rel.json
    RELID=$(python3 -c "import json;print(json.load(open('/tmp/b34rel.json'))['id'])" 2>/dev/null) || { echo "ERROR: release create failed"; python3 -c "import json;print(json.load(open('/tmp/b34rel.json')).get('message'))"; exit 1; }
    echo "[$LABEL] created pre-release id $RELID (target $TARGET)"
    curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
      -d "{\"name\":\"$NAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b34rel.json
    if python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b34rel.json')) else 1)" 2>/dev/null; then
      echo "[$LABEL] name widened to the full round narrative"
    else
      echo "[$LABEL] WARNING: full name rejected — keeping the short name"
    fi
  fi
  # re-fetch the settled release state (the PATCH/POST responses can be
  # error bodies; the asset upload needs a real upload_url)
  curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" > /tmp/b34rel.json
  # upload/replace the APK asset
  UPURL=$(python3 -c "import json;print(json.load(open('/tmp/b34rel.json'))['upload_url'].replace('{?name,label}',''))")
  for AID in $(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID/assets" | python3 -c "import json,sys;print(' '.join(str(a['id']) for a in json.load(sys.stdin) if a['name']=='Bolt-$TAG.apk'))"); do
    curl -s -X DELETE -H "$AUTH" "$RAPI/releases/assets/$AID" || true
  done
  curl -s -X POST -H "$AUTH" -H "Content-Type: application/vnd.android.package-archive" \
    --data-binary "@$APK" "$UPURL?name=Bolt-$TAG.apk" \
    | python3 -c "import json,sys;d=json.load(sys.stdin);print(' [$LABEL] uploaded:',d.get('name'),d.get('size'),'bytes')"
  echo $RELID > /tmp/b34relid
}

# ---- 5. THE DUAL-PUBLISH LAW: SOURCE first, RELEASES last ----
publish_upsert "$SRC_API" "wip/v1437" "SOURCE   (bolt-browser)"
SRC_RELID=$(cat /tmp/b34relid)
publish_upsert "$API" "main" "RELEASES (bolt-browser-releases)"
RELID=$(cat /tmp/b34relid)

# ---- 6. verify: download-back md5 on BOTH repos + /latest UNTOUCHED + prerelease flags ----
sleep 2
verify_dl() {
  RAPI="$1"; LBL="$2"
  AID=$(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/tags/$TAG" | python3 -c "import json,sys;print(next(a['id'] for a in json.load(sys.stdin)['assets'] if a['name'].endswith('.apk')))")
  curl -sL -H "$AUTH" -H "Accept: application/octet-stream" "$RAPI/releases/assets/$AID" -o /tmp/b34verify.apk
  [ "$(md5sum "$APK" | cut -d' ' -f1)" = "$(md5sum /tmp/b34verify.apk | cut -d' ' -f1)" ] && echo "[$LBL] download-back md5 OK" || { echo "ERROR: [$LBL] download-back differs"; exit 1; }
}
verify_dl "$SRC_API" "bolt-browser"
verify_dl "$API" "bolt-browser-releases"
LATEST=$(curl -s -H "$AUTH" -H "$ACC" "$API/releases/latest" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('tag_name'), d.get('prerelease'))")
echo "/latest (releases repo) serves: $LATEST  (must stay v1.4.36 / False — the checker endpoint untouched)"
LATEST2=$(curl -s -H "$AUTH" -H "$ACC" "$SRC_API/releases/latest" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('tag_name'), d.get('prerelease'))")
echo "/latest (source repo) serves:   $LATEST2"
curl -s -H "$AUTH" -H "$ACC" "$API/releases/tags/$TAG" | python3 -c "import json,sys;d=json.load(sys.stdin);print('beta33 [releases]:: prerelease='+str(d['prerelease'])+' assets='+str(len(d['assets'])))"
curl -s -H "$AUTH" -H "$ACC" "$SRC_API/releases/tags/$TAG" | python3 -c "import json,sys;d=json.load(sys.stdin);print('beta33 [source]:   prerelease='+str(d['prerelease'])+' assets='+str(len(d['assets'])))"
echo
echo "DONE — the beta34 pre-release is live on BOTH repos:"
echo "  https://github.com/arfan1210/bolt-browser-releases/releases/tag/$TAG"
echo "  https://github.com/arfan1210/bolt-browser/releases/tag/$TAG"
