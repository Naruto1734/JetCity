#!/usr/bin/env bash
# Build and sign the Jet City APK without Gradle.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ANDROID_HOME="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-/tmp/android-toolchain/sdk}}"
BUILD_TOOLS="${BUILD_TOOLS:-$ANDROID_HOME/build-tools/35.0.0}"
PLATFORM_JAR="${PLATFORM_JAR:-$ANDROID_HOME/platforms/android-35/android.jar}"
if [ -z "${JAVA_HOME:-}" ]; then
  JAVA_HOME="$(find /tmp/android-toolchain -maxdepth 1 -mindepth 1 -type d -name 'jdk-*' 2>/dev/null | head -1 || true)"
fi
if [ -z "${JAVA_HOME:-}" ] || [ ! -x "$JAVA_HOME/bin/javac" ]; then
  echo "Set JAVA_HOME to a JDK 17 installation." >&2
  exit 1
fi
for tool in "$BUILD_TOOLS/aapt2" "$BUILD_TOOLS/d8" "$BUILD_TOOLS/zipalign" "$BUILD_TOOLS/apksigner" "$PLATFORM_JAR"; do
  if [ ! -e "$tool" ]; then
    echo "Missing Android build tool: $tool" >&2
    exit 1
  fi
done
export JAVA_HOME
export PATH="$JAVA_HOME/bin:$PATH"

PKG="com.freebuff.jetcity"
VERSION_CODE="${VERSION_CODE:-1}"
VERSION_NAME="${VERSION_NAME:-1.0}"
BUILD="$ROOT/build"
OUT="$ROOT/dist/JetCity.apk"
KS="$ROOT/jetcity.keystore"
KS_ALIAS="jetcity"
KS_PASS="${JETCITY_KEYSTORE_PASS:-jetcity2026}"
mkdir -p "$BUILD/classes" "$BUILD/dex" "$BUILD/gen" "$ROOT/dist"
rm -rf "$BUILD/classes" "$BUILD/dex" "$BUILD/gen" "$BUILD/res.zip" "$BUILD/base-unsigned.apk" "$BUILD/aligned.apk"
mkdir -p "$BUILD/classes" "$BUILD/dex" "$BUILD/gen"

echo "[1/7] Compiling resources"
"$BUILD_TOOLS/aapt2" compile --dir "$ROOT/res" -o "$BUILD/res.zip"

echo "[2/7] Linking manifest, resources and assets"
"$BUILD_TOOLS/aapt2" link \
  -o "$BUILD/base-unsigned.apk" \
  -I "$PLATFORM_JAR" \
  --manifest "$ROOT/AndroidManifest.xml" \
  -A "$ROOT/assets" \
  --java "$BUILD/gen" \
  --min-sdk-version 26 \
  --target-sdk-version 35 \
  --version-code "$VERSION_CODE" \
  --version-name "$VERSION_NAME" \
  "$BUILD/res.zip"

echo "[3/7] Compiling Java"
"$JAVA_HOME/bin/javac" \
  -encoding UTF-8 -source 8 -target 8 -Xlint:-options \
  -bootclasspath "$PLATFORM_JAR" \
  -d "$BUILD/classes" \
  $(find "$ROOT/src" "$BUILD/gen" -name '*.java' | sort)

echo "[4/7] Converting bytecode to DEX"
"$BUILD_TOOLS/d8" --release --min-api 26 --lib "$PLATFORM_JAR" \
  --output "$BUILD/dex" \
  $(find "$BUILD/classes" -name '*.class' | sort)

echo "[5/7] Packaging classes.dex"
(cd "$BUILD/dex" && zip -q "$BUILD/base-unsigned.apk" classes.dex)
"$BUILD_TOOLS/zipalign" -f -p 4 "$BUILD/base-unsigned.apk" "$BUILD/aligned.apk"

echo "[6/7] Signing"
if [ ! -f "$KS" ]; then
  "$JAVA_HOME/bin/keytool" -genkeypair -v \
    -keystore "$KS" -storepass "$KS_PASS" -keypass "$KS_PASS" \
    -alias "$KS_ALIAS" -keyalg RSA -keysize 2048 -validity 10000 \
    -dname "CN=Jet City, OU=Game, O=Jet City, L=, ST=, C=US" >/dev/null
fi
"$BUILD_TOOLS/apksigner" sign \
  --ks "$KS" --ks-key-alias "$KS_ALIAS" \
  --ks-pass "pass:$KS_PASS" --key-pass "pass:$KS_PASS" \
  --v1-signing-enabled true --v2-signing-enabled true --v3-signing-enabled true \
  --out "$OUT" "$BUILD/aligned.apk"

echo "[7/7] Verifying"
"$BUILD_TOOLS/apksigner" verify --verbose --print-certs "$OUT" | sed -n '1,12p'
"$BUILD_TOOLS/aapt2" dump badging "$OUT" | sed -n '1,8p'
ls -lh "$OUT"
echo "Built $OUT"
