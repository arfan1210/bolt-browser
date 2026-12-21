# HANDBACK.md — v1.4.37-beta60 (the brain's review channel)

ONE COHERENT BUNDLE (the brain's beta60 brief, MAINTAINER 5cff0f8; the
owner's 12-21 16:43 beta59 log: "many sites have an aggressive white
border issue around many elements in dark mode now"; "the websites with
forced dark still don't show any signs of grey to separate places or
give a depth perception"; "the playstore dark mode does not stick many
times"; chess.com GOOD — kept native). THE ROOTS, all three confirmed
live from the owner's own log: (a) the beta59 SHADOW-DAMPING blanket
painted rgba(255,255,255,.24) on EVERY element — on dark-pre-invert
surfaces the white blend lightened the edge strip pre-invert and
post-invert that strip is a LIGHT ring on the dark ground = the white
border (the beta59 own-goal, the round's #1 regression); (b) k=0.9 maps
white -> #0D — the floor still reads BLACK to the eye, the ladder steps
too subtle to see (the depth the owner asked for stays invisible); (c)
the Play Store's own theme alternates during the SPA load and settles
LIGHT — the beta59 flip-hold kept the sheet OFF over the settling-light
page (the owner's log: theme-watch isDarkNow=1 reads -> settle-strip ->
flip-hold (single) isDarkNow=0 -> the page light with no sheet = the
not-sticking corpse).

## (1) VERSION / IDs

PUBLISHED (v1.4.37-beta60, 2026-12-21): SOURCE release id 491164343 +
RELEASES release id 491164517, prerelease=true BOTH (verified live via
the API after the publish); /latest stays v1.4.36 on BOTH (the live
verify lines in the release output + the independent API read-back);
main UNMOVED f60b4f0 (ls-remote verified after the publish). APK
2,648,532 B (the 3,000,000 B law), md5 5381325949b3f9ef6452782d94bde8c8,
cert bcd57eb4...8ae4 — keytool-verified FIRST with the LEGACY store
password (the rotated offline value stale the SIXTH round running; the
cert fingerprint is the invariant and it matched), apksigner-verified on
the staged artifact, BOTH download-backs anonymous + md5-matched, and
vc207/1.4.37-beta60 read back from INSIDE the APK (aapt). release.sh
exit 0 end-to-end — a FOUR-INVOCATION resumed chain (the stage stamp:
gates -> smoke -> build -> tag -> stage -> pubsrc -> pubrel), every phase
ran EXACTLY once, the deaths all sandbox-recipe-shaped (below §6). THE
TAG v1.4.37-beta60 pushed at the wip head 578f2ac BEFORE the release
creation (ls-remote verified: the tag = the P2 head, not main, not the
handback commit-to-be). THE LADDER: 151 rungs, ALL GREEN (the honest
count — see §6 item 1: the brain's "#121" and beta59's "#120" were
miscalculations; run_gates.py extracts the gates LIVE from release.sh
and the stray phase-close line had blinded it — the corpse is fixed
this round).

THE CHAIN: 3dd7098 (THE CHANGELOG FIRST — the standing law) + d24ebad
(P1 the fix: MediaHook's shadow retirement + grey floor + the
BrowserActivity force-pin; the compile leg green BEFORE the push) +
578f2ac (P2 the infra: rung #151 + the probe + beta60_edits + the
standing sweep + the stray-stamp corpse fix + the version pins + the
About entry) + this handback commit.

## (2) THE DIAGNOSIS VERIFIED AGAINST THE LIVE TREE

THE BRAIN'S THREE ROOTS — ALL CONFIRMED live, from the owner's own log:
the white-border regression names the beta59 blanket (the only
box-shadow change in beta59; the ring model below proves the mechanism
numerically — the blended edge strip post-invert sits 0x97 above the
#0D ground); the invisible-depth names the k=0.9 floor (#0D reads
black — the grey ask needs a floor the eye READS as grey); the
Play Store chain names the flip-hold over a settling-light page (the
exact 'dark settle-strip play.google.com isDarkNow=1' -> 'dark
flip-hold play.google.com isDarkNow=0 (single)' sequence in the owner's
own 16:44:52-16:44:55 log). THE FIX is the three-law bundle: (1) the
shadow blanket RETIRED to box-shadow:none on the same family (depth
rides the grey ladder, never added shadows — the Via model); (2) the
grey floor k=0.8 + the EXACT counter 1.25 (white -> #1A, #F5 -> #22,
#E8 -> #2C, black -> #E6; 0.8 x 1.25 = 1.0000 — no rounding class this
round); (3) the built-in FORCE-DARK PIN for play.google.com (exact-host,
never the google.com base; the user toggle outranks it) across every
strip door. All three landed as briefed with the named trades (§6 items
4-5).

## (3) THE VERBATIM FINAL CODE (extracted from the live file by anchor slicing)

### 3a. MediaHook — the grey-floor root (the beta60 comment + the F flip)

        // v1.4.37-beta60 — THE GREY FLOOR (the brain's beta60 brief,
        // MAINTAINER 5cff0f8; the owner's 12-21 16:43 beta59 log: the
        // forced-dark sites "still don't show any signs of grey to
        // separate places or give a depth perception" — the k=0.9 floor
        // (#0D) reads BLACK to the eye, the ladder steps too subtle).
        // THE LAW: k=0.8 — white -> #1A (a floor the eye READS as grey),
        // #F5 -> #22, #E8 -> #2C (the elevation ladder), black -> #E6;
        // the counter flips WITH it: 1.25 — and this time the
        // composition is EXACT (0.8 x 1.25 = 1.0000; 1.25 = 1/0.8 with
        // no rounding class). Every F site and every F^-1 counter below
        // (root/MC/manual+directives vs media/DK/IF/fullscreen/darkFix/
        // CFLIP) flipped TOGETHER per the exact-counter law. The owner's
        // eye tunes k from here (0.75 pushes white -> #20).
        return "html{filter:invert(1) hue-rotate(180deg) contrast(0.8)!important;}"
                + "img,video,picture,canvas,svg,iframe,embed,object,[role=\"img\"],"
                + "[style*=\"background-image:url(\"],[style*=\"background-image: url(\"],.__boltNI"
                + "{filter:contrast(1.25) hue-rotate(-180deg) invert(1)!important;}"
                + ".__boltDK{filter:contrast(1.25) hue-rotate(-180deg) invert(1)!important;}"

### 3b. MediaHook — the shadow retirement (the beta60 comment + the rule)

                // v1.4.37-beta60 — THE SHADOW RETIREMENT (the brain's
                // beta60 brief; the owner's 12-21 16:43 beta59 log: "many
                // sites have an aggressive white border issue around many
                // elements in dark mode now" — the NEW beta59
                // regression). THE CORPSE: the beta59 damping blanket
                // painted a WHITE 0.24-alpha shadow on EVERY element — on
                // dark-pre-invert surfaces (buttons/badges/dark headers
                // on light sites) the white blend LIGHTENS the edge strip
                // pre-invert, and post-invert that strip is a LIGHT RING
                // on the dark ground = the aggressive white border. THE
                // LAW: box-shadow:NONE on the SAME family — the site
                // shadow is REMOVED, not re-tinted: the depth SYSTEM is
                // the grey ladder above (k=0.8: the #1A floor + the
                // #22/#2C steps), a bolt-added shadow adds NOTHING the
                // ladder does not already carry (the Via model: depth
                // from the ladder, never from added shadows). The element
                // list mirrors the old damping family (media excluded —
                // the counters own those). !important beats the site's
                // own shadows; the two :not(#__) bumpers keep the (0,2,
                // 0,11) class so it also beats a single-class !important
                // shadow; the autofill -webkit-box-shadow inset fills are
                // a DIFFERENT property lane and keep their own
                // higher-class rules; the true-color clones escape the
                // root filter, so the TC subtree's exemption rule below
                // keeps any blanket off an unfiltered clone.
                + "html body *:not(#__):not(#__):not(img):not(video)"
                + ":not(picture):not(canvas):not(svg):not(iframe)"
                + ":not(embed):not(object)"
                + "{box-shadow:none!important;}"
                + ".__boltTC *:not(#__):not(#__){box-shadow:none!important;}"

### 3c. BrowserActivity — the pin policy helper (beside the hysteresis ledger)

    // v1.4.37-beta60 — THE BUILT-IN FORCE-DARK PIN (the brain's beta60
    // brief, MAINTAINER 5cff0f8; the owner's 12-21 16:43 beta59 log:
    // "the playstore dark mode does not stick many times" — the store's
    // own theme is UNSTABLE: it alternates light/dark during the SPA
    // load and settles LIGHT, so every binary force/strip verdict
    // juggles or strands the sheet off a light page — the beta59
    // hysteresis held the strip while the store painted light = the
    // not-sticking corpse). THE LAW: play.google.com is PINNED to
    // FORCE-dark — ALWAYS invert, NEVER strip, never seed-native: the
    // seed gate seeds it EVERY document (reason=force-pin — a stale
    // native-dark verdict from an earlier round never stops the seed);
    // the commit door reads its verdict as LIGHT whatever the
    // memory/disk layers say; the light branch skips the observer +
    // the 300/800/1500 watch probes (a watch strips on a dark read —
    // the pin never strips); the settle force-forces UNCONDITIONALLY
    // (a dark read at the settle is the store's own flicker UNDER the
    // seeded sheet — the named trade, the '(pinned)' diag line); every
    // strip leg is guarded (the darkInvertNow late-flip holds with
    // the 'dark force-pin-hold' line, the SPA re-decide forces, the
    // toggle/sweep doors force-apply, the watch probe carries a
    // belt-and-braces return). chess.com and every other host ride the
    // beta59 laws byte-identically (the brief's own carve-out: chess
    // stays native). EXACT-HOST: play.google.com only, never the
    // google.com base (the google color guard); the user's site dark
    // toggle still OUTRANKS the pin (the OFF clear at the commit door
    // runs before any pin leg — the pin is a verdict policy, not a
    // toggle override).
    private final java.util.HashSet<String> darkPinLogged =
            new java.util.HashSet<>();

    private boolean darkPinnedForce(String host) {
        try {
            return "play.google.com".equals(host == null ? ""
                    : host.trim().toLowerCase(java.util.Locale.ROOT));
        } catch (Throwable t) {
            return false;
        }
    }

### 3d. BrowserActivity — the commit-door pin read (the stale native-dark verdict never reaches the strip legs)

            if (cached != null) {
                // v1.4.37-beta60 — THE PIN READ: a pinned host's verdict
                // reads LIGHT whatever the memory/disk layers say (a
                // stale native-dark write from an earlier round must
                // never reach the settle-strip/heal legs — the light
                // branch below is the pin's only path).
                if (cached.booleanValue() && darkPinnedForce(host)) {
                    cached = Boolean.FALSE;
                }
                com.bolt.browser.util.Diag.log(getApplicationContext(),
                        "dark commit-pass " + host + " (cache "
                                + (cached ? "native-dark" : "light") + ")");

### 3e. BrowserActivity — the light branch's pin leg (the watch skip + the pinned settle)

                    final WebView lw = view;
                    final String lhost = host, lck = ck;
                    final boolean lpin = darkPinnedForce(lhost);
                    if (lpin) {
                        // v1.4.37-beta60 — THE PIN'S WATCH SKIP: the
                        // observer + the 300/800/1500 probes STRIP on a
                        // dark read — a pinned host never strips, so the
                        // watch never arms for it (the store's own dark
                        // flickers UNDER the seeded sheet are the named
                        // trade; the settle below re-asserts the sheet
                        // unconditionally).
                        try {
                            if (darkPinLogged.add(lhost)) {
                                com.bolt.browser.util.Diag.log(
                                        getApplicationContext(),
                                        "dark force-pin " + lhost
                                                + " (built-in — no watch)");
                            }
                        } catch (Throwable ignored) {}
                    } else {
                        try {
                            view.evaluateJavascript(MediaHook.darkWatchJs(), null);
                        } catch (Throwable ignored) {}
                        com.bolt.browser.util.Diag.log(getApplicationContext(),
                                "dark watch-arm " + lhost + " (300/800/1500)");
                        darkThemeWatchProbe(lw, lhost, lck, 300);
                        darkThemeWatchProbe(lw, lhost, lck, 800);
                        darkThemeWatchProbe(lw, lhost, lck, 1500);
                    }
                    com.bolt.browser.util.Diag.log(getApplicationContext(),
                            "dark settle-armed " + lhost + " (500ms)");
                    ui.postDelayed(() -> {
                        try {
                            ...
                            lw.evaluateJavascript(MediaHook.darkIsNowJs(), rr -> {
                                try {
                                    boolean paintDark = "1".equals(
                                            rr == null ? "0" : rr.replace("\"", ""));
                                    if (lpin) {
                                        // v1.4.37-beta60 — THE PIN'S SETTLE:
                                        // ALWAYS invert, NEVER strip — the
                                        // paint read (dark = the store's own
                                        // theme flicker UNDER the seeded
                                        // sheet; light = the steady state)
                                        // rides the DIAG line, the DECISION
                                        // is the policy: darkInvertNow
                                        // re-asserts the sheet + the walk
                                        // (idempotent — the same-id sheet
                                        // replace; the seed-guard's rare
                                        // dark-doc-start skip heals HERE).
                                        // The 2.5 s heal backstop is retired
                                        // for the pin (no strip exists to
                                        // heal back from); the late-flip's
                                        // own pin guard inside darkInvertNow
                                        // holds a later dark landing.
                                        darkReadHyst(lck, paintDark);
                                        darkInvertNow(lw, lhost);
                                        com.bolt.browser.util.Diag.log(
                                                getApplicationContext(),
                                                "dark settle-force " + lhost
                                                        + " (pinned) isDarkNow="
                                                        + (paintDark ? 1 : 0));
                                        logDarkVp(lw, "dark settle-force " + lhost
                                                + " (pinned)");
                                    } else if (paintDark) {
                                        ...the beta59 settle-strip leg
                                        unchanged (strip + BOTH stores
                                        + the heal backstop)...
                                    } else {
                                        ...the beta59 settle-force leg
                                        unchanged (darkInvertNow + the
                                        '(paint light)' line)...
                                    }

### 3f. BrowserActivity — the late-flip's pin guard (inside darkInvertNow's 2.5 s re-probe)

                    w.evaluateJavascript(MediaHook.darkIsNowJs(), res2 -> {
                        try {
                            if ("1".equals(
                                    res2 == null ? "0" : res2.replace("\"", ""))) {
                                // v1.4.37-beta60 — THE PIN'S LATE LEG: a
                                // pinned host's own dark landing mid-load
                                // must NEVER strip the sheet (the unstable
                                // theme is exactly what the pin ignores —
                                // the store's dark flicker UNDER the sheet
                                // is the named trade; the read rides the
                                // diag line below, the sheet HOLDS).
                                if (darkPinnedForce(host)) {
                                    logDarkVp(w, "dark force-pin-hold " + host
                                            + " isDarkNow=1");
                                } else {
                                    ...the beta59 late-flip leg unchanged
                                    (strip + the TRUE verdict write)...
                                }
                            } else {
                                ...the beta59 force-hold leg unchanged...
                            }
                            ...the audit/census/autopsy/tcpix read-backs
                            ride unchanged after the decision...

### 3g. BrowserActivity — the seed gate's pin arm (every pinned document seeds)

                    // v1.4.37-beta60 — THE PIN'S SEED ARM: a pinned host
                    // seeds EVERY document (its verdict is LIGHT by
                    // policy — a stale native-dark write from an earlier
                    // round must never stop the seed; the reason names
                    // the policy in the diag).
                    if (dkCached == null || !dkCached || darkPinnedForce(host)) {
                        ...the preseed rides as before...
                                    String seedReason = darkPinnedForce(host)
                                            ? "force-pin"
                                            : (dkCached == null
                                            ? (siteDarkOverride(host)
                                            ? "override" : "unknown")
                                            : "cache-light");

### 3h. BrowserActivity — the four remaining guarded doors (verbatim guard lines)

        ...the SPA re-decide:  if (nativeDark && darkPinnedForce(sHost)) {
                                   nativeDark = false; }
        ...the no-cache commit probe:  if (nativeDark && darkPinnedForce(host)) {
                                   nativeDark = false; }
        ...the toggle/sweep doors (darkApplyOrHold):  if (nowDark && darkPinnedForce(host)) {
                                   nowDark = false; }
        ...the watch probe (belt-and-braces):  if (darkPinnedForce(rhost)) return;

## (4) THE RED->GREEN PROBE OUTPUT (dark_depth_probe_beta60.py)

### 4a. On the pristine beta59 worktree (the tag v1.4.37-beta59) — RED (24 failures, the honest read)

  FAIL: the policy helper lives (exact-host play.google.com)
  FAIL: the light branch reads the pin at its arm
  FAIL: the pin's no-watch arm carries the 'dark force-pin' line
  FAIL: the pinned settle force-forces unconditionally (the '(pinned)' line + the read rides the ledger)
  FAIL: the commit-door cached read is pinned LIGHT (the settle-strip/heal legs unreachable)
  FAIL: the SPA re-decide honors the pin (no spa-native strip)
  FAIL: the no-cache commit probe honors the pin (force whatever the paint)
  FAIL: the manual doors (toggle/sweep) honor the pin (force-apply, no native-apply)
  FAIL: the watch probe carries the belt-and-braces pin guard
  FAIL: the seed gate seeds EVERY pinned document (reason=force-pin)
  FAIL: the pin's own dedupe ledger rides beside the verdict cache
  FAIL: playstore PINNED: ... inverted=False decisions=[strip@300,strip@500,strip@800,strip@1500,flip-hold@3000] (the beta59 juggle chain ends sheet-off over a light page)
  FAIL: the emitted sheet carries box-shadow:none on the family (the blanket retired)
  FAIL: no white-alpha shadow literal anywhere in the emitted sheet
  FAIL: the live root filter pins k=0.8 (read from the emitted sheet: 0.9)
  FAIL: white -> #1A dark-GREY ... [got #0D0D0D]
  FAIL: #F5 -> #22 ... [got #161616]
  FAIL: #E8 -> #2C ... [got #212121]
  FAIL: black -> #E6 light-grey ... [got #F2F2F2]
  FAIL: the F^-1 counters ride contrast(1.25) ...
  FAIL: the F restores (the MC family + the fix directives) ride the new F
  FAIL: the CFLIP own-counter signature matches the new F^-1 (the walk guard)
  FAIL: the old 0.9/1.1111 pair is fully retired from the EMITTED sheets
  (24 failures total — every one names a beta59 corpse the round kills;
  the RED evidence rides scripts/v1437c/red_v1437c_evidence.txt)

### 4b. On the beta60 tree — GREEN

A. THE PIN POLICY: the helper + every guarded door detected live (the
    commit read, the light-branch arm, the pinned settle, the late leg,
    the SPA/no-cache/toggle/watch guards, the seed arm) + the frozen
    beta59 laws (the watch-arm + the 300/800/1500 probes + the
    settle-strip/settle-force legs + the 3 flip-hold lines + the
    hysteresis ledger) all intact.
B. THE DOOR SIM (the REAL darkIsNowJs verdict against breakpoint
  paints):
  ok:   chess (theme@400) REGRESSION: the settle strips (the beta59 law) —
       inverted=False decisions=[strip@500,strip@800,strip@1500] DOUBLE-INVERT 400->450
  ok:   still-light site REGRESSION: forces at the settle —
       inverted=True decisions=[force@500,hold@3000]
  ok:   playstore PINNED: the store ends SHEET-ON whatever its theme paints
       (force@500 + the late hold; never a strip) — inverted=True
       decisions=[force@500,hold@3000] (the store's own dark flicker
       under the seeded sheet = the bounded DOUBLE-INVERT 0->2450, the
       named trade — the brief's own call: consistency over the
       transient)
  ok:   unstable host (settle dark, heal light) REGRESSION: the heal
       flip-HOLDS (the beta59 juggle kill) — inverted=False
       decisions=[strip@500,flip-hold@3000]
C. THE WHITE-RING MODEL: the beta59 blended edge strip post-invert
   sits 0x97 above the ground (the aggressive light ring — the
   corpse the eye saw); under the none rule there is NO strip at all
   and the dark-bg element still reads as a LIGHT chip on the dark
   ground (delta 0xB0 — the visibility the eye needs).
D. THE GREY-FLOOR MODEL: white -> #1A1A1A; #F5 -> #222222 (the
   brief's #21 is the int-truncation hair; round() lands #22); #E8 ->
   #2C2C2C; black -> #E6-class; the composition 0.8 x 1.25 = 1.0000
   EXACT; the F^-1 counters ride 1.25 in the EMITTED sheet (>=5
   sites); the F restores ride 0.8; the CFLIP signature follows; the
   old pair fully retired from the emitted sheets.
E. THE FROZEN GUARDS: the TC exemption + the autofill lanes + the
   preseed/TC-reader/verdict/watch methods byte-untouched; the
   observer byte-untouched (the pin skips ARMING it, never edits it).

dark_depth_probe_beta60: ALL GREEN (/home/z/my-project/bolt-browser)
(the GREEN evidence rides scripts/v1437c/green_v1437c_evidence.txt)

## (5) THE ACCEPTANCE + THE PROVING DIAG LINES (the owner's device read)

THE ACCEPTANCE (the eye): no white borders/masks anywhere in
forced-dark (the blanket is gone — nothing adds a shadow but the
site's own, which the !important none removes); the forced-dark
surfaces read dark-GREY with a VISIBLE floor (#1A-class) + elevation
steps (#22/#2C) — not near-black; the Play Store is dark EVERY
observation (the sheet never lifts — its own flickers ride UNDER the
sheet); chess.com keeps its own native dark exactly as beta59; google
colour + the frozen set unchanged.

THE PROVING LINES (DevLog -> export -> the brain):

- play.google.com, any visit (the pin's signature set):
  'dark seed host=play.google.com reason=force-pin' (every session,
  the seed rides EVERY document) -> 'dark commit-pass play.google.com
  (cache light)' (the pin read — whatever the disk said) -> 'dark
  force-pin play.google.com (built-in — no watch)' (the arm leg —
  note the ABSENCE of 'dark watch-arm' + 'dark theme-watch' lines for
  the store: the watch never arms) -> 'dark settle-armed
  play.google.com (500ms)' -> 'dark settle-force play.google.com
  (pinned) isDarkNow=<0|1>' (THE PIN LINE — the read rides even when
  the decision is policy; isDarkNow=1 names a store flicker UNDER the
  sheet, the named trade) -> 'dark force-hold play.google.com
  isDarkNow=0' (the late leg holds the sheet) OR 'dark force-pin-hold
  play.google.com isDarkNow=1' (a store dark landing mid-load — the
  sheet holds, NEVER a 'dark late-flip' line for the store). THE
  CORPSE SIGNATURES THAT MUST BE GONE: 'dark settle-strip
  play.google.com', 'dark theme-watch play.google.com', 'dark
  late-flip play.google.com', 'dark flip-hold play.google.com' (the
  strip/hysteresis machinery never rides the pinned host).
- the white-border kill (any forced-dark page with dark-pre-invert
  elements — buttons/badges/dark headers): the census/audit lines
  unchanged (the walk untouched); the VISUAL is the proof (no light
  ring at element edges — the ring was the beta59 blanket, retired).
- the grey floor (any forced-dark page): white surfaces read #1A-class
  (not #0D), the elevation steps #22/#2C survive, black text -> #E6 —
  the eye's line; the fidelity probe's loss table now models the
  deeper k<1 clamp (white round-trips #FFFFFF -> #E6E6E5 through the
  counter path — the named trade in §6 item 4).
- chess.com (the frozen regression): the beta59 signature unchanged
  (watch-arm -> settle-strip/theme-watch -> the native dark).
- google: 'dark icons ... tcb>=1 tcf=0' + the autopsy preserved=...cp
  lines unchanged (the TC arm frozen; the counter values ride the new
  k under the exact-inverse law).

## (6) THE DISAGREEMENTS + THE UNFORESEEN (on the record)

1. THE RUNG NUMBER (the round's own #1 disagreement, with evidence):
   the brief said "Gate test_v1480 rung #121"; beta59's handback said
   "rung #120". THE TRUTH: run_gates.py extracts the gate commands
   LIVE from release.sh between the phase open and the FIRST phase
   close — the count is 151 (v1479=#150, v1480=#151). The beta59
   "#120" claim rode a BLIND ladder: beta59's e25676d wired
   test_v1479 AFTER the phase-close line, so the extraction NEVER
   included it (a stray 'mark gates' corpse — THE ROUND'S OWN
   PRE-PASS FIND, §6 item 2); release.sh itself still RAN the gate
   (the else-branch executes past the stray call), so beta59 shipped
   honest gates + a dishonest ladder count. THE FIX here: the stray
   line died; ONE phase close ends the gates after v1480; the ladder
   now sees all 151. The brain's number was a miscalculation carried
   forward — every future brief should count from the extraction, not
   the prose.
2. THE STRAY PHASE-CLOSE CORPSE (the pre-pass's own find, the round's
   #2 unforeseen): found while wiring v1480 — the first pass's ladder
   run count (149, ending at test_v1478) did not match the new gate's
   expected position. The corpse: beta59's wiring landed inside the
   gates block but AFTER 'mark gates'. Removed the stray line; the
   wiring comment in release.sh carries the dated note.
3. THE ENV SPLIT (the recycle's own shape, 2026-12-21): the fresh
   sandbox resolved python3 to the VENV for the ladder (the tool-shell
   PATH) but to /bin/python3 inside release.sh (whose PATH starts at
   /bin) — the probe deps (cryptography, playwright, Pillow, numpy)
   existed only in the venv, so release.sh died three times on import
   errors (the v1.4.36 post-release's own recycle class). FIXED by
   installing the same set system-wide (playwright PINNED to 1.57.0 to
   match the cached chromium-1200 browser — 1.66.1 wanted build 1260
   which the cache lacks). LESSON: the probe deps are part of the
   toolchain recipe now — setup_toolchain.sh should install them for
   BOTH pythons (queued for the diagnostics round).
4. THE DEEPER-CLAMP TRADE (named honestly, the fidelity table's dated
   re-point): under k=0.8 the counter 1.25 EXPANDS harder than
   beta59's 1.1111 — the white round-trip through the counter path
   now clips to #E6E6E5-class (was #F2F2F2 under k=0.9) and the
   saturated colors drift one step further (#D93025 -> #AD5045; the
   measured tc control MATCHES the model — cross-verified). The TC
   clones (the top layer) remain the lossless path; the counters carry
   photos/inline media. If the eye hates it: k closer to 1, or the
   counter clamp special-case (the queued follow-up class from beta59
   §6.3, still open).
5. THE DOUBLE-DARK-UNDER-SHEET TRADE (the pin's own named cost): while
   the store paints its own dark flicker UNDER the seeded sheet, the
   visible page reads LIGHT-grey for that window (the sim bounds it:
   the store's own settle at 2500 ends it; typical flickers are
   sub-second). The brief chose consistency over the transient
   ("consistent dark despite its unstable own theme") — the hands
   implemented it as briefed; if the owner's eye reports the
   light-grey window as a flash, the next-round option is a
   playstore-only SETTLE-HOLD (hold the sheet off while its paint
   reads dark, force the moment it reads light) — the exact juggle
   class the pin was built to kill, so it is NOT recommended without
   the owner's ask.
6. THE RE-POINT WOUNDS (the beta59 §6.5 classes REBORN, both caught
   by the second ladder pass): (a) the re-point script appended dated
   comments INSIDE string literals in EIGHT gates (the pins searched
   MediaHook for the gate's own comment text — the beta59 6.5(a)
   class); (b) one note line landed at column 0 inside an indented
   block in the beta57 verdict probe (an IndentationError — the
   6.5(b) class). Both repaired + the settle-force count first
   mis-pinned 5 (the honest count is 6 — the '(pinned)' settle adds
   the Diag + the logDarkVp PAIR, matching the per-leg shapes of the
   standing count). LESSON (repeated): the re-point scripts should be
   pair-reviewed against the count semantics BEFORE the second ladder
   pass — the second pass always catches them, but each wound costs a
   full ladder run.
7. THE THREE-PASS LADDER (the beta58 lesson, honestly told): pass one
   surfaced 111 failures (the standing version-pin class — the sweep
   handled 154 of them — + the live-value literals); pass two surfaced
   3 (the seg-window class + the seed-reason pin + one verdict-probe
   count); pass three: ALL GREEN 151/151. The seg-window class is now
   a named standing cost of any code insertion near the late-flip
   block (the v1465/v1466 windows widened 10000->11000 with dated
   notes).
8. THE CERT/KEYTOOL TRAIL: keytool -list verified the pinned cert
   BEFORE signing (the SHA-256
   BCD57EB42CA770A340F78AD64B56999D6238F88AB194CC8C787EE46082938AE4
   — the invariant), with the LEGACY store password (the rotated
   offline value stale the SIXTH round running); apksigner verified
   the staged artifact before the publish (bcd57eb4...8ae4 read back
   independently here); /latest + prerelease re-verified in the release
   output AND by the independent API read-back after the publish.

## (7) THE ROADMAP (queued — DO NOT TAKE in the next round)

beta61 = the TC icon scroll/lay-out sync (the standing queue); beta62
= speed; beta63 = the element-picker; the diagnostics round = the
version-stamp fix + the MAINTAINER compression (the <60KB law) + the
sweep-docstring mangle cleanup + the pre-push secret check as a HARD
GATE in the hands' own flow (the beta58 §6 lesson) + the
version-chain debt cleanup (the accumulated 'beta59-beta59' doubles
in the gate messages — this round's sweep left them untouched by
design) + the toolchain recipe's python-deps set for BOTH pythons
(§6.3 here). THE EYE'S TUNING LIST for beta61 consideration: k
(0.75 pushes white to #20 — the floor grows another step), the
deeper counter clamp trade (§6.4), the pin's double-dark window
(§6.5), the playstore-only settle-hold option (§6.5, NOT recommended
without the owner's ask). Blur stays DROPPED (the owner).
