# HANDBACK.md — v1.4.37-beta48 (the brain's review channel)

ONE COHERENT BUG (the brief's law): native-dark detection + fullscreen
video true-color — youtube/freebuff/anikoto force-inverted to light, and
fullscreen video inverted. No regression may touch beta41-47 (cricinfo
force-hold, github native hold, TDS light-under-dark-UI, the
dhakatribune thumbs, the flags preserve, seed-first).

## (1) VERSION / IDs

- versionName: **1.4.37-beta48** — versionCode: **195**
- Release tag `v1.4.37-beta48` at commit **34a547d** (the CHANGELOG
  commit; the round's chain d4bb51b (P1 — the three laws) → 34a547d (the
  CHANGELOG) → this handback commit rides above on wip/v1437)
- LIVE on BOTH: SOURCE id **487381698**, RELEASES id **487381807**,
  prerelease=true on BOTH (the beta law); APK **2,639,844 B** md5
  **34cdd0270c948af5c126b809ffb82590**; download-back verified +
  anonymous live download verified on BOTH; cert
  **bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee460829
  38ae4** (apksigner-verified BEFORE publish — the pinned key; the store
  opened with the LEGACY password again, keytool-verified first, the
  CERT fingerprint the invariant); /latest keeps **v1.4.36** on BOTH
  (re-verified after the publish); release.sh exited 0 end-to-end.
- Gates: the FULL **109-rung** ladder green (test_v1468 is rung #109)
  + Robolectric **97 tests / 0 failures / 3 honest Assume-skips** (the
  beta46/47 baseline exactly — the suite green through the recreated
  robolectric-deps dir, the standing recycled-sandbox recipe).

## (2) THE ROUND'S OWN DISCOVERY — THE SHIPPED-TWICE CORPSE

**The brief's diagnosis was corrected by evidence, and the correction
changes what the field log means.** The youtube symptom was real (the
12-18 log: `dark force-apply m.youtube.com src=commit isDarkNow=0`,
`dark force-hold m.youtube.com isDarkNow=0` twice) — but the mechanism
was NOT the light-canvas veto. The beta46-born `darkIsNowJs` shipped
**BRACE-BROKEN in BOTH beta46 and beta47**: one extra closing brace
(the balance count reads -1; `node --check` on the extracted probe
reads `SyntaxError: Missing catch or finally after try` on the beta46
AND beta47 worktrees, measured live this round). Every
`evaluateJavascript(darkIsNowJs)` threw a SyntaxError; every res came
back null; `"1".equals(res==null?"0":...)` read false; **every dark
door read "light" and force-inverted EVERY page.** The field log's own
smoking gun: every `isDarkNow` in it reads 0, and ZERO `dark
native-site` lines appear in the whole day (beta45's log had them — the
probe's birth round is the round the native verdict died). The
cricinfo force-hold "worked" because force was the fallback anyway.
Why it shipped twice: the per-round node probes exercised their own
round's shapes (the flags walk, the preseed) and never the probe
itself; `check_dark_js.py`'s list never carried darkIsNowJs. THE
PIPELINE FIX (this round, standing): check_dark_js now node-checks
EVERY dark JS method — darkIsNowJs, the preseed, the fs pair, the vp
read-back, the scheme stub — with comment-line stripping (a
full-line comment containing a quoted phrase was feeding the literal
extractor garbage). On the beta47 worktree the widened gate reads
`darkIsNowJs: SYNTAX ERROR` — the corpse it should have caught two
rounds ago, now catchable forever.

## (3) THE VERBATIM FINAL CODE (every changed shape)

### 3a. FIX 1 — THE RENDERED-VIEWPORT LAW — MediaHook.darkIsNowJs

    public static String darkIsNowJs() {
        return "(function(){try{"
                + "function lumOf(c){try{if(!c||c==='transparent')return null;"
                + "if(c.charAt(0)==='#'){var h=c.slice(1);"
                + "if(h.length===3)h=h.charAt(0)+h.charAt(0)+h.charAt(1)+h.charAt(1)+h.charAt(2)+h.charAt(2);"
                + "if(h.length===6&&!/[^0-9a-f]/i.test(h))"
                + "return (0.2126*parseInt(h.slice(0,2),16)+0.7152*parseInt(h.slice(2,4),16)"
                + "+0.0722*parseInt(h.slice(4,6),16))/255;return null;}"
                + "var m=c.match(/rgba?\\(([\\d.]+)[,\\s]+([\\d.]+)[,\\s]+([\\d.]+)(?:[,/\\s]+([\\d.]+))?\\)/);"
                + "if(!m)return null;var a=m.length>4?parseFloat(m[4]):1;if(a<0.35)return null;"
                + "return (0.2126*parseFloat(m[1])+0.7152*parseFloat(m[2])+0.0722*parseFloat(m[3]))/255;}catch(e){return null}}"
                // (1) html/body grounds — the TEXT TEST's own ground read
                // (the fast-path return is RETIRED: the viewport sample
                // below walks the same grounds as ANCESTORS of whatever
                // the viewport actually shows, and a dark html under a
                // full-viewport LIGHT container must read LIGHT)
                + "var els=[document.documentElement,document.body];"
                + "var bodyBg=null;"
                + "for(var i=0;i<els.length;i++){try{if(!els[i])continue;"
                + "var l=lumOf(getComputedStyle(els[i]).backgroundColor);"
                + "if(l!==null&&bodyBg===null)bodyBg=l;}catch(x){}}"
                // (5) the text test: light text over a dark-ish ground
                + "try{if(document.body){"
                + "var t=lumOf(getComputedStyle(document.body).color);"
                + "if(t!==null&&t>=0.55&&(bodyBg!==null&&bodyBg<=0.35))return '1';}}catch(x){}"
                // (6) THE VIEWPORT SAMPLE (beta48 — THE RENDERED-VIEWPORT
                // LAW): elementFromPoint at the CENTER (weight 4 — the
                // content region owns the visual field) + the four 8%-
                // inset CORNERS (weight 1 each); each point walks its
                // hit's ancestors to the FIRST OPAQUE background. The
                // dark side dominating (dw>=4 and dw>lw) = dark visible
                // paint => 1; a LIGHT visible majority (lw>=4 and lw>dw)
                // = THE VETO; neutral/transparent grounds fall to the
                // capability family below. The weights ride
                // window.__boltDkVp for the decision diag read-back.
                // (no double quotes in body comments — the extractor law)
                + "var dw=0,lw=0,xw=0;"
                + "try{var W2=window.innerWidth||document.documentElement.clientWidth||360;"
                + "var H2=window.innerHeight||document.documentElement.clientHeight||640;"
                + "var pts=[[W2/2,H2/2,4],[W2*0.08,H2*0.08,1],[W2*0.92,H2*0.08,1],"
                + "[W2*0.08,H2*0.92,1],[W2*0.92,H2*0.92,1]];"
                + "for(var p2=0;p2<pts.length;p2++){"
                + "var wt2=pts[p2][2];"
                + "try{var n2=document.elementFromPoint(pts[p2][0],pts[p2][1]);"
                + "var seen=null;"
                + "while(n2&&seen===null){"
                + "var bl2=lumOf(getComputedStyle(n2).backgroundColor);"
                + "if(bl2!==null){seen=bl2<0.16?'d':'l';}"
                + "n2=n2.parentElement;}"
                + "if(seen==='d')dw+=wt2;else if(seen==='l')lw+=wt2;else xw+=wt2;"
                + "}catch(x){xw+=wt2;}}"
                + "}catch(x){}"
                + "try{window.__boltDkVp='d'+dw+'l'+lw+'x'+xw;}catch(e){}"
                + "if(dw>=4&&dw>lw)return '1';"
                // THE VETO: a LIGHT visible majority silences the whole
                // capability family — presence never overrides paint
                // (the beta46 law, carried to the rendered viewport)
                + "if(lw>=4&&lw>dw)return '0';"
                // (2) color-scheme: dark, first token — transparent
                // grounds only now (the canvas law)
                + "try{var sch=getComputedStyle(document.documentElement).colorScheme||'';"
                + "if(/^\\s*dark\\b/i.test(sch))return '1';}catch(x){}"
                // (3) meta theme-color — the anonymous-github misfire
                // class; the veto above is what keeps it honest
                + "try{var mt=document.querySelector('meta[name=\"theme-color\"]');"
                + "if(mt){var c=mt.getAttribute('content');var l2=lumOf(c);"
                + "if(l2!==null&&l2<0.16)return '1';}}catch(x){}"
                // (4) theme attributes on html (the YouTube/Reddit/X
                // family; v1.4.37-beta48 — data-color-scheme joins the
                // list: the preseed guard already reads it (the beta47
                // github law) and the two doors must speak the SAME
                // family — a transparent data-color-scheme=dark page
                // reads dark here exactly as the seed guard reads it)
                + "try{var h=document.documentElement;"
                + "var attrs=['data-theme','data-mode','data-color-mode','data-theme-mode','data-color-scheme','color-scheme'];"
                + "for(var a2=0;a2<attrs.length;a2++){var v=h.getAttribute(attrs[a2])||'';"
                + "if(/(^|[^a-z])dark([^a-z]|$)/i.test(v))return '1';}"
                + "if(h.hasAttribute('dark'))return '1';"
                + "var hc=(h.className||'')+' '+(h.getAttribute('data-color-mode')||'');"
                + "if(/(^|\\s)(dark|theme-dark|dark-mode|night|nightmode)(\\s|$)/i.test(hc))return '1';}catch(x){}"
                + "return '0';}catch(e){return '0'}})()";
    }

The decision lines read the sample back through
`MediaHook.darkVpReadJs()`:

    public static String darkVpReadJs() {
        return "(function(){try{return window.__boltDkVp||''}catch(e){return ''}})()";
    }

and BrowserActivity.logDarkVp appends ` vp=<d..l..x..>` to the
verdict line (the value logs even if the read-back roundtrip fails —
the decision never waits on its evidence):

    protected void logDarkVp(final WebView w, final String line) {
        try {
            w.evaluateJavascript(MediaHook.darkVpReadJs(), r -> {
                try {
                    String vp = r == null ? "" : r.replace("\"", "");
                    com.bolt.browser.util.Diag.log(getApplicationContext(),
                            line + (vp.isEmpty() ? "" : " vp=" + vp));
                } catch (Throwable ignored) {
                    try {
                        com.bolt.browser.util.Diag.log(
                                getApplicationContext(), line);
                    } catch (Throwable ignored2) {}
                }
            });
        } catch (Throwable t) {
            try {
                com.bolt.browser.util.Diag.log(getApplicationContext(), line);
            } catch (Throwable ignored) {}
        }
    }

The seven decision lines that re-shaped through logDarkVp (each keeps
its beta46 line shape verbatim — the vp tail appends):
`dark native-site <host> isDarkNow=1`, `dark force-apply <host>
src=commit isDarkNow=0`, `dark native-apply <host> src=<src>
isDarkNow=1`, `dark force-apply <host> src=<src> isDarkNow=0`,
`dark force-hold <host> isDarkNow=0`, `dark late-flip <host> (verdict
native-dark) isDarkNow=1`, `dark cache-heal <host>`.

### 3b. FIX 1b — THE VERDICT DISK LAYER — BrowserActivity

    protected android.content.SharedPreferences darkVerdictDisk() {
        try {
            return getSharedPreferences("bolt_dark_verdicts", MODE_PRIVATE);
        } catch (Throwable t) {
            return null;
        }
    }

    private Boolean darkVerdictDiskGet(String key) {
        try {
            android.content.SharedPreferences sp = darkVerdictDisk();
            if (sp == null) return null;
            String v = sp.getString("v:" + key, null);
            if (v == null) return null;
            return "1".equals(v);
        } catch (Throwable t) {
            return null;
        }
    }

    protected void darkVerdictDiskPut(String key, boolean val) {
        try {
            android.content.SharedPreferences sp = darkVerdictDisk();
            if (sp == null) return;
            String v = val ? "1" : "0";
            java.util.ArrayList<String> order = new java.util.ArrayList<>();
            String raw = sp.getString("order", "");
            if (!raw.isEmpty()) {
                for (String k : raw.split(",")) if (!k.isEmpty()) order.add(k);
            }
            order.remove(key);
            order.add(key);
            while (order.size() > 64) order.remove(0);
            StringBuilder sb = new StringBuilder();
            for (String k : order) {
                if (sb.length() > 0) sb.append(',');
                sb.append(k);
            }
            android.content.SharedPreferences.Editor ed = sp.edit()
                    .putString("v:" + key, v)
                    .putString("order", sb.toString());
            if (order.size() < 64) { /* keep every live entry */ }
            for (String k : sp.getAll().keySet()) {
                if (k.startsWith("v:") && !order.contains(
                        k.length() > 2 ? k.substring(2) : "")) {
                    ed.remove(k);
                }
            }
            ed.apply();
        } catch (Throwable ignored) {}
    }

    private void darkVerdictDiskDrop(java.util.function.Predicate<String> match) {
        try {
            android.content.SharedPreferences sp = darkVerdictDisk();
            if (sp == null) return;
            android.content.SharedPreferences.Editor ed = sp.edit();
            java.util.ArrayList<String> keep = new java.util.ArrayList<>();
            String raw = sp.getString("order", "");
            if (!raw.isEmpty()) {
                for (String k : raw.split(",")) {
                    if (k.isEmpty() || !match.test(k)) keep.add(k);
                }
            }
            StringBuilder sb = new StringBuilder();
            for (String k : keep) {
                if (sb.length() > 0) sb.append(',');
                sb.append(k);
            }
            ed.putString("order", sb.toString());
            for (String k : sp.getAll().keySet()) {
                if (k.startsWith("v:") && !keep.contains(
                        k.length() > 2 ? k.substring(2) : "")) {
                    ed.remove(k);
                }
            }
            ed.apply();
        } catch (Throwable ignored) {}
    }

The seed gate's disk fallthrough (a known native-dark host never arms
the doc-start seed on a later visit):

                    // v1.4.37-beta48 (FIX 1b) — THE DISK FALLTHROUGH at the
                    // seed gate (the brief's own law): a KNOWN native-dark
                    // host never arms the doc-start seed on a later visit,
                    // whatever the process or the session — the verdict
                    // survived the disk layer.
                    if (dkCached == null) {
                        dkCached = darkVerdictDiskGet(darkCacheKey(host, base));
                    }


and the commit door's own fallthrough:

            // v1.4.37-beta48 (FIX 1b) — THE DISK FALLTHROUGH at the commit
            // door: a verdict that survived the process (the disk layer)
            // decides exactly like the session's own memory did.
            if (cached == null) cached = darkVerdictDiskGet(ck);


`dropDarkVerdicts` mirrors the wipe to disk (darkVerdictDiskDrop with
the same host/base match). Every one of the six verdict writes
(`darkVerdictCache.put(...)` lines untouched — the legacy pins hold)
grew a `darkVerdictDiskPut(...)` beside it: the late-flip heal, the
force-hold false-write, the native-apply hold, the SPA re-decide, the
cache-heal, and the commit probe (the last carrying the round's own
comment — the verdict the seed gate reads on every later visit).

### 3c. FIX 2 — THE FULLSCREEN TRUE-COLOR LAW — the CSS family

The appended darkFallbackCss segment:

                + "video:fullscreen{filter:contrast(0.9524) hue-rotate(-180deg)"
                + " invert(1)!important;}"
                + ":fullscreen{filter:contrast(0.9524) hue-rotate(-180deg)"
                + " invert(1)!important;}"
                + "::backdrop{filter:contrast(0.9524) hue-rotate(-180deg)"
                + " invert(1)!important;}"
                + ":fullscreen video,:fullscreen img,:fullscreen picture,"
                + ":fullscreen canvas,:fullscreen svg,:fullscreen iframe"
                + "{filter:none!important;}";

The counter algebra, stated once for the record: the fullscreen
element carries F^-1 (so html F x fs F^-1 = identity for its subtree);
the media INSIDE :Fullscreen goes `filter:none` because a nested
media's own F^-1 would stack html F x fs F^-1 x media F^-1 = F^-1 =
INVERTED — the exact-counter algebra's own odd-count law, applied
before it bit. `video:fullscreen` (specificity 0,1,1) out-ranks the
bare `video` rule for the video-as-fullscreen-element case; the
descendant cancel never matches the fullscreen element itself.

### 3d. FIX 2 — THE FS DOOR — MediaHook + BrowserActivity

    public static String darkFsStripJs() {
        return "(function(){try{var had=document.getElementById('bolt-darkcss')?1:0;"
                + darkStripJs()
                + "try{window.__boltFsDk=had;}catch(e){}"
                + "return ''+had;}catch(e){return '0'}})()";
    }

    public static String darkFsRestoreJs(String fixCss) {
        return "(function(){try{"
                + cssInjectOnce("bolt-darkcss", darkFallbackCss())
                + (fixCss == null || fixCss.isEmpty() ? "" :
                        cssInjectOnce("bolt-darkfix", fixCss))
                + "return '1';}catch(e){return '0'}})()";
    }

    protected void fsDarkStrip() {
        try {
            Tab t = activeTab();
            if (t == null || t.web == null) return;
            final WebView w = t.web;
            if (fsDarkWeb != null) {
                if (fsDarkWeb == w) return;   // deduped: the strip is idempotent
                fsDarkRestore();               // the older outstanding strip
            }
            final String host = com.bolt.browser.util.Fx.hostOf(
                    t.url == null ? "" : t.url);
            w.evaluateJavascript(MediaHook.darkFsStripJs(), r -> {
                try {
                    String had = r == null ? "0" : r.replace("\"", "");
                    if ("1".equals(had)) {
                        fsDarkWeb = w;
                        fsDarkHost = host;
                        com.bolt.browser.util.Diag.log(BrowserActivity.this,
                                "fs dark strip " + host);
                    }
                } catch (Throwable ignored) {}
            });
        } catch (Throwable ignored) {}
    }

    protected void fsDarkRestore() {
        try {
            final WebView w = fsDarkWeb;
            final String host = fsDarkHost;
            fsDarkWeb = null;
            fsDarkHost = null;
            if (w == null || host == null) return;
            if (tabOf(w) == null) return;   // the tab died mid-fs: the next
                                            // document's commit re-decides
            if (!siteDarkNow(host)) return; // the live-state guard
            String fixCss = "";
            try {
                fixCss = MediaHook.darkFixCss(
                        prefs.siteStr(host, "darkfix", ""));
            } catch (Throwable ignored) {}
            w.evaluateJavascript(
                    MediaHook.darkFsRestoreJs(fixCss), null);
            w.evaluateJavascript(MediaHook.darkSmartJs(), null);
            com.bolt.browser.util.Diag.log(this, "fs dark restore " + host);
        } catch (Throwable ignored) {}
    }

The hooks: `try { fsDarkStrip(); }` at onShowCustomView's tail (after
the fs show log), `try { fsDarkRestore(); }` at
hideCustomViewInternal's HEAD (both exit paths land it — the normal
restore AND the in-PiP death: the rescue pin re-parents the video INTO
the page under the sheet's own media counter). THE MID-FS GUARD in
darkInvertNow:

            // v1.4.37-beta48 (FIX 2) — THE MID-FS GUARD: a commit-pass or
            // SPA-redecide invert that fires while THIS webview's fullscreen
            // owns the screen (customView live on the active tab) would
            // re-invert the video's surface mid-play — the exact corpse the
            // fs door kills. The decision DEFERS to the door: the strip
            // state records the pair (fsDarkWeb/fsDarkHost) and the fs hide
            // restore re-lands it; a background tab's invert (customView
            // belongs to the active tab only) runs exactly as before.
            try {
                Tab atFs = activeTab();
                if (customView != null && atFs != null && w == atFs.web
                        && tabOf(w) != null) {
                    fsDarkWeb = w;
                    fsDarkHost = host;
                    return;
                }
            } catch (Throwable ignored) {}


## (4) THE RED->GREEN PROBE OUTPUT

**The instrument: scripts/dark_fs_probe_beta48.py — the node mock-DOM
harness (the v1426 pattern; it extracts the LIVE darkIsNowJs /
darkStripJs / darkFsStripJs / darkFsRestoreJs / darkFallbackCss from
MediaHook and runs behavioral cases).**

**RED on the pristine beta47 tree (the worktree at fa418f9, measured
live before the handback):**

```
EXTRACTION MISSING: fsstrip, fsrestore (the legacy tree carries none of the beta48 shapes)
A. THE RENDERED VIEWPORT (darkIsNowJs):
  probe FAIL: youtube: dark app container over WHITE html reads DARK (got throw vp=, want 1)
  probe FAIL: cricinfo: all-light page stays LIGHT (got throw ...)
  probe FAIL: github: transparent + data-color-scheme=dark reads DARK (got throw ...)
  probe FAIL: veto: light page with dark attrs stays LIGHT (got throw ...)
  probe FAIL: plain dark ground reads DARK (got throw ...)
B+C. THE FS CSS FAMILY + THE FS DOOR:
  probe FAIL: video:fullscreen carries the EXACT counter
  probe FAIL: :fullscreen carries the EXACT counter
  probe FAIL: ::backdrop carries the EXACT counter
  probe FAIL: media inside :Fullscreen goes filter:none
  probe FAIL: darkFsStripJs missing (the legacy tree)
  probe FAIL: darkFsRestoreJs missing (the legacy tree)
  ... (every strip/restore case FAIL)
D. THE DISK LAYER + THE FS HOOKS (BrowserActivity):
  probe FAIL: the bolt_dark_verdicts store exists
  probe FAIL: the disk put rides the verdict writes
  probe FAIL: the seed gate falls through to disk
  probe FAIL: the commit door falls through to disk
  probe FAIL: the wipe mirrors to disk
  probe FAIL: the fs door strips / restores
PROBE: RED (3 leg(s) failing — the legacy law)
```

(The `got throw` on the A leg is the brace-broken probe's own
signature — the legacy darkIsNowJs cannot even construct under the
harness; the standing check_dark_js gate on that tree now reads
`darkIsNowJs: SYNTAX ERROR` for the same reason.)

**GREEN on this tree:**

```
A. THE RENDERED VIEWPORT (darkIsNowJs):
  ok: youtube: dark app container over WHITE html reads DARK (native-apply, its own dark) vp=d8l0x0
  ok: cricinfo: all-light page stays LIGHT (the force-hold law) vp=d0l8x0
  ok: github: transparent + data-color-scheme=dark reads DARK (the family on neutral grounds) vp=d0l0x8
  ok: veto: light page with dark attrs stays LIGHT (presence never overrides paint) vp=d0l8x0
  ok: plain dark ground reads DARK (the ancestor walk reaches html) vp=d8l0x0
B+C. THE FS CSS FAMILY + THE FS DOOR:
  ok: video:fullscreen carries the EXACT counter
  ok: :fullscreen carries the EXACT counter
  ok: ::backdrop carries the EXACT counter
  ok: media inside :Fullscreen goes filter:none (no odd-count stack)
  ok: fs strip returns 1 on a sheeted page
  ok: fs strip takes the sheets out
  ok: fs strip records __boltFsDk
  ok: fs strip returns 0 on a clean page
  ok: fs strip records __boltFsDk=0 (no restore armed)
  ok: fs restore lands bolt-darkcss
  ok: fs restore returns 1
D. THE DISK LAYER + THE FS HOOKS (BrowserActivity):
  ok: the bolt_dark_verdicts store exists
  ok: the disk put rides the verdict writes (>= 6 sites)
  ok: the seed gate falls through to disk (native-dark never seeds again)
  ok: the commit door falls through to disk
  ok: the wipe mirrors to disk
  ok: the fs door strips (fs dark strip line)
  ok: the fs door restores (fs dark restore line)
PROBE: GREEN (the beta48 law holds)
```

The 109-rung ladder ran green inside release.sh end-to-end (the
compile leg `:app:compileReleaseJavaWithJavac` verified the Java edits
before the ladder; the fresh-cache jar legs needed the gradle
pre-fetch, the standing recycled-sandbox recipe).

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES

**THE NATIVE-DARK CLASS (youtube/freebuff/anikoto under Bolt dark show
their OWN dark):** the first visit logs
`dark native-site m.youtube.com isDarkNow=1 vp=d8l0x0` (the viewport
sample's own numbers — d=dark weight, l=light, x=neutral) and the strip
rides; the verdict WRITES native-dark to disk, so every later visit
logs `dark commit-pass m.youtube.com (cache native-dark)` with the
strip-hold and **never logs a `dark seed host=m.youtube.com` line
again** (the disk layer — the seed gate reads native-dark and stands
down, whatever the process or the session). The late-flip chain
heals a wrong verdict the same way it did (`dark late-flip ... (verdict
native-dark) isDarkNow=1 vp=...`) — and the healed verdict persists
now. NOT inverted-light anymore: no `dark force-apply m.youtube.com`
on a dark-painting page.

**CRICINFO (the force must hold):** `dark force-apply
www.cricinfo.com src=commit isDarkNow=0 vp=d0l8x0` + `dark force-hold
www.cricinfo.com isDarkNow=0 vp=d0l8x0` — the rendered viewport reads
the light majority, the veto stands, Bolt paints the dark. TBS light
unchanged; the dhakatribune thumbs unchanged; the flags preserve
unchanged (the beta47 census family rides as-is).

**GITHUB (the native hold):** `dark native-site github.com
isDarkNow=1 vp=d0l0x8` (neutral grounds → the capability family, with
data-color-scheme now in the isDarkNow list — the same family the
preseed guard reads); no seed line, no double-invert flash.

**THE FULLSCREEN VIDEO (true colors):** entering fullscreen on a page
under Bolt's force logs `fs dark strip <host>` (the sheet present, the
had-sheet readback, the whole Bolt paint lifted — whatever surface
composites the fullscreen video carries no inversion at all); exiting
logs `fs dark restore <host>` (the sheet pair + the walk re-landed,
the site's dark state back exactly). A native-dark page entering
fullscreen strips nothing (no sheet — the strip is a no-op, no line —
and the page's own dark rides the video untouched). For the in-page
fullscreen paths the sheet never leaves, the CSS counters answer:
`:fullscreen{F^-1}` + the inside-cancel keep the video true-colored
with the sheet present (the re-parented/new player elements the brief
named — the pseudo-classes match whatever the engine lifted into the
top layer, never a class the walk had to pin).

**THE vp TAIL (the richer diag the brief asked for):** every
isDarkNow decision line now decomposes itself — `vp=d8l0x0` (a
full-viewport dark paint), `vp=d0l8x0` (the light veto's own
majority), `vp=d0l0x8` (the neutral/transparent grounds that let the
capability family speak). A page whose center is dark and corners
light reads `vp=d4l4x0`-shaped neutrals; the field log can now see
EXACTLY which pixels drove every verdict — the diagnostics-first law,
carried into the probe itself.

## (6) THE ROUND'S DISAGREEMENTS WITH THE BRAIN (evidence on the record)

1. **FIX 1's mechanism was corrected by evidence (the round's own
   headline):** the brief blamed the light-canvas veto for the
   youtube corpse; the live tree proves the beta46/47 darkIsNowJs was
   BRACE-BROKEN — every eval threw, every page read light, the native
   verdict never fired at all (the log's zero native-site lines the
   smoking gun; the node --check on both worktrees the instrument).
   The rendered-viewport law still landed VERBATIM (the veto WAS also
   wrong for the dark-container-over-white-body class — both layers
   fixed in one rewrite) — but the handback records the diagnosis
   correction because the NEXT field log will read differently than
   the brief's mental model predicted: native-site lines RETURN
   (github, chat.z.ai, every real native-dark site — they were all
   force-inverting silently for two builds).
2. **The fs CSS blanket needed the double-counter guard the brief's
   literal prescription would have broken:** a blanket counter on
   `:fullscreen` alone stacks html F x fs F^-1 x the nested video's
   OWN standing F^-1 = INVERTED video (the exact-counter algebra's own
   odd-count law — the MC family's corpse class). The landed shape
   adds `:fullscreen video,...{filter:none}` (the media inside goes
   filter:none — the fullscreen element already carries the counter)
   and `video:fullscreen` (the video-as-fullscreen case, specificity
   over the bare video rule). The brief's intent — "any video under
   the root inversion shows true colors" — is what landed; the naive
   form would have re-inverted exactly the case it was written for.
3. **The fs strip/restore is PRIMARY, not optional:** the brief
   offered it as "optionally strip the root sheet on fs enter" — the
   field log's own fs chain (`fs show` → `fs enter a=1.7778 land rot`
   → `fs fsel=1` over an inverted page) is the CUSTOM-VIEW path, where
   the top-layer element counters may never reach the composited video
   surface at all; the native door is the one lever guaranteed to
   touch it (the whole Bolt paint leaves the page). The two halves are
   complementary: the door covers the custom view, the CSS family
   covers every in-page fullscreen the strip can't reach — and they
   never conflict (the strip removes the sheet WITH its counters; the
   counters only apply when the sheet is present).
4. **`::backdrop` carried the counter as prescribed, with the risk
   named:** if the root filter does not reach the backdrop in
   Chromium's top layer (the spec reading), the counter applies to
   the backdrop's own black paint and would render it WHITE — but in
   Bolt's real fullscreen path the custom view covers the whole screen
   and the backdrop is never user-visible; the counter rides as
   belt-and-braces exactly as prescribed, and if any exotic path ever
   shows a white letterbox, the fs diag family will name it for the
   next round.
5. **The probe's seed-first acceptance needed no change (the brief's
   "this corrects ... seed-after" reading):** the doc-start
   darkPreseedJs guard is UNTOUCHED (its own paint ladder, trimmed to
   what an empty document can answer — elementFromPoint at doc-start
   would hit nothing useful); "seed-after" resolves through the disk
   layer + the fixed commit probe instead: a native-dark page seeded
   in error reads isDarkNow=1 at commit, strips, writes native-dark to
   DISK, and never seeds again on any later visit — the acceptance the
   brief wrote for "seed-after", delivered by persistence rather than
   a new probe door.

## (7) THE ROUND'S OWN PIPELINE CORPSES (fixed live, the standing pattern)

(a) THE RECYCLED SANDBOX again: the checkout, toolchain and
robolectric-deps all vanished — restored from the github remote + the
beta47 bundles (the BACKUP-INDEX recipe), toolchain re-grafted, the
android-all jar re-fetched through the aliyun mirror; the
.gradle-home/caches/8.9/transforms metadata was unreadable (a NEW
stale-cache shape this round — rm the dir, gradle regenerates, the
beta46 workerMain lesson's sibling). (b) THE LADDER'S OWN ENV ORDER:
the v1437f rung requires the round's CHANGELOG section to exist
before the full ladder can pass — the CHANGELOG commit landed BEFORE
the release run (the beta47 chain's own order, made explicit). (c)
THE HARNESS'S SILENT RETURN: the beta47 probe harness read SIDE
EFFECTS only (window markers); the beta48 cases needed the verdict
value and `new Function(body-with-IIFE)` silently discarded it (`got
undefined`) — every composed body wraps in `return (...)` now; the
probe also writes EMPTY stubs for missing extractions so a legacy
tree fails honestly instead of re-reading the last green run's
leftover files. (d) THE EDIT-TOOL ANCHOR ESCAPES again (em-dashes +
near-duplicate anchors — the "// (1) html then body computed
background" comment exists in TWO methods and the first match would
have chopped darkProbeJs out of the file): every source edit rode
exact-anchor python scripts cut from the file's own bytes, and the
strip-method patch asserts on count==1 anchors. (e) THE KEYSTORE:
the store opened with the LEGACY password again (keytool-verified
first, the cert the invariant) — the rotated value still fails, the
caveat stands for the next maintainer.
