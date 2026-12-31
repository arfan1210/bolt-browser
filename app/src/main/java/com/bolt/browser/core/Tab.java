package com.bolt.browser.core;

import android.content.Context;
import android.content.MutableContextWrapper;
import android.content.res.Configuration;
import android.graphics.Bitmap;
import android.os.Bundle;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.CookieManager;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import com.bolt.browser.util.Fx;
import com.bolt.browser.util.PasskeyCompat;
import com.bolt.browser.util.Prefs;
import com.bolt.browser.util.WebAuthnHelper;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.File;

/** One browser tab: WebView wrapper + meta. */
public class Tab {
    public WebView web;
    public View homeView;      // native new-tab page (only for home tabs)
    public String url = "";
    public String title = "";
    public Bitmap snap;
    public long groupId = 0;   // 0 = ungrouped
    public boolean isHome = true;
    public boolean loading;
    public boolean boostable;  // media chain routable
    /** v1.4.37-beta67 (T3) — THE PER-TAB NET TALLY (the 0/0 corpse's fix):
     *  the beta66 counters were ACTIVITY-GLOBAL — any concurrent tab's
     *  onPageStarted reset them, so a rapid-switch session (the owner's own
     *  test pattern) read blocked=0 allowed=0 on every page: each page's
     *  finish was preceded by the NEXT page's start, zeroing the shared
     *  counters between the subresource counts and the read. THE FIX: the
     *  counters live HERE, on the tab the requests belong to (keyed by the
     *  view's own tab, reset at the tab's own onPageStarted, counted at
     *  the tab's own verdict sites, read at the tab's own finish) —
     *  concurrent tabs can never stomp each other, by construction
     *  rather than by locking. IO thread mutates under the monitor, UI
     *  thread reads at finish — the dedicated final Object is the one
     *  lock (never the Tab itself: the activity's tabs list monitor owns
     *  that). The counters die WITH the tab (no leak — the per-tab tally
     *  no-leak guard rides the probe). */
    public int netBlocked = 0;
    public int netAllowed = 0;
    public final Object netTallyMon = new Object();
    // v1.4.37-beta68 (T1) — THE UX-NAV TIMELINE FIELDS (the real-impact
    // measurement round; ADDITIVE diag only — nothing here gates any
    // decision). Per-tab, per-document: uxTapAt is the attributed
    // trigger instant (tap/link/typed/restore; the start instant when
    // unattributed), uxStartAt/uxCommitAt/uxFinishAt the WebView
    // callback instants, uxDarkAt the LAST dark mutation for the
    // document, uxDarkFam/uxSeenA/uxSeenS/uxFlashes the reversal
    // counter's own state (a mutation re-entering an already-seen
    // family is one flash — the apply->strip->apply the owner named),
    // uxEmitted the once-per-document emit guard. netIntercepts/
    // netMain/netSub (T2) are the RAW shouldInterceptRequest counters —
    // counted at the method ENTRY (every invocation, before any early
    // return), reset at the tab's own start, read at its own finish.
    // The IO thread mutates the consult counters under the same
    // netTallyMon the verdict counters ride; the UX fields touch only
    // the UI thread (the dark decisions and JS callbacks all land there).
    public long uxTapAt = 0L;
    public int uxSrc = 0;                  // 0 none, 1 tap, 2 link, 3 typed, 4 restore
    public long uxStartAt = 0L;
    public long uxCommitAt = 0L;
    public long uxFinishAt = 0L;
    public long uxDarkAt = 0L;
    public int uxDarkFam = 0;            // 0 none, 1 apply family, 2 strip family
    public boolean uxSeenA = false, uxSeenS = false;
    public int uxFlashes = 0;
    public int uxEmitted = 0;
    /** v1.4.37-beta70 (T1) — THE INSTANT-LOAD BAR: the instant the
     *  loading indicator COMPLETED for this document (0 = pending);
     *  the usable-point poll (uxPollBar) writes it once per document
     *  and the progress-100 / finish paths defer their visual hide
     *  while it is pending (the Via-instant lever: the bar is done at
     *  usable, the background-resource tail rides on unloaded). */
    public long uxBarAt = 0L;

    /** v1.4.37-beta75 (T2) — THE REDIRECT-BAR CONSOLIDATION's own flag:
     *  this document is a REDIRECT HOP of the previous one on this tab
     *  (the www->m / auth chain — the same logical navigation: no user
     *  DOWN between the hops, the same base domain or an auth-shaped URL,
     *  within the chain window of the previous hop's start-or-commit).
     *  The visual loading bar does not RE-show for the hop (ONE bar per
     *  user tap — the owner's "a lot of sites' loading bar occurs twice;
     *  I count after the 2nd"); the per-hop measurement lines (ux nav /
     *  load bar) stay honest — only the visual consolidates. */
    public boolean uxBarHop = false;

    public int netIntercepts = 0, netMain = 0, netSub = 0;
    // v1.4.37-beta73 (T2) — THE FINISH-PHASE BREAKDOWN FIELDS (the
    // Dhakatribune variance band): uxPaintAt is the first frame after
    // the commit (the ONE Choreographer frame callback at
    // onPageCommitVisible — the firstPaint proxy; the renderer's own
    // paint API is unreachable from Java on API 29, the stamp names its
    // own proxy honestly; once per document), uxTailAt the ad-tail
    // settle instant, uxTailBase the intercept count at the finish (the
    // tail's own size base), uxTailSeen the last poll's count (the
    // quiet comparator), uxTailPending the one-watcher-per-tab guard.
    // Reset at the tab's own onPageStarted with the ux family.
    public long uxPaintAt = 0L;
    public long uxTailAt = 0L;
    public int uxTailBase = 0, uxTailSeen = 0;
    public boolean uxTailPending = false;
    // v1.4.37-beta74 (T2) — THE TAIL-REQUEST BREAKDOWN's own ring: the
    // bounded 128-entry verdict-consult log ("base|type|verdict|atMs",
    // base domains only — the no-secret-diag law) under netTallyMon;
    // recorded at noteNetTally (the ONE chokepoint every verdict site
    // rides), reset with the document beside the counters, read by the
    // settle watcher's breakdown at the tail's settle. The bound keeps
    // a pathological tail honest (the oldest entries evict; the phases
    // line's tailReq stays the full count).
    public final java.util.ArrayDeque<String> netTailRing =
            new java.util.ArrayDeque<>();

    /** runtime-only: this tab's page last reported media PLAYING. Per-tab truth —
     *  the activity aggregates across tabs; the old single global flag took the
     *  LAST report from ANY tab, so with 2+ tabs it flickered false every second
     *  (paused tabs also report) and caused wake-lock / service-stop churn. */
    public boolean mediaPlaying;
    /** v1.3.16: this tab's page reported a LOADED media element (playing OR
     *  paused with a real duration). A merely-paused media tab is still the
     *  media-notification owner and must stay resumable from the notification:
     *  BrowserActivity.onPause() must NOT call web.onPause() on it (a frozen
     *  renderer swallows every later __boltCmd('play') — the "notification play
     *  does nothing after pause → re-enter → leave" bug). Cleared when the page
     *  reports 'none' (no/ended media) or the WebView is destroyed. */
    public boolean holdsMedia;
    /** v1.3.27: last reported playback position of this tab's media element
     *  (seconds, from the page bridge's state/time beats). Used ONLY by the
     *  persistence path: a playing YouTube watch URL is saved with
     *  &t=<sec>s so a killed session restores approximately where the video
     *  was — the difference between "music resumed" and "sat on YouTube
     *  home with no video selected". */
    public double mediaPosSec;
    /** v1.3.19: renderer-crash loop guard. A page that keeps killing the
     *  renderer must not be auto-reloaded forever (official Managing WebView
     *  guidance) — after 2 crashes in 30 s the next rebuild shows the crash
     *  notice instead of reloading the same page again. */
    public long lastRenderCrashAt = 0;
    public int renderCrashCount = 0;
    public boolean renderCrashHold = false;
    /** v1.3.87 — download-repair pair: when a download leaves the WebView
     *  stranded on the (blank) download URL — the GitHub releases pattern
     *  — dlUrl is that URL and dlFromUrl the real page it came from.
     *  BrowserActivity.repairDownloadPage() arms both BEFORE the blank can
     *  arrive, so a save racing the repair persists the real page
     *  (TabManager.resumeUrl swaps the copy). v1.3.88: the pair IS
     *  serialized while the tab is actually stranded (toJson gates on
     *  url==dlUrl) — a process death mid-download restores the real page
     *  via the TabManager constructor's swap. */
    public String dlUrl;
    public String dlFromUrl;
    /** v1.4.37-beta2 (P9) — THE SPAWNED-CHILD LAW: this tab was spawned
     *  DIRECTLY with a link or download (the external VIEW door, the
     *  long-press "open in new tab" sheet, the popup new-tab child, a
     *  download-spawned tab). spawnedWithUrl carries the url the tab was
     *  born with; openerTid the tid of the tab that spawned it (0 =
     *  none/opener unknown). ONLY such children ride the Back-closes-to-
     * parent law (goBack: when the only remaining back entry is the
     * child's own home/blank or the dead download entry, Back CLOSES the
     * child and activates the opener) — tabs the user created blank
     * themselves keep today's semantics, per the maintainer's scope.
     * Both persist in tabs.json (a process death must not orphan the
     * relationship). */
    public long openerTid = 0L;
    public boolean spawnedWithUrl = false;
    /** v1.4.37-beta34 (P6) — THE CONTAINER LAW (the field: "I would like
     *  to be able to open different accounts in different tabs… account A
     *  in one and B in other"): 0 = the default profile (the ordinary
     *  cookie jar every tab shares); N > 0 = this tab lives in CONTAINER
     *  N — its own WebView PROFILE with its own cookie jar, storage and
     *  cache, so two tabs on the same site carry two INDEPENDENT logins.
     *  Persisted ("pid") — the profile itself is persistent in the
     *  WebView's data dir, so a container tab keeps its logins across
     *  restarts. Only meaningful when the WebView supports MULTI_PROFILE
     *  (Chromium 135+; a 0 on an unsupported build degrades to the
     *  default jar honestly — buildWeb ignores it then). */
    public int profileId = 0;
    /** v1.4.37-beta104 (A1/A2) — the container's PERSISTENT profile name
     *  ("bolt-cv2-<slot>-<gen>"), persisted as "cpn". The tab re-attaches
     *  this exact profile when restored / switched between workspaces, so
     *  closing and reopening a container keeps its own account and a
     *  workspace switch can never swap two containers' jars. */
    public String containerProfile = null;
    /** v1.3.31 — epoch ms when the tab was created ("sort by newest opened").
     *  Persisted; sessions restored from old saves carry 0 and fall back to
     *  list-position order as the final tiebreaker. */
    public long createdAt = 0L;
    /** v1.3.31 — epoch ms when the tab last became the active/shown tab
     *  ("sort by last visited"). Updated by showTab + tabs-grid taps;
     *  persisted; 0 for legacy saves. */
    public long lastVisitedAt = 0L;
    /** v1.3.100 — THE AUTH-CHAIN UA HOLD (the qwen-connect corpse: "in
     *  qwen coder website, the browser looks like refreshes when I try to
     *  connect my github. I am unable to connect my github to qwen
     *  coder"). An OAuth/SSO round-trip is a CROSS-SITE redirect chain that
     *  starts and ends on the relying party (qwen.ai -> github.com ->
     *  qwen.ai/callback?code=...), and the per-site UA decision fired at
     *  EVERY hop: github.com carries no desktop pref, so the v1.3.98 heal
     *  flipped the WebView UA to mobile the moment the chain left qwen —
     *  then flipped it back to desktop when the callback committed — and a
     *  mid-flight UA write makes Chromium reload the in-flight/committed
     *  page, re-requesting the SINGLE-USE authorization code (the visible
     *  "refresh"; the second exchange dies, the connect fails). Chrome
     *  evaluates the per-site UA PER REQUEST and never reloads; a WebView
     *  has ONE UA per view, so the round-trip must ride ONE stable UA —
     *  the one the relying party's page already carried when the flow left
     *  it (which IS that site's own pref: the page was committed under
     *  it). The hold covers the IdP's base domain + the RP's base domain
     *  from the authorize hop until the response lands (or 10 minutes, or
     *  a navigation to a third domain — whichever comes first). UI-thread
     *  only (every caller is a WebView callback). */
    public String authHoldIdp = null;
    public String authHoldRp = null;
    public long authHoldAt = 0L;
    /** v1.3.100 — the auth-chain hold TTL: an OAuth dance takes under two
     *  minutes; ten covers a slow login typing round-trip and still lapses
     *  long before a stuck hold could confuse a later session. */
    static final long AUTH_HOLD_MS = 10L * 60L * 1000L;
    // v1.3.38 TAB SLEEP: the renderer is destroyed but the tab survives
    // (url + scroll position + thumbnail); showTab rebuilds + reloads, and
    // BoltClient.onPageFinished hands the reading position back (TabSleep).
    public boolean sleeping = false;
    public int sleepScrollY = 0;
    /**
     * v1.4.35 — THE LOADING FLAG (the reload-button law): true from the
     * tab's onPageStarted until its onPageFinished / progress 100 — the
     * toolbar's reload button reads it to render the X (stop) icon and to
     * turn the tap into web.stopLoading() while a load is in flight.
     * Java-side state only, never persisted; reset by every navigation.
     */
    public boolean loadingNow = false;
    /** v1.4.21 — BACK-HISTORY SURVIVAL (the TabSleep corpse: "back history
     *  lost after tab/app switch"). sleep() destroyed the WebView keeping
     *  only sleepScrollY; the rebuilt view loaded t.url with an EMPTY
     *  back/forward list, so Back fell out of the tab to the home screen —
     *  and the device's trimMemory level=15 on every app switch made every
     *  background tab sleep constantly. sleepState is the WebView's own
     *  saveState() Bundle captured at destroy time (the WARM path: same
     *  process, same provider, restoreState is exact — it restores the
     *  back/forward list AND the current item AND the scroll). */
    public Bundle sleepState = null;
    /** v1.4.21 — the COLD path: the same Bundle parcel-marshalled to
     *  Base64 and persisted in tabs.json ("hist"), capped at
     *  HIST_BLOB_CAP chars (a fat history degrades to loadUrl, never to a
     *  fat tabs.json — the downloads.json lesson). A blob written by an
     *  older WebView provider makes restoreState return null and the tab
     *  falls back to t.url exactly as before. Runtime-only in incognito
     *  (TabManager.save never persists incognito tabs). */
    /** v1.4.37-beta21 (P4, serial audit) — volatile: the launch-staging
     *  bolt-hist-fill thread writes this while the main thread may read
     *  it (TabManager's restore); without the publish the fill could
     *  stay invisible and a restored tab silently lost its back-history. */
    public volatile String histBlob = null;
    /** v1.4.21 — the persistence cap for one tab's history blob. 128 KB
     *  of Base64 covers deep histories (dozens of entries ≈ a few KB
     *  compressed); beyond it the tab keeps today's behavior. */
    // v1.4.37-beta106 (P1.5): the owner's cap — histBlob <= 64 KB per tab
    // (was 128 KB; the total-per-session cap lives in TabManager.HIST_TOTAL_CAP)
    static final int HIST_BLOB_CAP = 65536;
    /** v1.3.40 — TAB SEARCH BY PAGE CONTENT (round-4 #7): a transient slice
     *  of the page's visible text (≤4000 chars, captured in onPageFinished).
     *  Deliberately NOT persisted — it is a search aid, not history; and it
     *  is NEVER captured in incognito (no page text leaves the private
     *  session's memory). */
    public String pageText = "";

    /** v1.4.17 — THE DARK-PASS RUN TOKEN (the white-flash fix): the web-dark
     *  decision chain (probe -> ask -> invert) now runs at onPageCommitVisible
     *  — the earliest moment the document exists — instead of waiting for
     *  onPageFinished, so a light site under the dark-web engine no longer
     *  paints white for the whole subresource tail. This field holds the URL
     *  the chain last ran FOR on this tab; onPageFinished re-runs the chain
     *  only when its URL differs (the backstop for a commit that never
     *  fired), because a second unguarded run would probe the ALREADY
     *  INVERTED page, read it as "painted dark", and clear Bolt's own
     *  inversion — the probe cannot tell site-dark from bolt-dark. UI-thread
     *  only (every caller is a WebView callback). */
    public String darkPassUrl = null;

    /** v1.4.8 — THE TAB ID (the empty-group anchor law): a stable identity
     *  for a tab ROW, distinct from every other live tab and stable across
     *  restarts (persisted as "tid"). createdAt cannot serve (a restore
     *  loop stamps many tabs in the same millisecond — the same collision
     *  that once birthed duplicate group ids); the id comes from a
     *  process-wide monotonic sequence seeded past every restored tid
     *  (TabManager bumps it after loading), so it never repeats. The
     *  follow-order render keys rows by it ("t<tid>" in a group's
     *  ap/an anchor pair). */
    public long tid = 0L;

    /** v1.4.19 — THE OFFLINE-ERROR MARKER: non-null while this tab's last
     *  load FAILED and the native error overlay is its face (the overlay
     *  is per-activity, so switching back to the tab re-shows it; any new
     * navigation clears it). Never persisted — it is view state, not data. */
    public volatile String errUrl = null;
    /** the monotonic tid sequence — max(now, last+1) keeps it increasing
     *  even when the wall clock stutters; TabManager bumps it past every
     *  restored tid at load so a fresh tab can never collide with a
     *  restored one. */
    private static final java.util.concurrent.atomic.AtomicLong TID_SEQ =
            new java.util.concurrent.atomic.AtomicLong(0L);

    public Tab() {
        createdAt = System.currentTimeMillis();
        tid = TID_SEQ.updateAndGet(v -> Math.max(v + 1, System.currentTimeMillis()));
    }

    /** v1.4.8 — after restoring persisted tabs, lift the tid sequence past
     *  the highest restored id so a new tab can never reuse a restored
     *  tab's identity (an anchor must never point at the wrong row). */
    public static void bumpTidSeq(long restoredMax) {
        TID_SEQ.updateAndGet(v -> Math.max(v, restoredMax));
    }

    /** v1.4.21 — capture the WebView's navigation state for survival.
     *  Call on EVERY path that destroys (or is about to lose) a tab's
     *  WebView, BEFORE the destroy (a destroyed view cannot save). Also
     *  refreshes histBlob so the next tabs.json write carries a FRESH
     *  history (the save path calls this for awake tabs too — main thread
     *  only). Never throws; an empty capture (dead renderer, unloaded
     *  view) keeps whatever older state the tab already holds. */
    public void saveHist(WebView w) {
        if (w == null) return;
        try {
            Bundle st = new Bundle();
            w.saveState(st);
            if (st.isEmpty()) return;
            sleepState = st;
            String blob = histToBlob(st);
            if (blob != null) histBlob = blob;
        } catch (Throwable ignored) {}
    }

    /** v1.4.21 — restore the captured state into a FRESH WebView (the
     *  rebuild half of the survival law). Returns true when the
     *  back/forward list came back (the current item navigates itself —
     *  do NOT loadUrl on top); false = fall back to loadUrl(t.url). The
     *  warm Bundle is preferred; a cold start rebuilds it from histBlob.
     *  v1.4.24 — THE URL GUARD (the stale-snapshot corpse: "old page
     *  resurrects on new navigation"): restoreState() itself succeeds
     *  with whatever page the snapshot held — if that page is NOT the
     *  tab's current t.url, the snapshot is STALE (an explicit new
     *  navigation moved the tab on; saveHist's snapshot never caught up)
     *  and restoring it would resurrect the old page on top of the new
     *  one. On a mismatch return false so the caller falls through to
     *  loadUrl(t.url); a genuinely slept tab's snapshot always carries
     *  exactly t.url as its current item, so the survival feature keeps
     *  working untouched. */
    public boolean restoreHist(WebView w) {
        if (w == null) return false;
        try {
            Bundle st = sleepState != null ? sleepState : blobToHist(histBlob);
            if (st == null) return false;
            android.webkit.WebBackForwardList l = w.restoreState(st);
            if (l == null || l.getSize() == 0) return false;
            try {
                String cur = l.getCurrentItem() != null ? l.getCurrentItem().getUrl() : null;
                if (cur == null || url == null || url.isEmpty() || !cur.equals(url)) {
                    return false;   // stale snapshot — the NEW url must load
                }
            } catch (Throwable ignored) {}
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.24 — retire every held navigation snapshot. Called on every
     *  EXPLICIT new navigation that sets a new t.url (loadInTab — the
     *  funnel for the omnibox GO, home search, direct-URL, suggestion and
     *  bang doors) BEFORE the load: a snapshot left over from an older
     *  page must never outrank the navigation the user just asked for.
     *  Sleeping/waking is unaffected — a tab that merely went to the
     *  background never passes through here. */
    public void clearHist() {
        sleepState = null;
        histBlob = null;
    }

    /** v1.4.21 — the number of back/forward entries a restore would bring
     *  back (0 when nothing is held). The Diag line on the rebuild path
     *  names the door that actually opened. */
    public int histSize() {
        try {
            if (sleepState != null) return 1;   // opaque Bundle — non-empty counts
        } catch (Throwable ignored) {}
        return histBlob == null ? 0 : 1;
    }

    /** v1.4.21 — Bundle -> Base64 parcel blob (null when empty/oversize).
     *  The blob is opaque to us — WebView's own versioned serialization,
     *  the same bytes the system round-trips for instance-state saves
     *  across process death. The cap is on the BASE64 STRING (the thing
     *  tabs.json carries): raw bytes are pre-capped at 3/4 of it. */
    public static String histToBlob(Bundle st) {
        if (st == null) return null;
        try {
            android.os.Parcel p = android.os.Parcel.obtain();
            try {
                st.writeToParcel(p, 0);
                byte[] raw = p.marshall();
                if (raw == null || raw.length == 0) return null;
                if (raw.length > (HIST_BLOB_CAP * 3) / 4) return null;   // the cap law
                return android.util.Base64.encodeToString(raw, android.util.Base64.NO_WRAP);
            } finally {
                p.recycle();
            }
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.21 — Base64 parcel blob -> Bundle (null when undecodable —
     *  a stale/mismatched blob degrades to loadUrl, never to a crash). */
    public static Bundle blobToHist(String blob) {
        if (blob == null || blob.isEmpty() || blob.length() > HIST_BLOB_CAP) return null;
        try {
            byte[] raw = android.util.Base64.decode(blob, android.util.Base64.NO_WRAP);
            android.os.Parcel p = android.os.Parcel.obtain();
            try {
                p.unmarshall(raw, 0, raw.length);
                p.setDataPosition(0);
                Bundle b = new Bundle();
                b.readFromParcel(p);
                return b.isEmpty() ? null : b;
            } finally {
                p.recycle();
            }
        } catch (Throwable t) {
            return null;
        }
    }

    public WebView buildWeb(Context c, WebViewClient vc, WebChromeClient cc,
                            Object jsBridge, boolean incognito) {
        if (web != null) return web;
        // v1.4.37-beta35 (P4/P8) — THE SCHEME-TRUTH LAW (the field: "the
        // dark text on dark background issue in light mode shows only when
        // bolt is in dark mode (the browser itself, not the website)" +
        // "there is a mismatch or clash between site dark/light mode and
        // browser dark/light mode and they are not communicating
        // effectively"). THE ROOT (the beta35-era corpse, RETIRED by the
        // beta36 decouple): the browser skin's dark state used to drive
        // webDark() — and
        // v1.4.37-beta38 (P1) — THE COMMENT TRUTH (this comment block's own
        // stale line said "webDark() == isDark() when no explicit toggle"
        // and fed the beta38 brain's "resolvedSiteDark still follows the
        // skin" read): webDark() is DECOUPLED since beta36 (unset reads
        // LIGHT, never the skin) and resolvedSiteDark() reads the SAME
        // decoupled expression the canvas pass reads (per-site override
        // else webDark — Tab:451 and the resolver below are ONE truth).
        // Verified live this round, no behavior change; the real corpse
        // was the READBACK's stub poisoning (MediaHook lightAuditJs now
        // reads through the __boltMM original). The beta35-era chain:
        // the darkSchemeJs stub then told the site's JS that
        // prefers-color-scheme: dark — but the RENDERER'S CSS @media half
        // still read LIGHT (the context config never carried the night
        // bit): a TORN page — JS-dark + CSS-light — the exact dark-text-on-
        // dark-background residue on TDS. THE LAW: the WebView is BORN with
        // the tab's RESOLVED site-dark state in its context configuration
        // (uiMode NIGHT when dark-for-this-host), so the site's CSS @media,
        // its JS matchMedia AND Bolt's engine all read ONE truth: a
        // native-dark site darkens itself coherently (its own colors, the
        // engine's probe honors it, no inversion, no residue); a
        // site-light override stays fully light. The scheme is read at
        // CONSTRUCTION (the config-change door is the only live re-read and
        // it needs an OS event) — the resolution lands on every buildWeb
        // (new tab, restore, container) and the darkSchemeJs stub stays as
        // the SELF-ARMING FALLBACK: its own guard disarms it the moment the
        // renderer truly reads dark (the stub only ever answers when the
        // construction scheme could not be armed).
        boolean schemeDark = resolvedSiteDark(c, url);
        // v1.4.37-beta41 (P1) — THE ARM LINE (was beta40's "theme
        // commit" echo: its renderer= was the same expression as dark=,
        // so it could never disagree with the construction line — the
        // leak's own detector was blind). The build-time decision keeps
        // its record as "theme arm" (what THIS build armed, the born bit);
        // the REAL renderer read at commit rides BrowserActivity's
        // page-finish door as "theme commit host= dark= renderer= stub=" —
        // the __boltMM probe, the same expression the lightresidue line
        // reads — so a construction line (webview= door=construct scheme=
        // renderer=) that DISAGREES with the commit line finally names the
        // leak (a pooled spare or a base-swap flip between the decision
        // and the landing).
        try {
            com.bolt.browser.util.Diag.log(c, "theme arm host="
                    + com.bolt.browser.util.Fx.hostOf(url == null ? "" : url)
                    + " dark=" + (schemeDark ? 1 : 0)
                    + " renderer=" + (schemeDark ? 1 : 0));
        } catch (Throwable ignored) {}
        // v1.4.37-beta34 (P6) — THE CONTAINER BRANCH: a container tab's
        // WebView is BORN into its own profile (its own cookie jar — the
        // account-isolation ask). It can never ride the prewarm pool (the
        // spare is a default-profile view); ProfileStore is feature-gated
        // and an unsupported WebView (or a failed creation) degrades
        // honestly to the default-jar path — the tab still browses.
        // v1.4.37-beta35 (P4/P8): the container carries the scheme too.
        WebView w = null;
        // v1.4.37-beta100 (P1) — THE OWNER'S LAW RESTORED: a container tab
        // is an ISOLATED cookie jar (different accounts on the same site
        // in parallel — beta99's shared default jar violated the feature).
        // EVERY container (copy AND fresh) is born into its own profile;
        // a Copy-of-main is SEEDED once at creation by the file clone
        // inside createContainerWeb, then evolves independently.
        // v1.4.37-beta104 (A1/A2): resolve the tab's persistent profile name
        // and register it for this build before the container branch runs.
        if (profileId > 0) {
            if (containerProfile == null
                    || !containerProfile.startsWith(CONTAINER_PROFILE_PREFIX)) {
                containerProfile = containerProfileName(c, profileId);
            }
            if (containerProfile != null) {
                synchronized (CONTAINER_PROFILE_NAMES) {
                    CONTAINER_PROFILE_NAMES.put(profileId, containerProfile);
                }
            }
        }
        if (profileId > 0 && !incognito && containerProfilesSupported(c)) {
            w = createContainerWeb(c, profileId, schemeDark);
        }
        if (w == null) {
        // v1.4.13 — THE PRE-WARM TAKE: pull BoltApp's spare WebView when the
        // pool still holds one (its MutableContextWrapper swaps to THIS
        // caller's context inside take — see core/WebPool.java) and fall
        // back to plain construction otherwise. Everything below configures
        // either instance identically: the settings block is idempotent and
        // the once-per-WebView guards (PasskeyCompat, FrameHooks, ShadowGate)
        // see a fresh view either way.
        // v1.4.37-beta35 (P4/P8): the take carries the wanted SCHEME — a
        // spare built with the other scheme is honestly declined (the plain
        // construction below carries the night/day config itself).
        w = com.bolt.browser.core.WebPool.take(c, schemeDark);
        if (w == null) {
            // v1.4.19 — THE CONSTRUCTION GUARD (the incognito crash loop's
            // hardening leg): this fallback was NOT try/catch-wrapped, so a
            // data-directory failure (the AwDataDirLock collision — see
            // BoltApp's suffix-first law) escaped as an UNCAUGHT
            // RuntimeException and killed the process, which the OS then
            // restarted into the same crash. Two refusals now degrade
            // instead of crashing: (a) :incognito never constructs against
            // the directory the MAIN process owns when its own suffix
            // failed — buildWeb returns null and the caller shows the tab
            // without a live page (a toast + Diag line name the cause);
            // (b) ANY construction failure is caught, logged, and returned
            // as null — never a process kill.
            if (com.bolt.browser.BoltApp.incognitoSuffixFailed) {
                try {
                    com.bolt.browser.util.Diag.log(c,
                            "web construct REFUSED: incognito data-dir suffix failed");
                } catch (Throwable ignored) {}
                return null;
            }
            try {
                w = newSchemeWeb(c, schemeDark);
            } catch (Throwable t) {
                try {
                    com.bolt.browser.util.Diag.log(c, "web construct failed cls="
                            + t.getClass().getName());
                } catch (Throwable ignored) {}
                return null;
            }
        }
        }   // v1.4.37-beta34 (P6): the container branch's fallback close
        // opaque background: transparent WebView surfaces can flash the previous
        // tab's last frame when they are re-attached ("ghosting of previous tabs")
        // v1.3.33: skin-aware (Fx.webBg resolves from the skin pref directly —
        // this also runs in the service process where no activity theme exists)
        // v1.4.37-beta34 (P7) — THE BUILD-TIME DARK CANVAS (the field: "the
        // white rectangle issue is a bit here during the early loading stage
        // scrolling"). THE CORPSE: this line painted the WebView LIGHT
        // unconditionally at construction while the dark canvas pass
        // (applyWebDark, the v1.4.17 law) only re-painted it later at the
        // navigation doors — the window between them is EXACTLY the early
        // load, and an unpainted surface mid-scroll (the renderer's
        // uncommitted regions) painted WHITE RECTANGLES in dark mode until
        // the pass caught up. THE LAW: the construction itself resolves the
        // same site-dark truth applyWebDark reads — a WebView born under a
        // dark-for-this-host navigation is born dark-canvas; a pooled spare
        // with no URL yet keeps the theme's own webBg (the take path
        // re-resolves on the first navigation as always).
        // v1.4.37-beta42 — THE CANVAS RIDES THE PAGE, NOT THE SKIN: the
        // light arm was [webBg] (the skin's own theme-aware value), so a
        // LIGHT-resolved site under a DARK Bolt UI was born on the skin's
        // DARK canvas — the field's "flash canvas=dark page=light" + the
        // black rectangle mid-scroll. The light arm is now [webBgLight]
        // (the skin's LIGHT value, theme-blind) — the pair this line and
        // every canvas pass paint is the PAGE-RESOLVED pair, never the
        // skin's own light/dark state.
        try {
            boolean siteDark;
            try {
                Prefs p = Prefs.get(c);
                siteDark = p.siteBool(Fx.hostOf(url == null ? "" : url),
                        "dark", p.webDark());
            } catch (Throwable t) {
                siteDark = Prefs.get(c).webDark();
            }
            w.setBackgroundColor(siteDark ? Fx.webBgDark(c) : Fx.webBgLight(c));
        } catch (Throwable ignored) {}
        // v1.4.33 — THE BOTTOM-FLASH KILL (leg a): fast scrolling showed an
        // UNPAINTED canvas strip at the bottom — the WebView's overscroll
        // region rendering the background before the renderer paints it.
        // OVER_SCROLL_NEVER stops the glow/stretch from ever asking for
        // pixels past the content.
        // v1.4.37-beta19 (P2) — THE PRE-RASTER RETIRE (the field report:
        // "sometimes the site stays blank after loading or switching from
        // tabs until I scroll and the content appears"). THE CORPSE:
        // setOffscreenPreRaster(true) (the leg's second half, added in
        // v1.4.33) keeps a rasterized copy for offscreen rendering — and a
        // RE-ATTACHED WebView (every tab switch; a load whose first paint
        // lands offscreen) can sit on a STALE raster: the surface shows
        // the blank/background copy and nothing repaints it until a scroll
        // (or any geometry change) forces re-raster. That is exactly the
        // "blank until I scroll" read. The bottom flash it fixed is fully
        // owned by OVER_SCROLL_NEVER (leg a's surviving half — the strip
        // it targeted was the overscroll region, not the pre-raster
        // window). Pre-raster goes EXPLICITLY OFF (the platform default)
        // — the dated re-point of the v1.4.33 gate leg carries this.
        try { w.setOverScrollMode(android.view.View.OVER_SCROLL_NEVER); }
        catch (Throwable ignored) {}
        // v1.4.37-beta34 (P8) — THE AUTOFILL OPT-IN (the field: "the google
        // password fill up still does nothing after selecting an account to
        // auto fill" on the Android 10 device — the framework's commit into
        // the WebView is the below-34 Google door's whole road). The WebView
        // default (IMPORTANT_FOR_AUTOFILL_AUTO) reads as NO on several OEM
        // builds (ColorOS-class) when the activity never opted in — the
        // framework then never asks the WebView for its autofill structure
        // and every selection commit dies in silence. The explicit YES (API
        // 26+) is the platform's own recipe for hosts that WANT autofill —
        // the system picker keeps its per-user control either way.
        try {
            if (android.os.Build.VERSION.SDK_INT >= 26)
                w.setImportantForAutofill(android.view.View.IMPORTANT_FOR_AUTOFILL_YES);
            // v1.4.37-beta79 — the form-data half: a WebView that refuses
            // to save form data also exposes a thinner autofill structure on
            // some builds (Bitwarden then offers nothing on the field).
            w.getSettings().setSaveFormData(true);
        } catch (Throwable ignored) {}
        try {
            if (android.os.Build.VERSION.SDK_INT >= 26) {
                java.lang.reflect.Method m = android.webkit.WebView.class
                        .getMethod("setOffscreenPreRaster", boolean.class);
                m.invoke(w, false);
            }
        } catch (Throwable ignored) {}
        WebSettings s = w.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        s.setSupportZoom(true);
        s.setBuiltInZoomControls(true);
        s.setDisplayZoomControls(false);
        s.setMediaPlaybackRequiresUserGesture(false); // allows notification-triggered play
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_COMPATIBILITY_MODE);
        s.setJavaScriptCanOpenWindowsAutomatically(false);
        // v1.4.29 — MULTI-WINDOW SUPPORT (the Imgur Google sign-in corpse):
        // Chromium reports popup windows (window.open with a user gesture,
        // target=_blank, OAuth consent popups) through
        // WebChromeClient.onCreateWindow ONLY when the WebView declares
        // multi-window support — without this flag BrowserActivity's popup
        // handler was DEAD CODE, and the popup either silently no-op'd or
        // (with the throwaway-probe workaround) lost the related child
        // browsing context, breaking window.opener / postMessage /
        // window.close() callbacks — the consent flow died on a black page.
        // Automatic (no-gesture) JS popups stay blocked by the flag above;
        // gesture popups reach the browser's related-child handler.
        s.setSupportMultipleWindows(true);
        s.setAllowFileAccess(true); // needed to open saved offline .mht pages
        s.setAllowContentAccess(false);
        if (Prefs.get(c).dnt()) {
            // best-effort DNT header via user agent suffix
        }
        applyUa(c, w);
        applyZoom(c, w);   // v1.3.40: per-site zoom override, else global font size
        applyWebDark(c, w);
        // v1.3.20: WebAuthn/passkeys (Kotlin helper) — WebView's native engine
        // in browser mode; feature-detected, never throws, no-op on old
        // WebViews. Central spot: every tab WebView incl. restores/incognito.
        WebAuthnHelper.enablePasskeys(w);
        // v1.3.23: passkey compatibility layer — completes the JS capability
        // surface (GitHub/Google probes) + Chrome-shaped UA + document-start
        // injection of assets/webauthn_compat.js. Never throws; custom UAs
        // chosen by the user are untouched (see PasskeyCompat).
        PasskeyCompat.apply(c, w);
        // v1.3.98 — the client-hints twin at BUILD time: PasskeyCompat just
        // wrote the chromeUa string WITHOUT metadata, and the first
        // applyUaFor (build path) sees an unchanged string and would skip
        // the metadata write — every first page load would then double-load
        // when the navigation hooks close the gap. Setting the matching
        // identity HERE means the WebView is consistent from the very first
        // request (feature-gated inside; old WebViews keep today's
        // behavior — the JS spoof still carries the JS side there).
        try {
            com.bolt.browser.util.UaIdentity.applyFor(
                    c, w.getSettings(), PasskeyCompat.chromeUa());
        } catch (Throwable ignored) {}
        // v1.3.58 — frame hooks (util/FrameHooks.kt): the SAME document-start
        // mechanism as PasskeyCompat above, carrying the per-frame blob
        // capture + relay + clipboard shim into EVERY frame — opaque-origin
        // (sandboxed) iframes included, which is where Gemini mints its
        // `blob:null/…` download URLs (the v1.3.58 root cause; main-frame
        // rescues are structurally blind there). Must run BEFORE the WebView's
        // first loadUrl — document-start scripts only cover frames that begin
        // loading after registration; once per WebView (WeakHashMap-guarded
        // inside arm()). Never throws; on WebViews without the
        // DOCUMENT_START_SCRIPT feature the main-frame fallback injection
        // (BrowserActivity onPageStarted/onPageCommitVisible) keeps v1.3.57
        // parity.
        com.bolt.browser.util.FrameHooks.arm(w);
        // v1.4.37-beta91 — the anti-adblock wall patch, before any load
        if (com.bolt.browser.util.Prefs.get(c).adblockEnabled())
            com.bolt.browser.util.CosmeticDocStart.armWallBootstrap(w);
        // v1.3.72 — shadow gate (util/ShadowGate.kt): the third document-start
        // registration, wrapping Element.prototype.attachShadow so every
        // minted shadow root (CLOSED ones included) is recorded into
        // window.__boltShr for the page translator's walker — a closed root
        // is otherwise unreadable from outside by design. Same rules as the
        // two above: before first loadUrl, once per WebView, never throws.
        com.bolt.browser.util.ShadowGate.arm(w);
        // v1.4.31 — THE SINGLE-INJECTION LAW: the media core joins the
        // document-start registrations (fourth and last hook) — the
        // evaluateJavascript twins at onPageStarted/onPageCommitVisible
        // become no-ops on WebViews where this landed (one script parse
        // per document per hook instead of two, and main-frame-only
        // coverage widens to every frame). Same rules as the three above:
        // before first loadUrl, once per WebView, never throws; on
        // WebViews without the feature the onPageStarted fallback keeps
        // one guarded evaluate per document.
        com.bolt.browser.media.MediaHook.arm(w, com.bolt.browser.util.Prefs.get(c));
        // v1.4.37-beta21 (P1) — THE JS NET-GUARD (the fifth document-start
        // registration): wraps fetch/sendBeacon/WebSocket at document
        // start so a blocked host REJECTS the bare fetch the probe sites
        // (and fire-and-forget trackers) send — the one shape the
        // shouldInterceptRequest network layer can never fail (an answer
        // is a response; `await fetch()` resolves at headers). Same laws
        // v1.4.37-beta23 (P1) — THE NET-GUARD RETIREMENT: the JS wrapper
        // that patched window.fetch/sendBeacon/WebSocket here is GONE
        // (the z.ai corpse: a hypersensitive SPA's anti-bot stack and
        // session-refresh gate read the patched APIs as tampering —
        // "unavailable"; and the probe score the wrapper produced was
        // the bypass the maintainer called meaningless). The engine
        // blocks at the NETWORK layer only; no web API is patched. The
        // bridge stays (netAsk — the engine's own verdict channel).
        // v1.3.24: bolt's own on-device authenticator — the CEREMONY backend.
        // Exposed as window.BoltWebAuthn (probed by webauthn_compat.js, bound
        // ahead of the native engine). Available at document start in every
        // document (addJavascriptInterface), never in incognito (passkeys
        // are an identity feature, and the incognito process shares no
        // storage with the main one by design).
        if (!incognito) {
            try {
                w.addJavascriptInterface(
                        new com.bolt.browser.util.BoltAuthenticator(c), "BoltWebAuthn");
            } catch (Throwable ignored) { }
        }
        // v1.3.70 — the translation relay (util/PageTranslate.kt): ONE
        // INSTANCE PER WEB, registered like BoltWebAuthn above, because the
        // shared Bolt bridge routes evals to the ACTIVE tab — a user who
        // switches tabs mid-translation would get another page's results
        // otherwise. Holds a WeakReference to ITS OWN web, so answers
        // always land in the tab that asked. Enabled in incognito too:
        // translation is page CONTENT the user explicitly requested (not
        // identity), and the network call only ever happens on that tap.
        // Hosts hard-whitelisted inside (never a cross-origin proxy).
        try {
            w.addJavascriptInterface(
                    new com.bolt.browser.util.PageTranslate.Relay(w), "BoltTx");
        } catch (Throwable ignored) { }
        w.setWebViewClient(vc);
        w.setWebChromeClient(cc);
        if (jsBridge != null) w.addJavascriptInterface(jsBridge, "Bolt");
        // v1.4.37-beta100 (P1) — every container reads its OWN profile
        // manager (the static cookieManagerFor stays byte-exact)
        CookieManager cm = cookieManagerFor(profileId);
        cm.setAcceptCookie(true);
        if (android.os.Build.VERSION.SDK_INT >= 21) cm.setAcceptThirdPartyCookies(w, true);
        w.setLayoutParams(new ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        web = w;
        return w;
    }

    public void applyUa(Context c, WebView w) {
        applyUaFor(c, w, url, null);
    }

    /** v1.3.98 — applyUa with the URL GIVEN (not t.url): the navigation
     *  hooks (onPageStarted / onPageCommitVisible) know the url being loaded
     *  even while t.url is still settling, and they are the ONLY paths that
     *  see back/forward and redirect navigations — shouldOverrideUrlLoading
     *  fires for NEITHER, so the per-site desktop/UA decision never ran on
     *  them and the WebView kept whatever UA the LAST link click computed.
     *  THE FIELD CORPSE ("the desktop site works temporarily and falls back
     *  to mobile maybe when the link changes"): a desktop-forced tab that
     *  followed an external link (UA -> mobile for the other site) and then
     *  pressed BACK re-requested the desktop site WITH THE MOBILE UA — the
     *  server answered mobile and the toggle looked broken until manually
     *  re-flipped. The heal runs on every main-frame start/commit, and the
     *  write-only-if-different law keeps it side-effect-free whenever the
     *  UA already matches (the v1.3.25 single-write contract is untouched).
     *  @return true when the UA actually CHANGED (the caller may reload —
     *  a commit-time change means the committed page was loaded with the
     *  wrong UA; a start-time change rides Chromium's own reload-the-
     *  in-flight-load behavior, crbug 40340203, fixed).
     *  @param reason diagnostics tag for the diag line (null = silent). */
    public boolean applyUaFor(Context c, WebView w, String url, String reason) {
        if (w == null) return false;
        // v1.3.98 — the heal is a PER-SITE decision: it needs an http(s)
        // origin. Schemeless documents (about:blank popups, data:/blob:
        // views, the crash-notice loadData) have no site prefs, and a
        // commit-time reload there could wipe opener-written content —
        // they KEEP the live UA exactly as pre-v1.3.98 (the global
        // default was already applied at build by PasskeyCompat.fixUa).
        if (url == null || !(url.startsWith("http://") || url.startsWith("https://"))) {
            return false;
        }
        // v1.3.100 — THE AUTH-CHAIN HOLD (see the field docs above). Order
        // matters: the RESPONSE check first (a single-use auth landing is
        // never reloaded, whatever else is going on), the REQUEST check
        // second (arms/refreshes the hold; the chain leaves with the UA
        // the relying party's page already carries), then the held-chain
        // skip for the IdP/RP domains. Every branch here returns WITHOUT a
        // write — no setUserAgentString, no metadata, no reload — so the
        // chain's identity is frozen end to end. A navigation to a third
        // domain disarms and heals normally (the user left the flow).
        {
            String authHost = Fx.hostOf(url);
            String authBase = Fx.baseDomain(authHost);
            long now = System.currentTimeMillis();
            boolean held = authHoldIdp != null && now - authHoldAt < AUTH_HOLD_MS;
            if (isAuthResponseUrl(url)) {
                if (held) { authHoldIdp = null; authHoldRp = null; }
                if (reason != null) {
                    try {
                        com.bolt.browser.util.Diag.log(c, "ua auth rsp-skip"
                                + (held ? "-end" : "") + " host=" + authHost);
                    } catch (Throwable ignored) {}
                }
                return false;
            }
            if (isAuthRequestUrl(url)) {
                // the RP is the base the flow LEAVES — the WebView's live
                // (outgoing) page, read before the chain commits anywhere.
                // A same-domain re-arm (IdP login pages bounce back through
                // the authorize endpoint) resolves the RP to the IdP
                // itself: the EARLIER rp survives instead of being
                // clobbered, so the final callback stays covered.
                String rp = null;
                try {
                    String cb = Fx.baseDomain(Fx.hostOf(w.getUrl()));
                    if (cb.length() > 0 && !cb.equals(authBase)) rp = cb;
                } catch (Throwable ignored) {}
                if (rp == null && authHoldRp != null && authHoldRp.length() > 0
                        && !authHoldRp.equals(authBase)) rp = authHoldRp;
                authHoldIdp = authBase;
                authHoldRp = rp;
                authHoldAt = now;
                if (reason != null) {
                    try {
                        com.bolt.browser.util.Diag.log(c, "ua auth arm idp=" + authBase
                                + (rp == null ? "" : " rp=" + rp));
                    } catch (Throwable ignored) {}
                }
                return false;
            }
            if (held && (authBase.equals(authHoldIdp)
                    || (authHoldRp != null && authBase.equals(authHoldRp)))) {
                if (reason != null) {
                    try {
                        com.bolt.browser.util.Diag.log(c, "ua auth hold-skip host="
                                + authHost);
                    } catch (Throwable ignored) {}
                }
                return false;
            }
            if (held) {
                authHoldIdp = null;   // third domain: the flow is over
                authHoldRp = null;
            }
        }
        Prefs p = Prefs.get(c);
        String host = Fx.hostOf(url);
        int idx = p.uaIndex();
        if (host != null && !host.isEmpty()) {
            // site prefs are always stored under the BASE domain (youtube.com),
            // never under the full host (www.youtube.com) -- reading with the raw
            // host made the UA / desktop toggles silently do nothing.
            // v1.4.36 — the exact-host key (Prefs resolves exact-first
            // with the base fallback; the base key was the sibling corpse)
            if (p.siteBool(host, "desktop", false)) idx = 1;
            int siteUa = p.siteInt(host, "ua", -1);
            // v1.3.88: only a REAL per-site UA choice (1+) overrides — the
            // desktop toggle and the global preference must both be able to
            // beat a stored 0 ("Default (mobile)", the chooser's first
            // entry). A stored 0 used to pin the site to mobile forever:
            // the desktop chip said ON while the page stayed mobile.
            if (siteUa > 0) idx = siteUa;
        }
        String[] uas = c.getResources().getStringArray(com.bolt.browser.R.array.ua_values);
        String ua = idx > 0 && idx < uas.length ? uas[idx] : "";
        if (ua.isEmpty()) ua = PasskeyCompat.chromeUa();
        // v1.3.99 — THE LIVING DESKTOP UA (the identity-agreement law, see
        // PasskeyCompat.desktopChromeUa). The Chrome desktop preset was
        // frozen at Chrome/124 (mid-2024) while UaIdentity's native hints
        // and the JS spoof claimed the DETECTED engine (156): a UA string
        // and a userAgentData that disagree about the browser version is a
        // bot fingerprint (grok.com's Cloudflare gate reads exactly that
        // pair), and a 2.5-year-old version fails feature gates on its
        // own. The preset's UA is composed from the detected engine major
        // — the chromeUa pattern — so string, native hints and JS fallback
        // all claim the same N. Shape-matched (Windows + Chrome) so the
        // Firefox/Safari presets pass through untouched.
        if (ua.contains("Windows NT") && ua.contains("Chrome/")) {
            ua = PasskeyCompat.desktopChromeUa();
        }
        // v1.3.25 — THE LINK-CLICK REGRESSION FIX. Chromium reloads the CURRENT
        // page whenever the WebView UA string is set to a DIFFERENT value
        // (SetUserAgentOverride -> reload; chromium issue 40340203, confirmed by
        // field reports: "the WebView will reload when we change the User-Agent").
        // v1.3.23 appended PasskeyCompat.fixUa() here, so every navigation did
        // setUserAgentString(null)  [chromeUa -> system default = CHANGE 1]
        // followed by fixUa()        [default -> chromeUa       = CHANGE 2]
        // — two reloads of the page you were on, preempting the pending
        // navigation: tap a Google result -> Google reloads instead of the site
        // opening; every link/button-driven navigation did the same. Typing a
        // URL still worked only because loadUrl() is issued after the churn and
        // wins the race.
        // The UA must now be computed to its FINAL value and written ONCE, and
        // only when it actually differs from the live one. No change -> no
        // setUserAgentString call -> no reload -> navigations proceed.
        // v1.3.98 reading of the same issue: the reload fires "if the current
        // page is in the process of being loaded to make the whole page being
        // loaded with a single UA" — i.e. a start-time write reloads the
        // IN-FLIGHT load with the new UA (exactly the back-navigation heal),
        // and an idle-time write reloads nothing (link clicks stay single-load).
        WebSettings s = w.getSettings();
        String cur = s.getUserAgentString();
        boolean changed = false;
        if (!ua.equals(cur)) {
            s.setUserAgentString(ua);
            changed = true;
        }
        // v1.3.98 — THE NATIVE CLIENT-HINTS TWIN (see UaIdentity.kt): the UA
        // string and the UA-CH metadata must agree, or a hints-reading site
        // sees a desktop UA with mobile/no hints and serves the mobile layout
        // anyway. Rides the same write-only-if-different law (shape-level
        // compare) so the steady state costs nothing.
        try {
            com.bolt.browser.util.UaIdentity.applyFor(c, s, ua);
        } catch (Throwable ignored) {}
        if (changed && reason != null) {
            try {
                com.bolt.browser.util.Diag.log(c, "ua heal " + reason
                        + " host=" + (host == null ? "" : host)
                        + " -> " + (idx == 1 ? "desktop" : "ua" + idx));
            } catch (Throwable ignored) {}
        }
        return changed;
    }

    /** v1.3.100 — an OAuth/SAML AUTHORIZE REQUEST (the hop that leaves the
     *  relying party for the identity provider): a query carrying
     *  client_id TOGETHER WITH redirect_uri or response_type — the shape
     *  every OAuth2/OIDC authorize endpoint emits (github.com/login/oauth/
     *  authorize, accounts.google.com/o/oauth2/auth, ...) — or a SAML
     *  redirect-binding SAMLRequest. Reached only from main-frame hooks
     *  (shouldOverrideUrlLoading / onPageStarted / onPageCommitVisible),
     *  so an API iframe's client_id can never arm the hold.
     *  v1.4.29: public — the popup child's blocker classifier
     *  (BrowserActivity.isPopupOAuthUrl) reuses this EXACT shape law so
     *  the auth-chain UA hold and the popup allowlist cannot drift apart
     *  (edit both together is edit-one-place now). */
    public static boolean isAuthRequestUrl(String url) {
        String q = urlQueryOf(url);
        return qHasAny(q, "samlrequest")
                || (qHasAny(q, "client_id")
                    && (qHasAny(q, "redirect_uri") || qHasAny(q, "response_type")));
    }

    /** v1.3.100 — an auth RESPONSE / single-use landing: the query OR the
     *  fragment carries the OAuth2/OIDC response params (code, error...,
     *  id_token, access_token) or the SAML response pair. These pages are
     *  SINGLE-USE — an authorization code is consumed by its first
     *  exchange and a reload re-sends it, killing the handshake (the
     *  v1.3.98 commit heal's reload-once was exactly the corpse under
     *  qwen's failed GitHub connect). Bias is deliberate: a false
     *  positive skips ONE heal (a page renders with the chain's UA until
     *  the next navigation — cosmetic, self-healing), a false negative
     *  reloads a single-use page (fatal to the sign-in).
     *  v1.4.29: public — reused by the popup child's blocker classifier
     *  (see isAuthRequestUrl above). */
    public static boolean isAuthResponseUrl(String url) {
        String[] names = {"code", "error", "error_code", "error_description",
                "id_token", "access_token", "token", "samlresponse",
                "relaystate", "nonce", "iss"};
        return qHasAny(urlQueryOf(url), names) || qHasAny(urlRefOf(url), names);
    }

    /** the query string (between '?' and '#'), "" when absent. */
    private static String urlQueryOf(String url) {
        try {
            if (url == null) return "";
            int q = url.indexOf('?');
            if (q < 0) return "";
            int h = url.indexOf('#', q + 1);
            return h > q ? url.substring(q + 1, h) : url.substring(q + 1);
        } catch (Throwable t) { return ""; }
    }

    /** the fragment (after '#'), "" when absent — OIDC implicit/hybrid
     *  flows deliver their tokens there. */
    private static String urlRefOf(String url) {
        try {
            if (url == null) return "";
            int h = url.indexOf('#');
            return h >= 0 && h < url.length() - 1 ? url.substring(h + 1) : "";
        } catch (Throwable t) { return ""; }
    }

    /** exact param-NAME match (lowercased) against a query or fragment —
     *  never a substring: promo_code= or ?error-page= must not trip the
     *  auth detectors. */
    private static boolean qHasAny(String q, String... names) {
        if (q == null || q.isEmpty() || names == null || names.length == 0) return false;
        for (String pair : q.split("&")) {
            int eq = pair.indexOf('=');
            String n = (eq >= 0 ? pair.substring(0, eq) : pair).trim().toLowerCase();
            for (String want : names) if (n.equals(want)) return true;
        }
        return false;
    }

    /** v1.3.40 — PER-SITE PAGE ZOOM (round-4 #5): the site's remembered
     *  textZoom override (sites.json "zoom", 60..200; unset = -1) wins over
     *  the global font-size slider, exactly like the per-site desktop/dark
     *  overrides. Applied at WebView build + every main-frame navigation
     *  (BrowserActivity calls it beside applyUa) — textZoom applies live,
     *  no reload needed. */
    public void applyZoom(Context c, WebView w) {
        if (w == null) return;
        try {
            Prefs p = Prefs.get(c);
            // v1.4.36 — the exact-host key (exact-first resolution)
            int z = p.siteInt(Fx.hostOf(url == null ? "" : url), "zoom", -1);
            w.getSettings().setTextZoom(z >= 60 ? Math.min(z, 300) : p.fontSize());
        } catch (Throwable t) {
            try { w.getSettings().setTextZoom(Prefs.get(c).fontSize()); } catch (Throwable ignored) {}
        }
    }

    public void applyWebDark(Context c, WebView w) {
        // v1.3.39 PER-SITE DARK (menu-3 #5): the site's override wins over
        // the global dark-web toggle (siteBool "dark"; unset = global).
        // v1.3.91 — THE CSS ENGINE OWNS WEB DARK, ALWAYS. The native
        // paths are retired: setForceDark is a no-op for apps targeting
        // 33+ (the platform ignores it), and setAlgorithmicDarkeningAllowed
        // — the 33+ path the v1.3.81 era leaned on — is EXACTLY the
        // "inverts images and defining designs" + "double-inverts sites
        // with good dark modes" the v1.3.90 field report describes:
        // Chromium's auto-darkener rewrites colors itself, has NO
        // already-dark detection, and cannot be gated per-page-state. The
        // CSS inversion (MediaHook.darkFallbackCss) gated by the SMART
        // PROBE (darkProbeJs: bg luminance, color-scheme, meta
        // theme-color, theme ATTRIBUTES, text-color test, element
        // sampling) runs on EVERY API level and every theme — one
        // engine, one law: probe first, invert only a LIGHT page, never
        // touch images (the media exclusions + the bg-image scan + the
        // MutationObserver keep photos positive).
        // Both setters are now always OFF so no WebView ever carries a
        // second darkener under ours.
        // v1.4.37-beta40 (P1) — THE WEBVIEW FEATURE GATE (the renderer-
        // scheme leak's half (a)): the old ladder gated the androidx
        // opt-out on Build.VERSION>=33 — a PLATFORM gate — so on the
        // field's API-29 device it NEVER fired, and the else-branch's
        // setForceDark(FORCE_DARK_OFF) is a no-op for this targetSdk-34
        // app: NEITHER opt-out applied and the algorithmic darkener rode
        // under the CSS engine. The honest gate is the WEBVIEW's own
        // feature flag (androidx WebViewFeature.ALGORITHMIC_DARKENING —
        // supported by the INSTALLED WebView, ALL device APIs; an API-29
        // device with WebView 158/159 carries it); the plain setForceDark
        // else-branch stays for WebViews old enough to only know it.
        // v1.4.37-beta41 (P1) — one resolver, one truth: the gate question
        // itself moved into algDarkeningSupported() (the same probe every
        // webview= diag line names as algdark_supported= — the answer the
        // log carries is the answer the gate armed).
        try {
            // v1.4.37-beta70 (T3) — THE E2 DEVICE-LEG (the dark-engine
            // bake-off's device half; the desktop lab CANNOT engage
            // WebContentsForceDark — Android-WebView-only in the modern
            // tree, the beta67 lab's structural negative — so the
            // owner's device is the only honest proof). v1.4.37-beta72
            // (T1) — THE PROMOTION: Native is the DEFAULT engine now
            // (the owner's device read validated the paint). When
            // darkEngineE2 is ON and THIS url resolves site-dark,
            // the NATIVE darkener owns the paint: allowed(true) for a
            // light/unknown-verdict host (Chromium's auto-dark applies
            // its own dark); a LEARNED native-dark verdict keeps
            // allowed(false) — the site's own dark paints, no
            // double-dark (the v1.3.90 corpse class, gated by the
            // verdict the E1 machinery learned; the disk store
            // survives processes). Classic (E1, the beta71 default)
            // keeps the byte-identical E1 opt-OUT (the v1.3.91 law
            // stands).
            boolean e2Allowed = false;
            try {
                Prefs pe = Prefs.get(c);
                e2Allowed = pe.darkEngineE2()
                        && pe.siteBool(Fx.hostOf(url == null ? "" : url),
                                "dark", pe.webDark())
                        && !nativeDarkVerdict(c, url);
            } catch (Throwable t) {}
            if (algDarkeningSupported()) {
                androidx.webkit.WebSettingsCompat
                        .setAlgorithmicDarkeningAllowed(w.getSettings(),
                                e2Allowed);
            } else if (android.os.Build.VERSION.SDK_INT >= 29) {
                w.getSettings().setForceDark(WebSettings.FORCE_DARK_OFF);
            }
        } catch (Throwable ignored) {}
        // v1.4.17 — THE DARK CANVAS (the white-flash report's native leg).
        // The report's proposed cure — setForceDark(FORCE_DARK_ON) plus
        // setAlgorithmicDarkeningAllowed(true) — is the exact pair this
        // method has retired since v1.3.81/v1.3.91, for documented
        // reasons: setForceDark is IGNORED outright for apps targeting
        // API 33+ (Bolt targets 34 — the call is a no-op on every device
        // this build can install on), and the algorithmic darkener has
        // no already-dark detection — it double-darkens sites that ship
        // their own dark mode and inverts images and defining designs
        // (the v1.3.90/v1.3.91 field reports). The white flash it was
        // asked to cure is real, though, and the honest leg is the CANVAS:
        // Fx.webBg follows the APP theme, so a per-site dark override on a
        // light theme (or any dark-web navigation before first paint)
        // opened on a light canvas. While the dark-web engine is on for
        // THIS tab's domain, the unpainted WebView surface is the skin's
        // dark base (Fx.webBgDark); otherwise the theme-aware webBg stands
        // (the v1.3.33 ghosting fix, unchanged). The blank canvas is the
        // ONLY thing this colors — once the page paints, its own colors
        // own the surface.
        // v1.4.37-beta42 — the light arm above is RETIRED: theme-aware
        // [webBg] handed a LIGHT-resolved site under a DARK skin the
        // skin's dark canvas (the field corpse — this very pass
        // "corrected" a light page back onto a dark canvas every time it
        // ran). The light arm is [webBgLight] now: this re-assert paints
        // the SAME page-resolved pair the construction paints, so a
        // repaintCanvasNow compare can never disagree with itself.
        try {
            boolean siteDark;
            try {
                // v1.4.36 — the exact-host key (exact-first resolution)
                Prefs p = Prefs.get(c);
                siteDark = p.siteBool(Fx.hostOf(url == null ? "" : url),
                        "dark", p.webDark());
            } catch (Throwable t) {
                siteDark = Prefs.get(c).webDark();
            }
            w.setBackgroundColor(siteDark ? Fx.webBgDark(c) : Fx.webBgLight(c));
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta70 (T3) — the E2 gate's verdict read: the E1
     *  machinery's disk store (bolt_dark_verdicts — the beta48 disk
     *  layer, written by every verdict write, survives processes)
     *  answers whether this host's LEARNED verdict is native-dark (its
     *  own dark paints — allowed(false), no double-dark); a
     *  light-verdict or unknown host opts IN to the native darkener.
     *  Pure local prefs read — no engine, no JS, never throws. */
    private static boolean nativeDarkVerdict(Context c, String url) {
        try {
            Prefs p = Prefs.get(c);
            String host = Fx.hostOf(url == null ? "" : url);
            boolean siteDark = p.siteBool(host, "dark", p.webDark());
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_dark_verdicts", android.content.Context.MODE_PRIVATE);
            if (sp == null) return false;
            String v = sp.getString(
                    "v:" + host + "|" + p.webDark() + "|" + siteDark, null);
            return "1".equals(v);
        } catch (Throwable t) {
            return false;
        }
    }

    public void capture() {
        if (web != null && !isHome) {
            snap = Fx.screenshot(web);
        } else if (homeView != null) {
            snap = Fx.screenshot(homeView);
        }
    }

    // ------------------------------------------------------------ v1.4.37-beta34 (P6)
    // THE CONTAINER TABS (the per-tab account isolation). androidx.webkit
    // 1.13+'s ProfileStore gives every named profile its OWN cookie jar,
    // DOM storage and cache — exactly the Firefox-container shape: tab A
    // logs into account A, tab B into account B, and the two never see
    // each other. Feature-gated on WebView 135+ (MULTI_PROFILE); the
    // user's 158-class build carries it.

    /** true when this WebView build supports named profiles (MULTI_PROFILE,
     *  Chromium 135+). Never throws; false everywhere else. */
    public static boolean containerProfilesSupported(Context c) {
        try {
            return androidx.webkit.WebViewFeature.isFeatureSupported(
                    androidx.webkit.WebViewFeature.MULTI_PROFILE);
        } catch (Throwable t) {
            return false;
        }
    }

    // ------------------------------------------------------------ v1.4.37-beta101 (P1)
    // THE CONTAINER PROFILE NAMESPACE (the beta100 field read: container id 2
    // resolved "skip=unresolved" — a REUSED beta92-98 profile whose
    // "Profile <n>" dir the dir-diff could never find and whose pref_store
    // entry was never flushed; the container then attached to the poisoned
    // snapshot jar: google=35 accounts=42 chess=55 readback, Google "problem
    // with your cookies", chess.com logged out). EVERY open (Copy AND Fresh)
    // now allocates a BRAND-NEW WebView profile name ("bolt-cv2-<slot>-<gen>"),
    // persisted per slot in SharedPreferences "bolt_container_profiles".
    // Chromium creates a brand-new "Profile <n>" dir for a new name
    // (AwBrowserContext::PrepareNewContext, synchronous), so the pre-attach
    // whole-profile seed ALWAYS resolves its destination by the dir-diff.
    // Legacy "bolt-container-<n>" profiles are abandoned — never reused.
    // Restored tabs re-attach the persisted name.

    public static final String CONTAINER_PROFILE_PREFIX = "bolt-cv2-";
    /** v1.4.37-beta104 (A3) — the abandoned beta92-100 legacy namespace;
     *  registered legacy profiles are now reclaimed by the sweep. */
    public static final String LEGACY_CONTAINER_PROFILE_PREFIX = "bolt-container-";
    private static final java.util.HashMap<Integer, String> CONTAINER_PROFILE_NAMES =
            new java.util.HashMap<>();
    private static final java.util.concurrent.atomic.AtomicLong CONTAINER_PROFILE_SEQ =
            new java.util.concurrent.atomic.AtomicLong(0L);

    /** the slot's persisted beta101 profile name (cached); a slot with no
     *  mapping (a legacy restored tab) allocates + persists one. */
    public static String containerProfileName(Context c, int n) {
        if (n <= 0) return null;
        synchronized (CONTAINER_PROFILE_NAMES) {
            String hit = CONTAINER_PROFILE_NAMES.get(n);
            if (hit != null) return hit;
        }
        if (c == null) return "bolt-container-" + n;
        try {
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            String saved = sp == null ? null : sp.getString("p" + n, null);
            if (saved != null && saved.startsWith(CONTAINER_PROFILE_PREFIX)) {
                synchronized (CONTAINER_PROFILE_NAMES) { CONTAINER_PROFILE_NAMES.put(n, saved); }
                return saved;
            }
        } catch (Throwable ignored) {}
        return allocContainerProfileName(c, n);
    }

    /** v1.4.37-beta104 (A1) — does slot [n] already have a persistent
     *  bolt-cv2-* identity (in-memory or persisted)? true = reopen reattaches
     *  the container's OWN jar (never a new profile + re-seed). */
    public static boolean hasContainerProfile(Context c, int n) {
        if (n <= 0) return false;
        synchronized (CONTAINER_PROFILE_NAMES) {
            String hit = CONTAINER_PROFILE_NAMES.get(n);
            if (hit != null && hit.startsWith(CONTAINER_PROFILE_PREFIX)) return true;
        }
        if (c == null) return false;
        try {
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            String saved = sp == null ? null : sp.getString("p" + n, null);
            return saved != null && saved.startsWith(CONTAINER_PROFILE_PREFIX);
        } catch (Throwable ignored) {}
        return false;
    }

    /** v1.4.37-beta104 (A1 fix) — the slot a Fresh open may use: lowest
     *  1..20 that is not reserved AND has no persisted profile identity.
     *  A closed container's identity is permanent: a Fresh open never lands
     *  on, or clears, a slot that already holds saved logins. Returns 21
     *  when every slot is reserved or holds an identity. */
    public static int freshContainerSlot(Context c, boolean[] reserved) {
        for (int i = 1; i <= 20; i++) {
            if (reserved != null && i < reserved.length && reserved[i]) continue;
            if (hasContainerProfile(c, i)) continue;
            return i;
        }
        return 21;
    }

    /** v1.4.37-beta101 (P1) — allocate + persist a BRAND-NEW profile name for
     *  slot [n] (every open gets a new WebView profile → its "Profile <n>"
     *  dir is new → the seed's dir-diff resolves it). */
    public static String allocContainerProfileName(Context c, int n) {
        if (n <= 0) return null;
        String name = CONTAINER_PROFILE_PREFIX + n + "-"
                + Long.toString(System.currentTimeMillis(), 36) + "-"
                + CONTAINER_PROFILE_SEQ.incrementAndGet();
        synchronized (CONTAINER_PROFILE_NAMES) { CONTAINER_PROFILE_NAMES.put(n, name); }
        try {
            if (c != null) {
                android.content.SharedPreferences sp = c.getSharedPreferences(
                        "bolt_container_profiles", Context.MODE_PRIVATE);
                if (sp != null) sp.edit().putString("p" + n, name).commit();
            }
        } catch (Throwable ignored) {}
        // v1.4.37-beta102 (P1) — every open leaves the previous profile
        // orphaned on disk; sweep the orphans off the UI thread.
        scheduleContainerPrune(c);
        return name;
    }

    // v1.4.37-beta102 (P1) — THE ORPHAN SWEEP: every container open
    // allocates a brand-new profile, so old "bolt-cv2-*" profiles pile up
    // on disk (a Copy open also writes up to ~48 MB of main's storage into
    // each). Sweep the orphans: a profile registered in a WebView root's
    // pref_store (profile.list) whose name is in OUR namespace and is NOT
    // any slot's current mapping (persisted p<n> + the in-memory cache) →
    // its "Profile <k>" dir is deleted. Never a guess: unregistered dirs,
    // non-namespace names (legacy bolt-container-* and Default) and every
    // mapped name are untouched; a missing/big/unparsable registry skips
    // that root; at most 32 deletions per sweep. Runs on a background
    // thread (scheduleContainerPrune) — never on the UI thread.

    public static int pruneContainerProfiles(Context c) {
        return pruneContainerProfiles(c, null);
    }

    /** v1.4.37-beta105 (P2) — the same sweep with its freed-bytes tally
     *  ([bytesOut][0] += what the deletions removed). */
    public static int pruneContainerProfiles(Context c, final long[] bytesOut) {
        int removed = 0;
        PRUNE_EXTRA.set("");
        try {
            if (c == null) return 0;
            logRegistryOnce(c);   // beta106: the shape proof, once per process
            long pruneT0 = android.os.SystemClock.elapsedRealtime();
            int[] tally = {0, 0, 0};   // cands, untracked, grace
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null || !dataRoot.isDirectory()) return 0;
            java.util.HashSet<String> kept = new java.util.HashSet<>();
            synchronized (CONTAINER_PROFILE_NAMES) {
                kept.addAll(CONTAINER_PROFILE_NAMES.values());
            }
            // ... a LIVE tab names its profile even before its first build
            // (a workspace-restored container: not cached until buildWeb,
            // not on disk until the debounced save lands)
            kept.addAll(liveTabProfileNames());
            // v1.4.37-beta105 (P2) — THE REFERENCE LAW. beta104 kept every
            // profile a p<n> mapping named — but a CLOSED container's mapping
            // is exactly what goes stale, so dormant beta104 jars lived
            // forever. A name is now KEPT when something still references
            // it: a LIVE tab (the in-memory cache), a SAVED tab (tabs.json /
            // workspaces.json "cpn"), or a legacy saved tab carrying only a
            // "pid" (the mapping IS that tab's identity). Every other name in
            // our namespace is an orphan: its dir goes AND its stale mapping
            // goes with it (name-guarded — a slot re-mapped since is never
            // touched). An unreadable session file keeps everything: the
            // sweep never deletes on a guess.
            java.util.HashSet<Integer> legacySlots = new java.util.HashSet<>();
            java.util.HashSet<String> refs = savedContainerProfileRefs(c, legacySlots);
            // v1.4.37-beta106 (P1.3 — found by DeepReclaimTest): a SAVED tab's
            // reference keeps its profile whether or not a p<n> mapping
            // survives. beta105 folded refs into the kept set only THROUGH
            // the mapping loop, so a referenced name WITHOUT a mapping (a
            // restored backup, a lost prefs file) was swept as an orphan.
            if (refs != null) kept.addAll(refs);
            android.content.SharedPreferences sp = null;
            try {
                sp = c.getSharedPreferences(
                        "bolt_container_profiles", Context.MODE_PRIVATE);
            } catch (Throwable ignored) {}
            java.util.ArrayList<String[]> stale = new java.util.ArrayList<>();
            if (sp != null) {
                for (java.util.Map.Entry<String, ?> e : sp.getAll().entrySet()) {
                    if (e.getKey() == null || !e.getKey().startsWith("p")
                            || !(e.getValue() instanceof String)) continue;
                    String v = (String) e.getValue();
                    if (!v.startsWith(CONTAINER_PROFILE_PREFIX)) continue;
                    boolean keep = refs == null || kept.contains(v) || refs.contains(v);
                    if (!keep && e.getKey().length() > 1) {
                        try {
                            if (legacySlots.contains(
                                    Integer.parseInt(e.getKey().substring(1)))) keep = true;
                        } catch (Throwable ignored) {}
                    }
                    if (keep) kept.add(v);
                    else stale.add(new String[]{e.getKey(), v});
                }
            }
            java.io.File[] kids = dataRoot.listFiles();
            if (kids == null) return 0;
            for (java.io.File root : kids) {
                if (removed >= 32) break;
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                java.io.File registry = new java.io.File(root, "pref_store");
                if (!registry.isFile() || registry.length() <= 0
                        || registry.length() > 8L * 1024 * 1024) continue;
                org.json.JSONArray list = null;
                try {
                    byte[] raw = new byte[(int) registry.length()];
                    int off = 0;
                    java.io.FileInputStream in = new java.io.FileInputStream(registry);
                    try {
                        while (off < raw.length) {
                            int r = in.read(raw, off, raw.length - off);
                            if (r < 0) break;
                            off += r;
                        }
                    } finally { try { in.close(); } catch (Throwable ignored) {} }
                    org.json.JSONObject o = new org.json.JSONObject(
                            new String(raw, 0, off, java.nio.charset.StandardCharsets.UTF_8));
                    list = readProfileList(o);   // beta106: Chromium-true (nested) + flat
                } catch (Throwable ignored) {}
                if (list == null) continue;
                // v1.4.37-beta104 (A3): paths owned by a kept mapping are
                // never deleted, even if a legacy entry points at them.
                java.util.HashSet<String> keptPaths = new java.util.HashSet<>();
                int lim = Math.min(list.length(), 512);
                for (int i = 0; i < lim; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null) continue;
                    if (kept.contains(e.optString("name"))) {
                        String p = e.optString("path");
                        if (p != null && !p.isEmpty()) keptPaths.add(p);
                    }
                }
                for (int i = 0; i < lim && removed < 32; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null) continue;
                    String name = e.optString("name");
                    if (name == null || !name.startsWith(CONTAINER_PROFILE_PREFIX)) continue;
                    if (kept.contains(name)) continue;
                    String path = e.optString("path");
                    if (path == null || !com.bolt.browser.ui.BrowserActivity
                            .CONTAINER_PROFILE_DIR.matcher(path).matches()) continue;
                    java.io.File dir = new java.io.File(root, path);
                    if (!dir.isDirectory()) continue;
                    boolean live = false;
                    synchronized (CONTAINER_PROFILE_NAMES) {
                        live = CONTAINER_PROFILE_NAMES.containsValue(name);
                    }
                    if (live) continue;
                    tally[0]++;
                    if (bytesOut != null) bytesOut[0] += treeBytes(dir);
                    deleteTree(dir);
                    java.io.File ocd = containerProfileCacheDir(c, dir);
                    if (ocd != null) deleteTree(ocd);
                    if (!dir.exists()) {
                        removed++;
                        forgetContainerProfileDir(c, name);
                        // registry hygiene off the worker's back: Chromium's
                        // own removal (the dir is already gone — a no-op on
                        // disk; it erases the entry). A profile in use throws;
                        // the orphan was checked live above.
                        final String goneName = name;
                        try {
                            PROFILE_MAIN.post(() -> {
                                try { androidx.webkit.ProfileStore.getInstance()
                                        .deleteProfile(goneName); } catch (Throwable ignored) {}
                            });
                        } catch (Throwable ignored) {}
                    }
                }
                // v1.4.37-beta104 (A3) — THE LEGACY RECLAIM: registered
                // bolt-container-* profiles are abandoned (never reused by
                // beta101+); delete their dirs too (43 MB of old corpses).
                for (int i = 0; i < lim && removed < 32; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null) continue;
                    String lname = e.optString("name");
                    if (lname == null || !lname.startsWith(LEGACY_CONTAINER_PROFILE_PREFIX)) continue;
                    if (kept.contains(lname)) continue;
                    String lpath = e.optString("path");
                    if (lpath == null || keptPaths.contains(lpath)
                            || !com.bolt.browser.ui.BrowserActivity
                                    .CONTAINER_PROFILE_DIR.matcher(lpath).matches()) continue;
                    java.io.File ldir = new java.io.File(root, lpath);
                    if (!ldir.isDirectory()) continue;
                    boolean liveLegacy = false;
                    synchronized (CONTAINER_PROFILE_NAMES) {
                        liveLegacy = CONTAINER_PROFILE_NAMES.containsValue(lname);
                    }
                    if (liveLegacy) continue;
                    tally[0]++;
                    if (bytesOut != null) bytesOut[0] += treeBytes(ldir);
                    deleteTree(ldir);
                    if (!ldir.exists()) removed++;
                }
                // v1.4.37-beta106 (P1.3) — UNTRACKED DIRS. A "Profile <n>"
                // dir this registry does not list is not a profile Chromium
                // can reach: its store is rebuilt from this very file, so on
                // the next open of that name it creates a NEW dir — the old
                // one is dead weight forever (the beta92-105 sweep never
                // saw them: its candidates came from the registry alone,
                // and it read the registry wrong). Law: readable registry +
                // readable session → every unlisted "Profile <n>" dir goes,
                // EXCEPT a dir our own record ties to a referenced name and
                // a dir younger than the grace window (Chromium flushes a
                // new entry within ~1 s; 15 s is the margin).
                java.util.HashSet<String> tracked = new java.util.HashSet<>();
                for (int i = 0; i < lim; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e != null) tracked.add(e.optString("path"));
                }
                java.util.HashSet<String> recordedKept = new java.util.HashSet<>();
                try {
                    android.content.SharedPreferences rp = dirPrefs(c);
                    if (rp != null) {
                        for (java.util.Map.Entry<String, ?> e : rp.getAll().entrySet()) {
                            if (e.getValue() instanceof String && kept.contains(e.getKey())) {
                                String r = (String) e.getValue();
                                int sl = r.lastIndexOf('/');
                                if (sl > 0) recordedKept.add(r.substring(sl + 1));
                            }
                        }
                    }
                } catch (Throwable ignored) {}
                java.io.File[] ds = root.listFiles();
                if (ds != null && refs != null) {
                    long now = System.currentTimeMillis();
                    for (java.io.File d : ds) {
                        if (removed >= 32) break;
                        if (!d.isDirectory() || !com.bolt.browser.ui.BrowserActivity
                                .CONTAINER_PROFILE_DIR.matcher(d.getName()).matches()) continue;
                        if (tracked.contains(d.getName()) || recordedKept.contains(d.getName())) continue;
                        long age = now - d.lastModified();
                        if (age >= 0 && age < PRUNE_GRACE_MS) { tally[2]++; continue; }
                        if (bytesOut != null) bytesOut[0] += treeBytes(d);
                        deleteTree(d);
                        java.io.File ucd = containerProfileCacheDir(c, d);
                        if (ucd != null) deleteTree(ucd);
                        if (!d.exists()) { removed++; tally[1]++; }
                    }
                }
            }
            // v1.4.37-beta105 (P2) — the stale mappings follow their orphans
            // out of the table (freed slots stop reserving an identity)
            if (sp != null && refs != null) {
                for (String[] sv : stale) {
                    try {
                        String cur = sp.getString(sv[0], null);
                        if (cur != null && cur.equals(sv[1])) {
                            sp.edit().remove(sv[0]).commit();
                        }
                    } catch (Throwable ignored) {}
                }
            }
            PRUNE_EXTRA.set(" cands=" + tally[0] + " untracked=" + tally[1]
                    + " grace=" + tally[2] + " registry=" + rootRegistryShape(dataRoot)
                    + " ms=" + (android.os.SystemClock.elapsedRealtime() - pruneT0));
        } catch (Throwable ignored) {}
        return removed;
    }

    /** the grace window for an untracked "Profile <n>" dir (the time
     *  Chromium's registry may lag its creation). */
    static final long PRUNE_GRACE_MS = 15000L;

    /** the sweep's extra fields (cands/untracked/grace/registry/ms) — the
     *  caller appends them to its diag line. */
    private static final java.util.concurrent.atomic.AtomicReference<String> PRUNE_EXTRA =
            new java.util.concurrent.atomic.AtomicReference<>("");

    /** the last sweep's extra fields ("" when none ran). */
    public static String pruneExtra() {
        String x = PRUNE_EXTRA.get();
        return x == null ? "" : x;
    }

    /** the registry shape of the first app_webview* root (for the prune
     *  line): nested|flat|none|unreadable|absent. */
    private static String rootRegistryShape(java.io.File dataRoot) {
        try {
            java.io.File[] kids = dataRoot == null ? null : dataRoot.listFiles();
            if (kids == null) return "absent";
            for (java.io.File root : kids) {
                if (root.isDirectory() && isWebViewRootName(root.getName()))
                    return registryShape(root);
            }
        } catch (Throwable ignored) {}
        return "absent";
    }

    /** v1.4.37-beta104 (A3) — app-start sweep (reclaims legacy corpses even
     *  before the next container open; still off the UI thread). */
    public static void sweepContainerProfiles(Context c) {
        scheduleContainerPrune(c);
    }

    /** prune off the UI thread (allocContainerProfileName calls this). */
    private static void scheduleContainerPrune(final Context c) {
        try {
            final Context app = c.getApplicationContext() == null
                    ? c : c.getApplicationContext();
            Thread th = new Thread(() -> {
                final long[] freed = {0L};
                int r = pruneContainerProfiles(app, freed);
                try {
                    com.bolt.browser.util.Diag.log(app,
                            "container profiles prune removed=" + r + pruneExtra()
                                    + " freedBytes=" + freed[0]);
                } catch (Throwable ignored) {}
            }, "bolt-profile-prune");
            th.setDaemon(true);
            th.start();
        } catch (Throwable ignored) {}
    }

    // ------------------------------------------------------------ v1.4.37-beta105 (P2)
    // THE CLOSE LAW (the owner's law: "undo tab is enough for accidental
    // closes"). beta104 made a container's identity PERMANENT — a closed
    // container kept its profile dir and its slot forever, and the picker
    // offered to reopen it. Now a closed container is GONE: its WebView
    // profile directory is reclaimed AT ONCE (not lazily, not at the next
    // open — target: gone within 5 s), its slot is freed, and the reopen
    // door is retired. The undo snackbar still restores the TAB — on a
    // brand-new, empty jar (an honest toast says so). The prune sweep above
    // stays as the edge-case catcher, and it is REFERENCE-based now: a
    // profile no live or saved tab names any more is an orphan, mapping or
    // no mapping — which is also what reclaims the beta104-era dormant jars
    // on a device's first beta105 launch. A workspace switch is NOT a close:
    // its tabs are saved into the space's record first and close with
    // keepIdentity=true, so their identities survive.

    /** the main-thread poster for the @UiThread ProfileStore calls (the
     *  beta85 law: ProfileStore off the UI thread throws). */
    private static final android.os.Handler PROFILE_MAIN =
            new android.os.Handler(android.os.Looper.getMainLooper());

    /** v1.4.37-beta105 (P2) — every container profile name a SAVED tab still
     *  references: the "cpn" values in tabs.json (the live session on disk)
     *  and in every space's "tabs" in workspaces.json. [legacySlotsOut]
     *  collects the slots ("pid") of saved tabs that carry NO valid cpn — a
     *  legacy tab's identity IS its slot's mapping. Returns null when a file
     *  exists but cannot be parsed — the sweep then keeps everything (never
     *  a guess). */
    public static java.util.HashSet<String> savedContainerProfileRefs(Context c,
            java.util.HashSet<Integer> legacySlotsOut) {
        java.util.HashSet<String> out = new java.util.HashSet<>();
        java.io.File dir = null;
        try { dir = c.getFilesDir(); } catch (Throwable ignored) {}
        if (dir == null) return null;
        for (String fn : new String[]{"tabs.json", "workspaces.json"}) {
            java.io.File f = new java.io.File(dir, fn);
            if (!f.isFile()) continue;
            String txt = null;
            try { txt = com.bolt.browser.util.Fx.readText(f); } catch (Throwable ignored) {}
            if (txt == null) return null;
            org.json.JSONArray arr;
            try {
                arr = new org.json.JSONArray(txt);
            } catch (Throwable t) {
                return null;
            }
            for (int i = 0; i < arr.length(); i++) {
                org.json.JSONObject o = arr.optJSONObject(i);
                if (o == null) continue;
                org.json.JSONArray tabs = null;
                if (o.has("tabs")) tabs = o.optJSONArray("tabs");
                if (tabs != null) {
                    for (int k = 0; k < tabs.length(); k++) {
                        org.json.JSONObject to = tabs.optJSONObject(k);
                        if (to != null) collectTabRef(to, out, legacySlotsOut);
                    }
                } else {
                    collectTabRef(o, out, legacySlotsOut);
                }
            }
        }
        return out;
    }

    private static void collectTabRef(org.json.JSONObject to,
            java.util.HashSet<String> out, java.util.HashSet<Integer> legacySlotsOut) {
        String cpn = to.optString("cpn", "");
        if (cpn.startsWith(CONTAINER_PROFILE_PREFIX) && cpn.length() <= 128) {
            out.add(cpn);
            return;
        }
        int pid = to.optInt("pid", 0);
        if (pid >= 1 && pid <= 20 && legacySlotsOut != null) legacySlotsOut.add(pid);
    }

    /** v1.4.37-beta106 (P1.3) — OUR OWN RECORD: profile name →
     *  "<rootName>/Profile <n>", written the moment Chromium creates the
     *  dir (the dir-diff beta100 proved deterministic on the owner's device:
     *  `container seed … dir=Profile 15 via=new-dir`). beta92-105 asked
     *  Chromium's pref_store for the dir at close — a file whose shape the
     *  app had read wrong since beta92 (readProfileList). The record makes
     *  the close independent of Chromium's registry format for good; the
     *  registry stays the fallback for profiles that pre-date it. */
    private static final String DIR_PREFS = "bolt_container_profile_dirs";
    private static final java.util.regex.Pattern RECORD_DIR =
            java.util.regex.Pattern.compile("app_webview[A-Za-z0-9_]{0,32}/Profile [0-9]{1,9}");

    static android.content.SharedPreferences dirPrefs(Context c) {
        try {
            return c.getSharedPreferences(DIR_PREFS, Context.MODE_PRIVATE);
        } catch (Throwable ignored) { return null; }
    }

    static void recordContainerProfileDir(Context c, String name,
            java.util.HashMap<String, java.util.HashSet<String>> before) {
        try {
            if (c == null || name == null || before == null) return;
            java.io.File dir = newestProfileDirSince(c.getFilesDir().getParentFile(), before);
            if (dir == null || dir.getParentFile() == null) return;
            String rec = dir.getParentFile().getName() + "/" + dir.getName();
            if (!RECORD_DIR.matcher(rec).matches()) return;
            android.content.SharedPreferences sp = dirPrefs(c);
            if (sp != null) sp.edit().putString(name, rec).apply();
        } catch (Throwable ignored) {}
    }

    /** the "Profile <n>" dir that appeared since [before] across every
     *  app_webview* root (the newest when several did), or null. */
    static java.io.File newestProfileDirSince(java.io.File dataRoot,
            java.util.HashMap<String, java.util.HashSet<String>> before) {
        java.io.File best = null;
        long bestAt = -1L;
        try {
            java.io.File[] kids = dataRoot == null ? null : dataRoot.listFiles();
            if (kids == null) return null;
            for (java.io.File root : kids) {
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                java.util.HashSet<String> was = before.get(root.getName());
                java.io.File[] ds = root.listFiles();
                if (ds == null) continue;
                for (java.io.File d : ds) {
                    if (!d.isDirectory() || !com.bolt.browser.ui.BrowserActivity
                            .CONTAINER_PROFILE_DIR.matcher(d.getName()).matches()) continue;
                    if (was != null && was.contains(d.getName())) continue;
                    long at = d.lastModified();
                    if (at > bestAt) { bestAt = at; best = d; }
                }
            }
        } catch (Throwable ignored) {}
        return best;
    }

    static void forgetContainerProfileDir(Context c, String name) {
        try {
            android.content.SharedPreferences sp = dirPrefs(c);
            if (sp != null && name != null) sp.edit().remove(name).apply();
        } catch (Throwable ignored) {}
    }

    /** every "Profile <n>" dir of every root (the family a name belongs to
     *  when its own dir is unknown). */
    static java.util.ArrayList<java.io.File> allProfileDirs(java.io.File dataRoot) {
        java.util.ArrayList<java.io.File> out = new java.util.ArrayList<>();
        try {
            java.io.File[] kids = dataRoot == null ? null : dataRoot.listFiles();
            if (kids == null) return out;
            for (java.io.File root : kids) {
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                java.io.File[] ds = root.listFiles();
                if (ds == null) continue;
                for (java.io.File d : ds) {
                    if (d.isDirectory() && com.bolt.browser.ui.BrowserActivity
                            .CONTAINER_PROFILE_DIR.matcher(d.getName()).matches()) out.add(d);
                }
            }
        } catch (Throwable ignored) {}
        return out;
    }

    static long profileDirsBytes(java.io.File dataRoot) {
        long n = 0;
        for (java.io.File d : allProfileDirs(dataRoot)) n += treeBytes(d);
        return n;
    }

    /** v1.4.37-beta106 (P1.3) — THE REGISTRY READER, Chromium-true. WebView's
     *  pref_store is a JsonPrefStore and every pref is stored BY DOTTED PATH
     *  (components/prefs/json_pref_store.cc: prefs_.SetByDottedPath(key,…)),
     *  so the list pref "profile.list" (android_webview/browser/
     *  aw_browser_context_store.h: constexpr char kProfileListPref[]) lives
     *  NESTED: {"profile":{"list":[{"name":…,"path":"Profile 15"}],
     *  "counter":N}}. beta92-105 read a flat top-level "profile.list" — null
     *  on every real device (the Robolectric fixtures mirrored the flat
     *  belief, so every probe confirmed the app, not Chromium): the owner's
     *  beta105 log — `container close … delete=0 freedBytes=0 via=none` x7
     *  and `container profiles prune removed=0` at every open. Both shapes
     *  are read; the flat one stays for the fixtures / a future format. */
    public static org.json.JSONArray readProfileList(org.json.JSONObject o) {
        try {
            if (o == null) return null;
            org.json.JSONObject p = o.optJSONObject("profile");
            if (p != null) {
                org.json.JSONArray l = p.optJSONArray("list");
                if (l != null) return l;
            }
        } catch (Throwable ignored) {}
        return o.optJSONArray("profile.list");
    }

    /** the parsed registry of [root] (null = absent, empty, oversized or
     *  unparsable — never a guess). */
    public static org.json.JSONObject readRegistry(java.io.File root) {
        try {
            if (root == null) return null;
            java.io.File registry = new java.io.File(root, "pref_store");
            if (!registry.isFile() || registry.length() <= 0
                    || registry.length() > 8L * 1024 * 1024) return null;
            byte[] raw = new byte[(int) registry.length()];
            int off = 0;
            java.io.FileInputStream in = new java.io.FileInputStream(registry);
            try {
                while (off < raw.length) {
                    int r = in.read(raw, off, raw.length - off);
                    if (r < 0) break;
                    off += r;
                }
            } finally { try { in.close(); } catch (Throwable ignored) {} }
            return new org.json.JSONObject(new String(raw, 0, off,
                    java.nio.charset.StandardCharsets.UTF_8));
        } catch (Throwable ignored) { return null; }
    }

    /** "nested" (Chromium's shape), "flat" (the legacy belief), "none" (no
     *  list) or "unreadable". */
    public static String registryShape(java.io.File root) {
        org.json.JSONObject o = readRegistry(root);
        if (o == null) return "unreadable";
        if (o.optJSONObject("profile") != null
                && o.optJSONObject("profile").optJSONArray("list") != null) return "nested";
        if (o.optJSONArray("profile.list") != null) return "flat";
        return "none";
    }

    private static final java.util.HashSet<String> REGISTRY_LOGGED =
            new java.util.HashSet<>();

    /** the proof line, once per process per root — counts only, never a
     *  name: `container registry root=app_webview bytes=N shape=nested
     *  entries=N counter=N paths=rel|abs|mixed`. This is the line that
     *  names the next corpse if a device's registry ever differs. */
    public static void logRegistryOnce(Context c) {
        try {
            if (c == null) return;
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            java.io.File[] kids = dataRoot == null ? null : dataRoot.listFiles();
            if (kids == null) return;
            for (java.io.File root : kids) {
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                synchronized (REGISTRY_LOGGED) {
                    if (!REGISTRY_LOGGED.add(root.getName())) continue;
                }
                java.io.File registry = new java.io.File(root, "pref_store");
                org.json.JSONObject o = readRegistry(root);
                org.json.JSONArray list = o == null ? null : readProfileList(o);
                int n = list == null ? 0 : list.length();
                int rel = 0, abs = 0;
                int lim = Math.min(n, 512);
                for (int i = 0; i < lim; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    String p = e == null ? null : e.optString("path", "");
                    if (p == null || p.isEmpty()) continue;
                    if (com.bolt.browser.ui.BrowserActivity.CONTAINER_PROFILE_DIR
                            .matcher(p).matches()) rel++;
                    else abs++;
                }
                long bytes = registry.isFile() ? registry.length() : -1L;
                com.bolt.browser.util.Diag.log(c, "container registry root=" + root.getName()
                        + " bytes=" + bytes + " shape=" + registryShape(root)
                        + " entries=" + n
                        + " counter=" + (o == null ? -1 : o.optInt("profile.counter",
                                o.optJSONObject("profile") == null ? -1
                                        : o.optJSONObject("profile").optInt("counter", -1)))
                        + " paths=" + (abs == 0 ? "rel" : rel == 0 ? "abs" : "mixed"));
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta105 (P2) — the registered dir of profile [name] across
     *  every app_webview* root (pref_store's profile.list), or null. */
    public static java.io.File containerProfileDir(Context c, String name) {
        try {
            if (c == null || name == null) return null;
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null) return null;
            // v1.4.37-beta106 — OUR record first (a dir that is gone is no record)
            try {
                android.content.SharedPreferences rp = dirPrefs(c);
                String rec = rp == null ? null : rp.getString(name, null);
                if (rec != null && rec.length() <= 160 && RECORD_DIR.matcher(rec).matches()) {
                    java.io.File rd = new java.io.File(dataRoot, rec);
                    if (rd.isDirectory()) return rd;
                }
            } catch (Throwable ignored) {}
            java.io.File[] kids = dataRoot.listFiles();
            if (kids == null) return null;
            for (java.io.File root : kids) {
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                java.io.File registry = new java.io.File(root, "pref_store");
                if (!registry.isFile() || registry.length() <= 0
                        || registry.length() > 8L * 1024 * 1024) continue;
                org.json.JSONArray list = null;
                try {
                    byte[] raw = new byte[(int) registry.length()];
                    int off = 0;
                    java.io.FileInputStream in = new java.io.FileInputStream(registry);
                    try {
                        while (off < raw.length) {
                            int r = in.read(raw, off, raw.length - off);
                            if (r < 0) break;
                            off += r;
                        }
                    } finally { try { in.close(); } catch (Throwable ignored) {} }
                    org.json.JSONObject o = new org.json.JSONObject(
                            new String(raw, 0, off, java.nio.charset.StandardCharsets.UTF_8));
                    list = readProfileList(o);   // beta106: Chromium-true (nested) + flat
                } catch (Throwable ignored) {}
                if (list == null) continue;
                int lim = Math.min(list.length(), 512);
                for (int i = 0; i < lim; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e == null || !name.equals(e.optString("name"))) continue;
                    String path = e.optString("path");
                    if (path == null || !com.bolt.browser.ui.BrowserActivity
                            .CONTAINER_PROFILE_DIR.matcher(path).matches()) continue;
                    java.io.File dir = new java.io.File(root, path);
                    if (dir.isDirectory()) return dir;
                }
            }
        } catch (Throwable ignored) {}
        return null;
    }

    /** bytes under a tree (0 when absent/unreadable). */
    public static long treeBytes(java.io.File f) {
        long total = 0L;
        try {
            if (f == null || !f.exists()) return 0L;
            // v1.4.37-beta106 (P1.6): BLOCKS — the unit Android's Settings
            // figure counts (beta105's freedBytes were logical bytes)
            total = com.bolt.browser.util.StorageTruth.nodeBytes(f);
            if (f.isDirectory()) {
                java.io.File[] kids = f.listFiles();
                if (kids != null) for (java.io.File k : kids) total += treeBytes(k);
            }
        } catch (Throwable ignored) {}
        return total;
    }

    /** v1.4.37-beta105 (P2) — NAME-GUARDED forget: p<n> and the in-memory
     *  cache entry go ONLY while they still hold [name] — a newer open on
     *  the same slot is never touched. */
    public static void forgetContainerProfile(Context c, int n, String name) {
        if (n <= 0 || name == null) return;
        try {
            synchronized (CONTAINER_PROFILE_NAMES) {
                if (name.equals(CONTAINER_PROFILE_NAMES.get(n))) {
                    CONTAINER_PROFILE_NAMES.remove(n);
                }
            }
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            if (sp != null && name.equals(sp.getString("p" + n, null))) {
                sp.edit().remove("p" + n).commit();
            }
        } catch (Throwable ignored) {}
    }

    /** the profile names every LIVE tab rides (the undo stash excluded —
     *  its profile is being reclaimed). Never builds the TabManager. */
    public static java.util.HashSet<String> liveTabProfileNames() {
        java.util.HashSet<String> out = new java.util.HashSet<>();
        try {
            TabManager tm = TabManager.peek();
            if (tm == null) return out;
            synchronized (tm.tabs) {
                for (int i = 0; i < tm.tabs.size(); i++) {
                    Tab t = tm.tabs.get(i);
                    if (t != null && t.containerProfile != null
                            && t.containerProfile.startsWith(CONTAINER_PROFILE_PREFIX)) {
                        out.add(t.containerProfile);
                    }
                }
            }
        } catch (Throwable ignored) {}
        return out;
    }

    /** true when a LIVE tab still rides [name] (the shared-slot case). */
    private static boolean liveTabUsesProfile(String name) {
        try {
            TabManager tm = TabManager.peek();
            if (tm == null) return false;
            synchronized (tm.tabs) {
                for (int i = 0; i < tm.tabs.size(); i++) {
                    Tab t = tm.tabs.get(i);
                    if (t != null && name.equals(t.containerProfile)) return true;
                }
            }
        } catch (Throwable ignored) {}
        return false;
    }

    /** v1.4.37-beta105 (P2) — THE RECLAIM JOB. Runs the moment a container
     *  tab closes (its WebView is already destroyed): forget the slot's
     *  mapping (name-guarded) → measure the profile dir → delete it through
     *  the profile API on the UI thread (@UiThread) → bounded wait → the
     *  direct tree delete as the fallback. A profile another live tab still
     *  rides is KEPT (delete=0 shared=1). The diag line names the outcome:
     *  container close n=<slot> profile=<name> delete=1|0 freedBytes=<bytes>
     *  via=api|tree|none shared=0|1 ms=<elapsed>.
     *  v1.4.37-beta106 (P1.3): the API delete is NEVER gated on the dir any
     *  more (beta105 returned via=none before it whenever the registry
     *  lookup failed — the owner's x7); the dir comes from OUR record first
     *  (see recordContainerProfileDir), the registry second; freedBytes is
     *  the measured before-minus-after of the profile's dir (dir=known) or
     *  of the whole "Profile <n>" family (dir=unknown); the line names its
     *  trigger (why=close|close-all|…). */
    /** v1.4.37-beta107 (P1.3) — THE DANGLING PROFILE PREFS: Chromium keeps
     *  a SharedPreferences file per profile (named by its relative path,
     *  e.g. "Profile 15"); profiles deleted before the close law called
     *  deleteProfile (the beta92-105 era) left their prefs files behind.
     *  A prefs file whose profile dir is gone AND whose name no registry
     *  or record names is dead weight — it goes. Never touches the
     *  default profile's prefs. Returns the freed bytes. */
    /** a per-profile prefs file name (the ".xml" stripped): an optional
     *  package/root prefix, then the profile DIR name. Group 2 = the dir. */
    private static final java.util.regex.Pattern PROFILE_PREF_NAME =
            java.util.regex.Pattern.compile("([A-Za-z0-9_.]+_)?(Profile [0-9]{1,9})");

    public static long sweepDanglingProfilePrefs(Context c) {
        long freed = 0L;
        try {
            if (c == null) return 0L;
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null) return 0L;
            // every dir name a registry or OUR record can still name
            java.util.HashSet<String> known = new java.util.HashSet<>();
            java.io.File[] roots = dataRoot.listFiles();
            if (roots != null) for (java.io.File root : roots) {
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                org.json.JSONObject reg = readRegistry(root);
                org.json.JSONArray list = reg == null ? null : readProfileList(reg);
                if (list != null) {
                    for (int i = 0; i < Math.min(list.length(), 512); i++) {
                        org.json.JSONObject e = list.optJSONObject(i);
                        if (e != null) known.add(e.optString("path"));
                    }
                }
                java.io.File[] kids = root.listFiles();
                if (kids != null) for (java.io.File k : kids) known.add(k.getName());
            }
            android.content.SharedPreferences rp = dirPrefs(c);
            if (rp != null) {
                for (java.util.Map.Entry<String, ?> e : rp.getAll().entrySet()) {
                    if (e.getValue() instanceof String) {
                        String r = (String) e.getValue();
                        int sl = r.lastIndexOf('/');
                        if (sl > 0) known.add(r.substring(sl + 1));
                    }
                }
            }
            java.io.File sp = new java.io.File(dataRoot, "shared_prefs");
            java.io.File[] fs = sp.listFiles();
            if (fs == null) return 0L;
            int n = 0;
            for (java.io.File f : fs) {
                String nm = f.getName();
                if (!f.isFile() || !nm.endsWith(".xml")) continue;
                String dirName = nm.substring(0, nm.length() - 4);
                // beta108: the file name may carry a package/root prefix
                // ("<pkg>_app_webview_Profile 12") — the DIR name is what
                // the registries and our record know, so match the tail
                java.util.regex.Matcher pm = PROFILE_PREF_NAME.matcher(dirName);
                if (!pm.matches()) continue;
                dirName = pm.group(2);
                if (known.contains(dirName)) continue;
                long b = com.bolt.browser.util.StorageTruth.nodeBytes(f);
                if (f.delete()) { freed += b; n++; }
            }
            if (n > 0) try {
                com.bolt.browser.util.Diag.log(c, "profile prefs sweep removed=" + n
                        + " freedBytes=" + freed);
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
        return freed;
    }

    /** v1.4.37-beta107 (P3) — THE INACTIVE-CONTAINER DIET: a profile a
     *  SAVED tab still references but no LIVE tab rides (kept=1 — saved in
     *  another workspace) keeps its LOGIN STATE but not its caches. The
     *  cache-class subtrees INSIDE its profile dir go (Cache, Code Cache,
     *  GPU/shader, media — never Cookies, Local Storage, IndexedDB or the
     *  Service Worker store: the container must still be logged in when
     *  the workspace comes back). Returns {profiles trimmed, bytes freed}. */
    public static long[] trimSavedContainerCaches(Context c) {
        long trimmed = 0L, freed = 0L;
        try {
            if (c == null) return new long[]{0L, 0L};
            java.util.HashSet<String> live = liveTabProfileNames();
            java.util.HashSet<Integer> legacySlots = new java.util.HashSet<>();
            java.util.HashSet<String> refs = savedContainerProfileRefs(c, legacySlots);
            if (refs == null) return new long[]{0L, 0L};   // unreadable session: never a guess
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            // the mapped slots first (their diag line names the slot), then
            // any referenced name whose mapping is gone (slot=-1)
            java.util.LinkedHashMap<Integer, String> slots = new java.util.LinkedHashMap<>();
            try {
                for (java.util.Map.Entry<String, ?> e : sp.getAll().entrySet()) {
                    String k = e.getKey();
                    if (k == null || !k.startsWith("p") || !(e.getValue() instanceof String)) continue;
                    try { slots.put(Integer.parseInt(k.substring(1)), (String) e.getValue()); }
                    catch (Throwable ignored) {}
                }
            } catch (Throwable ignored) {}
            java.util.HashSet<String> done = new java.util.HashSet<>();
            for (java.util.Map.Entry<Integer, String> e : slots.entrySet()) {
                String name = e.getValue();
                if (name == null || !name.startsWith(CONTAINER_PROFILE_PREFIX)) continue;
                if (live.contains(name) || !refs.contains(name) || !done.add(name)) continue;
                java.io.File dir = containerProfileDir(c, name);
                if (dir == null) continue;
                long f = trimProfileCaches(dir);
                // v1.4.37-beta110 (P6.2) — THE REAL CACHE DIR: Chromium lays
                // the profile's HTTP cache at <cacheDir>/Profile N (Android
                // "Cache", the owner's ~7 MB per container). The old trim
                // only looked inside files/app_webview*/Profile N and
                // answered trimmed=0 while the cache sat in cacheDir.
                f += trimProfileCacheDir(c, dir);
                if (f > 0) {
                    trimmed++;
                    freed += f;
                    try {
                        com.bolt.browser.util.Diag.log(c, "profile trim n=" + e.getKey()
                                + " kept=1 freedBytes=" + f);
                    } catch (Throwable ignored) {}
                }
            }
            for (String name : refs) {
                if (name == null || live.contains(name) || done.contains(name)) continue;
                java.io.File dir = containerProfileDir(c, name);
                if (dir == null) continue;
                long f = trimProfileCaches(dir);
                f += trimProfileCacheDir(c, dir);
                if (f > 0) {
                    trimmed++;
                    freed += f;
                    try {
                        com.bolt.browser.util.Diag.log(c, "profile trim n=-1 kept=1 freedBytes=" + f);
                } catch (Throwable ignored) {}
            }
        }
            // beta108: the summary line ALWAYS — kept= names how many saved
            // containers the diet considered, trimmed= how many had caches
            // (0 is the honest answer when their dirs carry no cache-class)
            int keptN = 0;
            for (String nm : refs) if (!live.contains(nm) && nm != null) keptN++;
            try {
                com.bolt.browser.util.Diag.log(c, "profile trim kept=" + keptN
                        + " trimmed=" + trimmed + " freedBytes=" + freed);
            } catch (Throwable ignored) {}
    } catch (Throwable ignored) {}
    return new long[]{trimmed, freed};
    }

    /** v1.4.37-beta110 (P6.2) — trim the profile's REAL cache dir (cacheDir/
     *  Profile N — entirely cache-class, so the whole tree goes) and return
     *  the honest block-accurate bytes freed. 0 when absent. */
    static long trimProfileCacheDir(Context c, java.io.File profileDir) {
        long freed = 0L;
        try {
            java.io.File cd = containerProfileCacheDir(c, profileDir);
            if (cd == null || !cd.isDirectory()) return 0L;
            freed = treeBytes(cd);
            deleteTree(cd);
        } catch (Throwable ignored) {}
        return freed;
    }

    /** the cache-class subtrees INSIDE one profile dir (the login state
     *  survives: Cookies, Local Storage, IndexedDB, Service Worker). */
    static long trimProfileCaches(java.io.File profileDir) {
        long freed = 0L;
        try {
            java.io.File[] kids = profileDir.listFiles();
            if (kids == null) return 0L;
            for (java.io.File k : kids) {
                String n = k.getName();
                boolean cacheClass = n.equals("Cache") || n.equals("HTTP Cache")
                        || n.equals("Code Cache") || n.equals("GPUCache")
                        || n.equals("GrShaderCache") || n.equals("ShaderCache")
                        || n.equals("Media Cache") || n.equals("GraphiteDawnCache");
                if (!cacheClass || !k.isDirectory()) continue;
                freed += treeBytes(k);
                deleteTree(k);
            }
        } catch (Throwable ignored) {}
        return freed;
    }

    /** v1.4.37-beta106 — the profile's CACHE dir: Chromium lays a named
     *  profile's HTTP cache at <cacheDir>/<relative path> (BuildCachePath) —
     *  Android "Cache", ~7 MB per container on the owner's device. Only a
     *  "Profile <n>" name is ever resolved; null otherwise. */
    static java.io.File containerProfileCacheDir(Context c, java.io.File profileDir) {
        try {
            if (c == null || profileDir == null) return null;
            String rel = profileDir.getName();
            if (!com.bolt.browser.ui.BrowserActivity.CONTAINER_PROFILE_DIR
                    .matcher(rel).matches()) return null;
            java.io.File cd = new File(c.getCacheDir(), rel);
            return cd.isDirectory() ? cd : null;
        } catch (Throwable ignored) { return null; }
    }

    public static void reclaimContainerProfile(final Context c, final int n,
            final String name, final String why) {
        if (c == null || name == null || n <= 0
                || !name.startsWith(CONTAINER_PROFILE_PREFIX)) return;
        final Context app = c.getApplicationContext() == null ? c : c.getApplicationContext();
        try {
            Thread th = new Thread(() -> {
                final long t0 = android.os.SystemClock.elapsedRealtime();
                try {
                    logRegistryOnce(app);   // beta106: the shape proof, once per process
                    // the shared-slot check comes FIRST: a sibling tab still
                    // riding the name keeps the profile AND its mapping
                    if (liveTabUsesProfile(name)) {
                        com.bolt.browser.util.Diag.log(app, "container close n=" + n
                                + " profile=" + name + " delete=0 freedBytes=0 shared=1"
                                + " via=kept ms=" + (android.os.SystemClock.elapsedRealtime() - t0));
                        return;
                    }
                    forgetContainerProfile(app, n, name);
                    final java.io.File dir = containerProfileDir(app, name);
                    final boolean known = dir != null;
                    // THE MEASURE, BEFORE: real bytes on disk (the profile's
                    // own dir when it is known; the whole "Profile <n>" family
                    // when it is not — the delta is still a measurement, never
                    // an estimate)
                    final long before = known ? treeBytes(dir)
                            : profileDirsBytes(app.getFilesDir().getParentFile());
                    // v1.4.37-beta106 — THE DIRECTORY WORK STAYS ON THIS WORKER. The
                    // profile's dir and its cache dir go HERE first; the UI-thread
                    // API call below then only closes Chromium's bookkeeping (its
                    // own recursive delete finds nothing — base::DeletePathRecursively
                    // answers true for a missing path: file_util_posix.cc DoDeleteFile,
                    //  ENOENT -> 0, so DeleteContext's CHECK holds). beta105 let the
                    // API do the deletion ON THE UI THREAD: a visible stall at every
                    // close on a low-end device.
                    final java.io.File cacheDir = known
                            ? containerProfileCacheDir(app, dir) : null;
                    final long cacheBefore = cacheDir == null ? 0L : treeBytes(cacheDir);
                    if (known) {
                        deleteTree(dir);
                        if (cacheDir != null) deleteTree(cacheDir);
                    }
                    final java.util.concurrent.CountDownLatch done =
                            new java.util.concurrent.CountDownLatch(1);
                    final boolean[] api = {false};
                    boolean posted = false;
                    try {
                        posted = PROFILE_MAIN.post(() -> {
                            try {
                                // the list mutates on the UI thread only: a tab that
                                // re-entered between the worker's check and this call
                                // (an undo, a switch back) keeps its profile
                                if (!liveTabUsesProfile(name)) {
                                    androidx.webkit.ProfileStore ps =
                                            androidx.webkit.ProfileStore.getInstance();
                                    api[0] = ps != null && ps.deleteProfile(name);
                                }
                            } catch (Throwable ignored) {
                            } finally { done.countDown(); }
                        });
                    } catch (Throwable ignored) {}
                    if (posted) {
                        try { done.await(1500L, java.util.concurrent.TimeUnit.MILLISECONDS); }
                        catch (InterruptedException ignored) {}
                    }
                    String via;
                    boolean gone;
                    long after;
                    if (known) {
                        // the API may finish its directory removal on its own
                        // thread — give it a bounded head start before the tree
                        long deadline = android.os.SystemClock.elapsedRealtime() + 2000L;
                        while (api[0] && dir.exists()
                                && android.os.SystemClock.elapsedRealtime() < deadline) {
                            try { Thread.sleep(40L); } catch (InterruptedException ignored) {}
                        }
                        if (dir.exists()) {
                            // a live tab re-entered while the worker was deleting:
                            // the profile is rebuilt on its next build — say so
                            if (liveTabUsesProfile(name)) {
                                com.bolt.browser.util.Diag.log(app, "container close n=" + n
                                        + " profile=" + name + " delete=0 freedBytes=0 shared=1"
                                        + " via=race ms=" + (android.os.SystemClock.elapsedRealtime() - t0));
                                return;
                            }
                            deleteTree(dir);
                        }
                        gone = !dir.exists();
                        via = gone ? (api[0] ? "tree+api" : "tree") : "tree-partial";
                        after = gone ? 0L : treeBytes(dir);
                    } else {
                        gone = api[0];
                        after = profileDirsBytes(app.getFilesDir().getParentFile());
                        via = api[0] ? "api" : "none";
                    }
                    final long freed = Math.max(0L, before - after);
                    if (gone) forgetContainerProfileDir(app, name);
                    com.bolt.browser.util.Diag.log(app, "container close n=" + n
                            + " profile=" + name
                            + " delete=" + (gone ? 1 : 0)
                            + " freedBytes=" + freed
                            + " via=" + via
                            + " api=" + (api[0] ? 1 : 0)
                            + " dir=" + (known ? "known" : "unknown")
                            + " cacheBytes=" + cacheBefore
                            + " why=" + why
                            + " ms=" + (android.os.SystemClock.elapsedRealtime() - t0));
                    // v1.4.37-beta106 (P1.1) — the breakdown AFTER each
                    // container close (off this thread's back: parked 1.2 s,
                    // rate-limited; the owner's "Data after close" reading)
                    if (gone) com.bolt.browser.util.StorageTruth.breakdown(app, "close", 1200L);
                } catch (Throwable t) {
                    try {
                        com.bolt.browser.util.Diag.log(app, "container close n=" + n
                                + " failed cls=" + t.getClass().getSimpleName());
                    } catch (Throwable ignored) {}
                }
            }, "bolt-profile-reclaim");
            th.setDaemon(true);
            th.start();
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta105 (P3) — THE ORPHAN RECLAIM for the app-wide clear:
     *  the reference-based sweep, run synchronously on the caller's thread
     *  (Close Bolt: the process may die right after). Returns
     *  {profiles removed, bytes freed}. Never deletes a referenced profile. */
    public static long[] reclaimOrphanContainerProfiles(Context c) {
        long[] b = {0L};
        int n = pruneContainerProfiles(c, b);
        try {
            com.bolt.browser.util.Diag.log(c, "container orphans reclaimed=" + n
                    + " freedBytes=" + b[0]);
        } catch (Throwable ignored) {}
        return new long[]{n, b[0]};
    }

    /** v1.4.37-beta105 (P3) — THE APP-WIDE CHECKLIST: "clear cookies /
     *  storage" reaches every container profile's own jar too (beta104 wiped
     *  the default jar only — a container's logins survived an exit whose
     *  checklist promised they would not). UI thread (ProfileStore law).
     *  Returns the number of container profiles wiped. */
    public static int wipeContainerJars(Context c, boolean cookies, boolean storage) {
        int wiped = 0;
        try {
            androidx.webkit.ProfileStore ps = androidx.webkit.ProfileStore.getInstance();
            if (ps == null) return 0;
            // The names come from OUR registry (every p<n> mapping value +
            // every profile.list entry in our namespaces) and the store's
            // own getAllProfileNames() (androidx.webkit 1.15) — whichever
            // is readable.
            java.util.HashSet<String> names = new java.util.HashSet<>();
            try {
                android.content.SharedPreferences sp = c.getSharedPreferences(
                        "bolt_container_profiles", Context.MODE_PRIVATE);
                if (sp != null) {
                    for (java.util.Map.Entry<String, ?> e : sp.getAll().entrySet()) {
                        if (e.getValue() instanceof String) names.add((String) e.getValue());
                    }
                }
            } catch (Throwable ignored) {}
            names.addAll(registeredProfileNames(c));
            try { names.addAll(ps.getAllProfileNames()); } catch (Throwable ignored) {}
            for (String pn : names) {
                if (pn == null || !(pn.startsWith(CONTAINER_PROFILE_PREFIX)
                        || pn.startsWith(LEGACY_CONTAINER_PROFILE_PREFIX))) continue;
                try {
                    androidx.webkit.Profile p = ps.getProfile(pn);
                    if (p == null) continue;
                    if (cookies) {
                        CookieManager pcm = p.getCookieManager();
                        if (pcm != null) { pcm.removeAllCookies(null); pcm.flush(); }
                    }
                    if (storage) {
                        android.webkit.WebStorage ws = p.getWebStorage();
                        if (ws != null) ws.deleteAllData();
                    }
                    wiped++;
                } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
        return wiped;
    }

    /** v1.4.37-beta105 (P3) — every profile name registered in every
     *  app_webview* root's pref_store (profile.list). Never throws. */
    public static java.util.HashSet<String> registeredProfileNames(Context c) {
        java.util.HashSet<String> out = new java.util.HashSet<>();
        try {
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null) return out;
            java.io.File[] kids = dataRoot.listFiles();
            if (kids == null) return out;
            for (java.io.File root : kids) {
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                java.io.File registry = new java.io.File(root, "pref_store");
                if (!registry.isFile() || registry.length() <= 0
                        || registry.length() > 8L * 1024 * 1024) continue;
                byte[] raw = new byte[(int) registry.length()];
                int off = 0;
                java.io.FileInputStream in = new java.io.FileInputStream(registry);
                try {
                    while (off < raw.length) {
                        int r = in.read(raw, off, raw.length - off);
                        if (r < 0) break;
                        off += r;
                    }
                } finally { try { in.close(); } catch (Throwable ignored) {} }
                org.json.JSONObject o = new org.json.JSONObject(
                        new String(raw, 0, off, java.nio.charset.StandardCharsets.UTF_8));
                org.json.JSONArray list = readProfileList(o);   // beta106
                if (list == null) continue;
                int lim = Math.min(list.length(), 512);
                for (int i = 0; i < lim; i++) {
                    org.json.JSONObject e = list.optJSONObject(i);
                    if (e != null) out.add(e.optString("name"));
                }
            }
        } catch (Throwable ignored) {}
        return out;
    }

    /** v1.4.37-beta35 (P4/P8) — THE SCHEME-TRUTH RESOLVER: the tab's
     *  resolved site-dark state (the per-site override else the global
     *  webDark — the SAME expression applyWebDark's canvas law reads, one
     *  resolver, one truth). */
    public static boolean resolvedSiteDark(Context c, String url) {
        try {
            Prefs p = Prefs.get(c);
            return p.siteBool(Fx.hostOf(url == null ? "" : url),
                    "dark", p.webDark());
        } catch (Throwable t) {
            try { return Prefs.get(c).webDark(); } catch (Throwable ignored) {}
            return false;
        }
    }

    /** v1.4.37-beta35 (P4/P8) — a context whose configuration carries the
     *  resolved scheme's night bit (uiMode NIGHT_YES/NO); the WebView
     *  reads it at construction and the RENDERER'S prefers-color-scheme
     *  (both the CSS @media half and the JS matchMedia half) follows —
     *  the site's own dark mode activates coherently, and the
     *  darkSchemeJs stub's self-disarm guard turns it into a no-op.
     *  v1.4.37-beta43 (P1) — THE THEME-FLAG LEG (the round's own root
     *  correction): the beta42 field log proved the uiMode half of that
     *  claim NEVER reached the renderer — every theme commit read
     *  renderer=0, even for a NIGHT-BORN construct. The RENDERER'S
     *  prefers-color-scheme follows the THEME'S android:isLightTheme
     *  attribute (the Android docs' own law: unspecified => light), and
     *  a createConfigurationContext context resolves the APP theme, so
     *  the night bit rode a config nobody read. The context now ALSO
     *  carries the matching scheme-flag overlay (Theme.Bolt.WebScheme.Dark
     *  / .Light — parented on the manifest base so the WebView's dialogs
     *  are unchanged): dark-flagged for a resolved-dark host (the site's
     *  OWN dark CSS/JS activates and persists — no stub reliance, the
     *  algorithmic darkener stays opted out), light-flagged for a
     *  resolved-light host. The uiMode half stays (belt-and-braces + the
     *  honest read-back the assert door reads). */
    public static Context nightCfgContext(Context base, boolean night) {
        try {
            Configuration cfg = new Configuration(
                    base.getResources().getConfiguration());
            cfg.uiMode = (cfg.uiMode & ~Configuration.UI_MODE_NIGHT_MASK)
                    | (night ? Configuration.UI_MODE_NIGHT_YES
                             : Configuration.UI_MODE_NIGHT_NO);
            // 2026-12-24 side-branch dropdown fix (dated re-point): the old
            // createConfigurationContext returned a plain ContextImpl with no
            // Activity window token, so the WebView's native <select> popup
            // (for example the MyAnimeList start/end date and season lists)
            // never showed. A ContextThemeWrapper over the caller keeps the
            // Activity base (its window manager and token) and still carries
            // the night uiMode AND the scheme-flag overlay the renderer reads.
            android.view.ContextThemeWrapper c = new android.view.ContextThemeWrapper(base,
                    night ? com.bolt.browser.R.style.Theme_Bolt_WebScheme_Dark : com.bolt.browser.R.style.Theme_Bolt_WebScheme_Light);
            try { c.applyOverrideConfiguration(cfg); } catch (Throwable ignored) {}
            return c;
        } catch (Throwable t) {
            return base;
        }
    }

    /** v1.4.37-beta43 (P1) — THE SCHEME-ASSERT DOOR'S CORE (the renderer
     *  TRACKS resolvedSiteDark live). A WebView's born scheme is read off
     *  its wrapper base's uiMode night bit (the same read the beta41
     *  popup-resolve door trusts); when it disagrees with the freshly
     *  resolved scheme (a per-site toggle, a global flip, a day-born view
     *  loading a dark host post-toggle), the base re-swaps to
     *  nightCfgContext(real, resolved) — the beta40-proven live re-read:
     *  on WebView 158/159 the base swap re-flips the renderer's config,
     *  and the theme-flag leg carries the isLightTheme the renderer
     *  actually reads. Returns true when a drift was corrected (the
     *  caller drops the host's verdict-cache entries — verdicts measured
     *  under the other scheme die with it). The diag line
     *  "theme assert host= dark= src=" fires ONLY on a real correction —
     *  the stable state stays silent (the theme commit line owns
     *  stability). */
    public static boolean assertScheme(Context real, WebView w,
            boolean siteDark, String host, String src) {
        try {
            if (w == null) return false;
            android.content.Context cur = w.getContext();
            if (!(cur instanceof MutableContextWrapper)) return false;
            android.content.Context base =
                    ((MutableContextWrapper) cur).getBaseContext();
            boolean curNight = (base.getResources().getConfiguration().uiMode
                    & Configuration.UI_MODE_NIGHT_MASK)
                    == Configuration.UI_MODE_NIGHT_YES;
            if (curNight == siteDark) return false;
            ((MutableContextWrapper) cur).setBaseContext(
                    nightCfgContext(real, siteDark));
            try {
                com.bolt.browser.util.Diag.log(real, "theme assert host="
                        + host + " dark=" + (siteDark ? 1 : 0)
                        + (src == null || src.isEmpty() ? "" : " src=" + src)
                        + " live=1");
            } catch (Throwable ignored) {}
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.37-beta41 (P1) — THE WEBVIEW-BUILD FEATURE PROBE (never
     *  throws; false everywhere unsupported): true = the
     *  ALGORITHMIC_DARKENING opt-out this WebView build can arm — the
     *  applyWebDark gate's own question, named as algdark_supported= on
     *  every webview= diag line (the brief's scheme-line ask). One
     *  resolver, one truth: the log's answer IS the gate's answer. */
    public static boolean algDarkeningSupported() {
        try {
            return androidx.webkit.WebViewFeature.isFeatureSupported(
                    androidx.webkit.WebViewFeature.ALGORITHMIC_DARKENING);
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.37-beta35 (P4/P8) — construct a WebView BORN with the wanted
     *  scheme while its LIVE context stays the caller's (the v1.4.13
     *  CONTEXT LAW's own shape, generalized: the AwContents reads uiMode
     *  at construction through the MutableContextWrapper whose base rides
     *  the night configuration; the base then swaps to the REAL caller
     *  context — a base swap fires no configuration event, so the scheme
     *  stays — and every dialog/token/theme the WebView later needs reads
     *  the honest caller).
     *  v1.4.37-beta40 (P1) — THE RAW-SWAP REFUTED ON 158/159: the field
     *  proved the base swap DOES re-flip the renderer config on WebView
     *  158/159 (the "no config event" comment was false on those builds —
     *  lightresidue sch=1 stub=0 on LIGHT-resolved sites: a NIGHT-skinned
     *  caller swapped in raw, the renderer flipped night, and the sites'
     *  OWN prefers-color-scheme:dark CSS painted dark-on-dark). THE LAW:
     *  the base swaps to nightCfgContext(real, schemeDark) — a context
     *  carrying the RESOLVED site scheme's night bit — so a 158/159
     *  re-read lands on the same scheme the construction armed; the
     *  dialogs still read the caller's own theme (nightCfgContext copies
     *  the caller's configuration and flips ONLY the night bit). DIAG:
     *  webview= door=construct scheme=night|day renderer= +
     *  algdark_supported= (the beta41 scheme-line ask: the installed
     *  build's own answer to the darkening-opt-out question, read off
     *  the same probe the gate arms). */
    public static WebView newSchemeWeb(Context c, boolean night) {
        MutableContextWrapper wctx =
                new MutableContextWrapper(nightCfgContext(c, night));
        WebView w = new com.bolt.browser.ui.BoltWeb(wctx);
        try { wctx.setBaseContext(nightCfgContext(c, night)); } catch (Throwable ignored) {}
        try {
            com.bolt.browser.util.Diag.log(c, "webview= door=construct scheme="
                    + (night ? "night" : "day")
                    + " renderer=" + (night ? 1 : 0)
                    + " algdark_supported=" + (algDarkeningSupported() ? 1 : 0));
        } catch (Throwable ignored) {}
        return w;
    }

    /** v1.4.37-beta34 (P6) — create a WebView for container [n] and set its
     *  named profile IMMEDIATELY after construction (the API law: setProfile
     *  must be called before anything else touches the WebView — no
     *  navigation, no evaluateJavascript, no getProfile; the method CREATES
     *  the profile when it doesn't exist). The profile is persistent by name
     *  in the WebView's data dir, so container logins survive restarts.
     *  v1.4.37-beta35 (P4/P8): the container WebView is born with the
     *  resolved scheme too (the night-config construction law) and over a
     *  BoltWeb-grade wrapper (its live context swaps to the real caller
     *  right after construction — the plain-WebView corpse of the beta34
     *  container: a bare android.webkit.WebView built on the raw context
     *  with no wrapper law at all).
     *  v1.4.37-beta40 (P1): the base swap now rides the nightCfgContext
     *  law too (the raw-swap re-flip refuted on WebView 158/159 — see
     *  newSchemeWeb's own note) and the container's construction line
     *  joins the webview= scheme-line shape with its renderer bit.
     *  v1.4.37-beta40 (P6) — THE FILE-LEVEL COOKIE-DB CLONE (the HttpOnly
     *  wall's leg 2, the brief's ordered ladder): BEFORE this WebView
     *  constructs, the default profile's Cookies SQLite DB is copied into
     *  the named profile's data dir — a FILE copy carries HttpOnly cookies
     *  that no CookieManager API can clone (the inject fallback's wall).
     *  First-time gate: only when the destination never had a Cookies DB
     *  (a live Chromium's DB is never overwritten). The layouts are probed
     *  (the named-profile dir layout is WebView-build-dependent — the
     *  clone verdict names what it found); the OSCrypt key question
     *  (whether the container profile decrypts the copied values) is the
     *  DEVICE's to answer — the field log decides via this line + the
     *  re-login behavior.
     *  Returns null on ANY failure (the caller degrades to the default
     *  jar — the tab still browses, it just shares cookies). */
    /** v1.4.37-beta83 — Return the isolated CookieManager for container [n],
     *  falling back to the default CookieManager only when [n <= 0] or the
     *  profile API is unavailable on this WebView build. */
    public static CookieManager cookieManagerFor(int n) {
        if (n > 0) {
            try {
                // v1.4.37-beta101 (P1) — the slot's mapped beta101 profile
                // (set by createContainerWeb earlier in this buildWeb); the
                // legacy name stays as the fallback when no mapping exists.
                String mapped;
                synchronized (CONTAINER_PROFILE_NAMES) {
                    mapped = CONTAINER_PROFILE_NAMES.get(n);
                }
                if (mapped != null) {
                    androidx.webkit.ProfileStore ps =
                            androidx.webkit.ProfileStore.getInstance();
                    androidx.webkit.Profile prof = ps == null
                            ? null : ps.getOrCreateProfile(mapped);
                    CookieManager pcm = prof == null ? null : prof.getCookieManager();
                    if (pcm != null) return pcm;
                }
                androidx.webkit.ProfileStore ps =
                        androidx.webkit.ProfileStore.getInstance();
                androidx.webkit.Profile prof = ps == null
                        ? null : ps.getOrCreateProfile("bolt-container-" + n);
                CookieManager pcm = prof == null ? null : prof.getCookieManager();
                if (pcm != null) return pcm;
            } catch (Throwable ignored) {}
        }
        return CookieManager.getInstance();
    }

    /** v1.4.37-beta83 — Clear cookies and WebStorage for container [n] so a
     *  fresh container starts truly empty (including profiles previously
     *  populated by the old unconditional clone). Runs [onDone] after cookie
     *  removal completes (best effort; always invoked). */
    public static void clearContainerProfile(Context c, int n, Runnable onDone) {
        if (n <= 0) {
            if (onDone != null) onDone.run();
            return;
        }
        final String name = containerProfileName(c, n);
        boolean waited = false;
        try {
            androidx.webkit.ProfileStore ps =
                    androidx.webkit.ProfileStore.getInstance();
            androidx.webkit.Profile prof = ps == null
                    ? null : ps.getOrCreateProfile(name);
            if (prof != null) {
                try {
                    android.webkit.WebStorage ws = prof.getWebStorage();
                    if (ws != null) ws.deleteAllData();
                } catch (Throwable ignored) {}
                try {
                    CookieManager pcm = prof.getCookieManager();
                    if (pcm != null) {
                        waited = true;
                        pcm.removeAllCookies(v -> {
                            try { pcm.flush(); } catch (Throwable ignored) {}
                            try {
                                com.bolt.browser.util.Diag.log(c,
                                        "container clear n=" + n + " ok=1");
                            } catch (Throwable ignored) {}
                            if (onDone != null) onDone.run();
                        });
                    }
                } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
        if (!waited) {
            try {
                com.bolt.browser.util.Diag.log(c,
                        "container clear n=" + n + " ok=0");
            } catch (Throwable ignored) {}
            if (onDone != null) onDone.run();
        }
    }

    // ---- v1.4.37-beta100 (P2) — THE FILE-CLONE SEED ---------------------
    // THE OWNER'S LAW: a container tab is an ISOLATED cookie jar (different
    // accounts on the same site in parallel). "Copy of main" = the isolated
    // jar is SEEDED ONCE with main's logins at creation, then evolves
    // independently. The seed is a BYTE-EXACT file copy of main's own
    // Cookies DB (no app-side decryption, no getCookie snapshot, no lossy
    // fallback — beta95-98's decrypt/merge seeds were the poison; beta99's
    // shared jar broke the isolation). It runs INSIDE createContainerWeb —
    // register the profile (getOrCreateProfile — the dir appears
    // synchronously) → resolve the dest dir → clone main's DB → THEN
    // construct the WebView (setProfile) → first nav. NOTHING touches the
    // profile's CookieManager before the clone (no open-time manager probe).

    /** the containers whose Copy-of-main open armed the seed (one-shot:
     *  consumed by the construction-time clone; a Fresh open, a restore
     *  or a rebuild never arms it). */
    private static final java.util.HashSet<Integer> SEED_WANT =
            new java.util.HashSet<>();

    /** the profile dirs a registration created THIS SESSION (the dir-diff's
     *  new-dir legs) — only such a dir may have its OWN zero-row jar
     *  replaced; a jar from an earlier session is never touched. */
    private static final java.util.HashSet<String> SESSION_NEW_DIRS =
            new java.util.HashSet<>();

    /** the last clone outcome per container id: {files, dir, via, lock,
     *  reason-or-null}; consumed once by the construction-time seed
     *  resolution (BrowserActivity). */
    private static final java.util.HashMap<Integer, String[]> SEED_OUTCOME =
            new java.util.HashMap<>();

    /** v1.4.37-beta100 (P2) — openContainerTab's copy branch arms the seed
     *  (the FIRST Copy-of-main construction clones; a re-open that finds
     *  the jar already on disk skips honestly — the container's own
     *  session is sacred). */
    public static void armSeedClone(int n) {
        if (n <= 0) return;
        synchronized (SEED_WANT) { SEED_WANT.add(n); }
    }

    /** a Fresh open (or any path that must never clone) withdraws the arm. */
    public static void withdrawSeedClone(int n) {
        if (n <= 0) return;
        synchronized (SEED_WANT) { SEED_WANT.remove(n); }
    }

    /** the one-shot take (false = this construction is not a seeded open). */
    static boolean takeSeedWant(int n) {
        synchronized (SEED_WANT) { return SEED_WANT.remove(n); }
    }

    /** v1.4.37-beta102 (P2) — IS A COPY SEED STILL ARMED (not yet run)?
     *  true = the one-shot want sits in SEED_WANT: its clone lands
     *  synchronously inside the WebView construction (createContainerWeb:
     *  register -> clone -> THEN the WebView + the first load), so the
     *  bounded wait at the navigation door has nothing to wait for and can
     *  skip straight through (the beta101 field log: `container seed
     *  wait=1501 state=cap` before the clone — 1.5 s burned for nothing). */
    public static boolean seedCopyArmed(int n) {
        if (n <= 0) return false;
        synchronized (SEED_WANT) { return SEED_WANT.contains(n); }
    }

    static void putSeedOutcome(int n, String[] outcome) {
        synchronized (SEED_OUTCOME) { SEED_OUTCOME.put(n, outcome); }
    }

    /** the construction-time seed resolution consumes the clone's outcome
     *  once (null = no seed ran for this construction). */
    public static String[] takeSeedOutcome(int n) {
        synchronized (SEED_OUTCOME) { return SEED_OUTCOME.remove(n); }
    }

    /** the "Profile <n>" dirs of every app_webview* root (the dir-diff's
     *  before/after sets; key = the root's name so the diff is root-local). */
    private static java.util.HashMap<String, java.util.HashSet<String>> listProfileDirs(
            java.io.File dataRoot) {
        java.util.HashMap<String, java.util.HashSet<String>> out =
                new java.util.HashMap<>();
        try {
            if (dataRoot == null) return out;
            java.io.File[] kids = dataRoot.listFiles();
            if (kids == null) return out;
            for (java.io.File root : kids) {
                String dirs = profileDirsOfRoot(root);
                if (dirs != null) out.put(root.getName(), stringSetOf(dirs));
            }
        } catch (Throwable ignored) {}
        return out;
    }

    private static boolean isWebViewRootName(String name) {
        return name != null && (name.equals("app_webview")
                || name.startsWith("app_webview_"));
    }

    /** the root's "Profile <n>" dir names, ';'-joined (null = not an
     *  app_webview* root or unreadable). */
    private static String profileDirsOfRoot(java.io.File root) {
        try {
            if (root == null || !root.isDirectory()
                    || !isWebViewRootName(root.getName())) return null;
            StringBuilder sb = new StringBuilder();
            java.io.File[] kids = root.listFiles();
            if (kids != null) {
                for (java.io.File d : kids) {
                    if (d.isDirectory() && com.bolt.browser.ui.BrowserActivity
                            .CONTAINER_PROFILE_DIR.matcher(d.getName()).matches()) {
                        if (sb.length() > 0) sb.append(';');
                        sb.append(d.getName());
                    }
                }
            }
            return sb.toString();
        } catch (Throwable ignored) {}
        return null;
    }

    private static java.util.HashSet<String> stringSetOf(String joined) {
        java.util.HashSet<String> out = new java.util.HashSet<>();
        if (joined == null || joined.isEmpty()) return out;
        for (String one : joined.split(";")) {
            if (!one.isEmpty()) out.add(one);
        }
        return out;
    }

    /** v1.4.37-beta100 (P2) / beta101 (P2) — THE SEED. Deterministic, two legs:
     *  (1) DIR-DIFF: exactly ONE new "Profile <n>" dir appeared across the
     *  app_webview* roots between the before-listing and now → that is the
     *  dest (via=new-dir; a session-new dir) — always taken for a beta101
     *  profile because every open allocates a brand-new profile name.
     *  (2) REGISTRY: no new dir (the profile already existed) → pref_store's
     *  profile.list name→path (via=registry; a bounded <=3s poll covers a
     *  fresh flush). Ambiguity or nothing found → skip with a reason, NEVER
     *  a guess. Then the GATE: the dest has NO Cookies file, or a ZERO-ROW
     *  Cookies file in a profile created THIS session (replace only our own
     *  empty jar; NEVER a populated one). THE CLONE now copies main's WHOLE
     *  login state — the Cookies DB + -wal + -shm under a read-only cursor
     *  AND the storage dirs (Local Storage, Session Storage, IndexedDB,
     *  Service Worker, databases, blob_storage, shared_proto_db): cookies
     *  alone left Google saying "problem with your cookies" and chess.com
     *  logged out (sessions bind to DOM/IndexedDB state; CHIPS/attributes
     *  only survive a store-level copy). Any skip/failure leaves the
     *  container EMPTY and isolated.
     *  Returns null when this construction never armed the seed; else the
     *  outcome {files, dir, via, lock, reason-or-null, store-files}. */
    static String[] seedContainerFromMain(Context c, int n,
            java.util.HashMap<String, java.util.HashSet<String>> before) {
        String[] out = new String[]{"0", "-", "-", "0", "threw", "0"};
        try {
            if (c == null || n <= 0 || !takeSeedWant(n)) return null;
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null || !dataRoot.isDirectory()) {
                out[4] = "no-root"; return out;
            }
            // THE SOURCE: main's own profile dir — the PLAIN app_webview root,
            // "Default/Cookies" or the root "Cookies" (the profile dir is
            // the Cookies file's parent; it also holds Local Storage etc.)
            java.io.File webviewRoot = new java.io.File(dataRoot, "app_webview");
            java.io.File src = null;
            for (java.io.File cand : new java.io.File[]{
                    new java.io.File(new java.io.File(webviewRoot, "Default"), "Cookies"),
                    new java.io.File(webviewRoot, "Cookies")}) {
                if (cand.isFile() && cand.length() > 0) { src = cand; break; }
            }
            if (src == null) { out[4] = "no-source"; return out; }
            java.io.File srcDir = src.getParentFile();
            // THE DEST — leg 1: the dir-diff (deterministic)
            String rel = null, via = null;
            java.io.File destRoot = null;
            java.io.File[] kids = dataRoot.listFiles();
            if (kids != null) {
                for (java.io.File root : kids) {
                    if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                    String now = profileDirsOfRoot(root);
                    java.util.HashSet<String> was = before.get(root.getName());
                    if (now == null) continue;
                    for (String d : stringSetOf(now)) {
                        if (was != null && was.contains(d)) continue;
                        if (rel != null) { out[4] = "ambiguous"; return out; }
                        rel = d; via = "new-dir"; destRoot = root;
                    }
                }
            }
            // THE DEST — leg 2: the registry (the profile pre-existed)
            if (rel == null) {
                String mappedName = null;
                try { mappedName = containerProfileName(c, n); } catch (Throwable ignored) {}
                long deadline = android.os.SystemClock.elapsedRealtime() + 3000L;
                while (true) {
                    if (kids != null) {
                        for (java.io.File root : kids) {
                            if (!root.isDirectory()
                                    || !isWebViewRootName(root.getName())) continue;
                            java.io.File reg = new java.io.File(root, "pref_store");
                            String found = com.bolt.browser.ui.BrowserActivity
                                    .containerProfileDirFromRegistry(reg,
                                            "bolt-container-" + n);
                            if (found == null && mappedName != null) {
                                found = com.bolt.browser.ui.BrowserActivity
                                        .containerProfileDirFromRegistry(reg, mappedName);
                            }
                            if (found != null) {
                                rel = found; via = "registry"; destRoot = root;
                                break;
                            }
                        }
                    }
                    if (rel != null
                            || android.os.SystemClock.elapsedRealtime() >= deadline) break;
                    try { Thread.sleep(250L); } catch (Throwable ignored) { break; }
                }
            }
            if (rel == null || destRoot == null) { out[4] = "unresolved"; return out; }
            out[1] = rel;
            out[2] = via;
            if ("new-dir".equals(via)) {
                synchronized (SESSION_NEW_DIRS) { SESSION_NEW_DIRS.add(rel); }
            }
            java.io.File destDir = new java.io.File(destRoot, rel);
            java.io.File dest = new java.io.File(destDir, "Cookies");
            // THE GATE: never a populated jar; only our own empty one
            if (dest.isFile()) {
                boolean sessionNew = false;
                synchronized (SESSION_NEW_DIRS) {
                    sessionNew = SESSION_NEW_DIRS.contains(rel);
                }
                if (!sessionNew || !isZeroRowDb(dest)) {
                    out[4] = "exists"; return out;
                }
                for (String t : new String[]{"", "-journal", "-wal", "-shm"}) {
                    try { new java.io.File(destDir, "Cookies" + t).delete(); }
                    catch (Throwable ignored) {}
                }
            } else {
                // a session-new dir with no Cookies file but a stray -wal/-shm
                // (Chromium lays an empty store down lazily): clear the siblings
                // so the snapshot copy never lands over a foreign WAL
                boolean snew = false;
                synchronized (SESSION_NEW_DIRS) {
                    snew = SESSION_NEW_DIRS.contains(rel);
                }
                if (snew) {
                    for (String t : new String[]{"-journal", "-wal", "-shm"}) {
                        try { new java.io.File(destDir, "Cookies" + t).delete(); }
                        catch (Throwable ignored) {}
                    }
                }
            }
            if (!destDir.isDirectory()) {
                try { destDir.mkdirs(); } catch (Throwable ignored) {}
                if (!destDir.isDirectory()) { out[4] = "no-dest"; return out; }
            }
            // THE CLONE — main's WHOLE login state: beta93/94's snapshot
            // (a read-only SQLite cursor holds the source while the Cookies
            // DB + -wal + -shm copy) + the storage dirs (DOM/IndexedDB/SW…)
            String lock = copyCookieSnapshot(src, destDir);
            out[3] = lock;
            int storageFiles = copyProfileStorage(srcDir, destDir);
            int files = storageFiles;
            for (String t : new String[]{"", "-wal", "-shm"}) {
                if (new java.io.File(destDir, "Cookies" + t).isFile()) files++;
            }
            // NEVER a half-copied seed: the main DB itself must have landed
            // (a failed "" copy with a stranded -wal would be a corrupt
            // read) — a failure deletes our own partial state and leaves
            // the container EMPTY and isolated
            if (!dest.isFile() || dest.length() <= 0) {
                deleteSeedCopy(destDir);
                out[0] = "0";
                out[5] = "0";
                out[4] = "copy-failed";
                return out;
            }
            out[0] = String.valueOf(files);
            out[5] = String.valueOf(storageFiles);
            out[4] = null;
            return out;
        } catch (Throwable t) {
            out[4] = "threw";
            return out;
        }
    }

    /** v1.4.37-beta100 (P2) — THE SNAPSHOT (beta93/94's copyCookieSnapshot
     *  revived): a read-only SQLite cursor takes a read transaction on the
     *  SOURCE while the DB + its -wal + -shm siblings copy (a consistent
     *  snapshot even mid-write). lock=1 when the cursor held it, 0 when it
     *  could not (the copy still ran; the diag names it). */
    private static String copyCookieSnapshot(java.io.File src, java.io.File destDir) {
        android.database.sqlite.SQLiteDatabase db = null;
        android.database.Cursor cur = null;
        boolean locked = false;
        try {
            db = android.database.sqlite.SQLiteDatabase.openDatabase(
                    src.getAbsolutePath(), null,
                    android.database.sqlite.SQLiteDatabase.OPEN_READONLY);
            cur = db.rawQuery("SELECT * FROM cookies", null);
            locked = cur.moveToFirst();
        } catch (Throwable ignored) {}
        try {
            for (String t : new String[]{"", "-wal", "-shm"}) {
                java.io.File s = new java.io.File(src.getParentFile(), "Cookies" + t);
                if (!s.isFile()) continue;
                try {
                    copyFileBytes(s, new java.io.File(destDir, "Cookies" + t));
                } catch (Throwable ignored) {}
            }
        } finally {
            if (cur != null) { try { cur.close(); } catch (Throwable ignored) {} }
            if (db != null) { try { db.close(); } catch (Throwable ignored) {} }
        }
        return locked ? "1" : "0";
    }

    /** a dest jar with ZERO cookie rows (Chromium sometimes lays an empty
     *  DB down at registration — only such a jar is ever replaced, and
     *  only in a profile created THIS session). Corrupt or busy → NOT
     *  zero (never a guess; the gate then refuses). */
    private static boolean isZeroRowDb(java.io.File dbf) {
        android.database.sqlite.SQLiteDatabase db = null;
        android.database.Cursor cur = null;
        try {
            db = android.database.sqlite.SQLiteDatabase.openDatabase(
                    dbf.getAbsolutePath(), null,
                    android.database.sqlite.SQLiteDatabase.OPEN_READONLY);
            cur = db.rawQuery("SELECT COUNT(*) FROM cookies", null);
            return cur.moveToFirst() && cur.getLong(0) == 0L;
        } catch (Throwable ignored) {
            return false;
        } finally {
            if (cur != null) { try { cur.close(); } catch (Throwable ignored) {} }
            if (db != null) { try { db.close(); } catch (Throwable ignored) {} }
        }
    }

    /** v1.4.37-beta101 — classic-stream byte copy (API 24-safe; replaces
     *  java.nio.file.Files.copy, which is API 26+). False on any failure. */
    private static boolean copyFileBytes(java.io.File s, java.io.File d) {
        java.io.FileInputStream in = null;
        java.io.FileOutputStream out = null;
        try {
            byte[] buf = new byte[16384];
            in = new java.io.FileInputStream(s);
            out = new java.io.FileOutputStream(d);
            int r;
            while ((r = in.read(buf)) > 0) out.write(buf, 0, r);
            try { out.getFD().sync(); } catch (Throwable ignored) {}
            return true;
        } catch (Throwable ignored) {
            return false;
        } finally {
            if (out != null) { try { out.close(); } catch (Throwable ignored) {} }
            if (in != null) { try { in.close(); } catch (Throwable ignored) {} }
        }
    }

    // ---- v1.4.37-beta101 (P2) — THE WHOLE-PROFILE STORAGE LEGS ----------
    // Cookies alone are not a login: Google's accounts flow and chess.com
    // bind the browser session to DOM storage / IndexedDB state as well as
    // the cookie jar (the beta100 field: a Cookies-only jar logged Google
    // out with "problem with your cookies" and chess.com with "you're
    // logged out"). Copy the storage dirs main's logged-in sites wrote —
    // byte-level, BEFORE the container WebView attaches. Bounded: a dir
    // over SEED_DIR_CAP (or the running total over SEED_TOTAL_CAP) is
    // skipped WHOLE (never a half-copied LevelDB); LOCK/LOG files are not
    // copied; symlinks are never followed (read through File.isFile).

    private static final String[] SEED_STORAGE_DIRS = {
            "Local Storage", "Session Storage", "IndexedDB", "databases",
            "Service Worker", "blob_storage", "shared_proto_db"
    };
    private static final long SEED_DIR_CAP = 24L * 1024L * 1024L;
    private static final long SEED_TOTAL_CAP = 48L * 1024L * 1024L;

    /** copy main's storage dirs into the fresh container profile dir;
     *  returns the number of files copied. */
    private static int copyProfileStorage(java.io.File srcDir, java.io.File destDir) {
        int copied = 0;
        if (srcDir == null || destDir == null || !srcDir.isDirectory()) return 0;
        long total = 0L;
        for (String name : SEED_STORAGE_DIRS) {
            java.io.File s = new java.io.File(srcDir, name);
            if (!s.isDirectory()) continue;
            long sz = dirSize(s, 0L);
            if (sz <= 0L || sz > SEED_DIR_CAP || total + sz > SEED_TOTAL_CAP) continue;
            int n = copyTree(s, new java.io.File(destDir, name), 4000);
            if (n > 0) { copied += n; total += sz; }
        }
        return copied;
    }

    private static long dirSize(java.io.File f, long acc) {
        try {
            if (f == null || acc > SEED_DIR_CAP) return acc;
            if (f.isFile()) return acc + Math.max(0L, f.length());
            java.io.File[] kids = f.listFiles();
            if (kids != null) {
                for (java.io.File k : kids) acc = dirSize(k, acc);
            }
        } catch (Throwable ignored) {}
        return acc;
    }

    /** the bounded recursive copy (classic streams — API 24-safe; returns
     *  the number of files copied, never throws). */
    private static int copyTree(java.io.File s, java.io.File d, int budget) {
        if (budget <= 0) return 0;
        int n = 0;
        try {
            if (s.isFile()) {
                String nm = s.getName();
                if ("LOCK".equals(nm) || "LOG".equals(nm) || "LOG.old".equals(nm)) return 0;
                if (d.getParentFile() != null && !d.getParentFile().isDirectory()) {
                    d.getParentFile().mkdirs();
                }
                byte[] buf = new byte[16384];
                java.io.FileInputStream in = new java.io.FileInputStream(s);
                try {
                    java.io.FileOutputStream out = new java.io.FileOutputStream(d);
                    try {
                        int r;
                        while ((r = in.read(buf)) > 0) out.write(buf, 0, r);
                        try { out.getFD().sync(); } catch (Throwable ignored) {}
                    } finally { try { out.close(); } catch (Throwable ignored) {} }
                } finally { try { in.close(); } catch (Throwable ignored) {} }
                return 1;
            }
            if (s.isDirectory()) {
                if (!d.isDirectory()) d.mkdirs();
                java.io.File[] kids = s.listFiles();
                if (kids != null) {
                    for (java.io.File k : kids) {
                        if (n >= budget) break;
                        n += copyTree(k, new java.io.File(d, k.getName()), budget - n);
                    }
                }
            }
        } catch (Throwable ignored) {}
        return n;
    }

    /** delete a partial seed (only the paths the seed wrote) so a failed
     *  copy leaves the container EMPTY and isolated. */
    private static void deleteSeedCopy(java.io.File destDir) {
        if (destDir == null) return;
        for (String t : new String[]{"", "-journal", "-wal", "-shm"}) {
            try { new java.io.File(destDir, "Cookies" + t).delete(); }
            catch (Throwable ignored) {}
        }
        for (String name : SEED_STORAGE_DIRS) {
            try { deleteTree(new java.io.File(destDir, name)); } catch (Throwable ignored) {}
        }
    }

    private static void deleteTree(java.io.File f) {
        try {
            if (f == null || !f.exists()) return;
            if (f.isDirectory()) {
                java.io.File[] kids = f.listFiles();
                if (kids != null) {
                    for (java.io.File k : kids) deleteTree(k);
                }
            }
            f.delete();
        } catch (Throwable ignored) {}
    }

    public static WebView createContainerWeb(Context c, int n, boolean night) {
        try {
            // v1.4.37-beta101 (P1) — the slot's NEW-namespace profile name
            // (allocated at open / persisted across restores). A brand-new
            // name always creates a brand-new "Profile <n>" dir → the seed's
            // dir-diff resolves the destination deterministically.
            String name = containerProfileName(c, n);
            // v1.4.37-beta100 (P2) — THE FILE-CLONE SEED rides the
            // construction, in the owner's-law order: register the profile
            // (getOrCreateProfile — the "Profile <n>" dir appears
            // synchronously) → resolve the dest dir (the deterministic
            // dir-diff, registry fallback) → clone main's Cookies DB → THEN
            // construct the WebView (setProfile) → first nav. NOTHING
            // touches the profile's CookieManager before the clone (no
            // open-time manager probe). The beta95-98 decrypt/merge seeds —
            // the poison — are retired; beta99's shared default jar is
            // reverted: every container is ISOLATED, a Copy-of-main SEEDED
            // once at creation.
            java.util.HashMap<String, java.util.HashSet<String>> seedBefore =
                    listProfileDirs(c == null ? null : c.getFilesDir().getParentFile());
            try {
                androidx.webkit.ProfileStore ps =
                        androidx.webkit.ProfileStore.getInstance();
                if (ps != null) ps.getOrCreateProfile(name);
            } catch (Throwable ignored) {}
            try {
                String[] seed = seedContainerFromMain(c, n, seedBefore);
                if (seed != null) {
                    putSeedOutcome(n, seed);
                    try {
                        com.bolt.browser.util.Diag.log(c, seed[4] == null
                                ? "container seed clone files=" + seed[0]
                                        + " dir=" + seed[1] + " via=" + seed[2]
                                        + " lock=" + seed[3]
                                        + " store=" + seed[5]
                                : "container seed clone skip=" + seed[4]);
                    } catch (Throwable ignored) {}
                }
            } catch (Throwable ignored) {}
            // v1.4.37-beta106 (P1.3) — OUR RECORD rides EVERY construction
            // (Copy or Fresh — the seed above arms for a Copy only; the
            // dir-diff here is the same deterministic resolver)
            try { recordContainerProfileDir(c, name, seedBefore); } catch (Throwable ignored) {}
            MutableContextWrapper wctx =
                    new MutableContextWrapper(nightCfgContext(c, night));
            WebView w = new com.bolt.browser.ui.BoltWeb(wctx);
            androidx.webkit.WebViewCompat.setProfile(w, name);
            try { wctx.setBaseContext(nightCfgContext(c, night)); } catch (Throwable ignored) {}
            String activeProfile = "?";
            try {
                androidx.webkit.Profile ap =
                        androidx.webkit.WebViewCompat.getProfile(w);
                if (ap != null && ap.getName() != null) activeProfile = ap.getName();
            } catch (Throwable ignored) {}
            try {
                com.bolt.browser.util.Diag.log(c, "webview= door=container name="
                        + name + " active=" + activeProfile
                        + " scheme=" + (night ? "night" : "day")
                        + " renderer=" + (night ? 1 : 0)
                        + " algdark_supported=" + (algDarkeningSupported() ? 1 : 0));
            } catch (Throwable ignored) {}
            return w;
        } catch (Throwable t) {
            try {
                com.bolt.browser.util.Diag.log(c, "web container create failed cls="
                        + t.getClass().getSimpleName());
            } catch (Throwable ignored) {}
            return null;
        }
    }

    public JSONObject toJson() {
        try {
            JSONObject o = new JSONObject();
            o.put("url", url == null ? "" : url);
            o.put("title", title == null ? "" : title);
            o.put("group", groupId);
            o.put("home", isHome);
            // v1.4.8: the tab id — the anchor keys reference it, so it must
            // survive restarts (a restored tab keeps its identity; the
            // constructor's fresh id is only a legacy-save fallback)
            o.put("tid", tid);
            // v1.3.31: sort keys ("sort by newest opened / last visited")
            if (createdAt > 0) o.put("ca", createdAt);
            if (lastVisitedAt > 0) o.put("lv", lastVisitedAt);
            // v1.4.37-beta2 (P9) — the spawned-child relationship persists
            if (openerTid > 0) o.put("op", openerTid);
            if (spawnedWithUrl) o.put("sw", true);
            // v1.4.37-beta34 (P6) — the container id persists (the profile
            // itself is persistent in the WebView's data dir; the tab must
            // re-find it after a process death)
            if (profileId > 0) o.put("pid", profileId);
            // v1.4.37-beta104 (A1/A2) — the tab's persistent container profile
            // identity travels with the tab (tabs.json + workspaces.json).
            if (containerProfile != null && containerProfile.length() > 0
                    && containerProfile.length() <= 128
                    && containerProfile.startsWith(CONTAINER_PROFILE_PREFIX)) {
                o.put("cpn", containerProfile);
            }
            // v1.3.88: the download-repair pair persists ONLY while the tab
            // is genuinely stranded (url == dlUrl) — a kill mid-download
            // then restores the real page (TabManager's constructor swap)
            // instead of rebuilding onto the dead single-entry blank.
            if (dlUrl != null && dlFromUrl != null && dlUrl.length() > 0
                    && dlFromUrl.length() > 0 && url != null && dlUrl.equals(url)) {
                o.put("dlu", dlUrl);
                o.put("dlf", dlFromUrl);
            }
            // v1.4.21 — BACK-HISTORY SURVIVAL: the capped saveState blob rides
            // tabs.json so a COLD start restores the back/forward list too
            // (the warm sleepState Bundle dies with the process). Refreshed
            // by TabManager.save for awake tabs (main thread) and at every
            // destroy path for sleeping ones; absent = the loadUrl fallback
            // exactly as before.
            if (histBlob != null && histBlob.length() <= HIST_BLOB_CAP) {
                o.put("hist", histBlob);
            }
            return o;
        } catch (Throwable e) {
            return new JSONObject();
        }
    }
}
