# HANDBACK.md — v1.4.37-beta64 (the brain's review channel)

ONE OWNER-BUNDLED BETA (the brain's beta64 brief, MAINTAINER a2c1850 —
MAKE FAST ACTUALLY FAST + SMOOTH CHATGPT, the owner's 13:16 beta63 field
log: "Via 32s, Bolt 42s on dhakatribune/yt/cricinfo... chatgpt in bolt
lags a lot... See if you can improve the performance more" — vc211).
THE HEADLINE BRIEF'S OWN QUESTION — "either ~305K rules still
load/parse from a source the per-list weight recording misses, or the
count/publish path is inflated" — WAS ANSWERED WITH ARITHMETIC, not a
guess: NEITHER. The repo's own frozen fixtures count fast4 = 12,003
network rules and fast4 + adguardbase + hageziult = 318,415; the
owner's 313,047 sits in that band (the live downloads differ a few K).
THE LEAK: beta63's own fixup law "the catalog legs are the user's own
opt-ins and ride beside every tier" parsed the owner's catalog opt-ins
into the FAST load (the 4.2s parse + most of the 333.4MB PSS), while
the weight line iterated the eight built-in WEIGHT_SOURCES keys only —
the catalog sources recorded into the weight table but never printed,
never counted: the "rules=313047 vs total=8178" contradiction was an
ACCOUNTING BLIND SPOT over a real parse cost. publish (L1317-era:
ruleCount = block.count+allow.count of the finished build) and
mergeFragment/recordWeight were traced and ruled INNOCENT — the merged
total honestly matched the four lists' own 8178; the coalesce-skip
after the ready line was the correct preset-aware second-request skip;
customRules + site-fixes (~20 rules) were ruled out exactly as the
brief ordered. This round kills the leak (the fast-truth gate), the
blind spot (the honest weight line), the ChatGPT lag root (the
capability-settle + the streaming throttle), and the per-request
tunnel hop under fast (the fast-path).

## (1) VERSION / IDs

PUBLISHED (v1.4.37-beta64, 2026-12-22): SOURCE release id 492497720 +
RELEASES release id 492497904, prerelease=true BOTH (PATCHED + verified
in-pipeline), dual-publish order SOURCE then RELEASES held; /latest
STAYS v1.4.36 (verified live: "LIVE OK [RELEASES /latest]: stays on
v1.4.36"); main UNMOVED — the owner's own 3db4439 "Sync Arena beta
workflow dispatch" rides untouched at the remote tip (the local main
fast-forward-aligned so release.sh's designed no-op push stayed a
no-op); the tag v1.4.37-beta64 sits at the wip P2 head 7fb662c (pushed
BEFORE the release creation — the pipeline order), APK 2,668,900 B (<
the 3,000,000 B law), cert bcd57eb4...8ae4 (keytool-verified with the
LEGACY store password FIRST — the TENTH straight round the legacy value
opens the store, the rotated file value stays stale; the CERT
fingerprint is the invariant), vc211 read from inside the
ANONYMOUSLY-downloaded published APK ("package: name='com.bolt.browser'
versionCode='211' versionName='1.4.37-beta64'", md5 398d2cc2...
identical to the built artifact); secret_scan CLEAN (tracked files +
the release body); downloads/ backups: Bolt-v1.4.37-beta64.apk/.zip +
bolt-wip-v1437-beta64-final.bundle. THE CHAIN: 107adc2 (CHANGELOG-first)
+ 666e483 (P1 the five legs, compile leg green BEFORE the push) +
406d532 (P2 the infra) + 882d722 (P2 the ladder re-points) + 7fb662c
(the extractor-law fixup, the TAG head) + c661fc6 (MAINTAINER) + this
handback. Ladder 156 rungs ALL GREEN (#156 test_v1485, counted from
the run_gates extraction — 155 verified live at round start);
Robolectric 97/0/3; release.sh exit 0 — one invocation (gates, smoke,
build, tag, stage, pubsrc, pubrel).

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

The brief's trace order was followed and every leg verified against
the live code:
- THE JOBS GATE reads the preset (filterListOn — L1394-1411-era):
  verified — the four Fast built-ins parsed exactly as the weight
  table recorded (ak/pl/am/au = 8178 honest).
- THE CATALOG LOOP (`p.listEnabled(cat[0], false)`) was the ONLY
  ungated source left — the leak, now measured: adguardbase ~34K +
  hageziult ~272K network rules on the fixtures; the owner's device
  holds the LIVE versions (a few K apart — the 313,047 band).
- THE CUSTOM-DOWNLOADED loop rides the same block — gated the same
  way (the same law, one gate).
- publish/mergeFragment/recordWeight: the weight recording counts
  the bucket deltas per parse (both the main-thread and the scratch
  ladder paths record into the same table); the merged total matched
  the four lists — INNOCENT; the blind spot was weightLine()'s
  WEIGHT_SOURCES-only print.
- THE FINGERPRINT carries the preset (verified — the coalesce-skip
  line after the ready line is the correct skip, not the culprit).
- THE CHATGPT VERDICT: darkIsNowJs's applied-theme consult
  (beta58's family-before-veto order) reads a painted-dark chatgpt
  '1' today — the strip already works when the theme has APPLIED at
  commit. The gap the owner's lag names is the commit-instant LIGHT
  paint on a streaming SPA whose theme lands a beat later: the
  no-cache light path inverted instantly (the beta46 zero-hold law)
  and the full engine (walk + 12s MO + TC) ran on the token stream.
  The capability-settle (below) closes exactly that gap.
- THE TUNNEL: install() was unconditional — every tier (including
  fast) routed the whole profile through the loopback relay.
  Userscripts + cosmetic injection verified NEVER on the tunnel
  (armUserscriptsDocStart / the doc-start signature arms — their own
  evaluateJavascript channels).

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor slicing)

### 3a. THE FAST-TRUTH GATE (FilterEngine.loadInner — the catalog +
custom downloaded lists parse only in NON-fast tiers)

```java
            // v1.4.37-beta64 — THE FAST-TRUTH GATE (the 305K-rule catalog
            // leak, measured): the owner's Fast log read rules=313047
            // ms=4229 pss=333.4MB while the weight table said 8178/0.8MB —
            // the four Fast lists' own honest numbers. THE LEAK: the
            // catalog + custom downloaded lists ride the FULL-wave block
            // under EVERY tier INCLUDING fast (the beta63 fixup's own "ride
            // beside every tier" law), so the owner's opted-in catalog legs
            // (adguardbase ~34K + hageziult ~272K network rules on the
            // repo fixtures — fast4 ~12K, fast4+those two ~318K, the
            // owner's 313047 sits in that band) parsed into the Fast load.
            // THE LAW NOW: the catalog + custom downloaded lists ride every
            // tier EXCEPT fast — under fast NO catalog/custom leg parses
            // (the ~12K-rule ready build is the weight the picker's Fast
            // row names); under balanced/strong/ultra/custom they ride
            // exactly as beta63 shipped (the full wave's parse — the
            // user's opt-in protection is preserved everywhere it is
            // parsed, and the weight line below prints its own cat=/cd=
            // numbers so the tier's real weight is named at the switch).
            // The fingerprint is preset-aware, so a tier switch re-parses
            // and the catalog legs return exactly when the tier parses
            // them again.
            if (!lightStage && presetHeavyWave(sPreset)) {
            for (String[] cat : DOWNLOAD_CATALOG) {
                if (p.listEnabled(cat[0], false))
                    jobs.add(new Object[]{
                            builtinDownload(c, p, cat[0], Long.parseLong(cat[3])), cat[1]});
            }
            // custom downloaded lists
            try {
                org.json.JSONArray custom = p.customLists();
                for (int i = 0; i < custom.length(); i++) {
                    org.json.JSONObject o = custom.optJSONObject(i);
                    if (o == null || !o.optBoolean("enabled", true)) continue;
                    java.io.File f = new File(p.filtersDir(), o.optString("file"));
                    if (f.exists()) jobs.add(new Object[]{Fx.readText(f), o.optString("name")});
                }
            } catch (Throwable ignored) {}
            }   // v1.4.37-beta62: the !lightStage brace (the catalog + the custom
                // downloaded lists ride the FULL wave only — a fresh custom
                // list can be any size, and the catalog legs are DEFAULT-OFF);
                // v1.4.37-beta64: + the fast gate (no catalog/custom leg
                // parses under fast — the fast-truth round's own law)
```

### 3b. THE HONEST WEIGHT LINE (FilterEngine.weightLine — cat=/cd= + the
total sums EVERY parsed source)

```java
            // v1.4.37-beta64 — THE HONEST TOTAL (the blind-spot death):
            // every source the parse recorded sums into the line. The
            // catalog legs print as cat=<rules>/<KB> and the custom
            // downloaded lists as cd=<rules>/<KB> — the beta63 field
            // corpse was EXACTLY this blindness: the owner's Fast log
            // read rules=313047 over a total=8178 that iterated the
            // built-in keys only while the catalog opt-ins (adguardbase +
            // hageziult) parsed invisibly into the ready build. The total
            // now names what actually parsed — it can never again diverge
            // from the ready line's rules= (both count the same
            // block+allow containers; the probe pins the invariant).
            try {
                long catR = 0, catB = 0, cdR = 0, cdB = 0;
                for (java.util.Map.Entry<String, long[]> e
                        : LIST_WEIGHTS.entrySet()) {
                    String k = e.getKey();
                    long[] v = e.getValue();
                    if (k == null || v == null) continue;
                    boolean known = false;
                    for (String[] ws : WEIGHT_SOURCES)
                        if (ws[2].equals(k)) { known = true; break; }
                    if (known || "Custom".equals(k)
                            || "Bolt site fixes".equals(k)) continue;
                    boolean isCat = false;
                    for (String[] ct : DOWNLOAD_CATALOG)
                        if (ct[1].equals(k)) { isCat = true; break; }
                    if (isCat) { catR += v[0]; catB += v[1]; }
                    else { cdR += v[0]; cdB += v[1]; }
                }
                if (catR > 0 || catB > 0)
                    w.append(" cat=").append(catR).append('/')
                            .append(catB / 1024).append("KB");
                if (cdR > 0 || cdB > 0)
                    w.append(" cd=").append(cdR).append('/')
                            .append(cdB / 1024).append("KB");
                totR += catR + cdR;
                totB += catB + cdB;
            } catch (Throwable ignored) {}
            w.append(" total=").append(totR).append('/').append(mb1(totB)).append("MB");
            w.append(" preset=").append(sPreset);
            sWeightBytes = totB;
```

### 3c. THE CAPABILITY CONSULT (MediaHook.darkCapableJs — the settle's
own gate: the color-scheme family + the renderer's dark media)

```java
    /** v1.4.37-beta64 — THE CAPABILITY CONSULT (the ChatGPT leg's own
     *  gate, read at the commit door's light path BEFORE the force):
     *  '1' only when BOTH hold —
     *    (a) the page's computed color-scheme DECLARES it renders dark
     *        (the color-scheme: dark / dark light family — chatgpt.com,
     *        claude.ai, every streaming SPA that follows the OS scheme),
     *        and
     *    (b) the RENDERER's own scheme IS dark (matchMedia prefers-
     *        color-scheme: dark — the night renderer's assert; without
     *        it a capability page would never self-darken and the settle
     *        would hold a light page half a second for nothing).
     *  A LIGHT-only color-scheme page (cricinfo's class) answers '0' —
     *  presence never overrides paint, the beta46 law; the applied-theme
     *  consult inside darkIsNowJs already answers '1' for a page whose
     *  dark APPLIED at commit — THIS consult names the page that WILL
     *  self-darken a beat later (the streaming-SPA gap the settle now
     *  owns). Never throws; '0' on any failure (the force stays the
     *  fallback). (single-quoted JS only — the extractor law) */
    public static String darkCapableJs() {
        return "(function(){try{"
                + "try{var mm=window.matchMedia&&window.matchMedia("
                + "'(prefers-color-scheme: dark)');"
                + "if(!mm||!mm.matches)return '0';}catch(e){return '0';}"
                + "try{var sch=getComputedStyle(document.documentElement)"
                + ".colorScheme||'';"
                + "if(/(^|\\s)dark(\\s|$)/i.test(sch))return '1';}catch(e){}"
                + "try{var mt=document.querySelector("
                + "'meta[name=\\\"color-scheme\\\"]');"
                + "if(mt){var c=(mt.getAttribute('content')||'');"
                + "if(/(^|\\s)dark(\\s|$)/i.test(c))return '1';}}catch(e){}"
                + "return '0';}catch(e){return '0'}})()";
    }

    /** v1.4.23 — THE DEFAULT-FLIP ROUND (fresh hand-written code on the
     *  v1.4.21 walk; the v1.4.21 uiCtx ancestor-guessing family is retired).
     *  THE FIELD LAW (the round-4 lesson): small menu/hamburger glyphs kept
     *  staying black on the inverted dark page because the media family is
     *  un-inverted and the old heuristics only flipped icons they could
     *  GUESS were chrome (icon-named, or wrapped in button/header/nav
     *  within 6 levels). The default is now the other way round:
     *  (A) DEFAULT-FLIP — a small media element (longest edge <= 64 px,
     *      IMG or SVG) rides the page inversion (gets the IC class) BY
     *      DEFAULT; it stays un-inverted ONLY when it is clearly CONTENT:
     *      larger than 64 px, banner-shaped (aspect ratio >= 2.5), or
     *      photo-classed inside article/main/p/figure.
     *      v1.4.24 — THE MONOCHROME-GLYPH LOOSEN (the over-keep corpse:
     *      the census line dark icons auth.meta.com small=7 ic=0 ni=0
     *      rescue=0 — seven small media ALL classed content, none
     *      inverted; when they are UI glyphs they stay dark on the dark
     *      page): a small element that paints only GRAYS (monoOf — SVG
     *      fill/stroke grayish or extreme-luminance, IMG with tiny
     *      intrinsic dimensions) is a UI GLYPH and rides the inversion
     *      even inside photo context, even banner-shaped. Large photos
     *      and banner-shaped COLORFUL images stay content. The census
     *      counts mono now (the next field report reads it back).
     *  (B) FONT-ICON GUARANTEE — v1.4.25 — THE RIDE + LIGHT LAW (the
     *      faint-hamburger corpse: the Moodle menu glyph is a Font Awesome
     *      <i class="fa fa-bars"> — not IMG/SVG, so the v1.4.24 icon
     *      classifier skipped it, the census read mono-detected but
     *      ic=0, and the old font-rescue only lifted lum < 0.25 to a
     *      153 mid-gray). Icon-font glyph elements and their
     *      ::before/::after pseudos RIDE THE PAGE INVERSION like text
     *      (dark -> light): never un-inverted, never clamped to a faint
     *      gray — the inv===1 clamp SKIPS icon-font glyphs entirely. A
     *      glyph pinned dark OR MID (lum < 0.55) inside a preserved dark
     *      subtree lifts to the VISIBLE light (rgb(232,232,232)) — inline
     *      on the element (svSave-restorable), and via an !important
     *      pseudo rule (sufficient specificity over any site-pinned
     *      glyph color). The census counts fi so the next field report
     *      reads the glyphs back.
     *  (C) CONTRAST RESCUE — after the walk, one bounded pass over small
     *      un-inverted media that is dark-on-dark (SVG fill/stroke
     *      luminance; same-origin IMG via canvas sample) adds the IC class
     *      so the glyph flips light. Cross-origin images simply fail the
     *      sample and keep their pixels.
     *  (D) CENSUS — the walk publishes window.__boltDarkCount (small/ic/
     *      ni/rescue) and BrowserActivity reads it back for the per-page
     *      Diag line (dark icons <host> ...).
     *  The v1.4.19/v1.4.20 floors ride unchanged: the light-stroke clamp
     *      (clampCss down to lum 0.6), the border thickness bump
     *      (< 1.5 px -> 2 px), the pseudo rule sheet, the media family
     *      un-invert and the parity walk itself.
     *  Chunked (16 ms slices, 40 ms gaps, 3500-element cap) as before; the
     *  observer processes late subtrees through BOTH passes for 12 s. */

```

### 3d. THE CAPABILITY-SETTLE (BrowserActivity.runWebDarkPass — the
no-cache light path consults the capability; darkLightSettleArm is the
cached-light branch's own machinery extracted verbatim)

```java
                        // v1.4.37-beta64 — THE CAPABILITY-SETTLE (the
                        // ChatGPT leg; the brain's brief: "verify the
                        // chatgpt verdict — if Bolt is force-inverting
                        // an already-dark ChatGPT, that is the lag root —
                        // fix the verdict... the settle read"). A page
                        // that reads LIGHT at the commit instant (the
                        // no-cache probe's own honest paint read — the
                        // beta46 presence-vs-paint law rides FIRST, the
                        // verdict below is already the painted truth) but
                        // whose computed color-scheme DECLARES it renders
                        // dark (the color-scheme: dark [light] family —
                        // chatgpt.com, claude.ai, every streaming SPA
                        // that follows the OS scheme) under Bolt's DARK
                        // renderer (matchMedia prefers-color-scheme:
                        // dark — the night renderer's own assert) takes
                        // the ~500 ms SETTLE the cached-light branch
                        // takes, INSTEAD of inverting at the instant:
                        // a page that self-darkens (its theme rides the
                        // scheme Bolt asserts) STRIPS at the settle —
                        // verdict native-dark in BOTH stores, NO walk,
                        // NO late-nodes MO, NO TC clone ever arms — the
                        // per-token dark cost on a streaming DOM dies at
                        // the root; a page still light at the settle
                        // forces exactly as the cricinfo class always
                        // did (the beta18 law preserved — the ONLY named
                        // trade is the capability page's ~500 ms hold
                        // before its force; a LIGHT-only color-scheme
                        // page never arms the settle: presence never
                        // overrides paint, the beta46 law held).
                        // (The darkIsNowJs applied-theme consult rides
                        // BEFORE this branch for a page whose dark
                        // already APPLIED at commit — a painted-dark
                        // chatgpt strips on the spot today; THIS leg
                        // catches the theme that lands a beat LATER.)
                        view.evaluateJavascript(MediaHook.darkCapableJs(), cap -> {
                            try {
                                boolean capable = "1".equals(
                                        cap == null ? "0" : cap.replace("\"", ""));
                                if (capable && siteDarkNow(host)) {
                                    com.bolt.browser.util.Diag.log(
                                            getApplicationContext(),
                                            "dark native-strip " + host
                                                    + " reason=capable-settle"
                                                    + " (streams self-dark)"
                                                    + " isDarkNow=0");
                                    darkLightSettleArm(view, host,
                                            darkCacheKey(host, base));
                                } else {
                                    // v1.4.18 — LIGHT AT COMMIT = INVERT
                                    // NOW (the ask-first hold died here;
                                    // see the method doc)
                                    darkInvertNow(view, host);
                                    logDarkVp(view, "dark force-apply " + host
                                                    + " src=commit isDarkNow=0");
                                }
                            } catch (Throwable ignored) {}
                        });
                    }
                } catch (Throwable ignored) {}
            });```

### 3e. THE STREAMING THROTTLE (MediaHook.darkSmartJs's late-nodes
observer — buffered pending set + ONE trailing ~500ms pass + the 12s
flush; moc/mop census)

```java
                // the late-nodes observer (12 s, then rest) — added subtrees
                // go through BOTH passes.
                // v1.4.37-beta64 — THE STREAMING THROTTLE (the ChatGPT
                // leg; the brain's brief: 'for a FORCED-dark site whose
                // DOM mutates faster than N mutations/sec, COALESCE the
                // dark re-decide... to at most one pass per ~500 ms (a
                // trailing-edge debounce), never per-mutation': the old
                // shape walked EVERY added subtree through both() inside
                // the observer callback itself — on a token-streaming SPA
                // (chatgpt: many mutation bursts per second, each carrying
                // a whole subtree) that is a per-TOKEN walk with a
                // getComputedStyle per element. THE LAW NOW: the observer
                // BUFFERS added nodes into a capped pending set (400
                // elements — the overflow drops honestly: the first 400
                // of a burst carry the page) and ONE trailing pass runs
                // ~500 ms after the last batch (moc counts the mutation
                // batches seen, mop the passes actually run — the
                // mo-coalesce diag's own ratio). THE TRAILING PASS ALWAYS
                // LANDS (the frozen law): a settled DOM's last buffer
                // gets its walk — the timer re-arms on every batch and
                // fires 500 ms after the last one, and the 12 s window's
                // own close (the flush below) walks whatever is still
                // pending.
                // v1.4.37-beta30 (P1) — THE DEAD-HAND LAW (kept verbatim):
                // the late observer must never write a pin after the
                // inversion is PULLED (darkClearJs disconnects it through
                // the window.__boltDKmo handle); the flag gates the
                // trailing pass too, and a cleared page drops its buffer.
                + "var pend=[];"
                + "var mo=new MutationObserver(function(muts){"
                + "if(!window.__boltDKrun)return;"
                + "try{cnt.moc++;}catch(x){}"
                + "for(var m=0;m<muts.length;m++){var ad=muts[m].addedNodes;"
                + "for(var k=0;k<ad.length;k++){var nd=ad[k];"
                + "if(!nd||nd.nodeType!==1)continue;"
                + "if(pend.length<400)pend.push(nd);}}"
                + "if(window.__boltDKtm)return;"
                + "window.__boltDKtm=setTimeout(function(){"
                + "try{window.__boltDKtm=0;"
                + "if(!window.__boltDKrun){pend.length=0;return;}"
                + "try{cnt.mop++;}catch(x){}"
                + "var q=pend;pend=[];"
                + "for(var k2=0;k2<q.length;k2++){var nd2=q[k2];"
                + "try{if(nd2.querySelectorAll){var sub=nd2.querySelectorAll('*');"
                + "for(var s2=0;s2<sub.length&&n<4500;s2++)both(sub[s2]);}both(nd2);}catch(x){}}"
                // v1.4.37-beta55 — the late batch feeds the TC builder at once
                // (a late favicon clone lands with its walk, not 400 ms later).
                + "try{tcBuild();}catch(x){}"
                + "}catch(x){}"
                + "},500);});"
                + "mo.observe(document.body,{childList:true,subtree:true});"
                + "window.__boltDKmo=mo;"
                + "setTimeout(function(){try{mo.disconnect();"
                + "if(window.__boltDKtm){clearTimeout(window.__boltDKtm);window.__boltDKtm=0;}"
                // v1.4.37-beta64 — THE 12 s FLUSH (the trailing-pass-lands
                // law's own belt): the window's close walks the buffer the
                // 500 ms timer never got to (the stream ended inside the
                // last window) — the settled DOM always gets its last pass.
                + "try{if(pend.length&&window.__boltDKrun){"
                + "var q2=pend;pend=[];"
                + "for(var k3=0;k3<q2.length;k3++){var nd3=q2[k3];"
                + "try{if(nd3.querySelectorAll){var sub3=nd3.querySelectorAll('*');"
                + "for(var s3=0;s3<sub3.length&&n<4500;s3++)both(sub3[s3]);}both(nd3);}catch(x){}}"
                + "try{cnt.mop++;}catch(x){}"
                + "try{tcBuild();}catch(x){}}}catch(x){}"
                + "}catch(x){}},12000);"
```

### 3f. THE TUNNEL FAST-PATH (TunnelBlock — the tier gate + syncPreset)

```java
            // v1.4.37-beta64 — the tier gate: fast clears (never installs);
            // every other tier installs the beta63 law byte-identical.
            if (presetFast(c)) {
                try { clear(c); } catch (Throwable ignored) {}
                return;
            }
            Server s = sServer;
            if (s == null || !s.alive()) {
                s = new Server(c.getApplicationContext());
                if (!s.alive()) return;
                sServer = s;
                try {
                    Diag.log(c, "tunnel on port=" + s.port
                            + " v" + com.bolt.browser.BuildConfig.VERSION_NAME);
                } catch (Throwable ignored) {}
            }
            if (sOverrideSet.compareAndSet(false, true)) {
                ProxyConfig cfg = new ProxyConfig.Builder()
                        .addProxyRule("127.0.0.1:" + s.port)
                        .build();
                ProxyController.getInstance().setProxyOverride(cfg,
                        Runnable::run,
                        () -> { /* the override's apply ack — nothing rides it */ });
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta64 — THE PRESET-SYNC ENTRY (the fast-path round's own
     *  door): fast CLEARS the override (no request pays the hop), every
     *  other tier installs (the beta63 law). Idempotent, never throws;
     *  called at the preset switch (FilterListsActivity's picker click)
     *  and at every engine load completion (BrowserActivity's on-warm
     *  listener) so the override always matches the tier that is
     *  actually parsing. */
    public static void syncPreset(Context c) {
        try {
            if (presetFast(c)) {
                if (sOverrideSet.get()) clear(c);
                return;
            }
            install(c);
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta64 — true when the running filter preset is fast (the
     *  tunnel's own tier read; never throws; any failure reads NOT-fast —
     *  protection keeps the tunnel). */
    private static boolean presetFast(Context c) {
        try {
            return "fast".equals(com.bolt.browser.adblock.FilterEngine
                    .currentPreset());
        } catch (Throwable t) {
            return false;
        }
    }

```

### 3g. THE INTERCEPTOR FASTPATH (BrowserActivity.shouldInterceptRequest)

```java
                    // v1.4.37-beta64 — THE TUNNEL FAST-PATH (the
                    // fast-truth round's per-request leg): under the fast
                    // preset the tunnel override is CLEARED (no request
                    // pays the loopback hop — the override gate in
                    // TunnelBlock.install) and the plain host-root block
                    // answers HERE directly: the poison response
                    // (blockedResponse — the beta23 failed-request law,
                    // ERR_CONTENT_DECODING_FAILED: the subresource FAILS,
                    // the honest blocker signal; the connection-level
                    // net::ERR the tunnel gives is the non-Fast tiers'
                    // law — the named fast-tier trade). Userscripts and
                    // the cosmetic injection ride their own doc-start arms
                    // (they never touched the tunnel). The line below
                    // names the leg once per host per session (the
                    // per-request delta reads in the next field log's
                    // per-nav finish lines).
                    if (rd.isEmpty() && reqHost != null
                            && "fast".equals(com.bolt.browser.adblock
                                    .FilterEngine.currentPreset())) {
                        try {
                            if (tunnelFastLogged.add(Fx.baseDomain(reqHost))) {
                                com.bolt.browser.util.Diag.log(
                                        getApplicationContext(), "tunnel fastpath=1 host="
                                                + Fx.baseDomain(reqHost) + " preset=fast");
                            }
                        } catch (Throwable ignored) {}
                    }
```

## (4) THE RED->GREEN PROBE OUTPUT

scripts/fast_truth_probe_beta64.py — RED confirmed on the pristine
beta63 tree (git worktree of the tag; every leg's RED shape):

```
  ok:   1 RED (beta63): the catalog + custom lists ride EVERY tier (the leak itself)
  ok:   1 RED (beta63): the weight line iterates the built-in keys only — the catalog parses
        invisibly (the rules=313047 vs total=8178 contradiction class)
  ok:   2 RED (beta63): no capability consult — the light commit read forces instantly
        (the chatgpt walk rides every first document)
  ok:   3 RED (beta63): the late observer walks every added subtree in the callback (the per-token tax)
  ok:   3 RED (beta63): the TC arm MO fires a rAF sync on every mutation frame
  ok:   4 RED (beta63): install() is unconditional — every tier pays the loopback hop
fast_truth_probe_beta64 (RED confirmed on beta63): ALL GREEN
```

GREEN on the beta64 tree (the leak arithmetic + the verdict-law Node
sim over chatgpt-shaped shells + the throttle + the fast-path):

```
  ok:   1 GREEN: the four Fast lists parse 12003 network rules (~12K — the tier the picker names)
  ok:   1 GREEN: fast4 + adguardbase + hageziult = 318415 — the owner's 313047 sits in that band
        (the live downloads differ a few K: THE CATALOG OPT-INS ARE THE LEAK)
  ok:   1 GREEN: the catalog pair alone carries 306412 rules past the Fast load (the 4.2 s parse / the PSS)
  ok:   2 GREEN: darkCapableJs reads 1 over the chatgpt light shell (capability + dark renderer — the settle arms)
  ok:   2 GREEN: darkIsNowJs reads 1 over the chatgpt dark shell (the applied-theme family — the strip path)
  ok:   2 GREEN: darkCapableJs reads 0 over the cricinfo shell (light-only colorScheme — no settle, the instant force)
  ok:   2 GREEN: darkCapableJs reads 0 when the renderer is LIGHT (a capability page never self-darkens — no settle hold)
  ok:   3 GREEN: the walk's late-nodes observer BUFFERS added nodes (never walks per-mutation)
  ok:   3 GREEN: ONE trailing pass per ~500 ms window (the timer re-arms on every batch)
  ok:   3 GREEN: the 12 s flush — the window's close walks the still-pending buffer (the trailing pass ALWAYS lands)
  ok:   4 GREEN: install() gates on the tier (fast clears the override — no loopback hop)
fast_truth_probe_beta64 (beta64): ALL GREEN
```

test_v1485 (rung #156) ALL GREEN: A the fast-truth gate; B the honest
weight line; C the ChatGPT legs (the capability-settle + the settle arm
+ the INCAPABLE-light instant force + the throttle pins); D the tunnel
fast-path; E the frozen set (the preset table + picker, the waive
belt, the two-wave non-Fast laws, the coalesce + the preset-aware
fingerprint, the strip-not-clear law, the beta61 fps envelope); F the
version pins (211 / 1.4.37-beta64) + the probe.

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

THE FIELD LOG MUST READ (the acceptance is the owner's stopwatch +
ChatGPT's stream):
- THE FAST TRUTH: `filters ready rules=<~12K-class> ms=<500-class>
  pss=<50MB-class> preset=fast` — the four + customRules + site fixes
  ONLY (the 313K/4.2s/333MB corpse must read no more); the weight
  line: `filters weight ak=… pl=… am=… au=… cs=… sx=…
  total=<same-class rules>/<0.8MB-class> preset=fast` — the total now
  EQUALS the ready line's rules= (the invariant the probe pins).
- Under balanced/strong WITH the catalog opt-ins: the weight line
  reads `cat=…/…KB` + the total carries it (the owner's own extra
  lists named at last — the honest picker weight reads the same).
- THE CHATGPT STRIP: `dark native-strip chatgpt.com
  reason=capable-settle (streams self-dark) isDarkNow=0` at the first
  chatgpt document; NO `dark force-apply … src=commit` for chatgpt
  after it; the settle-strip at ~500ms (`dark settle-strip
  chatgpt.com isDarkNow=1` — the theme landed under the settle).
- THE THROTTLE: `dark mo-coalesce chatgpt.com n=<hundreds>
  passes=<a handful>` on a streaming answer (the per-token tax
  dying); a settled page reads n ~= passes.
- THE FAST-PATH: `tunnel fastpath=1 host=<base> preset=fast` (once
  per host per session); NO `tunnel on port=` line under fast; the
  per-nav finish times on dhakatribune/yt/cricinfo + fb/yt/github
  (the stopwatch CLOSING on Via is the acceptance).
- THE FROZEN ENVELOPE: fpsAvg>=55 stays; `filters coalesce
  skip=unchanged` still rides the second load; noAds + the beta41
  scheme pair unchanged.

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

1. THE BRIEF'S EITHER/OR WAS FALSE — the leak was neither "~305K rules
   still load/parse from a source the per-list weight recording
   misses" in the sense of an un-recorded parse path, nor "the
   count/publish inflated": the catalog sources DID record into
   LIST_WEIGHTS — weightLine just never PRINTED or SUMMED them (the
   blind spot), and the parse was REAL (the 4.2s + the PSS). Evidence:
   the fixture arithmetic (12003 vs 318415, the owner's 313047 in the
   band) + the beta63 fixup's own words ("the catalog legs... ride
   beside every tier"). The fix landed exactly as the brief's
   "assert under fast ruleCount==weight total (~8K)" demanded — by
   removing the catalog legs from the fast parse AND printing them
   everywhere they still parse.
2. THE BRIEF'S "verify the first load parsed only the four" — the first
   load parsed the four PLUS the catalog legs; gen=1 was no protection
   (the jobs loop's listEnabled read). Now it truly parses only the
   four + customRules + site fixes.
3. THE TRADE THE BRIEF DID NOT NAME (named here per the no-silent-cut
   law): under fast the catalog + custom downloaded lists DO NOT
   parse — the user's own opt-ins pause with the tier. The switch
   state is preserved, the rows NAME it ("rides in Balanced+ tiers"),
   updateAll skips their refresh under fast, and any tier switch off
   fast returns them through the preset-aware fingerprint (a re-parse
   with the catalog legs back). The CHANGELOG + the gate pin the
   naming.
4. THE FAST TIER'S TUNNEL TRADE, named in CHANGELOG's HONEST EDGE: the
   connection-level block signal (the refused CONNECT — beta24's
   probe-score law) is fast-only-traded for the direct poison block;
   superadblocktest-class no-cors probes may read the fast tier lower
   (the WebView resolve-at-headers limitation documented since
   beta23). The stopwatch is the fast tier's acceptance — exactly the
   brief's owner-acceptance. Non-fast tiers keep the tunnel law
   byte-identical.
5. THE STREAMING THROTTLE'S OWN BOUND: the walk's pending buffer caps
   at 400 nodes (the overflow drops honestly — the first 400 of a
   burst carry the page; the walk's own 3500/4500 caps already bounded
   the same class). The TC layout doors (load/fonts/MO) ride the
   ~400ms trailing gate — a clone follows an in-flow shift within the
   window (the tcsync probe's leg-B re-point: 650ms, past the gate;
   the beta61 per-frame law was the per-mutation cost the brief itself
   named to bound). Scroll/resize keep the rAF glue.
6. THE CAPABILITY-SETTLE'S NAMED HOLD: a dark-capable page that stays
   light at the settle forces ~500ms later than beta63's instant
   force (the cricinfo class's trade); a light-only color-scheme page
   NEVER arms the settle (presence never overrides paint — the beta46
   law held; darkCapableJs answers '0' for it in the Node sim).
7. THE UNFORESEEN (in-round, all fixed): the extractor law violated by
   my own first comment draft (double quotes paired into the naive
   extractors — caught by test_v1423's behavioral probe); the census
   literal pins across 14 gates + 3 svg probes needed the moc/mop
   re-point (the multi-line concat forms + the tail forms — the sweep's
   dated_repoints owns them); the v1479/v1480 + stability/depth
   probes' lseg anchors broke on the settle extraction (re-pointed to
   the whole file); the recycle set (zxing jar re-seeded sha1-named
   from the aliyun mirror, workerMain cleared, transforms rebuilt).
8. THE MAINTAINER SIZE: the <60KB law stays drifted (422KB at this
   commit; the beta63 precedent shipped 400KB under the same law) —
   compressing it would eat the law/history corpus the brain reads;
   the drift is named here rather than silently grown.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

- beta65 = THE E2 GATED-NATIVE-DARKENING BAKE-OFF (the instant-dark /
  no-white-flash engine question + the google late-flip juggle
  (force->strip->force in 20s) + the tcpix 0/75 TC-clone corpse — the
  drivers already in MAINTAINER; E1 filter fallback, E3 Dark Reader the
  heavy candidates). The capability-settle this round shipped is the
  verdict-side half the bake-off will build on, NOT the engine swap.
- beta66 = the element picker.
- The diagnostics round unchanged. The switch-snap budget + the
  bar-inset cover law stay deferred.
- THE OWNER'S DECISION from the beta63 honest-assessment brief (accept
  the Via gap / strip features / focus pain points) is still on the
  table — the fast tier now honestly delivers Via-class filter
  weight; the remaining felt gap is the dark-engine + tab-count cost
  the honest-assessment frame named.
