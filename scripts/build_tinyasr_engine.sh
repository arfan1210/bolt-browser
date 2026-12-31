#!/usr/bin/env bash
# v1.4.37-beta109 (P3) — build the ON-DEMAND TinyASR engine for arm64-v8a.
#
# Upstream: github.com/dkaraush/tinyasr (Apache-2.0 incl. models), pinned to
# the C API v10 revision below. Nothing here enters the APK: the stripped
# libtinyasr_jni.so is attached to the SOURCE + RELEASES GitHub releases and
# downloaded on demand by the app into filesDir/voice/tinyasr/ (sha256 in
# Bolt-tinyasr-engine.json).
#
# Runtime dispatch inside TinyASR picks i8mm / dotprod / NEON at run time
# (aarch64 is_aarch64_feature_detected!), so one arm64-v8a binary runs on
# both the SM6115/SM6225-class devices and the G80 (dotprod/NEON fallback).
set -euo pipefail

UPSTREAM_URL="https://github.com/dkaraush/tinyasr.git"
UPSTREAM_SHA="${TINYASR_UPSTREAM_SHA:-c2e03f26442ab2e4b9e14c3919a85eede2f86d84}"
API="${TINYASR_ANDROID_API:-24}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WORK="${RUNNER_TEMP:-/tmp}/tinyasr-build"
SRC="$WORK/tinyasr"

if [ -z "${ANDROID_NDK_HOME:-}" ]; then
  if [ -n "${ANDROID_HOME:-}" ] && [ -d "$ANDROID_HOME/ndk" ]; then
    ANDROID_NDK_HOME="$(ls -d "$ANDROID_HOME"/ndk/* 2>/dev/null | sort -V | tail -1)"
  fi
fi
[ -n "${ANDROID_NDK_HOME:-}" ] && [ -d "$ANDROID_NDK_HOME" ] || {
  echo "FATAL: ANDROID_NDK_HOME is not set and no NDK was found under ANDROID_HOME/ndk" >&2
  exit 1
}
TC="$ANDROID_NDK_HOME/toolchains/llvm/prebuilt/linux-x86_64"
CC="$TC/bin/aarch64-linux-android${API}-clang"
STRIP="$TC/bin/llvm-strip"
[ -x "$CC" ] || { echo "FATAL: missing NDK clang at $CC" >&2; exit 1; }

echo "TinyASR engine build: upstream=$UPSTREAM_SHA ndk=$ANDROID_NDK_HOME api=$API"

rm -rf "$SRC"
mkdir -p "$SRC"
git -C "$SRC" init -q
git -C "$SRC" remote add origin "$UPSTREAM_URL"
git -C "$SRC" fetch --depth 1 origin "$UPSTREAM_SHA"
git -C "$SRC" checkout -q FETCH_HEAD
GOT="$(git -C "$SRC" rev-parse HEAD)"
[ "$GOT" = "$UPSTREAM_SHA" ] || { echo "FATAL: upstream checkout $GOT != pin $UPSTREAM_SHA" >&2; exit 1; }

export CC_aarch64_linux_android="$CC"
export AR_aarch64_linux_android="$TC/bin/llvm-ar"
export RANLIB_aarch64_linux_android="$TC/bin/llvm-ranlib"
export CARGO_TARGET_AARCH64_LINUX_ANDROID_LINKER="$CC"
export CARGO_TARGET_DIR="$WORK/target"

cargo build --manifest-path "$SRC/Cargo.toml" --release \
  --target aarch64-linux-android --features c-api

LIB="$CARGO_TARGET_DIR/aarch64-linux-android/release/libtinyasr.a"
[ -f "$LIB" ] || { echo "FATAL: missing static library $LIB" >&2; exit 1; }

OUT="$WORK/out"
rm -rf "$OUT"
mkdir -p "$OUT"
"$CC" -shared -fPIC -O2 -I"$SRC/include" \
  "$ROOT/native/tinyasr_jni.c" \
  -Wl,--whole-archive "$LIB" -Wl,--no-whole-archive \
  -Wl,--exclude-libs,ALL -llog -lm -ldl \
  -o "$OUT/libtinyasr_jni.so"
"$STRIP" --strip-unneeded "$OUT/libtinyasr_jni.so"

cp "$OUT/libtinyasr_jni.so" "$ROOT/Bolt-tinyasr-arm64.so"
python3 - "$ROOT" "$GOT" <<'PY'
import hashlib, json, os, sys
root, sha = sys.argv[1], sys.argv[2]
p = os.path.join(root, "Bolt-tinyasr-arm64.so")
data = open(p, "rb").read()
if data[:4] != b"\x7fELF" or len(data) < 100000:
    raise SystemExit("FATAL: built engine is not a plausible ELF")
man = {
    "name": "libtinyasr_jni",
    "asset": "Bolt-tinyasr-arm64.so",
    "abi": "arm64-v8a",
    "api": 10,
    "version": "tinyasr-c-api-10",
    "upstream": "https://github.com/dkaraush/tinyasr",
    "license": "Apache-2.0",
    "revision": sha,
    "size": len(data),
    "sha256": hashlib.sha256(data).hexdigest(),
}
with open(os.path.join(root, "Bolt-tinyasr-engine.json"), "w", encoding="utf8") as f:
    json.dump(man, f, indent=2)
    f.write("\n")
print("TinyASR engine manifest:", json.dumps(man, sort_keys=True))
PY
ls -l "$ROOT/Bolt-tinyasr-arm64.so" "$ROOT/Bolt-tinyasr-engine.json"
sha256sum "$ROOT/Bolt-tinyasr-arm64.so"
