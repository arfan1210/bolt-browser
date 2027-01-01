# Third-party components

Bolt's own code is original work. The following third-party components are
bundled or used:

## Lightning FX reference renderer

`app/src/main/assets/lightning-fx.bundle.js` and `lightning-fx.css` bundle
React, React DOM, Scheduler and Tailwind CSS to render the local AI Studio
Lightning FX artwork and keyframes. React/React DOM/Scheduler are Copyright
Meta Platforms, Inc. and affiliates; Tailwind CSS is Copyright Tailwind Labs,
Inc. All are MIT-licensed; the notice is in
`app/src/main/assets/LICENSE-lightning-fx.txt`.

## Bundled filter list (the offline floor)

v1.4.37-beta22 (2026-12-12, the size round): of the seven lists that rode
the APK in beta21, only Peter Lowe's stays BUNDLED — the tiny offline floor
(70,939 B raw / ~23 KB compressed) that guarantees a fresh install blocks
the classic ad-server hosts with zero network. The other six left the APK
and download on first use (see the next section — the same attribution and
licenses apply, the delivery channel changed, not the content).

| File | What | License | Upstream |
|---|---|---|---|
| `app/src/main/assets/filters/peterlowe.txt` | Peter Lowe's ad-server host list (unmodified snapshot, `2026-12-11`) | Free to use with attribution (see the list header) | https://pgl.yoyo.org/adservers/ |

## Downloaded default-on filter lists (v1.4.37-beta21 bundled; beta22 on-demand)

The six DNS-grade lists ship NOTHING in the APK: the first-run fetch (or
"Update all" / an enable in Filter Lists) downloads the live list into
`filesDir/filters/builtin_<key>.txt` through the built-in update path with
per-key size guards (a CDN error page never blanks the adblock). Default
ON; the engine re-warms as each list lands. Byte-identical downloads of
the same upstream lists (same snapshots as beta21's bundled set):

| Key | List | License | Upstream |
|---|---|---|---|
| `easylist` | EasyList ad-blocking filter list (unmodified snapshot, `Version: 202610260831`) | Dual-licensed **GPL-3.0-or-later** / **CC BY-SA 3.0-or-later** | https://easylist.to/ · https://github.com/easylist/easylist |
| `easyprivacy` | EasyPrivacy tracker-blocking filter list (unmodified snapshot, `Version: 202610260831`) | Dual-licensed **GPL-3.0-or-later** / **CC BY-SA 3.0-or-later** | https://easylist.to/ · https://github.com/easylist/easylist |
| `agmobile` | AdGuard Mobile Ads filter, optimized build (unmodified snapshot, `2.0.58.50`, `2026-12-10`) | **GPL-3.0** (AdGuard) | https://github.com/AdguardTeam/AdguardFilters |
| `agurltrack` | AdGuard URL Tracking filter, optimized build (unmodified snapshot, `2026-12-11`) | **GPL-3.0** (AdGuard) | https://github.com/AdguardTeam/AdguardFilters |
| `agcookie` | AdGuard Cookie Notices filter, optimized build (unmodified snapshot, `2026-12-10`) | **GPL-3.0** (AdGuard) | https://github.com/AdguardTeam/AdguardFilters |
| `hzpro` | HaGeZi's Multi PRO DNS blocklist, ABP format (unmodified snapshot, `2026.1211.0746.16`) | **GPL-3.0** | https://github.com/hagezi/dns-blocklists |

The two EasyList lists are © The EasyList authors, the AdGuard lists are ©
AdGuard, the HaGeZi list is © Niqui/HaGeZi — each downloaded unmodified
with their original headers intact. The license texts:
[GPL-3.0](https://www.gnu.org/licenses/gpl-3.0.txt) ·
[CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/legalcode.txt).

## Optional downloaded filter lists (v1.4.37-beta18; grown in beta19; beta21 trimmed)

These are NOT bundled — the user opts in from Filter Lists (or the Shield
sheet) and the app downloads the live list at runtime (the Brave model).
Nothing ships in the APK; the entries exist for attribution:

| List | What | License | Upstream |
|---|---|---|---|
| uBlock filters — Quick fixes | uBO's anti-adblock and breakage-fix list | **GPL-3.0** (uAssets) | https://github.com/uBlockOrigin/uAssets |
| uBlock filters — main | uBO's core filter list (v1.4.37-beta19) | **GPL-3.0** (uAssets) | https://github.com/uBlockOrigin/uAssets |
| uBlock filters — Mobile | uBO's mobile-optimized rules (v1.4.37-beta19) | **GPL-3.0** (uAssets) | https://github.com/uBlockOrigin/uAssets |
| uBlock filters — Privacy | uBO's tracker/privacy list (v1.4.37-beta19) | **GPL-3.0** (uAssets) | https://github.com/uBlockOrigin/uAssets |
| AdGuard Base (optimized) | AdGuard's core filter, optimized build (v1.4.37-beta20) | **GPL-3.0** (AdGuard) | https://adguard.com/en/filter-rules.html |
| HaGeZi Multi Ultimate | The aggressive DNS-blocklist tier, ABP format (v1.4.37-beta21) | **GPL-3.0** | https://github.com/hagezi/dns-blocklists |

v1.4.37-beta21 moved Peter Lowe, AdGuard Mobile Ads and AdGuard URL
Tracking (plus Cookie Notices and HaGeZi PRO) into the APK; v1.4.37-beta22
moved that whole set to the DOWNLOADED default-on set above (the size
round — the APK returned to ~2.6 MB). The beta20-era "AdGuard Mobile
tracking" entry pointed at AdGuard filter id 16, which is actually the
AdGuard **French** filter — retired (see the `DOWNLOAD_CATALOG` note in
FilterEngine.java).

## Dependencies (Apache-2.0)

| Library | Version | License | Notes |
|---|---|---|---|
| `androidx.appcompat` | 1.7.0 | Apache-2.0 | UI compatibility |
| `androidx.core` / `androidx.annotation` | 1.13.1 / 1.8.0 | Apache-2.0 | core utilities |
| `androidx.recyclerview` | 1.3.2 | Apache-2.0 | lists & grids |
| `androidx.viewpager2` | 1.1.0 | Apache-2.0 | speed-dial pager |
| `androidx.media` | 1.7.0 | Apache-2.0 | background playback |
| `androidx.webkit` | 1.14.0 | Apache-2.0 | WebAuthn/WebView bridge APIs |
| `com.google.zxing:core` | 3.5.3 | Apache-2.0 | QR encode/decode (pure-Java module) |
| `org.jetbrains.kotlin:kotlin-stdlib` | 1.9.24 | Apache-2.0 | Kotlin support |

## Dependencies (BSD-2-Clause)

| Library | Version | License | Notes |
|---|---|---|---|
| `org.commonmark:commonmark` | 0.24.0 | BSD-2-Clause | Markdown parser for Bolt AI chat rendering (pure Java, zero resources) |
| `org.commonmark:commonmark-ext-gfm-tables` | 0.24.0 | BSD-2-Clause | GFM pipe-table extension for the same renderer |
| `org.commonmark:commonmark-ext-gfm-strikethrough` | 0.24.0 | BSD-2-Clause | GFM `~~strikethrough~~` extension (v1.4.21) |

## Dependencies (GPL-2.0 with linking exception)

| Library | Version | License | Notes |
|---|---|---|---|
| jlatexmath-android (thin AAR) | 0.2.0 | **GPL-2.0 + linking exception** | Full TeX rendering (matrices, cases, align) for Bolt AI math — a fork of [JLatexMath](https://github.com/opencollab/jlatexmath) packaged for Android by noties; the linking exception (added upstream after community discussion) permits use in GPL-3.0 Bolt. v1.4.24 ships it as a THIN AAR (`app/libs/jlatexmath-thin.aar`, reproducibly built by `scripts/thin_jlatexmath.py` from the pinned upstream artifact): the engine classes and XML descriptors ride the APK, the 30 bundled TTF font binaries (455,768 B — ~470 KB) were stripped and download on demand on first math use from the upstream repo's own tagged assets (jsDelivr + raw.githubusercontent, `util/MathFonts.kt`), and the `JLatexMathAndroid` resource-loader seam class is re-implemented in the app's source tree (same package, same public API) to fall through from APK assets to the downloaded pack. The font pack files are byte-identical to the upstream AAR's (same tag); the licences directory of the original AAR stays bundled. Initialized lazily; its auto-init provider is removed from the merged manifest. Upstream: https://github.com/noties/jlatexmath-android |

The engine logo drawables for DuckDuckGo, Brave and Startpage are rendered
from the [simple-icons](https://simpleicons.org/) CC0 outlines with each
brand's table color; Bing's mark is bing.com's own Fluent icon shape.
Trademark rights in those marks belong to their respective owners.

## AI Studio visual assets

The Android visual refresh follows the public [Bolt-Browser-AI-Studio](https://github.com/arfan1210/Bolt-Browser-AI-Studio)
project (`cda1cd2`, 1.4.37-beta57): its `public/bolt-icon.png` supplies the
Bolt app/start-page mark, and its UI's Lucide outline style is used for the
matching Android toolbar and common-action vector drawables. The Lucide paths
are generated from `lucide-static` 1.94.0; the ISC license is bundled at
`app/src/main/assets/icons/LUCIDE-LICENSE.txt`.

The AI Studio UI specifies **Plus Jakarta Sans** and **JetBrains Mono**.
Their static weight instances are bundled for offline use under
`app/src/main/res/font/`; both families are under the SIL Open Font License
1.1, with copyright and license texts in `app/src/main/assets/fonts/`.
Upstream: [Plus Jakarta Sans](https://github.com/google/fonts/tree/main/ofl/plusjakartasans)
and [JetBrains Mono](https://github.com/google/fonts/tree/main/ofl/jetbrainsmono).

## Downloaded at runtime (not bundled)

- **tesseract.js** (Apache-2.0) + `tessdata_fast` models — fetched once on
  demand from jsDelivr for on-device screen OCR; nothing ships in the APK.
- **transformers.js** (Apache-2.0, jsDelivr-served) + **moonshine-tiny**
  q8-quantized ONNX weights (Apache-2.0, Useful Sensors) — v1.4.37-beta23's
  on-device voice recognition (the lighter-model law: whisper-tiny.en's
  41 MB pack was not whisper-flow-class, so the edge-native moonshine-tiny
  took the tier — ~32 MB, roughly whisper-tiny accuracy on short-form
  dictation at a fraction of the decode cost on a low-end CPU): the
  ~0.9 MB WASM library loads from the pinned jsDelivr immutable cache (the
  same CDN family tesseract.js rides) and the model files download once
  from the huggingface.co file CDN into `filesDir/voicemodels/` (metered
  connections ask first). Recognition runs 100% on-device inside a
  headless WebView — no Google, no third-party service, no account; the
  transcript never leaves the phone. The APK carries only the ~4 KB host
  page (`assets/voice.html`).
- **TinyASR** (github.com/dkaraush/tinyasr) — v1.4.37-beta109's third
  on-device voice engine, NOT bundled in the APK: the release workflow
  cross-compiles the stripped `libtinyasr_jni.so` (arm64-v8a, INT4
  Zipformer, NEON/dotprod/i8mm runtime dispatch) from the pinned upstream
  revision and publishes it as a release asset; the app downloads it on
  demand into `filesDir/voice/tinyasr/` (sha256 verified), together with
  the **en-ru-uk** model pack from `TelegramMessenger/TinyASR` and the
  **Silero VAD** ONNX model. Engine and models: **Apache-2.0** (upstream
  `tinyasr`). **Silero VAD**: **MIT** (Silero Team). Training data:
  **YODAS v3** (English/Russian/Ukrainian speech corpus) under
  **CC-BY-3.0** (CC BY 3.0) — attribution to the YODAS project. Nothing ships in the
  APK; the download prompt names the honest ~37 MB total before any byte
  is fetched. `tinypar` (optional punctuation model) and `tinylid`
  (language ID) are not downloaded.

## Platform

- Built against the Android SDK / AndroidX, runs on the system WebView
  (Chromium). Not affiliated with Google, EasyList, or any other project
  named above.
- v1.4.37-beta89: the SponsorBlock feature (and this section's
  third-party call) is retired end-to-end — Bolt no longer talks to any
  sponsor-segment API. Users who want sponsor-skipping can install a
  userscript; the browser never auto-skips.
