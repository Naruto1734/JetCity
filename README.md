# Jet City

An offline 3D arcade flight game for Android.

Jet City wraps the `Jet City.html` browser game in a small Android `WebView` activity.
All game files (HTML, Three.js, fonts) are bundled in the APK. The game needs no
network connection and asks for no Android permissions.

## Download and install

1. Open the [Releases](../../releases) page.
2. Download `JetCity.apk`.
3. On your Android phone (Android 8.0 or newer), open the file and allow
   "Install unknown apps" if Android asks for it.
4. Launch **Jet City** from your app drawer.

The game runs in landscape and full screen. It is single player only.

## Build from source

The APK is built without Gradle, using the Android SDK command line tools.

Requirements:

- JDK 17 (`JAVA_HOME`)
- Android SDK with `build-tools;35.0.0` and `platforms;android-35`
  (`ANDROID_HOME` or `ANDROID_SDK_ROOT`)

```bash
bash build-apk.sh
```

The script compiles the resources and Java, converts the bytecode to DEX, aligns
the APK, signs it and verifies the result. Output: `dist/JetCity.apk`.

The signing key (`jetcity.keystore`) is not in this repository. The script
creates one on the first build. Set `JETCITY_KEYSTORE_PASS` to choose its
password.

Optional environment variables: `VERSION_CODE`, `VERSION_NAME`, `ANDROID_HOME`,
`BUILD_TOOLS`, `PLATFORM_JAR`.

## Project layout

| Path | Purpose |
| --- | --- |
| `AndroidManifest.xml` | App package, version, landscape activity, launcher entry |
| `src/com/freebuff/jetcity/MainActivity.java` | Full screen WebView host and local asset loader |
| `assets/www/` | Game page (`index.html`), `three.min.js`, local fonts |
| `res/` | Theme, strings, colors, launcher icons |
| `dist/JetCity.apk` | Signed APK |
| `tools/make_icons.py` | Script that generates the launcher icons |
| `build-apk.sh` | Build and sign script |

## Details

- Package: `com.freebuff.jetcity`
- Version: 1.0 (versionCode 1)
- Minimum Android: 8.0 (API 26); target: API 35
- Shipped libraries: Three.js r128, Saira Condensed font (SIL Open Font License)
