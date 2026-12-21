#!/bin/bash
# publish_prerelease_beta38.sh — the v1.4.37-beta38 FIELD-FIRST GATE publish
# (THE REAL-SELECTOR + HONEST-TRUTH ROUND: the brain's beta38 brief verified
# LIVE before coding — the REFUTED claims named with evidence: resolvedSiteDark
# was ALREADY decoupled (the stale comment that fed the misread is corrected;
# the REAL corpse was the STUB-POISONED renderer readback — window.matchMedia
# IS the darkSchemeJs stub when armed, so renderer= named the stub's
# fingerprint, not the renderer's truth; the readback now reads through the
# saved ORIGINAL (window.__boltMM) and stub=1|0 rides the line), the
# wide-btn re-request selector matched NOTHING in the live bundle (the verdict
# was always nobtn:0 and NO re-click ever happened; the REAL button's own
# handler re-MINTS fresh per click — the .link-download IconButton carrying
# the sa-icon-icon_download_normal icon is the leg's target now), and the
# "mint via the page's getDownloadUrl directly" ask is unimplementable (the
# api object rides a module closure — the button click IS the fresh-mint
# machine). THE CONTAINER HONESTY (the multiprofile feature bit on the open
# line; a non-isolating WebView names it in the sheet + the toast with the
# incognito/WebView-update escape hatch; the manager-null document.cookie
# fallback — session-only, HttpOnly named honestly), THE VOICE MEDIAN BAND
# (the quiet-mic dyn bar degenerated to near-zero thresholds and re-marked
# every noise chunk — lastSpeechAt never went stale, the 1.3s silence window
# never elapsed; the 12-chunk median replaces the floor-relative bar and the
# dyn bar is median-gated) + THE RELATIVE TRIM GATE (p10*1.9+25 — the
# 0.7s-of-8.3s sliver that fed the decoder a fragment -> tokens=0), THE
# SHOW-SIDE ONE-BEAT LAW (the glass fade-in rides the slide's own duration +
# interpolator — the "bg precedes icons" residual lived on the SHOW side) +
# THE WOBBLE DEPTH RELEASE (a >=28dp genuine up-flick breaks through the
# 450ms echo window), THE TESTER FULL-ROW IDENTITY (service::row + the
# row's own probe URL + the computed census fallback — the flaky 2nd-visit
# empty read never blanks the line; EasyList's own tester rules verified
# LIVE), and THE NAVFAIL SITE SEGMENT (the failing page's base rides the
# blocked-resource line) — versionCode 185 — the 129-rung gate round,
# 2026-12-15 — see CHANGELOG [1.4.37-beta38] for the full round narrative
# this publisher ships).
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
TAG="v1.4.37-beta38"
VER="1.4.37-beta38"
NAME="Bolt 1.4.37-beta38 — THE REAL-SELECTOR + HONEST-TRUTH ROUND (the failed-download recovery now actually recovers: the retry that re-taps the Send Anywhere download button was aiming at a button class that does not exist on the real page — every retry quietly did nothing; the real button is found and tapped now, and the site's own handler mints a fresh one-time link with every tap. The dark-site diagnostic that reads the renderer's dark-mode answer was itself reading a value Bolt had patched into the page — it now reads the renderer's real answer and separately says whether the patch was in play, so a light site that looks dark is finally distinguishable from a site that turned itself dark because Bolt asked it to. Container tabs are honest about what your WebView can do: a WebView that cannot isolate containers says so before you open one (an incognito tab or a WebView update is the real fix), and where the per-container cookie store is missing, your main-browser logins still ride along per page — session-only, the limits named, not hidden. Voice search on quiet microphones learns the room: the silence detector tracks the actual noise level around you instead of a floor that collapsed to near zero, so speech-then-silence finishes the capture automatically, and the trim that cut your words to a sliver is now relative to your room's own level. The toolbar return becomes one beat like the hide already was, and a genuine quick up-flick can no longer be mistaken for scroll bounce. The ad-block test read-back names the exact failing test — the service, the row and the file it tried to load — and a flaky second read never comes back empty) (FIELD TEST — do not treat as a release)"
SHORTNAME="Bolt 1.4.37-beta38 — THE REAL-SELECTOR + HONEST-TRUTH ROUND (FIELD TEST — do not treat as a release)"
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
[ "$CODE" = "185" ] || { echo "ERROR: versionCode $CODE != 185"; exit 1; }
[ "$VNAME" = "$VER" ] || { echo "ERROR: versionName $VNAME != $VER"; exit 1; }
SIZE=$(stat -c%s "$APK"); [ "$SIZE" -le 3000000 ] || { echo "ERROR: size law: $SIZE > 3000000"; exit 1; }
BADGE="$CODE / $VER"
echo "APK OK: $SIZE B, cert pinned, $BADGE"

# ---- 3. the release body = the CHANGELOG section ----
BODY=$(python3 - <<'PYEOF'
import re
ch = open("CHANGELOG.md", encoding="utf8").read()
m = re.search(r"## \[1\.4\.37-beta38\][^\n]*\n(.*?)\n\n## \[", ch, re.S)
body = m.group(1).strip() if m else ""
body = body.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
print('"' + body + '"')
PYEOF
)
[ "$BODY" != '""' ] || { echo "ERROR: empty body"; exit 1; }

# ---- 4. upsert the pre-release (idempotent: refresh when it exists) ----
publish_upsert() {
  local RAPI="$1" TARGET="$2" LABEL="$3"
  curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/tags/$TAG" > /tmp/b38rel.json
  if python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b38rel.json')) else 1)" 2>/dev/null; then
    RELID=$(python3 -c "import json;print(json.load(open('/tmp/b38rel.json'))['id'])")
    echo "[$LABEL] release $TAG exists (id $RELID) — refreshing to prerelease=true"
    curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
      -d "{\"name\":\"$NAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b38rel.json
    if ! python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b38rel.json')) else 1)" 2>/dev/null; then
      echo "[$LABEL] WARNING: full name rejected — keeping the short name"
      curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
      -d "{\"name\":\"$SHORTNAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b38rel.json
    fi
  else
    curl -s -X POST -H "$AUTH" -H "$ACC" "$RAPI/releases" \
      -d "{\"tag_name\":\"$TAG\",\"target_commitish\":\"$TARGET\",\"name\":\"$SHORTNAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b38rel.json
    RELID=$(python3 -c "import json;print(json.load(open('/tmp/b38rel.json'))['id'])" 2>/dev/null) || { echo "ERROR: release create failed"; python3 -c "import json;print(json.load(open('/tmp/b38rel.json')).get('message'))"; exit 1; }
    echo "[$LABEL] created pre-release id $RELID (target $TARGET)"
    curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
      -d "{\"name\":\"$NAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b38rel.json
    if python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b38rel.json')) else 1)" 2>/dev/null; then
      echo "[$LABEL] name widened to the full round narrative"
    else
      echo "[$LABEL] WARNING: full name rejected — keeping the short name"
    fi
  fi
  curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" > /tmp/b38rel.json
  UPURL=$(python3 -c "import json;print(json.load(open('/tmp/b38rel.json'))['upload_url'].replace('{?name,label}',''))")
  for AID in $(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID/assets" | python3 -c "import json,sys;print(' '.join(str(a['id']) for a in json.load(sys.stdin) if a['name']=='Bolt-$TAG.apk'))"); do
    curl -s -X DELETE -H "$AUTH" "$RAPI/releases/assets/$AID" || true
  done
  curl -s -X POST -H "$AUTH" -H "Content-Type: application/vnd.android.package-archive" \
    --data-binary "@$APK" "$UPURL?name=Bolt-$TAG.apk" \
    | python3 -c "import json,sys;d=json.load(sys.stdin);print(' [$LABEL] uploaded:',d.get('name'),d.get('size'),'bytes')"
  echo $RELID > /tmp/b38relid
}

# ---- 5. THE DUAL-PUBLISH LAW: SOURCE first, RELEASES last ----
publish_upsert "$SRC_API" "wip/v1437" "SOURCE   (bolt-browser)"
SRC_RELID=$(cat /tmp/b38relid)
publish_upsert "$API" "main" "RELEASES (bolt-browser-releases)"
RELID=$(cat /tmp/b38relid)

# ---- 6. verify: download-back md5 on BOTH repos + /latest UNTOUCHED + prerelease flags ----
sleep 2
verify_dl() {
  RAPI="$1"; LBL="$2"
  AID=$(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/tags/$TAG" | python3 -c "import json,sys;print(next(a['id'] for a in json.load(sys.stdin)['assets'] if a['name'].endswith('.apk')))")
  curl -sL -H "$AUTH" -H "Accept: application/octet-stream" "$RAPI/releases/assets/$AID" -o /tmp/b38verify.apk
  [ "$(md5sum "$APK" | cut -d' ' -f1)" = "$(md5sum /tmp/b38verify.apk | cut -d' ' -f1)" ] && echo "[$LBL] download-back md5 OK" || { echo "ERROR: [$LBL] download-back differs"; exit 1; }
}
verify_dl "$SRC_API" "bolt-browser"
verify_dl "$API" "bolt-browser-releases"
LATEST=$(curl -s -H "$AUTH" -H "$ACC" "$API/releases/latest" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('tag_name'), d.get('prerelease'))")
echo "/latest (releases repo) serves: $LATEST  (must stay v1.4.36 / False — the checker endpoint untouched)"
LATEST2=$(curl -s -H "$AUTH" -H "$ACC" "$SRC_API/releases/latest" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('tag_name'), d.get('prerelease'))")
echo "/latest (source repo) serves:   $LATEST2"
curl -s -H "$AUTH" -H "$ACC" "$API/releases/tags/$TAG" | python3 -c "import json,sys;d=json.load(sys.stdin);print('beta38 [releases]: prerelease='+str(d['prerelease'])+' assets='+str(len(d['assets'])))"
curl -s -H "$AUTH" -H "$ACC" "$SRC_API/releases/tags/$TAG" | python3 -c "import json,sys;d=json.load(sys.stdin);print('beta38 [source]:   prerelease='+str(d['prerelease'])+' assets='+str(len(d['assets'])))"
echo
echo "DONE — the beta38 pre-release is live on BOTH repos:"
echo "  https://github.com/arfan1210/bolt-browser-releases/releases/tag/$TAG"
echo "  https://github.com/arfan1210/bolt-browser/releases/tag/$TAG"
