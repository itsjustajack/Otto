package com.otto.app;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.PermissionRequest;

/**
 * Otto — Android wrapper (merged app, 0.2-android).
 *
 * app.html is plain HTML/CSS/JS (no Electron or Node APIs), so this is a
 * thin WebView shell: it loads the bundled asset and gets out of the way.
 * The bundled file is the MERGED Otto (otto.html from
 * ~/workspace/merged-app), byte-identical — the wrapper never edits it.
 * Seven bots, five looks (Jetchat default), Dashboard home, voice OFF by
 * default and phone only (the app checks for a native bridge first —
 * window.OttoSpeech / window.OttoVoice — not there today — then the
 * browser's own speech tools; the RECORD_AUDIO permission below lets the
 * WebView ask for the mic so that path can be tested on the phone).
 *
 * Five things a plain default WebView would get wrong for this app,
 * handled explicitly below:
 *  1. localStorage (Otto's whole state system) needs DOM storage on.
 *  2. The "PC brain URL" feature fetches a plain http:// address on the
 *     local network; Android blocks that by default from API 28+, so
 *     cleartext + mixed content are explicitly allowed (and the manifest
 *     sets usesCleartextTraffic=true).
 *  3. The Memory Vault "import" file button uses <input type="file">,
 *     which a default WebView silently ignores unless onShowFileChooser
 *     is implemented — done here so the system file picker opens.
 *  4. Rotating the phone must not reload the page (configChanges in the
 *     manifest), so the chat scroll and state don't reset on rotate.
 *  5. The mic button needs the WebView's audio-capture permission:
 *     onPermissionRequest grants it when the page asks (Android still
 *     asks Bailey once at install / first use — the grant here is only
 *     the WebView half).
 */
public class MainActivity extends Activity {

    private static final int FILE_CHOOSER_REQUEST = 51426;

    private WebView webView;
    private ValueCallback<Uri[]> filePathCallback;

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        webView = new WebView(this);
        setContentView(webView);

        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setDatabaseEnabled(true);
        settings.setAllowFileAccess(true);
        settings.setAllowContentAccess(true);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_ALWAYS_ALLOW);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setCacheMode(WebSettings.LOAD_DEFAULT);

        webView.setWebViewClient(new WebViewClient());
        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onPermissionRequest(PermissionRequest request) {
                // The mic button (voice, phone only) asks for audio capture.
                // Grant the WebView half; Android still asks Bailey once.
                if (request.getResources() != null) {
                    for (String r : request.getResources()) {
                        if (PermissionRequest.RESOURCE_AUDIO_CAPTURE.equals(r)) {
                            request.grant(new String[]{PermissionRequest.RESOURCE_AUDIO_CAPTURE});
                            return;
                        }
                    }
                }
                request.deny();
            }

            @Override
            public boolean onShowFileChooser(WebView view,
                                              ValueCallback<Uri[]> callback,
                                              FileChooserParams params) {
                if (filePathCallback != null) {
                    filePathCallback.onReceiveValue(null);
                }
                filePathCallback = callback;
                Intent intent = params.createIntent();
                try {
                    startActivityForResult(intent, FILE_CHOOSER_REQUEST);
                } catch (Exception e) {
                    filePathCallback = null;
                    return false;
                }
                return true;
            }
        });

        if (savedInstanceState != null) {
            webView.restoreState(savedInstanceState);
        } else {
            webView.loadUrl("file:///android_asset/app.html");
        }
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        if (requestCode == FILE_CHOOSER_REQUEST) {
            if (filePathCallback == null) {
                return;
            }
            Uri[] results = null;
            if (resultCode == Activity.RESULT_OK && data != null && data.getData() != null) {
                results = new Uri[]{data.getData()};
            }
            filePathCallback.onReceiveValue(results);
            filePathCallback = null;
        } else {
            super.onActivityResult(requestCode, resultCode, data);
        }
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) {
            webView.goBack();
        } else {
            super.onBackPressed();
        }
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        if (webView != null) {
            webView.saveState(outState);
        }
    }
}
