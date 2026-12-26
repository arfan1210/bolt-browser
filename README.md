# Bolt Browser

A fast, private, Android-first WebView browser. No trackers, no bloat — the
whole app is a **~2.4 MB APK** (EasyList + EasyPrivacy download once on
first use; a small classic host list ships as the offline floor; the
aggressive tiers stay one opt-in tap away).

- **Package:** `com.bolt.browser`
- **Requires:** Android 7.0+ (API 24)
- **Engine:** the system WebView (the app itself contains no Chromium fork —
  that is the point: light, and it inherits the WebView you already trust)

## Download

Grab the latest signed APK from the
[releases page](https://github.com/arfan1210/bolt-browser-releases/releases)
(canonical download endpoint) or
[bolt-browser's releases](https://github.com/arfan1210/bolt-browser/releases)
— both carry every release. Install it (enable "install unknown apps" for
your file manager when Android asks). Updates install in place — every
release is signed with the same key; only install APKs from those pages.

## Highlights

- **Tabs that behave** — tab groups (folders) with drag-to-arrange,
  workspaces, sleep-other-tabs, per-tab swipe actions; a speed-dial
  home screen with folders, drag to rearrange, per-item edit menus
- **Built-in content blocking** — EasyList + EasyPrivacy filter lists
  (see [THIRDPARTY.md](THIRDPARTY.md)), per-site allowlist
- **Userscripts** — a Tampermonkey-compatible engine (`GM_*` API, `@run-at`,
  `@match`, …) with a script manager
- **Passkeys in WebView** — a WebAuthn compatibility layer so passkeys
  work on sites that expect Chrome
- **Built-in authenticator** — TOTP 2FA with QR import/export (Google
  Authenticator transfer format); **password vault** — encrypted,
  per-site, with a save/fill chip
- **Media** — background audio playback with keep-alive,
  picture-in-picture, silence-skipper
- **Translate** — page translation plus on-device screen OCR translation
  (tesseract.js core downloaded on demand — nothing bundled)
- **Voice search** — fully on-device: the system offline recognizer first,
  an optional local whisper-class model (downloaded once, never uploaded)
  as the fallback tier
- **Five themes × light & dark** — Classic, Aura (glass), Mono, Origins,
  Pulse; per-theme accents, corner radii and icon weights
- **Private by construction** — no accounts, no telemetry, no analytics,
  no push services; the app never talks to any server except the sites
  you visit, the filter-list update source, and the GitHub releases page
  when you tap "check for updates"
- **Small extras** — QR share/scan, page outline, read-aloud, night
  screen, site zoom, desktop-site per host, Bolt Dash (an easter egg
  game — tap the version row in About seven times)

## Build from source

Requirements: JDK 17+ (21 tested), Android SDK 34, Gradle 8.9.

```
gradle assembleDebug
```

That is all — a debug build needs **no signing setup of any kind** (it uses
the standard Android debug key; a fresh clone builds with zero secret files
present). Output: `app/build/outputs/apk/debug/app-debug.apk`.

For a **release** build you need your own keystore; credentials are read
from a gitignored `local.properties` (template in `app/build.gradle`) or
`BOLT_STORE_FILE` / `BOLT_STORE_PASSWORD` / `BOLT_KEY_ALIAS` /
`BOLT_KEY_PASSWORD` environment variables. Without them `assembleRelease`
produces an unsigned APK on purpose. The project's official releases are
built and signed by the maintainer; the signing key is never in this repo.

### The release pipeline (the 2026-12-26 CI cutover)

GitHub Actions is now the **primary builder/signer/publisher**: every
`v*` tag pushed to this repo runs
[.github/workflows/release.yml](.github/workflows/release.yml) (the
byte-identical tracked copy rides `scripts/ci/release.yml`) — the
keystone pins FIRST (the decoded keystore's file-hash pin + the keytool
cert pin, before any build/sign), the gradle build with the `BOLT_*` env
signing, the FULL python gate ladder + the Robolectric suite, the
apksigner cert pin + the 3,000,000 B size law, the dual prerelease
publish (this SOURCE repo first, the releases repo last — the in-app
checker endpoint), and the download-back md5 + the /latest law (a beta or
rc never hijacks `/latest`; the stable keeps it). The four secrets ride
the repo's Actions secrets (never a tracked file). The maintainer's
local `release.sh` stays the FALLBACK pipeline.

## Documentation

- **[MAINTAINER.md](MAINTAINER.md)** — **the main history for reference
  has been moved here** (the README used to carry it; this front page
  stays short so the releases are one scroll away). It is the
  detailed reference for all future work: project layout, the
  anti-recycle / sandbox-wipe standing law, the full maintainer log
  (every fix, every law, future plans), and the release pipeline
  mechanics. Start there for anything deep — and for the background
  of any release before this one.
- **[CHANGELOG.md](CHANGELOG.md)** — the per-release changelog.
- **[THIRDPARTY.md](THIRDPARTY.md)** — third-party components and licenses
  (filter lists, the OCR core, the voice model weights).

## License

GPL-3.0 — see [LICENSE](LICENSE).

Third-party components and their licenses: [THIRDPARTY.md](THIRDPARTY.md).
