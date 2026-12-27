#!/usr/bin/env python3
"""build_handback_beta90.py — anchor-slices the beta90 feature regions out
of the LIVE files (never hand-typed — the beta50 law) and composes
HANDBACK.md's seven sections with the slices embedded verbatim.
The publish-trail constants live at the top — the P3 legs verified
them from the finished CI run."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- the publish trail (this round's own verified legs) ----
TRAIL = {
    "source_id": "499898260",
    "releases_id": "499898300",
    "asset_sha": "7fbd8a92b9db37b550be4d031c1def4f691e746de55a1e77fe8717202b864e34",
    "green_run": "52155107281",
    "gate_slice": "189",
    "asset_bytes": "2,875,763",
    "headroom": "124,237",
    "md5": "237d3024db1ccb96eb05b48def1ce3ea",
    "head": "37f31992",
}


def rd(p):
    return open(os.path.join(ROOT, p), encoding="utf8", errors="replace").read()


def slice_between(src, start, end):
    a = src.find(start)
    assert a >= 0, "anchor not found: " + start[:70]
    b = src.find(end, a + len(start))
    assert b > a, "end anchor not found: " + end[:70]
    return src[a:b]


MCS = rd("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
MH = rd("app/src/main/java/com/bolt/browser/media/MediaHook.java")
TA = rd("app/src/main/java/com/bolt/browser/ui/TabsActivity.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
FE = rd("app/src/main/java/com/bolt/browser/adblock/FilterEngine.java")
CDS = rd("app/src/main/java/com/bolt/browser/util/CosmeticDocStart.java")
PFX = rd("app/src/main/java/com/bolt/browser/util/PressFx.kt")
TV = rd("scripts/test_v1511.py")
PRB = rd("scripts/instant_load_probe_beta90.py")

# --- P1 slices ---
s_cmds = slice_between(MCS, "    public static final String CMD = \"cmd\";",
                       "    private static final String ACTION_EVENT")
s_skips = slice_between(MCS, "            // v1.4.37-beta90 (P1) — THE SKIP CALLBACKS",
                        "            @Override public void onStop()")
s_dispatch = slice_between(MCS, "            case CMD_REWIND: sendCmd(\"seek\", -10.0); break;",
                           "            case CMD_CLOSE:")
s_notifbtn = slice_between(MCS, "                .addAction(R.drawable.ic_notif_prev",
                           "                .addAction(R.drawable.ic_notif_close")
s_trackchg = slice_between(MCS, "                        String t = o.optString(\"title\", \"\");",
                           "                        // v1.3.18: artwork from the page report")
s_stalekill = slice_between(MCS, "                        double dur = o.optDouble(\"dur\", 0);\n                        if (dur > 0) durMs = (long) (dur * 1000);",
                            "                        posMs = (long) (o.optDouble(\"pos\", 0) * 1000);")
s_paused = slice_between(MCS, "                        // v1.4.37-beta90 (P1) — the PAUSED half",
                          "                        if (playing) {")
s_skipev = slice_between(MCS, "                } else if (\"skip\".equals(name)) {",
                          "                } else if (\"concealfail\".equals(name)) {")
s_chase = slice_between(MH, "                // v1.4.37-beta90 (P1) — THE METADATA CHASE",
                        "                // v1.3.29 — concealment sentinel state")
s_swline = slice_between(MH, "                // beta90 P1 — a TITLE SWITCH arms the chase",
                          "                + \"var obj={playing:s==='playing'")
s_skipvid = slice_between(MH, "                // v1.4.37-beta90 (P1) — THE NEXT/PREVIOUS VIDEO",
                          "                + \"window.__boltCmd=function(cmd,arg){try{\"")
s_cmdhead = slice_between(MH, "                + \"window.__boltCmd=function(cmd,arg){try{\"",
                          "                + \"var v=mediaTarget();if(!v)return;\"")

# --- P2 slices ---
s_grpr = slice_between(TA, "                    // v1.4.37-beta90 (P2) — THE CONTAINER-IN-GROUP BORDER",
                       "                }\n                // v1.4.37-beta8 (P2): the group row's bottom accent strip")
s_member = slice_between(TA, "                    // v1.4.37-beta90 (P2) — THE MEMBER ROW CARRIES THE",
                          "                }\n            } catch (Throwable ignored) {}")

# --- P3 slices ---
s_park = slice_between(BA, "                // v1.4.37-beta90 (P3) — THE about: WRITE GUARD",
                       "                // v1.4.17 — THE DARK CANVAS FOLLOWS THE NEW DOMAIN")
s_duvh = slice_between(BA, "            // v1.4.37-beta90 (P3) — THE about: WRITE GUARD (this door fired",
                       "            t.url = url;\n            t.isHome = false;")
s_heal = slice_between(BA, "        // v1.4.37-beta90 (P3) — THE DISPLAY-DOOR HEAL",
                       "        // v1.4.37-beta24 (P1) — THE TUNNEL'S FOREGROUND CONTEXT")

# --- P4 slices ---
s_pfxdown = slice_between(PFX, "                MotionEvent.ACTION_DOWN -> {",
                          "                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {")
s_pfxup = slice_between(PFX, "                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> {",
                          "            }\n            false   // OBSERVE ONLY")
s_bar = slice_between(BA, "    protected void pressFxBar(final View target, final ImageView icon, final boolean strong) {",
                      "    protected void pressFx(View target) {")
s_offcancel = slice_between(BA, "            // v1.4.37-beta90 (P5) — the Off commit ALSO cancels a pending",
                            "            return;\n        }")

# --- P5 slices ---
s_fixhost = slice_between(CDS, "    /** v1.4.37-beta90 (P5) — THE ARM-SCOPE GATE",
                          "    /** the wall patch (its own IIFE + its own __boltUp guard")
s_gate = slice_between(FE, "            // v1.4.37-beta90 (P5) — THE TRUE CACHE-MISS GATE",
                       "            synchronized (RELOAD_LOCK) {")
s_decline = slice_between(FE, "            if (parseInFlight) {",
                          "            final Context app = c.getApplicationContext();")
s_retry = slice_between(FE, "    /** beta90 P5 — THE DEFERRED SWAP CHAIN:",
                        "    /** beta90 P5 — arm the one-shot deferred swap")
s_cancel = slice_between(FE, "    /** beta90 P5 — THE OFF COMMIT'S CANCEL",
                          "    /** v1.4.37-beta88 — the singleton-load flag")

H = []
H.append("# HANDBACK.md — v1.4.37-beta90 (the notif next/prev + the container-in-group border + the home-blank kill + the press linger-2 + the arm scoping + the stray-coalesce kill — the brain's review channel)")
H.append("""
THE ROUND (the task book of 2026-12-28, GitHub CI LIVE, Round 3, base
beta89 vc236). THE LOOP LAW ran its full course: pass 1 caught a live
compile corpse (a TabsActivity variable shadow) + four window overflows
at the era rungs; pass 2 caught the missing About-stable-only pin in the
new gate; pass 3-5 were CLEAN — the fresh 189-rung ladder re-ran ALL
GREEN on the final tree before the push. ONE green CI run at the tag;
zero corpse runs this round.

## (1) THE STATE / IDs

- versionCode 237 / "1.4.37-beta90" — THE TENTH GITHUB-BUILT BETA. THE
  GREEN RUN """ + TRAIL["green_run"] + """ at the tag v1.4.37-beta90 = the head
  """ + TRAIL["head"] + """: cert pins FIRST (the keystore file hash + the keytool
  cert + the apksigner cert on the final APK), GATE SLICE [1..""" + TRAIL["gate_slice"] + """] ALL
  GREEN (rung #183 = test_v1511, the run_gates extraction count),
  ROBOLECTRIC TALLY 98/0/0/3 (the exact baseline), the live-version
  guard OK ("live v1.4.36 < releasing v1.4.37-beta90"), the APK
  """ + TRAIL["asset_bytes"] + """ B under the 3,000,000 B law, THE HEADROOM LINE
  """ + TRAIL["headroom"] + """ B, the runner's download-backs OK (md5 """ + TRAIL["md5"] + """ both
  repos), the secret gate CLEAN.
- THE PUBLISH: SOURCE """ + TRAIL["source_id"] + """ then RELEASES """ + TRAIL["releases_id"] + """ (the order
  held), prerelease=true BOTH; the asset Bolt-v1.4.37-beta90.apk sha256
  """ + TRAIL["asset_sha"] + """ IDENTICAL on both repos' download-backs (zai's
  independent download-back — both APKs byte-identical) and the signer
  cert PINNED on the downloaded-back APK (apksigner:
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  EXACT); /latest keeps v1.4.36 on BOTH; main UNMOVED (bolt-browser
  3db44398; the releases repo's own main c87a9d2a).
- THE CHAIN on wip/v1437: c61e0a47 (the beta89 P3 base) -> """ + TRAIL["head"] + """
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
""" + s_cmds + """```

```java
""" + s_skips + """```

### MediaControlService — dispatch + the notif buttons (P1)
```java
""" + s_dispatch + """```

```java
""" + s_notifbtn + """```

### MediaControlService — the track-change marker + the stale-total kill (P1)
```java
""" + s_trackchg + """```

```java
""" + s_stalekill + """```

### MediaControlService — the paused-half adoption + the skip outcome branch (P1)
```java
""" + s_paused + """```

```java
""" + s_skipev + """```

### MediaHook — the bounded metadata chase + the switch marker (P1)
```java
""" + s_chase + """```

```java
""" + s_swline + """```

### MediaHook — skipVideo + __boltCmd's next/prev head (P1)
```java
""" + s_skipvid + """```

```java
""" + s_cmdhead + """```

### TabsActivity — the group row rim + the member row mark (P2)
```java
""" + s_grpr + """```

```java
""" + s_member + """```

### BrowserActivity — the park guard + the visited-history guard + the display heal (P3)
```java
""" + s_park + """```

```java
""" + s_duvh + """```

```java
""" + s_heal + """```

### PressFx — the deeper DOWN + the 300 ms linger UP (P4)
```kotlin
""" + s_pfxdown + """```

```kotlin
""" + s_pfxup + """```

### BrowserActivity — pressFxBar's strong door + the Off cancel (P4/P5)
```java
""" + s_bar + """```

```java
""" + s_offcancel + """```

### CosmeticDocStart — the arm-scope gate (P5)
```java
""" + s_fixhost + """```

### FilterEngine — the true-cache-miss gate + the deferred swap + the Off cancel (P5)
```java
""" + s_gate + """```

```java
""" + s_decline + """```

```java
""" + s_retry + """```

```java
""" + s_cancel + """```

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
""")

out = os.path.join(ROOT, "HANDBACK.md")
open(out, "w", encoding="utf8").write("\n".join(H))
print("HANDBACK.md written:", len("\n".join(H).encode('utf8')), "bytes")
