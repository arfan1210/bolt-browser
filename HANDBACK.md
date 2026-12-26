# HANDBACK.md — v1.4.37-beta93 (continue-anywhere notes)

## Round beta93 (2026-12-26) — click-to-select element picker

OWNER ASK: keep the automatic wait skipper; sites that fail can have the
shield turned off temporarily. Send Anywhere's existing skip must remain.
Replace the confusing element picker with a tap/click on the target, then a
visible outline around the selected element before committing.

DONE:
- MediaHook.core() picker now listens for click rather than using
  touchmove/touchend as a drag-to-highlight/lock gesture.
- The clicked element is outlined green immediately; the action bar remains
  Block / Wider / Preview / Cancel.
- Picker chrome is ignored by walking ancestors, so taps on toolbar children
  cannot accidentally become new page selections.
- Block and Cancel both disarm the picker and clear the outline/toolbar.
- beta92 auto-skip rules and transferAdDefuserJs are untouched.

GATE: scripts/test_element_picker_beta93.py checks picker wiring, selection
outline, toolbar exclusion, and teardown. scripts/check_js.py validates the
assembled MediaHook JavaScript syntax in CI.

FIELD CHECK: on a page with a banner, open Shield → Block elements, tap the
banner once, confirm the green outline encloses the intended element, then
tap Block. Also try Wider, Preview, Cancel, and a toolbar tap. Verify the
banner remains hidden after reload. Confirm Send Anywhere's skip still works;
if another host refuses the download, turn the shield off for that site.

NOT DEVICE-VERIFIED: GitHub's side workflow builds a separately signed
com.bolt.browser.side APK with a fresh key each run. It installs beside the
main app and is not an in-place update to the production package.

---

# HANDBACK.md — v1.4.37-beta92 (continue-anywhere notes)

## Round beta92 (2026-12-26)
OWNER DECISION: keep the auto wait skips on. A site that refuses a download is
handled by turning the shield off for that site. Do not remove skips again
without being asked. The Send Anywhere skip (`transferAdDefuserJs`) only arms
with the shield on; beta90-92 did not edit it.

---

# HANDBACK.md — v1.4.37-beta91 (continue-anywhere notes)

## Round beta91 (2026-12-26)
FIELD: the wall sometimes appears (late patch); wait skips are unreliable and
some hosts refuse downloads because the wait was faked.
DONE: `CosmeticDocStart.armWallBootstrap` (per WebView, before load: Tab.buildWeb
+ popup child; disarmed when the shield is off for a family site); skips removed
for rapidgator/katfile/mega4up/up-4ever in `UBLOCK_SCRIPTLET_COVER`.
OPEN: parser gaps in `UBLOCK_ROADMAP.md` (start with entity domains `name.*`).
zdrive skip kept, unverified. Which hosts refused a download was not named.

---

# HANDBACK.md — v1.4.37-beta90 (continue-anywhere notes)

State for the next session or another AI: read this section first.

## Round beta90 (2026-12-26) — the quiet shield

ASK (owner): review the native uBlock port; upfilesgo.com still detects the
blocker; uBlock sometimes breaks captchas.

REVIEW: keep the port, do not rewrite. It is a Java reimplementation of part
of the filter syntax, not uBO itself (a WebView cannot run the extension).
Known gaps: (1) `trusted-create-element` (AdGuard's UpFiles fix for
upfiles.app/falpus/fooak) is unimplemented and silently dropped; (2) these
names are in SCRIPTLET_KNOWN with no runtime case, so they are silent no-ops:
xml-prune*, trusted-replace-argument/-xhr-response/-outbound-text,
trusted-edit-inbound-object, trusted-rpfr, trusted-create-html,
trusted-suppress-native-method, trusted-override-element-method,
proxy-apply-config; (3) request types are guessed from extension + Accept.

CHANGED: `adblock/ShieldCompat.java` (new), `TunnelBlock.stealthPage`,
`BrowserActivity` (stub answers, scriptListsOn), `FilterEngine` captcha list.
Gate: `python3 scripts/test_shield_compat.py`.

STALE GATES: `scripts/run_gates.py` already fails 132/163 on untouched
beta89 on this branch (old version pins, sandbox-only paths, no network for
jars). Side builds do not run it. Repair is a separate round.

RELEASE PATH: work on a `wip/*` branch (no release), then fast-forward
`feat/features-fixes` (side-release.yml builds and publishes), then mirror the
APK to bolt-browser-releases.

RELEASED: side-20261226-run36 (Bolt-Side-1.4.37-beta90-side-run36.apk, sha256
021c11db699649ff994ae0d6287cba182a0e44c971354c9986caf8ad7783ef12), source repo
only, CI compile green. NOT mirrored to bolt-browser-releases (that session
could not create releases); earlier side builds were not mirrored either.

NEXT IF THE WALL REMAINS: export the log from one upfilesgo.com attempt;
read `upfiles net block ... rule=stub`, `ladder=`, `open w=`, `captcha t=`.
If no `rule=stub` rows appear and it still walls, the check is not a blocked
request (look at popups: `popup kind=`, then at the vhit report).

---

# HANDBACK.md — v1.4.37-beta89 (continue-anywhere notes)

State for the next session or another AI: read this section first.

## Round beta89 (2026-12-26) — the native-host scriptlet stand-down

FIELD INPUT (owner, beta88 log): "The ublock setting specifically seems to
be blocking the captcha in upfilesgo.com and not letting me progress."

WHAT THE LOG PROVED: on the same upfilesgo.com session, before the ublock
level landed, `cosmetic docstart host=upfilesgo.com ... sj=0` and the
captcha worked (`captcha t=2 st=unsolved tb=1 scr=1 by=centratag captcha`,
then `ladder=released`). After `shield level=ublock` and
`cosmetic docstart host=upfilesgo.com ... sj=25472`, the captcha step read
`captcha t=2/6/11 st=loading tb=0 scr=0 btn=0 by=-` and the button never
enabled. `pss=566.8MB preset=ublock rules=693517` in the same slice shows
the full catalog was live.

ROOT CAUSE: only the ublock tier parses AdGuard Base (`presetCatalogOn`).
That list carries site-scoped scriptlets for this family
(`adguardbase.txt` lines 5790-5794 and 17572-17574):
`abort-current-inline-script document.addEventListener history.pushState`,
`prevent-window-open`, `prevent-fetch mode:no-cors`, `set-constant
shouldOpenPopUp false`. The abort rule throws inside the page's own inline
block, so every registration after that line dies and the site never
creates the Turnstile script tag (`scr=0`).

FIX THIS ROUND:
1. `BrowserActivity.buildCosmeticPayload` — `sj` is EMPTY on the UpFiles
   family (`CosmeticDocStart.upfilesFamily(base)`). The family's fixes are
   native, so the external scriptlets are not needed there. Network
   blocking, the CSS sheet, `applyUpfilesPopupDoor`, `upfilesWallJs()`,
   `upfilesCaptchaJs()` and the late-sweep leg are unchanged.
2. New diagnostic: `upfiles net block page=<base> host=.. type=.. rule=..
   path=..` — family pages only, 12 rows per page, cleared at each
   document start.

WHAT TO CHECK IN THE NEXT FIELD LOG: `cosmetic docstart
host=upfilesgo.com ... sj=0`; `sj upfiles wall host=upfilesgo.com` and
`sj captcha probe host=upfilesgo.com shield=1` still fire; `sj spoof
leg=vhit` returns; the captcha census reads `tb=1 scr=1` and then
`st=solved btn=0`; and `upfiles net block` rows name any remaining refused
subrequest. Nothing here is device-verified yet.

## Round beta88 (2026-12-26) — the captcha takeover + the shield cards

FIELD INPUT (owner, beta87 log): "Upfilesgo.com still does not show me the
captcha and as a result click here to continue does nothing and I cannot
progress. Same issue with shield off. Maybe your shield off is not truly
turning off the shield." Plus: "let me choose my mode just after clicking
the shield — 3 cards for the low, balanced, ublock from the quick settings
instead of having to go into deep filters."

WHAT THE LOG PROVED: `sj captcha probe host=upfilesgo.com shield=?`,
`captcha st=loading`, then `captcha t=2/6/12/20 st=loading tb=0 ifr=0
btn=0` — `window.turnstile` never appeared, no challenge iframe and (with
the new `scr=` field next round we will see it) no Cloudflare script tag
was ever requested. The site's own render path never ran, so the widget
stayed "loading" and the button stayed disabled with a live-looking label.

ROOT CAUSE, read from the live step (2026-12-26): the captcha step is
`div.cf-turnstile#captcha-1[data-sitekey=0x4AAAAAACOs2qXUfX8e7LFB]
[data-captcha=loading]`; the site bundle `frontend-CDqELjz_.js` creates
`challenges.cloudflare.com/turnstile/v0/api.js?render=explicit` on
DOMContentLoaded and calls `turnstile.render(el)` on its load. In a plain
Chromium the same page reaches `data-captcha=solved` with no tap. The
button is held by `data-busy-by="ladder centratag captcha"` and the
captcha hold is the one that stayed.

FIXES THIS ROUND:
1. `CosmeticDocStart.upfilesCaptchaJs()` now takes the widget over:
   5 s = load api.js ourselves when no Cloudflare script tag exists
   (page CSP nonce when present); 11 s = load our own copy even when the
   site left a hung tag; render with the element's sitekey and a callback
   that sets `data-captcha=solved`, cuts the captcha hold from
   `data-busy-by`/`data-wait-for`, enables the button and re-asserts it
   for 10 s. Armed in BOTH shield states.
2. VERIFIED in a real Chromium against the live site with the site's own
   bundle aborted (the exact field failure): widget rendered,
   `data-captcha=solved`, button enabled, click reached "Your download is
   ready!". This is a local browser test, not a device test.
3. Shield-off proof: the wall patch is skipped with the shield off and the
   skip logs (`sj upfiles wall skip shield=0 host=`); the probe line
   carries `shield=0|1`.
4. LAYOUT: the Shield sheet opens with three protection cards (Low,
   Balanced, uBlock) at the top — the same `MenuCards` tiles the quick
   settings paint, running level check-marked in the sheet title. A tap
   writes the preset (one pref derives everything), syncs the tunnel,
   fetches missing lists, reloads the live page and logs `shield level=`.

NEXT FIELD CHECK: on the captcha step look for `captcha own=ask` then
`captcha own=render` then `captcha own=solved`, and the `captcha t=..
scr=.. by=..` rows. If `own=ask` never appears, the payload did not arm
(check `sj captcha probe host=upfilesgo.com shield=`). If `own=load-fail`
appears, the WebView cannot reach challenges.cloudflare.com — read the
`tunnel refuse` lines. A `st=solved btn=0 by=-` row plus a page that moves
to the download step closes this case.

## Round beta87 (2026-12-26) — the captcha truth

FIELD INPUT (owner, beta84 log): "The captcha still does not load even with
the ad block off"; "the adblock scores on multiple test sites are still not
100%". The log proved the ladder door works: `sj upfiles popup=auto`,
`sj spoof leg=ladder=open`, `click t=Click here to continue st=open` twelve
times with no navigation, and NO `open w=` line at all.

ROOT CAUSE — read from the live upfilesgo.com pages (2026-12-26, fetched with
curl: the download page, its `file-gate-B3b7MWIS.js` deobfuscated with node,
and the captcha step's POST/redirect page), NOT guessed:
1. The captcha step is Cloudflare Turnstile
   (`challenges.cloudflare.com/turnstile/v0/api.js?render=explicit`, sitekey
   0x4AAAAAACOs2qXUfX8e7LFB, `div.cf-turnstile[data-captcha]`).
2. Its submit control carries `data-busy-by="ladder centratag captcha"`, so
   it stays DISABLED until the widget's `data-captcha` reads "solved" (the
   hold module releases only on solved).
3. The button label is the ladder's "released" label, which already reads
   "Click here to continue". So a disabled, dead button looks ready.
   THAT is the dead click. No adblock rule is involved: the ladder itself
   installs, runs its `detectAdblock` check, releases its own hold and sets
   `data-ladder-state` — the captcha hold is the only one left.
4. `file-gate.js` also treats a missing `window.vhit.detectAdblock` as
   BLOCKED, and its adblock promise race times out to false; the beta80
   wall patch handles the shield-ON half.

FIXES THIS ROUND:
1. `CosmeticDocStart.upfilesCaptchaJs()` — page evidence + one rescue, armed
   on the UpFiles family in BOTH shield states (it is not an adblock fix).
   Logs `captcha st=`, a 2/6/12/20 s census `captcha t=.. st=.. tb=.. ifr=..
   btn=..`, any Cloudflare error (`captcha err=`), and when the site's own
   loader has given up ("unavailable") loads the Turnstile script once
   itself with the page nonce and renders the widget (`captcha own=`).
2. `FilterEngine.isCaptchaHost()` — `challenges.cloudflare.com`,
   `hcaptcha.com`, `recaptcha.net` are NEVER blocked, in `blocked()` and in
   `TunnelBlock.refuseFor()`. The lists' own captcha exceptions are
   `$script`-typed and the tunnel asks with Type.OTHER, so no exception could
   ever apply to a CONNECT.
3. SPEED: `presetSheetBudget("ublock")` was Integer.MAX_VALUE; the beta84
   log read `css=275104 sheet=14488/342` on mobilism.me — 275 KB of CSS
   applied per new document. The uBlock level now admits 128 KB of selector
   text. Scores come from the network pass; CSS bytes only cost frames.
4. SCORE: the tester census also covers superadblocktest.com,
   canyoublockit.com and d3ward.github.io; the DOM read-back stays on
   adblock-tester/turtlecute.

NEXT FIELD CHECK (upfilesgo.com, captcha step): look for
`sj captcha probe host=upfilesgo.com`, then `captcha st=loading` and the
census rows. Read `tb=`, `ifr=` and `btn=` on the 12 s row:
- `tb=0 ifr=0` after 12 s = the Turnstile script never loaded (network or a
  blocker — read `captcha own=load-fail` and the `tunnel refuse` lines);
- `tb=1 ifr=1 st=loading` = the challenge iframe exists but never solves
  (Cloudflare-side; read `captcha err=`);
- `st=solved btn=0` = the captcha works and the button is live.
Report the exact rows either way.

NOT DONE / OPEN: the score question stays open until a tester log carries
`tester page score= fail[i]=` (adblock-tester) or `tester-probe` rows (the
other three). 100% is often not reachable on these pages (their own
measurement, not our verdicts); the rows name the lost points.
## Round beta86 (2026-12-26) — autofill clobber fix + Authenticator shortcuts + uBlock audit

CONTAINER TABS (CLOSED ✅):
- Confirmed working on device in beta85:
  - `12-26 13:15:47.849 container open n=1 mode=copy multiprofile=1`
  - `12-26 13:15:47.986 container mode=copy cookies=63 hosts=5 isolated=1 verdict=ok`
  - `12-26 13:15:54.250 webview= door=container name=bolt-container-1 active=bolt-container-1`
  - `12-26 13:15:54.461 container clone=manager cookies=63 hosts=5 httponly=- retry=1`
  - Zero `container inject` lines. Case closed.

AUTOFILL FIX ("Content cannot autofill" on Android 10 / sdk29 RMX2020):
- Log showed `12-26 13:15:10.099 af structure kind=top` (NOT `kind=virt`).
- Root cause: `BrowserActivity.pwfocus` called 1-arg
  `afm.requestAutofill(t.web)`. On Android 8–13, Chromium WebView uses VIRTUAL
  autofill nodes (`notifyVirtualViewEntered(view, virtualId, bounds)`). The
  1-arg overload tells Android Autofill to inspect the top-level `WebView`
  container instead of the focused HTML `<input>` virtual child, clobbering
  Chromium's active autofill session and making Google/Bitwarden/Proton show
  "Content cannot autofill".
- Fix: Removed the automatic `requestSystemAutofill("pwfocus")` call in
  `BrowserActivity.java` and logged
  `af request skip=webview-native why=pwfocus en=<0|1> svc=<0|1>`. Chromium now
  owns its virtual autofill session cleanly.

SETTINGS:
- `SettingsItemsActivity.java`: Added **Authenticator** (`AuthenticatorActivity`)
  shortcut directly under both:
  1. Privacy/Passwords (**Saved passwords** / **Password manager autofill**)
  2. Advanced/Passkeys (**Passkey status** / **Stored passkeys**)

UBLOCK FINDINGS & SUGGESTIONS (from beta85 log, `os=10/sdk29 total=2788MB`):
1. **Heavy generic CSS on `z.ai` / `zx.ai`:**
   - `cosmetic docstart host=zx.ai bytes=276310 css=275250 ms=25 sheet=14486/345`
   - `cosmetic docstart host=z.ai bytes=276310 css=275250 ms=11 sheet=14486/345`
   - Suggestion: Inject only site-specific cosmetic rules at `docstart`, and
     either defer the 14k generic selectors until after first paint or skip
     them on SPA chat apps / `fast` preset.
2. **High memory & slow startup in `ublock` preset:**
   - `filters ready rules=687338 ms=10488 gen=1 pss=470.0MB preset=ublock`
   - `cat=321257/10290KB` + `hz=241079/5439KB` drive PSS to 470 MB (~17% of
     2.7 GB device RAM) and trigger frequent `trimMemory level=15`.
   - Suggestion: Recommend/default to `fast` or `balanced` on devices with
     ≤ 3 GB RAM, or make `cat` / `hz` opt-in even inside the `ublock` preset.
3. **Minor note:** `12-26 13:15:56.464 perf nav commit=341 finish=54146` was
   the `zx.ai` typo domain timing out (54 s), not a Bolt bug.

NEXT FIELD CHECK:
- Install `beta86` (uninstall old `Bolt Side` first due to random side-build
  signing key). Tap a login field with Google/Bitwarden/Proton enabled:
  check `af request skip=webview-native why=pwfocus en=1 svc=1` and whether
  "Content cannot autofill" is gone.
- Open **Settings** and confirm **Authenticator** appears under both
  Passwords and Passkeys.

## Round beta85 (2026-12-26) — container cookie copy fix + password manager upgrade

FIELD INPUT (owner, 12-26 12:08–12:11 log):
- Container tab (both modes) failed to retain Google/z.ai logins and Google
  complained about cookies; user wants **Copy of main** to retain main
  logins while staying isolated from other tabs.
- Google autofill passwords did not fill after picking an account.
- Upgrade Password Vault to support external password managers (Bitwarden,
  Google, Proton Pass, etc.) natively while keeping Bolt's built-in vault.

LOG EVIDENCE:
- `12-26 12:09:31.495 container open n=1 mode=copy multiprofile=1`
- `12-26 12:09:31.552 container mode=copy cookies=0 isolated=1 verdict=no-profile-cookie-manager`
- `12-26 12:09:41.608 webview= door=container name=bolt-container-1 active=bolt-container-1`
- `12-26 12:09:41.722 container clone=threw cookies=0 httponly=- retry=1`
- `12-26 12:09:47.862 container inject n=1 cookies=0 httponly=4 src=session`
- `12-26 12:09:57.800 container inject n=1 cookies=13 httponly=26 src=session`
- `12-26 12:09:55.772 af pwfocus host=accounts.google.com on=1 vault=0`
- `12-26 12:09:55.802 af request fired=1 why=pwfocus svc=0`
- `12-26 12:09:55.803 af chip svc=0 door=vault host=accounts.google.com`
- Zero `af structure kind=...` lines in the entire log.

ROOT CAUSES FOUND:
1. **Off-UI-thread `ProfileStore` / `CookieManager` / `copyBackForwardList` calls:**
   - `cloneMainCookiesIntoContainer` and `retryContainerManagerClone` ran inside
     `new Thread(...)`. In `androidx.webkit`, `ProfileStore.getInstance()`,
     `getOrCreateProfile()`, `getProfile()`, and `Profile.getCookieManager()`
     are `@UiThread` APIs; `WebView.copyBackForwardList()` is also UI-thread
     only. Calling them on a background thread threw, and the inner `catch`
     misreported `verdict=no-profile-cookie-manager` while the outer `catch`
     logged `container clone=threw`.
   - That falsely armed `containerCookieInject` (`document.cookie`), which
     dropped all 26 HttpOnly Google cookies and broke Google login.
2. **Missing `Path=/; Secure` on cloned cookies:**
   - `copyCookiesToJar` wrote bare `name=value` without `; Path=/; Secure`, so
     Chromium silently rejects `__Host-` and `__Secure-` Google auth cookies.
3. **Plain `WebView` in container tabs:**
   - `Tab.createContainerWeb` constructed `new WebView(wctx)` instead of
     `new BoltWeb(wctx)`, missing `onProvideAutofillVirtualStructure` diag
     and `SelectionActions`.
4. **Device autofill service reported `svc=0`:**
   - `afm.hasEnabledAutofillServices()` was `false` on the user's device, and
     `PasswordVaultActivity` had no direct autofill manager picker or CSV
     import door for external managers.

FIXES THIS ROUND:
1. `BrowserActivity.java`: Added UI-thread `resolveContainerCookieManager(...)`
   and `collectVisitedHostsUi(...)` (includes `accounts.google.com` when a
   `google.com` tab/history exists). Updated both
   `cloneMainCookiesIntoContainer` and `retryContainerManagerClone` to resolve
   the profile manager and hosts on the UI thread, cancel `containerCookieInject`
   when a real `CookieManager` exists, and log `err=<SimpleName>` on failure.
2. `BrowserActivity.java`: `copyCookiesToJar(dst, hosts)` deduplicates targets
   and writes `; Path=/; Secure` so `__Host-`/`__Secure-` cookies survive.
3. `BrowserActivity.java`: `openNextContainerTab()` lists **Copy of main**
   first and **Fresh** second; beta83's Fresh isolation, slot clearing, and
   `nextFreeContainerId()` (1..20) remain intact.
4. `Tab.java`: `createContainerWeb` now instantiates `BoltWeb`.
5. `BrowserActivity.java`: `requestSystemAutofill` now logs `en=0|1` beside
   `svc=0|1`.
6. `PasswordVault.kt` & `PasswordVaultActivity.kt`: Added native
   **Password manager autofill** selector (opens Android's system autofill
   picker for Google, Bitwarden, Proton Pass, etc.) and RFC-4180 **Import from
   Google / Bitwarden / Proton** CSV importer (`PasswordVault.importCsv`) into
   Bolt's encrypted vault while keeping all built-in vault features.

NEXT FIELD CHECK:
- Open a container tab -> **Copy of main**. Log should show:
  `container mode=copy cookies=<N> hosts=<H> isolated=1 verdict=ok` (and NO
  `container inject` line). Verify z.ai / Google stays signed in, then switch
  account in the container tab and confirm Tab 1 stays on the original account.
- Open **Saved passwords** -> verify **Password manager autofill** opens the
  system picker and **Import from Google / Bitwarden / Proton** imports CSVs.
- On a login field, check `af request fired=1 why=pwfocus en=0|1 svc=0|1` and
  `af structure kind=virt` (now including container tabs).

NOT DONE / OPEN:
- Native cloud API sync (Bitwarden/Proton OAuth vault APIs) is not yet built;
  system Android Autofill service + native CSV import cover Google, Bitwarden,
  Proton Pass, and 1Password today with zero third-party SDK bloat.

### Post-release verification (2026-12-26 06:57 UTC)
- The owner's 12:49–12:53 (UTC+6) log was still running **beta84**, NOT beta85:
  - Log showed `af request fired=1 why=pwfocus svc=0` (missing beta85's `en=`).
  - Log showed `container mode=copy cookies=0 isolated=1 verdict=no-profile-cookie-manager` (missing beta85's `hosts=` and `err=`).
  - Log showed `container clone=threw cookies=0 httponly=- retry=1` (missing beta85's `err=`).
- Likely cause: `side-release.yml` signs every side build with a fresh random
  keystore, so Android cannot update-in-place over beta84 — the old **Bolt Side**
  must be uninstalled before installing `Bolt-Side-1.4.37-beta85-side-run31.apk`.
- Verified directly inside the published `side-20261226-run31` APK DEX bytes:
  `Import from Google / Bitwarden / Proton`, `resolveContainerCookieManager`,
  `collectVisitedHostsUi`, `Copy of main — keep your logins, isolated from main`,
  ` en=`, ` hosts=`, and `importCsv` are all present (`True`).
- Also note from the beta84 log: `af structure kind=top` IS firing on
  `accounts.google.com` in normal tabs, and `vault=0` (Bolt's vault is empty).
  Wait for a fresh log from **beta85** (look for `en=`, `hosts=`, and `err=` in
  the diag) before making any further code changes.

## Round beta84 (2026-12-26) — the file-host door + speed

NUMBERING NOTE: beta82 and beta83 were published the same day by other
sessions (Send Anywhere relay iframe, container tab isolation), so this round
is beta84. Their work is merged below and untouched.

FIELD INPUT (owner, no log this round): "upfilesgo.com downloads still
cannot continue, click here to continue does nothing"; "adblock scores
dropped"; "adblock made the browsing experience slower". Send Anywhere was
handed to another agent and is NOT touched here.

READING AND FIXES:
1. The ladder popup. Tab.buildWeb sets
   `setJavaScriptCanOpenWindowsAutomatically(false)`; the UpFiles ladder opens
   its verification window from a script step, not from the click, so
   Chromium dropped it and the Continue control looked dead. The family now
   gets the automatic-popup door (restored when the tab leaves the family),
   and the first two popups from a family page open as the visible related
   child so `window.opener` survives. Later popups face the standing ad gate.
2. Score. `cssFor` groups 32 selectors per rule; CSS drops the WHOLE rule on
   one invalid selector. `selectorSane` only checked balance, so unknown
   pseudo names (`:matches(`, `:contains(`, vendor pseudos) still killed 31
   good selectors. New `pseudoGroupSafe()` keeps such selectors out of
   groups. Diag: `sheet=grouped/alone` on the cosmetic docstart row.
3. Speed. (a) the procedural and scriptlet payload halves are now cached
   (cosmeticPartCache, keyed by cssCacheKey); (b) CosmeticDocStart.ARMED is a
   12-family LRU and the evicted handle is removed (it used to grow with every
   site family the WebView ever visited).
4. Log capture: `sj upfiles popup=auto|blocked`, `open w=.. host=..`,
   `click t=.. st=..`, `ladder=..`, `cosmetic docstart ... ms= sheet=`.

NEXT FIELD CHECK: on upfilesgo.com, look for `sj upfiles popup=auto`, then
`click t=... st=walled|...`, `open w=0|1 host=...`, `ladder=<new state>` and
a working captcha/Continue. For the score, read `sheet=g/a` and the tester
page score/fail rows. For speed, read `ms=` on the cosmetic rows.

NOT DONE / OPEN: the ad-popup ask dialog still appears for later family
popups; the tunnel and preset budgets were not changed.

## Round beta83 (2026-12-26) — container tab isolation

USER REPORT: opening Google in Tab 1 (Account A), then opening a second container tab and logging into Account B should NOT switch Tab 1. Currently container tabs do not isolate properly.

ROOT CAUSES FOUND:
1. **Unconditional cookie cloning poisoned EVERY container (even Fresh & Isolate):**
   - `Tab.createContainerWeb` unconditionally called `cloneDefaultCookieDb(c, name)` before creating every container WebView.
   - `BrowserActivity` line ~9327 unconditionally called `retryContainerManagerClone(t.profileId)` on every container WebView construction.
   - Result: Fresh containers and `isolateLoginNow` tabs silently received Account A's cookies from the main profile.
2. **Wrong `CookieManager` in `Tab.buildWeb`:**
   - `Tab.buildWeb` always called `CookieManager.getInstance()` (the default profile's manager) instead of the container profile's own `CookieManager`, so `setAcceptCookie(true)` and `setAcceptThirdPartyCookies(w, true)` were never applied to container profiles.
3. **Previously poisoned `bolt-container-N` profiles persisted old main cookies:**
   - Opening a Fresh container on a reused slot never cleared leftover cookies/WebStorage.
4. **Container slot wrap-around collisions:**
   - `openNextContainerTab()` and `isolateLoginNow()` capped at 5 and wrapped to `1`, colliding with live Container 1 tabs.

FIXES THIS ROUND:
1. Removed unconditional `cloneDefaultCookieDb` call from `Tab.createContainerWeb`; logged `active=<WebViewCompat.getProfile(w).getName()>` on the `webview= door=container` diag line to prove isolation on device.
2. Added `Tab.cookieManagerFor(int n)` and used it in `Tab.buildWeb` so container WebViews enable first- and third-party cookies on their own `Profile.getCookieManager()`.
3. Added `Tab.clearContainerProfile(Context c, int n, Runnable onDone)` to wipe cookies + `WebStorage` on unused Fresh / `isolateLoginNow` slots (clearing `containerInjectedHosts` too).
4. Added `containerWantsCopy` in `BrowserActivity`: `retryContainerManagerClone` now runs ONLY when the user explicitly picked "Copy of main".
5. Added `nextFreeContainerId()` (lowest free slot 1..20) used by both `openNextContainerTab()` and `isolateLoginNow()`.

NEXT FIELD CHECK:
- Open Tab 1 on Google (Account A), open **New container tab → Fresh**, confirm log shows `webview= door=container name=bolt-container-1 active=bolt-container-1`, `container clear n=1 ok=1`, and NO `container clone=` line.
- Log into Google Account B in Container 1; refresh Tab 1 — Tab 1 must stay on Account A.
- If `active=Default` or `container clear n=1 ok=0`, the device's WebView build is silently ignoring `setProfile` or `Profile.getCookieManager()`.

## Round beta82 (2026-12-26) — Send Anywhere relay iframe fix

- Live `FloatingMenu` bundle showed 6-digit relay receives use a hidden `<iframe src="...webfile/...">`, not `<a download>`.
- Intercepted iframe `src` setter + `setAttribute('src', ...)` in `CosmeticDocStart.transferFastClickJs()` and drove the single prewarm fetch + dialog directly from `Bolt.dlFast`.
- Fixed missing `Fx.hostOf(...)` calls in `BrowserActivity.onDownloadFailedItem` (`dl fail gate=skip reason=nofam`).
- Published as `side-20261226-run27` (`Bolt-Side-1.4.37-beta82-side-run27.apk`, commit `efce793`).

# HANDBACK.md — v1.4.37-beta81 (continue-anywhere notes)

State for the next session or another AI: read this section first.

## Round beta81 (2026-12-26) — the receive race

FIELD INPUT (owner, beta80 log, Send Anywhere only this round): the received
file still fails at download. The log now names the class:
- `09:01:37.174 dl offer send-anywhere.com p6bc6ee0a mime=application/
  vnd.android.package-archive`
- `09:01:37.360 dl prewarm id=17982540973431` (186 ms after the offer)
- `09:01:40.075 dl prewarm-adopt id=17982540973431`
- `09:02:06.436 dl result id=17982540973431 failed status=404 ct=text/html
  bytes=0/0 pw=0 err=HTTP 404`
- NO `dl re-request` line anywhere after it.

READING: the URL answered 404 with an HTML body and zero bytes, i.e. the
receive page had already retired the one-time link when Bolt asked. The page
tells its server the download is complete ~100 ms after the anchor click;
Bolt opened its socket 186 ms after the click. Two defects on top: the
failure leg returned silently (no re-request line) and the engine re-tried a
dead one-time URL three more times (about 26 s).

FIXES THIS ROUND:
1. The prewarm moved to the TOP of onDownloadStart (it used to sit behind the
   userscript check, the page repair and the name work).
2. New page-side anchor hook, CosmeticDocStart.transferFastClickJs(): an
   anchor with a download attribute on the TransferAd family hands its href to
   Bolt.dlFast BEFORE its own click handler runs. That is the only point that
   can beat the page's 100 ms complete beat. Bridge and engine dedupe by URL.
   Armed in both shield states, from armCosmeticDocStart and the late sweep.
3. Orphan guard: a hook-fired prewarm still ST_PAUSED after 90 s is dropped
   (`dl fast-click reap id=`).
4. The re-request gate no longer demands the flow page be the on-screen tab;
   it finds the tab that owns the transfer, and every early return now logs
   `dl fail gate=skip reason=`.
5. DownloadEngine.Item.oneShot: set on adoption; a 403/404 then fails at once
   instead of burning the retry ladder.

NEXT FIELD CHECK: `sj fastdl host=send-anywhere.com`, `dl fast-click id=`,
`dl prewarm id=` on the SAME id, then `dl result ... done status=200` with
real bytes. If it still 404s, read the gap between `dl fast-click` and the
page's complete beat, and check whether the 404 body is the page shell.

# HANDBACK.md — v1.4.37-beta80 (continue-anywhere notes)

State for the next session or another AI: read this section first.

## Round beta80 (2026-12-25) — the file-host ladder

FIELD INPUT (owner, beta79 log): the adblock still breaks the upfilesgo.com
downloads and the captcha, and the click on "click here to continue" does
nothing; Send Anywhere receive now shows the download prompt but the file
still fails. Evidence read from the beta79 log:
- upfilesgo.com: `cosmetic docstart ... sj=25472`, then
  `tunnel refuse host=sads.adsboosters.xyz base=adsboosters.xyz p2f`,
  `tunnel refuse host=orbsdiacle.com base=orbsdiacle.com p2f`,
  `tunnel refuse host=scripts.cleverwebserver.com`, `kk.vaudona.com`.
  No popup line, no captcha, dead Continue.
- send-anywhere.com: `dl offer ... mime=application/
  vnd.android.package-archive`, `dl prewarm`, `dl prewarm-adopt`, then no
  `dl result` in the slice (the log ended at `sess mark=pause`).

ROOT CAUSE (online, not guessed): AdGuard's live report on upfilesgo.com
(issue 250211, 2026-12-19) says the wall is `/_v/s.js` ->
`window.vhit.detectAdblock` -> `data-ladder-state="walled"`, and that the
generic `set-constant window.vhit.detectAdblock` rule no longer holds because
the page replaces the object. AdGuard's BaseFilter also carries site-scoped
`@@` exceptions for orbsdiacle.com and adsboosters.xyz on upfilesgo.com —
those two scripts are the ladder's own ad step, and refusing them makes the
Continue control inert.

FIXES THIS ROUND:
1. FilterEngine: `@@||orbsdiacle.com^$domain=upfilesgo.com` and
   `@@||adsboosters.xyz^$domain=upfilesgo.com` in UBLOCK_SCRIPTLET_COVER.
   No type option — the tunnel asks with Type.OTHER.
2. CosmeticDocStart: `upfilesFamily()` + `upfilesWallJs()` — native vhit
   accessor, detectAdblock -> Promise.resolve(false), bounded re-patch
   (20 s), and the `failed_hosts`/`blocked` JSON report cleared. Armed from
   armCosmeticDocStart and the late sweep when lists are ON for the base.
3. DownloadEngine: null destination is now a failure (was DONE + empty uri),
   and the one-shot law (localBody) stops a spent prewarm link from being
   re-fetched, which used to hide a save error behind "HTTP 403".

NEXT FIELD CHECK: `sj upfiles wall host=upfilesgo.com`, `sj spoof leg=vhit`,
then the site's own captcha and a working Continue. For Send Anywhere, the
missing line is `dl result ... status= ... ct= ... err=` — without it the
corpse class is still unknown.

# HANDBACK.md — v1.4.37-beta78 (continue-anywhere notes)

State for the next session or another AI: read this section first.

## Round beta78 (2026-12-25; code comments dated beta75) — wall truth + receive truth

FIELD INPUT (owner, beta74 log): "the waiting bypass on captcha download
sites bypasses the captcha and the timer, then says the captcha was wrong
and is stuck"; "Send Anywhere sends but fails to receive (HTTP 404)"; plus
"make the adblock native, not junky scripting" and the extension list.

ROOT CAUSES FOUND AND FIXED:
1. The UpFiles family rule `abort-current-inline-script(document.
   addEventListener, history.pushState)` threw inside the page's own inline
   script, so the captcha widget and submit handler never registered. Rule
   removed. A site fix must never abort the page's own wiring.
2. `prevent-fetch(mode:no-cors)` faked every no-cors call, including the
   site's own verify fetch. Now: same-origin and body-carrying requests are
   never faked; only host-named patterns can answer those.
3. Countdowns: new `fast-forward` scriptlet time-warps long timers (1 s+ →
   40 ms for 120 s). Armed on UpFiles, ZincDrive, Rapidgator, Katfile.
4. Send Anywhere receive: `it.httpStatus` was assigned only on the success
   path, so a 404 arrived as status=0 and `onDownloadFailedItem` returned
   early — no `dl re-request` line at all in the beta74 log. Status is now
   recorded before the throw; ct is captured; the gate reads the error text
   and falls back to the active tab's base for a missing referer.
5. Added native SponsorBlock (util/SponsorBlock.kt), armed from
   armCosmeticDocStart, idempotent per (WebView, video id), incognito off.

NOT YET VERIFIED ON A DEVICE: the captcha wall, the re-request click and the
SponsorBlock skip. The next field log should show `sponsor sb segs=N`,
`dl result status=404` followed by `dl re-request leg=page` +
`dl re-request verdict=click:...`, and no "captcha wrong" wall.

NEXT CANDIDATES: cosmetic payload diet (google injects 259 KB CSS at every
document start), a SponsorBlock on/off switch in the page menu, ClearURLs
already covers utm/fbclid/gclid (UrlClean.kt), userscripts + SingleFile
already ship (UserscriptEngine, PageSave).

# HANDBACK.md — v1.4.37-beta71 (the brain's review channel)

THE LOAD-INDICATOR ROBUSTNESS ROUND (the brain's beta71 brief, MAINTAINER
417c092; the owner's beta70 field log: Bolt 59 s vs Via 30 s, the
"refused to load any sites in dark mode, stuck at a loading spot"
report, the bmd.gov.bd anchor commit=-1 usable=-1 finish=40940 with NO
load-bar line ever — the strand class itself, and the bmd jank nav
fpsAvg=40 fpsMin=29 ftJank=1). THE LOOP LAW governed the whole round:
plan -> produce from the live tree + MAINTAINER + the field log + the
prompt -> review -> re-review -> 3 consecutive clean reviews before any
push/publish; the round's catches ride §6.

## (1) VERSION / IDs

- versionCode 218 / "1.4.37-beta71", read back from inside the
  anonymously-downloaded published APK (aapt2 badging).
- APK 2,675,940 B (the 3,000,000 B law), md5
  0fb69433b46587bc30cfde6cfc125458 — matched across the built APK,
  the staged download/ copy, and BOTH repos' published assets (the
  pipeline's own download-back verify + the anonymous live download).
- SOURCE release id 495779459, RELEASES release id 495779607 —
  prerelease=true on BOTH (the pipeline's own PATCH leg), the asset
  name Bolt-v1.4.37-beta71.apk (24 chars — the 256-char law).
- /latest stays v1.4.36 on BOTH (API-verified); main UNMOVED (the
  owner's 3db4439 at the tip).
- THE TAG v1.4.37-beta71 at de88658854 = THE WIP P2 HEAD EXACTLY
  (the beta70 doc-rider law CLOSED: the brain's beta71 law choice —
  "tag the P2 head exactly" — honored; the tagged tree IS the P2 tree,
  no doc rider), pushed BEFORE the release creation (the pipeline's
  tag phase; ls-remote verified).
- cert bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (keytool-verified FIRST — the LEGACY store password opened the store
  the SEVENTEENTH straight round; the rotated offline file value stays
  STALE; the CERT fingerprint is the invariant).
- The chain: 17f2cb92 (CHANGELOG FIRST) + 1cbbba41 (the CHANGELOG
  repair — §6.2, the loop's own catch) + 9100c2ffd8 (P1 the code,
  the compile leg GREEN before the push: BUILD SUCCESSFUL, APK
  2,675,940 B, cert-verified) + de88658854 (P2 the infra) + this
  handback commit.
- The FULL 163-rung ladder ALL GREEN (rung #163 = test_v1492; the
  transcript scripts/v1437b30/ladder_163.txt — the sliced three-chunk
  run, 163 ok lines, 0 failures) + the Robolectric suite 97/0/3
  (scripts/v1437b30/robolectric.txt — WITH the test-results XML counts
  line: the beta70 VERIFY's counts-gap ask closed) + release.sh exit 0
  in ONE invocation (all seven stages stamped: gates smoke build tag
  stage pubsrc pubrel).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

T1 — THE STRAND HOLE CONFIRMED (the brief's anchored finding, live
before any edit): uxCommitAt stamped ONLY in onPageCommitVisible
(pre-edit L15463) and uxPollBar gated `if (t.uxCommitAt <= 0L) return;`
(L13535) armed only at commit/dark/finish — a SPA/redirect nav where
onPageCommitVisible never fires left the indicator stranded with the
deadline backstop UNREACHABLE (the owner's bmd anchor: commit=-1,
usable=-1, NO load-bar line ever; the 25 s stall watchdog reloads wedged
loads but never completes the indicator). THE SETTLE-TAIL confirmed:
the bar's base = max(commit, uxDarkAt) + the darkInvertNow 2.5 s late
re-probe advancing uxDarkAt to commit+2500 — a dark site's indicator
completed at commit+2900 instead of commit+400 (a DIAGNOSTIC settle
correction waited out). THE SOFTWARE DRAW confirmed: logDarkTcpix
auto-called at L5650 inside the +2500 ms late re-probe — a full
main-thread software draw of the WebView (~4.4 MB ARGB at 720x1544)
per dark late-re-probe with true-color clones. The fix law per the
brief, applied verbatim (the exact-anchor edits ride
scripts/beta71_edits.py, the anti-recycle evidence).

T2 — the E2-trap catch honored: darkEngineE2 stays default OFF
(Prefs/Tab/door code untouched — the diff touches BrowserActivity's
bar/tcpix regions + the version files ONLY; the E2 gates ride the
frozen set green).

## (3) THE VERBATIM FINAL CODE (anchor-sliced from the live file)

### T1 — the start-anchored poll (uxPollBar, BrowserActivity)

```java
    /** v1.4.37-beta70 (T1) — THE INSTANT-LOAD BAR POLL: the loading
     *  indicator completes at the USABLE point — max(commit,
     *  last-dark) + ~400 ms stability — the same clock the ux-nav
     *  usable= field names, NEVER at onPageFinished: between usable
     *  and finish the background resources keep loading while the page
     *  is already usable (the z.ai class: usable ~1-3 s, finish 6.2 s;
     *  accounts.google 7.5 s — the tail the indicator no longer waits
     *  for). Every dark mutation re-arms from its own instant (the
     *  settle tail); the hard deadline (finish+2.5 s / start+12 s,
     *  whichever first — the uxPollReady deadline family) guarantees
     *  the poll terminates and the bar never strands (bar=timeout
     *  names the fallback class in the diag). Self-reposting on the ui
     *  handler, one pending poll per document at most (the uxBarAt
     *  guard).
     *  v1.4.37-beta71 (T1) — THE ROBUST BAR: the poll anchors at START
     *  (the SPA/redirect strand class — the owner's bmd read commit=-1,
     *  no bar line ever; the deadline is ALWAYS reachable, commit or
     *  not); the FIRST-USABLE CLAMP caps the dark settle at commit+1200
     *  (the 2.5 s late re-probe no longer delays the bar); the deadline
     *  completes bar=timeout (committed, slow) or bar=watchdog (the
     *  commit-less backstop class). */
    private void uxPollBar(final Tab t, final WebView w) {
        try {
            if (t == null || w == null) return;
            if (t.uxBarAt != 0L) return;           // completed for this doc
            if (t.uxStartAt <= 0L) return;         // beta71: anchor at START, not commit
            final long now = android.os.SystemClock.uptimeMillis();
            // beta71 T1 FIRST-USABLE LAW: usable anchors at the FIRST commit; a late
            // dark correction (the 2.5 s re-probe / confirm touch) never pushes it past
            // commit + 1200 ms (the first-settle window). With NO commit-visible (the
            // SPA/redirect strand class) base anchors at START so the hard deadline is
            // ALWAYS reachable - the bar never strands.
            final long commit = t.uxCommitAt;
            final long base = commit > 0L
                    ? Math.max(commit, Math.min(t.uxDarkAt, commit + 1200L))
                    : t.uxStartAt;
            final long deadline = Math.max(
                    (t.uxFinishAt > 0L ? t.uxFinishAt : t.uxStartAt) + 2500L,
                    t.uxStartAt + 12000L);
            if (commit > 0L && now >= base + 400L) {
                completeLoadBar(t, w, "usable");
            } else if (now >= deadline) {
                completeLoadBar(t, w, commit > 0L ? "timeout" : "watchdog");
            } else {
                final long target = commit > 0L ? Math.min(base + 400L, deadline) : deadline;
                ui.postDelayed(() -> uxPollBar(t, w), Math.max(20L, target - now));
            }
        } catch (Throwable ignored) {}
    }
```

### T1 — the completion + the proving line's kinds (completeLoadBar)

```java
    /** v1.4.37-beta70 (T1) — the completion: retire the bar (and the Volt
     *  sparkline) when THIS tab still owns the shared strip, and emit
     *  the proving line — bar=usable|timeout|watchdog usable=<the indicator's
     *  instant from the nav's own reference> finish=<ms|-1> (finish=-1
     *  names the honest state at completion: the background-resource
     *  tail still loading — the dhakatribune class: bar done ~1.7 s
     *  while finish rides 15.5 s of unblocked ads; the next field log
     *  reads the win directly on this line).
     *  v1.4.37-beta71 — bar=watchdog names the COMMIT-LESS backstop class:
     *  the start-anchored deadline completing a nav that never fired
     *  onPageCommitVisible (the bmd strand hole closed — every nav emits
     *  its bar line now, one way or another). */
    private void completeLoadBar(final Tab t, final WebView w, String kind) {
        try {
            if (t == null || w == null) return;
            synchronized (t.netTallyMon) {
                if (t.uxBarAt != 0L) return;
                t.uxBarAt = android.os.SystemClock.uptimeMillis();
            }
            Tab at = activeTab();
            if (at != null && at == t && at.web == w) {
                vProgress.setVisibility(View.GONE);
                setCapsuleProgress(100);
            }
            long ref = 0L, fin = 0L;
            synchronized (t.netTallyMon) {
                ref = t.uxTapAt > 0L ? t.uxTapAt : t.uxStartAt;
                fin = t.uxFinishAt;
            }
            long barMs = Math.max(0L, t.uxBarAt - ref);
            Diag.log(BrowserActivity.this, "load bar host="
                    + com.bolt.browser.util.Fx.baseDomain(
                            com.bolt.browser.util.Fx.hostOf(
                                    t.url == null ? "" : t.url))
                    + " bar=" + kind
                    + " usable=" + barMs
                    + " finish=" + (fin > 0L ? Math.max(0L, fin - ref) : -1));
        } catch (Throwable ignored) {}
    }
```

### T1 — the clamped deferral (deferLoadBar; the guards STAY)

```java
    /** v1.4.37-beta70 (T1) — THE BAR DEFERRAL decision for the
     *  progress-100 / finish paths: defer the visual hide ONLY while
     *  the ACTIVE tab's own load has a committed baseline and its
     *  usable point (max(commit, min(dark, commit+1200)) + ~400 ms —
     *  the beta71 first-usable clamp) is still in the future.
     *  Everything else — a background tab's callbacks, a page
     *  that never committed, an already-completed bar — hides
     *  immediately (the old law, byte-identical). */
    private boolean deferLoadBar(Tab t, WebView w) {
        try {
            if (t == null || w == null) return false;
            if (t.uxBarAt != 0L) return false;         // already completed
            if (t.uxCommitAt <= 0L) return false;     // nothing usable to wait for
            if (t != activeTab()) return false;        // only the active tab's own bar
            final long now = android.os.SystemClock.uptimeMillis();
            // beta71 T1: the first-usable clamp — a late dark correction never
            // pushes the deferral's usable past commit+1200 (the same law as
            // uxPollBar's base; commit>0 is guaranteed by the guard above).
            final long base = Math.max(t.uxCommitAt, Math.min(t.uxDarkAt, t.uxCommitAt + 1200L));
            return now < base + 400L;                  // usable still in the future
        } catch (Throwable ignored) {
            return false;
        }
    }
```

### T1 — THE START-ARM (onPageStarted's per-nav reset, after the
synchronized block, before the supersede emit)

```java
                    // beta71 T1: the watchdog arms at START — the deadline
                    // is reachable even if onPageCommitVisible never fires
                    // (the poll's base anchors at uxStartAt until the commit).
                    uxPollBar(rst, view);
```

### T1 — THE IMMEDIATE-HIDE COMPLETION MARK at the finish door

```java
            if (deferLoadBar(tabOf(view), view)) {
                uxPollBar(tabOf(view), view);
            } else {
                vProgress.setVisibility(View.GONE);
                // v1.4.37-beta71 (T1d) — the immediate-hide completion mark
                // (the finish door's twin of the progress-100 mark): when the
                // hiding tab is the active tab's own load the mark stops the
                // start-armed watchdog at the visual hide (no diag completes
                // after it); a background tab's hide stays byte-identical.
                Tab pt = tabOf(view);
                if (pt != null && pt == activeTab() && pt.web == view) {
                    synchronized (pt.netTallyMon) {
                        if (pt.uxBarAt == 0L)
                            pt.uxBarAt = android.os.SystemClock.uptimeMillis();
                    }
                }
            }
```

### T1 — THE IMMEDIATE-HIDE COMPLETION MARK at the progress-100 door

```java
                Tab pt = tabOf(view);
                if (deferLoadBar(pt, view)) {
                    uxPollBar(pt, view);
                    // the frozen full-width strip (the subtle cue)
                    int w100 = flRoot.getWidth();
                    int want100 = Math.max(Fx.dp(BrowserActivity.this, 6), w100);
                    if (vProgress.getLayoutParams().width != want100) {
                        vProgress.getLayoutParams().width = want100;
                        vProgress.requestLayout();
                    }
                } else {
                    vProgress.setVisibility(View.GONE);
                    // v1.4.37-beta71 (T1d) — the immediate-hide completion
                    // mark: the old path hid the bar visually; under the
                    // start-armed watchdog a pending poll would otherwise
                    // run on to its deadline and complete its diag AFTER
                    // the visual hide. When the hiding tab is the active
                    // tab's own load the mark stops the poll here; a
                    // background tab's hide stays byte-identical (no mark).
                    if (pt != null && pt == activeTab() && pt.web == view) {
                        synchronized (pt.netTallyMon) {
                            if (pt.uxBarAt == 0L)
                                pt.uxBarAt = android.os.SystemClock.uptimeMillis();
                        }
                    }
                }
```

### T2 — the tcpix hot-path retirement (the call site; the method
STAYS whole for manual diag)

```java
                    // v1.4.37-beta55 — THE COMPOSITED-PIXEL PROOF (the
                    // lossless-render round's own diag): draw the WebView
                    // into a bitmap and read the colour under each in-view
                    // TRUE-COLOR clone against its declared hex. The counter
                    // path measured #C04338 for #D93025 (the clamp loss); the
                    // clone must read the declared hex. tcpix=none when no
                    // clone is in the viewport (honest).
                    // v1.4.37-beta71 (T2) — the tcpix composited-pixel proof
                    // RETIRES from the production hot path: it software-drew
                    // the WHOLE WebView into a ~4.4 MB ARGB bitmap on the
                    // main thread per dark late-re-probe (the 3 GB device
                    // jank+churn). The verdict never depended on it (a
                    // beta55 fix proof); logDarkTcpix stays for manual diag
                    // — the auto-call is gone.
```

### T2 — the method head (manual diag; zero call sites remain)

```java
    /** v1.4.37-beta55 — the composited-pixel reader behind the tcpix line:
     *  the sample geometry (darkTcSampleJs: innerWidth + the original's
     *  viewport rect + the declared hex) -> a software draw of the WebView
     *  at view size -> a 5x5 grid of pixels per rect, each compared to the
     *  declared hex (exact or within 2/255 per channel = ok). Logs
     *  'dark tcpix <host> n=<clones> ok=<okPoints>/<points> decl=<hex>
     *  got=<the closest sample hex>' — the fix proof when got==decl, the
     *  loss proof (a dull #C04338-class reading) if a clone ever renders
     *  through the filter again. */
```

### THE MEASUREMENT LAYER (byte-identical — the ux-nav usable= stays
UNCLAMPED; the divergence with the bar's clamped usable= is intentional
and honest)

```java
            // v1.4.37-beta69 (T3) — THE FIRST-USABLE POINT: usable =
            // max(commit, dark) + the 400 ms stability window — the
            // visually-usable instant beside the all-resources ready= (a
            // page is USABLE at ~1.3 s while finish rides the unblocked
            // ad tail); -1 when the baseline is unset or the page never
            // committed.
```

## (4) THE RED->GREEN PROBE OUTPUT

scripts/instant_load_probe_beta71.py — RED exit-1-by-design on the
pristine beta70 worktree (the pre-P1 local tree, byte-identical to
417c092e's code): 11 failures — the start-anchor absent, the clamp
absent, the watchdog ternary absent, the start-arm absent, the marks
absent, the tcpix auto-call PRESENT, the version pins 217/beta70. The
transcript rides scripts/v1437b30/red_instant_load_probe.txt; the
tail:

```
  - logDarkTcpix rides ZERO call sites (the definition alone — the method stays whole for manual diag, nothing on any hot path)
  - versionCode 218 / versionName 1.4.37-beta71
```

GREEN on this tree (ALL GREEN; the three sims over the owner's own
field numbers: the bmd strand completes at start+12000 bar=watchdog —
beta70 NEVER completed; the settle tail at commit+1600 vs beta70's
commit+2900; the clean-dark shape byte-identical on both laws).

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

- THE BAR (the headline): EVERY nav emits its bar line now — the
  strand class reads `load bar host=bmd.gov.bd bar=watchdog usable=~12000
  finish=-1` (the commit-less backstop's own name; beta70 emitted
  NOTHING on that class); dark force-apply sites read usable= at
  commit+1600 worst case (vs beta70's commit+2900 — 1.3 s back); a
  normal committed page reads bar=usable exactly as beta70.
- THE JANK LEVER: the bmd-class nav (fpsAvg=40 fpsMin=29 ftJank=1)
  should read smooth — the tcpix main-thread software draw no longer
  rides the dark late-re-probe (the prime suspect retired; the
  deciding read: the nav's fps + ftJank on the same site).
- THE ADBLOCK QUESTION (still open, the field ask): the ad-heavy
  sites' `net consult host=dhakatribune/cricinfo blocked= allowed=`
  + `adprobe blocked=N/2 preset=` (blocked>0 on the ad-heavy sites =
  the live-blocking proof; blocked~0 there = the list-state corpse to
  chase in beta72).
- THE E2 DEVICE LEG (optional, still open): Appearance -> the
  device-test row ON -> `dark e2 toggle on=1` + per-host `dark e2
  host= engine=algdark`; images intact, no double-dark, no flash,
  fps>=55; flip OFF after — E1 returns byte-identical.
- THE FROZEN SET unchanged: cricinfo force-hold + flags, TBS,
  dhakatribune thumbs, github native, chess.com native, google
  tcb/tcpix, fps>=55, the Fast truth, the tunnel fastpath, the
  settle/light-settle lines.

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES (on the record)

1. **The brain's "No gate pins the auto-call (verified across
   scripts/)" is REFUTED by the ladder itself**: rung #146
   (test_v1475, the beta55 TRUE-COLOR ARM gate) pins
   `logDarkTcpix(w, host);` verbatim at its L141. The retirement
   stands (the round's law — the jank lever); beta71_repoints.py
   re-pointed the pin DATED to the retirement law (the auto-call
   ABSENT; the method + the pixel-read body + the diag line STAY
   whole as the manual diag). Evidence: the ladder's single failure
   at [146/163] before the re-point; the transcript
   scripts/v1437b30/ladder_163.txt. The lesson: "verified across
   scripts/" claims get re-verified by the LADDER RUN, not prose.
2. **THE CHANGELOG-FIRST TRUNCATION (the hands' own corpse, caught
   by the loop's sync review)**: the CHANGELOG-FIRST push (17f2cb92)
   was constructed from an inline content string that carried only
   the header + the new beta71 entry — 8,485 lines of history
   missing. Caught at the local sync (the merge stat read -8,485);
   repaired pre-P1 at 1cbbba41 (the full history restored verbatim +
   the entry inserted: a pure +111-line insertion, diff-verified
   before the push). The truncation was never built, tagged or
   published. THE LESSON (now the standing recipe): multi-hundred-KB
   files push via scripts/gitdata_push.py from DISK (blob -> tree ->
   commit -> ref, force=false) — never hand-constructed inline
   content; that script carried every later push this round (the
   1.2 MB BrowserActivity included).
3. **The probe's own RED-run catches** (the instrument shaped before
   the code): the strand sim's first draft returned 43440 (it modeled
   the deadline with the FINAL finish instead of the ARM-TIME unknown
   — the watchdog posts at start+12000 with finish still unset); the
   Bitmap.createBitmap count pin was refuted by the live file (4
   other sites; the tcpix bitmap is line-split — no contiguous
   match) and replaced with the logDarkTcpix call-site count pin
   (== 1, the definition alone). Both caught by the RED transcript
   before any edit landed.
4. **The javadoc anchor's spacing style** (the `*  ` double-space
   law): the edit script's first javadoc anchor no-matched; the
   skip-if-already-applied logic made the re-run safe; the anchor
   re-cut against the live file's own wrap.
5. **The About displaced-comment slide**: beta69's comment needed
   its [1] -> [2] slot bump beside beta70's [0] -> [1] (the
   convention the diff review caught — beta70's round did the same
   for beta69).
6. **The robolectric-deps recycle corpse** (the standing class): the
   android-all-instrumented jar re-seeded from the aliyun mirror at
   the EXACT 150,646,262 B (+pom); the suite 97/0/3 on the re-run.
7. **The sweep's exclusion list**: test_v1491 + instant_load_probe_
   beta70 REMOVED from the carried-over list (predecessors now — the
   beta70 lesson applied PROACTIVELY; no unpinned gate, the ladder
   proves it) + this round's own files excluded (test_v1492,
   instant_load_probe_beta71, repin_gates_1492).
8. **THE COUNTS LINE closed** (the beta70 VERIFY's named gap): the
   robolectric.txt transcript carries the parsed test-results XML
   counts (97 tests / 0 failures / 3 skipped) — the suite size is
   audit-able from the repo alone now.
9. **THE MAINTAINER SIZE LAW clarification** (for the brain's
   diagnostics queue): the live SIZE POLICY (2026-12-15, MAINTAINER's
   own head) SUPERSEDES the 60 KB cap — "MAINTAINER.md MAY exceed
   60 KB: KEEP the full history" (the file is 515 KB by design); the
   system-prompt-era 60 KB law is stale. No compression performed;
   the diagnostics-round queue item retires.
10. **THE STANDALONE-GATE HANG**: one post-ladder standalone gate run
    (test_v1437f, already green in the ladder) hung >120 s outside
    the pipeline (its jar-fetch leg, the known class) — no state was
    lost; the edit landed on the retry. Recorded so a future session
    reads it as the known class, not a new corpse.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta72 (the brain's call, the field read decides): the adblock
  list-state chase if the ad-heavy tallies read blocked~0 (the
  adprobe + net-consult lines are the deciders); the verdict-gated
  native-dark design AFTER the owner's E2 device read; the deeper E1
  lean-down (the late re-probe event-driven; the verdict round-trip
  cache); the element picker (queued since beta52).
- The diagnostics round (the brain's queue: version-stamp, the
  sweep-docstring chain, the chain-debt doubles, the dual-python
  deps — the MAINTAINER compression + the Robolectric counts line
  are now CLOSED/retired).
- The switch-snap budget + bar-inset cover law stay deferred.
