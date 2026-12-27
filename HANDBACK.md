# HANDBACK.md — v1.4.37-beta85 (the feat->wip true 3-way merge + the
tactile shield slider + the stay-open commit + the stable-only About
array — the brain's review channel)

THE ROUND (the task book of 2026-12-27, resumed from the pushed P0):
the feat/features-fixes side branch (beta99, vc244, the side package)
merged into wip/v1437 as a TRUE 3-WAY MERGE (base b2d13b9e / ours
beta84 vc231 / theirs 97f124e0), hunk-by-hunk per the PER-FILE KEEP
LISTS; P1-P3 rode this session: the tactile slider, the stay-open law,
the PressFx reserve law, the a11y door, the STABLE-ONLY array
retirement, the 232/beta85 pins, rung #178 + the beta85 probe + the
1506 sweep, and the round's records. THE LOOP LAW ran its full course
(the ladder's own differential named the merge corpses; three review
passes before the push).

## (1) THE STATE / IDs

- versionCode 232 / "1.4.37-beta85" — THE FIFTH GITHUB-BUILT BETA, LIVE:
  SOURCE 499211631 + RELEASES 499211669 (prerelease=true BOTH; publish
  order held 05:28:18 / 05:28:21), APK 2,875,763 B (headroom 124,237 B),
  asset sha256 4269288a... identical on both repos' download-backs, the
  cert PINNED on the downloaded-back APK; /latest keeps v1.4.36 on BOTH;
  main UNMOVED at 3db4439. THE GREEN RUN 52061647866 at the tag 34bd2fec
  (rung #178 = test_v1506; the count from the run_gates extraction: 184
  commands; Robolectric 98/0/0/3). THE CORPSE RUN 52059917675 (run 1,
  NOTHING published): the side gate pinned exitSelection private vs the
  protected fix — P2b (34bd2fec) — THE NAMED LESSON: the run_gates FAILED
  tail shows the output's LAST lines; a section-B FAIL hides behind the
  section-C PASS lines in the truncated log. THE SIDE-CHAIN NUMBERING LAW: feat's
  vc244 belongs to com.bolt.browser.side and NEVER constrained the main
  package (the task book's own dec-4 law).
- THE CHAIN on wip/v1437: c9a165b2 (P0b, pushed) -> THIS ROUND's
  commits (P1+P2 the tactile + stay-open + reserves + the retirement +
  the sweep + rung #178; P3 the CHANGELOG + MAINTAINER + this
  handback).
- THE LOCAL EVIDENCE (all on this tree, this session): the FULL ladder
  186 rungs, ZERO real failures — the 7 gradle-cache environmental legs
  fail IDENTICALLY on the pristine beta84 worktree (the honest
  differential; the CI covers them); THE COMPILE LEG (JDK 21 +
  SDK 34 grafted fresh): compileDebugJavaWithJavac + Kotlin BUILD
  SUCCESSFUL — and it caught two corpses the static gates could not
  (below); assembleRelease BUILD SUCCESSFUL, APK 2,875,763 B under the
  3,000,000 B law (HEADROOM 124,237 B; beta84 was 2,906,743 B — the
  array retirement's diet visible in the bytes), the signer cert
  PINNED on the built APK (apksigner verify --print-certs:
  bcd57eb4...8ae4, EXACT); ROBOLECTRIC TALLY tests=98 failures=0
  errors=0 skipped=3 (the exact baseline;
  scripts/v1437b85/robolectric_tally.txt); the changed-area checks
  GREEN (check_js node --check, test_media_hook.js,
  test_element_picker_beta93, beta97/98/99 chaining, the
  test_shield_compat javac leg); the SECRET GATE CLEAN (see section 6
  for its own catch).
- THE PASSWORD CAVEAT RESOLVED (the evidence, not prose): the offline
  file's rotated value FAILED keytool; the OLD value opens the store.
  The keystore FILE SHA-256 matches the pinned 0eadc7c2...edec3948 and
  the CERT matches the invariant BCD57EB4...8AE4 (keytool + apksigner
  on the built APK, both). THE CERT IS THE INVARIANT; the maintainer
  should re-rotate the store password or fix the offline note (the
  roadmap names it).

## (2) THE WORKING EVIDENCE

- THE RED INSTRUMENT: instant_load_probe_beta85 — RED 41 failures on
  the pristine beta84 tree (the tag's code tree 5a7c455b/ca1366ba; the
  transcript scripts/v1437b85/red_merge_tactile_probe.txt — the count
  from the transcript, never prose) / GREEN on this tree.
- THE SWEEP: repin_gates_1506 — 150 files re-pointed 231/1.4.37-beta84
  -> 232/1.4.37-beta85, idempotent (the second run repins 0), the
  F-run family re-pointed onto instant_load_probe_beta85 (the beta84
  probe RETIRES behind it), NO About-index slide (the STABLE-ONLY law:
  beta85 never rides the array), and the sweep FREEZES its
  predecessors (1421..1505) and its own family. THE SWEEP'S NEW SHAPE
  LAW: the "## [NAME]")" CHANGELOG-top form (test_v1505's B2) hides
  from the plain name families — the sweep gained the bracket family
  (the loop caught it when the first run repinned only 149 files).
- THE LADDER'S OWN DRIFT REPAIRS (the standing method): 41 rungs +
  13 probes carried pins the merge + the retirement moved; every one
  re-pointed with a dated note at the named rung (the full list rides
  the round commit messages + MAINTAINER's record). THE MERGE CORPSES
  THE DIFFERENTIAL CAUGHT — fixed in CODE, never by weakening a gate:
  (1) the tm.tabs iteration without the monitor (v1411's thread law);
  (2) the DROPPED container cookie-DB clone (v1460's HttpOnly-wall
  ladder — restored BEFORE the BoltWeb construct); (3) the stock
  AlertDialog popup ask (v1437i's stock-dialog retirement law — the
  house choiceSheet); (4) the LightFx when() non-exhaustive (the
  compile leg's own catch); (5) DownloadsActivity.exitSelection's
  visibility (javac's law); (6) the requestSystemAutofill question —
  the feat side kept the callerless method, so it STAYS (the pins
  re-pointed to the beta86 skip-diag with dated notes).

## (3) THE FEATURE'S VERBATIM CODE (anchor-sliced from the live files — never hand-typed)

### ShieldLevelControl — commit() + performClick + thumbGrow (the ONE commit door, the firmer haptic, the Motion-scaled spring)

```kotlin
    private fun commit() {
        if (level != committed) {
            committed = level
            selectCb?.onSelect(level)
            // beta85 A — THE FIRMER COMMIT HAPTIC: a real change answers
            // with CONFIRM (API 30+) / VIRTUAL_KEY (below) — a weight
            // class above the crossing's CLOCK_TICK, still gated on the
            // haptics pref (the preview stays the light tick).
            if (hapticsOn) performHapticFeedback(
                if (Build.VERSION.SDK_INT >= 30)
                    HapticFeedbackConstants.CONFIRM
                else HapticFeedbackConstants.VIRTUAL_KEY)
        }
    }

    /** beta85 a11y — THE ONE COMMIT DOOR: the UP path and accessibility
     *  activation (TalkBack's double-tap -> performClick) ride the same
     *  commit; super fires TYPE_VIEW_CLICKED and the announce names the
     *  level for the spoken verdict. */
    override fun performClick(): Boolean {
        super.performClick()
        commit()
        try { announceForAccessibility("Block strength " + NAMES[level])
        } catch (_: Throwable) {}
        return true
    }

    /** beta85 A — THE THUMB GROW: 1 -> 1.06, Motion-scaled (the Off tier
     *  snaps — the pill still reads fine at 1.06 with no animator). */
    private fun thumbGrow(to: Float, spring: Boolean) {
        scaleAnim?.cancel()
        scaleAnim = null
        val dur = Motion.ms(context, if (spring) 200L else 120L)
        if (dur <= 0L) {
            pillScale = to
            invalidate()
            return
        }
        val a = ValueAnimator.ofFloat(pillScale, to)
        a.duration = dur
        a.interpolator = if (spring) OvershootInterpolator(2f)
                         else DecelerateInterpolator()
        a.addUpdateListener { an ->
            pillScale = an.animatedValue as Float
            invalidate()
        }
        a.start()
        scaleAnim = a
    }

    private fun tick() {
        if (hapticsOn) performHapticFeedback(HapticFeedbackConstants.CLOCK_TICK)
    }


```

### ShieldLevelControl — the UP path (the thumb springs home; the click + the commit door)

```kotlin
            MotionEvent.ACTION_UP -> {
                if (tracking) {
                    userDetent(detentAt(e.x))
                    parent?.requestDisallowInterceptTouchEvent(false)
                    // beta85 A — the thumb SPRINGS home (Overshoot 2f,
                    // Motion-scaled) as the drag releases
                    thumbGrow(1f, true)
                } else {
                    // a plain TAP: select the tapped segment + commit
                    userDetent(detentAt(e.x))
                }
                // beta85 a11y: the click event + the ONE commit door
                performClick()
                tracking = false
                return true
            }

```

### ShieldLevelControl — the groove highlight + the manual shadow (never setShadowLayer — the HW-rendering corpse named)

```kotlin
        // beta85 A — THE GROOVE HIGHLIGHT: the stroke brightens while the
        // thumb is up (the track reads as the groove the thumb rides)
        strokePaint.color = if (up) {
            if (dark) 0xFF3D444D.toInt() else 0xFFC2CAD3.toInt()
        } else {
            if (dark) 0xFF262A30.toInt() else 0xFFD7DBE2.toInt()
        }
        canvas.drawRoundRect(rect, trackRadius, trackRadius, strokePaint)
        // the sliding active pill — beta85 A: scaled about ITS center while
        // the thumb is up (the grow), with the MANUAL shadow under it (a
        // translucent dark round-rect 1.5dp below — hardware-render safe
        // on every API; never setShadowLayer, which HW canvas ignores for
        // shapes below API 28 — the beta85 lesson)
        val ph = h - 2f * pad
        val sw = segW * pillScale
        val sh = ph * pillScale
        val cx = pad + pillPos * segW + segW / 2f
        if (up) {
            val lift = ((pillScale - 1f) / 0.06f).coerceIn(0f, 1f)
            shadowPaint.color = 0xFF000000.toInt()
            shadowPaint.alpha = (0x55 * lift).toInt().coerceAtLeast(0)
            val dy = Fx.dp(context, 2).toFloat() * lift
            rect2.set(cx - sw / 2f, h / 2f - sh / 2f + dy,
                    cx + sw / 2f, h / 2f + sh / 2f + dy)
            canvas.drawRoundRect(rect2, pillRadius, pillRadius, shadowPaint)
        }
        rect.set(cx - sw / 2f, h / 2f - sh / 2f, cx + sw / 2f, h / 2f + sh / 2f)
        pillPaint.color = pillFill(level, dark)
        canvas.drawRoundRect(rect, pillRadius, pillRadius, pillPaint)

```

### LightningFx.Sfx — THE PER-MODE CACHE (the first-mode-wins corpse dead) + the TICK mode

```kotlin
        private val soundIds =
                java.util.concurrent.ConcurrentHashMap<Mode, Int>()
        private val loading =
                java.util.Collections.newSetFromMap(
                        java.util.concurrent.ConcurrentHashMap<Mode, Boolean>())


```

### LightningFx.Sfx — synthTick (the clean 1180 Hz pip, no noise at detent cadence)

```kotlin
        /** v1.4.37-beta85 (P1-A) — THE SOFT DETENT TICK (the shield
         *  slider's crossing sound): a ~45 ms pure sine pip at 1180 Hz
         *  with a fast exponential decay and NO noise component (the
         *  crackle family's hiss would read as static at detent cadence),
         *  riding the same 0.10 volume + uiSounds gate + ringer law.
         *  Same WAV header shape as the crackle writer above. */
        private fun synthTick(c: Context): File? {
            return try {
                val sr = 22050
                val n = (sr * 0.045).toInt()
                val data = ShortArray(n)
                for (i in 0 until n) {
                    val t = i.toDouble() / (n - 1).toDouble()
                    val env = Math.exp(-9.0 * t) * (1.0 - t)
                    val sine = Math.sin(2.0 * Math.PI * 1180.0 * t * 0.045)
                    data[i] = ((sine * env * 32767.0 * 0.5)
                            .coerceIn(-32767.0, 32767.0)).toInt().toShort()
                }
                val f = File(c.cacheDir, "bolt-tick.wav")
                FileOutputStream(f).use { out ->
                    val total = 36 + data.size * 2
                    val hdr = java.nio.ByteBuffer.allocate(44).order(java.nio.ByteOrder.LITTLE_ENDIAN)
                    hdr.put("RIFF".toByteArray()); hdr.putInt(total)
                    hdr.put("WAVE".toByteArray()); hdr.put("fmt ".toByteArray())
                    hdr.putInt(16); hdr.putShort(1); hdr.putShort(1)
                    hdr.putInt(sr); hdr.putInt(sr * 2); hdr.putShort(2); hdr.putShort(16)
                    hdr.put("data".toByteArray()); hdr.putInt(data.size * 2)
                    out.write(hdr.array())
                    val b = java.nio.ByteBuffer.allocate(data.size * 2)
                        .order(java.nio.ByteOrder.LITTLE_ENDIAN)
                    for (s in data) b.putShort(s)
                    out.write(b.array())
                }
                f
            } catch (_: Throwable) { null }
        }

```

### BrowserActivity — reloadIfLiveKeepSheet (THE STAY-OPEN LAW: byte-identical minus the dismissal)

```java
    /** v1.4.37-beta85 (P1-B) — THE STAY-OPEN RELOAD: byte-identical to
     *  reloadIfLive MINUS the dismissAllOverlays call. The beta8
     *  menuAction law EXEMPTS the shield pill's level commit — the sheet
     *  must stay open while the user watches the new level land (the
     *  master-boundary reload is the beta81 reload-to-apply law; only the
     *  overlay dismissal is excised). The sheet's OWN doors keep their
     *  laws: row taps still close via menuAction, the swipe-dismiss still
     *  dismisses — only the LEVEL COMMIT never closes anything. */
    protected void reloadIfLiveKeepSheet() {
        Tab t = activeTab();
        if (t.web != null && !t.isHome) t.web.reload();
    }


```

### BrowserActivity — the badge crossfade + scale-pop (Motion-scaled)

```java
            // v1.4.37-beta85 (P1-A) — THE BADGE'S LIVE CROSSFADE + SCALE-POP:
            // every user-driven detent change pops the chip (alpha from
            // .35 + scale from 1.10 home with a decelerate, Motion-scaled
            // — the Off tier paints instantly with no animator) and the
            // caption crossfades beside it; the sheet's own paint (the
            // chip fill/text + the caption line) already landed above.
            if (fromUser) {
                long dpop = com.bolt.browser.util.Motion.ms(
                        BrowserActivity.this, 130L);
                if (dpop > 0L) {
                    try {
                        badge.animate().cancel();
                        badge.setAlpha(0.35f);
                        badge.setScaleX(1.10f);
                        badge.setScaleY(1.10f);
                        badge.animate().alpha(1f).scaleX(1f).scaleY(1f)
                                .setDuration(dpop)
                                .setInterpolator(
                                        new android.view.animation.DecelerateInterpolator())
                                .start();
                        caption.animate().cancel();
                        caption.setAlpha(0.35f);
                        caption.animate().alpha(1f).setDuration(dpop)
                                .setInterpolator(
                                        new android.view.animation.DecelerateInterpolator())
                                .start();
                    } catch (Throwable ignored) {}
                }
            }

```

### Tab — the container cookie-DB clone RESTORED before the BoltWeb construct (the v1460 corpse)

```java
            // v1.4.37-beta85 (the merge's drift fix, named by the v1460 rung):
            // the feat side's construction (BoltWeb — the text-selection wrap)
            // had DROPPED the wip beta40 file-level cookie-DB clone (the
            // HttpOnly-wall ladder's leg 2: a fresh container starts with the
            // default profile's cookies, cloned BEFORE the WebView constructs
            // so the profile's Chromium adopts the copied DB at startup).
            // BOTH laws ride now: the clone first, BoltWeb after.
            try {
                int files = cloneDefaultCookieDb(c, name);
                if (files > 0) {
                    com.bolt.browser.util.Diag.log(c, "container clone=db files=" + files);
                }
            } catch (Throwable ignored) {}

```

### strings.xml — the STABLE-ONLY banner (the array's own law)

```xml
    <string-array name="about_changelog"><!-- v1.4.37-beta85 — THE STABLE-ONLY ARRAY RETIREMENT (the owner's P2 law, 2026-12-27): the About array carries ONLY the stable-era history the era rungs pin. The 50 beta entries AND the 13 modern entries above the old pin zone retired to CHANGELOG.md (the full-history home; the About nine-line law renders the newest nine), so the era pin zone [63..73] lands at [0..10] content-identical and the deep tail at [11..26] (27 entries, ~46 KB of string-pool text out of the arsc on top of the beta84 diet's own cut). The About screen shows the newest nine (the nine-line law); the live version chip reads the installed package (the v1.3.95 label law); beta entries live in CHANGELOG.md only. The full history: CHANGELOG.md + the releases page + MAINTAINER-ARCHIVE.md. 
```

## (4) THE PROOF INSTRUMENT

- rung #178 test_v1506, wired in release.sh after test_v1505 (the
  count from the run_gates extraction: 186 commands now), section A
  pins the merge wiring (the interception ORDER law, the single
  picker, the container cookie, the ONE download machine, the WIP
  notif set, the ${applicationId} aliases), section B the tactile +
  stay-open laws, section C the PressFx reserve law, section D the
  STABLE-ONLY shape (27 items, [0..10] content-identical, no beta
  entry, CHANGELOG the home), section E the also-fixes, section F the
  version stamp + the wiring + the RED transcript + the probe.

```python
print("A. THE MERGE WIRING (the keep-list laws)")
si = BA.find("boolean stealth = com.bolt.browser.util.TunnelBlock")
fi = BA.find("FilterEngine.get().fastAllow(url, reqHost,")
need(si != -1 and fi != -1 and si < fi,
     "A1 THE INTERCEPTION ORDER: feat's stealth/UpFiles leg rides FIRST, "
     "then wip's fastAllow consult (the keep-list order law)")
need("upfilesNeedsReal(reqHost)" in BA
     and "ShieldCompat.captchaSeen(base)" in BA,
     "A2 feat's anti-adblock ladder survives (the UpFiles set + the "
     "captcha learning)")
need("protected void startZapPicker()" in BA
     and "window.__boltZap&&window.__boltZap(true)" in BA
     and BA.count("startZapPicker") == 2,
     "A3 THE SINGLE PICKER PATH (feat's picker, one entry, gated)")
need("clickCounterJs() + \"\\n\"" in MH,
     "A4 wip's clickCounterJs rides the core (the beta73 law)")
need("s.id='bolt-adcss'" in MH and "new MutationObserver" in MH
     and "pageCss(location.href)" in MH,
     "A5 feat's first-frame cosmetic door rides (beta97/98)")
need("CookieManager cm = cookieManagerFor(profileId);" in TAB,
     "A6 the container cookie (buildWeb -> cookieManagerFor(profileId))")
need("public boolean fastAllow(" in FE
     and "AD-NETWORK HOST SET IS RETIRED" in FE,
     "A7 the FEAT-start engine + wip fastAllow + the content-integrity law")
need("public void deleteWithFile(long id)" in EN
     and "it.cancelReq = true;" in EN
     and "could not delete " in EN,
     "A8 deleteWithFile + cancel-then-remove + the SAF-failure toast")
need("isSelecting" in DLA and "selBtn + BatchBar.show" in DLJ
     and "RETIRED here" in DLJ,
     "A9 the ONE download selection machine (feat's circles + ONE bar)")
need(".setSmallIcon(R.drawable.ic_notif_bolt)" in MCS
     and ".setSmallIcon(R.drawable.ic_notif_bolt)" in MW
     and "R.drawable.ic_notify_media" not in MCS + MW
     and "R.drawable.ic_ntf_" not in MCS,
     "A10 the WIP notification set (the beta84 law untouched by the merge)")
need("private Bitmap boltLogo()" in MCS
     and ".setLargeIcon(art != null ? art : boltLogo())" in MCS,
     "A11 the large-icon logo fallback")
need("${applicationId}" in MANI,
     "A12 the manifest's ${applicationId} authorities/affinity")
need("ShieldLevelControl.NAMES" in BA
     and 'arrayOf("Off", "Fast", "Balanced", "Strong", "Ultra")' in SLC,
     "A13 the five-stop pill (Off/Fast/Balanced/Strong/Ultra — the merged "
     "preset law)")


```

- instant_load_probe_beta85 (the RED-41-on-pristine-beta84 instrument),
  the STABLE-ONLY section:

```python
print("== D. THE STABLE-ONLY ARRAY RETIREMENT (P2) ==")
m = re.search(r'<string-array name="about_changelog">(.*?)</string-array>',
              STRS, re.S)
arr = re.findall(r"<item>(.*?)</item>", m.group(1), re.S) if m else []
need(len(arr) == 27 and arr[0].startswith("1.4.19|")
     and arr[10].startswith("1.4.9|") and arr[26].startswith("1.3.94|"),
     "D1 the 27-entry STABLE-ONLY array (the era zone [0..10] + the deep "
     "tail [11..26])")
need(not any("|1.4.37-beta" in e for e in arr)
     and not any(e.startswith("1.4.37") for e in arr)
     and not any(e.startswith("1.4.36|") for e in arr),
     "D2 NO beta entry + NO modern entry rides the array (they live in "
     "CHANGELOG.md)")
need("THE STABLE-ONLY ARRAY RETIREMENT" in STRS and "[0..10]" in STRS,
     "D3 the retirement's banner law rides the array head")
need("for (e in entries.take(9))" in AB,
     "D4 the nine-line law rides (the newest nine stables render)")
need("1.4.37-beta84|" not in STRS,
     "D5 the beta84 entry left the array (retired to CHANGELOG.md)")
# D6: the era rungs' pins ride the new zone content-identical
ok = 0
for f in ("test_v141", "test_v1410", "test_v1411", "test_v1412",
          "test_v1413", "test_v1414", "test_v1415", "test_v1416",
          "test_v1417", "test_v1418", "test_v1419", "test_v142",
          "test_v143", "test_v144", "test_v145", "test_v146",
          "test_v148", "test_v149"):
    t = rdx("scripts/%s.py" % f)
    if re.search(r"entries\[(10|[0-9])\]", t):
        ok += 1
need(ok >= 14,
     "D6 the era rungs' pins ride the [0..10] zone (14+ files, "
     "content-identical)")


```

## (5) THE OWNER STEPS (the acceptance reads)

1. Install beta85 OVER beta84 in place (the same cert; the update
   installs clean).
2. THE SLIDER READ — open the Shield sheet, drag the pill: the thumb
   GROWS under the finger with a shadow and SPRINGS home on release;
   the crossing tick stays light, the COMMIT is a firmer tap; the
   badge + caption pop per detent. THE HEADLINE READ: cross the Off
   boundary — the sheet STAYS OPEN (the pre-beta85 corpse closed it);
   the page reloads once and the sheet is still there.
3. THE SOUND READ — turn uiSounds on (Appearance): every detent
   crossing plays a SOFT tick (not the startup crackle — the per-mode
   cache fix means each mode owns its sound now).
4. THE MERGE READ — the element picker (Block elements in the Shield
   sheet; the Blocked elements count row); the download selection
   (long-press a download: check circles + the ONE bar; Remove takes
   the file with the confirm); the captcha/stealth ladder on the
   file-host family; the container tabs (a fresh container carries the
   default profile's cookies — the restored clone).
5. THE ABOUT READ — the About page shows the newest nine STABLE
   entries (no beta wall); the live version chip reads the installed
   package (1.4.37-beta85); the full beta history lives in
   CHANGELOG.md.
6. Export the DevLog after a day of use — the diag lines this round
   rides: "dark engine engine=", the shield detent commits, "element
   zap backstop", "container clone=db files=", "sj captcha probe",
   the app-start line stamps 1.4.37-beta85 vc232.

## (6) THE DISAGREEMENTS WITH THE TASK BOOK + THE LOOP'S CATCHES

DISAGREEMENTS (each with evidence):
1. THE PASSWORD FILE IS STALE. The task book's caveat ("the rotated
   JOqf2sIU... value") names the wrong winner: the OLD value opens
   the store; the rotated one FAILS keytool. The cert fingerprint —
   the true invariant — matches on keytool AND apksigner. Recorded in
   MAINTAINER's round record; the maintainer decides the re-rotation.
2. THE requestSystemAutofill REMOVAL, REVERSED. The first pass retired
   the callerless method as merge drift; v1455/v1456 pin its SHAPE
   and the feat side kept it — R8 strips the callerless body anyway,
   so the method STAYS with the beta86 skip-diag answering at pwfocus
   (the pins re-pointed, the note tells the truth). Removing shipped
   code a rung pins would have been the blind fix the laws forbid.
3. THE ARRAY-ENTRY PIN MIGRATION WAS BIGGER THAN THE BOOK NAMED. The
   task named the 18 era pins; the ladder named 41 rungs + 13 probes
   (the beta-ENTRY order pins, the re-point-note pins, the story
   pins, the probes' version legs). All re-pointed onto CHANGELOG.md
   with dated notes — the standing method, not a shortcut.
4. THE sweep's BRACKET SHAPE. The book's sweep model had no case for
   the "## [NAME]")" CHANGELOG-top form; the first 1506 run repinned
   one file less than it should. The loop caught it; the family is in
   the sweep now.
5. THE FEAT GATES' CHANGELOG PINS, HONESTLY RETIRED. beta97/98/99's
   About-entry pins cannot ride the main CHANGELOG (the side chain
   never published there); the re-point pins the ABSENCE + the
   beta85 section instead — an honest retirement, not a fake home.

THE LOOP'S CATCHES (three passes; each pass's finds):
- PASS 1 (the whole-diff review): the merged autofill note carried a
  text splice ("maybeAutoFillPw) The method"); the retired array kept
  27 stale slide comments (beta-era markers naming retired entries);
  the shadow rect used the pill's unscaled height under the scaled
  thumb (geometry fixed to the scaled bounds).
- PASS 2 (the compile leg — the gates' blind spot named honestly):
  the LightFx when() non-exhaustive over the grown Mode enum (TICK
  added, the visual path never runs it -> Mode.TICK -> 0L); the
  DownloadsActivity override visibility (private vs the base's
  protected — javac's law).
- PASS 3 (the secret scan's own catch): test_v1505's C7 pin carried
  the legacy password LITERAL in a list — the R1 rule flags any
  tracked file matching the offline value; re-pointed to the SHAPE
  check (no store-password assignment line in either file). NO
  tracked file carries any literal now.
- THE LADDER'S CATCHES (before any push, the standing method): the
  six merge corpses (section 2) + the 54-file pin migration.

## (7) THE ROADMAP

- THE BETA85 FIELD READ (section 5's list; the slider + stay-open
  reads are the headline).
- THE STORE-PASSWORD ROTATION QUESTION (the offline file vs the
  store; the maintainer decides — the cert is the invariant).
- THE TWO STANDING OWNER DECISIONS (unchanged): the .so ABI set
  (81,572 B) + the git-history purge at c8cf8a0.
- THE ELEMENT PICKER HANDOFF CLOSED (the picker rides the main chain
  now; the GPT/feat branch is fully merged — the side chain's own
  gates ride the ladder with dated re-points).
- THE NEXT SIZE LEVER (honest): the array retirement shipped; the
  remaining named diet is the .so set (owner-scoped) — no other safe
  diet exists on this tree.
- The OfflinePages batch stays the named candidate round.
