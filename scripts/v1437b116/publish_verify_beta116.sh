#!/bin/bash
# publish_verify_beta116.sh — the beta116 publish verification battery (zai-B).
# Usage: bash scripts/v1437b115/publish_verify_beta116.sh <RUN_ID>
# Verifies, in order:
#   1. CI run <RUN_ID> completed with conclusion=success
#   2. dual publish: SOURCE bolt-browser THEN RELEASES bolt-browser-releases,
#      both releases exist, prerelease=true, tag v1.4.37-beta116
#   3. /latest stays v1.4.36 on BOTH repos
#   4. APK asset Bolt-v1.4.37-beta116.apk < 3,000,000 bytes on both
#   5. anonymous download-back byte-verify: sha256 + md5 + size on both;
#      engine .so + manifest byte-identical across the two releases
#   6. aapt2 badging: versionCode 263, versionName 1.4.37-beta116
#   7. apksigner cert pin EXACT bcd57eb4...38ae4
#   8. main unmoved at 3db44398
set -u
RUN_ID="${1:?usage: publish_verify_beta116.sh <RUN_ID>}"
T="${GITHUB_PAT:?GITHUB_PAT env required}"
TAG="v1.4.37-beta116"
PIN="bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4"
# the SDK root: this round's toolchain lives under /home/z/my-project
# (scripts/setup_toolchain.sh's layout; the beta115 battery hardcoded
# /tmp/android-sdk — wrong root this round)
BT="/home/z/my-project/sdk/build-tools/34.0.0"
if [ ! -x "$BT/aapt2" ] && [ -x "/tmp/android-sdk/build-tools/34.0.0/aapt2" ]; then
  BT="/tmp/android-sdk/build-tools/34.0.0"
fi
D="/tmp/b116_pub"
mkdir -p "$D"
api() { curl -s -H "Authorization: token ${T}" "https://api.github.com/$1"; }
PASS=0; FAIL=0
ck() { if [ "$2" = "$3" ]; then echo "  ok:   $1"; PASS=$((PASS+1)); else echo "  FAIL: $1 (got '$2' want '$3')"; FAIL=$((FAIL+1)); fi; }

echo "== 1. CI run $RUN_ID =="
st=$(api "repos/arfan1210/bolt-browser/actions/runs/$RUN_ID" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['status'], d['conclusion'])")
ck "run completed/success" "$st" "completed success"

echo "== 2. dual publish (SOURCE first, then RELEASES) =="
for repo in bolt-browser bolt-browser-releases; do
  jr=$(api "repos/arfan1210/$repo/releases/tags/$TAG")
  ok=$(echo "$jr" | python3 -c "import json,sys; d=json.load(sys.stdin); print(int(d.get('id',0)>0 and d.get('draft',None)==False and d.get('prerelease',None)==True))" 2>/dev/null)
  ck "$repo release exists prerelease=true" "$ok" "1"
  # created_at ordering is checked later via publish_meta
done
src_pub=$(api "repos/arfan1210/bolt-browser/releases/tags/$TAG" | python3 -c "import json,sys; print(json.load(sys.stdin)['published_at'])")
rel_pub=$(api "repos/arfan1210/bolt-browser-releases/releases/tags/$TAG" | python3 -c "import json,sys; print(json.load(sys.stdin)['published_at'])")
ord=$(python3 -c "print(1 if '$src_pub' < '$rel_pub' else 0)")
ck "SOURCE published strictly before RELEASES ($src_pub < $rel_pub)" "$ord" "1"

echo "== 3. /latest stays v1.4.36 on both =="
for repo in bolt-browser bolt-browser-releases; do
  lt=$(api "repos/arfan1210/$repo/releases/latest" | python3 -c "import json,sys; print(json.load(sys.stdin).get('tag_name',''))")
  ck "$repo /latest = v1.4.36" "$lt" "v1.4.36"
done

echo "== 4+5. APK size + anonymous download-back byte-verify =="
for repo in bolt-browser bolt-browser-releases; do
  url="https://github.com/arfan1210/$repo/releases/download/$TAG/Bolt-v1.4.37-beta116.apk"
  # anonymous (NO auth header) download
  curl -sL -o "$D/${repo}.apk" "$url"
  sz=$(stat -c%s "$D/${repo}.apk")
  [ "$sz" -lt 3000000 ] && ck "$repo APK < 3,000,000 B ($sz)" 1 1 || ck "$repo APK < 3,000,000 B ($sz)" 0 1
done
s1=$(sha256sum "$D/bolt-browser.apk" | cut -d' ' -f1)
s2=$(sha256sum "$D/bolt-browser-releases.apk" | cut -d' ' -f1)
ck "both APKs sha256-identical" "$s1" "$s2"
m1=$(md5sum "$D/bolt-browser.apk" | cut -d' ' -f1)
m2=$(md5sum "$D/bolt-browser-releases.apk" | cut -d' ' -f1)
ck "both APKs md5-identical" "$m1" "$m2"
for f in Bolt-tinyasr-arm64.so Bolt-tinyasr-engine.json; do
  a="https://github.com/arfan1210/bolt-browser/releases/download/$TAG/$f"
  b="https://github.com/arfan1210/bolt-browser-releases/releases/download/$TAG/$f"
  curl -sL -o "$D/a_$f" "$a"; curl -sL -o "$D/b_$f" "$b"
  cmp -s "$D/a_$f" "$D/b_$f" && ck "$f byte-identical across repos" 1 1 || ck "$f byte-identical across repos" 0 1
done

echo "== 6. aapt2 badging =="
vc=$("$BT/aapt2" dump badging "$D/bolt-browser.apk" | grep -m1 "package:" | grep -oE "versionCode='[0-9]+'" | grep -oE "[0-9]+")
vn=$("$BT/aapt2" dump badging "$D/bolt-browser.apk" | grep -m1 "package:" | grep -oE "versionName='[^']*'" | cut -d"'" -f2)
ck "versionCode 263" "$vc" "263"
ck "versionName 1.4.37-beta116" "$vn" "1.4.37-beta116"

echo "== 7. cert pin =="
export JAVA_HOME=/tmp/jdk-dl/jdk-21.0.13.1+2
export PATH="$JAVA_HOME/bin:$PATH"
cert=$("$BT/apksigner" verify --print-certs "$D/bolt-browser.apk" 2>/dev/null | command grep -m1 "SHA-256 digest:" | awk '{print $NF}')
ck "cert pin EXACT" "$cert" "$PIN"

echo "== 8. main unmoved =="
main=$(curl -s -H "Authorization: token ${T}" "https://api.github.com/repos/arfan1210/bolt-browser/branches/main" | python3 -c "import json,sys; print(json.load(sys.stdin)['commit']['sha'])")
ck "main still 3db44398" "${main:0:8}" "3db44398"

echo ""
echo "sha256=$s1"
echo "md5=$m1"
echo "size=$(stat -c%s "$D/bolt-browser.apk")"
if [ "$FAIL" -eq 0 ]; then echo "PUBLISH VERIFY: ALL GREEN ($PASS checks)"; else echo "PUBLISH VERIFY: $FAIL FAILURES"; exit 1; fi
