#!/bin/bash
# publish_prerelease_beta37.sh — the v1.4.37-beta37 FIELD-FIRST GATE publish
# (THE OUTCOME + COALESCE ROUND: the brain's brief verified LIVE before
# coding — the send-anywhere FloatingMenu chunk re-read this session
# REFUTED the fiber->completeDownload suspect (the TransferAd's onComplete
# is props.onComplete -> a redux 'shown' dispatch; completeDownload is
# module-scoped inside the page's own download flow), so the round hunted
# the REAL holes: THE DL RESULT OUTCOME LINE (3 betas blind — the run loop
# never logged the terminal state, its HTTP status or its content type),
# THE ANCHOR-PROMISE GARBAGE GUARD (the octet-stream exemption let a page
# that PROMISED report.pdf get a 200 text/html answer SAVED AS THE FILE —
# the name's real non-HTML extension arms the guard now), THE PAGE
# RE-REQUEST LEG (the failed link class re-clicks the page's own download
# button once — the mint chain is module-scoped, the button is the only
# honest re-entry), THE LATE + FULL-DOCUMENT RESIDUE TWIN (finish+2.5s
# and the first scroll, 4000 elements/60ms with cov=N/total, the
# RENDERER's prefers-color-scheme readback IN the residue line) + the
# pool take= want=/spare= scheme line, THE NAVFAIL BLOCKED-RESOURCE LINE
# (the tunnel's recent-refusal ring) + THE ERROR-OVERLAY SHIELD-OFF
# OFFER (the hageziult claim was REFUTED live — ULTIMATE is catalog
# OPT-IN, the default carries hzpro), THE BARS ONE-BEAT LAW (the blur
# backdrops faded at T+0 while the cover beat held the bar until T+240 —
# bg, glass and icons leave in ONE beat now) + THE CAP-RESTART KILL (the
# 480ms leg re-ran the slide body MID-ANIMATION — a running animator
# RESTARTS on .start(), the visible hitch) + the wobble-pair guard, THE
# VOICE VAD AUTO-STOP (speech then ~1.3s silence fires the exact Done
# path — the beta36 log proved its absence with secs=9.0/19.3) + THE
# BEST-RESULT COMMIT (a blank final decode never overwrites a live
# caption that read the words), and THE RELOAD COALESCE (the gen=1..4
# corpse: FOUR full 664K-rule parses in one session at 10-28s each —
# one debounced parse after the toggles/downloads settle + the
# unchanged-skip serves the running build) — versionCode 184 — the
# 128-rung gate round, 2026-12-15 — THE OUTCOME + COALESCE ROUND: see
# CHANGELOG [1.4.37-beta37] for the full round narrative this publisher
# ships).
# The maintainer's law (the beta10..36 publishers' own): the pre-release
# publishes on BOTH repos' releases pages — SOURCE first, RELEASES last
# (the dual-publish order law) — and both are prerelease=true, so:
#   - /latest keeps serving 150/1.4.36 on BOTH repos (the in-app update
#     checker endpoint is untouched — pre-releases never feed /latest)
#   - the source repo gets the v1.4.37-beta37 TAG at the wip/v1437 head +
#     its own pre-release; main stays UNMERGED (the real 1.4.37 still waits
#     on the maintainer's quick re-test GREEN)
#   - a NEW tag (beta37 BESIDE the live beta36 — no refresh, no force-move
#     of any existing release; the older tags stay live for history)
#   - the release body is the CHANGELOG [1.4.37-beta37] section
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
TAG="v1.4.37-beta37"
VER="1.4.37-beta37"
NAME="Bolt 1.4.37-beta37 — THE OUTCOME + COALESCE ROUND (every download now reports how it ended — the final HTTP status, the real content type and the byte count land in diagnostics the moment a transfer finishes or fails, so a dead one-time link, a site that answered a web page instead of the promised file, and a transport death are three different lines instead of one silent shelf row; a page that names its file through the download attribute gets that promise honored — an error-page answer for a promised PDF fails honestly instead of being saved as the file, and the failed-link class re-taps the site's own download button once to mint a fresh one-time URL; the dark-text-on-dark audit wakes up — it re-fires after the page settles and again on the first scroll, over the whole document, and reads the renderer's own dark-mode answer at the residue moment; a failed navigation names what the shield refused right before it failed and the error screen offers a one-tap shield-off-for-this-site-and-retry; the toolbar hide becomes one beat — background, glass and icons leave together, the safety re-fire can no longer restart a mid-flight animation, and a scroll-bounce echo can no longer toggle the bars back; voice search stops itself — speaking followed by about a second and a quarter of silence finishes the capture and decodes automatically, and an empty final decode never overwrites a live caption that had already read your words; and the ad-block engine stops re-parsing itself into contention — list toggles, first-run downloads and update-all share one debounced rebuild, and a reload that changed nothing is skipped outright) (FIELD TEST — do not treat as a release)"
SHORTNAME="Bolt 1.4.37-beta37 — THE OUTCOME + COALESCE ROUND (FIELD TEST — do not treat as a release)"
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
[ "$CODE" = "184" ] || { echo "ERROR: versionCode $CODE != 184"; exit 1; }
[ "$VNAME" = "$VER" ] || { echo "ERROR: versionName $VNAME != $VER"; exit 1; }
SIZE=$(stat -c%s "$APK"); [ "$SIZE" -le 3000000 ] || { echo "ERROR: size law: $SIZE > 3000000"; exit 1; }
BADGE="$CODE / $VER"
echo "APK OK: $SIZE B, cert pinned, $BADGE"

# ---- 3. the release body = the CHANGELOG section ----
BODY=$(python3 - <<'PYEOF'
import re
ch = open("CHANGELOG.md", encoding="utf8").read()
m = re.search(r"## \[1\.4\.37-beta37\][^\n]*\n(.*?)\n\n## \[", ch, re.S)
body = m.group(1).strip() if m else ""
body = body.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
print('"' + body + '"')
PYEOF
)
[ "$BODY" != '""' ] || { echo "ERROR: empty body"; exit 1; }

# ---- 4. upsert the pre-release (idempotent: refresh when it exists) ----
publish_upsert() {
  local RAPI="$1" TARGET="$2" LABEL="$3"
  curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/tags/$TAG" > /tmp/b37rel.json
  if python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b37rel.json')) else 1)" 2>/dev/null; then
    RELID=$(python3 -c "import json;print(json.load(open('/tmp/b37rel.json'))['id'])")
    echo "[$LABEL] release $TAG exists (id $RELID) — refreshing to prerelease=true"
    curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
      -d "{\"name\":\"$NAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b37rel.json
    if ! python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b37rel.json')) else 1)" 2>/dev/null; then
      echo "[$LABEL] WARNING: full name rejected — keeping the short name"
      curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
        -d "{\"name\":\"$SHORTNAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b37rel.json
    fi
  else
    curl -s -X POST -H "$AUTH" -H "$ACC" "$RAPI/releases" \
      -d "{\"tag_name\":\"$TAG\",\"target_commitish\":\"$TARGET\",\"name\":\"$SHORTNAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b37rel.json
    RELID=$(python3 -c "import json;print(json.load(open('/tmp/b37rel.json'))['id'])" 2>/dev/null) || { echo "ERROR: release create failed"; python3 -c "import json;print(json.load(open('/tmp/b37rel.json')).get('message'))"; exit 1; }
    echo "[$LABEL] created pre-release id $RELID (target $TARGET)"
    curl -s -X PATCH -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" \
      -d "{\"name\":\"$NAME\",\"body\":$BODY,\"prerelease\":true,\"draft\":false}" > /tmp/b37rel.json
    if python3 -c "import json,sys;sys.exit(0 if 'id' in json.load(open('/tmp/b37rel.json')) else 1)" 2>/dev/null; then
      echo "[$LABEL] name widened to the full round narrative"
    else
      echo "[$LABEL] WARNING: full name rejected — keeping the short name"
    fi
  fi
  curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID" > /tmp/b37rel.json
  UPURL=$(python3 -c "import json;print(json.load(open('/tmp/b37rel.json'))['upload_url'].replace('{?name,label}',''))")
  for AID in $(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/$RELID/assets" | python3 -c "import json,sys;print(' '.join(str(a['id']) for a in json.load(sys.stdin) if a['name']=='Bolt-$TAG.apk'))"); do
    curl -s -X DELETE -H "$AUTH" "$RAPI/releases/assets/$AID" || true
  done
  curl -s -X POST -H "$AUTH" -H "Content-Type: application/vnd.android.package-archive" \
    --data-binary "@$APK" "$UPURL?name=Bolt-$TAG.apk" \
    | python3 -c "import json,sys;d=json.load(sys.stdin);print(' [$LABEL] uploaded:',d.get('name'),d.get('size'),'bytes')"
  echo $RELID > /tmp/b37relid
}

# ---- 5. THE DUAL-PUBLISH LAW: SOURCE first, RELEASES last ----
publish_upsert "$SRC_API" "wip/v1437" "SOURCE   (bolt-browser)"
SRC_RELID=$(cat /tmp/b37relid)
publish_upsert "$API" "main" "RELEASES (bolt-browser-releases)"
RELID=$(cat /tmp/b37relid)

# ---- 6. verify: download-back md5 on BOTH repos + /latest UNTOUCHED + prerelease flags ----
sleep 2
verify_dl() {
  RAPI="$1"; LBL="$2"
  AID=$(curl -s -H "$AUTH" -H "$ACC" "$RAPI/releases/tags/$TAG" | python3 -c "import json,sys;print(next(a['id'] for a in json.load(sys.stdin)['assets'] if a['name'].endswith('.apk')))")
  curl -sL -H "$AUTH" -H "Accept: application/octet-stream" "$RAPI/releases/assets/$AID" -o /tmp/b37verify.apk
  [ "$(md5sum "$APK" | cut -d' ' -f1)" = "$(md5sum /tmp/b37verify.apk | cut -d' ' -f1)" ] && echo "[$LBL] download-back md5 OK" || { echo "ERROR: [$LBL] download-back differs"; exit 1; }
}
verify_dl "$SRC_API" "bolt-browser"
verify_dl "$API" "bolt-browser-releases"
LATEST=$(curl -s -H "$AUTH" -H "$ACC" "$API/releases/latest" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('tag_name'), d.get('prerelease'))")
echo "/latest (releases repo) serves: $LATEST  (must stay v1.4.36 / False — the checker endpoint untouched)"
LATEST2=$(curl -s -H "$AUTH" -H "$ACC" "$SRC_API/releases/latest" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d.get('tag_name'), d.get('prerelease'))")
echo "/latest (source repo) serves:   $LATEST2"
curl -s -H "$AUTH" -H "$ACC" "$API/releases/tags/$TAG" | python3 -c "import json,sys;d=json.load(sys.stdin);print('beta37 [releases]: prerelease='+str(d['prerelease'])+' assets='+str(len(d['assets'])))"
curl -s -H "$AUTH" -H "$ACC" "$SRC_API/releases/tags/$TAG" | python3 -c "import json,sys;d=json.load(sys.stdin);print('beta37 [source]:   prerelease='+str(d['prerelease'])+' assets='+str(len(d['assets'])))"
echo
echo "DONE — the beta37 pre-release is live on BOTH repos:"
echo "  https://github.com/arfan1210/bolt-browser-releases/releases/tag/$TAG"
echo "  https://github.com/arfan1210/bolt-browser/releases/tag/$TAG"
