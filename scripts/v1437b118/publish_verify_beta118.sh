#!/usr/bin/env bash
# publish_verify_beta118.sh — THE POST-PUBLISH BATTERY for v1.4.37-beta118.
# Anonymous download-back from BOTH repos; byte-identity; size law;
# sha256/md5; aapt2 badging (versionCode/versionName); the signer cert pin;
# the release flags (a prerelease on both; /latest must NOT move off v1.4.37).
# Usage: bash scripts/v1437b118/publish_verify_beta118.sh   (prints + writes
#        scripts/v1437b118/publish_meta.txt)
set -u
VER="1.4.37-beta118"
TAG="v$VER"
ASSET="Bolt-$TAG.apk"
SDK="${SDK:-/home/z/my-project/sdk}"
BT="$SDK/build-tools/34.0.0"
export PATH="$BT:$PATH"
CERT_EXPECT="bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4"
W=$(mktemp -d /tmp/b118-verify-XXXX)
out="$W/out"; mkdir -p "$out"
meta="scripts/v1437b118/publish_meta.txt"
: > "$meta"
say() { printf '%s\n' "$*"; printf '%s\n' "$*" >> "$meta"; }

say "== v$VER post-publish battery ($(date -u +%Y-%m-%dT%H:%MZ))"
for repo in bolt-browser bolt-browser-releases; do
  enc=$(printf '%s' "$TAG" | sed 's/#/%23/g')
  url="https://github.com/arfan1210/$repo/releases/download/$enc/$ASSET"
  if curl -sL -m 180 -o "$out/$repo.apk" "$url" && [ -s "$out/$repo.apk" ]; then
    say "download $repo: $(stat -c %s "$out/$repo.apk") B  $url"
  else
    say "download $repo: FAILED  $url"
  fi
done
if [ -s "$out/bolt-browser.apk" ] && [ -s "$out/bolt-browser-releases.apk" ]; then
  cmp -s "$out/bolt-browser.apk" "$out/bolt-browser-releases.apk" \
    && say "both repos' copies: BYTE-IDENTICAL" || say "both repos' copies: DIFFER"
  A="$out/bolt-browser.apk"
  sz=$(stat -c %s "$A")
  [ "$sz" -le 3000000 ] && say "size law: $sz B <= 3,000,000 OK" || say "size law: $sz B OVER 3,000,000"
  say "sha256: $(sha256sum "$A" | awk '{print $1}')"
  say "md5:    $(md5sum "$A" | awk '{print $1}')"
  if command -v aapt2 >/dev/null 2>&1; then
    aapt2 dump badging "$A" 2>/dev/null | grep -o "versionCode='[0-9]*' versionName='[^']*'" | head -1 | sed 's/^/aapt2 badging: /' | tee -a "$meta"
  else
    say "aapt2: not found under $BT"
  fi
  if command -v apksigner >/dev/null 2>&1; then
    cert=$(apksigner verify --print-certs "$A" 2>/dev/null | grep -i 'SHA-256 digest' | head -1 | awk '{print $NF}')
    [ "$cert" = "$CERT_EXPECT" ] && say "CERT PIN: $cert EXACT" || say "CERT PIN: MISMATCH got=$cert"
  else
    say "apksigner: not found under $BT"
  fi
fi
for repo in bolt-browser bolt-browser-releases; do
  r=$(curl -s -m 30 "https://api.github.com/repos/arfan1210/$repo/releases/tags/$TAG")
  printf '%s' "$r" | python3 -c "
import json,sys
try:
    d=json.load(sys.stdin)
    print('release $repo:', d.get('tag_name'), '| prerelease=%s' % d.get('prerelease'), '| id', d.get('id'), '|', d.get('published_at'), '| assets', [(a['name'], a['size']) for a in d.get('assets', [])])
except Exception as e:
    print('release $repo: NOT FOUND (%s)' % e)
" | tee -a "$meta"
  l=$(curl -s -m 30 "https://api.github.com/repos/arfan1210/$repo/releases/latest" | python3 -c "
import json,sys
try: print(json.load(sys.stdin).get('tag_name'))
except Exception: print('?')")
  say "/latest $repo: $l (must stay v1.4.37 for a prerelease)"
done
say "== end"
rm -rf "$W"
