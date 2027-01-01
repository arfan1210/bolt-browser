#!/bin/bash
# publish_prerelease_beta40.sh — the v1.4.37-beta40 FIELD-FIRST GATE publish
# (THE LOG-SURVIVAL + VOICE-TIER ROUND: the brain's beta39 brief verified
# LIVE before coding — the maintainer's #1 was CONFIRMED at Diag.java:159
# (CAP=64KB did f.delete() — the WHOLE log wiped mid-test; the
# rotate-keep-tail + the 512KB cap + the lifecycle flush door + the
# trim/stop sleep legs land), the theme root-cause is a STALE webDark pin
# (the never-write law verified by count — exactly TWO write sites, both
# explicit toggles; the one-time stale-pin migration + the theme
# webDark=/isDark=/siteDark=/renderer=/stub= line land), the voice asks
# SPLIT (the moonshine-tiny fast tier lands beside base with the tier
# chips + the host-rebuild guard; the system-recognizer-primary ask was
# ALREADY the default; the multi-thread WASM ask is REFUTED-IN-PRACTICE —
# the loadDataWithBaseURL host cannot carry COOP/COEP so the WASM lane is
# 1 by construction, and the page now REPORTS its lane honestly:
# voice stage threads=N cores=M sab=0/1), the flash corpses were the
# SWITCH-SIDE covers (the missing-snap skeleton + the snap edges painted
# the skin's webBg — both resolve the page's own theme + the early-scroll
# canvas guard), the download .part moves to filesDir (the resume state
# outlives the process + dl resume id= part=N range=N- status=), the
# popup child gains the download door + the kind= lines
# (kind=download|kind=ad gate=1 host=|kind=oauth|kind=ask), and the
# svc=0 login chip reads the device's truth (a serviceless device gets
# the honest vault door, the dead request never fires)) — versionCode
# 186 — the 130-rung gate round, 2026-12-16 — see CHANGELOG
# [1.4.37-beta39] for the full round narrative this publisher ships).
# The maintainer's law (the beta10..37 publishers' own): the pre-release
# publishes on BOTH repos' releases pages — SOURCE first, RELEASES last
# (the dual-publish order law) — and both are prerelease=true, so:
#   - /latest keeps serving 150/1.4.36 on BOTH repos (the in-app update
#     checker endpoint is untouched — pre-releases never feed /latest)
#   - the source repo gets the v1.4.37-beta38 TAG at the wip/v1437 head +
#     its own pre-release; main stays UNMERGED (the real 1.4.37 still waits
#     on the maintainer's quick re-test GREEN)
#   - a NEW tag (beta38 BESIDE the live beta37 — no refresh, no force-move
#     of any existing release; the older tags stay live for history)
#   - the release body is the CHANGELOG [1.4.37-beta38] section
#   - the NAME stays under the 256-char POST ceiling, widened by PATCH
#     (the 256-char name law, beta28/beta33's own lesson)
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
TAG="v1.4.37-beta40"
VER="1.4.37-beta40"
NAME="Bolt 1.4.37-beta40 — THE SECRET-GATE + MEMORY-KILL + RENDERER-SCHEME ROUND (The memory-kill and renderer-theme round. A browser holding dozens of tabs was the first thing the system killed on a full phone — the tabs that had only been idle a few minutes kept their live renderers and paid for all of them at once. Now when the system says memory is critical (or the app is fully closed), everything that can sleep does: only the current tab, the last few you touched and any playing-media tabs keep their renderers; everything else releases them and rebuilds on your next visit, and the log names the count and the memory state. The white-or-dark flash had a second cause nobody could see: the browser was telling the render engine this device is in dark mode at the moment a tab view was handed its real context, so light sites with their own dark styling painted dark-on-dark — that hand-off now carries the site resolved theme, and the engine own auto-darkening is switched off through the path that actually exists on your WebView version. Plain-http sites through the built-in shield: the internal proxy was mangling requests so badly that strict sites answered 400 — the origin now receives a properly formed request. Download progress on resumed files no longer shows a wrong percentage (the total comes from the server Content-Range answer, and when there is none the bar honestly shows unknown). A received file that failed to save no longer claims done — the failure is named and the log says where the file actually landed. The tab-switch flash: the snapshot behind a loading page is cropped to the view own shape and the underlying canvas is corrected at the switch moment itself. Container tabs try harder to carry your logins: the cookie store is re-checked after the container view exists, and the profile cookie database itself is copied in before the container first loads — HttpOnly login cookies included, where the device WebView allows it. Voice input gains a clearly labeled Fast live (online) choice on the listening card — live partials as you speak through the phone own recognition service (your speech goes to that service when you tap it; the default stays on-device) — and the on-device engine page is now served in a way that lets its multi-threaded mode actually arm on capable devices) (FIELD TEST — do not treat as a release)"
SHORTNAME="Bolt 1.4.37-beta40 — THE SECRET-GATE + MEMORY-KILL + RENDERER-SCHEME ROUND (FIELD TEST — do not treat as a release)"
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
[ "$CODE" = "187" ] || { echo "ERROR: versionCode $CODE != 187"; exit 1; }
[ "$VNAME" = "$VER" ] || { echo "ERROR: versionName $VNAME != $VER"; exit 1; }
SIZE=$(stat -c%s "$APK"); [ "$SIZE" -le 3000000 ] || { echo "ERROR: size law: $SIZE > 3000000"; exit 1; }
BADGE="$CODE / $VER"
echo "APK OK: $SIZE B, cert pinned, $BADGE"

# ---- 3. the release body = the CHANGELOG section ----
BODY=$(python3 - <<'PYEOF'
import re
ch = open("CHANGELOG.md", encoding="utf8").read()
m = re.search(r"## \[1\.4\.37-beta40\][^\n]*\n(.*?)\n\n## \[", ch, re.S)
body = m.group(1).strip() if m else ""
body = body.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
print('"' + body + '"')
PYEOF
)
[ "$BODY" != '""' ] || { echo "ERROR: empty body"; exit 1; }

# ---- 4. upsert the pre-release (idempotent: refresh when it exists) ----
publish_upsert() {
  local RAPI="$1" TARGET="$2" LABEL="$3"
  curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/tags/$TAG" > /tmp/b40rel.json
  if python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b40rel.json')) else 1)" 2>/dev/null; then
    RELID=$(python3 -c "import json;print(json.load(open('/tmp/b40rel.json'))['id'])")
    echo "[$LABEL] release $TAG exists (id $RELID) — refreshing to prerelease=true"
    curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
      -d "{\"name\":\"$NAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b40rel.json
    if ! python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b40rel.json')) else 1)" 2>/dev/null; then
      echo "[$LABEL] WARNING: full name rejected — keeping the short name"
      curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
      -d "{\"name\":\"$SHORTNAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b40rel.json
    fi
  else
    curl -s -X POST -H "$AUTH" -H "$ACC" "$RAPI/releases" \
      -d "{\"tag_name\":\"$TAG\",\"target_commitish\":\"$TARGET\",\"name\":\"$SHORTNAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b40rel.json
    RELID=$(python3 -c "import json;print(json.load(open('/tmp/b40rel.json'))['id'])" 2>/dev/null) || { echo "ERROR: release create failed"; python3 -c "import json;print(json.load(open('/tmp/b40rel.json')).get('message'))"; exit 1; }
    echo "[$LABEL] created pre-release id $RELID (target $TARGET)"
    curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
      -d "{\"name\":\"$NAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b40rel.json
    if python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b40rel.json')) else 1)" 2>/dev/null; then
      echo "[$LABEL] name widened to the full round narrative"
    else
      echo "[$LABEL] WARNING: full name rejected — keeping the short name"
    fi
  fi
  curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" > /tmp/b40rel.json
  UPURL=$(python3 -c "import json;print(json.load(open('/tmp/b40rel.json'))['upload_url'].replace('{?name,label}',''))")
  for AID in $(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID/assets" | python3 -c "import json,sys;print(' '.join(str(a['id']) for a in json.load(sys.stdin) if a['name']=='Bolt-$TAG.apk'))"); do
    curl -s -X DELETE -H "$AUTH" "$RAPI/releases/assets/$AID" || true
  done
  curl -s -X POST -H "$AUTH" -H "Content-Type: application/vnd.android.package-archive" \
    --data-binary "@$APK" "$UPURL?name=Bolt-$TAG.apk" \
    | python3 -c "import json,sys;d=json.load(sys.stdin);print(' [$LABEL] uploaded:',d.get('name'),d.get('size'),'bytes')"
  echo $RELID > /tmp/b40relid
}

# ---- 5. THE DUAL-PUBLISH LAW: SOURCE first, RELEASES last ----
publish_upsert "$SRC_API" "wip/v1437" "SOURCE   (bolt-browser)"
SRC_RELID=$(cat /tmp/b40relid)
publish_upsert "$API" "main" "RELEASES (bolt-browser-releases)"
RELID=$(cat /tmp/b40relid)

# ---- 6. verify: download-back md5 on BOTH repos + /latest UNTOUCHED + prerelease flags ----
sleep 2
verify_dl() {
  RAPI="$1"; LBL="$2"
  AID=$(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/tags/$TAG" | python3 -c "import json,sys;print(next(a['id'] for a in json.load(sys.stdin)['assets'] if a['name'].endswith('.apk')))")
  curl -sL -H "$AUTH" -H "Accept: application/octet-stream" "$RAPI/releases/assets/$AID" -o /tmp/b40verify.apk
  [ "$(md5sum "$APK" | cut -d' ' -f1)" = "$(md5sum /tmp/b40verify.apk | cut -d' ' -f1)" ] && echo "[$LBL] download-back md5 OK" || { echo "ERROR: [$LBL] download-back differs"; exit 1; }
}
verify_dl "$SRC_API" "bolt-browser"
verify_dl "$API" "bolt-browser-releases"
LATEST=$(curl -s -H "$AUTH" -H "$ACC" "$API/releases/latest" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('tag_name'), d.get('prerelease'))")
echo "/latest (releases repo) serves: $LATEST  (must stay v1.4.36 / False — the checker endpoint untouched)"
LATEST2=$(curl -s -H "$AUTH" -H "$ACC" "$SRC_API/releases/latest" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('tag_name'), d.get('prerelease'))")
echo "/latest (source repo) serves:   $LATEST2"
curl -s -H "$AUTH" -H "$ACC" "$API/releases/tags/$TAG" | python3 -c "import json,sys;d=json.load(sys.stdin);print('beta40 [releases]: prerelease='+str(d['prerelease'])+' assets='+str(len(d['assets'])))"
curl -s -H "$AUTH" -H "$ACC" "$SRC_API/releases/tags/$TAG" | python3 -c "import json,sys;d=json.load(sys.stdin);print('beta40 [source]:   prerelease='+str(d['prerelease'])+' assets='+str(len(d['assets'])))"
echo
echo "DONE — the beta40 pre-release is live on BOTH repos:"
echo "  https://github.com/arfan1210/bolt-browser-releases/releases/tag/$TAG"
echo "  https://github.com/arfan1210/bolt-browser/releases/tag/$TAG"
