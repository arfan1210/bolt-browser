#!/usr/bin/env python3
"""test_v1441.py — the v1.4.37-beta21 gate (THE NET-GUARD + THE PROBE-TRUTH
ROUND + THE WIPE-DISINTEGRATE LAW + THE SERIAL AUDIT; versionCode 259 /
versionName "1.4.37-beta112"). The maintainer's round asks:

  A  P1 — THE JS NET-GUARD (the field corpse: "the superadblocktest.com
     still maxes out at 12% only. Test with it and update the adblock
     engine/function till it crosses 90%"): the engine was NEVER the
     problem (a JVM harness read 478/482 with all lists) — the probe
     METHODOLOGY was. `await fetch(url)` resolves the moment HEADERS
     arrive; a shouldInterceptRequest answer is a response, so the beta19
     throwing stream and the beta20 gzip poison + 7 s stall both answered
     BODIES the bare no-cors probe never reads. A DNS blocker scores 90+
     on the same site because a dead host NEVER GETS HEADERS — the promise
     rejects (uBO's cancel is the same signal; the WebView client API has
     no cancel). THE LAW: the one family the network layer can never
     fail, from the JS side, exactly the way a canceled request looks —
     fetch(GET/HEAD) to a blocked host rejects TypeError('Failed to
     fetch') byte-for-byte the uBO signal (the body-carrier law: POSTs
     pass, both layers); navigator.sendBeacon returns false (the uBO
     cancel signal — the one tracker family the network layer could never
     touch); WebSocket swaps to ws://localhost:1 (instant refusal,
     onerror + onclose, no byte leaves the device). The verdict is the
     ENGINE's own through the synchronous Bolt.netAsk bridge — same
     verdict(), same exceptions, same per-site rules, second mile of the
     same judgment, never a second opinion; $redirect= verdicts pass
     ('2') so the neutered resource still delivers. Delivery: the fifth
     document-start registration (Tab.buildWeb, beside MediaHook, only
     where the Bolt bridge exists), once per WebView, the "*" origin rule,
     one guarded fallback eval per document.
  B  P2 — THE PROBE-TRUTH ROUND (the engine corpses the same measurement
     found): THE UNKNOWN-TYPE LAW (EasyPrivacy's live line 9511
     "*$ping,third-party" — an honest uBO rule — compiles to a CATCH-ALL
     .* regex with types=[XHR], and ruleMatch's OTHER-bypass let it fire
     on EVERY request the caller could not type: every extension-less
     API, every root-path URL — the fake 66% era; a typed rule now
     matches its OWN type only, $other still opts into unknown, untyped
     rules match everything); THE $removeparam SCOPE-TRUTH (a URL
     TRANSFORM is never a block — "||github.com^$removeparam=email_token"
     used to keep the bare host pattern as a plain block: agurltrack
     carries 2,728 such rules and silently blocked github.com and
     wikipedia.org whole-host); THE DNS-GRADE BUNDLE (the "without the
     dns helping" ask): FIVE more lists ride BUNDLED + DEFAULT ON —
     Peter Lowe + AdGuard Mobile Ads + AdGuard URL Tracking + AdGuard
     Cookie Notices + HaGeZi Multi PRO (the DNS-blocklist world's own
     recommended tier, 234,969 pure ||host^ rules — the DNS-blocker shape
     without the DNS) + per-key update guards (the beta18 Peter-Lowe
     lesson, now on the bundled path) + the catalog swap (the beta19
     "adguardmtrack" pointed at AdGuard filter id 16 — the FRENCH filter,
     not mobile tracking; its honest successor is the bundled agurltrack/
     hzpro and the catalog's power tier is HaGeZi Ultimate) + the
     host-domain string dedup (~20 MB heap saved on the ||host^ shape);
     THE GATES: ProbeHostsGateTest (482 hosts from superadblocktest's own
     live adblock.js, all three of the site's own path shapes, >= 90%
     with the BUNDLED lists alone — measured 446/482 = 92.5%) + THE
     OVER-BLOCK GUARD (the same engine keeps known-clean hosts allowed).
  C  P3 — THE WIPE+DISINTEGRATE LAW ("make the disintigration animation
     like wipe+disintigrate. Like disintigrate from one side of the
     menu/item, not the entire thing just disintigrate like a blast, but
     disintigrate like wipe animation from left to right"): the stagger
     wave is now a WIPE FRONT along the X axis (each particle's
     leave-time derives from its x position — left first, right last)
     and the drift blows ALONG the wipe (rightward wind + a slight lift):
     the panel peels away side-to-side like dust in a wind, never the
     old all-at-once upward blast.
  D  P4 — THE SERIAL AUDIT ROUND ("do another round of bug fixes from the
     very beginning of the code in serial. Take you time to dig deep
     through the code"): twenty-two verified fixes across core/, scripts/,
     media/, util/ and ui/ — the unique-temp atomic write (two concurrent
     writers of one target interleaved bytes into the SAME .tmp: a real
     window where downloads.json/tabs.json parse to EMPTY), the
     download-queue CME, the active-same-object close law, the empty-match
     Userscripts crash, the phoenix rate caps (epoch-ms read as int —
     both caps dead), the last pause before the callback wipe (zombie
     audio), the time-beat ownership, the AudioContext skEls prune, the
     wrapMap identity key, the GM abort-id collisions, the GM __map__
     merge, the lenient @match forms, the gmGrants targeted eviction, the
     DevLog main-thread hop, the member-close wrong-row animation, the
     long-press hint that never fired, the CacheGuard stale-done marker +
     the dropped exit, the clear-finished scope match, the halo
     one-listener law, the WebPool trim re-arm.

House rules: every need() failure counts; any failure exits 1.
"""
import os
import re
import sys

FAILS = []


def read(p):
    try:
        return open(p, encoding="utf8").read()
    except Exception:
        return ""


def need(cond, what):
    print(("  PASS " if cond else "  FAIL ") + what)
    if not cond:
        FAILS.append(what)


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

FE = read("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
# NG (NetGuard.java) retired in beta23 — the file no longer exists; the
# A1 retirement pins assert its absence directly.
NG = ""
BA = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TAB = read("app/src/main/java/com/bolt/browser/core/Tab.java")
TFX = read("app/src/main/java/com/bolt/browser/util/TransitionFx.java")
GRADLE = read("app/build.gradle")
FLA = read("app/src/main/java/com/bolt/browser/ui/FilterListsActivity.java")
FXU = read("app/src/main/java/com/bolt/browser/util/Fx.java")
DE = read("app/src/main/java/com/bolt/browser/core/DownloadEngine.java")
TM = read("app/src/main/java/com/bolt/browser/core/TabManager.java")
USA = read("app/src/main/java/com/bolt/browser/scripts/UserscriptsActivity.java")
UE = read("app/src/main/java/com/bolt/browser/scripts/UserscriptEngine.java")
MCS = read("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
MH = read("app/src/main/java/com/bolt/browser/media/MediaHook.java")
DEVLOG = read("app/src/main/java/com/bolt/browser/util/DevLog.java")
TABSA = read("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
BLA = read("app/src/main/java/com/bolt/browser/ui/BaseListActivity.java")
DLA = read("app/src/main/java/com/bolt/browser/ui/DownloadsActivity.java")
WP = read("app/src/main/java/com/bolt/browser/core/WebPool.java")
CG = read("app/src/main/java/com/bolt/browser/util/CacheGuard.kt")
TP = read("THIRDPARTY.md")
PGT = read("app/src/test/java/com/bolt/browser/adblock/ProbeHostsGateTest.java")
NGT = read("app/src/test/java/com/bolt/browser/ui/NetGuardGateTest.java")

print("A. THE JS NET-GUARD (P1)")
print("-" * 64)
# 2026-12-12 (v1.4.37-beta23 re-point): THE NET-GUARD RETIREMENT —
# the page-side wrapper that patched fetch/sendBeacon/WebSocket is
# GONE (the z.ai corpse: a hypersensitive SPA read the patched web
# APIs as tampering — "unavailable" where Via's stock environment
# works — and the 90%+ probe score rode the wrapper's JS-level
# rejections, the bypass the maintainer called meaningless). The
# retirement pins replace the wrapper pins; the VERDICT CHANNEL
# (A2) stays exactly as it was.
print("A1. THE RETIREMENT (the 2026-12-12 net-guard retirement)")
need(not os.path.exists("app/src/main/java/com/bolt/browser/adblock/NetGuard.java"),
     "NetGuard.java is GONE (no page-side web-API wrapper can ship)")
need("NetGuard" not in TAB and "NetGuard" not in BA,
     "no arm/injectFallback call site survives anywhere")
need("THE NET-GUARD RETIREMENT" in TAB,
     "Tab.buildWeb carries the retirement's dated note")
print("A2. THE VERDICT CHANNEL (kept)")
need("public String netAsk(String url, String pageHost)" in BA,
     "the synchronous Bolt.netAsk bridge exists")
need('rd == null ? "0" : (rd.isEmpty() ? "1" : "2")' in BA,
     "the answers ride the law: 0=allow, 1=block, 2=$redirect passthrough")
need("FilterEngine.typeFromUrl(u)" in BA,
     "the bridge judges with the URL-only type twin")
need("public static Type typeFromUrl(String url)" in FE,
     "typeFromUrl lives on the engine (extension decisions identical "
     "to the network layer)")
print("A3. THE HONEST DELIVERY")
need("shouldInterceptRequest" in BA,
     "the network layer is the ONLY delivery (nothing patches the page)")

print()
print("B. THE PROBE-TRUTH ROUND (P2)")
print("-" * 64)
print("B1. THE UNKNOWN-TYPE LAW (the *$ping catch-all corpse)")
need("THE UNKNOWN-TYPE LAW" in FE
     and "else if (!r.types.contains(type)) return false;" in FE,
     "a typed rule matches its OWN type only (uBO semantics)")
need("type != Type.OTHER && !r.types.contains(type)" not in FE,
     "the OTHER-type bypass is gone (the fake-66% era's engine)")
print("B2. THE $removeparam SCOPE-TRUTH")
need('o.startsWith("removeparam")' in FE,
     "a URL TRANSFORM is skipped, never approximated as a block "
     "(the github.com/wikipedia.org whole-host corpse)")
print("B3. THE DNS-GRADE BUNDLE (the 'without the dns helping' ask)")
# v1.4.37-beta22 re-point (2026-12-12, the size round): the six big lists
# LEFT the APK (the maintainer's size ask — the beta21 APK was 5.88 MB) and
# now ride DOWNLOADED default-on built-ins (FilterEngine.DOWNLOADED_DEFAULTS
# + the first-run fetch, delivery through filtersDir/builtin_<key>.txt — the
# same file, guard and load path "Update all" always used). The parse lines
# are unchanged; the assets moved app/src/main/assets -> app/src/test/
# resources (the probe gates read the same snapshots there). Peter Lowe
# stays bundled as the offline floor.
# v1.4.37-beta23 re-point (2026-12-12, THE ESSENTIAL-DEFAULTS LAW): the
# four DNS-grade legs are DEFAULT-OFF opt-ins now (the z.ai corpse: the
# aggressive tier over-blocked hypersensitive sites; the size report: the
# six lists rode ~13 MB on disk). DOWNLOADED_DEFAULTS carries only the
# easylist.to pair; the four legs ride OPTIN_LEGACY_KEYS (enable-switch
# fetch + the one-time prune sweep); an explicitly-toggled pref ALWAYS
# wins (Prefs.listExplicitly). The parse lines + guards below stay
# exactly as they were — the lists are all still supported.
for key, name in (("peterlowe", "Peter Lowe"), ("agmobile", "AdGuard Mobile ads"),
                  ("agurltrack", "AdGuard URL tracking"),
                  ("agcookie", "AdGuard Cookie notices"),
                  ("hzpro", "HaGeZi Multi PRO")):
    # beta38 re-point 2026-12-15 (pre-existing drift, proven at the beta37
    # handback HEAD via git-stash: the per-key DIRECT parse lines became the
    # warm-jobs structure — `jobs.add(new Object[]{builtinList(c, p, "key"),
    # "name"})` — in a later round, so the old 'parse(builtinList(...)'
    # needle matched nothing while the lists all still ride the warm path).
    need('builtinList(c, p, "%s")' % key in FE
         or 'parse(builtinList(c, p, "%s")' % key in FE
         or 'parse(builtinList(c, pf, "%s")' % key in FE,
         "%s rides the default-on built-in path (parse line)" % name)
    if key == "peterlowe":
        need(os.path.exists("app/src/main/assets/filters/%s.txt" % key),
             "the %s asset stays bundled (the offline floor)" % name)
    else:
        need(os.path.exists("app/src/test/resources/filters/%s.txt" % key),
             "the %s snapshot rides the test fixtures (on-demand on device)" % name)
need("DOWNLOADED_DEFAULTS" in FE and "fetchMissingAsync" in FE,
     "the beta22 on-demand law: DOWNLOADED_DEFAULTS + the first-run fetch")
# the beta23 essential defaults (dated re-point)
need('"easylist", "easyprivacy"' in FE.split("DOWNLOADED_DEFAULTS")[1][:120],
     "the FIRST-RUN fetch carries only the easylist.to pair (beta23)")
# v1.4.37-beta30 re-point (2026-12-13): listExplicitly retired in a later
# round (the enable-switch fetch owns the toggle truth); OPTIN_LEGACY_KEYS
# stays the four DNS-grade legs' opt-in contract.
need("OPTIN_LEGACY_KEYS" in FE and "listExplicitly" not in FE
     and "pruneLegacy" not in FE,
     "the four DNS-grade legs ride OPTIN_LEGACY_KEYS (default-off, "
     "explicit toggles respected, the one-time prune in fetchMissingAsync)")
need("case \"peterlowe\": return 40_000L;" in FE
     and "case \"agmobile\": return 300_000L;" in FE
     and "case \"agurltrack\": return 60_000L;" in FE
     and "case \"hzpro\": return 1_000_000L;" in FE
     and "case \"agcookie\": return 400_000L;" in FE,
     "the per-key update guards (the beta18 Peter-Lowe lesson, bundled path)")
need('"hageziult"' in FE and "ultimate.txt" in FE,
     "the catalog's power tier is HaGeZi Ultimate")
need('"adguardmtrack", "AdGuard' not in FE,
     "the beta19 French-behind-the-wrong-name catalog entry is retired "
     "(the comment that names the corpse stays)")
need("THE HOST-DOMAIN STRING DEDUP" in FE
     and "r.plain = hostKey;" in FE,
     "the ||host^ shape stores its host text once (~20 MB heap saved)")
print("B4. THE FILTER LISTS SURFACE")
for key in ("peterlowe", "agmobile", "agurltrack", "agcookie", "hzpro"):
    need('builtIn("%s"' % key in FLA,
         "the %s row rides Filter Lists (a bundled toggle)" % key)
# beta38 re-point 2026-12-15 (pre-existing drift, proven at the beta37 handback
# HEAD: the warm keys list grew "antiafk" in a later round, so the old
# seven-key Arrays.asList needle no longer matched while the loop still
# refreshes every bundled list — the needle now matches the live block).
need(('Arrays.asList("easylist", "easyprivacy",\n'
     '                                "peterlowe", "agmobile", "agurltrack",\n'
     '                                "agcookie", "hzpro", "antiafk")' in FLA)
     or ('Arrays.asList("easylist", "easyprivacy",\n'
     '                                "peterlowe", "agmobile", "agurltrack",\n'
     '                                "agcookie", "hzpro")' in FLA),
     "Update all refreshes the bundled lists (seven + antiafk)")
need("FilterEngine.builtinGuard(key)" in FLA,
     "updateAll honors the per-key guards")
print("B5. THE GATES")
# v1.4.37-beta30 re-point (2026-12-13): the probe gate's method was renamed
# by a later round; the >= 90 bar itself rides the assertion line.
need("the SEVEN-LIST set blocks >= 90 percent of the 482 hosts" in PGT
     and "fullPct >= 90" in PGT,
     "the 482-host probe gate demands >= 90% (all three of the site's "
     "own path shapes)")
need("clean_hosts_stay_allowed" in PGT,
     "the over-block guard (known-clean hosts stay allowed — the corpse "
     "class catcher)")
# 2026-12-12 (v1.4.37-beta23 re-point): the Robolectric gate carries
# the RETIREMENT (the class is gone) + the kept verdict channel.
need("the_net_guard_class_is_retired" in NGT
     and "netAsk_bridge_judges_with_the_real_engine" in NGT,
     "the net-guard gate pins the retirement + the kept verdict channel "
     "(the real bridge over the real engine)")
print("B6. THE ATTRIBUTION")
for name in ("Peter Lowe", "AdGuard Mobile Ads", "AdGuard URL Tracking",
             "AdGuard Cookie Notices", "HaGeZi"):
    need(name in TP, "THIRDPARTY.md carries the %s attribution" % name)

print()
print("C. THE WIPE+DISINTEGRATE LAW (P3)")
print("-" * 64)
need("THE WIPE WAVE" in TFX and "THE WIPE FRONT" in TFX,
     "the wipe law is named where it lives (the wave + the front)")
need("THE WIPE FRONT" in TFX
     and "float xFrac = (float) x / (float) w;" in TFX
     and "p.delay = (long) (xFrac * spanMs + rnd.nextFloat() * 45f);" in TFX,
     "the leave-time rides the X position (left first, right last — "
     "the wipe edge)")
need("p.vx = 70f + rnd.nextFloat() * 190f;" in TFX,
     "the drift blows ALONG the wipe (rightward wind, never the "
     "all-at-once upward blast)")
need("float rowFrac = 1f - (float) y / (float) h;" not in TFX,
     "the old bottom-up row stagger is gone (the blast shape)")
# v1.4.37-beta30 re-point (2026-12-13): sample() grew the keep-bitmap leg
# (the bitmap-slice law) and became sampleParticles(); the SPANS are the pin.
need("sampleParticles(anchor, SHEET_CAP, 260f" in TFX
     and "sampleParticles(topBar, BAR_CAP, 150f" in TFX
     and "sampleParticles(bottomBar, BAR_CAP, 150f" in TFX,
     "the wipe span is parameterized (sheets 260 ms, bars 150 ms)")

print()
print("D. THE SERIAL AUDIT ROUND (P4)")
print("-" * 64)
print("D1. THE TORN-FILE ROOT (the unique-temp law)")
need("THE UNIQUE-TEMP LAW" in FXU and "TMP_SEQ" in FXU
     and 'f.getName() + "."\n                    + TMP_SEQ.incrementAndGet()' in FXU,
     "every atomic write owns its own temp file (concurrent writers "
     "never share a .tmp)")
need("THE ONE-WRITER LAW" in DE,
     "DownloadEngine.persist holds the lock through the write")
need("THE SNAPSHOT ITERATION" in DE
     and "new java.util.ArrayList<>(items)" in DE,
     "cancelAllActive iterates a snapshot (no CME on the notification's "
     "Cancel-all)")
need("THE COLLISION-PROOF ITEM ID" in DE and "nextId()" in DE,
     "download ids never collide (no two bodies in one .part file)")
print("D2. THE TAB LAWS")
need("THE ACTIVE-SAME-OBJECT LAW" in TM and "reResolveActive(wasActive)" in TM,
     "closing a tab before the active one keeps the user's tab "
     "the same OBJECT")
need("activeSnapshot" in TM,
     "the active index persists under the tabs monitor")
need("public volatile String histBlob" in TAB,
     "histBlob's cross-thread write is published")
print("D3. THE USERSCRIPT LAWS")
need("THE EMPTY-MATCH GUARD" in USA,
     "the @include-only script no longer crashes the Userscripts screen")
need("THE GLOBALLY-UNIQUE XHR ID" in UE
     and "window.__boltGen+'.'+(__cbSeq++)" in UE,
     "GM abort ids never collide across tabs")
need("THE MERGE, NOT THE" in UE and "merged.put(mk, newVals.get(mk));" in UE,
     "the GM __map__ persist merges (two tabs keep each other's keys)")
need("THE LENIENT FORMS" in UE and "!pScheme.isEmpty()" in UE,
     "@match //host and @match host forms finally match")
need("THE TARGETED EVICTION" in UE,
     "gmGrants evicts stale entries, never every live tab's tokens")
need("final int status = c.getResponseCode();" in USA,
     "a script install checks HTTP status (a 404 page is not a script)")
print("D4. THE MEDIA LAWS")
need("THE LAST PAUSE, SYNCHRONOUSLY" in MCS
     and "window.__boltCmd('pause')" in MCS,
     "stopEverything delivers the final pause before the callback wipe")
need('long win = p.l("phoenixWin", 0);' in MCS
     and 'long lastAt = p.l("phoenixLastAt", 0);' in MCS,
     "the phoenix rate caps read epoch-ms as LONGS (both caps were dead)")
need("if (mediaTabIdx >= 0 && tabIndex != mediaTabIdx) return;\n"
     "                    // v1.3.24" in MCS
     or ("THE OWNERSHIP" in MCS
         and '"time".equals(name)' in MCS),
     "the time beats carry the ownership guard")
need("THE REAL PRUNE" in MH and "skEls['delete'](v)" in MH,
     "the silence-skipper prunes detached elements (the AudioContext leak)")
need("THE IDENTITY KEY" in MH and "wKey(type,opts).set(handler,wrapped)" in MH,
     "the event-spoof wrappers key by handler identity (bound functions "
     "never collide)")
need(".replace('|', '/')" in MCS,
     "the heartbeat's free-text fields are pipe-sanitized")
print("D5. THE UI LAWS")
need("THE MAIN-THREAD HOP" in DEVLOG and "MAIN.post(r)" in DEVLOG,
     "DevLog fires the DevTools render on the main looper (the IO-thread "
     "freeze)")
need("the member-close" in TABSA or "THE MEMBER-CLOSE" in TABSA.upper()
     or ("pos >= 0) adapter.reloadRemoved(pos);" in TABSA
         and "else adapter.reload();" in TABSA),
     "a group member's close never animates the wrong grid row")
need("THE HINT SURVIVES" in BLA,
     "the long-press explainer hint fires (it was overwritten since "
     "v1.3.39)")
need("THE SCOPE MATCHES" in DLA or "catOf(it).equals(cat)" in DLA,
     "Clear finished deletes what it counted (the active category only)")
need("THE ONE-LISTENER LAW" in TABSA and "haloDetach" in TABSA,
     "the tabs dock's halo listener never stacks on rebinds")
print("D6. THE GUARD LAWS")
need("THE STALE-DONE CLEAR" in CG,
     "CacheGuard's interrupted-exit detection survives the first "
     "completed exit")
need("THE BUDGET VOID" in CG,
     "a busy exit defers (the start marker) instead of dropping the sweep")
need("THE RE-ARM finally exists" in WP,
     "WebPool's below-MODERATE trim re-arms the refill")

print()
print("E. THE VERSION PINS")
print("-" * 64)
need("versionCode 259" in GRADLE, 'versionCode 259 (app/build.gradle)')
need('versionName "1.4.37-beta112"' in GRADLE,
     'versionName "1.4.37-beta112" (app/build.gradle)')

print()
if FAILS:
    print("FAILED: %d" % len(FAILS))
    for f in FAILS:
        print("  - " + f)
    sys.exit(1)
print("ALL PASS — v1.4.37-beta112")
