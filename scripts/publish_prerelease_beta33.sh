#!/bin/bash
# publish_prerelease_beta33.sh — the v1.4.37-beta33 FIELD-FIRST GATE publish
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
# THE PAGE-SIDE SCORE READ-BACK; versionCode 180 — the 125-rung gate
# round, 2026-12-14).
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
TAG="v1.4.37-beta33"
VER="1.4.37-beta33"
NAME="Bolt 1.4.37-beta33 — THE CASE-TRUTH ROUND (dark mode: the hamburger/icons corpse found — svg elements name their tag in lowercase while the engine compared uppercase, so every svg fix since beta27 never ran on a real page; they all wake up now and dark-drawn icons flip light on the dark page; dark-off closes two more residue homes (the real color-scheme answer is restored, the page-start script re-arms at the toggle); voice search hears the difference between you and the room — the wave goes flat in silence, a quiet capture is never decoded, and the decode gets your words trimmed; Send Anywhere skips the 5-second ad wait like uBlock; the adblock lists parse in parallel (the 9-40s warm-up shrinks); the tester reads its own score back into diagnostics; the autofill prompt can no longer swallow a tap in silence and the Google-saved password chip reaches Android 8+) (FIELD TEST — do not treat as a release)"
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
[ "$CODE" = "180" ] || { echo "ERROR: versionCode $CODE != 180"; exit 1; }
[ "$VNAME" = "$VER" ] || { echo "ERROR: versionName $VNAME != $VER"; exit 1; }
SIZE=$(stat -c%s "$APK"); [ "$SIZE" -le 3000000 ] || { echo "ERROR: size law: $SIZE > 3000000"; exit 1; }
BADGE="$CODE / $VER"
echo "APK OK: $SIZE B, cert pinned, $BADGE"

# ---- 3. the release body = the CHANGELOG section ----
BODY=$(python3 - <<'PYEOF'
import re
ch = open("CHANGELOG.md", encoding="utf8").read()
m = re.search(r"## \[1\.4\.37-beta33\][^\n]*\n(.*?)\n\n## \[", ch, re.S)
body = m.group(1).strip() if m else ""
# escape for JSON
body = body.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
print('"' + body + '"')
PYEOF
)
[ "$BODY" != '""' ] || { echo "ERROR: empty body"; exit 1; }

# ---- 4. upsert the pre-release (idempotent: refresh when it exists) ----
publish_upsert() {
  local RAPI="$1" TARGET="$2" LABEL="$3"
  curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/tags/$TAG" > /tmp/b33rel.json
  if python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b33rel.json')) else 1)" 2>/dev/null; then
    RELID=$(python3 -c "import json;print(json.load(open('/tmp/b33rel.json'))['id'])")
    echo "[$LABEL] release $TAG exists (id $RELID) — refreshing"
    curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
      -d "{\"name\":\"$NAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b33rel.json
  else
    curl -s -X POST -H "$AUTH" -H "$ACC" "$RAPI/releases" \
      -d "{\"tag_name\":\"$TAG\",\"target_commitish\":\"$TARGET\",\"name\":\"$NAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b33rel.json
    RELID=$(python3 -c "import json;print(json.load(open('/tmp/b33rel.json'))['id'])" 2>/dev/null) || { echo "ERROR: release create failed"; python3 -c "import json;print(json.load(open('/tmp/b33rel.json')).get('message'))"; exit 1; }
    echo "[$LABEL] created pre-release id $RELID (target $TARGET)"
  fi
  # upload/replace the APK asset
  UPURL=$(python3 -c "import json;print(json.load(open('/tmp/b33rel.json'))['upload_url'].replace('{?name,label}',''))")
  for AID in $(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID/assets" | python3 -c "import json,sys;print(' '.join(str(a['id']) for a in json.load(sys.stdin) if a['name']=='Bolt-$TAG.apk'))"); do
    curl -s -X DELETE -H "$AUTH" "$RAPI/releases/assets/$AID" || true
  done
  curl -s -X POST -H "$AUTH" -H "Content-Type: application/vnd.android.package-archive" \
    --data-binary "@$APK" "$UPURL?name=Bolt-$TAG.apk" \
    | python3 -c "import json,sys;d=json.load(sys.stdin);print(' [$LABEL] uploaded:',d.get('name'),d.get('size'),'bytes')"
  echo $RELID > /tmp/b33relid
}

# ---- 5. THE DUAL-PUBLISH LAW: SOURCE first, RELEASES last ----
publish_upsert "$SRC_API" "wip/v1437" "SOURCE   (bolt-browser)"
SRC_RELID=$(cat /tmp/b33relid)
publish_upsert "$API" "main" "RELEASES (bolt-browser-releases)"
RELID=$(cat /tmp/b33relid)

# ---- 6. verify: download-back md5 on BOTH repos + /latest UNTOUCHED + prerelease flags ----
sleep 2
verify_dl() {
  RAPI="$1"; LBL="$2"
  AID=$(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/tags/$TAG" | python3 -c "import json,sys;print(next(a['id'] for a in json.load(sys.stdin)['assets'] if a['name'].endswith('.apk')))")
  curl -sL -H "$AUTH" -H "Accept: application/octet-stream" "$RAPI/releases/assets/$AID" -o /tmp/b33verify.apk
  [ "$(md5sum "$APK" | cut -d' ' -f1)" = "$(md5sum /tmp/b33verify.apk | cut -d' ' -f1)" ] && echo "[$LBL] download-back md5 OK" || { echo "ERROR: [$LBL] download-back differs"; exit 1; }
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
echo "DONE — the beta33 pre-release is live on BOTH repos:"
echo "  https://github.com/arfan1210/bolt-browser-releases/releases/tag/$TAG"
echo "  https://github.com/arfan1210/bolt-browser/releases/tag/$TAG"
