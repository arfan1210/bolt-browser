# HANDBACK.md — v1.4.37-beta90 (the notif next/prev + the container-in-group border + the home-blank kill + the press linger-2 + the arm scoping + the stray-coalesce kill — the brain's review channel)

THE ROUND (the task book of 2026-12-28, GitHub CI LIVE, Round 3, base
beta89 vc236). THE LOOP LAW ran its full course: pass 1 caught a live
compile corpse (a TabsActivity variable shadow) + four window overflows
at the era rungs; pass 2 caught the missing About-stable-only pin in the
new gate; pass 3-5 were CLEAN — the fresh 189-rung ladder re-ran ALL
GREEN on the final tree before the push. ONE green CI run at the tag;
zero corpse runs this round.

## (1) THE STATE / IDs

- versionCode 237 / "1.4.37-beta90" — THE TENTH GITHUB-BUILT BETA. THE
  GREEN RUN 52155107281 at the tag v1.4.37-beta90 = the head
  37f31992: cert pins FIRST (the keystore file hash + the keytool
  cert + the apksigner cert on the final APK), GATE SLICE [1..189] ALL
  GREEN (rung #183 = test_v1511, the run_gates extraction count),
  ROBOLECTRIC TALLY 98/0/0/3 (the exact baseline), the live-version
  guard OK ("live v1.4.36 < releasing v1.4.37-beta90"), the APK
  2,875,763 B under the 3,000,000 B law, THE HEADROOM LINE
  124,237 B, the runner's download-backs OK (md5 237d3024db1ccb96eb05b48def1ce3ea both
  repos), the secret gate CLEAN.
- THE PUBLISH: SOURCE 499898260 then RELEASES 499898300 (the order
  held), prerelease=true BOTH; the asset Bolt-v1.4.37-beta90.apk sha256
  7fbd8a92b9db37b550be4d031c1def4f691e746de55a1e77fe8717202b864e34 IDENTICAL on both repos' download-backs (zai's
  independent download-back — both APKs byte-identical) and the signer
  cert PINNED on the downloaded-back APK (apksigner:
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  EXACT); /latest keeps v1.4.36 on BOTH; main UNMOVED (bolt-browser
  3db44398; the releases repo's own main c87a9d2a).
- THE CHAIN on wip/v1437: c61e0a47 (the beta89 P3 base) -> 37f31992
  (P1+P2+P3+P4+P5: the code + rung #183 + the probe + the sweep + the
  era re-points + the CHANGELOG + the version) -> the tag. This P3
  records commit follows.

## (2) THE WORKING EVIDENCE

- THE RED INSTRUMENT: instant_load_probe_beta90 — 31 failures on the
  pristine beta89 worktree (the head c61e0a47; the transcript
  scripts/v1437b90/red_notif_border_home_probe.txt — the count from
  the transcript, never prose) / GREEN on the feature tree. The ONE
  dual-pass pin: reload's preserved hardReload law (a preserved law,
  green on both trees by design).
- THE ROOT-CAUSE MAPS:
  (a) THE HOME-BLANK: the poison write is NOT the phoenix (beta86
      closed that) — it is goHomeTab's own BLANK PARK: the park loads
      about:blank on the tab's KEPT web, and the async page-start
      landed on BrowserActivity's OWN onPageStarted +
      doUpdateVisitedHistory (neither carried the beta86 http guard —
      it was added only to the phoenix client) writing
      url=about:blank + isHome=false onto the just-parked HOME tab,
      right after the park set isHome=true. The LIVE tab went blank
      in front of the user; scheduleSave persisted the poison; the
      beta86 parse heal repaired the SAVE on the next restart but the
      owner had already watched the tab die in-session. THE HONEST
      RESIDUE: a saved (isHome=false, about:blank) entry heals at
      restore, so the "still blank after restart" wording in the task
      book most plausibly describes the LIVE blank + the repeat
      occurrence; the display-door heal + the "home heal live" diag
      now name any shape that escapes anyway.
  (b) THE STALE TOTAL: an SPA autoplay switch reports playing->playing
      with the NEW title and dur=0 (loadedmetadata races the play
      event); the Java handler kept durMs (the PREVIOUS video's total)
      because the update gated on dur>0 — the notif seekbar drew the
      old total under the new track until the late durationchange
      landed (or forever, backgrounded, if the beat lost the race).
  (c) THE SKIP CALLBACKS: the PlaybackState has carried
      ACTION_SKIP_TO_NEXT/PREVIOUS since v1.3.39 (SystemUI renders its
      own arrows from those bits) but the MediaSession.Callback never
      overrode onSkipToNext/onSkipToPrevious — the defaults are no-ops,
      so the carousel arrows + every BT/media-key next/prev did
      NOTHING. The notification's OWN buttons did ±10 s (pi(CMD_REWIND)
      / pi(CMD_FORWARD)) — the seek the task book retires.
  (d) THE STRAY COALESCE: the remaining shape the beta89 cancel could
      not cover — a cached tier declined by an IN-FLIGHT parse (the
      ANR-guard law) posted a 600 ms reload whose queued load re-parsed
      a tier whose compiled build already sat in the cache. The
      deferred swap now serves it; the door's requestReload skips
      (the true-cache-miss gate). The Off-commit class: a pending
      preset reload outlived the Off commit that should have killed
      it (Off applies nothing) — cancelPendingPresetReload closes it.
- THE SWEEP: repin_gates_1511 — 158 files re-pointed 236/beta89 ->
  237/beta90, idempotent (the second run repins 0); the F-run family
  re-points (NINE live F-run rungs onto the beta90 probe; the beta89
  probe retires behind it); the dated era re-points (eight families,
  every pinned LAW itself unchanged — see section 6).
- THE REVIEWS: five passes total; the three consecutive clean ones
  (the whole-diff re-read, the fresh 189-rung re-run + probe + secret
  scan, the task-book audit) gate this handback's push.

## (3) THE FEATURE'S VERBATIM CODE (anchor-sliced from the live files — never hand-typed)

### MediaControlService — the commands + the skip callbacks (P1)
```java
    public static final String CMD = "cmd";
    public static final int CMD_TOGGLE = 1, CMD_REWIND = 2, CMD_FORWARD = 3, CMD_CLOSE = 4,
            CMD_PLAY = 5, CMD_PAUSE = 6,
            // v1.4.37-beta90 (P1) — THE NEXT/PREV VIDEO COMMANDS (the owner's
            // order: the notif buttons + the session skip callbacks drive
            // the NEXT/PREVIOUS VIDEO — never the ±10 s seek again)
            CMD_NEXT = 7, CMD_PREV = 8;

```

```java
            // v1.4.37-beta90 (P1) — THE SKIP CALLBACKS (the owner's order:
            // "override onSkipToNext/onSkipToPrevious"): the SKIP_* action
            // bits shipped since v1.3.39 made SystemUI's own prev/next (and
            // every BT/media-key next/prev) route HERE — but the callback
            // never overrode them, so the buttons existed and did NOTHING.
            // They now drive the next/previous VIDEO through the same
            // door the notif buttons ride.
            @Override public void onSkipToNext() { dispatch(CMD_NEXT); }
            @Override public void onSkipToPrevious() { dispatch(CMD_PREV); }
```

### MediaControlService — dispatch + the notif buttons (P1)
```java
            case CMD_REWIND: sendCmd("seek", -10.0); break;
            case CMD_FORWARD: sendCmd("seek", 10.0); break;
            // v1.4.37-beta90 (P1) — the notif prev/next buttons ride the
            // next/previous VIDEO (the page's own queue), not the ±10 s
            // seek (the seek stays on the REWIND/FORWARD commands — the
            // media-key/assist surfaces that always meant seek).
            case CMD_NEXT: sendCmd("next", null); break;
            case CMD_PREV: sendCmd("prev", null); break;
```

```java
                .addAction(R.drawable.ic_notif_prev, getString(R.string.back), pi(CMD_PREV))
                .addAction(playing ? R.drawable.ic_notif_pause : R.drawable.ic_notif_play,
                        getString(R.string.media_controls), pi(CMD_TOGGLE))
                .addAction(R.drawable.ic_notif_next, getString(R.string.forward), pi(CMD_NEXT))
```

### MediaControlService — the track-change marker + the stale-total kill (P1)
```java
                        String t = o.optString("title", "");
                        // v1.4.37-beta90 (P1) — THE TRACK-CHANGE MARKER (the
                        // stale-total corpse: an SPA autoplay switch reports
                        // playing→playing with the NEW title and dur=0 while
                        // loadedmetadata races the play event; the old code
                        // kept the PREVIOUS video's durMs — the notif seekbar
                        // drew the old total under the new track). A switch
                        // with an unknown duration now CLEARS durMs honestly
                        // (0 = the live-style bar) until the real duration
                        // lands — the late durationchange re-publishes
                        // through the existing metaChanged (durMs != last).
                        boolean trackChanged = t.length() > 0 && !t.equals(title);
                        if (trackChanged) title = t;
```

```java
                        double dur = o.optDouble("dur", 0);
                        if (dur > 0) durMs = (long) (dur * 1000);
                        else if (trackChanged && durMs > 0) {
                            // beta90 P1 — THE STALE-TOTAL KILL (see the
                            // track-change marker above): the honest unknown
                            // beats the stale old total. Privacy-safe diag
                            // (no title text ever).
                            durMs = 0;
                            try {
                                com.bolt.browser.util.Diag.log(this,
                                        "media track switch dur-cleared");
                            } catch (Throwable ignored) {}
                        }
```

### MediaControlService — the paused-half adoption + the skip outcome branch (P1)
```java
                        // v1.4.37-beta90 (P1) — the PAUSED half of the
                        // hardening: the old code only ever adopted a title
                        // while PLAYING, so a track switch that reported
                        // paused-first kept the previous video's title (and
                        // its total) on the shade. A changed title adopts
                        // here too, with the same stale-total kill.
                        try {
                            String t2 = o.optString("title", "");
                            if (t2.length() > 0 && !t2.equals(title)) {
                                title = t2;
                                if (dur <= 0 && durMs > 0) durMs = 0;
                                notifyUi();
                            }
                        } catch (Throwable ignored) {}
```

```java
                } else if ("skip".equals(name)) {
                    // v1.4.37-beta90 (P1) — THE NEXT/PREV OUTCOME LINE (the
                    // proving diag: every notif/session skip names WHICH
                    // layer served — api (the player's own nextVideo/
                    // previousVideo) | dom (the desktop next control) |
                    // none (the honest no-op; the next field log names the
                    // next corpse). Privacy-safe: direction + layer only,
                    // never a URL or title.
                    try {
                        com.bolt.browser.util.Diag.log(this, "media skip dir="
                                + o.optString("dir", "?") + " via="
                                + o.optString("via", "?"));
                    } catch (Throwable ignored) {}
```

### MediaHook — the bounded metadata chase + the switch marker (P1)
```java
                // v1.4.37-beta90 (P1) — THE METADATA CHASE (the stale-title/
                // stale-total hardening's page half): the 1 Hz/3 s race poll
                // rides timeupdate only, and a track switch's late
                // loadedmetadata/durationchange can lose the event race (the
                // dedup already saw the new title). A title SWITCH now arms
                // two bounded delayed re-reports (1.2 s + 3.5 s) so the
                // metadata lands even when the beat clock is quiet (SPA
                // autoplay, the background transition gap). Replaced on each
                // switch; never stacks.
                + "var mch1=0,mch2=0;"
                + "function armMetaChase(){try{clearTimeout(mch1);clearTimeout(mch2);"
                + "mch1=setTimeout(function(){try{report(true);}catch(e){}},1200);"
                + "mch2=setTimeout(function(){try{report(true);}catch(e){}},3500);}catch(x){}}\n"
```

```java
                // beta90 P1 — a TITLE SWITCH arms the chase (the marker
                // must be read BEFORE the lasts update below).
                + "var sw=(t!==lastTitle);"
                + "if(!force&&s===lastState&&t===lastTitle&&ar===lastArt&&d===lastDur)return;lastState=s;lastTitle=t;lastArt=ar;lastDur=d;"
                + "if(sw)try{armMetaChase();}catch(x){}"
```

### MediaHook — skipVideo + __boltCmd's next/prev head (P1)
```java
                // v1.4.37-beta90 (P1) — THE NEXT/PREVIOUS VIDEO (the owner's
                // order: the notif prev/next + the session skip callbacks
                // drive the page's own queue — never the ±10 s seek).
                // LAYERED, each layer verifiable from the outcome line:
                //   api — the YouTube player object's own nextVideo() /
                //         previousVideo() (the documented player API; works
                //         desktop + mobile players, the queue's own order);
                //   dom — the desktop .ytp-next-button fallback (aria-disabled
                //         honored); prev has no DOM control — api only;
                //   none — the honest no-op (the outcome line names it; the
                //         next field log tells us which layer the owner's
                //         device needs). Never a guess: no fuzzy aria-label
                //         walks that could click a random "Next" button on
                //         an arbitrary site.
                + "function skipVideo(dir){try{"
                + "var kp=document.querySelector('#movie_player,.html5-video-player,ytm-video-player,ytd-player');"
                + "if(kp){var f=dir==='next'?'nextVideo':'previousVideo';"
                + "if(typeof kp[f]==='function'){kp[f]();return 'api';}}}catch(x){}"
                + "try{if(dir==='next'){var nb=document.querySelector('.ytp-next-button');"
                + "if(nb&&nb.getAttribute('aria-disabled')!=='true'&&!nb.hasAttribute('disabled')){nb.click();return 'dom';}}}catch(x){}"
                + "return 'none';}\n"
```

```java
                + "window.__boltCmd=function(cmd,arg){try{"
                + "if(cmd==='next'||cmd==='prev'){var via=skipVideo(cmd);"
                + "try{Bolt.mediaEvent('skip',JSON.stringify({dir:cmd,via:via}));}catch(x){}return;}"
```

### TabsActivity — the group row rim + the member row mark (P2)
```java
                    // v1.4.37-beta90 (P2) — THE CONTAINER-IN-GROUP BORDER
                    // (the owner's order: "keep the container's distinct
                    // border VISIBLE when the tab is inside a group — group
                    // row rendering must carry the container indicator"):
                    // a folder holding ANY container tab carries the
                    // CONTAINER TEAL rim — the same inset-rim shape the
                    // loose container card wears (applySelVisuals' own law:
                    // never the active accent, never a group color) — so
                    // the isolation reads at a glance even while its member
                    // sits inside the row. The active halo keeps precedence
                    // (the states never share the foreground slot).
                    boolean containerInGroup = false;
                    for (Tab ct : groupTabs) {
                        if (ct != null && ct.profileId > 0) { containerInGroup = true; break; }
                    }
                    if (containerInGroup) {
                        GradientDrawable gr = new GradientDrawable();
                        gr.setCornerRadius(Fx.dp(TabsActivity.this, 14));
                        int rimPx = Math.max(2, Math.round(
                                getResources().getDisplayMetrics().density * 1.5f));
                        gr.setStroke(rimPx, 0xFF00897B);
                        gh.itemView.setForeground(new android.graphics.drawable.InsetDrawable(
                                gr, Fx.dp(TabsActivity.this, 2)));
                    }
```

```java
                    // v1.4.37-beta90 (P2) — THE MEMBER ROW CARRIES THE
                    // CONTAINER MARK TOO: a container tab inside a folder
                    // keeps its rim + its title suffix (the same marks the
                    // loose container card wears — the isolation reads
                    // everywhere the tab renders, never only in the grid).
                    if (tab.profileId > 0) {
                        h.title.setText((h.title.getText() == null ? "" : h.title.getText().toString())
                                + "  ·  container " + tab.profileId);
                        try {
                            android.graphics.drawable.GradientDrawable g =
                                    new android.graphics.drawable.GradientDrawable();
                            g.setCornerRadius(Fx.dp(TabsActivity.this, 12));
                            int rimPx = Math.max(2, Math.round(
                                    getResources().getDisplayMetrics().density * 1.5f));
                            g.setStroke(rimPx, 0xFF00897B);
                            h.itemView.setForeground(
                                    new android.graphics.drawable.InsetDrawable(
                                            g, Fx.dp(TabsActivity.this, 2)));
                        } catch (Throwable ignored) {}
                    }
```

### BrowserActivity — the park guard + the visited-history guard + the display heal (P3)
```java
                // v1.4.37-beta90 (P3) — THE about: WRITE GUARD (the home-blank
                // corpse's LIVE POISON, found this round): the BLANK PARK
                // (goHomeTab) loads about:blank on the tab's KEPT web — and
                // the async page-start landed HERE, writing url=about:blank
                // + isHome=false onto the just-parked HOME tab, right after
                // the park set isHome=true. scheduleSave then PERSISTED the
                // poison (the beta86 parse heal repaired it on the next
                // restart, but the LIVE tab had already gone blank in front
                // of the user). The beta86 http guard protected only the
                // phoenix client; THIS door needed its own. An about: URL
                // is NEVER a navigation in Bolt (no door mints one): it is
                // a park/teardown artifact — the tab keeps its real state.
                boolean parkArtifact = url != null && url.startsWith("about:");
                if (!parkArtifact
                        && !(url != null && url.startsWith("data:")
                        && t.url != null && t.url.startsWith("http"))) {
                    t.url = url;
                }
                // v1.4.19 — a new navigation retires the offline error
                // overlay (and its per-tab marker)
                if (!parkArtifact) {
                    t.errUrl = null;
                    hideErrorOverlay();
                    t.isHome = false;
                }
```

```java
            // v1.4.37-beta90 (P3) — THE about: WRITE GUARD (this door fired
            // on the BLANK PARK's about:blank too — the live poison's
            // SECOND write, and the one that PERSISTED it: the park loads
            // about:blank on the kept web, this callback arrives with it
            // after the park set isHome=true, and the write below flipped
            // the parked HOME tab back into a blank web tab + saved it).
            // An about: URL is a park/teardown artifact — never a route.
            if (url.startsWith("about:")) return;
```

```java
        // v1.4.37-beta90 (P3) — THE DISPLAY-DOOR HEAL (the beta86 parse
        // heal's RUNTIME sibling — the owner's ask: "home tabs restore
        // shortcuts/wallpaper after restart (not about:blank)"): a LIVE
        // tab reading (isHome=false + url empty/about:blank) is not a real
        // browsing tab — a real navigation always carries a page address
        // (the beta86 heal's own law). It is a poison write that escaped
        // (a pre-beta90 save restored into the live list, any residual
        // writer this tree has not met yet). It goes HOME HERE — the
        // shortcuts + the wallpaper come back — and the bounded diag
        // names the survivor so the next field log pins any remaining
        // writer (privacy-safe: no URL, no title — the corpse shape is
        // already the whole story).
        try {
            if (t != null && !t.isHome) {
                String tu = t.url == null ? "" : t.url.trim();
                if (tu.isEmpty() || "about:blank".equals(tu)) {
                    t.isHome = true;
                    t.url = "";
                    try {
                        com.bolt.browser.util.Diag.log(this, "home heal live");
                    } catch (Throwable ignored) {}
                }
            }
        } catch (Throwable ignored) {}
```

### PressFx — the deeper DOWN + the 300 ms linger UP (P4)
```kotlin
                MotionEvent.ACTION_DOWN -> {
                    try {
                        // beta89 P2 — a rapid re-tap cancels the pending
                        // linger restore before the new press lands.
                        val pend = lingers.remove(view)
                        if (pend != null) view.removeCallbacks(pend)
                        view.animate().cancel()
                        val d = Motion.ms(view.context, 150L)
                        // beta90 P4 — THE DEEPER PRESS (the owner's order:
                        // "scale ~0.85 / alpha ~0.5"): unmistakable at a
                        // glance, theme-aware on every skin.
                        if (d > 0L) view.animate().scaleX(0.85f).scaleY(0.85f)
                                .alpha(0.50f).setDuration(d).start()
                        // beta90 P4 — THE BRIEF ACCENT TINT: an ImageView's
                        // glyph flashes the theme accent while pressed. The
                        // ORIGINAL filter is captured ONCE per press-run
                        // (a re-press inside the linger keeps it).
                        if (view is android.widget.ImageView) {
                            try {
                                if (!origTints.containsKey(view)) {
                                    origTints[view] = view.colorFilter
                                }
                                view.setColorFilter(
                                        com.bolt.browser.util.Fx.accent(view.context))
                            } catch (ignored: Throwable) {}
                        }
                    } catch (ignored: Throwable) {}
                    try {
                        if (Prefs.get(view.context).haptics())
                            view.performHapticFeedback(
                                    android.view.HapticFeedbackConstants.KEYBOARD_TAP)
                    } catch (ignored: Throwable) {}
                }
```

```kotlin
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {
                    try {
                        // beta89 P2 — THE LINGER: the pressed state holds
                        // briefly AFTER the finger lifts (clearly longer
                        // than the old 160ms instant restore), then the
                        // spring home. beta90 P4 — the hold grows to ~300ms
                        // (the owner's order: a QUICK tap must register —
                        // the tint + the deepened scale both outlive the
                        // finger). The Motion Off tier snaps at once.
                        val pend = lingers.remove(view)
                        if (pend != null) view.removeCallbacks(pend)
                        val hold = Motion.ms(view.context, 300L)
                        val springBack = Runnable {
                            try {
                                lingers.remove(view)
                                view.animate().cancel()
                                // beta90 P4 — the captured tint returns with
                                // the spring (the brief accent tint ENDS
                                // here, one beat after the finger).
                                if (view is android.widget.ImageView) {
                                    try {
                                        view.setColorFilter(origTints.remove(view))
                                    } catch (ignored: Throwable) {}
                                }
                                val d = Motion.ms(view.context, 260L)
                                if (d <= 0L) {
                                    // the Off tier snaps back with no animator
                                    view.scaleX = 1f; view.scaleY = 1f; view.alpha = 1f
                                } else {
                                    view.animate().scaleX(1f).scaleY(1f).alpha(1f)
                                            .setDuration(d)
                                            .setInterpolator(OvershootInterpolator(1.35f))
                                            .start()
                                }
                            } catch (ignored: Throwable) {}
                        }
                        if (hold <= 0L) {
                            springBack.run()
                        } else {
                            lingers[view] = springBack
                            view.postDelayed(springBack, hold)
                        }
                    } catch (ignored: Throwable) {}
                }
```

### BrowserActivity — pressFxBar's strong door + the Off cancel (P4/P5)
```java
    protected void pressFxBar(final View target, final ImageView icon, final boolean strong) {
        if (target == null) return;
        try {
            if (!target.isClickable() && !target.isLongClickable()) target.setClickable(true);
        } catch (Throwable ignored) {}
        target.setOnTouchListener((v, e) -> {
            switch (e.getActionMasked()) {
                case android.view.MotionEvent.ACTION_DOWN:
                    try {
                        com.bolt.browser.util.Ui.tap(target);
                        // beta90 P4 — a rapid re-tap cancels the pending
                        // restore before the new press lands.
                        Runnable pend = barLingers.remove(target);
                        if (pend != null) target.removeCallbacks(pend);
                        if (icon != null) icon.setColorFilter(Fx.accent(BrowserActivity.this));
                        long din = com.bolt.browser.util.Motion.ms(BrowserActivity.this, 150L);
                        if (din > 0L) target.animate().scaleX(0.85f).scaleY(0.85f)
                                .alpha(0.50f).setDuration(din).start();
                        else { target.setScaleX(0.85f); target.setScaleY(0.85f); target.setAlpha(0.50f); }
                    } catch (Throwable ignored) {}
                    break;
                case android.view.MotionEvent.ACTION_UP:
                case android.view.MotionEvent.ACTION_CANCEL:
                    try {
                        // beta90 P4 — THE LINGER: the deep pressed state + the
                        // accent tint OUTLIVE the finger (300 ms; 400 on the
                        // strong/reload door), then the house spring + the
                        // live glyph tint restore together.
                        Runnable pend = barLingers.remove(target);
                        if (pend != null) target.removeCallbacks(pend);
                        long hold = com.bolt.browser.util.Motion.ms(BrowserActivity.this,
                                strong ? 400L : 300L);
                        Runnable restore = () -> {
                            try {
                                barLingers.remove(target);
                                target.animate().cancel();
                                if (icon != null) icon.setColorFilter(glyphTintOf(icon));
                                long d = com.bolt.browser.util.Motion.ms(BrowserActivity.this, 260L);
                                if (d <= 0L) {
                                    target.setScaleX(1f); target.setScaleY(1f); target.setAlpha(1f);
                                } else {
                                    target.animate().scaleX(1f).scaleY(1f).alpha(1f)
                                            .setDuration(d)
                                            .setInterpolator(new android.view.animation
                                                    .OvershootInterpolator(1.35f)).start();
                                }
                            } catch (Throwable ignored) {}
                        };
                        if (hold <= 0L) {
                            restore.run();
                        } else {
                            barLingers.put(target, restore);
                            target.postDelayed(restore, hold);
                        }
                    } catch (Throwable ignored) {}
                    break;
            }
            return false; // never swallow events; clicks still fire
        });
    }

```

```java
            // v1.4.37-beta90 (P5) — the Off commit ALSO cancels a pending
            // preset-reason reload + the deferred swap chain (Off applies
            // nothing; the beta86 no-parse-after-Off law completed).
            prefs.setAdblock(false);
            try { com.bolt.browser.util.TunnelBlock.apply(this); } catch (Throwable ignored) {}
            try { com.bolt.browser.adblock.FilterEngine
                    .cancelPendingPresetReload(this, "off"); } catch (Throwable ignored) {}
```

### CosmeticDocStart — the arm-scope gate (P5)
```java
    /** v1.4.37-beta90 (P5) — THE ARM-SCOPE GATE (the owner's order: "scope
     *  the UpFiles captcha/wall scriptlet arm to upfilesgo.com ONLY (stop
     *  re-arming on every preset swap for other hosts)"): the wall patch,
     *  the captcha takeover and the native-host scriptlet stand-down are
     *  read from the LIVE upfilesgo.com pages (the AdGuard report + the
     *  Turnstile ladder) — they arm on THAT host only. The rest of the
     *  family keeps the popup door + the net-block witness (they are not
     *  the scriptlet arm), and the sweep's re-arm on a preset swap no
     *  longer re-registers the payloads for upfiles.com / upfiles.app /
     *  falpus.com / fooak.com. */
    public static boolean upfilesFixHost(String base) {
        return "upfilesgo.com".equals(base);
    }

```

### FilterEngine — the true-cache-miss gate + the deferred swap + the Off cancel (P5)
```java
            // v1.4.37-beta90 (P5) — THE TRUE CACHE-MISS GATE (the owner's
            // order: "requestReload only on a true cache-miss (no stray
            // coalesce on cached swaps)"): a preset commit whose tier build
            // IS in the compiled-set cache — the swap declined only because
            // a parse holds the writer — schedules NOTHING here; the
            // DEFERRED SWAP (armed inside tryPresetSwap) serves the tier
            // the moment the writer clears (the in-flight parse's own
            // supersede skip abandons it — the commit's gen bump moved the
            // fp). A true miss (custom tier, missing files, no cached
            // build) posts exactly as before; every other reason is
            // untouched.
            if ("preset".equals(reason) && pillTierCached(app)) {
                try {
                    Diag.log(app, "filters coalesce preset-skip cached");
                } catch (Throwable ignored) {}
                return;
            }
```

```java
            if (parseInFlight) {
                // v1.4.37-beta90 (P5) — a CACHED tier declined by an
                // in-flight parse is NOT a true miss: arm the DEFERRED SWAP
                // (the parse's own supersede skip abandons it — the commit's
                // gen bump moved the fp — and the retry swaps the cached
                // build the moment the writer clears). The commit door's
                // requestReload then reads pillTierCached and skips — never
                // a stray coalesce on a cached swap (the old shape posted a
                // 600 ms reload whose queued load re-parsed a tier whose
                // compiled build already sat in the cache).
                try {
                    Context app0 = c.getApplicationContext();
                    if (pillTierCached(app0)) armSwapRetry(app0);
                } catch (Throwable ignored) {}
                return false;   // a parse holds the containers' writer — the deferred swap / the miss path serve
            }
```

```java
    /** beta90 P5 — THE DEFERRED SWAP CHAIN: one pending retry at a time,
     *  300 ms apart, bounded at 40 ticks (12 s — the shrunk tiers parse in
     *  the 1-2.5 s class; a writer that outlives the bound is the crash
     *  class and the give-up falls back to the honest coalesced parse).
     *  Each tick re-reads the CURRENT preset + master switch: a newer
     *  commit re-targets the swap, an Off commit (which cancels the
     *  chain) or a master-off at tick time drops it silently — Off owns
     *  the state and nothing applies under it. Never takes the load()
     *  monitor (the ANR guard law rides). */
    private static final Runnable swapRetry = new Runnable() {
        @Override public void run() {
            Context app = swapRetryCtx;
            if (app == null) return;
            try {
                if (!Prefs.get(app).adblockEnabled()) return;   // Off owns the state
            } catch (Throwable ignored) { return; }
            if (parseInFlight) {
                if (swapRetryTicks >= 40) {
                    try {
                        Diag.log(app, "preset swap retry giveup");
                    } catch (Throwable ignored) {}
                    postPresetReload(app);   // the honest fallback: the coalesced parse serves
                    return;
                }
                swapRetryTicks++;
                swapRetryH.postDelayed(this, 300L);
                return;
            }
            swapRetryTicks = 0;
            try { tryPresetSwap(app); } catch (Throwable ignored) {}
            // a swap that still declines (the tier fell out of the bound
            // cache mid-chain, the state moved off-pill) ends the chain
            // quietly: the doors own every reload and re-arm on the next
            // commit.
        }
    };

```

```java
    /** beta90 P5 — THE OFF COMMIT'S CANCEL (the beta86 "no parse follows
     *  an Off" law's own completion): a pending PRESET-reason reload (an
     *  earlier miss commit's 600 ms coalesce) must never outlive an Off
     *  commit — the stray reload re-parsed the full tier while the master
     *  sat OFF. The deferred swap chain dies with it (Off owns the
     *  state). Other reasons keep their own parses. The diag names the
     *  kill only when something actually died. */
    public static void cancelPendingPresetReload(Context c, String by) {
        try {
            final Context app = c.getApplicationContext();
            boolean killed = false;
            synchronized (RELOAD_LOCK) {
                if (reloadPending && "preset".equals(reloadReason)) {
                    reloadH.removeCallbacks(reloadRun);
                    reloadPending = false;
                    reloadReason = "";
                    reloadRequests = 0;
                    killed = true;
                }
            }
            try { swapRetryH.removeCallbacks(swapRetry); } catch (Throwable ignored) {}
            if (killed) {
                try {
                    Diag.log(app, "filters coalesce cancelled by=" + by);
                } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
    }

```

## (4) THE PROOF INSTRUMENT

- Rung #183 scripts/test_v1511.py (sections A-F: the notif next/prev +
  the metadata, the container-in-group border, the home-blank kill, the
  press linger-2 with the reload strong door, the arm scoping + the
  true-cache-miss + the Off cancel, the preserved laws + the version +
  the About-stable-only + the probe run) wired into release.sh after
  test_v1510.
- The RED->GREEN instrument scripts/instant_load_probe_beta90.py (RED
  31 on the pristine beta89 worktree / GREEN on the feature tree).

## (5) THE OWNER STEPS (the field read that decides the round)

- THE NOTIF READ: play a YouTube video, background the app, tap the
  notif NEXT — the NEXT VIDEO in the queue starts (the outcome line
  "media skip dir=next via=api"); PREV goes back; the SystemUI
  carousel's own arrows + a BT headset's next key do the same; the
  title + the seekbar total follow the switch (no stale total, no
  stale title, backgrounded included). If a button does nothing, the
  log's "via=none" line names the next corpse.
- THE GROUP READ: put a container tab in a folder — the folder row
  carries the teal rim; open the folder — the member row carries the
  rim + the "· container N" suffix.
- THE HOME READ: press Home on a web tab — the tab STAYS home
  (shortcuts + wallpaper), never a blank page; restart — home tabs
  restore home; any survivor logs "home heal live".
- THE PRESS READ: a quick tap on any bar button leaves a clearly
  visible ~300 ms pressed beat (accent tint + the deep press); the
  reload button's ~400 ms is unmistakable; click + long-press intact
  (reload long-press still hard-reloads).
- THE SWITCH READ: rapid cached switches show ONLY "preset swap
  instant" lines; a commit landing during a parse shows "preset swap
  retry armed" then the instant swap with NO coalesce/reload/skip
  lines between; an Off right after a miss shows "filters coalesce
  cancelled by=off"; a cached commit under a parse shows "filters
  coalesce preset-skip cached" and NO reload.
- THE ARM READ: tabs on upfiles.com-class hosts no longer re-arm the
  wall/captcha payloads on preset swaps — only upfilesgo.com carries
  them (the DevLog's "sj upfiles wall host=" lines only ever name
  upfilesgo.com).

## (6) THE DISAGREEMENTS + THE LOOP'S CATCHES

- THE READING OF "NO STRAY COALESCE": the task book's letter covers
  exactly the two shapes the live tree still had — (a) the cached
  tier declined by an in-flight parse (the beta88 ANR-guard made the
  swap decline; the beta89 cancel could not cover it because no
  pending reload existed yet — the miss path POSTED one); (b) a
  pending preset reload outliving an Off commit. Both closed in the
  engine (the doors keep their pinned shapes byte-identical — the
  beta89-era door pins did NOT need to move, only the B6 decline-shape
  pin + two window pins did, dated).
- THE ARM-SCOPE READING: "the UpFiles captcha/wall scriptlet arm"
  named the wall patch + the captcha takeover + the native-host
  scriptlet stand-down — all re-pointed to upfilesgo.com ONLY. The
  POPUP DOOR + the NET-BLOCK WITNESS kept the family: they are not
  the captcha/wall scriptlet arm, the witness is evidence-only, and
  narrowing the popup door for upfiles.com-class hosts was out of the
  brief's letter (a behavior change for sites the fixes were never
  read from). Flag if the brain wants those narrowed too.
- THE PRESS FAMILY READING: "all bar buttons" carried the house's
  whole press family — pressFxBar (the seven bar buttons) +
  pressFx(3-arg) (the find/TTS buttons) + pressFxTabCell (the count
  square) + PressFx (rows/tiles/icons) + the pill's own beat (the
  beta89 same-beat law extended: 150->300). The one STRONG door is
  reload (400 ms). Motion Off snaps everything (no animator, no hold).
- THE SKIP LAYERING: the mobile m.youtube.com player was NOT guessed
  at — the player-API layer (#movie_player/.html5-video-player/
  ytm-video-player/ytd-player nextVideo/previousVideo) is attempted
  first on every surface, the desktop .ytp-next-button second, and a
  fuzzy aria-label walk was REJECTED deliberately (it could click a
  random "Next" button on an arbitrary site). If the owner's device
  answers via=none on mobile YouTube, the NEXT round adds the mobile
  DOM layer from that evidence — the outcome line exists to name it.
- THE LOOP'S CATCHES (pass 1): the TabsActivity 'g' shadowing corpse
  (the compile leg caught it); the A5/B3 anchor defect in zai's own
  gate (the first .addAction split anchored the screen receiver, not
  the notif builder); the Off-leg comment pushed the era windows past
  their bounds at v1502/v1503/v1509/v1510 (four rungs re-pointed
  dated + the comment trimmed to keep the shapes honest); six more
  era windows broke on the inserts (v1397 1400->2900, v1398
  17800->19200, v1412 2200->3500, v1416 6000->7000 — the v1416 one
  because showTabHistory moved ABOVE showTab in a prior round, so the
  era gate silently rides its 6000 fallback); the sweep's report line
  still named repin_gates_1510 (its own template's remnant). (pass
  2): the missing About-stable-only pin in test_v1511. Passes 3-5
  were clean.
- THE HONEST LIMITS: the display-door heal's "home heal live" diag is
  the next field log's writer-name if ANY poison path survives the
  guards; the deferred swap's give-up bound (12 s) has never been hit
  on any measured parse (the shrunk tiers parse in the 1-2.5 s class)
  — "preset swap retry giveup" names it if a device ever outlives it.

## (7) THE ROADMAP

- The two standing owner decisions (the .so ABI set — 81,572 B; the
  git-history purge at c8cf8a0) + the store-password rotation
  question (the LEGACY password still opens the store; the rotated
  offline value fails keytool — verified again this round).
- THE WARM-CACHE ROUND (the serialized parsed Build restored at cold
  start — the beta88 compiled-set cache the natural halfway house).
- The OfflinePages batch; the next feel reads ride the owner's field
  log (the notif via=none class, the home-heal survivor class, the
  retry-giveup class — each already carries its proving diag).
- MAINTAINER size: the beta86 record moved to the archive this round
  (the live file rides ~60 KB); the next round moves beta87's.
