# Otto on Android

A thin WebView wrapper around `../app.html` — the same Otto, no separate
Android version of the logic. Package `com.otto.app`, version 0.2-android.

## Build

```sh
./build.sh
```

Needs JDK 21 and the Android SDK (build-tools 35.0.0, platform-34).
Set `ANDROID_JDK` / `ANDROID_SDK` if yours live somewhere else. Make
your own keystore first (the release keystore is never in this repo —
see the notes at the top of `build.sh`). The script bundles `../app.html`
byte-identical and prints its md5 so you can check.

## What the wrapper does

A plain WebView gets four things wrong for this app, so the wrapper
handles them:

1. **DOM storage on** — Otto's whole state system is localStorage.
2. **Cleartext http + mixed content allowed** — the PC brain URL is a
   plain `http://` address on your local network.
3. **File chooser** — the "Bring over an Astra save file" button uses
   `<input type="file">`, which a default WebView silently ignores.
4. **No reload on rotate** — turning the phone does not reset the chat.
5. **Mic permission** — the mic button (voice, phone only, off by
   default) asks for audio capture; the wrapper grants the WebView half.
   Android still asks you once. Voice tries a native bridge first
   (`window.OttoSpeech` / `window.OttoVoice`, not built yet), then the
   browser's own speech tools.

## Icon

The launcher icon is a vector (`res/drawable/ic_launcher.xml`) so the
repo stays plain text. The original build used a PNG; the app is the
same either way.
