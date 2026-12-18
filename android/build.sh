#!/usr/bin/env bash
# Otto merged-app APK build (0.2-android).
# Temurin JDK 21 + Android SDK build-tools 35.0.0, platform-34.
# aapt2 compile -> link -> javac --release 8 -> jar -> d8
# -> zip classes.dex + assets -> zipalign -> apksigner.
#
# How to build (on your own machine):
#   1. Install JDK 21 and the Android SDK (build-tools 35.0.0, platform-34).
#      If yours live somewhere else, set ANDROID_JDK and ANDROID_SDK.
#   2. Make your own keystore (the release keystore is NEVER in this repo):
#        keytool -genkeypair -v -keystore otto-release.jks -alias otto \
#          -keyalg RSA -keysize 2048 -validity 10000
#      Then either put the password in a file called keystore-password.txt
#      next to this script (it is git-ignored), or set KEYSTORE_PASS.
#      The keystore file itself is also git-ignored — keep it safe.
#   3. Run: ./build.sh
# The script bundles ../app.html (the repo-root file) byte-identical.
set -euo pipefail
cd "$(dirname "$0")"
JDK="${ANDROID_JDK:-$HOME/workspace/pocket/rea-tools/jdk-21.0.13+9}"
SDK="${ANDROID_SDK:-$HOME/workspace/android-sdk}"
BT="$SDK/build-tools/35.0.0"
PLATFORM="$SDK/platforms/android-34/android.jar"
export PATH="$JDK/bin:$PATH"
B=build-merged
mkdir -p "$B/classes" "$B/dex" "$B/gen"

# 0. Bundle the app (byte-identical) into the wrapper.
cp "../app.html" assets/app.html
echo "bundled app.html md5: $(md5sum assets/app.html | cut -d' ' -f1)"

# 1. Compile resources.
"$BT/aapt2" compile --dir res -o "$B/compiled-res.zip"

# 2. Link (versionCode 2, versionName 0.2-android, min 26, target 34).
"$BT/aapt2" link -o "$B/Otto-unaligned.apk" \
  --manifest AndroidManifest.xml \
  -I "$PLATFORM" \
  --java "$B/gen" \
  --version-code 2 --version-name 0.2-android \
  --min-sdk-version 26 --target-sdk-version 34 \
  "$B/compiled-res.zip"

# 3. Compile Java (wrapper source + generated R.java), release 8.
find src -name "*.java" > "$B/sources.txt"
find "$B/gen" -name "*.java" >> "$B/sources.txt"
javac --release 8 -cp "$PLATFORM" -d "$B/classes" @"$B/sources.txt"

# 4. Jar the classes.
jar --create --file "$B/classes.jar" -C "$B/classes" .

# 5. Dex (d8 prints warnings about Android types; they exist on-device).
"$BT/d8" --output "$B/dex" "$B/classes.jar"

# 6. Zip classes.dex in at the APK root.
(cd "$B/dex" && zip -q ../Otto-unaligned.apk classes.dex)

# 7. Zip assets in from inside this folder.
(cd . && zip -q -r "$B/Otto-unaligned.apk" assets)

# 8. Align.
"$BT/zipalign" -f 4 "$B/Otto-unaligned.apk" "$B/Otto-aligned.apk"

# 9. Sign (password from KEYSTORE_PASS or keystore-password.txt, never printed).
if [ -n "${KEYSTORE_PASS:-}" ]; then PASS="$KEYSTORE_PASS";
elif [ -f keystore-password.txt ]; then PASS="$(cat keystore-password.txt)";
else echo "No keystore password: set KEYSTORE_PASS or create keystore-password.txt" >&2; exit 1; fi
KS="${KEYSTORE:-otto-release.jks}"
[ -f "$KS" ] || { echo "No keystore found at $KS — make one first (see the notes at the top)." >&2; exit 1; }
"$BT/apksigner" sign --ks "$KS" --ks-pass "pass:$PASS" --key-pass "pass:$PASS" \
  --out Otto-0.2-android.apk "$B/Otto-aligned.apk"

echo "BUILT Otto-0.2-android.apk: $(stat -c%s Otto-0.2-android.apk) bytes, md5 $(md5sum Otto-0.2-android.apk | cut -d' ' -f1)"
