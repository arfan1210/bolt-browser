# Bolt shield -> desktop uBlock Origin: roadmap (2026-12-26, beta90)

Bolt re-implements part of the filter syntax in Java on Android WebView. It
cannot run the uBO extension, and WebView gives no response bodies, so 100%
parity is impossible. Items are ordered by value for effort.

## A. Cheap, high value (start here)
1. **Entity domains `name.*`** (e.g. `mega4up.*##+js(...)`) never match:
   `collectPairs` / cosmetic host maps only walk exact suffixes. 419 of the
   2362 `##+js` lines in uAssets `filters.txt` start with such a domain list.
   Fix: also look up `label.*` for each host suffix (mind `co.uk`).
2. **Scriptlet aliases**: add `ra` -> remove-attr, `rc` -> remove-class (28
   `ra` rules in that file are dropped). Add `adjust-setTimeout` /
   `adjust-setInterval` (AdGuard uses them).
3. **No-op names**: remove from `SCRIPTLET_KNOWN` or implement: xml-prune*,
   trusted-replace-*, trusted-create-*, proxy-apply-config, and others listed
   in HANDBACK.md. Then count and log every dropped rule by reason.
4. **40-scriptlet cap** per page: log when it truncates.
5. **Test corpus**: a desktop test that feeds real list lines to the parser
   and prints % accepted by rule kind, so progress is measurable.

## B. Timing (rules that load "too late")
6. `addDocumentStartJavaScript` only affects documents loaded AFTER it is
   registered, and Bolt registers per host at load time, so a first visit can
   run page scripts first. Fix: one permanent bootstrap registered at WebView
   creation (all origins) that asks a synchronous bridge for this host's
   rules, or pre-register known hosts at creation.
7. Cold start: the engine is not ready for the first page. Cache a compiled
   form of the parsed lists on disk.
8. Cross-origin iframes get no payload (origin rules cover the page only).

## C. Network filtering
9. Request type is guessed from extension + Accept. Use `Sec-Fetch-Dest`
   (check that WebView passes it to shouldInterceptRequest).
10. `$removeparam`, `$csp`, `$replace`, `$permissions` are skipped.
    `$removeparam` is doable on navigations; `$csp` needs a CSP <meta> at
    document start (partial).
11. POST bodies and service-worker requests: verify what
    `ServiceWorkerController` covers.
12. Redirect stubs: ship uBO's real resources (google-analytics, gpt,
    adsbygoogle, fuckadblock...) instead of empty files. GPL-3, matches Bolt.

## D. Cosmetic
13. Procedural operators `:upward`, `:remove`, `:style`, `:matches-css`,
    `:xpath`, `:matches-path` are skipped (only `:has-text`).
14. AdGuard `#$#` CSS injection is not handled.
15. `##^` HTML filtering: not possible without response bodies.

## E. Product
16. Site-sheet switches for `!stealth` and "skip waits".
17. A request logger screen with the matching rule shown (uBO's logger).
18. "Wait in background": let a download countdown run honestly while the
    user browses other tabs, then notify. Server-checked waits cannot be
    skipped by any client.
