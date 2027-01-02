package com.bolt.browser.adblock;

import android.content.Context;

import com.bolt.browser.util.Diag;
import com.bolt.browser.util.Fx;
import com.bolt.browser.util.Prefs;

import java.util.ArrayList;
import java.io.File;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * EasyList / EasyPrivacy engine with faithful rule parsing:
 * - ||domain^ anchors, | anchors, ^ separators, * wildcards
 * - $options: resource types (image/script/...), third-party, domain=
 * - @@ exception rules win over block rules
 * - ## element hiding with per-domain scoping
 * - main-frame navigations are never blocked by URL filters (fixes the
 *   "images disappearing" over-blocking bug: rules with type options only
 *   apply to matching resource types)
 *
 * v1.4.9 — THE PATTERN DIET (the ~130 MB adblock memory corpse): the
 * pre-v1.4.9 engine compiled a java.util.regex Pattern for EVERY network
 * rule (~132k across the bundled lists) even though ~98% of them are plain
 * literal matches; the compiled Patterns alone bloated the heap to ~130 MB.
 * Now a rule keeps a Pattern only when its syntax demands one (unbounded
 * '*' wildcards, more than one '^' separator, exotic anchor mixes) — about
 * 1.7k of the bundled rules. Everything else matches as a literal:
 * '||host…' rules through the host-key bucket walk plus a boundary check
 * (matchPlain), generic rules through one AhoCorasick scan per request
 * that finds every keyword — literal bodies and regex rules' literal
 * tokens alike — in a single pass (the old engine hashed every 2..12-char
 * substring of each URL to find candidates, allocating a HashSet per
 * request). Rule semantics are unchanged: the v1.4.9 gate proves the
 * literal path decision-identical to the old regex path, rule by rule,
 * over the full bundled lists (scripts/test_v149_perf.py).
 */
public class FilterEngine {

    public enum Type { DOCUMENT, SCRIPT, IMAGE, STYLESHEET, XHR, SUBDOC, FONT, MEDIA, OTHER }

    static class NetRule {
        // v1.4.9 — see the class header (THE PATTERN DIET): regex stays
        // null for the ~98% of rules that are plain literals; those carry
        // plain/plainKind (matchPlain) instead and cost a String, not a
        // compiled Pattern (~1 KB each).
        Pattern regex;
        String hostKey;          // for ||rules
        String plain;            // plain path: the literal needle
        String plainRest;        // host-sep rules: the literal after the single '^' ("" = none)
        byte plainKind;          // PLAIN_* constant; PLAIN_NONE when regex != null
        boolean allow;           // @@ exceptions ride the shared automaton
        EnumSet<Type> types;     // empty = all types
        // v1.4.37-beta27 (P4) — THE NEGATED TYPES ($~script and kin):
        // the rule opts OUT of a type instead of in; a request of a
        // negated type never matches. Null = none.
        EnumSet<Type> negTypes;
        Boolean thirdParty;      // null = any
        String[] domAllow, domDeny; // domain= option
        // v1.4.37-beta27 (P4) — $important (uBO law): an important BLOCK
        // beats @@ exceptions. Only BLOCK rules carry it (an @@ $important
        // is meaningless).
        boolean important;
        // v1.4.37-beta27 (P4) — true when the rule lives ONLY in the popup
        // bucket ($popup without $all): the shared automaton must SKIP it
        // on normal request scans (it names a window, not a request).
        boolean popupOnly;
        // v1.4.37-beta18 (P5) — the $redirect= resource name (normalized:
        // "js"/"txt"/"css"/"html"/"gif"/"png"/"mp3"/"mp4"; null = a
        // plain block). A redirect rule IMPLIES blocking (uBO semantics).
        // v1.4.37-beta72 (uBlock round) — THE uBO OPTION ENRICHMENTS:
        // $denyallow= (request-host exemptions on a block rule), $to= (the
        // request-host scoping), and the $badfilter canonical key.
        String redirect;
        String[] denyAllow;
        String[] toAllow, toDeny;
        String canon;
    }

    private static final byte PLAIN_NONE = 0, PLAIN_CONTAINS = 1, PLAIN_STARTS = 2,
            PLAIN_ENDS = 3, PLAIN_EQUALS = 4, PLAIN_HOST = 5, PLAIN_HOST_SEP = 6;

    private static class Buckets {
        final Map<String, List<NetRule>> byHost = new HashMap<>();
        // v1.4.9: byToken is GONE — the old probe index enumerated every
        // 2..12-char substring of each URL (a fresh HashSet per request)
        // to find candidate rules; one AhoCorasick scan now finds every
        // keyword in a single allocation-free pass.
        final List<NetRule> catchAll = new ArrayList<>();
        int count;
    }

    private static volatile FilterEngine instance;
    // v1.4.37-beta28 (P1) — THE SIDE-BUILD LAW: the rule containers below
    // are the LIVE state (the match path reads them); every load() builds
    // into a fresh Build (the `bb` holder) and publishes the finished
    // containers HERE, at the end, under the monitor — the fields stay
    // `final`-free so publish() can re-point them at the finished build.
    // The v1.4.9 comment family below is preserved verbatim in the Build.
    // NOTE the fields are no longer `final`: the volatile `ready` write
    // that follows publish() is the release that makes the new containers
    // visible to the lock-free match path (the JMM release law).
    private Buckets block = new Buckets();
    private Buckets allow = new Buckets();
    // v1.4.37-beta27 (P4) — THE POPUP BUCKET (the Daily-Star popup-ads
    // round): $popup rules never block normal network traffic (a popup
    // rule names a WINDOW shape, not a request shape) — they live in
    // their OWN bucket, consulted ONLY by the popup gate
    // (popupBlocked): a popup whose target URL matches (scoped by the
    // OPENER host through domain=) dies before it ever opens — silently,
    // no prompt, the ad never renders. uBO's own popup-blocker law.
    private Buckets popups = new Buckets();
    // v1.4.37-beta72 (uBlock round) — the @@ $popup exceptions bucket
    // (an allow popup rule beats a $popup block before the popup opens).
    private Buckets popupsAllow = new Buckets();
    // v1.4.37-beta27 (P4) — THE IMPORTANT LIST: $important blocks beat
    // @@ exceptions (uBO precedence); kept as its own small flat list so
    // blocked() can consult it BEFORE the allow bucket without touching
    // the hot path's shape. Important rules are rare in the wild lists.
    private List<NetRule> importantBlocks = new ArrayList<>();
    // v1.4.9 — the shared literal automaton (block + allow generic rules
    // alike). Built off to the side inside synchronized load() and swapped
    // in as ONE volatile reference, so a list refresh can never expose a
    // half-built index to a matching thread.
    private volatile AhoCorasick ac = new AhoCorasick();
    private AhoCorasick acBuild;   // transient, only non-null inside load()
    private Set<String> globalSelectors = new java.util.LinkedHashSet<>();
    private Map<String, List<String>> hostSelectors = new HashMap<>();
    private Map<String, List<String>> negSelectors = new HashMap<>();
    // v1.4.37-beta18 (P5) — uBO SCRIPTLETS ("domain##+js(name, arg, …)"):
    // uBlock Origin's most powerful anti-adblock weapon, finally in the
    // built-in engine (the Brave model — no extension, no toggle maze).
    // Lists + the user's own rules (global custom rules + per-site
    // filters) can carry them; the runtime is a bounded document-start
    // pass riding the SAME cosmetic doc-start registration the CSS
    // already rides (one script, one law).
    private List<String[]> scriptGlobal = new ArrayList<>();
    private Map<String, List<String[]>> scriptHost = new HashMap<>();
    // v1.4.37-beta72 (uBlock round) — the #@#+js(…) scriptlet exceptions
    // (cancel a matching +js rule per host or globally).
    private List<String[]> scriptExcGlobal = new ArrayList<>();
    private Map<String, List<String[]>> scriptExcHost = new HashMap<>();
    // v1.4.37-beta18 (P5) — the redirect resources ($redirect=noop.js…):
    // block rules that answer with a NEUTERED resource instead of an
    // empty stub — the uBO trick that keeps pages from breaking when the
    // blocked script is load-bearing (the site sees a valid no-op).
    private List<NetRule> redirects = new ArrayList<>();
    // v1.3.80 — cosmetic EXCEPTIONS ("#@#"): a selector the lists un-hide for a
    // host ("domain#@#.ad" = never hide .ad on domain). 338 live rules in
    // EasyList today; before v1.3.80 these lines fell into parseNetwork() as
    // garbage token rules and the exceptions never fired (over-hiding).
    private Set<String> cosmeticExcGlobal = new HashSet<>();
    private Map<String, List<String>> cosmeticExcHost = new HashMap<>();
    // v1.3.80 — $elemhide / $generichide / $specifichide exception hosts
    // ("@@||site^$generichide" = the site asked for NO generic cosmetic).
    // Before v1.3.80 these options were skipRule'd wholesale, so generic
    // selectors applied on sites that explicitly opted out (breakage).
    private Set<String> elemhideHosts = new HashSet<>();
    private Set<String> generichideHosts = new HashSet<>();
    private Set<String> specifichideHosts = new HashSet<>();
    // v1.3.80 — PROCEDURAL :has-text() filters ("##.x:has-text(Sponsored)").
    // 288 live rules in EasyList; before v1.3.80 they were injected as plain
    // CSS where :has-text() is invalid — and one invalid selector in a GROUP
    // kills the whole rule in CSS. Now: base selector + literal needle, run
    // by proceduralJs() (a bounded JS pass), never in the stylesheet.
    private List<String[]> procGlobal = new ArrayList<>();
    private Map<String, List<String[]>> procHost = new HashMap<>();
    private final Set<String> adultDomains = new HashSet<>();
    public volatile boolean ready = false;
    private int ruleCount = 0;

    /** v1.4.37-beta28 (P1) — THE BUILD HOLDER: every container the parse
     * fills, built FRESH at the top of loadInner and published (field
     * re-pointing) ONLY when the whole parse finished. The live fields
     * keep serving the PREVIOUS complete build while the new one parses
     * — the ready=false allow-window of v1.4.20 ("a brief allow-window
     * beats a dead engine") is retired: the engine never stops matching
     * during a reload (a list toggle, an Update-all, the auto-update, the
     * first-run progressive re-warms) and a mid-parse crash keeps the OLD
     * rules live instead of flooring to Peter-Lowe. The floor law stays
     // for the one case it was minted for: the FIRST load dying (nothing
     * live to keep). */
    private static final class Build {
        final Buckets block = new Buckets();
        final Buckets allow = new Buckets();
        final Buckets popups = new Buckets();
        final Buckets popupsAllow = new Buckets();
        // v1.4.37-beta72 (uBlock round) — the $badfilter keys (pre-scanned
        // from every list before parsing) + the scriptlet exceptions.
        final Set<String> badfilters = new HashSet<>();
        final List<String[]> scriptExcGlobal = new ArrayList<>();
        final Map<String, List<String[]>> scriptExcHost = new HashMap<>();
        final List<NetRule> importantBlocks = new ArrayList<>();
        final Set<String> globalSelectors = new java.util.LinkedHashSet<>();
        final Map<String, List<String>> hostSelectors = new HashMap<>();
        final Map<String, List<String>> negSelectors = new HashMap<>();
        final List<String[]> scriptGlobal = new ArrayList<>();
        final Map<String, List<String[]>> scriptHost = new HashMap<>();
        final List<NetRule> redirects = new ArrayList<>();
        final Set<String> cosmeticExcGlobal = new HashSet<>();
        final Map<String, List<String>> cosmeticExcHost = new HashMap<>();
        final Set<String> elemhideHosts = new HashSet<>();
        final Set<String> generichideHosts = new HashSet<>();
        final Set<String> specifichideHosts = new HashSet<>();
        final List<String[]> procGlobal = new ArrayList<>();
        final Map<String, List<String[]>> procHost = new HashMap<>();
    }

    /** the build-in-progress (null outside load()). */
    private Build bb;

    // v1.4.37-beta33 (P7) — THE PARALLEL LIST LADDER's keyword channel:
    // every automaton registration now records (keyword, rule) here (the
    // scratch-engine merge drains it — see loadInner's ladder). On the
    // main thread the load() drain feeds the same acBuild the direct
    // adds used to feed — same order, same automaton, zero behavior
    // change; a scratch engine's pairs ride home through the merge.
    private final List<Object[]> acKeywords = new ArrayList<>();

    // ===============================================================
    // v1.4.37-beta62 — THE WEIGHT ROUND's engine legs: the per-list
    // weight table, the performance profile, the two-wave warm's idle
    // gate, and the ready line's pss. THE HONEST FRAME: Via is faster
    // largely because it carries no 666K-rule engine — the path to
    // Via-class speed is making the engine LEAN and LAZY without
    // silently cutting protection; every cut below is either a pure
    // compression (the same rules, fewer bytes) or the OWNER's explicit
    // switch (the profile, OFF by default).
    // ===============================================================

    /** v1.4.37-beta62 — THE PER-LIST WEIGHT TABLE (the owner's decision
     *  data: which heavy lists earn their keep). Keyed by source name,
     *  value = {landed network rules, list bytes, parse ms}; filled by
     *  parse() (the scratch engines parse one list each, so a key is
     *  written exactly once per load); cleared at the top of every load
     *  (under the monitor, before any parse can write). */
    private static final java.util.Map<String, long[]> LIST_WEIGHTS =
            new java.util.concurrent.ConcurrentHashMap<>();

    /** the list keys in loadInner's parse order, the diag abbreviation,
     *  the source name — one row per built-in for the weight line + the
     *  Filter Lists screen. */
    private static final String[][] WEIGHT_SOURCES = {
            {"antiafk", "ak", "Anti-adblock killer"},
            {"easylist", "el", "EasyList"},
            {"easyprivacy", "ep", "EasyPrivacy"},
            {"peterlowe", "pl", "Peter Lowe"},
            {"agmobile", "am", "AdGuard Mobile ads"},
            {"agurltrack", "au", "AdGuard URL tracking"},
            {"hzpro", "hz", "HaGeZi Multi PRO"},
            {"agcookie", "ac", "AdGuard Cookie notices"},
    };

    /** v1.4.37-beta63 — THE PRESET TABLE (the owner's directive, the
     *  preset round's single source): ONE pref filterPreset derives the
     *  effective built-in set, the cosmetic budget, the scriptlet/
     *  procedural gates and the wave composition. v1.4.37-beta66 (ROOT 2)
     *  — THE FAST REBALANCE (the owner's adblock intuition, proven by
     *  the 12:09 field log's 18.5 s dhakatribune): fast = the four light
     *  legs + EASYLIST (the display-ad core, ~63 K live rules / ~3 MB —
     *  the doubleclick/googlesyndication workload, >15% of an ad-heavy
     *  page's load, is blocked from page 1; Via-class speed now EARNED
     *  by blocking the garbage, a NAMED protection increase for speed,
     *  never silent); balanced (THE DEFAULT — a deliberate, named
     *  change) = fast + ep/ac (~125K rules / ~5.5MB, the 32KB grouped
     *  sheet, sj ON, proc OFF, the two-wave law); strong = balanced +
     *  hzpro (~361K rules / 10.5MB — today's full beta62 set, the 96KB
     *  sheet, sj+proc ON); ultra = strong + the custom lists ALWAYS +
     *  UNCAPPED cosmetic (the everything-no-budgets tier); custom = the
     *  user's own list toggles (beta62 parity: the 96KB sheet, sj+proc
     *  ON). The user's own rules (customRules + site fixes +
     *  catalog/custom lists) ride in EVERY tier — sacred. This table
     *  replaces beta62's two-state performance profile (sPerfProfile
     *  retired into the preset; the migration lives in Prefs.filterPreset:
     *  profile ON -> balanced, OFF -> strong, fresh -> balanced —
     *  protection preserved for every existing state, never silent).
     *  v1.4.37-beta88 (Round 1.1) — THE SHRINK, DATED (supersedes the
     *  sizes above): the sets moved to the explicit arrays (the
     *  beta86/beta88 laws at the arrays) — fast 71,073 net (~3.0MB),
     *  balanced == strong 77,551 (~4.1MB, the gates differentiate:
     *  32KB/proc-OFF vs 96KB/proc-ON+guard), ultra 134,555 net
     *  (+covers 137,914, ~6.3MB) — hzpro and the catalog rows ride
     *  NO named tier (the 6-8s parse / 527MB class is dead). */
    /** v1.4.37-beta86 (P0-2) — THE EXPLICIT TIER SETS (the owner's beta85
     *  field read: the tester's block score read BALANCED above STRONG —
     *  the tiers were never provably monotone, they were case-bodies whose
     *  inclusions lived in prose). The single source the rung pins:
     *  FAST_SET ⊆ BALANCED_SET ⊆ STRONG_SET ⊆ ULTRA_SET (the built-ins;
     *  ULTRA additionally carries the UBLOCK_* covers at the parse site).
     *  Every set is EXPLICIT so the monotonicity law is one assertion,
     *  never an inference from switch arms.
     *  v1.4.37-beta88 (Round 1.1) — THE TIER SHRINK (the owner's order
     *  verbatim: "SHRINK TIERS (kill the 6-8s parse + 527MB): REMOVE
     *  HaGeZi(hz) and the 300k catalog from strong/ultra DEFAULTS"),
     *  dated supersedes the beta86 strong-every-built-in half: hzpro
     *  (233,781 net rules / 5.4 MB on the repo fixtures) leaves EVERY
     *  named tier's set; easyprivacy (57,004 net) moves UP to ULTRA
     *  (the owner's own ultra band — "ultra=strong+UBLOCK_* covers
     *  (~100-150k)": ultra = 134,555 + the covers' 3,359 = 137,914 net,
     *  inside the band; strong alone reads 80,910 — below it). THE
     *  MEASURED LADDER (the repo fixtures): fast 71,073 net / balanced
     *  == strong 77,551 / ultra 134,555 (+covers 137,914) — the 6-8 s
     *  parse class (strong ~367K / ultra ~677K) and the 527MB PSS read
     *  are dead. THE HONEST SQUEEZE NOTE: balanced and strong share
     *  the built-in SET at the ~70K target (the owner's "strong≈fast+
     *  am+au+ac (~70k, NO hz)" — am/au already ride fast, so the named
     *  set is exactly fast+ac); the tier DIFFERENCE between them rides
     *  the runtime gates, not the list set (balanced: the 32 KB grouped
     *  sheet + procedural OFF; strong: the 96 KB sheet + procedural ON
     *  + the player guard) — the ⊆ monotonicity law holds (equality is
     *  subset-or-equal), the score ladder is guarded by the gates.
     *  v1.4.37-beta89 (P0) — THE BALANCED RETIREMENT (the owner's order:
     *  "remove/alias BALANCED_SET (keep STRONG 67k/ULTRA 125k)"): the
     *  pill drops the stop (Off/Fast/Strong/Ultra), FilterLists drops
     *  the row, and Prefs.filterPreset() migrates a stored "balanced"
     *  -> "strong" at the ONE read door — no named surface can commit
     *  this tier ever again. THE ARRAY STAYS as the LEGACY ALIAS (the
     *  owner's "remove/alias" choice, alias half): its body is
     *  byte-identical to beta88's balanced == strong's set, so a value
     *  that ever resurfaces (a restored legacy backup) parses exactly
     *  the honest strong lists; the pill never offers the stop, the
     *  budget/proc arms below keep their legacy cases as the same
     *  alias. STRONG_SET and ULTRA_SET ride UNCHANGED (the beta88
     *  ladder: strong 77,551 / ultra 137,914 net on the fixtures). */
    public static final String[] FAST_SET = {
            "antiafk", "peterlowe", "agurltrack", "agmobile", "easylist"};
    public static final String[] BALANCED_SET = {
            "antiafk", "peterlowe", "agurltrack", "agmobile", "easylist",
            "agcookie"};
    public static final String[] STRONG_SET = {
            "antiafk", "peterlowe", "agurltrack", "agmobile", "easylist",
            "agcookie"};
    /** v1.4.37-beta88 — ULTRA's OWN array (the owner's law: "ULTRA_SET
     *  must NOT alias STRONG_SET"): strong's set + easyprivacy — the
     *  tracker leg is ultra's named extra beside the UBLOCK_* covers
     *  (the guard rides strong+ultra; the covers ride ultra+ublock at
     *  the parse site). */
    public static final String[] ULTRA_SET = {
            "antiafk", "peterlowe", "agurltrack", "agmobile", "easylist",
            "agcookie", "easyprivacy"};
    // v1.4.37-beta117 (P2, zai-1): the array above is the RETIRED beta88
    // seven-list ultra (kept for the era rungs' monotonicity walk); the
    // unified ultra derives EVERY built-in (presetListOn returns true).

    private static boolean in(String[] set, String key) {
        for (String s : set) if (s.equals(key)) return true;
        return false;
    }

    /** v1.4.37-beta119 (zai-B, P1.5) — THE ROW'S TIER WORDS (the owner's
     *  ask: the Filter lists page shows which presets carry each list).
     *  Derived from the SAME predicate the parse walk reads
     *  (presetListOn), so a row can never claim a tier the engine does
     *  not parse the list under. "Custom only" for a list no preset
     *  derives. */
    public static String tierMembership(String key) {
        try {
            StringBuilder sb = new StringBuilder();
            if (presetListOn("low", key)) sb.append("Low");
            if (presetListOn("strong", key)) {
                if (sb.length() > 0) sb.append(" · ");
                sb.append("Strong");
            }
            if (presetListOn("ultra", key)) {
                if (sb.length() > 0) sb.append(" · ");
                sb.append("Ultra");
            }
            return sb.length() == 0 ? "Custom only" : sb.toString();
        } catch (Throwable t) {
            return "";
        }
    }

    // ------------------------------------------------------------------
    // v1.4.37-beta119 (zai-B, P2) — THE PRESET-SWITCH LINE + THE
    // ESSENTIAL-BLOCK SAFETY NET (the brief's P2.1 / P2.2; the owner's
    // law: every fix ships the diagnostics that prove it worked or NAME
    // the next corpse).
    //
    // P2.1 — `filter preset switch old=<x> new=<y> rules=<n> ms=<t>
    //        via=parse|swap` — ONE line whenever a NEW preset becomes the
    //        published build, from BOTH apply doors: the debounced parse's
    //        publish and the instant cached swap (tryPresetSwap — a cached
    //        tier applies with no parse, so a load-side line alone would
    //        never fire on a second visit to a tier). The process's first
    //        build logs nothing here (nothing was switched FROM — its own
    //        line is "filters ready ... preset="), and a light/core stage
    //        is not a switch (its rule count is a subset; the full
    //        publish's line carries the tier's real count).
    // P2.2 — `filter blocked essential host=<h> rule=<r> preset=<p>
    //        page=<base> leg=<leg> src=<webview|tunnel>` — a SAFETY NET,
    //        not a feature: the compat-essential hosts (the SiteBreakage
    //        gate's set — YouTube's and the major sites' own hosts) are
    //        never supposed to be blocked under ANY preset; the beta118
    //        corpse was Bolt's OWN cover line on YouTube's video resolver.
    //        Should a future list update or in-house rule ever block one,
    //        this line fires from the ONE funnel every consult path shares
    //        (blocked() — verdict() calls it; the tunnel's host-root
    //        question, the WebView intercept and the media pass all ride
    //        it), names the matching leg + the rule's identity, and
    //        repeats once per host per published build. It allows nothing:
    //        the verdict stands. (The brief's word "whitelisted" is
    //        deliberately not used — Bolt ships no YouTube whitelist;
    //        beta118 REMOVED a block.)
    private static volatile String publishedPreset = "";
    /** the app context of the engine's last load — the diag's own (the
     *  consult path carries no Context). Null in a bare JVM: the safety
     *  net is skipped there, never a crash. */
    private static volatile Context diagCtx = null;
    private static final java.util.Set<String> essentialNoted =
            java.util.Collections.synchronizedSet(new java.util.HashSet<String>());
    private static final int ESSENTIAL_NOTED_CAP = 32;

    // v1.4.37-beta119 (P2.2, zai-A) — "filter blocked whitelisted host=<h> rule=<r> preset=<p>"
    //        (the brief: "when a preset blocks a resource on a whitelisted
    //        domain, log it ... so future breakage is visible"). A BLOCKED
    //        request whose host a whitelist entry names — an @@ exception
    //        (the lists' own or the user's site rules) carries that host,
    //        yet THIS request was blocked: an $important block beat the
    //        exception, or the exception's own options (type, path, $domain)
    //        do not cover this request. One line per host per published
    //        build; the blocking rule is named through explainBlock. It
    //        allows nothing — the verdict stands.
    private static final java.util.Set<String> wlNoted =
            java.util.Collections.synchronizedSet(new java.util.HashSet<String>());
    private static final int WL_NOTED_CAP = 32;

    /** the printable shape of an @@ exception rule (the engine keeps rules
     *  as fields, never as source text — 650K of them). */
    private static String ruleShape(NetRule r) {
        if (r == null) return "?";
        StringBuilder sb = new StringBuilder("@@");
        if (r.hostKey != null) {
            // "||host^" (+ the literal after the '^': the parser keeps the
            // host itself in plain and the rest in plainRest)
            sb.append("||").append(r.hostKey).append('^');
            if (r.plainRest != null) sb.append(r.plainRest);
        } else if (r.plain != null) sb.append(r.plain);
        else if (r.regex != null) sb.append('/').append(r.regex.pattern()).append('/');
        return sb.toString();
    }

    private void noteWhitelistedBlock(String url, String pageHost, Type type,
                                      List<String> extraSiteRules) {
        try {
            String reqHost = Fx.hostOf(url);
            if (reqHost == null || reqHost.isEmpty()) return;
            if (wlNoted.contains(reqHost)) return;
            Context c = diagCtx;
            if (c == null) return;
            // is the domain whitelisted? an @@ rule naming the request host
            // (or a parent domain of it): the allow bucket's host index,
            // then the user's own site rules
            boolean whitelisted = false;
            Buckets al = allow;
            String h = reqHost;
            while (h != null && !h.isEmpty() && !whitelisted && al != null) {
                List<NetRule> rs = al.byHost.get(h);
                if (rs != null) {
                    for (NetRule r : rs) {
                        if (r.hostKey != null && r.hostKey.equals(h)) { whitelisted = true; break; }
                    }
                }
                int dot = h.indexOf('.');
                h = dot > 0 ? h.substring(dot + 1) : null;
            }
            if (!whitelisted && extraSiteRules != null) {
                for (String rule : extraSiteRules) {
                    if (rule == null || !rule.startsWith("@@") || !rule.startsWith("@@||")) continue;
                    String hk = Fx.hostOf("https://" + rule.substring(4).replace('^', '/'));
                    if (hk != null && !hk.isEmpty()
                            && (reqHost.equals(hk) || reqHost.endsWith("." + hk))) {
                        whitelisted = true;
                        break;
                    }
                }
            }
            if (!whitelisted) return;
            synchronized (wlNoted) {
                if (wlNoted.size() >= WL_NOTED_CAP) wlNoted.clear();
                if (!wlNoted.add(reqHost)) return;
            }
            String rule = "?";
            String ex = explainBlock(url, pageHost, type, extraSiteRules);
            if (ex != null) {
                int sp = ex.indexOf(' ');
                rule = sp > 0 ? ex.substring(sp + 1) : ex;
            }
            Diag.log(c, "filter blocked whitelisted host=" + reqHost
                    + " rule=" + rule + " preset=" + presetWord(sPreset));
        } catch (Throwable ignored) {}
    }

    /** The hosts the major sites cannot run without — the tunnel must pipe
     *  every one of them under every preset (SiteBreakageGateTest is the
     *  law; this array is the diag's copy of the same names — exact
     *  lower-case hosts; an ad host is never listed). Every googlevideo
     *  edge host (rr1---sn-*.googlevideo.com) is YouTube's own media CDN.
     *  Public: the gates assert membership + the ad-host exclusion. */
    public static final String[] COMPAT_ESSENTIAL_HOSTS = {
            "www.youtube.com", "m.youtube.com", "music.youtube.com", "tv.youtube.com",
            "www.youtube-nocookie.com", "youtubei.googleapis.com", "s.youtube.com",
            "redirector.googlevideo.com", "manifest.googlevideo.com", "i.ytimg.com",
            "i9.ytimg.com", "yt3.ggpht.com", "yt3.googleusercontent.com",
            "www.google.com", "www.gstatic.com", "fonts.gstatic.com",
            "accounts.google.com", "apis.google.com", "encrypted.google.com",
            "www.googleapis.com", "lh3.googleusercontent.com",
            "github.com", "api.github.com", "avatars.githubusercontent.com",
            "raw.githubusercontent.com", "github.githubassets.com",
            "objects.githubusercontent.com", "codeload.github.com",
            "en.wikipedia.org", "upload.wikimedia.org", "commons.wikimedia.org",
            "www.wikipedia.org", "www.reddit.com", "old.reddit.com",
            "www.redditstatic.com", "preview.redd.it",
            "x.com", "twitter.com", "abs.twimg.com", "pbs.twimg.com", "api.x.com",
            "www.instagram.com", "static.cdninstagram.com",
            "scontent.cdninstagram.com", "i.instagram.com",
    };
    private static final java.util.HashSet<String> COMPAT_ESSENTIAL =
            new java.util.HashSet<>(java.util.Arrays.asList(COMPAT_ESSENTIAL_HOSTS));

    public static boolean isCompatEssential(String host) {
        if (host == null) return false;
        String h = host.toLowerCase(java.util.Locale.ROOT);
        if (COMPAT_ESSENTIAL.contains(h)) return true;
        return h.endsWith(".googlevideo.com");
    }

    /** "" reads "off" in the diag lines (the brief's four-word enum). */
    private static String presetWord(String p) {
        return (p == null || p.isEmpty()) ? "off" : p;
    }

    /** the preset of the last PUBLISHED build as the diag prints it. */
    public static String publishedPresetWord() {
        return presetWord(publishedPreset);
    }

    private static void notePresetSwitch(Context c, String prev, String now,
            int rules, long ms, String via) {
        try {
            publishedPreset = (now == null) ? "" : now;
            if (prev == null || prev.isEmpty() || prev.equals(now)) return;
            Diag.log(c, "filter preset switch old=" + presetWord(prev)
                    + " new=" + presetWord(now) + " rules=" + rules
                    + " ms=" + ms + " via=" + via);
        } catch (Throwable ignored) {}
    }

    private static void noteEssentialBlock(String url, String pageHost,
            Type type, List<String> extraSiteRules) {
        try {
            String host = Fx.hostOf(url);
            if (!isCompatEssential(host)) return;
            if (essentialNoted.contains(host)) return;
            Context c = diagCtx;
            if (c == null) return;
            FilterEngine eng = get();
            String ex = eng.explainBlock(url, pageHost, type, extraSiteRules);
            String leg = "?", rule = "?";
            if (ex != null) {
                int sp = ex.indexOf(' ');
                leg = sp > 0 ? ex.substring(0, sp) : ex;
                rule = sp > 0 ? ex.substring(sp + 1) : "?";
            }
            if (essentialNoted.size() >= ESSENTIAL_NOTED_CAP) essentialNoted.clear();
            essentialNoted.add(host);
            String u = url.toLowerCase(java.util.Locale.ROOT);
            Diag.log(c, "filter blocked essential host=" + host
                    + " rule=" + rule + " preset=" + presetWord(eng.sPreset)
                    + " page=" + ((pageHost == null || pageHost.isEmpty())
                            ? "-" : Fx.baseDomain(pageHost))
                    + " leg=" + leg + " src=" + (u.endsWith("?tunnel=1") ? "tunnel" : "webview"));
        } catch (Throwable ignored) {}
    }

    /** the matching rule's identity for the safety net: the host anchor of
     *  a ||rule, a regex's source, or the plain needle (the raw list line
     *  is not kept per rule — 650K of them; the anchor finds the line in
     *  the list text). */
    private static String ruleId(NetRule r) {
        try {
            if (r.hostKey != null && !r.hostKey.isEmpty()) return "||" + r.hostKey + "^";
            if (r.regex != null) return "/" + r.regex.pattern() + "/";
            if (r.plain != null && !r.plain.isEmpty()) return r.plain;
        } catch (Throwable ignored) {}
        return "?";
    }

    /** the first matching rule of a bucket (the same walk matchBucket
     *  probes: the host chain, then the catch-all regexes). */
    private String firstBucketMatch(Buckets b, String url, String reqHost,
            String pageHost, Type type, boolean third) {
        if (b.byHost.size() > 0 && !reqHost.isEmpty()) {
            String h = reqHost;
            while (h != null && !h.isEmpty()) {
                List<NetRule> rs = b.byHost.get(h);
                if (rs != null) {
                    for (NetRule r : rs) {
                        if (ruleMatch(r, url, reqHost, pageHost, type, third))
                            return ruleId(r);
                    }
                }
                int dot = h.indexOf('.');
                h = dot > 0 ? h.substring(dot + 1) : null;
            }
        }
        for (NetRule r : b.catchAll) {
            if (ruleMatch(r, url, reqHost, pageHost, type, third)) return ruleId(r);
        }
        return null;
    }

    private final class ExplainScan implements AhoCorasick.Sink {
        private final String url, reqHost, pageHost;
        private final Type type;
        private final boolean third;
        String block = null;
        boolean allowHit = false;
        ExplainScan(String url, String reqHost, String pageHost, Type type, boolean third) {
            this.url = url; this.reqHost = reqHost; this.pageHost = pageHost;
            this.type = type; this.third = third;
        }
        @Override public boolean accept(Object payload) {
            NetRule r = (NetRule) payload;
            if (r.popupOnly) return true;
            if (ruleMatch(r, url, reqHost, pageHost, type, third)) {
                if (r.allow) { allowHit = true; return false; }
                if (block == null) block = ruleId(r);
            }
            return true;
        }
    }

    /** the block's provenance for the safety-net line — which leg fired
     *  and the matching rule's identity — mirroring blocked()'s own
     *  precedence (site rules, $important, allow, the automaton, the
     *  block bucket). Diagnostic use only: evaluated on demand for a
     *  blocked COMPAT-ESSENTIAL host, never on the consult path. Returns
     *  "<leg> <ruleId>" or null when the request is not blocked (or an
     *  allow rule won). */
    public String explainBlock(String url, String pageHost, Type type,
            List<String> extraSiteRules) {
        try {
            if (!ready || url == null) return null;
            String u = url.toLowerCase(java.util.Locale.ROOT);
            if (!u.startsWith("http:") && !u.startsWith("https:")) return null;
            if (type == Type.DOCUMENT) return null;
            String reqHost = Fx.hostOf(u);
            if (isCaptchaHost(reqHost)) return null;
            boolean third = pageHost != null && !pageHost.isEmpty()
                    && !Fx.baseDomain(reqHost).equals(Fx.baseDomain(pageHost));
            if (extraSiteRules != null) {
                for (String rule : extraSiteRules) {
                    if (rule == null || rule.isEmpty()) continue;
                    boolean isAllow = rule.startsWith("@@");
                    String pat = isAllow ? rule.substring(2) : rule;
                    if (matchSimple(pat, u)) return isAllow ? null : "site " + pat;
                }
            }
            if (!importantBlocks.isEmpty()) {
                for (NetRule r : importantBlocks) {
                    if (ruleMatch(r, u, reqHost, pageHost, type, third))
                        return "important " + ruleId(r);
                }
            }
            if (matchBucket(allow, u, reqHost, pageHost, type, third)) return null;
            AhoCorasick a = ac;
            if (a != null && a.size() > 0) {
                ExplainScan s = new ExplainScan(u, reqHost, pageHost, type, third);
                a.scan(u, s);
                if (s.allowHit) return null;
                if (s.block != null) return "ac " + s.block;
            }
            String hit = firstBucketMatch(block, u, reqHost, pageHost, type, third);
            return hit == null ? null : "block " + hit;
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.37-beta86 (P0-2) — the tiers' full universe IS the engine's own
     *  BUILTIN_KEYS (declared below, line ~1122: the eight preset-derived
     *  built-in keys, byte-identical membership) — the monotonicity walk
     *  reads THAT one declaration; no duplicate.
     *  v1.4.37-beta88 (Round 1.1) — EVERY named tier now reads its OWN
     *  explicit array (the shrink made the arms honest: strong/ultra are
     *  no longer "every built-in" — hzpro is in NEITHER set, and ultra's
     *  set is its own). "ublock" keeps EVERY built-in (the legacy
     *  everything tier — its own law, outside the pill's five stops);
     *  custom reads the user's own list_ prefs (the caller). */
    public static boolean presetListOn(String preset, String key) {
        switch (preset) {
            // v1.4.37-beta117 (P2, zai-1) — THE PRESET UNIFICATION (the
            // owner's (c): "unify to off / low / strong / ultra"): LOW is the
            // old "fast" tier (FAST_SET — easylist rides its single full
            // load, the beta66 law); STRONG is unchanged; ULTRA is the FULL
            // set — the old uBlock level + the old 7-list ultra merged (the
            // owner: "low+fast -> low; ublock+ultra -> ultra = full list
            // set"). The three retired ids stay as LEGACY-ALIAS ARMS (the
            // beta89 balanced precedent): Prefs.filterPreset() migrates them
            // at the one read door; these arms are the honest backstop for a
            // resurfaced legacy value.
            case "low":
            case "fast":            // legacy alias (beta117)
                return in(FAST_SET, key);
            case "balanced":        // legacy alias (beta89)
                return in(BALANCED_SET, key);
            case "strong":
                return in(STRONG_SET, key);
            case "ultra":
            case "ublock":          // legacy alias (beta117): the full set
                return true;        // every built-in (ULTRA_SET is retired below)
            default:
                return true;        // custom: the caller reads the user's own prefs
        }
    }

    /** the preset's generic-sheet budget (the beta31 budget law's walk,
     *  the same +48 accounting — only the bar moves): fast = 0 (the
     *  generic sheet is OFF — site-specific selectors only, the walk
     *  breaks at once); balanced = 32 KB (the beta89 legacy-alias case —
     *  unreachable via any named surface, kept for a resurfaced legacy
     *  value's honest gates); strong/custom = 96 KB; ultra
     *  = uncapped (the whole generic set — the everything tier). */
    public static int presetSheetBudget(String preset) {
        switch (preset) {
            case "low":
            case "fast": return 0;            // legacy alias
            case "balanced": return 32_000;   // legacy alias (beta89)
            // v1.4.37-beta117 (P2, zai-1): the unified ULTRA takes the beta87
            // FIELD SHEET CAP (128 KB of selector text per document — the
            // beta84 log read 275 KB parsed on the renderer main thread at
            // every document and "adblock made the browsing experience
            // slower"). The old ultra's UNCAPPED sheet is retired with its
            // id: the full list set under the PRIME LAW keeps the cap.
            case "ultra":
            case "ublock": return 128_000;    // legacy alias
            default: return 96_000;           // strong + custom (beta62 parity)
        }
    }

    /** the preset's scriptlet gate (the LIST half of scriptletJs — the
     *  user's own site rules always ride): OFF only under fast. */
    public static boolean presetScriptlets(String preset) {
        return !"low".equals(preset);
    }

    /** the preset's procedural :has-text() gate (same split): ON under
     *  strong/ultra/custom, OFF under fast/balanced. */
    public static boolean presetProc(String preset) {
        return "strong".equals(preset) || "ultra".equals(preset)   // beta117 P2: ultra = the old ultra + ublock
                || "custom".equals(preset);
    }

    /** the preset's wave law: fast runs NO heavy wave (v1.4.37-beta66:
     *  its FIVE lists — the four light legs + EasyList, ~71 K live
     *  rules — all ride the single full load; nothing is deferred,
     *  nothing to schedule — the display-ad blocking is active from
     *  page 1); every other tier keeps the beta62 two-wave law. */
    public static boolean presetHeavyWave(String preset) {
        return !"low".equals(preset);
    }

    /** v1.4.37-beta72 (uBlock round) — THE CATALOG DERIVATION: the ublock
     *  tier is full uBlock Origin, so the download-only catalog (the four
     *  uBlock Origin filter lists + AdGuard Base + HaGeZi Multi Ultimate)
     *  joins the parse set automatically (downloaded on demand through the
     *  first-run fetch). Every other tier keeps the user's own opt-ins
     *  (catalog rows stay manual).
     *  v1.4.37-beta86 (P0-2) — ULTRA DERIVES THE FULL CATALOG TOO (the
     *  owner's law: Ultra = the feat uBlock FULL set + custom-always).
     *  v1.4.37-beta88 (Round 1.1) — ULTRA DERIVES NOTHING (dated
     *  supersedes the beta86 ultra half, the owner's order verbatim:
     *  "REMOVE ... the 300k catalog from strong/ultra DEFAULTS" — the
     *  owner's device carries the opted-in 306K pair; deriving or even
     *  honoring the toggle at the pill tiers would re-create the
     *  448K-rule / 527MB class at the very tier the shrink targets).
     *  The catalog rows now ride ONLY the legacy ublock tier (derived,
     *  its own beta72 law) and an EXPLICIT custom-tier opt-in — the
     *  pill's four stops parse NONE.
     *  v1.4.37-beta119 (zai-B) — THE COMMENT ABOVE IS HISTORY; the code
     *  below is the truth since the beta117 preset unification (zai-1):
     *  "ublock" merged INTO "ultra" (the owner: "ublock+ultra -> ultra =
     *  the full list set"), so ULTRA DERIVES THE FULL CATALOG again (and
     *  every built-in — presetListOn's ultra arm). Low and Strong still
     *  parse none of it. Dated here so the stale beta88 paragraph can no
     *  longer be read as the current law (it was left in place by the
     *  merge). */
    public static boolean presetCatalogOn(String preset, String key) {
        if (!"ultra".equals(preset)) return false;
        return catalogEntry(key) != null;
    }

    /** v1.4.37-beta72 (uBlock round) — THE uBLOCK HOST COVER: dedicated
     *  third-party ad/tracking/telemetry hosts whose lists only carry
     *  PATH-shaped or typed rules, so a host-level blocker (the tunnel
     *  CONNECT refusal + the DNS-grade probes) never saw them. The ublock
     *  tier adds these THIRD-PARTY host rules (first-party use stays
     *  intact: visiting the service itself is never blocked). Resolved as
     *  real network rules by the same parser — the list is served by the
     *  engine, never by special-case code. Only the ublock tier parses it
     *  (Low and Balanced stay lean and non-breaking). */
    private static final String UBLOCK_HOST_COVER =
            "||ironsource.mobi^$third-party\n"
            // v1.4.37-beta118 (P0, zai-1) — THE YOUTUBE REDIRECTOR LINES ARE
            // REMOVED ("||redirector.googlevideo.com^$third-party" and
            // "||s.youtube.com^$third-party", the beta72 cover's first two
            // lines). THE OWNER'S FIELD LOG under ultra: YouTube would not
            // load ("tunnel refuse" for youtube-related hosts, a 7.2 s
            // finish). THE CAUSE (reproduced on the real engine over the
            // real lists): the redirector is YouTube's OWN video resolver —
            // every playback starts at redirector.googlevideo.com before it
            // hops to the rr*.googlevideo.com stream hosts — but it sits on
            // a different registrable domain, so to youtube.com it reads as
            // THIRD-PARTY and this host-root cover matched it. The tunnel
            // refuses a CONNECT from a HOST-root verdict (a synthetic
            // "https://host/?tunnel=1"), so the beta88 path-level allow for
            // /videoplayback? below could never reach it: the whole host
            // died at connect and the player could resolve no video. NO
            // LIST blocks either host (verified against every list of the
            // ultra set), and neither host serves ads — removing the two
            // lines removes no ad blocking: ads.youtube.com,
            // googleads.g.doubleclick.net, static.doubleclick.net,
            // pagead2.googlesyndication.com, doubleclick.net, dai.google.com
            // and the player's ad_break / ad-stat paths keep their rules.
            + "||bnc.lt^$third-party\n"
            + "||mineralt.io^$third-party\n"
            + "||i.instagram.com^$third-party\n"
            + "||widgets.pinterest.com^$third-party\n"
            + "||amoeba.web.roku.com^$third-party\n"
            + "||ngfts.lge.com^$third-party\n"
            + "||us.ibs.lgappstv.com^$third-party\n"
            + "||cdn.dynamicyield.com^$third-party\n"
            + "||st.dynamicyield.com^$third-party\n"
            + "||clientstream.launchdarkly.com^$third-party\n"
            + "||api.onesignal.com^$third-party\n"
            + "||cdn.onesignal.com^$third-party\n"
            + "||click.mailchimp.com^$third-party\n"
            + "||list-manage.com^$third-party\n"
            + "||static.klaviyo.com^$third-party\n"
            + "||a.klaviyo.com^$third-party\n"
            + "||widget.intercom.io^$third-party\n"
            + "||dai.google.com^$third-party\n"
            + "||ssl.p.jwpcdn.com^$third-party\n"
            + "||prd.jwpltx.com^$third-party\n"
            + "||tvinteractive.tv^$third-party\n"
            + "||settings-win.data.microsoft.com^$third-party\n"
            + "||xp.apple.com^$third-party\n"
            + "||snap.licdn.com^$third-party\n"
            + "||graph.instagram.com^$third-party\n"
            + "||udc.yahoo.com^$third-party\n"
            + "||tagmanager.google.com^$third-party\n"
            + "||b.scorecardresearch.com^$third-party\n"
            + "||static.cloudflareinsights.com^$third-party\n"
            + "||cloudflareinsights.com^$third-party\n"
            + "||app.posthog.com^$third-party\n"
            + "||eu.posthog.com^$third-party\n"
            + "||us.i.posthog.com^$third-party\n"
            + "||rudderstack.com^$third-party\n"
            + "||snowplowanalytics.com^$third-party\n"
            + "||fingerprintjs.com^$third-party\n"
            + "||fpjs.io^$third-party\n"
            + "||siftscience.com^$third-party\n"
            + "||cdn.siftscience.com^$third-party\n"
            + "||permutive.com^$third-party\n"
            + "||bluekai.com^$third-party\n"
            + "||onetag-sys.com^$third-party\n"
            + "||pippio.com^$third-party\n"
            + "||id5-sync.com^$third-party\n"
            + "||sync.mathtag.com^$third-party\n"
            + "||crwdcntrl.net^$third-party\n"
            + "||bidswitch.com^$third-party\n"
            + "||uidapi.com^$third-party\n"
            + "||rlcdn.com^$third-party\n"
            + "||appsflyer.com^$third-party\n"
            + "||adjust.com^$third-party\n"
            + "||branch.io^$third-party\n"
            + "||kochava.com^$third-party\n"
            + "||singular.net^$third-party\n"
            + "||notify.bugsnag.com^$third-party\n"
            + "||api.bugsnag.com^$third-party\n"
            + "||browser.sentry-cdn.com^$third-party\n"
            + "||ingest.sentry.io^$third-party\n"
            + "||bam.nr-data.net^$third-party\n"
            + "||bam-cell.nr-data.net^$third-party\n"
            + "||js-agent.newrelic.com^$third-party\n"
            + "||browser-intake.datadoghq.com^$third-party\n"
            + "||cdn.lr-ingest.com^$third-party\n"
            + "||l.r.lr-ingest.com^$third-party\n"
            + "||coinimp.com^$third-party\n"
            + "||webminepool.com^$third-party\n"
            + "||minero.cc^$third-party\n"
            + "||moneroominer.rocks^$third-party\n"
            + "||popads.net^$third-party\n"
            + "||popcash.net^$third-party\n"
            + "||popmyads.com^$third-party\n"
            + "||clickadu.com^$third-party\n"
            + "||trafficjunky.com^$third-party\n"
            + "||exoclick.com^$third-party\n"
            + "||juicyads.com^$third-party\n"
            + "||statdynamic.com^$third-party\n"
            + "||pixel.facebook.com^$third-party\n"
            + "||an.facebook.com^$third-party\n"
            + "||connect.facebook.net^$third-party\n"
            + "||graph.facebook.com^$third-party\n"
            + "||sc-static.net^$third-party\n"
            + "||tr.snapchat.com^$third-party\n"
            + "||ads.snapchat.com^$third-party\n"
            + "||sc-analytics.appspot.com^$third-party\n"
            + "||ads.linkedin.com^$third-party\n"
            + "||analytics.pointdrive.linkedin.com^$third-party\n"
            + "||px.ads.linkedin.com^$third-party\n"
            + "||static.ads-twitter.com^$third-party\n"
            + "||ads-api.twitter.com^$third-party\n"
            + "||events.redditmedia.com^$third-party\n"
            + "||pixel.redditmedia.com^$third-party\n"
            + "||ads-api.x.com^$third-party\n"
            + "||events.reddit.com^$third-party\n"
            + "||ads-api.tiktok.com^$third-party\n"
            + "||ads-sg.tiktok.com^$third-party\n"
            + "||business-api.tiktok.com^$third-party\n"
            + "||log.byteoversea.com^$third-party\n"
            + "||mon.byteoversea.com^$third-party\n"
            + "||mcs-va.tiktokv.com^$third-party\n"
            + "||ads.pinterest.com^$third-party\n"
            + "||log.pinterest.com^$third-party\n"
            + "||ct.pinterest.com^$third-party\n"
            + "||trk.pinterest.com^$third-party\n"
            + "||qevents.quora.com^$third-party\n"
            + "||px.srvcs.tumblr.com^$third-party\n"
            + "||ads.vk.com^$third-party\n"
            + "||ad.mail.ru^$third-party\n"
            + "||top.fwz1.mail.ru^$third-party\n"
            + "||advertising.apple.com^$third-party\n"
            + "||tr.iadsdk.apple.com^$third-party\n"
            + "||iadsdk.apple.com^$third-party\n"
            + "||metrics.icloud.com^$third-party\n"
            + "||api-adservices.apple.com^$third-party\n"
            + "||iot-eu-logser.realme.com^$third-party\n"
            + "||bdapi-ads.realmemobile.com^$third-party\n"
            + "||adsfs.oppomobile.com^$third-party\n"
            + "||adx.ads.oppomobile.com^$third-party\n"
            + "||data.ads.oppomobile.com^$third-party\n"
            + "||click.oneplus.cn^$third-party\n"
            + "||open.oneplus.net^$third-party\n"
            + "||metrics.data.hicloud.com^$third-party\n"
            + "||metrics2.hicloud.com^$third-party\n"
            + "||logservice.hicloud.com^$third-party\n"
            + "||logbak.hicloud.com^$third-party\n"
            + "||grs.huawei.com^$third-party\n"
            + "||api.ad.xiaomi.com^$third-party\n"
            + "||data.mistat.xiaomi.com^$third-party\n"
            + "||sdkconfig.ad.xiaomi.com^$third-party\n"
            + "||sdkconfig.ad.intl.xiaomi.com^$third-party\n"
            + "||globalapi.ad.xiaomi.com^$third-party\n"
            + "||tracking.rus.miui.com^$third-party\n"
            + "||samsungads.com^$third-party\n"
            + "||smetrics.samsung.com^$third-party\n"
            + "||nmetrics.samsung.com^$third-party\n"
            + "||ads.roku.com^$third-party\n"
            + "||ads.vizio.com^$third-party\n"
            + "||vortex.data.microsoft.com^$third-party\n"
            + "||vortex-win.data.microsoft.com^$third-party\n"
            + "||telemetry.microsoft.com^$third-party\n"
            + "||device-metrics-us.amazon.com^$third-party\n"
            + "||device-metrics-us-2.amazon.com^$third-party\n"
            + "||mads-eu.amazon.com^$third-party\n"
            + "||logs.roku.com^$third-party\n"
            + "||cmp.inmobi.com^$third-party\n"
            + "||sourcepoint.mgr.consensu.org^$third-party\n"
            + "||www.anrdoezrs.net^$third-party\n"
            + "||www.dpbolvw.net^$third-party\n"
            + "||www.tkqlhce.net^$third-party\n"
            + "||shareasale.com^$third-party\n"
            + "||click.linksynergy.com^$third-party\n"
            + "||d.impactradius-event.com^$third-party\n"
            + "||zenaps.com^$third-party\n"
            + "||prf.hn^$third-party\n"
            + "||partnerstack.com^$third-party\n"
            + "||t.pepperjamnetwork.com^$third-party\n"
            + "||s.skimresources.com^$third-party\n"
            + "||hotjar.com^$third-party\n"
            + "||static.hotjar.com^$third-party\n"
            + "||script.hotjar.com^$third-party\n"
            + "||google-analytics.com^$third-party\n"
            + "||googletagmanager.com^$third-party\n"
            + "||googleadservices.com^$third-party\n"
            + "||adservice.google.com^$third-party\n"
            + "||pagead2.googlesyndication.com^$third-party\n"
            + "||an.yandex.ru^$third-party\n"
            + "||yabs.yandex.ru^$third-party\n"
            + "||mc.yandex.ru^$third-party\n"
            + "||js.sentry-cdn.com^$third-party\n"
            + "||js.bugsnag.com^$third-party\n"
            + "||bugsnag.com^$third-party\n"
            + "||sentry-cdn.com^$third-party\n"
            + "||sentry.io^$third-party\n"
            + "||newrelic.com^$third-party\n"
            + "||nr-data.net^$third-party\n"
            + "||datadoghq.com^$third-party\n"
            + "||posthog.com^$third-party\n"
            + "||rudderlabs.com^$third-party\n"
            + "||mathtag.com^$third-party\n"
            + "||everesttech.net^$third-party\n"
            + "||lr-ingest.com^$third-party\n"
            + "||tiktokv.com^$third-party\n"
            + "||redditmedia.com^$third-party\n"
            + "||ads-twitter.com^$third-party\n"
            + "||licdn.com^$third-party\n"
            + "||2o7.net^$third-party\n"
            + "||lgsmartad.com^$third-party\n"
            + "||lgappstv.com^$third-party\n"
            + "||fwmrm.net^$third-party\n"
            + "||innovid.com^$third-party\n"
            + "||tremorhub.com^$third-party\n"
            + "||connatix.com^$third-party\n"
            + "||brightcove.com^$third-party\n"
            + "||jwpsrv.com^$third-party\n"
            + "||jwpltx.com^$third-party\n"
            + "||dynamicyield.com^$third-party\n"
            + "||launchdarkly.com^$third-party\n"
            + "||onesignal.com^$third-party\n"
            + "||klaviyo.com^$third-party\n"
            + "||customer.io^$third-party\n"
            + "||marketo.net^$third-party\n"
            + "||braze.com^$third-party\n"
            + "||driftt.com^$third-party\n"
            + "||hubspot.com^$third-party\n"
            + "||optimizely.com^$third-party\n"
            + "||skimresources.com^$third-party\n"
            + "||redirectingat.com^$third-party\n"
            + "||viglink.com^$third-party\n"
            + "||linksynergy.com^$third-party\n"
            + "||impactradius-event.com^$third-party\n"
            + "||awin1.com^$third-party\n"
            + "||anrdoezrs.net^$third-party\n"
            + "||dpbolvw.net^$third-party\n"
            + "||tkqlhce.com^$third-party\n"
            + "||pepperjamnetwork.com^$third-party\n"
            + "||refersion.com^$third-party\n"
            + "||scorecardresearch.com^$third-party\n"
            + "||adxpansion.com^$third-party\n"
            + "||adsterra.com^$third-party\n"
            + "||propellerads.com^$third-party\n"
            + "||onclickads.net^$third-party\n"
            + "||adcash.com^$third-party\n"
            + "||mgid.com^$third-party\n"
            + "||revcontent.com^$third-party\n"
            + "||outbrain.com^$third-party\n"
            + "||taboola.com^$third-party\n"
            + "||criteo.com^$third-party\n"
            + "||criteo.net^$third-party\n"
            + "||rubiconproject.com^$third-party\n"
            + "||pubmatic.com^$third-party\n"
            + "||openx.net^$third-party\n"
            + "||casalemedia.com^$third-party\n"
            + "||adform.net^$third-party\n"
            + "||adsrvr.org^$third-party\n"
            + "||amazon-adsystem.com^$third-party\n"
            + "||doubleclick.net^$third-party\n"
            + "||googlesyndication.com^$third-party\n"
            + "||yandex.ru^$third-party\n"
            + "||yandex.net^$third-party\n"
            + "||mrads.ru^$third-party\n"
            + "||adfox.ru^$third-party\n"
            + "||mail.ru^$third-party\n"
            + "||vk.com^$third-party\n"
            + "||ok.ru^$third-party\n"
            + "||gismeteo.ru^$third-party\n"
            // v1.4.37-beta72 (uBlock round 2) — THE AD-TEST HOST GAP: real
            // ad, analytics, tracking and OEM-telemetry hosts the browser
            // lists only carried as path/typed rules. These are the
            // Turtlecute/d3ward probe families (adsets, analytics, error
            // trackers, social pixels, OEM telemetry) — same $third-party
            // law: first-party use stays intact.
            + "||adtago.s3.amazonaws.com^$third-party\n"
            + "||analyticsengine.s3.amazonaws.com^$third-party\n"
            + "||analytics.s3.amazonaws.com^$third-party\n"
            + "||advice-ads.s3.amazonaws.com^$third-party\n"
            + "||pagead2.googleadservices.com^$third-party\n"
            + "||afs.googlesyndication.com^$third-party\n"
            + "||stats.g.doubleclick.net^$third-party\n"
            + "||ad.doubleclick.net^$third-party\n"
            + "||static.doubleclick.net^$third-party\n"
            + "||m.doubleclick.net^$third-party\n"
            + "||mediavisor.doubleclick.net^$third-party\n"
            + "||ads30.adcolony.com^$third-party\n"
            + "||adc3-launch.adcolony.com^$third-party\n"
            + "||events3alt.adcolony.com^$third-party\n"
            + "||wd.adcolony.com^$third-party\n"
            + "||static.media.net^$third-party\n"
            + "||media.net^$third-party\n"
            + "||analytics.google.com^$third-party\n"
            + "||click.googleanalytics.com^$third-party\n"
            + "||ssl.google-analytics.com^$third-party\n"
            + "||adm.hotjar.com^$third-party\n"
            + "||identify.hotjar.com^$third-party\n"
            + "||insights.hotjar.com^$third-party\n"
            + "||surveys.hotjar.com^$third-party\n"
            + "||careers.hotjar.com^$third-party\n"
            + "||mouseflow.com^$third-party\n"
            + "||cdn.mouseflow.com^$third-party\n"
            + "||o2.mouseflow.com^$third-party\n"
            + "||gtm.mouseflow.com^$third-party\n"
            + "||api.mouseflow.com^$third-party\n"
            + "||tools.mouseflow.com^$third-party\n"
            + "||cdn-test.mouseflow.com^$third-party\n"
            + "||freshmarketer.com^$third-party\n"
            + "||claritybt.freshmarketer.com^$third-party\n"
            + "||fwtracks.freshmarketer.com^$third-party\n"
            + "||luckyorange.com^$third-party\n"
            + "||api.luckyorange.com^$third-party\n"
            + "||realtime.luckyorange.com^$third-party\n"
            + "||cdn.luckyorange.com^$third-party\n"
            + "||w1.luckyorange.com^$third-party\n"
            + "||upload.luckyorange.net^$third-party\n"
            + "||cs.luckyorange.net^$third-party\n"
            + "||settings.luckyorange.net^$third-party\n"
            + "||stats.wp.com^$third-party\n"
            + "||sessions.bugsnag.com^$third-party\n"
            + "||app.bugsnag.com^$third-party\n"
            + "||app.getsentry.com^$third-party\n"
            + "||ads.youtube.com^$third-party\n"
            + "||analytics.tiktok.com^$third-party\n"
            + "||analytics-sg.tiktok.com^$third-party\n"
            + "||ads.tiktok.com^$third-party\n"
            + "||ads.yahoo.com^$third-party\n"
            + "||analytics.yahoo.com^$third-party\n"
            + "||geo.yahoo.com^$third-party\n"
            + "||udcm.yahoo.com^$third-party\n"
            + "||analytics.query.yahoo.com^$third-party\n"
            + "||partnerads.ysm.yahoo.com^$third-party\n"
            + "||log.fc.yahoo.com^$third-party\n"
            + "||gemini.yahoo.com^$third-party\n"
            + "||adtech.yahooinc.com^$third-party\n"
            + "||extmaps-api.yandex.net^$third-party\n"
            + "||appmetrica.yandex.ru^$third-party\n"
            + "||adfstat.yandex.ru^$third-party\n"
            + "||metrika.yandex.ru^$third-party\n"
            + "||offerwall.yandex.net^$third-party\n"
            + "||adfox.yandex.ru^$third-party\n"
            + "||auction.unityads.unity3d.com^$third-party\n"
            + "||webview.unityads.unity3d.com^$third-party\n"
            + "||config.unityads.unity3d.com^$third-party\n"
            + "||adserver.unityads.unity3d.com^$third-party\n"
            + "||iot-logser.realme.com^$third-party\n"
            + "||bdapi-in-ads.realmemobile.com^$third-party\n"
            + "||data.mistat.india.xiaomi.com^$third-party\n"
            + "||data.mistat.rus.xiaomi.com^$third-party\n"
            + "||ck.ads.oppomobile.com^$third-party\n"
            + "||metrics2.data.hicloud.com^$third-party\n"
            + "||grs.hicloud.com^$third-party\n"
            + "||logservice1.hicloud.com^$third-party\n"
            + "||samsung-com.112.2o7.net^$third-party\n"
            + "||analytics-api.samsunghealthcn.com^$third-party\n"
            + "||metrics.mzstatic.com^$third-party\n"
            + "||books-analytics-events.apple.com^$third-party\n"
            + "||weather-analytics-events.apple.com^$third-party\n"
            + "||notes-analytics-events.apple.com^$third-party\n"
            + "||open.oneplus.net^$third-party\n"
            // v1.4.37-beta73 — the second ad-block test's missed hosts
            // (adnxs, pendo, app.link, crypto, social, OEM, consent, A/B
            // test, email and video trackers). Third-party only, important
            // so an old @@ exception cannot re-open the tracker.
            + "||adnxs.com^$third-party,important\n"
            + "||pendo.io^$third-party,important\n"
            + "||app.link^$third-party,important\n"
            + "||cpu.js.org^$third-party,important\n"
            + "||staticxx.facebook.com^$third-party,important\n"
            + "||platform.twitter.com^$third-party,important\n"
            + "||platform.instagram.com^$third-party,important\n"
            + "||st-widget.s3.amazonaws.com^$third-party,important\n"
            + "||clientservices.googleapis.com^$third-party,important\n"
            + "||onetrust.io^$third-party,important\n"
            + "||sp-prod.net^$third-party,important\n"
            + "||optanon.blob.core.windows.net^$third-party,important\n"
            + "||trustarc.com^$third-party,important\n"
            + "||split.io^$third-party,important\n"
            + "||configcat.com^$third-party,important\n"
            + "||flagsmith.com^$third-party,important\n"
            + "||mailerlite.com^$third-party,important\n"
            + "||convertkit.com^$third-party,important\n"
            + "||mandrillapp.com^$third-party,important\n"
            + "||pardot.com^$third-party,important\n"
            + "||mailgun.net^$third-party,important\n"
            + "||sendgrid.net^$third-party,important\n"
            + "||f.vimeocdn.com^$third-party,important\n"
            + "||jwplayer.com^$third-party,important\n"
            + "||2975c.v.fwmrm.net^$third-party,important\n"
            + "||a.lenovo.com^$third-party,important\n"
            + "||a.teads.tv^$third-party,important\n"
            + "||aan.amazon.com^$third-party,important\n"
            + "||aax.amazon-adsystem.com^$third-party,important\n"
            + "||acdn.adnxs.com^$third-party,important\n"
            + "||ad.crwdcntrl.net^$third-party,important\n"
            + "||ad.gt^$third-party,important\n"
            + "||ad.lgappstv.com^$third-party,important\n"
            + "||ad.linksynergy.com^$third-party,important\n"
            + "||adclick.g.doubleclick.net^$third-party,important\n"
            + "||adlog.vivo.com^$third-party,important\n"
            + "||adroll.com^$third-party,important\n"
            + "||ads-api.vivo.com^$third-party,important\n"
            + "||ads.huawei.com^$third-party,important\n"
            + "||ads.microsoft.com^$third-party,important\n"
            + "||ads.pubmatic.com^$third-party,important\n"
            + "||ads.stickyadstv.com^$third-party,important\n"
            + "||ads.tremorhub.com^$third-party,important\n"
            + "||ads.x.com^$third-party,important\n"
            + "||adservetx.media.net^$third-party,important\n"
            + "||advertising-api-eu.amazon.com^$third-party,important\n"
            + "||advertising.yahoo.com^$third-party,important\n"
            + "||advertising.yandex.ru^$third-party,important\n"
            + "||analytics.adobe.io^$third-party,important\n"
            + "||analytics.pinterest.com^$third-party,important\n"
            + "||analytics.twitter.com^$third-party,important\n"
            + "||analytics.x.com^$third-party,important\n"
            + "||apex.go.sonobi.com^$third-party,important\n"
            + "||api-js.mixpanel.com^$third-party,important\n"
            + "||api.amplitude.com^$third-party,important\n"
            + "||api.fyber.com^$third-party,important\n"
            + "||api.mixpanel.com^$third-party,important\n"
            + "||api.optimizely.com^$third-party,important\n"
            + "||api.partnerstack.com^$third-party,important\n"
            + "||api.rlcdn.com^$third-party,important\n"
            + "||api.segment.io^$third-party,important\n"
            + "||api.taboola.com^$third-party,important\n"
            + "||api.viglink.com^$third-party,important\n"
            + "||api.vungle.com^$third-party,important\n"
            + "||api2.amplitude.com^$third-party,important\n"
            + "||api2.branch.io^$third-party,important\n"
            + "||app.adjust.com^$third-party,important\n"
            + "||app.appsflyer.com^$third-party,important\n"
            + "||app.usercentrics.eu^$third-party,important\n"
            + "||applovin.com^$third-party,important\n"
            + "||as.casalemedia.com^$third-party,important\n"
            + "||bat.bing.com^$third-party,important\n"
            + "||bcp.crwdcntrl.net^$third-party,important\n"
            + "||bea4.v.fwmrm.net^$third-party,important\n"
            + "||bidder.criteo.com^$third-party,important\n"
            + "||bidswitch.net^$third-party,important\n"
            + "||bingads.microsoft.com^$third-party,important\n"
            + "||browser-intake-datadoghq.com^$third-party,important\n"
            + "||browser.events.data.msn.com^$third-party,important\n"
            + "||c.amazon-adsystem.com^$third-party,important\n"
            + "||c.bing.com^$third-party,important\n"
            + "||c.clarity.ms^$third-party,important\n"
            + "||c.gumgum.com^$third-party,important\n"
            + "||capi.connatix.com^$third-party,important\n"
            + "||cd.connatix.com^$third-party,important\n"
            + "||cdn.cookielaw.org^$third-party,important\n"
            + "||cdn.doubleverify.com^$third-party,important\n"
            + "||cdn.heapanalytics.com^$third-party,important\n"
            + "||cdn.indexexchange.com^$third-party,important\n"
            + "||cdn.kargo.com^$third-party,important\n"
            + "||cdn.mgid.com^$third-party,important\n"
            + "||cdn.optimizely.com^$third-party,important\n"
            + "||cdn.permutive.com^$third-party,important\n"
            + "||cdn.privacy-mgmt.com^$third-party,important\n"
            + "||cdn.rudderlabs.com^$third-party,important\n"
            + "||cdn.segment.com^$third-party,important\n"
            + "||cdn.taboola.com^$third-party,important\n"
            + "||cdn.teads.tv^$third-party,important\n"
            + "||cdn.viglink.com^$third-party,important\n"
            + "||clarity.ms^$third-party,important\n"
            + "||cm.g.doubleclick.net^$third-party,important\n"
            + "||cmp.osano.com^$third-party,important\n"
            + "||cmp.usercentrics.eu^$third-party,important\n"
            + "||config.samsungads.com^$third-party,important\n"
            + "||consent.cookiebot.com^$third-party,important\n"
            + "||consent.trustarc.com^$third-party,important\n"
            + "||consentcdn.cookiebot.com^$third-party,important\n"
            + "||contextual.media.net^$third-party,important\n"
            + "||contextweb.com^$third-party,important\n"
            + "||control.kochava.com^$third-party,important\n"
            + "||cookiebot.com^$third-party,important\n"
            + "||d.adroll.com^$third-party,important\n"
            + "||d.applovin.com^$third-party,important\n"
            + "||d.reddit.com^$third-party,important\n"
            + "||dc.ads.linkedin.com^$third-party,important\n"
            + "||decide.mixpanel.com^$third-party,important\n"
            + "||dis.criteo.com^$third-party,important\n"
            + "||doubleverify.com^$third-party,important\n"
            + "||eb2.3lift.com^$third-party,important\n"
            + "||edge.fullstory.com^$third-party,important\n"
            + "||events.hotjar.io^$third-party,important\n"
            + "||events.launchdarkly.com^$third-party,important\n"
            + "||events.segment.io^$third-party,important\n"
            + "||fastlane.rubiconproject.com^$third-party,important\n"
            + "||firebase-settings.crashlytics.com^$third-party,important\n"
            + "||fls-na.amazon.com^$third-party,important\n"
            + "||fundingchoicesmessages.google.com^$third-party,important\n"
            + "||fw.adsafeprotected.com^$third-party,important\n"
            + "||g.jwpsrv.com^$third-party,important\n"
            + "||geolocation.onetrust.com^$third-party,important\n"
            + "||go.redirectingat.com^$third-party,important\n"
            + "||go.skimresources.com^$third-party,important\n"
            + "||googleads.g.doubleclick.net^$third-party,important\n"
            + "||googleads4.g.doubleclick.net^$third-party,important\n"
            + "||googletagservices.com^$third-party,important\n"
            + "||gum.criteo.com^$third-party,important\n"
            + "||hbopenbid.pubmatic.com^$third-party,important\n"
            + "||htlb.casalemedia.com^$third-party,important\n"
            + "||htlbid.com^$third-party,important\n"
            + "||ib.adnxs.com^$third-party,important\n"
            + "||idsync.rlcdn.com^$third-party,important\n"
            + "||image6.pubmatic.com^$third-party,important\n"
            + "||images.taboola.com^$third-party,important\n"
            + "||in.hotjar.com^$third-party,important\n"
            + "||indexexchange.com^$third-party,important\n"
            + "||info.lgsmartad.com^$third-party,important\n"
            + "||init.supersonicads.com^$third-party,important\n"
            + "||inmobi.com^$third-party,important\n"
            + "||insightexpressai.com^$third-party,important\n"
            + "||insights.adsrvr.org^$third-party,important\n"
            + "||ir-na.amazon-adsystem.com^$third-party,important\n"
            + "||js.driftt.com^$third-party,important\n"
            + "||liftoff.io^$third-party,important\n"
            + "||live.chartboost.com^$third-party,important\n"
            + "||log.outbrain.com^$third-party,important\n"
            + "||logx.optimizely.com^$third-party,important\n"
            + "||match.adsrvr.org^$third-party,important\n"
            + "||metrics.adobe.com^$third-party,important\n"
            + "||metrics.apple.com^$third-party,important\n"
            + "||metrics.brightcove.com^$third-party,important\n"
            + "||mon.tiktokv.com^$third-party,important\n"
            + "||monerominer.rocks^$third-party,important\n"
            + "||ms.applovin.com^$third-party,important\n"
            + "||mssl.fwmrm.net^$third-party,important\n"
            + "||munchkin.marketo.net^$third-party,important\n"
            + "||nr.taboola.com^$third-party,important\n"
            + "||o0.ingest.sentry.io^$third-party,important\n"
            + "||oas.openx.net^$third-party,important\n"
            + "||odb.outbrain.com^$third-party,important\n"
            + "||omtrdc.net^$third-party,important\n"
            + "||optimized-by.rubiconproject.com^$third-party,important\n"
            + "||outcome-ssp.supersonicads.com^$third-party,important\n"
            + "||pagead.l.doubleclick.net^$third-party,important\n"
            + "||pangleglobal.com^$third-party,important\n"
            + "||pixel.adsafeprotected.com^$third-party,important\n"
            + "||pixel.mathtag.com^$third-party,important\n"
            + "||pixel.quantserve.com^$third-party,important\n"
            + "||pixel.quora.com^$third-party,important\n"
            + "||pixel.rubiconproject.com^$third-party,important\n"
            + "||prebid.adnxs.com^$third-party,important\n"
            + "||privacyportal.onetrust.com^$third-party,important\n"
            + "||prod.uidapi.com^$third-party,important\n"
            + "||propellerclick.com^$third-party,important\n"
            + "||pubads.g.doubleclick.net^$third-party,important\n"
            + "||quantcast.com^$third-party,important\n"
            + "||quantserve.com^$third-party,important\n"
            + "||r.lr-ingest.com^$third-party,important\n"
            + "||rcm-na.amazon-adsystem.com^$third-party,important\n"
            + "||redirect.viglink.com^$third-party,important\n"
            + "||redirector.skimresources.com^$third-party,important\n"
            + "||region1.google-analytics.com^$third-party,important\n"
            + "||rs.fullstory.com^$third-party,important\n"
            + "||rt.applovin.com^$third-party,important\n"
            + "||rtb.openx.net^$third-party,important\n"
            + "||rum.browser-intake-datadoghq.com^$third-party,important\n"
            + "||s.adroll.com^$third-party,important\n"
            + "||s.clarity.ms^$third-party,important\n"
            + "||s.innovid.com^$third-party,important\n"
            + "||sb.scorecardresearch.com^$third-party,important\n"
            + "||sdk-api-v1.singular.net^$third-party,important\n"
            + "||sdk.iad-01.braze.com^$third-party,important\n"
            + "||sdk.privacy-center.org^$third-party,important\n"
            + "||search.spotxchange.com^$third-party,important\n"
            + "||secure.adnxs.com^$third-party,important\n"
            + "||securepubads.g.doubleclick.net^$third-party,important\n"
            + "||servicer.mgid.com^$third-party,important\n"
            + "||sharethrough.com^$third-party,important\n"
            + "||simage2.pubmatic.com^$third-party,important\n"
            + "||sin3-ib.adnxs.com^$third-party,important\n"
            + "||smartclip.com^$third-party,important\n"
            + "||smartclip.net^$third-party,important\n"
            + "||smartyads.com^$third-party,important\n"
            + "||spotxchange.com^$third-party,important\n"
            + "||sslwidget.criteo.com^$third-party,important\n"
            + "||stackadapt.com^$third-party,important\n"
            + "||static.adsafeprotected.com^$third-party,important\n"
            + "||static.criteo.net^$third-party,important\n"
            + "||stickyadstv.com^$third-party,important\n"
            + "||sync-tm.everesttech.net^$third-party,important\n"
            + "||sync.crwdcntrl.net^$third-party,important\n"
            + "||sync.kargo.com^$third-party,important\n"
            + "||t.skimresources.com^$third-party,important\n"
            + "||tags.bluekai.com^$third-party,important\n"
            + "||tags.crwdcntrl.net^$third-party,important\n"
            + "||tlx.3lift.com^$third-party,important\n"
            + "||top-fwz1.mail.ru^$third-party,important\n"
            + "||tpc.googlesyndication.com^$third-party,important\n"
            + "||tps.doubleverify.com^$third-party,important\n"
            + "||tr.facebook.com^$third-party,important\n"
            + "||track.customer.io^$third-party,important\n"
            + "||track.hubspot.com^$third-party,important\n"
            + "||track.linksynergy.com^$third-party,important\n"
            + "||tracker.snowplowanalytics.com^$third-party,important\n"
            + "||tracking.miui.com^$third-party,important\n"
            + "||trafficjunky.net^$third-party,important\n"
            + "||trc.taboola.com^$third-party,important\n"
            + "||tvpixel.com^$third-party,important\n"
            + "||u.openx.net^$third-party,important\n"
            + "||unityads.unity3d.com^$third-party,important\n"
            + "||us-ads.openx.net^$third-party,important\n"
            + "||us.info.lgsmartad.com^$third-party,important\n"
            + "||vars.hotjar.com^$third-party,important\n"
            + "||vid.connatix.com^$third-party,important\n"
            + "||vungle.com^$third-party,important\n"
            + "||watson.telemetry.microsoft.com^$third-party,important\n"
            + "||widgets.outbrain.com^$third-party,important\n"
            + "||ws-na.amazon-adsystem.com^$third-party,important\n"
            + "||www.awin1.com^$third-party,important\n"
            + "||www.coinimp.com^$third-party,important\n"
            + "||www.google-analytics.com^$third-party,important\n"
            + "||www.googletagmanager.com^$third-party,important\n"
            + "||www.tkqlhce.com^$third-party,important\n"
            + "||wzrkt.com^$third-party,important\n"
            + "||yumenetworks.com^$third-party,important\n";

    /** v1.4.37-beta72 (uBlock round 2) — THE uBLOCK GENERIC AD-SHAPE
     *  COVER: real generic cosmetic selectors + ad-script path rules the
     *  full tier runs so the ad-shaped boxes and the first-party ad
     *  scripts are blocked on any site (not just one test host).
     *  Only the ublock tier parses it. */
    private static final String UBLOCK_GENERIC_COVER =
            "##.textads\n"
            + "##.adsbox\n"
            + "/pagead.js$script\n"
            + "/widget/ads.js$script\n";

    /** v1.4.37-beta72 (uBlock round 2) — THE uBLOCK SCRIPTLET COVER: the
     *  anti-adblock and download-wait fixes for the UpFiles file-host
     *  family + the file hosts whose countdown waits held the download
     *  button. Parsed only under ublock through the normal scriptlet
     *  parser (same bounds, same runtime, no special-case code). */
    private static final String UBLOCK_SCRIPTLET_COVER =
            "upfilesgo.com,upfiles.com,upfiles.app,falpus.com,fooak.com##+js(unhold-download)\n"
            + "mega4down.com,mega4upload.net,mega4upload.com,up-4ever.net,up-4ever.com,up-4ever.org##+js(unhold-download)\n"
            + "upfilesgo.com,upfiles.com,upfiles.app,falpus.com,fooak.com##+js(set-constant, window.vhit.detectAdblock, noopFunc)\n"
            + "upfilesgo.com,upfiles.com,upfiles.app,falpus.com,fooak.com##+js(prevent-fetch, mode:no-cors)\n"
            + "upfilesgo.com##+js(prevent-element-src-loading, script, /cleverwebserver\\.com|vaudona\\.com|adsboosters\\.xyz/)\n"
            // v1.4.37-beta79 — THE POPUP DOOR REOPENS (the beta78 field:
            // "the captcha still does not show and clicking 'click here to
            // continue' does nothing"). UpFiles opens its verification
            // step in a window; killing window.open removed the captcha
            // and left the button inert. A real popup is now allowed (the
            // browser already classifies ad popups on its own).
            // (the prevent-window-open rule is gone on purpose — do NOT
            // add it back for this family)
            // v1.4.37-beta75 (THE WALL-TRUTH ROUND) — THE ABORT RULE DIED.
            // The field: "it bypasses the captcha and the timer but then says
            // the captcha was wrong and is stuck there". The old rule
            // abort-current-inline-script(document.addEventListener,
            // history.pushState) THREW inside the page's own inline script
            // at the first addEventListener call, so every registration
            // AFTER that line never ran — the captcha widget and the form's
            // submit handler were part of the same inline block. The page
            // then posted an empty/garbled challenge answer and the server
            // answered "captcha wrong" forever. THE LAW: a site fix may
            // never abort the page's own wiring. The ad-detection half is
            // already covered by set-constant (the vhit trap) and the
            // scoped fetch fake; the countdown half by fast-forward below.
            // The wall now unlocks by the page's own state machine, with a
            // working captcha — the annoyance goes, the site keeps working.
            + "upfilesgo.com,upfiles.com,upfiles.app,falpus.com,fooak.com##+js(fast-forward)\n"
            // v1.4.37-beta74 — UpFiles' whole family runs the same vhit
            // detector; keep generic ad-box hiding off their baits and
            // give the ladder countdown a zero (the file-gate reads
            // data-countdown from the ladder root).
            + "upfiles.com,upfiles.app,falpus.com,fooak.com##+js(unhold-download)\n"
            // v1.4.37-beta73 — ZincDrive/zdrive: the /file gateway runs a
            // 40 s countdown and a fetch probe to adsbygoogle.js (a blocked
            // fetch shows the "Adblock detected!" alert). Fake the probe
            // success and release the countdown/button.
            + "zdrive.to,zincdrive.com##+js(unhold-download)\n"
            // v1.4.37-beta75 — THE TIME-WARP LEG: the countdown is the
            // page's OWN setTimeout/setInterval chain; running that chain
            // 60x faster reaches the site's own unlocked state in one frame
            // without stripping its attributes or killing its timers. The
            // honest bypass: the page believes the wait completed.
            + "zdrive.to,zincdrive.com##+js(fast-forward)\n"
            + "zdrive.to,zincdrive.com##+js(prevent-fetch, pagead2.googlesyndication.com)\n"
            // v1.4.37-beta74 — zdrive's adb-check.obf.js first measures an
            // offscreen `.adsbox` bait (generic hiding made it 0x0 -> the
            // "blocked" flag) then probes pub.clickadu.com no-cors. Keep
            // generic hiding off (bait keeps its size) and fake the probe
            // success so the gateway arrives clean and the /file page's
            // downloadConfig.adb is 0.
            + "zdrive.to,zincdrive.com##+js(prevent-fetch, clickadu.com)\n"
            + "@@||zdrive.to^$generichide\n"
            + "@@||zincdrive.com^$generichide\n"
            // v1.4.37-beta74 — Rapidgator's /file slow-download button runs a
            // client-side 45 s `secs` countdown before AjaxGetDownloadLink.
            // Pin window.secs to 0 (the inline `var secs=45` assignment is
            // ignored) so the site's own tick calls its own link endpoint at
            // once; unhold-download zeroes the visible timer text too.
            + "rapidgator.net,rg.to##+js(set-constant, secs, 0)\n"
            + "rapidgator.net,rg.to##+js(unhold-download)\n"
            + "rapidgator.net,rg.to##+js(fast-forward)\n"
            // v1.4.37-beta74 — Katfile's anti-adblock check (`adblock`) and its
            // held wait button; set the flag false and release any holds.
            + "katfile.com,katfile.cloud,katfile.online,katfile.ws##+js(set-constant, adblock, false)\n"
            + "katfile.com,katfile.cloud,katfile.online,katfile.ws##+js(unhold-download)\n"
            + "katfile.com,katfile.cloud,katfile.online,katfile.ws##+js(fast-forward)\n"
            // The UpFiles detector plants ad-shaped baits and checks whether
            // generic cosmetic rules hid them; keep generic hiding off there
            // (AdGuard Base carries the same generichide exception).
            + "@@||upfilesgo.com^$generichide\n"
            + "@@||upfiles.com^$generichide\n"
            + "@@||upfiles.app^$generichide\n"
            + "@@||falpus.com^$generichide\n"
            + "@@||fooak.com^$generichide\n"
            // v1.4.37-beta80 — THE LADDER'S OWN HOSTS (the field: "does not
            // let me do the captcha and does nothing when I click the click
            // here to continue", with tunnel refusals for sads.adsboosters.xyz
            // and orbsdiacle.com in the same log). The UpFiles download
            // ladder is driven by those two third-party scripts: they report
            // the ad step, the page then advances to its captcha and its
            // download button. Refusing them made the click inert and the
            // captcha never appear. AdGuard ships the same site-scoped
            // exceptions for upfilesgo.com (BaseFilter antiadblock.txt) —
            // the exception is scoped to this ONE site and touched nothing
            // else. No type option: the tunnel asks with Type.OTHER, so a
            // $script rule would not reach it.
            + "@@||orbsdiacle.com^$domain=upfilesgo.com\n"
            + "@@||adsboosters.xyz^$domain=upfilesgo.com\n";
;

    /** the eight preset-derived built-in keys (the snapshot + the
     *  effective reads' key set — catalog + custom lists ride beside,
     *  never preset-derived). */
    public static final String[] BUILTIN_KEYS = {
            "easylist", "easyprivacy", "peterlowe", "agmobile",
            "agurltrack", "agcookie", "hzpro", "antiafk" };

    /** the load-time preset snapshot (the runtime gates — the budget,
     *  the sj/proc gates — read this volatile; re-read at the top of
     *  every load, BEFORE the unchanged-skip, so a tier switch always
     *  updates the runtime gates even when the parse set is identical).
     *  v1.4.37-beta89 (P0) — the pre-first-parse default reads "strong"
     *  (the balanced retirement: the pill drops the stop, the prefs
     *  read migrates a stored "balanced" -> "strong", so the honest
     *  pre-parse gate state is strong's — the 96KB sheet + procedural
     *  ON — never the retired tier's 32KB/proc-OFF pair). */
    private static volatile String sPreset = "strong";

    /** v1.4.37-beta63 — the preset read for a context (never throws;
     *  Prefs.filterPreset owns the migration + the write). */
    public static String preset(Context c) {
        try { return Prefs.get(c).filterPreset(); }
        catch (Throwable t) { return "balanced"; }
    }

    /** the last load's preset (the summary's preset tag; "balanced"
     *  before the first load of the process). */
    public static String currentPreset() {
        return sPreset;
    }

    /** the weight table's running total (bytes) — the session summary's
     *  fMB reads it; set at every load's weight-line emission. */
    private static volatile long sWeightBytes = 0;

    /** v1.4.37-beta62 — THE LIGHT-WAVE SIZE SPLIT: a built-in whose list
     *  text exceeds this rides WAVE 2 (the idle-gated full parse) — the
     *  light wave carries the small lists (peterlowe's bundled hosts
     *  block, antiafk, agurltrack, the small AdGuard legs) and the
     *  engine goes ready ~seconds into the process; the giants (easylist
     *  2.1 MB / easyprivacy 1.5 MB / hzpro 5.3 MB) never block the
     *  first navigation. */
    private static final long LIGHT_WAVE_MAX = 400_000L;

    /** record one list's parse weight (never throws; one write per key). */
    private static void recordWeight(String src, long rules, long bytes, long ms) {
        try {
            if (src != null) LIST_WEIGHTS.put(src, new long[]{rules, bytes, ms});
        } catch (Throwable ignored) {}
    }

    /** the owner-facing weight text for a list key ("" when the table
     *  does not know it — a list disabled since boot parses nothing). */
    public static String listWeightText(String key) {
        try {
            for (String[] ws : WEIGHT_SOURCES) {
                if (ws[0].equals(key)) {
                    long[] v = LIST_WEIGHTS.get(ws[2]);
                    if (v == null) return "";
                    String rules = v[0] >= 1000 ? (v[0] / 1000) + "K" : String.valueOf(v[0]);
                    String bytes = v[1] >= 1_048_576
                            ? ((v[1] * 10 / 1_048_576) / 10) + "MB"
                            : (v[1] / 1024) + "KB";
                    return "rules=" + rules + " " + bytes;
                }
            }
            return "";
        } catch (Throwable t) {
            return "";
        }
    }

    /** v1.4.37-beta63 — THE PRESET'S LIVE WEIGHT (the picker's decision
     *  data): the weight table's rules + bytes summed over the preset's
     *  derived set (+ the Custom + site-fix sources, which ride every
     *  tier) — "rules=8.1K 0.8MB"-shaped text, empty until the process's
     *  first load records a parse (the row then names its live cost
     *  exactly where the switch lives). */
    public static String presetWeightText(String preset) {
        try {
            long totR = 0, totB = 0, known = 0;
            for (String[] ws : WEIGHT_SOURCES) {
                long[] v = LIST_WEIGHTS.get(ws[2]);
                if (v == null) continue;
                known++;
                boolean on = "custom".equals(preset)
                        ? true    // the caller's own rows carry their own state
                        : presetListOn(preset, ws[0]);
                if (on) { totR += v[0]; totB += v[1]; }
            }
            if (known == 0) return "";
            long[] cu = LIST_WEIGHTS.get("Custom");
            if (cu != null) { totR += cu[0]; totB += cu[1]; }
            long[] sx = LIST_WEIGHTS.get("Bolt site fixes");
            if (sx != null) { totR += sx[0]; totB += sx[1]; }
            // v1.4.37-beta64 — THE BESIDE SOURCES (the fast-truth round's
            // honest picker): the catalog + custom downloaded lists print
            // in the non-fast tiers' live weight exactly as they parse
            // there; under fast they are OUT of the parse set (the
            // fast-truth gate) and out of the tier's weight — the picker's
            // number names what the tier ACTUALLY parses.
            if (!"low".equals(preset)) {
                try {
                    for (java.util.Map.Entry<String, long[]> e
                            : LIST_WEIGHTS.entrySet()) {
                        String k = e.getKey();
                        long[] v = e.getValue();
                        if (k == null || v == null) continue;
                        boolean knownB = false;
                        for (String[] ws : WEIGHT_SOURCES)
                            if (ws[2].equals(k)) { knownB = true; break; }
                        if (knownB || "Custom".equals(k)
                                || "Bolt site fixes".equals(k)) continue;
                        totR += v[0];
                        totB += v[1];
                    }
                } catch (Throwable ignored) {}
            }
            String rules = totR >= 1000 ? (totR / 1000) + "K" : String.valueOf(totR);
            return "rules=" + rules + " " + mb1(totB) + "MB";
        } catch (Throwable t) {
            return "";
        }
    }

    /** the pss text for the ready line ("" when the platform refuses). */
    private static String pssMb() {
        try {
            android.os.Debug.MemoryInfo mi = new android.os.Debug.MemoryInfo();
            android.os.Debug.getMemoryInfo(mi);
            long kb = mi.getTotalPss();
            if (kb <= 0) return "";
            long dm = kb * 10L / 1024L;   // MB, one decimal
            return " pss=" + (dm / 10L) + "." + (dm % 10L) + "MB";
        } catch (Throwable t) {
            return "";
        }
    }
    /** the weight line's MB with one decimal ("" for 0). */
    private static String mb1(long bytes) {
        if (bytes <= 0) return "0";
        long dm = bytes * 10L / 1_048_576L;
        return (dm / 10L) + "." + (dm % 10L);
    }

    /** v1.4.37-beta62 — THE WEIGHT LINE (one line per load, privacy-safe
     *  counts): per-list rules/KB + the totals + the profile word — the
     *  owner's keep-or-cut decision data (the hzpro giant named with its
     *  own numbers). Also records the running total for the summary. */
    private String weightLine() {
        try {
            StringBuilder w = new StringBuilder("filters weight");
            long totR = 0, totB = 0;
            for (String[] ws : WEIGHT_SOURCES) {
                long[] v = LIST_WEIGHTS.get(ws[2]);
                if (v == null) continue;
                w.append(' ').append(ws[1]).append('=').append(v[0])
                        .append('/').append(v[1] / 1024).append("KB");
                totR += v[0];
                totB += v[1];
            }
            long[] cu = LIST_WEIGHTS.get("Custom");
            if (cu != null) {
                w.append(" cs=").append(cu[0]).append('/').append(cu[1] / 1024).append("KB");
                totR += cu[0];
                totB += cu[1];
            }
            long[] sx = LIST_WEIGHTS.get("Bolt site fixes");
            if (sx != null) {
                w.append(" sx=").append(sx[0]).append('/').append(sx[1] / 1024).append("KB");
                totR += sx[0];
                totB += sx[1];
            }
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
            return w.toString();
        } catch (Throwable t) {
            return "filters weight?";
        }
    }

    /** v1.4.37-beta62 — the resident filter weight for the session
     *  summary's fMB (the whole-table byte total, 0 before the first
     *  load of the process). */
    public static long weightBytes() {
        return sWeightBytes;
    }

    // v1.4.37-beta62 — THE IDLE GATE (wave 2's scheduler). FROZEN-LAW
    // NOTE: this gate schedules the FILTER PARSE THREAD only — it never
    // touches a tab, a WebView, or the sleep decision table (TabManager's
    // recent-4/idle-10m/level-15 laws are byte-untouched; the waive belt
    // is a renderer PRIORITY policy, this is a parse-thread alarm clock).
    // v1.4.37-beta67 (T4) — THE FIRST-PAINT TRIGGER: wave 2 fires when the
    // first real navigation's content COMMITS (onFirstPaint, called from
    // BrowserActivity.onPageCommitVisible — the first moment a page is on
    // the screen) OR at the 45 s hard cap (the no-page backstop: a session
    // that never paints still completes the full build; the cap NEVER
    // delays a browsing session — firstPaint always beats it). The beta62
    // 10 s idle leg is RETIRED (dated: the brief killed it — the heavy
    // parse now rides the first navigation's read time, not a 10 s idle
    // timer, so the first ad-heavy page is blocked by the FULL set as it
    // loads its subresources, and the light core covers the gap meanwhile).
    // The parse thread runs at THREAD_PRIORITY_BACKGROUND so the renderer
    // keeps the CPU through the first paint's settle.
    private static final android.os.Handler heavyH = new android.os.Handler(
            android.os.Looper.getMainLooper());
    private static volatile boolean heavyWarmPending = false;
    private static volatile Context heavyWarmCtx = null;
    private static volatile long lastUserActivityMs = 0L;
    private static volatile long heavyWarmScheduledAt = 0L;
    /** v1.4.37-beta67 (T4) — the first-paint latch (set once per process
     *  at the first document commit's fire; the fire condition reads it). */
    private static volatile boolean firstPaintSeen = false;
    /** v1.4.37-beta86 (P0-4) — THE FIRST-DOC KICK latch (one shot): the
     *  first main-frame request of a cold process (protection tiers)
     *  fires the pending heavy wave NOW instead of waiting for the
     *  first-paint latch — without the kick, a full-ready wait at the
     *  first request would dead-wait its whole bound (the wave by law
     *  starts only AT the paint). Fast never kicks (its easylist keeps
     *  the beta67 first-paint trigger — fast keeps beating Via). */
    private static volatile boolean firstDocKick = false;
    private static final long WAVE2_IDLE_MS = 10_000L;
    private static final long WAVE2_CAP_MS = 45_000L;

    /** v1.4.37-beta67 (T4) — THE FIRST-PAINT FIRE (the heavy wave's own
     *  door): BrowserActivity.onPageCommitVisible calls this at EVERY
     *  document commit; the CAS inside heavyWarmTick makes it a no-op
     *  unless wave 2 is pending (and exactly-once when it is). The parse
     *  itself starts on its own background-priority thread — the UI
     *  thread only flips the latch and starts the thread. */
    public static void onFirstPaint(Context c) {
        try {
            // the latch ALWAYS sets (the per-process truth — the first real
            // paint happened, whatever the wave-2 schedule state): a paint
            // that lands BEFORE the light load's tail schedules wave 2
            // would otherwise never fire it (onFirstPaint no-ops, the
            // schedule arms at the 45 s cap alone — THE RACE the loop's
            // second review caught); scheduleHeavyWarm reads the latch at
            // its own arm and fires immediately when the paint already came.
            firstPaintSeen = true;
            if (!heavyWarmPending) return;
            heavyWarmTick.run();   // the same fire body the cap tick runs
        } catch (Throwable ignored) {}
    }

    /** the user-activity stamp (one volatile write per touch; Browser-
     *  Activity.dispatchTouchEvent) — the idle gate reads it. */
    public static void noteUserActivity() {
        try {
            lastUserActivityMs = android.os.SystemClock.uptimeMillis();
        } catch (Throwable ignored) {}
    }

    private static final Runnable heavyWarmTick = new Runnable() {
        @Override public void run() {
            try {
                if (!heavyWarmPending) return;
                // v1.4.37-beta67 (T4) — the fire condition: FIRST-PAINT (the
                // primary trigger — onFirstPaint latched it) or the hard CAP
                // (the no-page backstop; a browsing session always paints
                // first, so the cap only serves sessions that never
                // navigate — the engine is complete before the user needs
                // it). The 10 s idle leg is retired with the beta62 gate.
                boolean capped = android.os.SystemClock.uptimeMillis()
                        - heavyWarmScheduledAt >= WAVE2_CAP_MS;
                if (!firstPaintSeen && !capped && !firstDocKick) {
                    heavyH.postDelayed(heavyWarmTick, 5_000L);
                    return;
                }
                synchronized (FilterEngine.class) {
                    if (!heavyWarmPending) return;
                    heavyWarmPending = false;
                }
                final Context c = heavyWarmCtx;
                heavyWarmCtx = null;
                if (c == null) return;
                try {
                    Diag.log(c, "filters heavy warm fire trigger="
                            + (firstPaintSeen ? "firstPaint"
                            : (firstDocKick ? "firstDoc" : "cap")));
                } catch (Throwable ignored) {}
                final Runnable fullWarm = () -> {
                    try {
                        android.os.Process.setThreadPriority(
                                android.os.Process.THREAD_PRIORITY_BACKGROUND);
                    } catch (Throwable ignored) {}
                    try { get().load(c); } catch (Throwable ignored) {}
                };
                new Thread(fullWarm, "filters-heavy").start();
            } catch (Throwable ignored) {}
        }
    };

    /** schedule wave 2 (the firstPaint-gated full parse) — called at the
     *  tail of every LIGHT load; idempotent (a pending schedule is never
     *  doubled, a full load clears the pending bit). */
    private static void scheduleHeavyWarm(Context c) {
        try {
            final Context app = c.getApplicationContext();
            synchronized (FilterEngine.class) {
                if (heavyWarmPending) return;
                heavyWarmPending = true;
                heavyWarmCtx = app;
                heavyWarmScheduledAt = android.os.SystemClock.uptimeMillis();
                lastUserActivityMs = heavyWarmScheduledAt;   // idle counts FROM the schedule
            }
            // v1.4.37-beta67 (T4) — the arm rides at the CAP (the no-page
            // backstop); the FIRST-PAINT door (onFirstPaint) fires the wave
            // the moment the first real document commits — whichever comes
            // first, and a browsing session always paints first.
            heavyH.removeCallbacks(heavyWarmTick);
            heavyH.postDelayed(heavyWarmTick, WAVE2_CAP_MS);
            // v1.4.37-beta67 (T4) — the paint-before-schedule race's second
            // half: if the first paint ALREADY came (the latch set while the
            // light parse was still running), the wave fires NOW — the
            // trigger is satisfied; the cap arm above stays the no-page
            // backstop either way.
            if (firstPaintSeen) {
                heavyWarmTick.run();
                return;
            }
            try {
                Diag.log(app, "filters heavy warm scheduled trigger=firstPaint"
                        + " cap=" + WAVE2_CAP_MS + "ms");
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
    }

    // v1.4.31 — THE LIST GENERATION: bumped at the end of every load() —
    // the cosmetic CSS cache keys on it, so a reloaded list invalidates
    // every cached payload without touching the cache itself.
    private volatile long generation = 0;

    /** v1.4.31 — the list generation counter (bumped per load()). */
    public long generation() {
        return generation;
    }

    // v1.4.37-beta37 (P8) — THE RELOAD COALESCE GATE (the field log's
    // corpse: `filters ready gen=1..4 ms=10375..28537` — FOUR full
    // 664K-rule re-parses in ONE session, 10-28 s each on a Helio G70,
    // while the user browsed: the first-run fetch re-warmed after EVERY
    // landing, every list toggle re-warmed the WHOLE engine instantly, and
    // "Update all" re-warmed again — the parses are the CPU/mem contention
    // the scroll-lockup reports rode, not lock-blocking). THE LAW: every
    // non-start reload request routes through requestReload — a DEBOUNCED
    // gate that waits for QUIET (8 s after the LAST request — downloads
    // settling, a run of toggles finishing) and then parses ONCE. The
    // process-start warm keeps its immediate parse (the first navigation
    // must never block on a debounce); the first-run fetch keeps ONE
    // immediate parse on its FIRST landing (the beta22 progressive law's
    // own floor — a fresh install still blocks the classic hosts seconds
    // into the download) and coalesces the rest. THE UNCHANGED-SKIP: the
    // parse itself first fingerprints the list state (enabled keys + file
    // lengths); a fingerprint equal to the last PARSED one skips the whole
    // rebuild (a reload that changed nothing — the toggle-on-toggle-off
    // pair, a double warm) logs `filters coalesce skip=unchanged` and the
    // running build keeps serving.
    private static final Object RELOAD_LOCK = new Object();
    private static final android.os.Handler reloadH = new android.os.Handler(
            android.os.Looper.getMainLooper());
    private static volatile boolean reloadPending = false;
    /** v1.4.37-beta117 (P1.2, zai-1): the first-run debounce anchor (see requestReload). */
    private static volatile long reloadFirstAt = 0L;

    private static boolean isFirstRunReason(String r) {
        return r != null && r.startsWith("first-run");
    }

    /** below this rule count the engine is still the thin asset floor (a fresh
     *  install) — only then does a first-run landing parse immediately. */
    private static final int FIRST_RUN_IMMEDIATE_FLOOR = 20_000;
    private static volatile String reloadReason = "";
    private static volatile int reloadRequests = 0;
    private static volatile Context reloadCtx = null;
    /** the quiet window: 8 s after the LAST request (the settle window —
     *  a list download run and a toggle run each finish inside it). */
    private static final long RELOAD_QUIET_MS = 8000L;
    /** v1.4.37-beta86 (P0-1) — THE PRESET WINDOW: a shield-level commit
     *  applies through a SHORT coalesce (600 ms after the LAST commit) —
     *  the owner's beta85 field read: a tier switch waited the full 8 s
     *  settle window BEFORE the re-parse even started, so the new level
     *  felt like it needed an app restart. Rapid back-and-forth commits
     *  still coalesce (each commit re-posts the window; ONE parse serves
     *  the FINAL committed level — load() re-reads the preset at its
     *  top). Every other reason (downloads settling, list toggles, "Update
     *  all") keeps the 8 s law byte-identical. */
    private static final long RELOAD_PRESET_QUIET_MS = 600L;
    private static final Runnable reloadRun = new Runnable() {
        @Override public void run() {
            final Context c = reloadCtx;
            final String why = reloadReason;
            final int n = reloadRequests;
            synchronized (RELOAD_LOCK) {
                reloadPending = false;
                reloadReason = "";
                reloadRequests = 0;
                reloadFirstAt = 0L;
            }
            if (c == null) return;
            try {
                Diag.log(c, "filters reload debounced reason=" + why
                        + " coalesced=" + n);
            } catch (Throwable ignored) {}
            try {
                new Thread(() -> get().load(c), "filters").start();
            } catch (Throwable ignored) {}
        }
    };

    /** v1.4.37-beta37 (P8) — request one engine reload AFTER the quiet
     *  window (repeat requests inside the window COALESCE — the count
     *  rides the diag). The start-warm path (warmAsync) never routes here. */
    public static void requestReload(Context c, String reason) {
        try {
            final Context app = c.getApplicationContext();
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
            long sinceFirst = -1L;
            synchronized (RELOAD_LOCK) {
                // v1.4.37-beta117 (P1.2, zai-1) — THE ANCHORED WINDOW for the
                // first-run family: beta116's field log slid the 8 s debounce
                // seven times as twelve legs landed over ~4 minutes (every
                // landing re-posted it). The window now anchors to the FIRST
                // request of a pending run: once RELOAD_QUIET_MS has elapsed
                // since that anchor the run fires at once. Every other reason
                // keeps the settle law byte-identical (the v1457/v1483 pins).
                final boolean first = isFirstRunReason(reason);
                final long now = android.os.SystemClock.elapsedRealtime();
                if (!reloadPending || first != isFirstRunReason(reloadReason)) {
                    reloadFirstAt = first ? now : 0L;      // a fresh run (or a family change) re-anchors
                } else if (first && reloadFirstAt > 0L) {
                    sinceFirst = now - reloadFirstAt;
                }
                reloadCtx = app;
                reloadReason = reason;
                reloadRequests++;
                reloadPending = true;
            }
            reloadH.removeCallbacks(reloadRun);
            // v1.4.37-beta86 (P0-1) — THE REASON-AWARE WINDOW: a preset
            // commit coalesces on the SHORT window (600 ms — the new level
            // parses promptly; the diag names which window served). Every
            // other reason keeps the 8 s settle law byte-identical (the
            // pinned v1457/v1483 shapes).
            if ("preset".equals(reason)) {
                reloadH.postDelayed(reloadRun, RELOAD_PRESET_QUIET_MS);
            } else if (sinceFirst >= RELOAD_QUIET_MS) {
                reloadH.post(reloadRun);          // the anchored run is due — no more sliding
            } else if (sinceFirst >= 0L) {
                reloadH.postDelayed(reloadRun, RELOAD_QUIET_MS - sinceFirst);
            } else {
                reloadH.postDelayed(reloadRun, RELOAD_QUIET_MS);
            }
            try {
                Diag.log(app, "filters coalesce reason=" + reason
                        + " pending=" + (reloadPending ? 1 : 0)
                        + " window=" + ("preset".equals(reason) ? "short" : "long"));
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta40 (P8) — THE TESTER'S FILTERS-STATE LINE (the brief's
     *  capture ask: fail rows + filters state + cosmetic docstart bytes
     *  together on the tester family load — the NEXT field log carries
     *  the exact state the score ran under, one line): the enabled-list
     *  set, the engine's rule count, the ready bit. Pure diagnostics. */
    public static String stateLine(Context c) {
        try {
            Prefs p = Prefs.get(c);
            StringBuilder sb = new StringBuilder("ready=" + (get().ready ? 1 : 0));
            try { sb.append(" rules=").append(instance != null ? instance.ruleCount : 0); }
            catch (Throwable ignored) {}
            String[] ks = {"easylist", "easyprivacy", "peterlowe",
                    "agmobile", "agurltrack", "agcookie", "hzpro", "antiafk"};
            for (String k : ks) {
                sb.append(' ').append(k).append('=').append(p.filterListOn(k) ? 1 : 0);
            }
            // v1.4.37-beta63 — the preset tag (every state line names the
            // tier it ran under; the profile word is retired).
            sb.append(" preset=").append(p.filterPreset());
            return sb.toString();
        } catch (Throwable t) {
            return "state=?";
        }
    }

    /** v1.4.37-beta87 — THE PRESET GENERATION (the owner's live-apply law,
     *  directive 3: "bump the preset gen on commit so `coalesce
     *  skip=unchanged` never skips"). The preset has ridden the
     *  fingerprint since beta63, but a tier commit whose committed level
     *  equals the RUNNING build's level (the rapid A->B->A collapse; the
     *  Off->same-level return) still fingerprints unchanged — the
     *  unchanged-skip then returned BEFORE the load's tail, so the warm
     *  sweep NEVER fired: the beta86 post-parse reload flag stayed armed
     *  (a STALE surprise reload at the next unrelated load) and the
     *  tier-to-tier apply leg never ran. THE LAW: every tier COMMIT bumps
     *  this process-local counter (both commit channels call it — the
     *  shield pill + the FilterLists picker); the fingerprint carries it
     *  (below), so a commit NEVER reads unchanged — the parse ALWAYS
     *  runs, the publish always lands, the warm sweep always fires, and
     *  the reload leg always applies the committed level to the live tab
     *  WITHOUT an app restart. The coalesce still collapses rapid
     *  back-and-forth to ONE parse of the FINAL level (the 600 ms window
     *  law — unchanged). Process-local on purpose: a fresh process
     *  always parses its first load (lastParsedFp starts empty). */
    private static volatile long presetGen = 0L;

    /** v1.4.37-beta87 — bump the preset generation (the commit channels
     *  only; never requestReload — other reasons ride the fp's own
     *  state). Idempotent-safe, never throws. */
    public static void bumpPresetGen() {
        try { presetGen++; } catch (Throwable ignored) {}
    }

    // ===============================================================
    // v1.4.37-beta88 (Round 1.1) — THE PRE-COMPILED TIER SETS (the
    // owner's orders 2/3/5, verbatim: "compile each tier's
    // bucket+AhoCorasick ONCE (background at startup/idle), cache
    // compiled sets (release parse frags). On shield commit: ATOMIC
    // swap of the active compiled set + bump gen + CLEAR the tab
    // cosmetic/pageCss cache + re-inject cosmetic for live tabs
    // IMMEDIATELY. NO reparse on switch, NO delayed `preset apply
    // reload-once`, NO auto-refresh wait." / "switching among cached
    // tiers does zero parsing" / "bound compiled-set cache (active +
    // spare); release frags; no 527MB; no trim-storm").
    //
    // THE CACHE: one compiled tier build = the finished Build
    // containers + the built AhoCorasick (immutable after publish —
    // publish() only re-points the live fields at them). Keyed by the
    // tier's COMPOSED LIST STATE — the enabled set + every enabled
    // file's length + the custom-rules text length — NEVER the preset
    // NAME alone, so a list update changes the key (a stale entry can
    // never serve) and a guard/covers difference rides the key's tier
    // tag (fast/balanced build no guard; strong/ultra build the guard;
    // ultra builds the covers). BOUND: active + ONE spare (the
    // LinkedHashMap drops the eldest non-active entry) — the pill's
    // rapid A<->B hopping stays O(1) for every pair the user is
    // actually switching between; a switch to an evicted tier is ONE
    // ~1-2.5 s background parse (the coalesced miss path), never a
    // queued 6-8 s ladder, and the publish re-fills the spare.
    // ===============================================================

    /** one compiled tier build (the finished containers + the automaton;
     *  immutable once it rides the cache). */
    private static final class TierBuild {
        final Build b;
        final AhoCorasick ac;
        final String key;
        TierBuild(Build b, AhoCorasick ac, String key) {
            this.b = b; this.ac = ac; this.key = key;
        }
    }

    /** the compiled-set cache (access-order LRU; the eviction law lives
     *  in recordTierBuild — the ACTIVE entry is never dropped). */
    private static final java.util.Map<String, TierBuild> TIER_BUILDS =
            new java.util.LinkedHashMap<>(8, 0.75f, true);
    /** the RUNNING build's cache key (never evicted; set at every
     *  record + every swap). */
    private static volatile String activeTierKey = null;

    /** v1.4.37-beta88 — the tier's COMPOSED state key (the pill tiers
     *  only; null for anything else, for a disabled adblock, and for a
     *  state whose enabled files are MISSING — the fetch owns the gap:
     *  a build compiled without its lists is a poisoned entry and a
     *  swap must never serve one). The key deliberately omits the
     *  process gen (the cache must hit ACROSS commits) and the preset
     *  NAME (fast/balanced/strong/ultra each carry their own tag: the
     *  guard rides the strong/ultra builds, the covers the ultra one —
     *  the four builds are honestly distinct). */
    private static String tierStateKey(Context c, String preset) {
        try {
            if (!"low".equals(preset) && !"balanced".equals(preset)
                    && !"strong".equals(preset) && !"ultra".equals(preset))
                return null;
            Prefs p = Prefs.get(c);
            StringBuilder sb = new StringBuilder(128);
            sb.append("v88|").append(preset);
            for (String k : BUILTIN_KEYS) {
                boolean on = presetListOn(preset, k);
                sb.append('|').append(k).append(on ? 1 : 0);
                if (!on) continue;
                java.io.File f = builtinUpdateFile(p, k);
                if (!f.exists()) return null;   // the missing-file guard
                sb.append(':').append(f.length());
            }
            // the user's own global rules parse into every tier's build —
            // their length rides the key (a rule edit re-compiles)
            sb.append("|cr").append(p.s("customRules", "").length());
            // the user's custom DOWNLOADED lists ride every tier except
            // fast (the beta63 law) — their enabled set + file lengths
            // ride the key exactly as the parse walk reads them
            org.json.JSONArray cl = p.customLists();
            sb.append("|cl").append(cl.length());
            for (int i = 0; i < cl.length(); i++) {
                org.json.JSONObject o = cl.optJSONObject(i);
                if (o == null) continue;
                sb.append(o.optBoolean("enabled", true) ? 1 : 0);
                java.io.File f = new java.io.File(p.filtersDir(),
                        o.optString("file"));
                sb.append(f.exists() ? f.length() : -1).append(';');
            }
            return sb.toString();
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.37-beta88 — record a finished build into the cache + apply
     *  THE BOUND (active + one spare): after the put, drop the eldest
     *  entry that is not the ACTIVE key. Never throws. */
    private static void recordTierBuild(String key, TierBuild tb) {
        try {
            if (key == null || tb == null) return;
            synchronized (FilterEngine.class) {
                TIER_BUILDS.put(key, tb);
                activeTierKey = key;
                while (TIER_BUILDS.size() > 2) {
                    String drop = null;
                    for (java.util.Map.Entry<String, TierBuild> e
                            : TIER_BUILDS.entrySet()) {
                        if (!e.getKey().equals(activeTierKey)) { drop = e.getKey(); break; }
                    }
                    if (drop == null) break;
                    TIER_BUILDS.remove(drop);
                }
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta88 — THE INSTANT TIER SWAP: a commit whose target
     *  tier's compiled build rides the cache goes LIVE in O(1) —
     *  publish() re-points the live containers, the automaton swaps as
     *  ONE volatile reference, the generation bump kills every
     *  cssCache/cosmeticPartCache key (the sweep clears them), the
     *  pending heavy wave retires (the swap IS the committed tier's
     *  full build), the fingerprint records the swapped state (a later
     *  no-change reload reads `skip=unchanged` instead of re-parsing
     *  a byte-identical build), and the warm-listener sweep re-arms +
     *  late-legs every live tab's cosmetic IMMEDIATELY — the visible
     *  re-inject, no reload, no parse, no auto-refresh wait. Returns
     *  false on any miss (the caller routes the commit through the
     *  debounced parse; that publish records the build — the NEXT
     *  commit to this tier swaps).
     *  THE THREADING LAW (the 20x rapid-switch ANR guard): the swap
     *  runs ON THE UI THREAD — the commit door must never block on a
     *  parse — so it NEVER takes the load() monitor (a background
     *  parse holds it for its whole body; waiting would freeze the
     *  pill). SAFETY: (a) a load in flight (parseInFlight) makes the
     *  swap decline — the commit routes through the miss path and the
     *  coalesced load serves the new state; (b) the beta87 SUPERSEDE
     *  SKIP covers the load-that-started-before-the-commit class (its
     *  post-parse fp re-check sees the moved preset/pgen and abandons
     *  — no stale build can publish OVER the swap); (c) the publish
     *  shape is load()'s own (final-free field re-points + the
     *  volatile ready/generation writes are the release — the lock-free
     *  match path never changes). */
    public static boolean tryPresetSwap(Context c) {
        try {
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
            final Context app = c.getApplicationContext();
            final String preset = preset(app);
            final String key = tierStateKey(app, preset);
            if (key == null) {
                // v1.4.37-beta119 (zai-B, the P2 diagnostics) — THE NAMED
                // MISS: the key is null whenever a list the tier derives
                // has no update file (tierStateKey's missing-file guard) —
                // and the bundled Peter Lowe list NEVER has one until
                // "Update built-ins" lands (the engine reads its asset:
                // "pl=asset" in every field log). So on such a device this
                // door has been a silent miss since beta88 (the instant
                // swap + the idle precompile never fire; every tier switch
                // pays the debounced parse). Recorded as an OPEN ITEM with
                // the fix shape — deliberately NOT enabled inside a
                // compatibility hotfix (zero field miles on this path).
                // The line names the corpse instead of hiding it.
                try { Diag.log(app, "preset swap miss tier=" + presetWord(preset)
                        + " why=state-key-null (a derived list has no update file — "
                        + "the asset-backed peterlowe until Update built-ins lands)"); }
                catch (Throwable ignored) {}
                return false;
            }
            TierBuild tb;
            synchronized (FilterEngine.class) {
                tb = TIER_BUILDS.get(key);
            }
            if (tb == null || tb.b == null || tb.ac == null) return false;
            FilterEngine eng = get();
            long genBefore;
            final String prevPreset = publishedPreset;   // beta119 P2.1: the switch line's "old="
            final long swapT0 = System.currentTimeMillis();
            eng.sPreset = preset;
            eng.publish(tb.b);
            eng.ac = tb.ac;
            eng.ready = eng.ruleCount > 0;
            eng.generation++;
            genBefore = eng.generation;
            // the swap is the committed tier's full build — a pending
            // heavy wave would only re-parse the same state
            try {
                synchronized (FilterEngine.class) {
                    if (heavyWarmPending) {
                        heavyWarmPending = false;
                        heavyWarmCtx = null;
                    }
                }
            } catch (Throwable ignored) {}
            // the swapped state IS the running parse state — record it
            // (an unrelated later reload with no list change dedupes;
            // a load that DID start earlier reads a stale fp and the
            // supersede skip abandons it)
            try { lastParsedFp = listsFingerprint(app); }
            catch (Throwable ignored) {}
            synchronized (FilterEngine.class) { activeTierKey = key; }
            synchronized (READY_MON) { READY_MON.notifyAll(); }
            try {
                Diag.log(app, "preset swap instant tier=" + preset
                        + " gen=" + genBefore + " rules=" + eng.ruleCount
                        + pssMb() + " (cached)");
            } catch (Throwable ignored) {}
            // v1.4.37-beta119 (P2.1) — the switch line from the INSTANT door
            // (a cached tier applies with no parse; a load-side line alone
            // would never fire on a second visit to a tier)
            notePresetSwitch(app, prevPreset, preset, eng.ruleCount,
                    System.currentTimeMillis() - swapT0, "swap");
            // fire the warm listeners (the sweep clears the cosmetic
            // caches + re-arms + late-legs the live tabs — the INSTANT
            // re-inject; the listeners hop to the UI looper themselves)
            try {
                java.util.List<Runnable> ls;
                synchronized (warmListeners) { ls = new java.util.ArrayList<>(warmListeners); }
                for (Runnable r : ls) {
                    try { r.run(); } catch (Throwable ignored) {}
                }
            } catch (Throwable ignored) {}
            // v1.4.37-beta89 (P3) — THE SWAP CLEANUP (the owner's field
            // read: the leftover debounced `preset` reload from an earlier
            // MISS commit fired AFTER a cached swap had already served the
            // tier — the `filters coalesce reason=preset pending=1` +
            // `filters reload debounced reason=preset coalesced=N` lines
            // ending in `filters coalesce skip=unchanged` — noise plus a
            // spun-up no-op parse thread on every cached swap that
            // followed a miss inside the 600 ms window). THE LAW: when
            // the swap succeeds the commit schedules NOTHING — a pending
            // PRESET-reason reload is cancelled HERE (the swap IS the
            // apply: the fp is recorded, the sweep ran, the state is
            // live). Every OTHER reason keeps its own parse — its list
            // state is not the swap's state (a toggles/first-run/auto-
            // update reload re-parses its own honest state, never
            // skip=unchanged noise).
            try {
                synchronized (RELOAD_LOCK) {
                    if (reloadPending && "preset".equals(reloadReason)) {
                        reloadH.removeCallbacks(reloadRun);
                        reloadPending = false;
                        reloadReason = "";
                        reloadRequests = 0;
                        try {
                            Diag.log(app,
                                    "filters coalesce cancelled by swap");
                        } catch (Throwable ignored) {}
                    }
                }
            } catch (Throwable ignored) {}
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    // ===============================================================
    // v1.4.37-beta90 (P5) — THE DEFERRED SWAP + THE TRUE CACHE-MISS GATE
    // (the owner's order: "requestReload only on a true cache-miss (no
    // stray coalesce on cached swaps)"). A cached pill tier declined by an
    // in-flight parse re-tries the swap on a bounded main-handler chain;
    // the requestReload("preset") gate skips while that chain owns the
    // apply; the Off commit cancels both (Off applies nothing).
    // ===============================================================

    /** beta90 P5 — TRUE when the CURRENT pill tier's compiled build rides
     *  the cache (the same read tryPresetSwap swaps by; a null key —
     *  custom/Off/missing files — answers false: a commit there is a true
     *  miss). Never throws; any surprise answers false (the honest
     *  requestReload then serves). */
    public static boolean pillTierCached(Context c) {
        try {
            final Context app = c.getApplicationContext();
            final String key = tierStateKey(app, preset(app));
            if (key == null) return false;
            synchronized (FilterEngine.class) {
                return TIER_BUILDS.containsKey(key);
            }
        } catch (Throwable t) {
            return false;
        }
    }

    private static final android.os.Handler swapRetryH = new android.os.Handler(
            android.os.Looper.getMainLooper());
    private static int swapRetryTicks = 0;
    private static volatile Context swapRetryCtx = null;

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

    /** beta90 P5 — arm the one-shot deferred swap (replaces any pending
     *  chain; the diag names the arm so the field read tells the story:
     *  armed -> instant, with NO coalesce/reload line between). */
    private static void armSwapRetry(Context app) {
        try {
            swapRetryCtx = app.getApplicationContext();
            swapRetryH.removeCallbacks(swapRetry);
            swapRetryTicks = 0;
            swapRetryH.postDelayed(swapRetry, 300L);
            try {
                Diag.log(app, "preset swap retry armed");
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
    }

    /** beta90 P5 — the give-up fallback: the deferred swap outlived its
     *  bound (a stuck writer); post the honest coalesced parse DIRECTLY
     *  (bypasses the cached-skip — the cache demonstrably cannot serve).
     *  Never throws. */
    private static void postPresetReload(Context app) {
        try {
            synchronized (RELOAD_LOCK) {
                reloadCtx = app;
                reloadReason = "preset";
                reloadRequests++;
                reloadPending = true;
            }
            reloadH.removeCallbacks(reloadRun);
            reloadH.postDelayed(reloadRun, RELOAD_PRESET_QUIET_MS);
            try {
                Diag.log(app, "filters coalesce reason=preset pending=1 window=short");
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
    }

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

    /** v1.4.37-beta88 — the singleton-load flag (the precompile's soft
     *  guard: never burn a spare compile while the engine itself is
     *  parsing — the two would contend for the same background CPU). */
    private static volatile boolean parseInFlight = false;

    /** v1.4.37-beta88 — the precompile's own latch (one spare build in
     *  flight at a time). */
    private static volatile boolean precompileInFlight = false;

    /** v1.4.37-beta88 — THE IDLE PRE-COMPILE SCHEDULER: after every
     *  full publish, ONE delayed pass (8 s out — past the first-doc
     *  kick's burst) compiles THE SPARE: the tier ONE STOP ABOVE the
     *  running one on the pill (the stronger direction the owner's own
     *  field history shows; ultra compiles the stop below). ONE build
     *  per pass, at background priority, off the live state, skipped
     *  while any singleton load runs — never a queued parse ladder
     *  (the owner's "no queued 6-8s parses").
     *  v1.4.37-beta89 (P0) — THE 4-STOP LADDER (the balanced retirement
     *  moves the pill to Off/Fast/Strong/Ultra): fast pre-compiles
     *  STRONG, strong pre-compiles ULTRA, ultra compiles the stop
     *  below (STRONG); a resurfaced legacy value falls to the else —
     *  strong. The balanced hop is retired with the stop. */
    private static final android.os.Handler precompileH = new android.os.Handler(
            android.os.Looper.getMainLooper());
    private static final Runnable precompileTick = new Runnable() {
        @Override public void run() {
            try {
                if (precompileInFlight || parseInFlight) return;
                final Context app = precompileCtx;
                if (app == null) return;
                final String preset = preset(app);
                // beta89 P0 — the 4-stop spare ladder (the balanced hop
                // retired with the stop; the else leg carries a resurfaced
                // legacy value to strong)
                final String up = "low".equals(preset) ? "strong"
                        : "strong".equals(preset) ? "ultra" : "strong";
                final String key = tierStateKey(app, up);
                if (key == null) return;
                synchronized (FilterEngine.class) {
                    if (TIER_BUILDS.containsKey(key)) return;
                }
                precompileInFlight = true;
                new Thread(() -> {
                    try {
                        android.os.Process.setThreadPriority(
                                android.os.Process.THREAD_PRIORITY_BACKGROUND);
                        long t0 = android.os.SystemClock.uptimeMillis();
                        TierBuild tb = compilePillBuild(app, up, key);
                        if (tb != null) {
                            recordTierBuild(key, tb);
                            try {
                                Diag.log(app, "preset precompile tier=" + up
                                        + " rules=" + (tb.b.block.count + tb.b.allow.count)
                                        + " ms=" + (android.os.SystemClock.uptimeMillis() - t0)
                                        + " (idle spare)");
                            } catch (Throwable ignored) {}
                        }
                    } catch (Throwable ignored) {
                    } finally {
                        precompileInFlight = false;
                    }
                }, "bolt-filters-prewarm").start();
            } catch (Throwable ignored) {}
        }
    };
    private static volatile Context precompileCtx = null;

    /** schedule the idle pass (every full publish; idempotent — the
     *  postDelayed replaces any pending pass, so ONE spare ever). */
    private static void scheduleTierPrecompile(Context c) {
        try {
            precompileCtx = c.getApplicationContext();
            precompileH.removeCallbacks(precompileTick);
            precompileH.postDelayed(precompileTick, 8000L);
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta88 — compile ONE pill tier's build OFF THE LIVE
     *  STATE: a scratch parent FilterEngine (the same instance-method
     *  parse shapes the parallel ladder itself uses for its fragments)
     *  whose containers never publish — the result rides the cache
     *  only. The scratch's job walk mirrors loadInner's own gate
     *  order verbatim (the parse-order law; the rung pins the two
     *  walks' agreement); the pill tiers are never custom, so the
     *  presetListOn derivation IS the effective set. */
    private static TierBuild compilePillBuild(Context c, String targetPreset, String key) {
        try {
            // NOTE: sPreset is STATIC — a scratch engine NEVER writes it
            // (the live runtime preset is the singleton's own business;
            // the scratch's braces read the targetPreset parameter, and
            // the parse methods themselves are sPreset-free).
            FilterEngine sc = new FilterEngine();
            sc.compilePillInner(c, targetPreset);
            Build b = sc.bb;
            if (b == null) return null;
            AhoCorasick ac2 = sc.acBuild != null ? sc.acBuild : new AhoCorasick();
            try {
                for (Object[] pr : sc.acKeywords) ac2.add((String) pr[0], pr[1]);
            } catch (Throwable ignored) {}
            sc.acKeywords.clear();
            ac2.build();
            sc.bb = null;
            sc.acBuild = null;   // release the scratch's own refs (the containers ride the TierBuild)
            return new TierBuild(b, ac2, key);
        } catch (Throwable t) {
            return null;
        }
    }

    /** v1.4.37-beta88 — the scratch's own full walk (loadInner's mirror
     *  for a NON-RUNNING tier: the effective set reads presetListOn
     *  with the TARGET tier — the live loadInner keeps its own
     *  Prefs-derived gates byte-identical). Job order + sources are
     *  loadInner's verbatim; the ladder merge + the fragment release
     *  ride the same instance shapes. */
    private void compilePillInner(Context c, String targetPreset) {
        bb = new Build();
        acBuild = new AhoCorasick();
        Prefs p = Prefs.get(c);
        try {
            collectBadfilters(p.s("customRules", ""));
            collectBadfilters(BOLT_SITE_FIXES);
        } catch (Throwable ignored) {}
        parse(p.s("customRules", ""), "Custom");
        parse(BOLT_SITE_FIXES, "Bolt site fixes");
        // the guard rides strong+ultra (the beta88 brace, loadInner's own)
        if ("strong".equals(targetPreset) || "ultra".equals(targetPreset)) {
            parse(BOLT_PLAYER_GUARD, "player guard");
        }
        // the covers ride ultra (loadInner's own brace minus ublock —
        // ublock builds never ride the cache)
        if ("ultra".equals(targetPreset)) {
            parse(UBLOCK_HOST_COVER, "uBlock host cover");
            parse(UBLOCK_GENERIC_COVER, "uBlock generic cover");
            parse(UBLOCK_SCRIPTLET_COVER, "uBlock scriptlet cover");
        }
        java.util.List<Object[]> jobs = new ArrayList<>();
        if (presetListOn(targetPreset, "antiafk"))
            addBuiltinJob(jobs, false, "antiafk", builtinList(c, p, "antiafk"), "Anti-adblock killer");
        if (presetListOn(targetPreset, "easylist"))
            addBuiltinJob(jobs, false, "easylist", builtinList(c, p, "easylist"), "EasyList");
        if (presetListOn(targetPreset, "easyprivacy"))
            addBuiltinJob(jobs, false, "easyprivacy", builtinList(c, p, "easyprivacy"), "EasyPrivacy");
        if (presetListOn(targetPreset, "peterlowe"))
            addBuiltinJob(jobs, false, "peterlowe", builtinList(c, p, "peterlowe"), "Peter Lowe");
        if (presetListOn(targetPreset, "agmobile"))
            addBuiltinJob(jobs, false, "agmobile", builtinList(c, p, "agmobile"), "AdGuard Mobile ads");
        if (presetListOn(targetPreset, "agurltrack"))
            addBuiltinJob(jobs, false, "agurltrack", builtinList(c, p, "agurltrack"), "AdGuard URL tracking");
        if (presetListOn(targetPreset, "hzpro"))
            addBuiltinJob(jobs, false, "hzpro", builtinList(c, p, "hzpro"), "HaGeZi Multi PRO");
        if (presetListOn(targetPreset, "agcookie"))
            addBuiltinJob(jobs, false, "agcookie", builtinList(c, p, "agcookie"), "AdGuard Cookie notices");
        // the user's custom downloaded lists ride the pill builds exactly
        // as the live walk parses them (the beta63 law, minus fast)
        if (!"low".equals(targetPreset)) {
            try {
                org.json.JSONArray custom = p.customLists();
                for (int i = 0; i < custom.length(); i++) {
                    org.json.JSONObject o = custom.optJSONObject(i);
                    if (o == null || !o.optBoolean("enabled", true)) continue;
                    java.io.File f = new File(p.filtersDir(), o.optString("file"));
                    if (f.exists()) jobs.add(new Object[]{Fx.readText(f), o.optString("name")});
                }
            } catch (Throwable ignored) {}
        }
        for (Object[] job : jobs) {
            try { collectBadfilters((String) job[0]); } catch (Throwable ignored) {}
        }
        int lanes = Math.max(1, Math.min(3,
                Runtime.getRuntime().availableProcessors() / 2));
        try {
            android.app.ActivityManager am = (android.app.ActivityManager)
                    c.getSystemService(Context.ACTIVITY_SERVICE);
            if (am != null && am.getMemoryClass() < 128) lanes = Math.min(lanes, 2);
        } catch (Throwable ignored) {}
        if (jobs.size() >= 3 && lanes > 1) {
            final FilterEngine[] frags = new FilterEngine[jobs.size()];
            final java.util.concurrent.atomic.AtomicInteger cursor =
                    new java.util.concurrent.atomic.AtomicInteger(0);
            final java.util.List<Object[]> theJobs = jobs;
            Thread[] pool = new Thread[lanes];
            for (int t = 0; t < lanes; t++) {
                pool[t] = new Thread(() -> {
                    try {
                        android.os.Process.setThreadPriority(
                                android.os.Process.THREAD_PRIORITY_BACKGROUND);
                    } catch (Throwable ignored) {}
                    while (true) {
                        int jx = cursor.getAndIncrement();
                        if (jx >= theJobs.size()) return;
                        try {
                            FilterEngine lw = new FilterEngine();
                            lw.bb = new Build();
                            lw.bb.badfilters.addAll(bb.badfilters);
                            lw.acBuild = new AhoCorasick();
                            lw.parse((String) theJobs.get(jx)[0],
                                    (String) theJobs.get(jx)[1]);
                            frags[jx] = lw;
                        } catch (Throwable ignored) {}
                    }
                }, "bolt-filters-prewarm-" + t);
                pool[t].setDaemon(true);
                pool[t].start();
            }
            for (Thread w : pool) {
                try { w.join(); } catch (Throwable ignored) {}
            }
            for (int jx = 0; jx < frags.length; jx++) {
                FilterEngine lw = frags[jx];
                if (lw != null) mergeFragment(lw);
                frags[jx] = null;   // the beta87 fragment-release law (the merge peak bound)
            }
        } else {
            for (Object[] job : jobs) {
                parse((String) job[0], (String) job[1]);
            }
        }
        pruneBadfilters(bb);
    }

    /** v1.4.37-beta37 (P8) — the list-state fingerprint the unchanged-skip
     *  reads (the enabled set + every list file's length: a state change
     *  the engine would serve differently). */
    private static String listsFingerprint(Context c) {
        try {
            Prefs p = Prefs.get(c);
            StringBuilder sb = new StringBuilder(128);
            // v1.4.37-beta63 — THE PRESET RIDES THE FINGERPRINT: a tier
            // switch changes the derived parse set without touching a
            // single list_ pref — without the preset in the fp, the
            // unchanged-skip would serve the OLD tier's build forever.
            sb.append("preset=").append(p.filterPreset()).append(';');
            // v1.4.37-beta87 — THE PRESET GENERATION RIDES TOO (the
            // live-apply law): a COMMIT to the running level must never
            // read unchanged (the skip stranded the beta86 reload flag;
            // the sweep + the reload leg must fire on every commit).
            sb.append("pgen=").append(presetGen).append(';');
            String[] ks = {"easylist", "easyprivacy", "peterlowe",
                    "agmobile", "agurltrack", "agcookie", "hzpro",
                    "antiafk"};
            for (String k : ks) {
                sb.append(p.filterListOn(k) ? 1 : 0);
                java.io.File f = builtinUpdateFile(p, k);
                sb.append(f.exists() ? f.length() : -1).append(';');
            }
            for (String[] cat : DOWNLOAD_CATALOG) {
                sb.append(p.listEnabled(cat[0], false) ? 1 : 0);
                java.io.File f = builtinUpdateFile(p, cat[0]);
                sb.append(f.exists() ? f.length() : -1).append(';');
            }
            sb.append(p.customLists().length());
            for (int i = 0; i < p.customLists().length(); i++) {
                org.json.JSONObject o = p.customLists().optJSONObject(i);
                if (o == null) continue;
                sb.append(o.optBoolean("enabled", true) ? 1 : 0);
                java.io.File f = new java.io.File(p.filtersDir(), o.optString("file"));
                sb.append(f.exists() ? f.length() : -1).append(';');
            }
            return sb.toString();
        } catch (Throwable t) {
            return "";
        }
    }

    /** the last fingerprint a load() PARSED (the unchanged-skip's memory;
     *  process-local — a fresh process always parses its first load). */
    private static volatile String lastParsedFp = "";

    private FilterEngine() {
        seedAdult();
    }

    public static FilterEngine get() {
        if (instance == null) synchronized (FilterEngine.class) {
            if (instance == null) instance = new FilterEngine();
        }
        return instance;
    }

    /** v1.4.37-beta97 — THE FIRST-DOCUMENT READY WAIT (the field: "the ad
     *  loads before the blocker can load"). The first main-frame request of
     *  a cold process can beat the async list parse; it waits here up to a
     *  bounded time so the page's own subresources face a ready engine
     *  instead of failing open. Never throws; returns the ready bit. */
    private static final Object READY_MON = new Object();

    public boolean awaitReady(long maxMs) {
        if (ready) return true;
        long end = System.nanoTime() + Math.max(0L, maxMs) * 1_000_000L;
        synchronized (READY_MON) {
            while (!ready) {
                long left = (end - System.nanoTime()) / 1_000_000L;
                if (left <= 0L) break;
                try { READY_MON.wait(left); } catch (InterruptedException ie) {
                    Thread.currentThread().interrupt();
                    break;
                }
            }
        }
        return ready;
    }

    /** v1.4.37-beta86 (P0-4) — THE FIRST-DOCUMENT FULL-READY WAIT: ready
     *  alone names WAVE 1 (the light subset); at strong/ultra the score-
     *  bearing lists (easylist/ep/hzpro — everything over LIGHT_WAVE_MAX)
     *  ride wave 2, so a first paint against "ready" alone reads a PARTIAL
     *  build and the tester's first read drops below 60 (the owner's named
     *  cold/cache lag). fullReady() == ready AND no heavy wave pending;
     *  awaitFullReady paces the FIRST main-frame request of a cold process
     *  on the wave-2 publish (bounded — never an unbounded launch stall),
     *  and every publish already notifies READY_MON (the v1.4.37-beta97
     *  wake law), so the wait ends the MOMENT the full build lands. Never
     *  throws; never called on the UI thread (the interceptor + the page
     *  bridge are the only callers). */
    public boolean fullReady() {
        return ready && !heavyWarmPending;
    }

    /** v1.4.37-beta86 (P0-4) — THE FIRST-DOC KICK: fire the pending
     *  heavy wave NOW (the first main-frame request of a cold process
     *  needs the full build BEFORE first paint; the wave's own trigger
     *  latches at the paint, so without this kick the wait has nothing
     *  to wait for). One shot, idempotent, never throws; fast never
     *  kicks (its beta67 first-paint trigger is the speed law).
     *  v1.4.37-beta87 — THE KICK OUTLIVES ITS WAIT: the owner's perf
     *  order retired the 5 s fullwait block, but the KICK stays — wave 2
     *  still fires at the first main-frame request (non-blocking now);
     *  the sooner the full build lands, the sooner the mid-page
     *  subresources consult it. */
    public static void kickHeavyForFirstDoc() {
        try {
            synchronized (FilterEngine.class) {
                if (!heavyWarmPending || firstDocKick) return;
                firstDocKick = true;
            }
            heavyH.removeCallbacks(heavyWarmTick);
            heavyH.post(heavyWarmTick);
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta86 (P0-4) — THE FULL-READY WAIT, RETIRED AT beta87 BY
     *  THE OWNER'S PERF ORDER ("REMOVE the 5s `filters fullwait` blocking
     *  first paint. Readiness async."): both call sites (the first
     *  main-frame request's 5 s block + the pageCss bridge's 400 ms
     *  full-pace) left the tree — the first document paces ONLY on the
     *  CORE (awaitReady — wave 1 carries easylist at every protection
     *  tier now), and the bridge's sheet read paces the core the same
     *  way. The METHOD is retired with them (no caller-less corpse — the
     *  requestSystemAutofill precedent runs the OTHER way: that method
     *  STAYS because its era rungs pin its shape; this one's pins re-
     *  point with dated notes). fullReady() above STAYS — the wave-2
     *  state predicate the one-shot "filters asyncfull ... pending=" line
     *  reads (the honest non-blocking replacement of the fullwait diag). */

    /** Build lists on a background thread. v1.4.37-beta22 (P1) — also
     *  kicks THE FIRST-RUN FETCH (the on-demand built-ins): the six big
     *  lists left the APK (the size round — the APK is back under 3 MB),
     *  so the first warm of a fresh install downloads the missing
     *  default-on lists in the background, then re-warms.
     *  v1.4.37-beta28 (P1) — called from BoltApp.onCreate too (the
     *  process-start warm): the parse thread starts the moment the app
     *  object exists, seconds before the first navigation exists to race
     *  it.
     *  v1.4.37-beta62 — THE TWO-WAVE WARM (the weight round's progressive
     *  law): the FIRST warm of a process runs the LIGHT wave (the small
     *  lists + custom + site fixes parse + publish — the engine is READY
     * in ~1-2 s and the tunnel blocks the classic hosts seconds into the
     *  process; the old single load spent ~10 s on the 666K-rule monolith
     * before ready ever flipped) and schedules the HEAVY wave (the full
     * parse: every list, the containers byte-identical to the monolithic
     * build) on the IDLE GATE (fires when the user has been quiet 10 s,
     * hard cap 45 s, the parse thread at background priority). Repeat
     *  warm calls (BrowserActivity.onCreate fires after BoltApp's) are
     *  STAGED-AWARE: while wave 2 is still pending they are a no-op (the
     *  heavy warm is already coming — the old second-warm full parse on
     *  the critical path was exactly the contention this round kills);
     *  after any full load completes they take the old fp-guarded path
     *  (unchanged-skip dedupes the no-op parse).
     *  v1.4.37-beta67 (T4) — THE FAST LIGHT CORE + FIRST-PAINT WAVE: the
     *  beta63 "fast runs no light stage" law is REPLACED (dated): fast
     *  now runs the LIGHT stage too — the four light legs (agmobile
     *  included, the named ~480 ms / 12,003-rule core) publish at LAUNCH
     *  and ONLY EasyList defers, riding the heavy wave that fires on
     *  FIRST-PAINT (the first real navigation's commit — see
     *  onFirstPaint + heavyWarmTick: the 10 s idle trigger the beta67
     *  brief killed is gone for EVERY tier; the 45 s cap survives as the
     *  no-page backstop only). The launch critical path returns to the
     *  light core's ~480 ms; the ad-blocking is full before the first
     *  ad-heavy page's subresources land, and the light core's host-root
     *  blocks (peterlowe's doubleclick class) cover the first page's gap
     *  meanwhile — the brief's own GUARD, asserted on the fixtures by
     *  efficiency_probe_beta67. The full Fast parse set is UNCHANGED
     *  (the fast-truth + EasyList-in-Fast laws: only the TIMING moved). */
    public static void warmAsync(Context c) {
        final Context app = c.getApplicationContext();
        try { fetchMissingAsync(app); } catch (Throwable ignored) {}
        boolean stage = false;
        synchronized (FilterEngine.class) {
            FilterEngine eng = get();   // the singleton + its fingerprint (reentrant lock)
            if (!lightWarmStarted && !heavyWarmPending
                    && eng.lastParsedFp.isEmpty()) {
                lightWarmStarted = true;
                stage = true;
            } else if (heavyWarmPending) {
                return;   // wave 2 is already scheduled — the full parse is coming
            }
        }
        // v1.4.37-beta72 (uBlock round) — THE FULL-TIER FIRST WAVE: the
        // ublock tier parses its WHOLE set in the first load (no light
        // stage, no firstPaint-gated wave 2 — the field log's test-page
        // race: probes ran while only the light lists were live). Low and
        // Balanced keep the staged warm byte-identical.
        try {
            if (stage && "ultra".equals(Prefs.get(app).filterPreset())) stage = false;
        } catch (Throwable ignored) {}
        if (stage) {
            new Thread(() -> get().loadLight(app), "filters").start();
        } else {
            new Thread(() -> get().load(app), "filters").start();
        }
    }

    /** the once-per-process light-wave latch (see warmAsync). */
    private static volatile boolean lightWarmStarted = false;

    /** v1.4.37-beta28 (P1) — THE AUTO-UPDATE (the list-drift law; the
     *  window itself is the beta32 P8 law below).
     *  One attempt per day at most (the pref-carried cooldown), only the
     *  built-ins whose file is older than the window, guard-checked + atomic
     *  like Update all, UNMETERED networks only (a metered link skips — the
     *  voice-metered law's shape), each landing re-warms the engine
     *  through the side-build (no allow-window — the reload never pipes).
     *  The update itself is a re-download of the same guard-checked
     *  builtinUpdateUrl path "Update all" uses; a failed pass costs
     *  nothing and retries no sooner than the next day.
     *  v1.4.37-beta32 (P8) — THE 24 H WINDOW (the field: "the
     *  adblocker-test.com scores 81 now but can go higher" — the beta31
     *  device-side read-back named the stale-list gap as the score's
     *  missing points). 72h -> 24h: the ad hosts churn daily and the
     *  daily session rides a fresh set; the metered veto and the one
     *  attempt/day cooldown still own the cost side. */
    public static void autoUpdateAsync(Context c) {
        final Context app = c.getApplicationContext();
        final Prefs p;
        try { p = Prefs.get(app); } catch (Throwable t) { return; }
        try {
            if (System.currentTimeMillis() - p.l("listAutoAt", 0L)
                    < 24L * 3600L * 1000L) return;   // one attempt/day
            p.set("listAutoAt", System.currentTimeMillis());
            if (!p.adblockEnabled()) return;
            try {
                android.net.ConnectivityManager cm =
                        (android.net.ConnectivityManager) app.getSystemService(
                                android.content.Context.CONNECTIVITY_SERVICE);
                if (cm != null && cm.isActiveNetworkMetered()) return;
            } catch (Throwable ignored) {}
            final String[] keys = {"easylist", "easyprivacy", "peterlowe",
                    "agmobile", "agurltrack", "agcookie", "hzpro", "antiafk"};
            new Thread(() -> {
                boolean anyLanded = false;
                try {
                    for (String key : keys) {
                        try {
                            if (!p.filterListOn(key)) continue;
                            File f = builtinUpdateFile(p, key);
                            if (!f.exists()) continue;   // the first-run fetch owns absent files
                            long ts = p.l("listTs_" + key, 0L);
                            long age = ts > 0 ? System.currentTimeMillis() - ts
                                    : System.currentTimeMillis() - f.lastModified();
                            if (age < 24L * 3600L * 1000L) continue;   // beta32 P8: the 24h window
                            String txt = downloadListText(builtinUpdateUrl(key));
                            if (txt != null && txt.length() > builtinGuard(key)) {
                                Fx.writeText(f, txt);
                                p.set("listTs_" + key, System.currentTimeMillis());
                                anyLanded = true;
                            }
                        } catch (Throwable ignored) {}
                    }
                } finally {
                    if (anyLanded) {
                        // v1.4.37-beta37 (P8) — the auto-update rides the
                        // COALESCE gate (a settle window, ONE parse; the
                        // per-attempt instant re-warm was a contention
                        // leg of the gen=1..4 corpse).
                        try { requestReload(app, "auto-update"); }
                        catch (Throwable ignored) {}
                    }
                }
            }, "filters-auto-update").start();
        } catch (Throwable ignored) {}
    }

    /**
     * v1.4.37-beta22 (P1) — THE DOWNLOADED DEFAULT-ON BUILT-INS (the size
     * round's flip side of the beta21 DNS-grade bundle): the six lists
     * that rode the APK in beta21 now download on first use into
     * filtersDir/builtin_<key>.txt (the exact path "Update all" has
     * always written, and the exact path builtinList() prefers over the
     * asset) — nothing changes for a user upgrading from beta20/beta21
     * (their files, if any, are already in place; the prefs keys are
     * untouched). The engine loads whatever has arrived — each list that
     * lands re-warms the engine, so blocking improves progressively
     * (easylist first, the HaGeZi giant last). Peter Lowe stays BUNDLED
     * (23,675 B compressed — the offline floor: a fresh install in
     * airplane mode still blocks the classic ad-server hosts out of the
     * box).
     */
    /** v1.4.37-beta23 (P2) — THE ESSENTIAL-DEFAULTS LAW: only the two
     *  easylist.to giants ride the FIRST-RUN fetch (peterlowe ships
     *  bundled — the offline floor; the four DNS-grade legs are
     *  DEFAULT-OFF opt-ins now: a tap in Filter Lists downloads them
     *  on demand through the enable-switch fetch path). The beta21/22
     *  set fetched all six — ~13 MB of disk and an aggressive tier that
     *  broke hypersensitive sites (the z.ai corpse).
     *  v1.4.37-beta24 (P1) — THE STRONG-DEFAULTS LAW RETIRES THE
     *  ESSENTIAL-DEFAULTS SHAPE: every list rides the first-run fetch
     *  again (all six downloads, peterlowe stays bundled), because the
     *  seven-list default-on set IS the strong tier the maintainer
     *  re-prioritized ("primary focus making the adblock as strong as
     *  ublock") and a fresh install must land strong without a settings
     *  trip. The per-site noAds switch stays the escape hatch. */
    public static final String[] DOWNLOADED_DEFAULTS = {
            "easylist", "easyprivacy", "agmobile", "agurltrack", "agcookie",
            "hzpro", "antiafk" };

    /** v1.4.37-beta31 (P5) — THE ANTI-ADBLOCK LEG (the field's ask:
     *  "make the adblock engine more hidden from websites so it cannot
     *  block me for using ad-block"): the EasyList authors' own
     *  antiadblockfilters.txt (the AAK list — ~3,028 rules, ~72 KB of
     *  classic-syntax network rules + 430 ## selectors, verified live
     *  2026-12-13) neutralizes the DETECTION side: the nag overlays
     *  ("please disable your adblocker" walls), the blocker-detection
     *  scripts, the bait checks. Our engine already speaks every
     *  construct it carries (no scriptlets, no redirects — pure network
     *  + cosmetic), so it rides the DEFAULT set like the other legs:
     *  fetched on first run, guard-checked, updated with "Update all"
     *  and the 72 h auto-update. */

    /**
     * v1.4.37-beta32 (P7) — THE ENGINE'S OWN SITE-FIX SET. Bolt's own
     * field-verified site-scoped element hiding, parsed at EVERY load —
     * never shadowed by a list download or update (the dailystar banner
     * corpse: the beta30 rules rode only the bundled peterlowe asset,
     * which the downloaded Peter Lowe file shadows on every updated
     * device). The beta30 dailystar family, verbatim. Dated entries
     * only — a fix rides after the field verifies it.
     */
    private static final String BOLT_SITE_FIXES =
            // beta30 (P8) — the thedailystar.net DFP/sticky/popup family
            "thedailystar.net##[id^=\"block-swallow-dfp\"]\n"
            + "thedailystar.net##.block-dfp\n"
            + "thedailystar.net##.block-dfp-block\n"
            + "thedailystar.net##.block-sticky-footer-ad-block\n"
            + "thedailystar.net###dsspHS\n"
            + "thedailystar.net##[id^=\"js-dfp-tag-\"]\n"
            + "thedailystar.net##.region-header-ads\n"
            + "thedailystar.net##.top-leaderboard\n"
            + "thedailystar.net##iframe[id^=\"google_ads_iframe\"]\n"
            // v1.4.37-beta33 (P4) — THE SEND-ANYWHERE AD-WAIT KILL (the
            // field: "ublock on my laptop automatically hid the ad in
            // send anywhere and skipped the 5 second ad wait completely.
            // In bolt it only hides the ad but I still need to wait the 5
            // seconds and hit skip manually. Make more like ublock").
            // THE MECHANISM (read from the live send-anywhere bundle,
            // 2026-12-14): the TransferAd component rides a 1 s
            // setInterval whose tick arrow carries autoCloseTime
            // (setInterval(()=>{const n=this.state.time+1;...n>=this.
            // props.skipOptions.autoCloseTime&&this.onComplete()},1e3))
            // — the SKIP row only renders once state.time > 0, so killing
            // that ONE interval reproduces uBlock's state EXACTLY: the
            // timer never ticks, the skip row never renders, the ad box
            // stays empty and the transfer proceeds unimpeded (uBlock's
            // gpt.js block did the same through the googletag.cmd queue
            // never draining). The TransferAd container hides too (the
            // cosmetic half).
            // v1.4.37-beta36 (P1) — THE SCRIPTLET RETIRES (the field:
            // "Send anywhere now fails to send or receive files as the
            // ad to allow me to move on does not load at all"): a KILLED
            // countdown can never reach autoCloseTime -> onComplete NEVER
            // fires -> the ad-GATED transfer STALLS when the belt spoofs
            // miss (the beta35 corpse's own shape). THE COMPLETION SPOOF
            // (the gated transferAdDefuserJs — initAd answers
            // onAdVideoComplete instantly, the fiber belt calls the
            // component's own onComplete) is the deterministic unlock;
            // the countdown may live to run its course as the fallback.
            // The .TransferAd hide stays (the empty box stays invisible).
            + "send-anywhere.com##.TransferAd\n"
            // v1.4.37-beta33 (P1) — the same family on the mirror hosts
            // (realtimesender and kin ship the same TransferAd widget)
            + "realtimesender.com##.TransferAd\n"
            // v1.4.37-beta34 (P2) — THE AD-NETWORK HALF of the ad-wait kill
            // (the field: "the ads in sendanywhere still does not auto skip.
            // Learn from ublock"). The live bundle names THREE ad stacks on
            // the transfer page: googletag (doubleclick — EasyList carries
            // it), Criteo (EasyList carries it) and DAWIN — vplayer.dawin.tv,
            // the VIDEO ad player of the transfer page's video ad (the
            // 5-second wait the field actually watches). NO default list
            // carries dawin.tv (verified against the live EasyList this
            // session: 0 hits) — the video ad loaded on every transfer
            // while uBlock's laptop (extra lists / different ad routing)
            // showed none. THE LAW: the engine's own set carries the
            // network block — the video never loads, and with the
            // interval dead (the scriptlet half) the skip row never
            // renders: the uBlock state exactly (no ad, no countdown, no
            // skip tap — the transfer proceeds). buysellads rides beside
            // it (the bundle's fourth stack; EasyList carries it, the
            // belt keeps it alive on a stale list).
            + "||dawin.tv^\n"
            + "||servedby-buysellads.com^\n"
            + "||m.servedby-buysellads.com^\n";

    /** v1.4.37-beta86 (P0-3) — THE ULTRA PLAYER GUARD: the @@ allow set
     *  that keeps the YouTube player's OWN first-party machinery loading
     *  under the tier that carries the UBLOCK_* covers (the owner's beta85
     *  field read: at ultra "the site loads but videos don't until
     *  refresh"). THE MECHANISM: the covers' ||s.youtube.com^$third-party
     *  and ||redirector.googlevideo.com^$third-party blocks hit requests
     *  that ARE third-party by registrable domain on a youtube.com page
     *  while being the player's stream path; the @@ allows below WIN over
     *  the covers' plain blocks (allow-beats-block), scoped domain=
     *  youtube.com|youtube-nocookie.com so they NEVER open the ad doors:
     *  /player/ad_break (EasyList), /api/stats/ads, pagead paths and the
     *  safeframe-scoped googlevideo rules keep blocking — the patterns
     *  below match the player's exact load paths only (the player? form
     *  requires the '?' — the /ad_break sub-path never matches).
     *  v1.4.37-beta88 (Round 1.1) — THE GUARD WIDENS TO STRONG + THE
     *  TITLES FEED (the owner's order verbatim: "YOUTUBE ULTRA: whitelist
     *  the player's necessary scripts/requests so videos+titles load
     *  first try at ultra/strong"): the parse site's brace widens to
     *  strong+ultra (strong's list set is the easylist class — the guard
     *  is the belt there; the covers stay ultra+ublock), and the innertube
     *  NEXT call joins the allow set (the titles/recommendations feed —
     *  the calls the aggressive lists broke at the 6-8s-parse tiers;
     *  videos AND titles land first try). */
    private static final String BOLT_PLAYER_GUARD =
            // the player's script/asset family (base.js, www-player.js,
            // the /s/player/<id>/ modules — the page's own player build)
            "@@||www.youtube.com/s/player/$script,domain=youtube.com|youtube-nocookie.com\n"
            // the innertube player-config calls (the stream URLs come
            // from here; the ad_break sub-path stays blocked — its path
            // continues past 'player' so the 'player?' anchor never matches)
            + "@@||www.youtube.com/youtubei/v1/player?$xmlhttprequest,domain=youtube.com\n"
            + "@@||www.youtube.com/youtubei/v1/get_watch?$xmlhttprequest,domain=youtube.com\n"
            // v1.4.37-beta88 — THE TITLES FEED (the recommendations/title
            // payload rides the next call; the browse/search forms stay
            // scoped to the page's own XHR shape)
            + "@@||www.youtube.com/youtubei/v1/next?$xmlhttprequest,domain=youtube.com\n"
            // the stream hops + segments (redirector resolves the family
            // of rr*.googlevideo.com stream hosts; on the safeframe AD
            // pages the page host is googlesyndication.com so the domain=
            // scope never fires — the ad-serving rules keep winning; the
            // videoplayback? form matches the player's stream path only)
            + "@@||redirector.googlevideo.com/videoplayback?$domain=youtube.com\n"
            + "@@||googlevideo.com/videoplayback?$domain=youtube.com\n";

    /** v1.4.37-beta23 (P2) — the four DNS-grade legs (kept as a key set
     *  for the gates' opt-in seeding; beta24's strong-defaults law has
     *  them default-ON like the rest — the prune that targeted their
     *  files is retired). */
    public static final String[] OPTIN_LEGACY_KEYS = {
            "agmobile", "agurltrack", "agcookie", "hzpro" };

    /** the in-flight latch + the fail cooldown (one retry per minute at
     *  most — a dead network never spins a download loop). */
    private static volatile boolean fetchInFlight = false;
    private static volatile long lastFetchFailAt = 0L;

    /**
     * v1.4.37-beta22 (P1) — THE FIRST-RUN FETCH: for every default-on
     * built-in whose file is missing (and which no longer rides the
     * APK), download it once — sequentially, in coverage-priority order
     * (easylist -> easyprivacy -> the AdGuard legs -> the HaGeZi giant
     * last, so the wire cost lands progressively and the engine re-warms
     * after EVERY landing). Gzip is requested and honored (the ~10.7 MB
     * of raw list text rides ~3.4 MB on the wire). Guard-checked and
     * atomic exactly like "Update all" (a CDN error page never blanks the
     * adblock). Runs at most one fetcher per process; a failed pass waits
     * a minute before retrying. The fetch is idempotent — existing files
     * are never re-downloaded by this path ("Update all" owns refresh).
     * v1.4.37-beta24 (P1) — THE ONE-TIME PRUNE IS RETIRED: the beta23
     *  prune deleted never-toggled opt-in legs in the name of disk size,
     * and the strong-defaults law that replaces it WANTS those legs on
     * disk (the tunnel's host-root refusals are the score layer; a
     * missing leg is a coverage hole). fetchMissingAsync now only ADDS:
     * a beta23-to-beta24 upgrade re-fetches whatever the prune removed,
     * nothing is ever deleted by this path.
     */
    public static void fetchMissingAsync(final Context c) {
        final Context app = c.getApplicationContext();
        final Prefs p;
        try { p = Prefs.get(app); } catch (Throwable t) { return; }
        boolean missing = false;
        try {
            for (String key : DOWNLOADED_DEFAULTS) {
                if (p.filterListOn(key)
                        && !builtinUpdateFile(p, key).exists()) { missing = true; break; }
            }
            // v1.4.37-beta72 (uBlock round) — the ublock tier's catalog legs
            // (uBlock Origin + AdGuard Base + HaGeZi Ultimate) ride the
            // same first-run missing check.
            // v1.4.37-beta86 (P0-2) — ULTRA joins: the tier now derives
            // the same catalog, so its first switch fetches the legs too
            // (without this the parse rode empty files silently — the
            // loop's pass-1 catch).
            // v1.4.37-beta88 (Round 1.1) — ULTRA LEAVES (the shrink: the
            // catalog rows parse under ublock/custom only); ultra's own
            // files ride the DOWNLOADED_DEFAULTS walk above (easyprivacy
            // now rides ULTRA_SET, so its first switch fetches through
            // the generic per-key leg).
            if (!missing && "ultra".equals(p.filterPreset()))
                for (String[] cat : DOWNLOAD_CATALOG)
                    if (!builtinUpdateFile(p, cat[0]).exists()) { missing = true; break; }
        } catch (Throwable ignored) {}
        if (!missing) return;
        long now = android.os.SystemClock.elapsedRealtime();
        if (fetchInFlight || now - lastFetchFailAt < 60_000L) return;
        fetchInFlight = true;
        new Thread(() -> {
            boolean anyLanded = false, anyFailed = false;
            boolean firstLanding = true;
            try {
                for (String key : DOWNLOADED_DEFAULTS) {
                    try {
                        if (!p.filterListOn(key)) continue;
                        File f = builtinUpdateFile(p, key);
                        if (f.exists()) continue;
                        String txt = downloadListText(builtinUpdateUrl(key));
                        if (txt != null && txt.length() > builtinGuard(key)) {
                            Fx.writeText(f, txt);
                            p.set("listTs_" + key, System.currentTimeMillis());
                            anyLanded = true;
                            // v1.4.37-beta37 (P8) — THE COALESCE LAW: the
                            // FIRST landing keeps its immediate re-warm (the
                            // beta22 progressive law's floor — a fresh
                            // install blocks the classic hosts seconds into
                            // the download); every later landing rides the
                            // DEBOUNCED gate (ONE parse after the download
                            // run settles — the per-landing re-warm was the
                            // gen=1..4 corpse's main leg: a 7-list fetch
                            // re-parsed the whole 664K-rule engine up to 7
                            // times, 10-28 s each on the field device).
                            if (firstLanding) {
                                firstLanding = false;
                                // v1.4.37-beta117 (P1.2, zai-1) — THE PRIME LAW: an
                                // immediate full parse on the first landing only serves a
                                // FRESH install (the engine is still the thin asset floor —
                                // the beta22 progressive floor stands). On a warm engine
                                // (lists persisted, gen1 already parsed them) the owner's
                                // beta116 log showed it re-parsing 5 times (up to 13.7 s
                                // each) in front of the first navigation for no gain: the
                                // landings coalesce into ONE settle reload below instead.
                                if (get().ruleCount < FIRST_RUN_IMMEDIATE_FLOOR) {
                                    new Thread(() -> get().load(app), "filters").start();
                                } else {
                                    requestReload(app, "first-run");
                                }
                            } else {
                                requestReload(app, "first-run");
                            }
                        } else {
                            anyFailed = true;
                        }
                    } catch (Throwable ignored) {}
                }
                // v1.4.37-beta72 (uBlock round) — the catalog legs (ublock
                // tier only): same guard, same atomic write, same landing
                // re-warm law as the built-ins above.
                // v1.4.37-beta86 (P0-2) — ULTRA joins the same fetch law
                // (the tier derives the catalog — the files must land).
                // v1.4.37-beta89 (P0, zai's residue catch) — THE BODY
                // CATCHES UP WITH THE BETA88 RECORD: the beta88 retirement
                // removed ultra from the missing-CHECK (the thread's entry
                // gate) but the fetch BODY kept the ultra arm — so a fetch
                // that started for an ultra per-key miss (easyprivacy) also
                // downloaded the WHOLE 306K-rule catalog pair onto disk
                // (never parsed at the pill tiers — pure waste). The body
                // now matches the record's claim: the catalog legs fetch
                // under ublock ONLY; ultra's own files ride the per-key
                // legs above.
                try {
                    if ("ultra".equals(p.filterPreset())) {
                        for (String[] cat : DOWNLOAD_CATALOG) {
                            try {
                                File f = builtinUpdateFile(p, cat[0]);
                                if (f.exists()) continue;
                                String txt = downloadListText(cat[2]);
                                if (txt != null && txt.length() > Long.parseLong(cat[3])) {
                                    Fx.writeText(f, txt);
                                    p.set("listTs_" + cat[0], System.currentTimeMillis());
                                    anyLanded = true;
                                    if (firstLanding) {
                                        firstLanding = false;
                                        if (get().ruleCount < FIRST_RUN_IMMEDIATE_FLOOR) {
                                            new Thread(() -> get().load(app), "filters").start();
                                        } else {
                                            requestReload(app, "first-run");
                                        }
                                    } else {
                                        requestReload(app, "first-run");
                                    }
                                } else {
                                    anyFailed = true;
                                }
                            } catch (Throwable ignored) {}
                        }
                    }
                } catch (Throwable ignored) {}
            } finally {
                fetchInFlight = false;
                if (anyFailed) lastFetchFailAt = android.os.SystemClock.elapsedRealtime();
                // a landing re-warms even on mixed results (a partial
                // fresh-install fetch still beats an empty engine) — v1.4.37-
                // beta37 (P8): through the COALESCE gate now (the run's
                // settle-reload; the first landing already warmed above).
                if (anyLanded) {
                    try { requestReload(app, "first-run-settle"); } catch (Throwable ignored) {}
                }
            }
        }, "filters-first-run").start();
    }

    /**
     * v1.4.37-beta22 (P1) — the gzip-aware list GET: Accept-Encoding:
     * gzip is requested (easylist.to, raw.githubusercontent and
     * filters.adtidy.org all honor it — ~3.4x off the wire cost) and a
     * gzip Content-Encoding is transparently inflated. Same timeouts
     * and same no-redirect-blindness discipline as every Bolt download.
     */
    public static String downloadListText(String url) {
        java.net.HttpURLConnection c = null;
        try {
            c = (java.net.HttpURLConnection) new java.net.URL(url).openConnection();
            c.setConnectTimeout(15000);
            c.setReadTimeout(30000);
            c.setRequestProperty("Accept-Encoding", "gzip");
            java.io.InputStream in = c.getInputStream();
            if ("gzip".equalsIgnoreCase(
                    c.getContentEncoding() != null ? c.getContentEncoding() : "")) {
                in = new java.util.zip.GZIPInputStream(in);
            }
            java.io.ByteArrayOutputStream bo = new java.io.ByteArrayOutputStream();
            byte[] b = new byte[16384];
            int n;
            while ((n = in.read(b)) > 0) bo.write(b, 0, n);
            try { in.close(); } catch (Throwable ignored) {}
            return new String(bo.toByteArray(), java.nio.charset.StandardCharsets.UTF_8);
        } catch (Throwable t) {
            return null;
        } finally {
            try { if (c != null) c.disconnect(); } catch (Throwable ignored) {}
        }
    }

    public synchronized void load(Context c) { load(c, false); }

    /** v1.4.37-beta62 — WAVE 1 (the light stage): the same load() law —
     *  the side build, the crash floor, the publish order, the warm-arm
     *  fire — over the LIGHT job set only, and NEVER recording the
     *  unchanged-skip fingerprint (the full parse must always remain
     *  the next step); schedules wave 2 at the tail. */
    public synchronized void loadLight(Context c) { load(c, true); }

    private synchronized void load(Context c, boolean lightStage) {
        // v1.4.37-beta20 (P1) — THE CRASH-PROOF RELOAD LAW (the field
        // corpse: "with all the filters on, it only blocks 12%" while the
        // engine, loaded with the same lists on a JVM, blocks 99% of the
        // probe hosts). THE CORPSE: load() CLEARED the live singleton's
        // buckets FIRST and parsed afterwards — a reload that died midway
        // (an OOM on the big-list combination, a torn read) left the
        // singleton with EMPTY indexes while `ready` stayed TRUE from the
        // previous successful load — an engine that matches NOTHING, on
        // every request, forever (only cosmetic CSS survived, hence the
        // ~12% cosmetic-only score).
        // v1.4.37-beta28 (P1) — THE SIDE-BUILD LAW retires the allow-window
        // ("ready flips FALSE at the top of every load"): the parse now
        // builds into a FRESH Build holder (bb) and the LIVE fields keep
        // serving the previous complete build through the whole reload —
        // an in-flight reload never pipes everything. A Throwable in ANY
        // list's parse keeps the OLD rules serving (an upgrade over the
        // v1.4.20 floor); only a FIRST-load crash (nothing live) falls to
        // the bundled Peter-Lowe floor. The publish order stays the
        // v1.4.20 law: ac.build() -> ac swap -> the field re-pointing ->
        // counters -> ready=true (the volatile write is the release that
        // publishes the new containers to the lock-free match path).
        // v1.4.37-beta62 — THE TWO-WAVE WARM's bookkeeping: the weight
        // table resets for THIS load's parse (under the monitor, before
        // any worker can write); a FULL load clears the pending heavy warm
        // (it supersedes wave 2 — its own parse IS the full build); the
        // preset re-reads its pref at every load (a tier switch routes
        // through requestReload, which lands here — and the read sits
        // BEFORE the unchanged-skip so the runtime gates follow a tier
        // switch even when the parse set is identical).
        try { LIST_WEIGHTS.clear(); } catch (Throwable ignored) {}
        // v1.4.37-beta88 — the parse-in-flight latch: the instant swap +
        // the idle precompile read it to stay off the writer's back (a
        // crashed load self-heals — every load's entry re-sets it and the
        // three exits below clear it)
        parseInFlight = true;
        sPreset = preset(c);
        // v1.4.37-beta119 (P2.1/P2.2) — the preset the LAST full publish carried
        // (the switch line's "old=") and the diag's own context
        final String prevPreset = publishedPreset;
        try { if (c != null && c.getApplicationContext() != null) diagCtx = c.getApplicationContext(); } catch (Throwable ignored) {}
        if (!lightStage) {
            synchronized (FilterEngine.class) {
                if (heavyWarmPending) {
                    heavyWarmPending = false;
                    heavyWarmCtx = null;
                }
            }
        }
        long t0 = System.currentTimeMillis();
        boolean hadRules = ruleCount > 0;
        // v1.4.37-beta88 — the automaton-before marker: the tier-build
        // record must never cache a NEW Build with an OLD automaton (the
        // drain's catch can leave `ac` untouched on an OOM-class failure —
        // a recorded mismatch would persist the degradation across
        // swaps; only a freshly-built automaton records)
        final AhoCorasick acBefore = ac;
        // v1.4.37-beta37 (P8) — THE UNCHANGED-SKIP: a reload whose list
        // state fingerprints identically to the last PARSED state serves
        // the running build (the parse would reproduce it byte for byte —
        // the toggle pair that returned to the same set, the double warm).
        // The first load of a process always parses (no memory yet), and
        // a CRASHED parse never records its fingerprint (the floor keeps
        // serving, the next request re-parses).
        String fp = listsFingerprint(c);
        if (!lastParsedFp.isEmpty() && lastParsedFp.equals(fp)) {
            try {
                Diag.log(c, "filters coalesce skip=unchanged gen=" + generation);
            } catch (Throwable ignored) {}
            parseInFlight = false;
            return;
        }
        // v1.4.37-beta62 — the LIGHT stage never serves as the fp record:
        // its fingerprint would let a later full load skip (the engine
        // would keep serving the light subset). Only a full parse records.
        Build done = null;
        boolean fullParse = false;
        // v1.4.37-beta87 — the floor-path marker (the supersede skip must
        // NEVER eat a floor build: a first-load crash falls to the
        // bundled Peter-Lowe floor and THAT build always publishes —
        // superseding it would serve nothing at all).
        boolean floored = false;
        try {
            loadInner(c, lightStage);
            done = bb;
            fullParse = done != null;
        } catch (Throwable t) {
            // v1.4.37-beta117 (P1.3, zai-2) — the crash was previously
            // INVISIBLE (no diag line anywhere): the field could never
            // tell a crashed parse from a completed one — and the CI
            // corpse rode exactly that silence. The death is named now.
            try {
                Diag.log(c, "filters parse died t=" + t.getClass().getName()
                        + " msg=" + String.valueOf(t.getMessage())
                        + " (the running build keeps serving)");
            } catch (Throwable ignored) {}
            try {
                if (!hadRules) {
                    // the guaranteed floor: bundled-only, never throws.
                    // (An engine that already carries rules keeps them —
                    // the v1.4.20 floor only ever mattered for the empty.)
                    floored = true;
                    bb = new Build();
                    acBuild = new AhoCorasick();
                    // v1.4.37-beta33 (P7) — the floor's keyword hygiene: a
                    // mid-load crash can leave the main-thread channel with
                    // partial pairs whose rules never joined the floor's
                    // buckets — an automaton orphan would block by itself.
                    // The floor parse starts from a clean channel.
                    acKeywords.clear();
                    Prefs pf = Prefs.get(c);
                    if (pf.filterListOn("peterlowe"))
                        parse(builtinList(c, pf, "peterlowe"), "Peter Lowe");
                    done = bb;
                }
            } catch (Throwable ignored) {}
        }
        // v1.4.37-beta87 — THE SUPERSEDE SKIP (the owner's directive 4,
        // rapid switching: "background parse + debounce + atomic swap;
        // NO crash/ANR"): a FULL parse whose list state MOVED while it
        // ran (a newer tier commit landed inside the parse window — the
        // 600 ms coalesce already queued its load behind this one on
        // the synchronized lock; a list download landed) is STALE — its
        // publish would apply the WRONG tier to the live tab and the
        // reload leg would re-render the page under it before the
        // queued load corrected it. THE LAW: re-read the fingerprint
        // AFTER the parse; a mismatch abandons the whole build (no
        // publish, no fp record, no generation bump, no warm listeners
        // — the running build keeps serving; the queued load parses
        // the NEW state the moment this load returns). The LIGHT stage
        // never supersedes (its publish is the startup floor; the
        // queued full load serves the new level), and the CRASH FLOOR
        // never supersedes (it is the only live build — see floored).
        if (fullParse && !lightStage && !floored) {
            try {
                String nowFp = listsFingerprint(c);
                if (!nowFp.equals(fp)) {
                    try {
                        Diag.log(c, "filters parse superseded gen=" + generation
                                + " (the list state moved during the parse — "
                                + "the queued load serves it)");
                    } catch (Throwable ignored) {}
                    bb = null;
                    acBuild = null;
                    try { acKeywords.clear(); } catch (Throwable ignored) {}
                    parseInFlight = false;
                    return;
                }
            } catch (Throwable ignored) {}
        }
        bb = null;
        if (done != null) {
            try {
                if (acBuild == null) acBuild = new AhoCorasick();
                // v1.4.37-beta33 (P7) — THE KEYWORD DRAIN: the parse path
                // records (keyword, rule) pairs instead of registering the
                // automaton mid-parse — the scratch-engine ladder needs the
                // pairs (the merge feeds the ONE automaton), and the main-
                // thread parses ride the same channel (same order, same
                // automaton — the registered set is identical).
                try {
                    for (Object[] pr : acKeywords) {
                        acBuild.add((String) pr[0], pr[1]);
                    }
                } catch (Throwable ignored) {}
                acKeywords.clear();
                acBuild.build();
                ac = acBuild;
            } catch (Throwable ignored) {}
            acBuild = null;
            publish(done);
            ready = ruleCount > 0;
            // v1.4.37-beta97 — wake any main-frame request waiting on the
            // first warm (the first-document ready wait, awaitReady).
            synchronized (READY_MON) { READY_MON.notifyAll(); }
            // v1.4.37-beta37 (P8) — the unchanged-skip's memory records
            // only SUCCESSFUL FULL parses (the crash-floor publish never
            // records — the next request re-tries the full list set).
            // v1.4.37-beta62: and never a LIGHT parse (wave 2 must run).
            if (fullParse && !lightStage) lastParsedFp = fp;
            // v1.4.37-beta88 (Round 1.1) — THE TIER-BUILD RECORD + THE IDLE
            // PRE-COMPILE: a pill tier's full publish lands its finished
            // Build + automaton in the compiled-set cache (the commit's
            // instant swap reads it; the missing-file guard at the key
            // keeps a poisoned build out) and schedules the ONE-pass idle
            // compile of the SPARE tier (the stop above). Custom/ublock/
            // Off states never record (the cache is the PILL ladder's own;
            // the bound law lives in recordTierBuild).
            if (fullParse && !lightStage) {
                try {
                    String k = tierStateKey(c, sPreset);
                    if (k != null && ac != acBefore) {
                        AhoCorasick built = ac;
                        recordTierBuild(k, new TierBuild(done, built, k));
                    }
                } catch (Throwable ignored) {}
                try { scheduleTierPrecompile(c); } catch (Throwable ignored) {}
            }
            // v1.4.31 — every rebuild invalidates the cosmetic CSS cache keys
            generation++;
            // v1.4.37-beta28 (P1) — THE READY DIAG (the warm-up corpse's
            // evidence line): the field's "the adblocks take a while to
            // load / the first test read below 10%" report can now name the
            // exact moment the engine became ready, the rule count and the
            // parse cost in ms — one line per load, the next report reads
            // itself.
            // v1.4.37-beta62 — the weight round's additions: pss (the
            // resident weight the brief asked to MEASURE) + the stage word
            // (a light ready line names the subset it publishes; the full
            // parse's line keeps its historic shape).
            try {
                Diag.log(c, "filters ready rules=" + ruleCount
                        + " ms=" + (System.currentTimeMillis() - t0)
                        + " gen=" + generation + pssMb()
                        + " preset=" + sPreset
                        // v1.4.37-beta87 — THE STAGE WORD (the core-wave
                        // law): fast keeps its pinned " stage=light" (the
                        // beta67 fast4-only core, the era rungs' own word);
                        // every PROTECTION tier's light stage now carries
                        // easylist too (the ~71K-rule display-ad core) and
                        // honestly names itself " stage=core" — the wave-2
                        // rest (ac at balanced/strong; ac+ep at ultra
                        // — the beta88 shrink; the catalog rides nothing)
                        // parses async and its own ready line carries no
                        // stage word (the full build, unchanged shape).
                        + (lightStage ? ("low".equals(sPreset)
                                ? " stage=light" : " stage=core") : "")
                        // v1.4.37-beta117 (P1.2, zai-1) — the worst consult of
                        // the window that just ended (see consultMaxNs)
                        + " consultMaxNs=" + consultMaxNs);
                consultMaxNs = 0L;
            } catch (Throwable ignored) {}
            // v1.4.37-beta119 (P2.1) — THE PRESET-SWITCH LINE: a full publish
            // whose tier differs from the last one names the switch (the
            // rules + ms of THIS build; a light/core stage is not a switch)
            if (!lightStage) {
                notePresetSwitch(c, prevPreset, sPreset, ruleCount,
                        System.currentTimeMillis() - t0, "parse");
            }
            // v1.4.37-beta70 (T2) — THE AD-PROBE (the live-blocking
            // proof the field log never had): the beta69 consult fix
            // made the engine's verdicts REACH the tally — the owner's
            // adblock-ON re-test now needs the honest in-app read:
            // doubleclick.net + googlesyndication.com probed through
            // the LIVE engine at every filters-ready (blocked>0 proves
            // the parse blocks ads whatever the page-side Service-
            // Worker shapes do; 0/2 names a list-state corpse on the
            // spot — a missing/stale list, an over-thin preset). Pure
            // local verdicts, no network, no page context — the
            // classic ||host^ rules are party-agnostic. The light-stage
            // ready honestly reads its subset (peterlowe's doubleclick
            // class) and the full parse's line completes the pair.
            try {
                int adp = 0;
                if (this.blocked("https://doubleclick.net/",
                        "", Type.OTHER, null)) adp++;
                if (this.blocked("https://www.googlesyndication.com/",
                        "", Type.OTHER, null)) adp++;
                Diag.log(c, "adprobe blocked=" + adp + "/2"
                        + " preset=" + sPreset
                        + (lightStage ? " stage=light" : ""));
            } catch (Throwable ignored) {}
            // v1.4.37-beta62 — THE WEIGHT LINE (the per-list weight table —
            // the owner's keep-or-cut decision data; one line per load).
            try {
                Diag.log(c, weightLine());
            } catch (Throwable ignored) {}
            // v1.4.37-beta31 (P5/P8) — THE LIST-STATE LINE (the vaguer-
            // description law: the field reports "score 78" with no way
            // to see WHY — a stale or missing list is invisible from the
            // score alone). One line per load names every default list's
            // on-disk bytes and age: the next report reads the state
            // directly (el=2.1MB/3d names an easylist three days fresh;
            // el=missing names a first-run fetch that never landed).
            try {
                StringBuilder st = new StringBuilder("filters state");
                Prefs p = Prefs.get(c);
                String[] ks = {"easylist", "easyprivacy", "peterlowe",
                        "agmobile", "agurltrack", "agcookie", "hzpro",
                        "antiafk"};
                String[] ab = {"el", "ep", "pl", "am", "au", "ac", "hz", "ak"};
                for (int i = 0; i < ks.length; i++) {
                    File f = builtinUpdateFile(p, ks[i]);
                    if (!f.exists()) { // the bundled asset may still carry it
                        st.append(' ').append(ab[i]).append("=asset");
                        continue;
                    }
                    long age = System.currentTimeMillis()
                            - (p.l("listTs_" + ks[i], 0L) > 0
                            ? p.l("listTs_" + ks[i], 0L) : f.lastModified());
                    st.append(' ').append(ab[i]).append('=')
                            .append(f.length() / 1024).append("KB/")
                            .append(age / 86400000L).append('d');
                }
                // v1.4.37-beta63 — the preset's state word (every load's
                // state line names the tier it ran under; the profile
                // word is retired).
                st.append(" preset=").append(sPreset);
                Diag.log(c, st.toString());
            } catch (Throwable ignored) {}
        } else {
            acBuild = null;
        }
        // v1.4.37-beta34 (P2) — THE WARM-UP RE-ARM FIRE (the delivery half of
        // the ad-wait kill): the UI layer re-arms every live tab's cosmetic
        // document-start registration when the engine finishes a load — the
        // field corpse this retires: a page whose family registered while the
        // engine was still parsing (css/proc/scriptlet all empty — the
        // signature cache then held an EMPTY payload for that family) rode
        // ZERO cosmetic + ZERO scriptlets for the whole SPA session, because
        // no later load door ever re-fired for a same-document session. The
        // listeners run on the LOADING thread; they must hop to the UI looper
        // themselves. Pure JVM-safe (the gates can fire it with no listener).
        try {
            java.util.List<Runnable> ls;
            synchronized (warmListeners) { ls = new java.util.ArrayList<>(warmListeners); }
            for (Runnable r : ls) {
                try { r.run(); } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {}
        // v1.4.37-beta62 — schedule wave 2 (the idle-gated full parse) at
        // the tail of a successful LIGHT load — the two-wave warm's second
        // half. Only a light load schedules (a full load IS wave 2's
        // payload; the idempotence lives in scheduleHeavyWarm).
        if (lightStage) {
            try { scheduleHeavyWarm(c); } catch (Throwable ignored) {}
        }
        parseInFlight = false;
    }

    /** v1.4.37-beta34 (P2) — the on-warm listener list (fired at the tail of
     *  every successful load(); see the fire site above). */
    private static final java.util.List<Runnable> warmListeners =
            new java.util.concurrent.CopyOnWriteArrayList<>();

    /** register an on-warm listener (idempotent per object; never throws). */
    public static void addOnWarm(Runnable r) {
        try { if (r != null && !warmListeners.contains(r)) warmListeners.add(r); }
        catch (Throwable ignored) {}
    }

    /** v1.4.37-beta28 (P1) — point the LIVE fields at the finished build
     * (inside the monitor; the ready/generation volatile writes after it
     * are the release). The reader path never changes — it reads these
     * same fields. */
    private void publish(Build b) {
        // v1.4.37-beta119 (P2.2) — a new build re-reports each essential host once
        try { essentialNoted.clear(); } catch (Throwable ignored) {}
        try { wlNoted.clear(); } catch (Throwable ignored) {}
        block = b.block; allow = b.allow; popups = b.popups;
        popupsAllow = b.popupsAllow;
        scriptExcGlobal = b.scriptExcGlobal; scriptExcHost = b.scriptExcHost;
        importantBlocks = b.importantBlocks; redirects = b.redirects;
        globalSelectors = b.globalSelectors; hostSelectors = b.hostSelectors;
        negSelectors = b.negSelectors;
        scriptGlobal = b.scriptGlobal; scriptHost = b.scriptHost;
        cosmeticExcGlobal = b.cosmeticExcGlobal; cosmeticExcHost = b.cosmeticExcHost;
        elemhideHosts = b.elemhideHosts; generichideHosts = b.generichideHosts;
        specifichideHosts = b.specifichideHosts;
        procGlobal = b.procGlobal; procHost = b.procHost;
        ruleCount = b.block.count + b.allow.count;
    }
    private void loadInner(Context c) {
        loadInner(c, false);
    }

    /** v1.4.37-beta62 — the lightStage flag: WAVE 1 parses only the LIGHT
     *  jobs (every built-in whose list text is <= LIGHT_WAVE_MAX — the
     *  small hosts blocks parse + publish in ~1-2 s, the engine goes
     *  ready, the tunnel blocks the classic hosts seconds into the
     *  process) and defers the giants to WAVE 2 (the full load — see
     *  warmAsync + scheduleHeavyWarm). The customRules + site-fix parses
     *  ride BOTH waves (tiny, always wanted). WAVE 2's own full parse
     *  re-walks the light lists too — the final merged containers are
     *  byte-identical to the old monolithic parse's (the parse-order law
     *  + the merge order survive; the light re-parse at firstPaint is the
     *  price, paid off the critical path).
     *  v1.4.37-beta67 (T4) — THE FAST LIGHT CORE: under the fast preset the
     *  light stage's job set is the FOUR LIGHT LEGS (antiafk + peterlowe +
     *  agurltrack + agmobile — agmobile is OVER LIGHT_WAVE_MAX by the
     *  generic split but it is the named ~480 ms core's own leg; the
     *  beta64-era Fast truth measured the four at 8,178 live rules /
     *  ~482 ms) and ONLY easylist defers (the firstPaint wave carries it).
     *  Every other tier keeps the beta62 LIGHT_WAVE_MAX split
     *  byte-identical (frozen). */
    private void loadInner(Context c, boolean lightStage) {
        // v1.4.37-beta28 (P1) — THE SIDE BUILD: fresh containers for this
        // load; the live fields keep serving the previous build until
        // publish() swaps them (see load()).
        bb = new Build();
        acBuild = new AhoCorasick();
        Prefs p = Prefs.get(c);

        // v1.4.37-beta72 (uBlock round) — THE $badfilter PRE-SCAN: the
        // badfilter keys must exist before ANY rule parses (a badfilter
        // line can sit after its twin in the file), so the user rules +
        // site fixes are scanned here and the list jobs right below.
        try {
            collectBadfilters(p.s("customRules", ""));
            collectBadfilters(BOLT_SITE_FIXES);
        } catch (Throwable ignored) {}

        // v1.3.80 — the user's own global custom rules (the "Custom rules"
        // editor in Filter Lists) were WRITTEN but never READ: the pref fed
        // nothing. They now ride the same parser (network + cosmetic).
        parse(p.s("customRules", ""), "Custom");

        // v1.4.37-beta32 (P7) — THE ENGINE'S OWN SITE-FIX SET (the banner
        // corpse: "the pdf should have shown you how the banner ads still
        // show through the adblock"). THE CORPSE: the thedailystar.net
        // site-scoped element-hiding rules rode ONLY the BUNDLED
        // peterlowe.txt asset — but builtinList() prefers the DOWNLOADED
        // filtersDir/builtin_peterlowe.txt ("Update all" + the 72h
        // auto-update write the PRISTINE Peter Lowe mirror there), so a
        // device with a downloaded list NEVER SAW the appended section —
        // the dailystar DFP blocks, the sticky footer and the popup
        // banners all rendered through. THE LAW: Bolt's own site fixes
        // parse at EVERY load from THIS constant — a list download can
        // never shadow them. The rules are the same beta30 set, verbatim
        // (they also stay in the bundled asset — a fresh install's
        // offline floor; duplicate parses dedupe in the hostSelectors
        // set). Future field-verified site fixes ride here, dated.
        parse(BOLT_SITE_FIXES, "Bolt site fixes");

        // v1.4.37-beta72 (uBlock round) — THE uBLOCK HOST COVER: the
        // dedicated third-party tracker hosts whose listed rules are only
        // path-shaped; parsed by the same parser, only under ublock.
        // v1.4.37-beta88 (Round 1.1) — THE PLAYER GUARD'S OWN BRACE, WIDENED
        // TO STRONG (the owner's order: "videos+titles load first try at
        // ultra/strong"): the guard parses at strong+ultra through the SAME
        // parser as real allow rules; the UBLOCK_* covers keep their own
        // ultra+ublock brace below (strong gets the guard WITHOUT the
        // covers — its list set is the easylist class).
        if ("strong".equals(sPreset) || "ultra".equals(sPreset)) {
            parse(BOLT_PLAYER_GUARD, "player guard");
        }
        // v1.4.37-beta86 (P0-2 + P0-3) — THE COVER SET RIDES ULTRA TOO
        // (Ultra = uBlock-full + extras), BESIDE THE PLAYER GUARD:
        // the covers carry ||s.youtube.com^$third-party and
        // ||redirector.googlevideo.com^$third-party — on a youtube.com page
        // those requests ARE third-party by registrable domain while being
        // the PLAYER'S OWN stream path (redirector.googlevideo.com resolves
        // the stream hops; s.youtube.com carries player stats). Without the
        // guard the covers import would break the exact thing the owner
        // named: "ultra must not block the YouTube player (site loads but
        // videos don't)". The guard's @@ allows WIN over the covers' plain
        // $third-party blocks (allow-beats-block in the verdict path), and
        // the ad paths (pagead, /api/stats/ads, /player/ad_break, the
        // safeframe-scoped googlevideo rules) NEVER match the guard's
        // youtube.com-scoped patterns — ads stay blocked at ultra.
        if ("ultra".equals(sPreset)) {   // beta117 P2: the old ultra+ublock brace — one id now
            parse(UBLOCK_HOST_COVER, "uBlock host cover");
            parse(UBLOCK_GENERIC_COVER, "uBlock generic cover");
            parse(UBLOCK_SCRIPTLET_COVER, "uBlock scriptlet cover");
        }

        {
            // v1.4.37-beta31 (P5) — THE PARSE-ORDER LAW: antiafk parses
            // FIRST so the AAK's 149 generic nag-wall selectors always sit
            // at the head of the budgeted generic sheet (a stealth leg cut
            // by a size budget would be a dead list).
            // v1.4.37-beta33 (P7) — THE PARALLEL LIST LADDER (the field's
            // warm-up evidence: "filters ready rules=663097 ms=8880"…
            // 39776 — 9-40 s of sequential parse on the low-end device
            // while the first-run fetch already proved the lists arrive in
            // parallel). THE LAW: the list jobs parse on a small worker
            // pool (<= 3), each into its OWN throwaway scratch
            // FilterEngine — the parse methods are instance-methods writing
            // per-instance containers, so a scratch engine IS a private
            // fragment with ZERO signature changes (the pinned parse
            // shapes stay verbatim); the workers are work-stealing over the
            // job list, and the SEQUENTIAL MERGE folds the fragments in
            // the EXACT list order (the parse-order law survives: the
            // generic sheet's LinkedHashSet order, the host-bucket rule
            // order, the catchAll order — byte-for-byte the sequential
            // parse's containers). A job list under 3 lists (or a single-CPU
            // device) keeps the sequential path — the ladder only ever
            // speeds up the many-list loads.
            java.util.List<Object[]> jobs = new ArrayList<>();   // {text, source} in parse order
            // v1.4.37-beta62 — the light-wave guard: addBuiltinJob drops a
            // heavy list (> LIGHT_WAVE_MAX) from WAVE 1 (it rides wave 2's
            // full parse); v1.4.37-beta63 — the effective reads ride the
            // PRESET (filterListOn: the derived set for fast/balanced/
            // strong/ultra, the user's own toggles under custom; the old
            // !sPerfProfile hzpro term is retired — balanced excludes
            // hzpro by derivation, never by a silent side gate).
            if (p.filterListOn("antiafk"))
                addBuiltinJob(jobs, lightStage, "antiafk", builtinList(c, p, "antiafk"), "Anti-adblock killer");
            if (p.filterListOn("easylist"))
                addBuiltinJob(jobs, lightStage, "easylist", builtinList(c, p, "easylist"), "EasyList");
            if (p.filterListOn("easyprivacy"))
                addBuiltinJob(jobs, lightStage, "easyprivacy", builtinList(c, p, "easyprivacy"), "EasyPrivacy");
            // (the DNS-GRADE BUNDLE + catalog + custom-list notes stay —
            // the ladder carries the same lists the sequential walk did)
            if (p.filterListOn("peterlowe"))
                addBuiltinJob(jobs, lightStage, "peterlowe", builtinList(c, p, "peterlowe"), "Peter Lowe");
            if (p.filterListOn("agmobile"))
                addBuiltinJob(jobs, lightStage, "agmobile", builtinList(c, p, "agmobile"), "AdGuard Mobile ads");
            if (p.filterListOn("agurltrack"))
                addBuiltinJob(jobs, lightStage, "agurltrack", builtinList(c, p, "agurltrack"), "AdGuard URL tracking");
            if (p.filterListOn("hzpro"))   // v1.4.37-beta88: NO named tier carries hzpro (the shrink) — the custom tier's own opt-in only (the derivation owns the cut)
                addBuiltinJob(jobs, lightStage, "hzpro", builtinList(c, p, "hzpro"), "HaGeZi Multi PRO");
            if (p.filterListOn("agcookie"))
                addBuiltinJob(jobs, lightStage, "agcookie", builtinList(c, p, "agcookie"), "AdGuard Cookie notices");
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
            // v1.4.37-beta87 — THE CATALOG SCOPE (the owner's perf law,
            // dated supersedes the beta64 "rides in Balanced+" half):
            // CATALOG NOT EVERY TIER. The measured leak this round kills:
            // the owner's device carries the opted-in catalog pair
            // (adguardbase ~34K + hageziult ~272K network rules on the
            // repo fixtures — the 306K "300k catalog"), and the beta64
            // law rode them into BALANCED and STRONG too: strong parsed
            // ~673K rules (the 10 s parse / the 333MB-PSS class) while
            // its own built-ins are ~367K. THE NEW LAW: the catalog rows
            // parse ONLY where they are DERIVED (the legacy
            // ublock tier — presetCatalogOn) or EXPLICITLY opted in
            // under the custom tier (the user's own mix, the beta63
            // parity). balanced/strong/fast parse NONE — the bounded
            // tiers are built-ins only (their own wave-2 stays async).
            // The custom DOWNLOADED lists keep the beta63 law below
            // (they ride every tier except fast — a user-added list is
            // never "the catalog").
            // v1.4.37-beta88 (Round 1.1, dated supersedes the beta87
            // "ultra rides too" half — the owner's order verbatim: "REMOVE
            // ... the 300k catalog from strong/ultra DEFAULTS"): ULTRA
            // JOINS THE BOUNDED TIERS (the brace + the note below).
            if (!lightStage && presetHeavyWave(sPreset)) {
            // v1.4.37-beta88 (Round 1.1, dated supersedes the beta87
            // "ultra/ublock/custom" half) — THE CATALOG SCOPE: the catalog
            // rows ride ONLY the legacy ublock tier (DERIVED — the beta72
            // law) and the custom tier's EXPLICIT opt-ins. The pill's four
            // stops (fast/balanced/strong/ultra) parse NONE — not even a
            // user's listEnabled row (the owner's device carries the
            // opted-in 306K pair; honoring the toggle at the pill tiers
            // would re-create the 448K-rule / 527MB class at the very tier
            // the shrink targets; the row's picker text names the real
            // ride, and the custom tier keeps the user's full control).
            if ("ultra".equals(sPreset)
                    || "custom".equals(sPreset)) {
            for (String[] cat : DOWNLOAD_CATALOG) {
                if ("custom".equals(sPreset)
                        ? p.listEnabled(cat[0], false)
                        : presetCatalogOn(sPreset, cat[0]))
                    jobs.add(new Object[]{
                            builtinDownload(c, p, cat[0], Long.parseLong(cat[3])), cat[1]});
            }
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
                // parses under fast — the fast-truth round's own law);
                // v1.4.37-beta87: + THE CATALOG SCOPE brace (the catalog
                // rows gate on ultra/ublock/custom — balanced/strong/fast
                // parse none; the custom-list walk below is unchanged)
            // v1.4.37-beta72 (uBlock round) — the badfilter pre-scan over the
            // job texts (before any worker starts; the keys are copied into
            // every scratch engine's build).
            for (Object[] job : jobs) {
                try { collectBadfilters((String) job[0]); } catch (Throwable ignored) {}
            }
            int lanes = Math.max(1, Math.min(3,
                    Runtime.getRuntime().availableProcessors() / 2));
            // v1.4.37-beta33 (P7) — THE LOW-RAM LANE GUARD: the ladder's
            // peak holds the live build + the merging build + the scratch
            // fragments; a small-memory device (the field's 2 GB / 91-tab
            // phone already trims at level 80) gets 2 lanes instead of 3 —
            // the parse still rides parallel, the transient halved.
            try {
                android.app.ActivityManager am = (android.app.ActivityManager)
                        c.getSystemService(Context.ACTIVITY_SERVICE);
                if (am != null && am.getMemoryClass() < 128) lanes = Math.min(lanes, 2);
            } catch (Throwable ignored) {}
            if (jobs.size() >= 3 && lanes > 1) {
                final FilterEngine[] frags = new FilterEngine[jobs.size()];
                final java.util.concurrent.atomic.AtomicInteger cursor =
                        new java.util.concurrent.atomic.AtomicInteger(0);
                final java.util.List<Object[]> theJobs = jobs;
                // v1.4.37-beta117 (P1.3, zai-2) — THE NAMED-LANE LAW (the CI
                // run-3/5 corpse: `got 0/9 — the $popup rules must parse and
                // fire` on the 4-core runner, 9/9 at rest on every local
                // box): a parse lane that DIED used to leave its fragment
                // slot null, the merge skipped it, and load() PUBLISHED A
                // BUILD SILENTLY MISSING A WHOLE LIST with ready=true AND
                // recorded its fingerprint — so every later load over the
                // same list state UNCHANGED-SKIPPED onto the crippled build
                // forever. That violates the crash-proof law's own intent
                // ("a Throwable keeps the OLD rules serving"): a lane death
                // now ABORTS the publish (the throw below lands in the
                // outer catch — the running build keeps serving, nothing is
                // fingerprint-recorded) and the corpse is NAMED (key +
                // Throwable class) in the diag and the log.
                final java.util.List<String> laneDied = java.util.Collections
                        .synchronizedList(new java.util.ArrayList<String>());
                Thread[] pool = new Thread[lanes];
                final boolean bgPrio = !lightStage;   // v1.4.37-beta62: the full wave's workers yield the CPU
                for (int t = 0; t < lanes; t++) {
                    pool[t] = new Thread(() -> {
                        // v1.4.37-beta62 — THE BACKGROUND PRIORITY: a FULL
                        // wave's parse workers run at THREAD_PRIORITY_BACKGROUND
                        // (the weight round's contention fix — the renderer keeps
                        // the CPU; the light wave stays foreground: it IS the
                        // startup critical path).
                        if (bgPrio) {
                            try {
                                android.os.Process.setThreadPriority(
                                        android.os.Process.THREAD_PRIORITY_BACKGROUND);
                            } catch (Throwable ignored) {}
                        }
                        while (true) {
                            int jx = cursor.getAndIncrement();
                            if (jx >= theJobs.size()) return;
                            try {
                                FilterEngine sc = new FilterEngine();
                                sc.bb = new Build();
                                sc.bb.badfilters.addAll(bb.badfilters);
                                sc.acBuild = new AhoCorasick();
                                sc.parse((String) theJobs.get(jx)[0],
                                        (String) theJobs.get(jx)[1]);
                                frags[jx] = sc;
                            } catch (Throwable t2) {
                                try { laneDied.add(String.valueOf(
                                        theJobs.get(jx)[0]) + ":" + t2.getClass()
                                        .getSimpleName()); } catch (Throwable ignored) {}
                            }
                        }
                    }, "bolt-filters-" + t);
                    pool[t].setDaemon(true);
                    pool[t].start();
                }
                for (Thread w : pool) {
                    try { w.join(); } catch (Throwable ignored) {}
                }
                // v1.4.37-beta117 (P1.3) — the abort: the sequential path
                // (lanes == 1) has always let a list's parse throw ride to
                // the outer catch; the parallel path now answers the same
                // law instead of publishing the crippled build.
                if (!laneDied.isEmpty()) {
                    throw new IllegalStateException("parse lane died "
                            + laneDied + " — the running build keeps serving");
                }
                // the sequential merge — the exact list order, the exact
                // containers a sequential parse would have built
                for (int jx = 0; jx < frags.length; jx++) {
                    FilterEngine sc = frags[jx];
                    if (sc != null) mergeFragment(sc);
                    // v1.4.37-beta87 — THE FRAGMENT RELEASE (the owner's
                    // "ultra bounded / mem sane" law): the slot drops its
                    // reference as each fragment folds — the merged-in
                    // containers ride the parent by REFERENCE and the
                    // hollow scratch is GC-eligible the moment its slot
                    // empties, instead of the whole fragment set staying
                    // pinned until the loop ends (the 677K-rule ultra
                    // build's merge peak).
                    frags[jx] = null;
                }
            } else {
                for (Object[] job : jobs) {
                    parse((String) job[0], (String) job[1]);
                }
            }
            // v1.4.37-beta72 (uBlock round) — the $badfilter prune (a no-op
            // when the pre-scan found no badfilter lines).
            pruneBadfilters(bb);
        }
    }

    /** v1.4.37-beta72 (uBlock round) — the canonical $badfilter key of a
     *  rule line: the @@ flag + the pattern + the option tokens sorted
     *  (option order is not significant; the badfilter token itself is
     *  dropped). Lowercased. */
    private static String canonRule(String raw) {
        try {
            String s = raw == null ? "" : raw.trim().toLowerCase(java.util.Locale.ROOT);
            boolean allow = s.startsWith("@@");
            if (allow) s = s.substring(2);
            String pat = s, opts = "";
            int d = s.indexOf('$');
            if (d > 0) { pat = s.substring(0, d); opts = s.substring(d + 1); }
            java.util.TreeSet<String> toks = new java.util.TreeSet<>();
            if (!opts.isEmpty()) {
                for (String o : opts.split(",")) {
                    String t = o.trim();
                    if (!t.isEmpty() && !t.equals("badfilter")) toks.add(t);
                }
            }
            // v1.4.37-beta103 (P1) — API-24-safe join (String.join is API 26+)
            StringBuilder j = new StringBuilder();
            for (String t : toks) {
                if (j.length() > 0) j.append(',');
                j.append(t);
            }
            return (allow ? "@@" : "") + pat + "$" + j;
        } catch (Throwable t) {
            return "";
        }
    }

    /** collect the badfilter keys from one list text (the pre-scan). */
    private void collectBadfilters(String text) {
        try {
            if (text == null || bb == null || text.indexOf("$badfilter") < 0) return;
            int n = text.length(), s = 0;
            while (s < n) {
                int e = text.indexOf('\n', s);
                if (e < 0) e = n;
                String line = text.substring(s, e).trim();
                s = e + 1;
                if (line.isEmpty() || line.charAt(0) == '!') continue;
                if (line.indexOf("$badfilter") < 0) continue;
                String key = canonRule(line);
                if (!key.isEmpty()) bb.badfilters.add(key);
            }
        } catch (Throwable ignored) {}
    }

    /** remove every parsed rule whose canon key matches a badfilter key. */
    private void pruneBadfilters(Build b) {
        try {
            if (b == null || b.badfilters.isEmpty()) return;
            pruneBucket(b.block, b.badfilters);
            pruneBucket(b.allow, b.badfilters);
            pruneBucket(b.popups, b.badfilters);
            pruneBucket(b.popupsAllow, b.badfilters);
            try {
                b.importantBlocks.removeIf(r -> r != null && r.canon != null
                        && b.badfilters.contains(r.canon));
                b.redirects.removeIf(r -> r != null && r.canon != null
                        && b.badfilters.contains(r.canon));
            } catch (Throwable ignored) {}
            try {
                acKeywords.removeIf(pr -> pr != null && pr.length > 1
                        && pr[1] instanceof NetRule
                        && ((NetRule) pr[1]).canon != null
                        && b.badfilters.contains(((NetRule) pr[1]).canon));
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
    }

    private static void pruneBucket(Buckets b, Set<String> bad) {
        try {
            if (b == null) return;
            int removed = 0;
            java.util.Iterator<Map.Entry<String, List<NetRule>>> it =
                    b.byHost.entrySet().iterator();
            while (it.hasNext()) {
                Map.Entry<String, List<NetRule>> e = it.next();
                List<NetRule> l = e.getValue();
                int before = l.size();
                l.removeIf(r -> r != null && r.canon != null && bad.contains(r.canon));
                removed += before - l.size();
                if (l.isEmpty()) it.remove();
            }
            int before = b.catchAll.size();
            b.catchAll.removeIf(r -> r != null && r.canon != null && bad.contains(r.canon));
            removed += before - b.catchAll.size();
            b.count = Math.max(0, b.count - removed);
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta62 — THE LIGHT-WAVE JOB FILTER: a built-in joins the
     *  job list unless (a) this is WAVE 1 and its list text is a giant
     *  (> LIGHT_WAVE_MAX — wave 2's own full parse carries it) or (b) the
     *  text is null (nothing to parse — the old shape kept the null job
     *  and parse() no-oped it; dropping it saves the disk read on wave 1
     *  and changes nothing). The caller's own listEnabled gate stays the
     *  outer if (the pinned per-key builtinList(...) shapes ride the
     *  caller verbatim). */
    private static void addBuiltinJob(java.util.List<Object[]> jobs,
            boolean lightStage, String key, String text, String source) {
        try {
            if (lightStage) {
                if (text == null) return;
                // v1.4.37-beta67 (T4) — THE FAST LIGHT CORE: under the fast
                // preset the light stage carries the FOUR light legs (agmobile
                // included — the named ~480 ms core) and defers ONLY easylist
                // (the firstPaint wave); every other tier keeps the beta62
                // LIGHT_WAVE_MAX split byte-identical (frozen).
                // v1.4.37-beta87 — THE CORE WAVE (the owner's perf law: the
                // network gate ready before the first subresource, the ~65K
                // class): at every PROTECTION tier (balanced/strong/ultra/
                // custom) the light stage now also carries EASYLIST — wave 1
                // == the FAST_SET exactly (fast4 + easylist ≈ 70,737 net
                // rules + easylist's ~24K cosmetic selectors on the repo
                // fixtures — the display-ad core, the fast tier's own launch
                // class, live in the ~1 s-class parse). The monotonicity law
                // makes this free: FAST_SET ⊆ every tier, so the core rides
                // wherever the tier's effective set admits it; the tier's
                // remaining lists (ac at balanced/strong, ac+ep at
                // ultra — the beta88 shrink; the catalog rides nothing)
                // stay in wave 2 — ASYNC, off the main thread, never pacing
                // a navigation again (the beta86 5 s fullwait is RETIRED
                // with the same owner order). fast + ublock keep their own
                // byte-identical laws (the beta67/beta72 shapes).
                if ("low".equals(sPreset)) {
                    if ("easylist".equals(key)) return;
                } else if (!"ultra".equals(sPreset)
                        && text.length() > LIGHT_WAVE_MAX
                        && !"easylist".equals(key)
                        && !"agmobile".equals(key)) {
                    return;
                }
            }
            jobs.add(new Object[]{text, source});
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta33 (P7) — THE FRAGMENT MERGE: fold a scratch engine's
     *  containers into THIS build (the parallel list ladder's second
     *  half). Every container of the sequential parse has an exact merge
     *  here; the order-sensitive ones (the generic sheet's LinkedHashSet,
     *  the per-host rule lists, the catchAll lists, the proc/script
     *  globals) merge in the fragment's own insertion order, and the
     *  fragments themselves arrive in list order — the merged containers
     *  are byte-for-byte the sequential parse's. */
    private void mergeFragment(FilterEngine sc) {
        try {
            if (sc == null) return;
            Build o = sc.bb;
            if (o == null) {
                try { sc.acKeywords.clear(); } catch (Throwable ignored) {}
                return;
            }
            mergeBuckets(bb.block, o.block);
            mergeBuckets(bb.allow, o.allow);
            mergeBuckets(bb.popups, o.popups);
            mergeBuckets(bb.popupsAllow, o.popupsAllow);
            bb.badfilters.addAll(o.badfilters);
            bb.scriptExcGlobal.addAll(o.scriptExcGlobal);
            mergeArrLists(bb.scriptExcHost, o.scriptExcHost);
            bb.importantBlocks.addAll(o.importantBlocks);
            bb.redirects.addAll(o.redirects);
            bb.globalSelectors.addAll(o.globalSelectors);
            mergeStrLists(bb.hostSelectors, o.hostSelectors);
            mergeStrLists(bb.negSelectors, o.negSelectors);
            bb.scriptGlobal.addAll(o.scriptGlobal);
            mergeArrLists(bb.scriptHost, o.scriptHost);
            bb.cosmeticExcGlobal.addAll(o.cosmeticExcGlobal);
            mergeStrLists(bb.cosmeticExcHost, o.cosmeticExcHost);
            bb.elemhideHosts.addAll(o.elemhideHosts);
            bb.generichideHosts.addAll(o.generichideHosts);
            bb.specifichideHosts.addAll(o.specifichideHosts);
            bb.procGlobal.addAll(o.procGlobal);
            mergeArrLists(bb.procHost, o.procHost);
            try {
                for (Object[] pr : sc.acKeywords) {
                    acKeywords.add(pr);
                }
            } catch (Throwable ignored) {}
            // the scratch is garbage after the merge — drop its references
            sc.bb = null;
            sc.acKeywords.clear();
        } catch (Throwable ignored) {}
    }

    /** merge one rule bucket: the per-host lists concat (later-list rules
     *  append after earlier-list rules, exactly the sequential order) and
     *  the catchAll list appends; the count sums. */
    private static void mergeBuckets(Buckets into, Buckets from) {
        into.count += from.count;
        for (Map.Entry<String, List<NetRule>> e : from.byHost.entrySet()) {
            into.byHost.computeIfAbsent(e.getKey(), k -> new ArrayList<>()).addAll(e.getValue());
        }
        into.catchAll.addAll(from.catchAll);
    }

    /** merge Map<String, List<String>> containers (the host selectors,
     *  negSelectors, cosmetic exception hosts). */
    private static void mergeStrLists(Map<String, List<String>> into,
            Map<String, List<String>> from) {
        for (Map.Entry<String, List<String>> e : from.entrySet()) {
            into.computeIfAbsent(e.getKey(), k -> new ArrayList<>()).addAll(e.getValue());
        }
    }

    /** merge Map<String, List<String[]>> containers (the scriptlet and
     *  procedural per-host maps). */
    private static void mergeArrLists(Map<String, List<String[]>> into,
            Map<String, List<String[]>> from) {
        for (Map.Entry<String, List<String[]>> e : from.entrySet()) {
            into.computeIfAbsent(e.getKey(), k -> new ArrayList<>()).addAll(e.getValue());
        }
    }

    /** v1.4.37-beta21 (P2) — THE PER-KEY UPDATE GUARD for the bundled
     *  lists (the beta18 Peter-Lowe lesson, now on the bundled path too:
     *  Peter Lowe's live list is ~71 KB — the old blanket 100 KB guard
     *  would have rejected every update of it forever, the bundled asset
     *  winning while silently aging). A list whose live size is naturally
     *  under its guard keeps it there; the two EasyList giants keep the
     *  historic 100 KB floor. */
    public static long builtinGuard(String key) {
        switch (key) {
            case "peterlowe": return 40_000L;
            case "agmobile": return 300_000L;
            case "agurltrack": return 60_000L;
            case "hzpro": return 1_000_000L;
            case "agcookie": return 400_000L;
            // v1.4.37-beta31 (P5) — the AAK list's live size is ~72 KB —
            // the guard sits at 40 KB, UNDER it (the beta18 Peter-Lowe
            // lesson's exact shape: a blanket 100 KB guard would have
            // rejected this live list as an "error page" forever).
            case "antiafk": return 40_000L;
            default: return 100_000L;
        }
    }

    /** v1.4.31 — the text for a built-in list: the DOWNLOADED update (a
     *  previous "Update all" in Filter Lists) if it passes the per-key
     *  size guard, else the APK's bundled copy. A CDN error page must
     *  never blank the adblock. */
    private static String builtinList(Context c, Prefs p, String key) {
        try {
            java.io.File upd = new File(p.filtersDir(), "builtin_" + key + ".txt");
            if (upd.exists() && upd.length() > builtinGuard(key)) return Fx.readText(upd);
        } catch (Throwable ignored) {}
        return Fx.readAsset(c, "filters/" + key + ".txt");
    }

    /** where a built-in list update lands (filtersDir/builtin_<key>.txt). */
    /** v1.4.37-beta107 (P1.3) — EVICT the downloaded built-in lists (the
     *  re-derivable cache-class of the owner's storage law): the engine
     *  falls back to the BUNDLED ASSETS on the next read and the update
     *  job re-downloads on its next run (the `missing` leg). The user's
     *  own lists (custom_*, sitefix) are NEVER touched. Returns the freed
     *  bytes (measured, blocks). */
    public static long evictDownloadedLists(android.content.Context c) {
        long freed = 0L;
        try {
            Prefs p = Prefs.get(c);
            java.io.File dir = p.filtersDir();
            java.io.File[] fs = dir.listFiles();
            if (fs == null) return 0L;
            int n = 0;
            for (java.io.File f : fs) {
                String nm = f.getName();
                if (!f.isFile() || !nm.startsWith("builtin_") || !nm.endsWith(".txt")) continue;
                long b = com.bolt.browser.util.StorageTruth.nodeBytes(f);
                if (f.delete()) { freed += b; n++; }
            }
            if (n > 0) com.bolt.browser.util.Diag.log(c, "filters evict files=" + n
                    + " freedBytes=" + freed + " rederive=asset-then-update");
        } catch (Throwable ignored) {}
        return freed;
    }

    /** v1.4.37-beta107 (P1.3) — the downloaded lists' on-disk bytes (the
     *  8 MB idle cap's measure; the bundled assets are not on this disk). */
    public static long downloadedListsBytes(android.content.Context c) {
        long n = 0L;
        try {
            java.io.File[] fs = Prefs.get(c).filtersDir().listFiles();
            if (fs == null) return 0L;
            for (java.io.File f : fs) {
                String nm = f.getName();
                if (f.isFile() && nm.startsWith("builtin_") && nm.endsWith(".txt"))
                    n += com.bolt.browser.util.StorageTruth.nodeBytes(f);
            }
        } catch (Throwable ignored) {}
        return n;
    }

    /** v1.4.37-beta116 (P1, zai-B) — THE BUDGET LADDER'S FILTER RUNG: evict
     *  the downloaded builtin legs OLDEST-FIRST until needBytes are freed
     *  (or every leg is gone). The stalest updates are the least valuable;
     *  the bundled assets serve the moment a file is gone (never a coverage
     *  gap) and fetchMissingAsync refetches the missing legs in the
     *  background (one coalesced re-parse per the beta37 reload law). The
     *  user's own lists (custom_*, sitefix) are NEVER touched. Returns the
     *  freed bytes (measured, blocks). */
    public static long evictDownloadedListsOldestFirst(android.content.Context c, long needBytes) {
        long freed = 0L;
        try {
            if (needBytes <= 0L) return 0L;
            java.io.File[] fs = Prefs.get(c).filtersDir().listFiles();
            if (fs == null) return 0L;
            java.util.List<java.io.File> legs = new java.util.ArrayList<>();
            for (java.io.File f : fs) {
                String nm = f.getName();
                if (f.isFile() && nm.startsWith("builtin_") && nm.endsWith(".txt"))
                    legs.add(f);
            }
            if (legs.isEmpty()) return 0L;
            legs.sort((a, b) -> Long.compare(
                    a.lastModified(), b.lastModified()));
            int n = 0;
            for (java.io.File f : legs) {
                if (freed >= needBytes) break;
                long b = com.bolt.browser.util.StorageTruth.nodeBytes(f);
                if (f.delete()) { freed += b; n++; }
            }
            if (n > 0) com.bolt.browser.util.Diag.log(c, "filters evict oldestFirst files="
                    + n + " freedBytes=" + freed + " need=" + (needBytes / 1024) + "kb"
                    + " rederive=asset-then-fetch");
        } catch (Throwable ignored) {}
        return freed;
    }

    public static File builtinUpdateFile(Prefs p, String key) {
        return new File(p.filtersDir(), "builtin_" + key + ".txt");
    }

    /**
     * v1.4.37-beta18 (P5) — THE DOWNLOAD-ONLY CATALOG: {key, display
     * name, update URL, min-size guard (bytes)}. The Filter Lists screen
     * offers them default OFF; enabling one downloads it through the
     * built-in update path ("Update all" keeps them fresh). No bundled
     * asset — the APK size law stays untouched.
     */
    /**
     * v1.4.37-beta19 (P3) — THE CATALOG GROWS (the "still needs a lot more
     * work" round; every URL verified live 2026-12-11). The superadblocktest
     * coverage gap was mostly PATH-SHAPE rules (EasyList blocks
     * googlesyndication.com/pagead/ but the probe fetches the HOST ROOT —
     * only whole-host ||host^ lists cover every path) — these four add
     * exactly that: the full uBO filters family (the main list + the
     * mobile leg + the privacy leg) and AdGuard's mobile-optimized list
     * (the host-block-heavy style). Still DOWNLOAD-ONLY, still default
     * OFF (the beta18 law), still per-key guards — but the Shield sheet
     * (beta19 P3b) surfaces them one tap away.
     */
    /**
     * v1.4.37-beta20 (P1) — THE CATALOG VERDICT (the round's measured
     * coverage work). Live sizes + probe coverage measured 2026-12-11
     * against superadblocktest's actual probe script (482 hosts):
     *   Peter Lowe: 70,939 B live — the beta18 guard (100,000) REJECTED
     *     it as an "error page" on EVERY enable, flipping the switch back
     *     off (the maintainer's report: "Peter Lowe's doesn't turn on with
     *     the others being on"). Guard now 40,000. Alone: +53% of the
     *     probe hosts (the classic host-root list — exactly the shape
     *     the path-oriented EasyList rules cannot give).
     *   AdGuard Base (2_optimized): 2.9 MB live, +31.5% alone — the
     *     host-heavy engine backstop; guard 1,500,000.
     *   AdGuard Mobile Tracking (16_optimized): 237 KB live — the mobile
     *     tracker/OEM leg the big tracking list cannot ship on Android;
     *     guard 100,000.
     *   (uBO main/mobile/privacy/quick-fixes and AdGuard Mobile 11 keep
     *     their beta19 guards — all verified live today.)
     * Still DOWNLOAD-ONLY, still default OFF, still per-key guards.
     */
    public static final String[][] DOWNLOAD_CATALOG = {
            // v1.4.37-beta21 (P2) — peterlowe and adguardmobile LEFT the
            // catalog: both are BUNDLED now (default ON, asset-backed,
            // per-key update guards — see the DNS-GRADE BUNDLE note in
            // loadInner); their stored prefs keep the same keys so a
            // beta20-era enable/disable carries over untouched.
            { "ublockqf", "uBlock filters — Quick fixes",
                    "https://raw.githubusercontent.com/uBlockOrigin/uAssets/master/filters/quick-fixes.txt",
                    "10000" },
            { "ublockmain", "uBlock filters — main",
                    "https://raw.githubusercontent.com/uBlockOrigin/uAssets/master/filters/filters.txt",
                    "100000" },
            { "ublockmobile", "uBlock filters — Mobile",
                    "https://raw.githubusercontent.com/uBlockOrigin/uAssets/master/filters/filters-mobile.txt",
                    "8000" },
            { "ublockprivacy", "uBlock filters — Privacy",
                    "https://raw.githubusercontent.com/uBlockOrigin/uAssets/master/filters/privacy.txt",
                    "50000" },
            { "adguardbase", "AdGuard Base (optimized)",
                    "https://filters.adtidy.org/android/filters/2_optimized.txt",
                    "1500000" },
            // v1.4.37-beta21 (P2) — the catalog swap: "adguardmtrack"
            // pointed at filters.adtidy.org/android/filters/16 — that ID
            // is the AdGuard FRENCH filter, not "Mobile tracking" (the
            // beta19-era mislabel; it added exactly +1 probe host while
            // pretending to be the tracking leg). Its honest successors
            // are the BUNDLED agurltrack/hzpro (the URL-tracking and
            // DNS-grade families). The catalog's power tier becomes
            // HaGeZi Ultimate — measured 440/482 alone; the user who
            // wants the last mile enables it.
            { "hageziult", "HaGeZi Multi Ultimate (aggressive)",
                    "https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adblock/ultimate.txt",
                    "3000000" },
    };

    /** the catalog entry for a key (or null). */
    public static String[] catalogEntry(String key) {
        for (String[] e : DOWNLOAD_CATALOG) if (e[0].equals(key)) return e;
        return null;
    }

    /** the update URL of a catalog key (or the bundled lists' own homes
     *  — the v1.4.37-beta21 four carry theirs here; everything else keeps
     *  the easylist.to default for the legacy callers' shape). */
    public static String builtinUpdateUrl(String key) {
        String[] e = catalogEntry(key);
        if (e != null) return e[2];
        switch (key) {
            case "peterlowe":
                return "https://pgl.yoyo.org/adservers/serverlist.php?hostformat=adblockplus&showintro=0&mimetype=plaintext";
            case "agmobile":
                return "https://filters.adtidy.org/android/filters/11_optimized.txt";
            case "agurltrack":
                return "https://filters.adtidy.org/android/filters/17_optimized.txt";
            case "agcookie":
                return "https://filters.adtidy.org/android/filters/18_optimized.txt";
            case "hzpro":
                return "https://raw.githubusercontent.com/hagezi/dns-blocklists/main/adblock/pro.txt";
            // v1.4.37-beta31 (P5) — the anti-adblock killer's own home
            // (the EasyList authors' AAK list).
            case "antiafk":
                return "https://easylist-downloads.adblockplus.org/antiadblockfilters.txt";
            default:
                return "https://easylist.to/easylist/" + key + ".txt";
        }
    }

    /** a DOWNLOAD-ONLY slot's text: the downloaded file when it passes
     *  the per-key size guard, else nothing (no bundled fallback — an
     *  absent download is an OFF list, not a blanked engine). */
    private static String builtinDownload(Context c, Prefs p, String key, long minBytes) {
        try {
            java.io.File f = new File(p.filtersDir(), "builtin_" + key + ".txt");
            if (f.exists() && f.length() > minBytes) return Fx.readText(f);
        } catch (Throwable ignored) {}
        return "";
    }

    public int ruleCount() { return ruleCount; }

    /**
     * v1.4.37-beta19 (P3) — THE FAILED-REQUEST LAW (the superadblocktest
     * corpse: "it only blocked 3% ads"). THE CORPSE: every blocked request
     * answered with an EMPTY 200 stub — which SUCCEEDS from the page's
     * perspective: fetch() resolves, onload fires, the resource reads as
     * present-but-empty. A network-level blocker (uBO, Brave, desktop
     * extensions) FAILS the request — fetch() rejects, onerror fires —
     * and every live-probe test site (superadblocktest's no-cors host
     * probes, which count a RESOLVED fetch as "accessible") correctly
     * reads those failures as blocks. Bolt's empty stub meant the network
     * engine blocked the ad but the probe still saw "accessible" — hence
     * the 3% (the cosmetic family alone scored). THE LAW: a blocked
     * request now answers with a stream that throws IOException on first
     * read — the WebView loader fails the subresource with a network
     * error, byte-for-byte the signal a real blocker gives. The
     * $redirect= NEUTERED resources stay REAL responses by design (a
     * no-op script must SUCCEED — that is their purpose); the data
     * saver's empty image stays too (it is a traffic feature, not the
     * blocker). Shared by ALL THREE network surfaces: the main client,
     * the popup child, the media service.
     */
    /**
     * v1.4.37-beta23 (P1) — THE STALL RETIREMENT (the field corpses: "the
     * superadblock test lags a lot" + "since beta22 zai web chat does not
     * load and shows unavailable"). The 7-second stream stall existed ONLY
     * to out-wait a probe site's own AbortController — score theater on
     * top of the probe-bypass the net-guard already owned — while it held
     * a REAL Chromium worker thread per blocked request: a beacon-heavy
     * page (superadblocktest's ~482 probes, or any hypersensitive SPA
     * firing blocked analytics) starved the interceptor pool and dragged
     * the whole WebView, every tab included. THE LAW NOW — a block FAILS
     * INSTANTLY: the gzip poison + the throwing stream, no sleep, no
     * permits, no theater. Real subresources still fail with a network
     * error (the honest blocker signal); a bare no-cors fetch may resolve
     * at headers — the probe-methodology limit of every WebView-only
     * blocker, an honest engine honestly measured (the maintainer: "bypassing
     * the test for a high score is meaningless for me"). $redirect=
     * neutered resources stay REAL by design (a no-op script must
     * SUCCEED); the data saver's pixel stays too. Shared by ALL THREE
     * network surfaces: the main client, the popup child, the media
     * service.
     */
    public static android.webkit.WebResourceResponse blockedResponse() {
        return blockedResponse(null);
    }

    /**
     * THE BLOCKED RESPONSE — type-agnostic since beta23 (the stall was
     * type-aware; the honest block is not): a gzip-poisoned 200 whose
     * stream throws on first read. Typed and untyped requests fail
     * identically — ERR_CONTENT_DECODING_FAILED to the loader, instantly.
     */
    public static android.webkit.WebResourceResponse blockedResponse(Type type) {
        java.util.Map<String, String> hs = new java.util.HashMap<>();
        hs.put("Content-Encoding", "gzip");
        return new android.webkit.WebResourceResponse("text/plain", "utf-8",
                200, "OK", hs,
                new java.io.InputStream() {
                    @Override public int read() throws java.io.IOException {
                        throw new java.io.IOException("blocked");
                    }
                    @Override public int read(byte[] b, int off, int len)
                            throws java.io.IOException {
                        throw new java.io.IOException("blocked");
                    }
                    @Override public int available() throws java.io.IOException {
                        throw new java.io.IOException("blocked");
                    }
                });
    }


    // ------------------------------------------------------------------ parse

    private void parse(String text, String source) {
        if (text == null) return;
        // v1.4.37-beta62 — THE WEIGHT RECORD: the per-list network-rule
        // count (the bucket delta across THIS parse — a scratch engine
        // starts empty, the main-thread sequential path starts from
        // whatever earlier lists parsed, so a delta is the honest number
        // on both paths), the list bytes, the parse ms — the weight table
        // + the weight line + the Filter Lists rows read it.
        final long wRules0 = bb != null ? bb.block.count + bb.allow.count : 0L;
        final long wT0 = System.currentTimeMillis();
        // v1.4.37-beta28 (P1) — THE FAST LINE WALK: the old text.split("\n")
        // allocated a ~660k-entry String[] (plus the regex machinery) before
        // the first rule ever parsed — the index walk below slices the same
        // lines with zero intermediate arrays (identical segments minus the
        // trailing empty; trim handles \r).
        int n = text.length();
        int s = 0;
        while (s < n) {
            int e = text.indexOf('\n', s);
            if (e < 0) e = n;
            String line = text.substring(s, e);
            s = e + 1;
            try {
                line = line.trim();
                if (line.isEmpty() || line.charAt(0) == '!' || line.charAt(0) == '[') continue;
                // v1.3.80 — EXTENDED-CSS separators normalized BEFORE routing:
                // uBO's "domain#?#sel" (extended, procedural allowed) and the
                // extended exception "domain#@?#sel" became "domain##sel" /
                // "domain#@#sel" here. 291 live EasyList rules ride "#?#" —
                // and indexOf("##") inside "#?##card-list" (the selector
                // starts with #) handed parseCosmetic the domain part
                // "domain#?" — a host key that NEVER matches, so every one of
                // those rules was silently DEAD.
                int xq = line.indexOf("#@?#");
                if (xq >= 0) line = line.substring(0, xq) + "#@#" + line.substring(xq + 4);
                int qm = line.indexOf("#?#");
                if (qm >= 0) line = line.substring(0, qm) + "##" + line.substring(qm + 3);
                // v1.3.80 — cosmetic EXCEPTION lines ("domain#@#sel") first:
                // "#@#" does not contain "##", so before this check they fell
                // through to parseNetwork() as garbage. Also the old
                // startsWith("@@") guard never matched them (they start with
                // a domain) — the @@ prefix check was dead code for cosmetics.
                int exc = line.indexOf("#@#");
                if (exc >= 0) {
                    parseCosmeticException(line, exc);
                } else if (line.contains("##+js(") || line.contains("#%#//scriptlet(")) {
                    // v1.4.37-beta18 (P5) — uBO SCRIPTLETS route FIRST (the
                    // "+js(" body is not a selector; the cosmetic parser
                    // would have shipped it as dead CSS).
                    // v1.4.37-beta72 (uBlock round) — AdGuard's own
                    // "#%#//scriptlet(...)" syntax (the uBlock Quick Fixes
                    // list and AdGuard Base carry their anti-adblock fixes
                    // in this form, e.g. upfilesgo.com) routes here too.
                    parseScriptlet(line);
                } else if (line.contains("##")) {
                    parseCosmetic(line);
                } else {
                    parseNetwork(line);
                }
            } catch (Throwable ignored) {}
        }
        // v1.4.37-beta62 — the weight record lands AFTER the walk (the
        // bucket delta = this list's landed network rules).
        try {
            if (bb != null) {
                recordWeight(source, bb.block.count + bb.allow.count - wRules0,
                        text.length(), System.currentTimeMillis() - wT0);
            }
        } catch (Throwable ignored) {}
    }

    /** v1.3.80 — "domain,domain#@#selector": never hide selector on those
     *  domains. Negated (~domain) exception lines are skipped — they mean
     *  "everywhere except that domain", which a global exception over-applies
     *  (rarer than rare; safe direction is to skip). */
    private void parseCosmeticException(String line, int idx) {
        String domPart = line.substring(0, idx);
        String selector = line.substring(idx + 3).trim();
        // v1.4.37-beta72 (uBlock round) — THE SCRIPTLET EXCEPTION: the
        // #@#+js(…) form cancels matching +js rules (uBO semantics; the
        // exception rule's args are a prefix of the cancelled rule's).
        if (selector.startsWith("+js(")) {
            try {
                String body = selector.substring(4).trim();
                if (!body.endsWith(")")) return;
                body = body.substring(0, body.length() - 1);
                List<String> parts = new ArrayList<>();
                for (String sx : body.split(",")) parts.add(sx.trim());
                if (parts.isEmpty() || parts.get(0).isEmpty() || parts.size() > 8) return;
                String[] rule = parts.toArray(new String[0]);
                String[] doms = domPart.split(",");
                if (doms.length == 1 && doms[0].isEmpty()) {
                    bb.scriptExcGlobal.add(rule);
                    return;
                }
                for (String d : doms) {
                    d = d.trim().toLowerCase();
                    if (d.isEmpty() || d.startsWith("~")) continue;
                    bb.scriptExcHost.computeIfAbsent(d, k -> new ArrayList<>()).add(rule);
                }
            } catch (Throwable ignored) {}
            return;
        }
        // quote-safe since v1.3.80: cssInject() embeds CSS in a SINGLE-quoted
        // JS string and escapes \, ' and \n itself — double quotes are valid
        // CSS (the old contains(\"\") check silently dropped ~10% of EasyList
        // cosmetics, 2,512 live selectors, all attribute selectors)
        if (selector.isEmpty() || selector.contains("\\") || selector.length() > 400) return;
        String[] doms = domPart.split(",");
        if (doms.length == 1 && doms[0].isEmpty()) {
            bb.cosmeticExcGlobal.add(selector);
            return;
        }
        for (String d : doms) {
            d = d.trim().toLowerCase();
            if (d.isEmpty() || d.startsWith("~")) continue;
            bb.cosmeticExcHost.computeIfAbsent(d, k -> new ArrayList<>()).add(selector);
        }
    }

    /**
     * v1.4.37-beta18 (P5) — uBO SCRIPTLETS: "domain,domain##+js(name, arg,
     * …)" (an empty domain part = every site). THE BOUNDS (the uBO
     * discipline): the name + up to 7 args, each ≤ 200 chars, no
     * backslashes, no quotes-to-escape (the jsq escape handles the rest
     * at build time); ~domain parts skip (their "everywhere except"
     * shape over-applies). The runtime (SCRIPTLET_JS below) knows the
     * supported names — unknown names are dropped at BUILD time, never
     * shipped to the page.
     */
    private void parseScriptlet(String line) {
        try {
            int idx = line.indexOf("##+js(");
            int skip = 6;
            if (idx < 0) {
                // v1.4.37-beta72 (uBlock round) — AdGuard syntax
                // "domain#%#//scriptlet('name', 'arg', ...)".
                idx = line.indexOf("#%#//scriptlet(");
                skip = 15;
            }
            if (idx < 0) return;
            String domPart = line.substring(0, idx);
            String body = line.substring(idx + skip).trim();
            if (body.isEmpty() || !body.endsWith(")")) return;
            body = body.substring(0, body.length() - 1);
            // quote-aware comma split: AdGuard scriptlet args are quoted and
            // may carry regex backslashes; the old plain split + backslash
            // reject dropped every AdGuard scriptlet rule.
            List<String> parts = splitScriptletArgs(body);
            if (parts == null || parts.isEmpty()) return;
            String name = parts.get(0).toLowerCase();
            if (name.isEmpty() || !SCRIPTLET_KNOWN.contains(name)) return;
            for (String s : parts) {
                if (s.length() > 200) return;
            }
            if (parts.size() > 8) parts = new ArrayList<>(parts.subList(0, 8));
            String[] rule = parts.toArray(new String[0]);
            String[] doms = domPart.split(",");
            if (doms.length == 1 && doms[0].isEmpty()) {
                bb.scriptGlobal.add(rule);
                return;
            }
            for (String d : doms) {
                d = d.trim().toLowerCase();
                if (d.isEmpty() || d.startsWith("~")) continue;
                bb.scriptHost.computeIfAbsent(d, k -> new ArrayList<>()).add(rule);
            }
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta72 (uBlock round) — the quote-aware scriptlet arg splitter
     *  (AdGuard's "#%#//scriptlet('name', 'arg')” form). Keeps regex
     *  backslashes intact for x, strips the outer quotes, unescapes \' and
     *  \\ only. Returns null when a quote is left open. */
    private static List<String> splitScriptletArgs(String body) {
        List<String> parts = new ArrayList<>();
        StringBuilder cur = new StringBuilder();
        boolean q = false;
        for (int i = 0; i < body.length(); i++) {
            char c = body.charAt(i);
            if (q) {
                if (c == '\\' && i + 1 < body.length()) {
                    char nx = body.charAt(i + 1);
                    if (nx == '\'' || nx == '"' || nx == '\\') { cur.append(nx); i++; continue; }
                    cur.append(c);
                    continue;
                }
                if (c == '\'') { q = false; continue; }
                cur.append(c);
            } else if (c == '\'') {
                q = true;
            } else if (c == ',') {
                parts.add(cur.toString().trim());
                cur.setLength(0);
            } else {
                cur.append(c);
            }
        }
        if (q) return null;
        parts.add(cur.toString().trim());
        return parts;
    }

    private void parseCosmetic(String line) {
        int idx = indexOfSeparatorHash(line);
        // v1.4.37-beta31 (P5) — THE GENERIC-COSMETIC CORPSE (the field:
        // "the adblock engine scores 78 in adblock-tester.com"): the old
        // `idx <= 0` guard rejected the LEGAL empty-domain form — every
        // generic ##selector rule (13,630 in the live EasyList, 149 in
        // the AAK list) was silently dropped at parse since the public
        // birth, so the cosmetic sheet only ever carried host-scoped
        // rules and every generic ad shape (.adsbygoogle-box, the nag
        // walls, the banner classes) rode the page unhidden. THE FIX:
        // idx < 0 (not found) is the only dead shape; idx == 0 is the
        // generic form and the empty domPart below already routes it to
        // globalSelectors.
        if (idx < 0) return;
        String domPart = line.substring(0, idx);
        String selector = line.substring(idx + 2).trim();
        if (selector.isEmpty() || selector.length() > 400) return;
        // v1.4.37-beta18 (P5) — uBO HTML FILTERS ("##^…") are response-
        // body rewrites this engine cannot run (WebView hands us no body);
        // they are SKIPPED cleanly (before beta18 they fell into the
        // stylesheet as an invalid ^-selector rule).
        if (selector.charAt(0) == '^') return;
        // v1.3.80 — PROCEDURAL filters never enter the stylesheet:
        // :has-text(arg) becomes a bounded JS pass (see proceduralJs()); the
        // other procedural extensions (:style(, :remove(, :matches-attr(, …)
        // are unsupported here and a group rule with one invalid selector is
        // dropped by CSS wholesale — so any of those markers skips the line
        // instead of shipping a rule that silently kills its group.
        int ht = selector.indexOf(":has-text(");
        if (ht >= 0) {
            String base = selector.substring(0, ht).trim();
            // v1.3.80 — PAREN-MATCHED arg: args nest ("(Ad|Anúncio)") and
            // rules chain (:has-text(...):has(...)); lastIndexOf(')')
            // overshot and the validation ate the rule. Scanner below finds
            // the paren that actually closes the :has-text( group.
            int open = ht + 9;                    // position of '('
            int close = matchingParen(selector, open);
            if (close < 0) return;
            String arg = selector.substring(open + 1, close);
            // uBO allows /regex/ or literal; the literal approximation keeps
            // this tiny — strip the slashes, substring match, case-insensitive
            if (arg.startsWith("/") && arg.endsWith("/") && arg.length() > 1)
                arg = arg.substring(1, arg.length() - 1);
            if (base.isEmpty() || arg.isEmpty() || arg.length() > 200
                    || base.contains("\\") || base.contains("\"") || base.contains("'")
                    || arg.contains("\"") || arg.contains("'") || arg.contains("(")) return;
            String[] pair = { base, arg };
            String[] doms = domPart.split(",");
            if (doms.length == 1 && doms[0].isEmpty()) {
                bb.procGlobal.add(pair);
                return;
            }
            for (String d : doms) {
                d = d.trim().toLowerCase();
                if (d.isEmpty() || d.startsWith("~")) continue;
                bb.procHost.computeIfAbsent(d, k -> new ArrayList<>()).add(pair);
            }
            return;
        }
        if (PROC_UNSUPPORTED.matcher(selector).find()) return;
        // quote-safe since v1.3.80 (see parseCosmeticException): double quotes
        // are valid CSS and cssInject() escapes the rest — only a raw
        // backslash is unrecoverable
        if (selector.contains("\\")) return;
        String[] doms = domPart.split(",");
        if (doms.length == 1 && doms[0].isEmpty()) {
            bb.globalSelectors.add(selector);
            return;
        }
        for (String d : doms) {
            d = d.trim().toLowerCase();
            if (d.isEmpty()) continue;
            if (d.startsWith("~")) {
                bb.negSelectors.computeIfAbsent(d.substring(1), k -> new ArrayList<>()).add(selector);
            } else {
                bb.hostSelectors.computeIfAbsent(d, k -> new ArrayList<>()).add(selector);
            }
        }
    }

    /** v1.3.80 — procedural extensions this build does not run. Any hit
     *  skips the rule (it would be invalid CSS and kill its whole group).
     *  -abp-properties/-abp-has are ABP's legacy equivalents. */
    private static final Pattern PROC_UNSUPPORTED = Pattern.compile(
            ":(?:style|remove|remove-attr|remove-class|matches-attr|matches-prop|"
            + "matches-css|matches-path|min-text-length|others|upward|watch-attr|"
            + "subject|xpath|path|shadow|inject-script|-abp-properties|-abp-has)\\(");

    /** v1.3.80 — index of the ')' closing the '(' at open (depth-aware,
     *  backslash-escape aware), or -1. */
    private static int matchingParen(String s, int open) {
        int depth = 0;
        for (int i = open; i < s.length(); i++) {
            char ch = s.charAt(i);
            if (ch == '\\') { i++; continue; }
            if (ch == '(') depth++;
            else if (ch == ')') {
                depth--;
                if (depth == 0) return i;
            }
        }
        return -1;
    }

    /** find "##" but ignore "###sel" start (id selector) - actually domain##sel: the ## is followed by selector starting with # often. Use first "##" occurrence. */
    private int indexOfSeparatorHash(String line) {
        // "domain,domain##sel" - find first "##"
        return line.indexOf("##");
    }

    private void parseNetwork(String line) {
        final String origLine = line.trim();
        boolean isAllow = line.startsWith("@@");
        if (isAllow) line = line.substring(2);

        // options
        EnumSet<Type> types = EnumSet.noneOf(Type.class);
        EnumSet<Type> negTypes = null;   // v1.4.37-beta27 (P4): $~type
        Boolean thirdParty = null;
        List<String> domAllow = null, domDeny = null;
        // v1.4.37-beta72 (uBlock round) — $denyallow= / $to= locals
        String[] denyAllow = null;
        List<String> toAllow = null, toDeny = null;
        boolean skipRule = false;
        String redirectName = null;   // v1.4.37-beta18 (P5): the $redirect= resource
        boolean popupRule = false;     // v1.4.37-beta27 (P4): $popup — the popup-gate bucket
        boolean importantRule = false; // v1.4.37-beta27 (P4): $important — beats @@
        boolean allTypes = false;      // v1.4.37-beta27 (P4): $all — every type + popup
        int dollar = line.indexOf('$');
        String pattern = line;
        if (dollar > 0 && dollar < line.length() - 1) {
            pattern = line.substring(0, dollar);
            String opts = line.substring(dollar + 1).toLowerCase();
            for (String o : opts.split(",")) {
                o = o.trim();
                if (o.isEmpty()) continue;
                switch (o) {
                    case "script": case "worker": case "service-worker": case "websocket":
                        types.add(Type.SCRIPT); break;
                    // v1.4.37-beta72 (uBlock round) — the uBO/AdGuard aliases
                    // the strict-option law used to skip wholesale: $xhr,
                    // $doc, $frame, $empty (a plain block — our block shape).
                    case "xhr": types.add(Type.XHR); break;
                    case "doc": types.add(Type.DOCUMENT); break;
                    case "frame": types.add(Type.SUBDOC); break;
                    case "empty": break;
                    case "image": types.add(Type.IMAGE); break;
                    case "stylesheet": types.add(Type.STYLESHEET); break;
                    case "xmlhttprequest": case "fetch": types.add(Type.XHR); break;
                    case "subdocument": case "object-subrequest":
                        types.add(Type.SUBDOC); break;
                    case "font": types.add(Type.FONT); break;
                    case "media": types.add(Type.MEDIA); break;
                    case "ping": case "beacon": types.add(Type.XHR); break;
                    case "other": case "object": types.add(Type.OTHER); break;
                    case "document": types.add(Type.DOCUMENT); break;
                    // v1.4.37-beta27 (P4) — THE NEGATED TYPES: $~script and
                    // kin opt OUT of a type; the rule matches every type
                    // except the negated ones (ruleMatch consults the set).
                    // Honest coverage for the ~image/~stylesheet/~script
                    // family the strict-option law used to skip wholesale.
                    case "~script": case "~worker": case "~service-worker": case "~websocket":
                        if (negTypes == null) negTypes = EnumSet.noneOf(Type.class);
                        negTypes.add(Type.SCRIPT); break;
                    case "~image":
                        if (negTypes == null) negTypes = EnumSet.noneOf(Type.class);
                        negTypes.add(Type.IMAGE); break;
                    case "~stylesheet":
                        if (negTypes == null) negTypes = EnumSet.noneOf(Type.class);
                        negTypes.add(Type.STYLESHEET); break;
                    case "~xmlhttprequest": case "~fetch":
                        if (negTypes == null) negTypes = EnumSet.noneOf(Type.class);
                        negTypes.add(Type.XHR); break;
                    case "~subdocument": case "~object-subrequest":
                        if (negTypes == null) negTypes = EnumSet.noneOf(Type.class);
                        negTypes.add(Type.SUBDOC); break;
                    case "~font":
                        if (negTypes == null) negTypes = EnumSet.noneOf(Type.class);
                        negTypes.add(Type.FONT); break;
                    case "~media":
                        if (negTypes == null) negTypes = EnumSet.noneOf(Type.class);
                        negTypes.add(Type.MEDIA); break;
                    case "~ping": case "~beacon":
                        if (negTypes == null) negTypes = EnumSet.noneOf(Type.class);
                        negTypes.add(Type.XHR); break;
                    case "~other": case "~object":
                        if (negTypes == null) negTypes = EnumSet.noneOf(Type.class);
                        negTypes.add(Type.OTHER); break;
                    case "~document":
                        if (negTypes == null) negTypes = EnumSet.noneOf(Type.class);
                        negTypes.add(Type.DOCUMENT); break;
                    case "third-party": case "3p": thirdParty = true; break;
                    case "first-party": case "1p": thirdParty = false; break;
                    // v1.4.37-beta27 (P4) — THE STRICT-PARTY TRUTH: uBO's
                    // strict1p/strict3p differ from 1p/3p ONLY through
                    // CNAME un-cloaking (a request to a third-party-looking
                    // host that CNAME-resolves into the first party counts
                    // as 3p for 3p but 1p for strict3p). This engine judges
                    // by LITERAL hostnames — no DNS resolution in the hot
                    // path — so the two spellings are EXACTLY the same law
                    // here. Mapping them honestly un-skips every
                    // ||host^$strict3p rule in the live lists.
                    case "strict-third-party": case "strict3p": thirdParty = true; break;
                    case "strict-first-party": case "strict1p": thirdParty = false; break;
                    case "~third-party": case "~3p": thirdParty = false; break;
                    case "~first-party": case "~1p": thirdParty = true; break;
                    // v1.4.37-beta27 (P4) — THE POPUP LAW: $popup rules
                    // live in their OWN bucket, consulted only by the
                    // popup gate (a popup rule names a WINDOW, not a
                    // request — keeping it in the net path was the old
                    // over-blocking fallthrough). An @@ $popup exception
                    // is not supported — under-blocking stays the safe
                    // failure mode, so @@ popup rules skip.
                    case "popup":
                        // v1.4.37-beta72 (uBlock round) — @@ $popup is a REAL
                        // exception (popupsAllow bucket), never a skip.
                        popupRule = true;
                        break;
                    // v1.4.37-beta27 (P4) — $all = every type + popup
                    // (uBO law; the document half stays out of the net
                    // path — the never-block-navigations law). The rule
                    // joins BOTH the net buckets and the popup bucket.
                    case "all":
                        if (isAllow) { skipRule = true; }
                        else { allTypes = true; popupRule = true; }
                        break;
                    // v1.4.37-beta27 (P4) — $important: an important BLOCK
                    // beats @@ exceptions (uBO precedence); the negation is
                    // not supported and skips honestly.
                    case "important":
                        if (isAllow) { skipRule = true; }
                        else importantRule = true;
                        break;
                    case "match-case":
                        skipRule = true; break; // case-sensitive matching is not run here
                    // v1.3.80 — the cosmetic-opt-out options. These ride
                    // ALLOW rules ("@@||site^$generichide"): the site asked
                    // for no (generic) cosmetic filtering. Before v1.3.80 they
                    // were skipRule'd wholesale — the ask was ignored and
                    // generic selectors applied anyway (breakage on sites
                    // that opt out). The host is captured now (168 live rules
                    // in EasyList) and cssFor() honors it; the rule still
                    // never blocks network traffic (skipRule stays true).
                    case "elemhide":
                        if (isAllow) { String h = hostKeyOf(pattern);
                            if (h != null) bb.elemhideHosts.add(h); }
                        skipRule = true; break;
                    case "generichide": case "ghide":
                        if (isAllow) { String h = hostKeyOf(pattern);
                            if (h != null) bb.generichideHosts.add(h); }
                        skipRule = true; break;
                    case "specifichide": case "shide":
                        if (isAllow) { String h = hostKeyOf(pattern);
                            if (h != null) bb.specifichideHosts.add(h); }
                        skipRule = true; break;
                    default:
                        // v1.4.37-beta20 (P1) — THE SCOPE-TRUTH LAW (the
                        // AdGuard-Mobile corpse: "@@*$app=com.cinemark.mobile"
                        // — line 1585 of the live 11_optimized list — parsed
                        // as an allow rule with pattern * and NO scope, rode
                        // the catch-all bucket and ALLOWED EVERYTHING: with
                        // AdGuard Mobile enabled the engine blocked 0 of 482
                        // probe hosts, the whole adblock silently dead — the
                        // maintainer's 12% (cosmetic only). AdGuard's
                        // app-scoped/DNS/stealth/rewrite options name worlds a
                        // browser engine never lives in; a rule that names
                        // one is SKIPPED, never approximated:
                        //   $app= — other Android apps' traffic only;
                        //   $network/$dnstype/$dnsrewrite — the DNS server;
                        //   $stealth/$replace=/$permissions=/~ci — response
                        //     and header surgery we do not run;
                        //   $csp — CSP injection, never a network block;
                        //   $badfilter — NEGATES its twin rule upstream;
                        //     keeping it would ADD the block it exists to
                        //     remove (over-blocking); skipped entirely.
                        // v1.4.37-beta72 (uBlock round) — $denyallow= and
                        // $to= are implemented (fields below); $badfilter is
                        // collected by the pre-scan and pruned post-parse.
                        if (o.startsWith("denyallow=")) {
                            List<String> dl = new ArrayList<>();
                            for (String d : o.substring(10).split("\\|")) {
                                if (!d.isEmpty()) dl.add(d);
                            }
                            denyAllow = dl.toArray(new String[0]);
                            break;
                        }
                        if (o.startsWith("to=")) {
                            toAllow = new ArrayList<>(); toDeny = new ArrayList<>();
                            for (String d : o.substring(3).split("\\|")) {
                                if (d.startsWith("~")) toDeny.add(d.substring(1));
                                else if (!d.isEmpty()) toAllow.add(d);
                            }
                            break;
                        }
                        if (o.equals("badfilter")) { skipRule = true; break; }
                        if (o.startsWith("app=") || o.startsWith("extension=")
                                || o.equals("network") || o.startsWith("dnstype")
                                || o.startsWith("dnsrewrite") || o.startsWith("stealth")
                                || o.startsWith("replace=") || o.startsWith("csp")
                                // v1.4.37-beta21 (P2) — $removeparam joins
                                // the scope-truth law (the agurltrack corpse:
                                // "||github.com^$removeparam=email_token" is a
                                // URL TRANSFORM in uBO, never a block — the
                                // parser's unknown-option fallthrough kept
                                // the bare host pattern as a plain block, so
                                // the URL-tracking list silently blocked
                                // github.com and wikipedia.org whole-host).
                                // A transform we do not run is SKIPPED,
                                // never approximated as a block.
                                || o.startsWith("removeparam")
                                || o.startsWith("permissions=") || o.startsWith("badfilter")
                                || o.equals("~important") || o.startsWith("mp4")) {
                            skipRule = true; break;
                        }
                        // v1.4.37-beta18 (P5) — the $redirect= option (uBO
                        // semantics): the rule BLOCKS and answers with the
                        // NEUTERED resource (a no-op script / transparent
                        // pixel) instead of an empty stub — a site whose
                        // blocked script is load-bearing keeps working.
                        // redirect-rule= (the resource-only companion that
                        // needs a second rule to fire) is folded into the
                        // same behavior — our single-pass engine cannot
                        // express the two-rule dance.
                        if (o.startsWith("redirect=") || o.startsWith("redirect-rule=")) {
                            redirectName = normalizeRedirect(
                                    o.substring(o.indexOf('=') + 1));
                            break;
                        }
                        if (o.startsWith("domain=") || o.startsWith("from=")) {
                            int cut = o.indexOf('=') + 1;
                            domAllow = new ArrayList<>(); domDeny = new ArrayList<>();
                            for (String d : o.substring(cut).split("\\|")) {
                                if (d.startsWith("~")) domDeny.add(d.substring(1));
                                else if (!d.isEmpty()) domAllow.add(d);
                            }
                            break;   // a scoping enrichment, not a world name
                        }
                        // v1.4.37-beta26 (P1) — THE STRICT-OPTION TRUTH (the
                        // web-killer corpse, the third of its family). THE
                        // CORPSE: uBO's live privacy list line 1964 carries
                        // "*$strict3p,ipaddress=0.0.0.0,domain=~localhost|~127.
                        // 0.0.1|~[::1]|~0.0.0.0|~[::]|~local" — the
                        // 0-0-0-0-day localhost-API protection. uBO semantics:
                        // "block third-party requests that RESOLVE to
                        // 0.0.0.0, except on localhost pages". Bolt's parser
                        // IGNORED the two options it did not know (the old
                        // "unknown option: ignore, keep rule" law below) and
                        // kept the bare "*" pattern — compiled to a CATCH-ALL
                        // .* REGEX with a deny-only domain list: every
                        // request on every non-localhost page BLOCKED. The
                        // field read exactly that: "the new adblock now
                        // stops any search result from loading" — google.
                        // com, github.com, facebook.com, superadblocktest.
                        // com itself, every CONNECT refused by the tunnel
                        // once the engine finished parsing (fail-open kept
                        // the first seconds alive; every page after died
                        // with code=-1). The same fallthrough degraded
                        // AdGuard's "||bing.com^$cookie=ABDEF" (a cookie
                        // STRIP) into a whole-host bing.com block. THE LAW
                        // (uBO's own behavior, and the beta20 scope-truth
                        // law generalized): a rule naming a world Bolt
                        // cannot live in is SKIPPED, never approximated —
                        // an unknown option means the pattern's meaning is
                        // NOT what the pattern alone says. Under-blocking
                        // is the safe failure mode; over-blocking is the
                        // web-killer. ($strict3p/$ipaddress=/$cookie=/
                        // $removeheader=/$denyallow=/$header=/$method=/the
                        // ~type negations — all die here now.)
                        skipRule = true;
                }
            }
        }
        if (skipRule || pattern.isEmpty()) return;
        if (pattern.length() > 300) return;
        // v1.4.37-beta20 (P1) — THE ALLOW-ALL BLANKET GUARD: an @@ rule whose
        // pattern is a bare "*" (or "|*") names the WHOLE internet. No
        // list author means "allow everything everywhere" — those shapes
        // only ever ride app/DNS scopes the scope-truth law above already
        // dropped, or carry domain=/type scoping that the fields below
        // honor. A domain-scoped @@* SURVIVES (domAllow set); an UNSCOPED
        // bare-star allow dies here — the engine can never be allowed
        // blind by a single list line (the AdGuard-Mobile corpse's belt
        // and braces).
        if (isAllow && (domAllow == null || domAllow.isEmpty())) {
            String bare = pattern.replace("|", "").replace("^", "").trim();
            if (bare.isEmpty() || bare.equals("*")) return;
        }
        // v1.4.37-beta26 (P1) — THE BARE-STAR BLOCK GUARD (the strict-option
        // truth's belt and braces): a BLOCK rule whose pattern is a bare "*"
        // (or "|*", the anchor-dressed twin) names the WHOLE internet. With
        // no domain= allow-scoping it is never a real list rule — uBO
        // requires bare-star rules to carry the options that give the
        // pattern its meaning ($strict3p's ipaddress=, $denyallow=, a type
        // list…), and this engine's honest subset of those options is
        // exactly what the strict-option law above skips. The field corpse
        // rode one: even with every option KNOWN, a "*$3p,from=~localhost|…"
        // shape would still compile to a catch-all .* and kill every
        // third-party request on the non-localhost web. A bare-star block
        // WITH domAllow survives (the "*$script,3p,domain=site" family —
        // "block all scripts on these sites" is a real rule); a bare-star
        // block with deny-only or no scoping dies here, whatever its
        // options say. No single list line can ever block the whole web.
        if (!isAllow && (domAllow == null || domAllow.isEmpty())) {
            String bare = pattern.replace("|", "").replace("^", "").trim();
            if (bare.isEmpty() || bare.equals("*")) return;
        }

        NetRule r = new NetRule();
        r.types = types.isEmpty() ? null : types;
        r.negTypes = negTypes;   // v1.4.37-beta27 (P4): $~type opts OUT
        r.thirdParty = thirdParty;
        r.redirect = redirectName;   // null = a plain block
        r.important = importantRule && !isAllow;   // v1.4.37-beta27 (P4)
        if (domAllow != null) r.domAllow = domAllow.toArray(new String[0]);
        if (domDeny != null) r.domDeny = domDeny.toArray(new String[0]);
        r.denyAllow = denyAllow;
        if (toAllow != null) r.toAllow = toAllow.toArray(new String[0]);
        if (toDeny != null) r.toDeny = toDeny.toArray(new String[0]);
        // v1.4.37-beta72 (uBlock round) — the $badfilter canonical key: only
        // computed when the pre-scan found badfilter lines (zero cost in
        // the common no-badfilter case).
        try {
            if (bb != null && !bb.badfilters.isEmpty()) r.canon = canonRule(origLine);
        } catch (Throwable ignored) {}

        String hostKey = null;
        int hostLen = 0;               // v1.4.9: raw chars the host token spans in p
        String p = pattern;
        boolean anchoredStart = false, anchoredEnd = false;
        if (p.startsWith("||")) {
            p = p.substring(2);
            // domain token up to separator
            int i = 0;
            StringBuilder hb = new StringBuilder();
            while (i < p.length() && isHostChar(p.charAt(i))) { hb.append(p.charAt(i)); i++; }
            hostLen = i;
            if (hb.length() >= 2) hostKey = hb.toString().toLowerCase();
            anchoredStart = true; // host anchor
        } else if (p.startsWith("|")) {
            p = p.substring(1);
            anchoredStart = true;
        }
        if (p.endsWith("|")) {
            p = p.substring(0, p.length() - 1);
            anchoredEnd = true;
        }

        // v1.4.9 — THE PLAIN PATH. A rule needs a compiled Pattern only
        // when its body carries unbounded specials: a '*' wildcard, or
        // more '^' separators than the single one that may sit right
        // after a ||host. Everything else is a literal: EasyList's
        // '||host^rest' is host + ONE separator character + literal rest
        // — '^' is a single-character class, not a regex. Classification
        // is conservative: any doubt (a domain token whose lowercasing
        // is not length-preserving, exotic anchor mixes on host rules)
        // falls back to the regex path below, whose semantics are exactly
        // the pre-v1.4.9 engine's. The equivalence gate
        // (scripts/test_v149_perf.py) proves both paths decide
        // identically, rule by rule, over the full bundled lists.
        boolean noStar = p.indexOf('*') < 0;
        if (hostKey != null && !anchoredEnd && hostLen > 0
                && p.substring(0, hostLen).toLowerCase().length() == hostLen) {
            // the domain token lowercases 1:1 — slicing p at hostLen is safe
            if (noStar && p.indexOf('^') < 0) {
                r.plainKind = PLAIN_HOST;               // ||host, ||host/path…
                r.plain = p.toLowerCase();
            } else if (p.length() > hostLen && p.charAt(hostLen) == '^'
                    && p.indexOf('^', hostLen + 1) < 0
                    && p.indexOf('*', hostLen + 1) < 0) {
                r.plainKind = PLAIN_HOST_SEP;           // ||host^, ||host^rest
                r.plain = p.substring(0, hostLen).toLowerCase();
                r.plainRest = p.substring(hostLen + 1).toLowerCase();
            }
        } else if (hostKey == null && noStar && p.indexOf('^') < 0) {
            r.plainKind = anchoredStart
                    ? (anchoredEnd ? PLAIN_EQUALS : PLAIN_STARTS)
                    : (anchoredEnd ? PLAIN_ENDS : PLAIN_CONTAINS);
            r.plain = p.toLowerCase();
        }
        r.hostKey = hostKey;
        r.allow = isAllow;
        // v1.4.37-beta21 (P2) — THE HOST-DOMAIN STRING DEDUP: a
        // "||host^" rule (the DNS-blocklist shape — HaGeZi alone carries
        // 234,969 of them) stores the SAME text twice (hostKey + plain,
        // two fresh lowercased Strings). Sharing the one object saves
        // ~90 bytes per rule (~20 MB on the bundled set) with zero
        // behavior change — the fields were always equal.
        if (hostKey != null && r.plain != null
                && r.plain.length() == hostKey.length()
                && r.plain.contentEquals(hostKey)) {
            r.plain = hostKey;
        }

        if (r.plainKind == PLAIN_NONE) {
            StringBuilder rx = new StringBuilder();
            if (anchoredStart && hostKey != null) {
                rx.append("^(?:[a-z][a-z0-9+.-]*://)?(?:[a-z0-9-]+\\.)*");
            } else if (anchoredStart) {
                rx.append("^");
            }
            for (int i = 0; i < p.length(); i++) {
                char ch = p.charAt(i);
                if (ch == '*') rx.append(".*");
                else if (ch == '^') rx.append("(?:[^a-z0-9._%-]|$)");
                else rx.append(Pattern.quote(String.valueOf(ch)));
            }
            if (anchoredEnd) rx.append("$");
            try {
                r.regex = Pattern.compile(rx.toString(), Pattern.CASE_INSENSITIVE);
            } catch (Throwable e) {
                return;
            }
        }

        Buckets b = isAllow ? bb.allow : bb.block;
        // v1.4.37-beta27 (P4) — THE POPUP-ONLY LAW: a $popup rule (that is
        // not $all) NEVER joins the net buckets — it names a window, not
        // a request; the popup gate (popupBlocked) is its only consumer.
        // $all joins BOTH (every type + the popup shape, uBO law).
        if (popupRule && !allTypes) {
            // v1.4.37-beta72 (uBlock round) — @@ $popup rules ride their own
            // allow bucket (popupBlocked consults it first).
            Buckets pbd = isAllow ? bb.popupsAllow : bb.popups;
            pbd.count++;
            if (hostKey != null) {
                pbd.byHost.computeIfAbsent(hostKey, k -> new ArrayList<>()).add(r);
            } else if (r.plainKind != PLAIN_NONE) {
                acKeywords.add(new Object[]{r.plain, r});
            } else {
                String token = firstLiteralToken(p);
                if (token != null) acKeywords.add(new Object[]{token, r});
                else pbd.catchAll.add(r);
            }
            return;
        }
        b.count++;
        if (r.redirect != null && !isAllow) bb.redirects.add(r);
        // v1.4.37-beta27 (P4) — the important blocks ride the flat
        // precedence list too (blocked() consults it BEFORE the allow
        // bucket; the net buckets keep the rule as well — an important
        // rule matches in both places)
        if (r.important) bb.importantBlocks.add(r);
        r.popupOnly = popupRule && !allTypes;
        if (popupRule) {   // the $all half: the popup bucket too
            bb.popups.count++;
            if (hostKey != null) {
                bb.popups.byHost.computeIfAbsent(hostKey, k -> new ArrayList<>()).add(r);
            } else if (r.plainKind != PLAIN_NONE) {
                acKeywords.add(new Object[]{r.plain, r});
            } else {
                String token = firstLiteralToken(p);
                if (token != null) acKeywords.add(new Object[]{token, r});
                else bb.popups.catchAll.add(r);
            }
        }
        if (hostKey != null) {
            // host-anchored rules (plain and regex alike) live under their
            // host key — the match-time walk probes the request host and
            // each parent domain
            b.byHost.computeIfAbsent(hostKey, k -> new ArrayList<>()).add(r);
        } else if (r.plainKind != PLAIN_NONE) {
            acKeywords.add(new Object[]{r.plain, r});          // the literal body is the keyword
        } else {
            String token = firstLiteralToken(p);
            if (token != null) acKeywords.add(new Object[]{token, r});   // regex rule: literal token rides the automaton
            else b.catchAll.add(r);
        }
    }

    private static boolean isHostChar(char c) {
        return Character.isLetterOrDigit(c) || c == '.' || c == '-';
    }

    /** v1.4.37-beta72 (uBlock round) — host equals [d] or a subdomain of it. */
    private static boolean hostInDomain(String host, String d) {
        if (host == null || d == null || host.isEmpty() || d.isEmpty()) return false;
        return host.equals(d) || host.endsWith("." + d);
    }

    /** v1.3.80 — the host of a "||host^" pattern (for $elemhide-family
     *  exception hosts), or null when the pattern is not host-anchored. */
    private static String hostKeyOf(String pattern) {
        if (pattern == null || !pattern.startsWith("||")) return null;
        StringBuilder hb = new StringBuilder();
        int i = 2;
        while (i < pattern.length() && isHostChar(pattern.charAt(i))) {
            hb.append(pattern.charAt(i)); i++;
        }
        return hb.length() >= 2 ? hb.toString().toLowerCase() : null;
    }

    /** first literal run >= 2 chars usable as lookup token */
    private static String firstLiteralToken(String p) {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < p.length(); i++) {
            char c = p.charAt(i);
            if (Character.isLetterOrDigit(c) || c == '.' || c == '%' || c == '_' || c == '-') {
                sb.append(c);
                if (sb.length() >= 12) return sb.toString().toLowerCase();
            } else {
                if (sb.length() >= 2) return sb.toString().toLowerCase();
                sb.setLength(0);
            }
        }
        return sb.length() >= 2 ? sb.toString().toLowerCase() : null;
    }

    // ------------------------------------------------------------------ match

    /** convert android resource type string */
    public static Type typeOf(String rt) {
        if (rt == null) return Type.OTHER;
        switch (rt) {
            case "MAIN_FRAME": return Type.DOCUMENT;
            case "SUB_FRAME": case "IFRAME": return Type.SUBDOC;
            case "STYLESHEET": return Type.STYLESHEET;
            case "SCRIPT": return Type.SCRIPT;
            case "IMAGE": case "FAVICON": return Type.IMAGE;
            case "XMLHTTPREQUEST": return Type.XHR;
            case "FONT": return Type.FONT;
            case "MEDIA": case "AUDIO": case "VIDEO": return Type.MEDIA;
            case "SERVICE_WORKER": case "WORKER": case "SHARED_WORKER": return Type.SCRIPT;
            default: return Type.OTHER;
        }
    }

    /**
     * v1.4.37-beta21 (P1) — the URL-only twin of BrowserActivity's
     * inferType extension half (the net-guard bridge JsBridge.netAsk
     * calls it; the Accept header is invisible to a page-side wrapper,
     * and the probe-shaped no-cors fetches carry a star-star Accept
     * anyway — OTHER, exactly what this returns). The extension decisions are IDENTICAL
     * to the network layer's so a URL blocks in both layers or neither.
     */
    public static Type typeFromUrl(String url) {
        try {
            if (url == null) return Type.OTHER;
            String p = url;
            int q = p.indexOf('?'); if (q >= 0) p = p.substring(0, q);
            int h = p.indexOf('#'); if (h >= 0) p = p.substring(0, h);
            p = p.toLowerCase();
            if (p.endsWith(".js") || p.endsWith(".mjs")) return Type.SCRIPT;
            if (p.endsWith(".css")) return Type.STYLESHEET;
            if (p.endsWith(".png") || p.endsWith(".jpg") || p.endsWith(".jpeg")
                    || p.endsWith(".gif") || p.endsWith(".webp") || p.endsWith(".svg")
                    || p.endsWith(".ico") || p.endsWith(".bmp") || p.endsWith(".avif")) {
                return Type.IMAGE;
            }
            if (p.endsWith(".woff") || p.endsWith(".woff2") || p.endsWith(".ttf")
                    || p.endsWith(".otf") || p.endsWith(".eot")) return Type.FONT;
            if (p.endsWith(".mp4") || p.endsWith(".webm") || p.endsWith(".mp3")
                    || p.endsWith(".m4a") || p.endsWith(".aac") || p.endsWith(".ogg")
                    || p.endsWith(".wav") || p.endsWith(".m3u8") || p.endsWith(".ts")
                    || p.endsWith(".mov")) return Type.MEDIA;
        } catch (Throwable ignored) {}
        return Type.OTHER;
    }

    /** Main entry: should this request be blocked? */
    /**
     * v1.4.37-beta87 — THE CAPTCHA PASSTHROUGH (the field: "the captcha
     * still does not load even with the ad block off" on upfilesgo.com).
     *
     * THE MECHANISM (read from the live download pages, 2026-12-26): the
     * captcha step is Cloudflare Turnstile. EasyList/AdGuard carry an
     * `@@||challenges.cloudflare.com/turnstile/$script` exception and a
     * `@@||challenges.cloudflare.com^$generichide` one — exceptions exist
     * BECAUSE the lists also carry blocking rules for that host. The
     * tunnel asks the engine with Type.OTHER (it sees a CONNECT, not a
     * resource type), so a `$script` exception can never save it there:
     * the whole host is refused and the widget can never load. A captcha
     * host is infrastructure, not an ad: it is never blocked, whatever
     * list or type asks.
     */
    private static final String[] CAPTCHA_HOSTS = {
            "challenges.cloudflare.com", "hcaptcha.com", "recaptcha.net",
            // v1.4.37-beta90 — the other challenge providers
            "arkoselabs.com", "funcaptcha.com", "geetest.com", "geevisit.com",
            "captcha-delivery.com", "friendlycaptcha.com", "friendlycaptcha.eu",
            "mtcaptcha.com", "awswaf.com", "px-cdn.net", "perimeterx.net" };

    /** true for a captcha provider host (the wrapper and every child). */
    public static boolean isCaptchaHost(String host) {
        if (host == null || host.isEmpty()) return false;
        String h = host.toLowerCase(java.util.Locale.US);
        for (String c : CAPTCHA_HOSTS) {
            if (h.equals(c) || h.endsWith("." + c)) return true;
        }
        return false;
    }

    /** v1.4.37-beta117 (P1.2, zai-1) — THE CONSULT-WINDOW METER: the worst
     *  consult (ns) since the last "filters ready" line. The owner's beta116
     *  log read avgNs=5.8-9.0 ms while generations swapped (settled: ~0.5
     *  ms); this rides the ready line as consultMaxNs= so the next device
     *  log names the worst single request during each parse window — the
     *  honest unknown (site slowness vs consult cost) is settled by data.
     *  A racy max on purpose: a diagnostic, never a gate, never a lock on
     *  the request path. */
    private static volatile long consultMaxNs = 0L;

    public boolean blocked(String url, String pageHost, Type type, List<String> extraSiteRules) {
        final long n0 = System.nanoTime();
        try {
            final boolean hit = blockedInner(url, pageHost, type, extraSiteRules);
            // v1.4.37-beta119 (P2.2) — the safety net rides the ONE funnel
            // every consult path shares (blocked requests only; a host
            // lookup against ~50 names — never on the allow path)
            if (hit) noteEssentialBlock(url, pageHost, type, extraSiteRules);
            // v1.4.37-beta119 (P2.2, zai-A) — the whitelist line rides the same funnel
            if (hit) try { noteWhitelistedBlock(url, pageHost, type, extraSiteRules); }
            catch (Throwable ignored) {}
            return hit;
        } finally {
            final long d = System.nanoTime() - n0;
            if (d > consultMaxNs) consultMaxNs = d;
        }
    }

    private boolean blockedInner(String url, String pageHost, Type type, List<String> extraSiteRules) {
        if (!ready || url == null) return false;
        String u = url.toLowerCase();
        if (!u.startsWith("http:") && !u.startsWith("https:")) return false;
        if (type == Type.DOCUMENT) return false; // never block navigations here

        // per-site custom rules take priority
        if (extraSiteRules != null) {
            for (String rule : extraSiteRules) {
                if (rule == null || rule.isEmpty()) continue;
                boolean isAllow = rule.startsWith("@@");
                String pat = isAllow ? rule.substring(2) : rule;
                if (matchSimple(pat, u)) return !isAllow;
            }
        }

        String reqHost = Fx.hostOf(u);
        // v1.4.37-beta87 — a captcha host is never blocked (see isCaptchaHost).
        if (isCaptchaHost(reqHost)) return false;
        // v1.4.37-beta90 — reCAPTCHA / Cloudflare challenge paths
        if (ShieldCompat.isCaptchaPath(u)) return false;
        boolean third = pageHost != null && !pageHost.isEmpty()
                && !Fx.baseDomain(reqHost).equals(Fx.baseDomain(pageHost));

        // v1.4.37-beta27 (P4) — THE IMPORTANT PRECEDENCE (uBO law): a
        // $important BLOCK beats @@ exceptions. Consulted BEFORE the
        // allow bucket so an exception rule can never save an ad the
        // list author pinned with $important. The flat list is small
        // (important rules are rare) — no hot-path cost worth naming.
        if (!importantBlocks.isEmpty()) {
            for (NetRule r : importantBlocks) {
                if (ruleMatch(r, u, reqHost, pageHost, type, third)) return true;
            }
        }
        if (matchBucket(allow, u, reqHost, pageHost, type, third)) return false;
        // v1.4.9 — one AhoCorasick scan finds every generic candidate (the
        // literal bodies AND the regex rules' literal tokens); an allow hit
        // wins immediately, a block hit only stands when no allow rule hit
        AhoCorasick a = ac;
        if (a.size() > 0) {
            AcScan s = new AcScan(u, reqHost, pageHost, type, third);
            a.scan(u, s);
            if (s.allowHit) return false;
            if (s.blockHit) return true;
        }
        // v1.4.37-beta78 (T1) — THE ADNET REVERT: the beta76 engine leg is
        // RETIRED with the curated set (the over-block cut CONTENT —
        // usestoryteller.com IS cricinfo's stories widget, and the beta76
        // 'cricinfo beats Via' win was ARTIFICIAL because the stories did
        // not load — the b64 lesson repeated, the SEVENTH brain
        // self-correction). The standard lists' own verdict is the
        // engine's whole answer again.
        return matchBucket(block, u, reqHost, pageHost, type, third);
    }

    /**
     * v1.4.37-beta18 (P5) — THE VERDICT API (the uBO $redirect= round's
     * read side): the full judgment in ONE call.
     *   null  = allow (no block)
     *   ""    = plain block (the empty stub, today's answer)
     *   "js" / "txt" / "css" / "html" / "gif" / "png" / "mp3" / "mp4"
     *         = block + answer with that neutered resource
     * The decision reuses blocked()'s exact logic; ONLY blocked requests
     * pay the extra redirect walk (the small minority of requests), and
     * an @@ exception that beat the block beats the redirect too.
     */
    public String verdict(String url, String pageHost, Type type, List<String> extraSiteRules) {
        if (!blocked(url, pageHost, type, extraSiteRules)) return null;
        if (redirects.isEmpty()) return "";
        try {
            String u = url.toLowerCase();
            String reqHost = Fx.hostOf(u);
            boolean third = pageHost != null && !pageHost.isEmpty()
                    && !Fx.baseDomain(reqHost).equals(Fx.baseDomain(pageHost));
            for (NetRule r : redirects) {
                if (ruleMatch(r, u, reqHost, pageHost, type, third)) return r.redirect;
            }
        } catch (Throwable ignored) {}
        return "";
    }

    /** v1.4.37-beta79 (T3) — THE CONSULT FAST-PATH's engine-side
     *  pre-check: can this request host PROVABLY never match a block?
     *  The check re-runs the engine's OWN probe legs (the same legs
     *  blocked() consults), answering TRUE only when ALL of them miss:
     *  the AhoCorasick scan finds no generic keyword in the URL (a
     *  generic /path/ rule can match ANY host — the reason a host-only
     *  shortcut would be unsound), no catch-all regex matches, and no
     *  rule list sits at the host chain in the block bucket (the same
     *  byHost walk matchBucket probes). A possible-match answers FALSE
     *  and the caller falls through to the full verdict — the block
     *  decision NEVER changes, only the provably-clean request skips
     *  the app-side work (the allow bucket needs no consult: allow is
     *  the default verdict when nothing blocks; the $redirect family and
     *  $important both ride the same net surfaces this probe walks; the
     *  adult set + the owner's per-site rules are consulted by the
     *  caller BEFORE this check).
     *  Thread-safety: the same volatile-published containers the match
     *  path reads (no locks, no snapshot, no allocation beyond the
     *  scan's own sink). */
    public boolean fastAllow(String url, String reqHost, String pageHost,
                             Type type) {
        try {
            if (!ready || url == null || reqHost == null
                    || reqHost.isEmpty()) return false;
            String u = url.toLowerCase();
            if (!u.startsWith("http:") && !u.startsWith("https:")) return false;
            boolean third = pageHost != null && !pageHost.isEmpty()
                    && !Fx.baseDomain(reqHost).equals(Fx.baseDomain(pageHost));
            // 1. the generic keyword surface: the automaton scan
            AhoCorasick a = ac;
            if (a.size() > 0) {
                AcScan s = new AcScan(u, reqHost, pageHost, type, third);
                a.scan(u, s);
                if (s.blockHit) return false;   // a possible block -> the full verdict
                // an allow hit alone never blocks: allow is the default
            }
            // 2. the catch-all regex surface (the block bucket's own)
            for (NetRule r : block.catchAll) {
                if (ruleMatch(r, u, reqHost, pageHost, type, third)) {
                    return false;               // a possible block -> the full verdict
                }
            }
            // 3. the host chain in the block bucket (the same walk
            //    matchBucket probes; a rule MAY match given its own
            //    path/type/third-party gates -> fall through)
            String h = reqHost.toLowerCase();
            while (h != null && !h.isEmpty()) {
                if (block.byHost.containsKey(h)) return false;
                int dot = h.indexOf('.');
                h = dot > 0 ? h.substring(dot + 1) : null;
            }
            return true;   // provably clean: no surface holds a possible match
        } catch (Throwable t) {
            return false;  // any doubt -> the full verdict
        }
    }

    /**
     * v1.4.37-beta27 (P4) — THE POPUP GATE'S READ SIDE (the Daily-Star
     * popup-ads round). uBO semantics: a $popup rule matches the URL a
     * popup window is ABOUT TO OPEN, scoped by the OPENER host through
     * domain= (and by 1p/3p through the popup-vs-opener base-domain
     * relationship). Returns true when the popup must die BEFORE it
     * opens — no window, no tab, no prompt; the ad never renders. The
     * per-site custom rules keep their priority (the same law blocked()
     * honors). This NEVER blocks normal network traffic — the popup
     * bucket is this method's only consumer.
     */
    public boolean popupBlocked(String url, String openerHost, List<String> extraSiteRules) {
        if (!ready || url == null) return false;
        String u = url.toLowerCase();
        if (!u.startsWith("http:") && !u.startsWith("https:")) return false;
        // per-site custom rules take priority (the blocked() law)
        if (extraSiteRules != null) {
            for (String rule : extraSiteRules) {
                if (rule == null || rule.isEmpty()) continue;
                boolean isAllow = rule.startsWith("@@");
                String pat = isAllow ? rule.substring(2) : rule;
                if (matchSimple(pat, u)) return !isAllow;
            }
        }
        try {
            String reqHost = Fx.hostOf(u);
            boolean third = openerHost != null && !openerHost.isEmpty()
                    && !Fx.baseDomain(reqHost).equals(Fx.baseDomain(openerHost));
            // v1.4.37-beta72 (uBlock round) — an @@ $popup exception wins.
            if (matchBucket(popupsAllow, u, reqHost, openerHost, Type.OTHER, third)) return false;
            return matchBucket(popups, u, reqHost, openerHost, Type.OTHER, third);
        } catch (Throwable t) {
            return false;
        }
    }

    /**
     * v1.4.37-beta18 (P5) — the canonical REDIRECT RESOURCE table: a rule's
     * $redirect= name (any of uBO's spellings) maps to one of the eight
     * neutered kinds the request path serves (see BrowserActivity's
     * redirectResponse). An unknown name maps to null — the rule still
     * blocks, it just answers with the empty stub.
     */
    private static String normalizeRedirect(String raw) {
        if (raw == null || raw.isEmpty()) return null;
        String n = raw.trim().toLowerCase();
        // strip any priority suffix uBO carries ("noop.js:10")
        int colon = n.indexOf(':');
        if (colon > 0) n = n.substring(0, colon);
        switch (n) {
            case "noop.js": case "noopjs": case "noopscript": case "js":
                return "js";
            case "noop.txt": case "nooptext": case "noop-1s.txt":
                return "txt";
            case "noop.css": case "noopcss":
                return "css";
            case "noop.html": case "noophtml": case "noopframe": case "noopframes":
                return "html";
            case "1x1.gif": case "1x1-transparent.gif": case "transparent.gif":
            case "pixel.gif": case "blank.gif": case "gif":
                return "gif";
            case "1x1.png": case "2x2.png": case "32x32.png": case "blank.png":
            case "png":
                return "png";
            case "noop.mp3": case "noop-0.1s.mp3": case "noop-1s.mp3":
                return "mp3";
            case "noop.mp4": case "noop-1s.mp4": case "noop-2s.mp4":
                return "mp4";
            default:
                return null;
        }
    }

    /** simple substring/wildcard match for user rules */
    private boolean matchSimple(String pat, String url) {
        if (pat.startsWith("||")) {
            String d = pat.substring(2);
            int cut = 0;
            while (cut < d.length() && isHostChar(d.charAt(cut))) cut++;
            String host = d.substring(0, cut);
            String rest = d.substring(cut).replace("^", "/");
            String h = Fx.hostOf(url);
            return (h.equals(host) || h.endsWith("." + host))
                    && (rest.isEmpty() || url.contains(host + rest));
        }
        String p = pat;
        boolean endA = p.endsWith("|");
        if (endA) p = p.substring(0, p.length() - 1);
        boolean startA = p.startsWith("|");
        if (startA) p = p.substring(1);
        p = p.replace("^", "/");
        if (startA && endA) return url.equals(p);
        if (startA) return url.startsWith(p);
        if (endA) return url.endsWith(p);
        return url.contains(p);
    }

    private boolean matchBucket(Buckets b, String url, String reqHost, String pageHost,
                                Type type, boolean third) {
        // 1. host-anchored rules (plain and regex alike): probe the request
        //    host and each parent domain
        if (b.byHost.size() > 0 && !reqHost.isEmpty()) {
            String h = reqHost;
            while (h != null && !h.isEmpty()) {
                List<NetRule> rs = b.byHost.get(h);
                if (rs != null) {
                    for (NetRule r : rs) {
                        if (ruleMatch(r, url, reqHost, pageHost, type, third)) return true;
                    }
                }
                int dot = h.indexOf('.');
                h = dot > 0 ? h.substring(dot + 1) : null;
            }
        }
        // 2. catch-all: regex rules with no usable literal token
        for (NetRule r : b.catchAll) {
            if (ruleMatch(r, url, reqHost, pageHost, type, third)) return true;
        }
        return false;
    }

    private boolean ruleMatch(NetRule r, String url, String reqHost, String pageHost,
                              Type type, boolean third) {
        if (r.types != null) {
            if (type == Type.DOCUMENT) {
                if (!r.types.contains(Type.DOCUMENT)) return false;
            }
            // v1.4.37-beta21 (P1) — THE UNKNOWN-TYPE LAW (the probe round's
            // over-block corpse). The old bypass let ANY typed rule fire on
            // an OTHER (unknown-type) request — and EasyPrivacy's live line
            // 9511 "*$ping,third-party" (a perfectly honest uBO rule: block
            // third-party pings only) compiles to a CATCH-ALL .* regex with
            // types=[XHR], so it silently blocked EVERY third-party request
            // the caller could not type — every extension-less API, every
            // root-path URL, the whole probe corpus's "/" and "/robots.txt"
            // shapes (the fake 66%: zero-path hosts read 0 because the
            // corpse blocked every host's root). uBO semantics: a typed
            // rule matches its OWN type only; an untyped rule matches
            // everything; a $other-typed rule is the one typed rule that
            // opts into unknown requests (contains(OTHER) below keeps it).
            else if (!r.types.contains(type)) return false;
        }
        // v1.4.37-beta27 (P4) — the negated types: a request of a negated
        // type never matches ("$~script" = everything but scripts)
        if (r.negTypes != null && r.negTypes.contains(type)) return false;
        if (r.thirdParty != null && r.thirdParty != third) return false;
        // v1.4.37-beta72 (uBlock round) — $denyallow=: a request host listed
        // here is exempt from this block rule (uBO semantics).
        if (r.denyAllow != null) {
            for (String d : r.denyAllow) {
                if (hostInDomain(reqHost, d)) return false;
            }
        }
        // v1.4.37-beta72 (uBlock round) — $to=: request-host scoping.
        if (r.toAllow != null || r.toDeny != null) {
            boolean tok = r.toAllow == null || r.toAllow.length == 0;
            if (r.toAllow != null) {
                for (String d : r.toAllow) if (hostInDomain(reqHost, d)) { tok = true; break; }
            }
            if (tok && r.toDeny != null) {
                for (String d : r.toDeny) if (hostInDomain(reqHost, d)) return false;
            }
            if (!tok) return false;
        }
        if (r.domAllow != null || r.domDeny != null) {
            if (pageHost == null || pageHost.isEmpty()) return false;
            boolean ok = r.domAllow == null || r.domAllow.length == 0;
            if (r.domAllow != null) {
                for (String d : r.domAllow) {
                    if (pageHost.equals(d) || pageHost.endsWith("." + d)) { ok = true; break; }
                }
            }
            if (ok && r.domDeny != null) {
                for (String d : r.domDeny) {
                    if (pageHost.equals(d) || pageHost.endsWith("." + d)) return false;
                }
            }
            if (!ok) return false;
        }
        if (r.regex != null) {
            Matcher m = r.regex.matcher(url);
            return m.find();
        }
        return matchPlain(r, url, reqHost);
    }

    /** v1.4.9 — literal matching, decision-identical to the regex the
     *  pre-v1.4.9 engine compiled for the same rule (proven rule by rule
     *  over the full bundled lists by scripts/test_v149_perf.py). */
    private static boolean matchPlain(NetRule r, String url, String reqHost) {
        switch (r.plainKind) {
            case PLAIN_CONTAINS: return url.contains(r.plain);
            case PLAIN_STARTS:   return url.startsWith(r.plain);
            case PLAIN_ENDS:     return url.endsWith(r.plain);
            case PLAIN_EQUALS:   return url.equals(r.plain);
            case PLAIN_HOST: {
                int pos = hostPos(url, reqHost, r.hostKey);
                return pos >= 0 && url.regionMatches(pos, r.plain, 0, r.plain.length());
            }
            case PLAIN_HOST_SEP: {
                int pos = hostPos(url, reqHost, r.hostKey);
                if (pos < 0) return false;
                int dl = r.plain.length();
                if (!url.regionMatches(pos, r.plain, 0, dl)) return false;
                int e = pos + dl;
                if (e >= url.length()) return r.plainRest.isEmpty();
                if (!isSepChar(url.charAt(e))) return false;
                return r.plainRest.isEmpty()
                        || url.regionMatches(e + 1, r.plainRest, 0, r.plainRest.length());
            }
            default: return false;
        }
    }

    /** v1.4.9 — where hostKey starts inside the URL's real host: the host
     *  begins right after the scheme, and hostKey must land on a label
     *  boundary (start of the host or right after a dot). That is exactly
     *  the ground the old regex's "^(scheme)?(subdomain\.)*host" prefix
     *  could cover — userinfo ("https://user@host/") broke the old prefix
     *  (the label class cannot eat '@') and a no-dot string suffix
     *  ("x" + host) was never a label boundary, so neither may match here
     *  either. The bucket walk already proved reqHost ends with hostKey.
     *  -1 only in degenerate cases. */
    private static int hostPos(String url, String reqHost, String hostKey) {
        if (reqHost == null || reqHost.isEmpty() || hostKey == null) return -1;
        int a = url.indexOf("://");
        int from = a < 0 ? 0 : a + 3;
        int end = url.length();
        for (int i = from; i < url.length(); i++) {
            char c = url.charAt(i);
            if (c == '/' || c == '?' || c == '#') { end = i; break; }
        }
        int at = url.indexOf('@', from);
        if (at >= 0 && at < end) return -1;   // userinfo: outside the old prefix's reach
        if (!url.regionMatches(from, reqHost, 0, reqHost.length())
                || from + reqHost.length() > end) return -1;
        int pos = from + reqHost.length() - hostKey.length();
        if (pos < from || (pos > from && url.charAt(pos - 1) != '.')) return -1;
        return pos;
    }

    /** v1.4.9 — the EasyList '^' separator: any character that is not
     *  [a-z0-9._%-] (the end of the string is handled by the caller) —
     *  exactly the character class the old engine compiled, ASCII
     *  case-insensitivity included. */
    private static boolean isSepChar(char c) {
        boolean alnum = (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z')
                || (c >= '0' && c <= '9');
        return !alnum && c != '.' && c != '_' && c != '%' && c != '-';
    }

    /** v1.4.9 — the per-request automaton sink: evaluates each candidate
     *  as the scan finds it; an allow hit ends the whole scan early
     *  (@@ exceptions win, nothing after them matters). */
    private final class AcScan implements AhoCorasick.Sink {
        private final String url, reqHost, pageHost;
        private final Type type;
        private final boolean third;
        private boolean blockHit, allowHit;

        AcScan(String url, String reqHost, String pageHost, Type type, boolean third) {
            this.url = url; this.reqHost = reqHost; this.pageHost = pageHost;
            this.type = type; this.third = third;
        }

        @Override public boolean accept(Object payload) {
            NetRule r = (NetRule) payload;
            // v1.4.37-beta27 (P4) — popup-only rules never fire on request
            // scans (the popup gate owns them)
            if (r.popupOnly) return true;
            if (ruleMatch(r, url, reqHost, pageHost, type, third)) {
                if (r.allow) { allowHit = true; return false; }
                blockHit = true;
            }
            return true;
        }
    }

    // ------------------------------------------------------------------ cosmetic

    /**
     * v1.4.37-beta96 — old picker builds stored generated numeric IDs verbatim
     * (for example ad-bannertop-904433). Those IDs are re-minted on reload,
     * so the saved rule remained present but matched nothing. Preserve the
     * stable ID prefix/suffix as attribute selectors when a long numeric
     * segment identifies a generated ID; ordinary IDs remain exact.
     */
    public static String stableZapSelector(String selector) {
        if (selector == null || selector.isEmpty()) return selector;
        try {
            Matcher m = Pattern.compile(
                    "#([A-Za-z_][A-Za-z0-9_-]*?[-_])\\d{5,}([_-][A-Za-z_][A-Za-z0-9_-]*)?")
                    .matcher(selector);
            StringBuffer out = new StringBuffer();
            while (m.find()) {
                String replacement = "[id^=\"" + m.group(1) + "\"]";
                if (m.group(2) != null)
                    replacement += "[id$=\"" + m.group(2) + "\"]";
                m.appendReplacement(out, Matcher.quoteReplacement(replacement));
            }
            m.appendTail(out);
            return out.toString();
        } catch (Throwable ignored) { return selector; }
    }

    /** CSS to inject for the given page host. listsOn: whether LIST-derived
     *  selectors run (the adblock on/off decision — see BrowserActivity
     *  adblockListsOn; the user's own site rules + zaps always run). */
    public String cssFor(String host, List<String> siteFilters, List<String> zaps,
                         boolean listsOn) {
        // v1.4.37-beta97 — THE USER-RULES-WHILE-COLD LAW: the user's own
        // per-site rules and element zaps must apply even when the list
        // engine is still warming (or carries zero list rules). Only the
        // LIST-derived selectors wait for ready.
        final boolean listsReady = ready;
        // v1.3.80 — the list-side cosmetic opt-outs, honored (see the $elemhide
        // family note in parseNetwork). The USER's own rules (siteFilters +
        // zaps) always survive: a site opting out of LIST cosmetic filtering
        // never overrides the user's explicit per-site rules.
        boolean elemhideAll = listsOn && listsReady && host != null && hostInSet(elemhideHosts, host);
        boolean noGeneric = elemhideAll || (listsOn && listsReady && host != null && hostInSet(generichideHosts, host));
        boolean noSpecific = elemhideAll || (listsOn && listsReady && host != null && hostInSet(specifichideHosts, host));
        StringBuilder sb = new StringBuilder();
        Set<String> all = new HashSet<>();
        if (!noSpecific && listsOn && listsReady && host != null && !host.isEmpty()) {
            collect(hostSelectors, host, all);
            Set<String> negs = new HashSet<>();
            collect(negSelectors, host, negs);
            all.removeAll(negs);
        }
        if (!noGeneric && listsOn && listsReady) {
            // v1.4.37-beta31 (P5) — THE GENERIC-SHEET BUDGET (the speed
            // law): the fixed parse now admits ~14k generic selectors
            // (~340 KB of CSS) — the whole set would ride EVERY page's
            // docstart payload and cost the low-end phone a real slice of
            // every load. THE BUDGET: the sheet keeps the generic
            // selectors in PARSE ORDER (a LinkedHashSet; antiafk parses
            // FIRST so the stealth leg always makes the cut) until the
            // generic half reaches ~96 KB — the head of EasyList's
            // generic section carries the most-common ad shapes (the
            // file's own historical ordering), and the host-scoped rules
            // above ride un-budgeted either way.
            // v1.4.37-beta62 — THE PERFORMANCE PROFILE'S BUDGET LEG (the
            // owner's explicit switch, OFF by default): the profile drops
            // the walk to ~32 KB (the antiafk head still makes the cut —
            // the parse-order law; a stealth leg cut by a budget would be
            // a dead list). The ADMITTED SELECTOR SET is the only thing the
            // profile moves — the walk itself (the order, the +48
            // accounting, the break law) is byte-identical in both modes.
            // v1.4.37-beta63 — THE PRESET'S BUDGET (the profile retired
            // INTO the preset; the walk byte-identical, only the bar
            // moves): fast = 0 (the generic sheet is OFF — site-specific
            // selectors only, the walk breaks at once); balanced = 32 KB;
            // strong/custom = 96 KB; ultra = uncapped (the whole generic
            // set — the everything tier).
            final int budget = presetSheetBudget(sPreset);
            int gen = 0;
            for (String s : globalSelectors) {
                if (gen >= budget) break;
                gen += s.length() + 48;   // + the injected rule body
                all.add(s);
            }
        }
        // v1.3.80 — cosmetic exceptions (#@#) retire list-derived selectors
        // for this host; global exceptions retire them everywhere. Applied
        // AFTER the negSelectors pass so both carve the same set.
        if (!all.isEmpty()) {
            Set<String> exc = new HashSet<>(cosmeticExcGlobal);
            if (host != null && !host.isEmpty()) collect(cosmeticExcHost, host, exc);
            all.removeAll(exc);
        }
        // per-site custom cosmetic rules (## selector) from site filters —
        // quote-safe since v1.3.80 (double quotes are valid CSS; cssInject
        // escapes the string)
        if (siteFilters != null) {
            for (String f : siteFilters) {
                if (f != null && f.contains("##")) {
                    String sel = f.substring(f.indexOf("##") + 2).trim();
                    if (!sel.isEmpty() && !sel.contains("\\")) all.add(sel);
                }
            }
        }
        if (zaps != null) for (String z : zaps) if (z != null && !z.isEmpty())
            all.add(stableZapSelector(z));
        // v1.4.37-beta62 — THE SHEET GROUPING (the cosmetic diet's big
        // lever): the SAME admitted selector set (the budget walk above is
        // byte-identical — no selector added, none dropped) now emits as
        // comma-GROUPED rules — chunks of GROUP_CHUNK selectors share ONE
        // `{display:none!important;visibility:hidden!important;}` body
        // instead of carrying their own 49-byte copy each. ~1.7k selectors
        // x 48 saved bytes ≈ 81 KB: the ~96 KB sheet text drops to ~38 KB
        // (the SAME selectors, ~40% of the bytes — the docstart payload's
        // dominant half, parsed+executed per NEW document on the renderer
        // main thread). A selector that fails the cheap selectorSane() walk
        // rides ALONE in its own single rule — the v1.3.80 group-kill law
        // (one invalid selector kills its whole rule in CSS) is honored:
        // a suspect selector can only kill itself, never a chunk; a valid
        // selector is valid alone AND inside a comma group (CSS grammar:
        // the selector-list splits outside quotes/brackets, which the
        // sanity walk guarantees balanced).
        // v1.4.37-beta82 — THE GROUP-KILL GUARD (the field: "adblock scores
        // dropped"): a comma group dies WHOLE in CSS when one selector is
        // invalid, and the sanity walk above only checks balance — a
        // selector carrying a pseudo the renderer does not know
        // (`:matches(`, `:contains(`, an unpinned vendor pseudo) still
        // passed and silently took 31 good selectors with it. Every
        // selector whose pseudo names are ALL on the known-valid list may
        // group; anything else rides ALONE (its own rule can only kill
        // itself — the pre-grouping behaviour, now restored for exactly
        // the selectors that caused the loss).
        java.util.List<String> chunk = new ArrayList<>();
        int alone = 0, grouped = 0;
        for (String s : all) {
            if (!selectorSane(s) || !pseudoGroupSafe(s)) {
                sb.append(s).append(RULE_BODY);
                alone++;
                continue;
            }
            chunk.add(s);
            grouped++;
            if (chunk.size() >= GROUP_CHUNK) {
                emitGroup(sb, chunk);
                chunk.clear();
            }
        }
        if (!chunk.isEmpty()) emitGroup(sb, chunk);
        // v1.4.37-beta82 — THE SHEET CENSUS (the score's read-back): the
        // next cosmetic docstart line names how many selectors grouped and
        // how many had to ride alone, so a hidden-element loss is visible
        // in the same log slice as the score.
        try { LAST_SHEET_STATS = new int[]{grouped, alone, sb.length()}; }
        catch (Throwable ignored) {}
        return sb.toString();
    }

    /** the injected rule body (byte-identical to the pre-beta62 emitter —
     *  the grouping shares it, the lone selectors keep it). */
    private static final String RULE_BODY =
            "{display:none!important;visibility:hidden!important;}\n";

    /** the comma-group chunk size (one body per 32 selectors — the
     *  group-kill blast radius cap when a pathological selector sneaks
     *  past the sanity walk). */
    private static final int GROUP_CHUNK = 32;

    /** v1.4.37-beta82 — the last cssFor() census: {grouped, alone, bytes}. */
    public static volatile int[] LAST_SHEET_STATS = new int[]{0, 0, 0};

    /** v1.4.37-beta62 — emit one comma-grouped rule: `sel1,...,sel32` +
     *  the shared body (never throws). */
    private static void emitGroup(StringBuilder sb, java.util.List<String> chunk) {
        try {
            for (int i = 0; i < chunk.size(); i++) {
                if (i > 0) sb.append(',');
                sb.append(chunk.get(i));
            }
            sb.append(RULE_BODY);
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta82 — the pseudo names a CSS engine is guaranteed to
     *  parse (Chrome's stable set). A selector naming any other pseudo
     *  class rides alone. */
    private static final java.util.HashSet<String> SAFE_PSEUDO =
            new java.util.HashSet<>(java.util.Arrays.asList(
                    "hover", "active", "focus", "focus-within", "focus-visible",
                    "visited", "link", "any-link", "first-child", "last-child",
                    "first-of-type", "last-of-type", "only-child", "only-of-type",
                    "nth-child", "nth-last-child", "nth-of-type", "nth-last-of-type",
                    "not", "is", "where", "has", "empty", "checked", "disabled",
                    "enabled", "required", "optional", "target", "root", "before",
                    "after", "first-line", "first-letter", "selection", "placeholder",
                    "marker", "backdrop", "placeholder-shown", "default",
                    "indeterminate", "read-only", "read-write", "valid", "invalid",
                    "in-range", "out-of-range", "autofill"));

    /** v1.4.37-beta82 — true when every pseudo token in the selector is on
     *  {@link #SAFE_PSEUDO} (so the selector cannot kill its comma group).
     *  Cheap: one pass, no allocation; never throws. */
    private static boolean pseudoGroupSafe(String s) {
        try {
            int n = s.length();
            for (int i = 0; i < n; i++) {
                if (s.charAt(i) != ':') continue;
                int j = i + 1;
                boolean elem = false;
                if (j < n && s.charAt(j) == ':') { elem = true; j++; }
                int start = j;
                while (j < n) {
                    char c = s.charAt(j);
                    if ((c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z')
                            || (c >= '0' && c <= '9') || c == '-') j++;
                    else break;
                }
                if (j == start) return false;   // a bare ':' is not a selector
                String name = s.substring(start, j).toLowerCase(java.util.Locale.US);
                if (!SAFE_PSEUDO.contains(name)) return false;
                if (elem && !(name.equals("before") || name.equals("after")
                        || name.equals("first-line") || name.equals("first-letter")
                        || name.equals("selection") || name.equals("placeholder")
                        || name.equals("marker") || name.equals("backdrop")))
                    return false;
                i = j - 1;
            }
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.4.37-beta62 — THE CHEAP SELECTOR SANITY WALK (the group-kill
     *  law's guard): balanced quotes/parens/brackets/braces, no stray
     *  backslash, nothing that starts or ends with a combinator or a
     *  comma, non-empty. A selector that fails rides ALONE (its own rule
     *  — the exact pre-beta62 failure mode, an invalid selector only ever
     *  kills itself); a selector that passes is safe inside a chunk.
     * Deliberately CHEAP (no allocation, one pass) — it runs per emitted
     *  selector. */
    private static boolean selectorSane(String s) {
        try {
            if (s == null) return false;
            int n = s.length();
            if (n == 0 || n > 400) return false;
            int par = 0, brk = 0, brc = 0, dq = 0, sq = 0;
            for (int i = 0; i < n; i++) {
                char ch = s.charAt(i);
                if (ch == '\\') return false;
                if (ch == '(') par++;
                else if (ch == ')') par--;
                else if (ch == '[') brk++;
                else if (ch == ']') brk--;
                else if (ch == '{') brc++;
                else if (ch == '}') brc--;
                else if (ch == '"') dq++;
                else if (ch == '\'') sq++;
                if (par < 0 || brk < 0 || brc < 0) return false;
            }
            if (par != 0 || brk != 0 || brc != 0 || (dq & 1) != 0 || (sq & 1) != 0)
                return false;
            char first = s.charAt(0), last = s.charAt(n - 1);
            if (first == ',' || first == '>' || first == '+' || first == '~'
                    || last == ',' || last == '>' || last == '+' || last == '~')
                return false;
            return true;
        } catch (Throwable t) {
            return false;
        }
    }

    /** v1.3.80 — does this host have ANY cosmetic filtering to run (CSS or
     *  procedural)? Saves the caller from injecting empty payloads.
     *  v1.4.37-beta18 (P5): a scriptlet counts too. */
    public boolean anyCosmetic(String host) {
        return !cssFor(host, null, null, true).isEmpty()
                || !proceduralJs(host, null, true).isEmpty()
                || !scriptletJs(host, null, true).isEmpty();
    }

    /**
     * v1.4.37-beta18 (P5) — the uBO SCRIPTLET names this build RUNS (the
     * parser drops any "+js(" line whose name is not here — a list rule
     * that names an unimplemented scriptlet is skipped, never shipped as
     * a dead call). Canonical names + the common uBO aliases.
     */
    private static final java.util.HashSet<String> SCRIPTLET_KNOWN = new java.util.HashSet<>(
            java.util.Arrays.asList(
                    // constants + attributes + classes
                    "set-constant", "set", "set-attr", "remove-attr",
                    "remove-class", "add-class", "toggle-class",
                    // the abort family (anti-anti-adblock)
                    "aopr", "abort-on-property-read",
                    "aopw", "abort-on-property-write",
                    "acs", "abort-current-script", "abort-current-inline-script",
                    "acis",
                    // the defusers
                    "aeld", "addeventlistener-defuser", "prevent-addeventlistener",
                    "prevent-settimeout", "settimeout-defuser",
                    "prevent-setinterval", "setinterval-defuser",
                    "nofetch-if", "prevent-fetch",
                    "noeval", "noeval-if",
                    "nowebrtc",
                    "window.open-defuser", "nopop",
                    // the noop family
                    "noopfn", "noopfuncif",
                    // v1.4.37-beta72 (uBlock round) — THE FULL SCRIPTLET
                    // FAMILY: the uBO canonical names + aliases the live
                    // lists actually carry (the parse used to drop every
                    // rule whose name was not in the old short list).
                    "no-window-open-if", "nowoif", "prevent-window-open",
                    // v1.4.37-beta72 (uBlock round 2) — releases the UpFiles
                    // wait/countdown holds that gate the Free Download button.
                    "unhold-download",
                    // v1.4.37-beta75 — the time-warp leg (the page's own
                    // countdown chain runs fast; no attribute stripping).
                    "fast-forward", "speed-up-timers", "bolt-fast-forward",
                    "no-settimeout-if", "nostif",
                    "no-setinterval-if", "nosiif",
                    "no-requestanimationframe-if", "norafif",
                    "no-xhr-if", "prevent-xhr", "no-fetch-if",
                    // v1.4.37-beta72 (uBlock round) — AdGuard's own anti-adblock
                    // scriptlets (the uBlock Quick Fixes list uses them, e.g.
                    // upfilesgo.com's prevent-element-src-loading).
                    "prevent-element-src-loading",
                    "trusted-prevent-element-src-loading",
                    "prevent-eval-if",
                    "remove-cookie", "cookie-remover",
                    "set-cookie", "set-cookie-reload", "trusted-set-cookie",
                    "set-local-storage-item", "set-session-storage-item",
                    "trusted-set-local-storage-item",
                    "href-sanitizer",
                    "json-prune", "json-prune-fetch-response",
                    "json-prune-xhr-response", "json-edit",
                    "json-edit-fetch-response", "json-edit-fetch-request",
                    "json-edit-xhr-response", "jsonl-edit-xhr-response",
                    "trusted-json-edit-fetch-response",
                    "trusted-json-edit-fetch-request",
                    "remove-node-text", "rmnt", "replace-node-text", "rpnt",
                    "trusted-replace-node-text",
                    "abort-on-stack-trace", "aost",
                    "nano-sib", "nano-stb", "nobab", "nofab",
                    "popads", "popads-dummy",
                    "disable-newtab-links", "prevent-innerhtml",
                    "refresh-defuser", "xml-prune", "xml-prune-fetch-response",
                    "trusted-set-constant", "trusted-set",
                    "trusted-set-attr", "trusted-prevent-dom-bypass",
                    "trusted-replace-argument", "trusted-replace-xhr-response",
                    "trusted-replace-outbound-text", "trusted-edit-inbound-object",
                    "trusted-rpfr", "trusted-create-html", "trusted-prevent-fetch",
                    "trusted-suppress-native-method",
                    "trusted-override-element-method", "proxy-apply-config" ));

    /**
     * v1.4.37-beta18 (P5) — the SCRIPTLET PAYLOAD for a host: uBO's
     * "##+js(...)" rules, collected like the CSS (host-scoped first,
     * the user's own per-site rules always, the LIST globals only when
     * the adblock is on). BOUNDS: 40 scriptlets per page, the runtime's
     * own DOM passes are time-boxed; the payload rides the SAME
     * document-start registration the cosmetic CSS rides (one script).
     * Empty string when nothing applies.
     */
    public String scriptletJs(String host, List<String> siteFilters, boolean listsOn) {
        // v1.4.37-beta97 — the user's own ##+js() rules keep running while
        // the list engine is cold; only the LIST half waits for ready.
        final boolean listsReady = ready;
        // v1.4.37-beta63 — THE PRESET'S SCRIPTLET GATE (the preset
        // round's own law): the LIST half of the payload is OFF under
        // fast (Via-class weight — the four light legs carry no +js()
        // families anyway, the gate is the belt); the USER's own
        // per-site rules always ride (sacred — the same split the
        // adblock on/off decision always made).
        final boolean sjOn = presetScriptlets(sPreset);
        List<String[]> rules = new ArrayList<>();
        if (listsOn && sjOn && listsReady && host != null && !host.isEmpty()) collectPairs(scriptHost, host, rules);
        // user site rules first (explicit intent), then globals
        if (siteFilters != null) {
            for (String f : siteFilters) {
                if (f == null || !f.contains("##+js(")) continue;
                try {
                    int at = f.indexOf("##+js(");
                    String domPart = f.substring(0, at);
                    if (!domPart.isEmpty()) continue;   // per-site rules only here
                    String body = f.substring(at + 6).trim();
                    if (body.isEmpty() || !body.endsWith(")")) continue;
                    body = body.substring(0, body.length() - 1);
                    List<String> parts = new ArrayList<>();
                    for (String s : body.split(",")) parts.add(s.trim());
                    if (parts.isEmpty()) continue;
                    String name = parts.get(0).toLowerCase();
                    if (!SCRIPTLET_KNOWN.contains(name)) continue;
                    boolean bad = false;
                    for (String s : parts) if (s.length() > 200 || s.contains("\\")) { bad = true; break; }
                    if (bad || parts.size() > 8) continue;
                    rules.add(parts.toArray(new String[0]));
                } catch (Throwable ignored) {}
            }
        }
        if (listsOn && sjOn && listsReady) rules.addAll(scriptGlobal);
        // v1.4.37-beta72 (uBlock round) — the #@#+js exceptions cancel
        // matching list (and user) scriptlets for this host family.
        if (!rules.isEmpty()) {
            List<String[]> exc = new ArrayList<>();
            try {
                if (host != null && !host.isEmpty()) collectPairs(scriptExcHost, host, exc);
                exc.addAll(scriptExcGlobal);
            } catch (Throwable ignored) {}
            if (!exc.isEmpty()) {
                List<String[]> kept = new ArrayList<>();
                for (String[] r : rules) {
                    boolean dead = false;
                    for (String[] e : exc) {
                        if (e.length == 0 || r.length < e.length) continue;
                        boolean mm = true;
                        for (int k = 0; k < e.length; k++) {
                            if (!e[k].equalsIgnoreCase(r[k])) { mm = false; break; }
                        }
                        if (mm) { dead = true; break; }
                    }
                    if (!dead) kept.add(r);
                }
                rules = kept;
            }
        }
        if (rules.isEmpty()) return "";
        if (rules.size() > 40) rules = new ArrayList<>(rules.subList(0, 40));
        StringBuilder arr = new StringBuilder("[");
        for (String[] r : rules) {
            arr.append('[');
            for (int i = 0; i < r.length; i++) {
                if (i > 0) arr.append(',');
                arr.append('\'').append(jsq(r[i])).append('\'');
            }
            arr.append("],");
        }
        arr.setLength(arr.length() - 1);
        arr.append("]");
        return SCRIPTLET_JS_TEMPLATE.replace("__RULES__", arr.toString());
    }

    /**
     * v1.4.37-beta18 (P5) — the uBO scriptlet RUNTIME (document-start
     * safe): the property family (set-constant / aopr / aopw / the
     * defusers / the noops) applies immediately — BEFORE any page script
     * runs, the only moment they can work; the DOM family (attr/class)
     * runs at the ready event + a bounded 10 s observer. The
     * window.__boltSj guard makes re-registration a no-op. The value
     * normalizer speaks uBO's spellings (true/false/undefined/null/
     * ''/emptyObj/noopFunc/trueFunc/falseFunc/…).
     */
    private static final String SCRIPTLET_JS_TEMPLATE = """
(function(){try{
if(window.__boltSj)return;window.__boltSj=1;
var R=__RULES__;
function val(v){
 if(v==='true')return true;
 if(v==='false')return false;
 if(v==='undefined'||v==='')return undefined;
 if(v==='null')return null;
 if(v==='NaN')return NaN;
 if(v==='Infinity')return Infinity;
 if(v==='noopFunc')return function(){};
 if(v==='trueFunc')return function(){return true;};
 if(v==='falseFunc')return function(){return false;};
 if(v==='emptyArray'||v==='emptyArr')return [];
 if(v==='emptyObject'||v==='emptyObj')return {};
 if(v==='emptyString'||v==='emptyStr')return '';
 return v;
}
function walk(o,p){var a=p.split('.');for(var i=0;i<a.length-1;i++){if(o==null)return null;o=o[a[i]];}return[a,o,a[a.length-1]];}
// v1.4.37-beta119 (zai-A) — THE NATIVE CLOAK (uBO's proxyToStringFn): a
// wrapper the page can tell apart from the native method is an ad-block
// signal. Function.prototype.toString answers the NATIVE source for every
// function registered here, whichever way the page asks; every other
// function is handed to the native toString untouched. One cloak per
// document; the cloak's own toString reads native too.
function cloak(proxy,native){
 try{
  if(!window.__boltFtCloak){
   var ft=Function.prototype.toString,map=new WeakMap();
   var fts=new Proxy(ft,{apply:function(t,ta){var p=ta,n;for(;;){n=map.get(p);if(!n)break;p=n;}return ft.call(p);}});
   map.set(fts,ft);
   Function.prototype.toString=fts;
   window.__boltFtCloak=map;
  }
  window.__boltFtCloak.set(proxy,native);
 }catch(e){}
}
function walkC(p){try{var a=String(p||'').split('.');if(a.length&&(a[0]==='window'||a[0]==='globalThis'))a.shift();var o=window;for(var i=0;i<a.length-1;i++){if(o[a[i]]==null||(typeof o[a[i]]!=='object'&&typeof o[a[i]]!=='function')){try{o[a[i]]={};}catch(e){return null;}}o=o[a[i]];}return[a,o,a[a.length-1]];}catch(e){return null;}}
// v1.4.37-beta72 (uBlock round 2) — THE LATE-ASSIGNMENT SET-CONSTANT: a
// page that replaces an object after document-start (upfilesgo.com's
// /_v/s.js sets window.vhit = {...}) used to wipe the constant. The first
// missing chain link now gets an accessor that patches the final property
// on every assignment (uBO's own set-constant trap shape).
function setConst(p,v){
 try{
  var a=String(p||'').split('.');
  if(a.length&&(a[0]==='window'||a[0]==='globalThis'))a.shift();
  if(!a.length)return;
  var last=a.pop();
  function def(o,key){try{Object.defineProperty(o,key,{get:function(){return v;},set:function(){},configurable:true,enumerable:true});}catch(e){try{o[key]=v;}catch(e2){}}}
  // v1.4.37-beta73 — patch the FINAL key on the object that owns it. The
  // old walk descended into the final property too, so a later
  // window.vhit={detectAdblock:fn} left fn in place (upfilesgo wall).
  // v1.4.37-beta119 (zai-A) — uBO's trapChain, DONE RIGHT (the owner's
  // corpse: "the ultra adblock does not let YouTube load"). On a chain
  // DEEPER than one link below the trapped one the beta72 trap had two
  // defects, and AdGuard Base's YouTube rule carries exactly that shape
  // (set-constant ytcfg.data_.EXPERIMENT_FLAGS.web_streaming_watch false):
  // (1) it pinned the next-to-last key, not the final one, and (2) it
  // stored the deepest object it had walked into as the page's property —
  // so the page's own ytcfg object (set/get/d) was replaced by an empty
  // {} and every ytcfg.set() of the bootstrap died ("ytcfg.set is not a
  // function": 0 feed items, 0 search results, no player). THE LAW NOW,
  // the uBlock shape: the page ALWAYS gets back the object it assigned
  // (identity preserved); the walk continues inside THAT object; a link
  // the page has not built yet gets its own assignment trap; nothing is
  // fabricated before the page creates it; only the FINAL key is ever
  // pinned. A chain of one or two links (the upfilesgo shape) behaves
  // exactly as before.
  function pin(o,links){
   if(!links.length){def(o,last);return;}
   var key=links[0],cur=o[key];
   if(cur!=null&&(typeof cur==='object'||typeof cur==='function')){pin(cur,links.slice(1));return;}
   trap(o,key,links.slice(1));
  }
  function trap(o,key,rest){
   var stored=o[key];
   try{
    Object.defineProperty(o,key,{configurable:true,enumerable:true,
     get:function(){return stored;},
     set:function(x){stored=x;try{if(x!=null&&(typeof x==='object'||typeof x==='function'))pin(x,rest);}catch(e){}}
    });
   }catch(e){}
  }
  pin(window,a);
 }catch(e){}
}
// v1.4.37-beta72 (uBlock round 2) — timer pattern + delay (both must match
// when given; no args defuses every call, uBO/AdGuard semantics).
function tmL(p,d,f,ms){try{if(!p&&!d)return true;if(p&&!hit(p,String(f)))return false;if(d&&String(d)!==''&&Number(d)!==Number(ms))return false;return true;}catch(e){return false;}}
function rx(p){try{if(p&&p.length>1&&p.charAt(0)==='/'&&p.charAt(p.length-1)==='/')return new RegExp(p.slice(1,-1),'i');}catch(e){}return null;}
function hit(p,s){try{if(!p)return true;p=String(p);if(p.charAt(0)==='!'){return !hit(p.slice(1),s);}var r=rx(p);if(r)return r.test(String(s));return String(s).toLowerCase().indexOf(p.toLowerCase())>=0;}catch(e){return false;}}
var DOM=[];
for(var i=0;i<R.length;i++){
 var n=R[i][0],a1=R[i][1]||'',a2=R[i][2]||'',a3=R[i][3]||'';
 try{
  switch(n){
   case 'set-constant':case 'set':case 'trusted-set-constant':case 'trusted-set':{
    var scv=val(a2);
    if(a2==='noopFunc'&&/detectadblock$/i.test(String(a1||'')))scv=function(){return Promise.resolve(false);};
    setConst(a1,scv);
    break;}
   // v1.4.37-beta119 (zai-A) — trusted-prevent-dom-bypass gets uBO's REAL
   // semantics (the owner's corpse: "the ultra adblock does not let
   // YouTube load"). It used to share the abort-on-property-read arm, so
   // the two uBlock Quick Fixes rules for www.youtube.com — (Node.
   // prototype.appendChild, fetch) and (Node.prototype.appendChild,
   // Request) — turned the DOM's own appendChild into a getter that threw
   // "[Bolt]" on every read: no page could add a node (0 feed items, 0
   // search results, no <video>; web.facebook.com carries seventeen more
   // of these rules). uBO's scriptlet never aborts anything. It WRAPS the
   // named method so every call goes through untouched, and for an element
   // the call inserts that is an embedded context (iframe/frame/object
   // whose window is about:blank or the page's own origin) it hands that
   // context the PARENT's (scriptlet-patched) properties named by the
   // second argument — closing the "anonymous embedded context" bypass of
   // the fetch/XHR scriptlets without touching the DOM.
   case 'trusted-prevent-dom-bypass':{
    var w=walk(window,a1);if(!w||typeof w[1][w[2]]!=='function')break;
    (function(owner,key,native,targets){
     var chains=[];
     var parts=String(targets||'').split(' ');
     for(var i=0;i<parts.length;i++)if(parts[i]!=='')chains.push(parts[i]);
     function delegate(el){
      try{
       if(String(el.contentWindow)!=='[object Window]')return;
       var href=el.contentWindow.location.href;
       if(href!=='about:blank'&&href!==location.href)return;
       if(chains.length){
        for(var j=0;j<chains.length;j++){
         var me=window,it=el.contentWindow,c=chains[j],pos;
         for(;;){pos=c.indexOf('.');if(pos===-1)break;me=me[c.slice(0,pos)];it=it[c.slice(0,pos)];c=c.slice(pos+1);}
         it[c]=me[c];
        }
       }else{
        var real=el.contentWindow;
        Object.defineProperty(el,'contentWindow',{configurable:true,get:function(){try{void real.location.href;}catch(e){return real;}return window;}});
       }
      }catch(e){}
     }
     // the wrapper is a Proxy over the NATIVE method (name, length and
     // prototype stay the native's) and the native cloak below makes its
     // source read native too — a wrapper the page can tell apart is an
     // ad-block signal (YouTube's bootstrap answers it with a challenge)
     var proxy=new Proxy(native,{apply:function(t,thisArg,args){
      var elems=[],k,arg,desc,j;
      for(k=0;k<args.length;k++){
       arg=args[k];
       try{
        if(typeof HTMLElement!=='undefined'&&arg instanceof HTMLElement)elems.push(arg);
        else if(!(typeof DocumentFragment!=='undefined'&&arg instanceof DocumentFragment))continue;
        desc=arg.querySelectorAll('iframe,frame,object');
        for(j=0;j<desc.length;j++)elems.push(desc[j]);
       }catch(e){}
      }
      var r=Reflect.apply(native,thisArg,args);
      for(k=0;k<elems.length;k++)delegate(elems[k]);
      return r;
     }});
     cloak(proxy,native);
     try{
      var d=Object.getOwnPropertyDescriptor(owner,key);
      Object.defineProperty(owner,key,{value:proxy,writable:d?d.writable:true,configurable:true,enumerable:d?d.enumerable:true});
     }catch(e){try{owner[key]=proxy;}catch(e2){}}
    })(w[1],w[2],w[1][w[2]],a2);
    break;}
   case 'aopr':case 'abort-on-property-read':case 'aost':case 'abort-on-stack-trace':{
    var w=walk(window,a1);if(!w)break;
    try{Object.defineProperty(w[1],w[2],{get:function(){throw new Error('[Bolt]');},set:function(){},configurable:true});}catch(e){}
    break;}
   case 'aopw':case 'abort-on-property-write':{
    var w=walk(window,a1);if(!w)break;
    try{Object.defineProperty(w[1],w[2],{get:function(){return undefined;},set:function(){throw new Error('[Bolt]');},configurable:true});}catch(e){}
    break;}
   case 'acs':case 'abort-current-script':case 'abort-current-inline-script':case 'acis':{
    // v1.4.37-beta72 (uBlock round) — the two-arg form (property chain +
    // inline-script needle: abort-current-inline-script('document.addEventListener',
    // 'history.pushState')): wrap the named function and throw while the
    // running inline script's text carries the needle, aborting that script
    // (uBO's own semantics — the upfilesgo.com wall defuser).
    if(a2){
     try{
      var wa=walk(window,a1);
      if(wa&&wa[1]&&typeof wa[1][wa[2]]==='function'){
       var ofn=wa[1][wa[2]],ndl=String(a2).toLowerCase();
       wa[1][wa[2]]=function(){
        try{var cs=document.currentScript;var tx=(cs&&cs.text)?cs.text:'';if(tx.toLowerCase().indexOf(ndl)>=0)throw new Error('[Bolt]');}catch(e){if(e&&e.message==='[Bolt]')throw e;}
        return ofn.apply(this,arguments);
       };
      }
     }catch(e){}
     break;
    }
    // the pragmatic leg: neuter INLINE + injected scripts whose text
    // matches the needle, at write time + through the observer
    var nd=a1.toLowerCase();
    if(nd){
     try{
      var dw=document.write,dl=document.writeln;
      document.write=function(s){try{if(typeof s==='string'&&s.toLowerCase().indexOf(nd)>=0)return;}catch(e){}return dw.call(document,s);};
      document.writeln=function(s){try{if(typeof s==='string'&&s.toLowerCase().indexOf(nd)>=0)return;}catch(e){}return dl.call(document,s);};
     }catch(e){}
     DOM.push(function(){try{
      var ss=document.getElementsByTagName('script');
      for(var k=0;k<ss.length;k++){try{if((ss[k].text||'').toLowerCase().indexOf(nd)>=0)ss[k].text='';}catch(e){}}
     }catch(e){}});
    }
    break;}
   case 'aeld':case 'addeventlistener-defuser':case 'prevent-addeventlistener':{
    var ty=a1.toLowerCase(),nd2=(a2||'').toLowerCase();
    var oe=EventTarget.prototype.addEventListener;
    EventTarget.prototype.addEventListener=function(t,f,o){
     try{
      if((!ty||t===ty)&&(!nd2||(String(f)+'').toLowerCase().indexOf(nd2)>=0))return;
     }catch(e){}
     return oe.call(this,t,f,o);
    };
    break;}
   case 'prevent-settimeout':case 'settimeout-defuser':{
    var stp=a1,std=a2,ot=window.setTimeout;
    window.setTimeout=function(f,ms){
     try{if(tmL(stp,std,f,ms))return 0;}catch(e){}
     return ot.apply(window,arguments);
    };
    break;}
   case 'prevent-setinterval':case 'setinterval-defuser':{
    var sip=a1,sid=a2,oi=window.setInterval;
    window.setInterval=function(f,ms){
     try{if(tmL(sip,sid,f,ms))return 0;}catch(e){}
     return oi.apply(window,arguments);
    };
    break;}
   case 'unhold-download':{
    // v1.4.37-beta72/73 (uBlock round 2) — THE DOWNLOAD-WAIT RELEASE: the
    // UpFiles wait/countdown library holds the download button with
    // data-held-by / data-hold-guard / aria-disabled; a blocked ad script
    // never releases it and the countdown holds it for seconds. The
    // ZincDrive/zdrive gateway hides/disables its button behind a 40 s
    // .download-file-timer countdown. Strip the holds, zero the timer
    // text (the site's own 1 s tick then unlocks its button) and enable
    // the download buttons at ready + after late inserts.
    var unhold=function(){try{
      var ht=document.documentElement;if(ht)try{ht.removeAttribute('data-hold-guard');}catch(e){}
      var es=document.querySelectorAll('[data-wait-for],[data-countdown-seconds],[data-held-by],[data-busy-by],[data-label-by],[aria-disabled="true"]');
      for(var k=0;k<es.length;k++){try{var el=es[k];
        el.removeAttribute('data-held-by');el.removeAttribute('data-busy-by');el.removeAttribute('data-label-by');
        el.removeAttribute('data-wait-for');el.removeAttribute('data-countdown-seconds');
        try{if(el.hasAttribute('data-countdown'))el.setAttribute('data-countdown','0');}catch(e){}
        el.removeAttribute('aria-disabled');
        if(el.tagName==='BUTTON'||el.tagName==='INPUT')el.disabled=false;
      }catch(e){}}
      var bs=document.querySelectorAll('button[type="submit"][disabled],input[type="submit"][disabled]');
      for(var k=0;k<bs.length;k++){try{bs[k].disabled=false;bs[k].removeAttribute('aria-disabled');}catch(e){}}
      var ts=document.querySelectorAll('.download-file-timer span,.download-timer span,.countdown-timer span,[data-countdown-seconds] span');
      for(var k=0;k<ts.length;k++){try{ts[k].textContent='0';}catch(e){}}
      var zs=document.querySelectorAll('#down_1Form button,#down_2Form button,.download-section-box button,.download-option button,.download-option input[type="submit"]');
      for(var k=0;k<zs.length;k++){try{var zb=zs[k];zb.disabled=false;zb.removeAttribute('disabled');zb.removeAttribute('aria-disabled');zb.removeAttribute('style');}catch(e){}}
      var zt=document.querySelectorAll('.download-file-timer');
      for(var k=0;k<zt.length;k++){try{zt[k].style.display='none';}catch(e){}}
    }catch(e){}};
    unhold();DOM.push(unhold);
    try{setTimeout(unhold,200);setTimeout(unhold,800);setTimeout(unhold,2000);setTimeout(unhold,5000);}catch(e){}
    break;}
   case 'fast-forward':case 'speed-up-timers':case 'bolt-fast-forward':{
    // v1.4.37-beta75 — THE TIME-WARP LEG (the wait wall, done natively):
    // the download-wait countdown is the page's OWN setTimeout/setInterval
    // chain (5 s, 40 s, 45 s...). Instead of stripping attributes or
    // killing timers — both of which leave the page in a broken state and
    // were the captcha wall's root cause — every long delay runs 40 ms for
    // the first 120 s of the document. The page's own state machine ticks
    // to its unlocked state at once, the captcha stays functional and the
    // wait is simply gone. Short delays (<1 s) are untouched so ordinary
    // UI, polls and animations behave exactly as before.
    // v1.4.37-beta79 — THE CAPTCHA SAFETY BELT (the beta78 field: the
    // captcha still did not show). Warping EVERY long timer also warps the
    // captcha widget's own refresh/poll chain, so the challenge never
    // paints. The warp now: (a) runs only for the first 30 s and at most
    // 40 timers, (b) stops for good once a captcha frame/box exists,
    // (c) never warps a callback whose source names a captcha/verify.
    (function(){
     var t0=Date.now(),n=0,stop=0;
     var KEY=/captcha|recaptcha|hcaptcha|turnstile|challenge|verify|token/i;
     function inCaptcha(){
      try{return !!document.querySelector(
       'iframe[src*="captcha"],iframe[src*="challenge"],iframe[src*="turnstile"],'
       +'.g-recaptcha,.h-captcha,.cf-turnstile');}catch(e){return false;}
     }
     function warp(f,ms){try{
      ms=Number(ms);
      if(!isFinite(ms)||ms<1000)return ms;
      if(stop||n>=40||Date.now()-t0>30000)return ms;
      if(inCaptcha()){stop=1;return ms;}
      if(f&&typeof f==='string'&&KEY.test(f))return ms;
      n++;return 40;
     }catch(e){return ms;}}
     var ofs=window.setTimeout;
     if(ofs)window.setTimeout=function(f,ms){try{var a=Array.prototype.slice.call(arguments);a[1]=warp(f,ms);return ofs.apply(window,a);}catch(e){return ofs.apply(window,arguments);}};
     var ofi=window.setInterval;
     if(ofi)window.setInterval=function(f,ms){try{var a=Array.prototype.slice.call(arguments);a[1]=warp(f,ms);return ofi.apply(window,a);}catch(e){return ofi.apply(window,arguments);}};
    })();
    break;}
   case 'nofetch-if':case 'no-fetch-if':case 'prevent-fetch':case 'trusted-prevent-fetch':{
    // v1.4.37-beta72/73 (uBlock round) — the AdGuard prevent-fetch form:
    // a "mode:no-cors" pattern matches the fetch init's mode; a URL
    // pattern/regex matches the URL. A hit answers a synthetic empty
    // Response (never a rejection — a rejection is itself an adblock
    // signal: the upfilesgo.com detector and zdrive's adsbygoogle probe,
    // which calls fetch(new Request(url)) so the URL is u.url, not u).
         (function(p1,raw){
     var of=window.fetch;
     if(!of)return;
     window.fetch=function(u,o){
      try{
       var uu=(u&&typeof u==='object'&&u.url)?u.url:String(u||'');
       var mode=p1.indexOf('mode:')===0?p1.slice(5):null;
       var mo=(o&&o.mode)||(u&&typeof u==='object'&&u.mode)||'';
       var mm=mode?String(mo).toLowerCase()===mode:(!p1||hit(raw,uu));
       // v1.4.37-beta75 — THE SAME-ORIGIN TRUTH (the captcha corpse): a
       // mode-only fake answers EVERY no-cors call, and a file host's own
       // captcha/verify fetch is one of them — the server then never sees
       // the answer and reports "captcha wrong" forever. A pattern that
       // does not name a host never answers the site's own origin, and a
       // request that carries a body (a POST/verify) is never faked.
       if(mm&&!raw||mm&&raw.indexOf('mode:')===0){
        try{if(o&&o.method&&String(o.method).toUpperCase()!=='GET')mm=false;}catch(e){}
        try{var au=new URL(uu,location.href);if(au.origin===location.origin)mm=false;}catch(e){}
        // v1.4.37-beta79 — never fake a verification/captcha call and
        // never fake anything while a captcha widget is on the page.
        try{if(/captcha|recaptcha|hcaptcha|turnstile|challenge|verify|token/i.test(uu))mm=false;}catch(e){}
        try{if(document.querySelector('iframe[src*="captcha"],iframe[src*="challenge"],iframe[src*="turnstile"],.g-recaptcha,.h-captcha,.cf-turnstile'))mm=false;}catch(e){}
       }
       if(mm){
        try{return Promise.resolve(new Response('',{status:200,headers:{'Content-Type':'text/plain'}}));}catch(e){}
        return Promise.resolve({ok:true,status:200,type:'opaque',text:function(){return Promise.resolve('');},json:function(){return Promise.reject(new Error('x'));},arrayBuffer:function(){return Promise.resolve(new ArrayBuffer(0));}});
       }
      }catch(e){}
      return of.call(window,u,o);
     };
    })((a1||'').toLowerCase(),a1);
    break;}
   case 'prevent-element-src-loading':case 'trusted-prevent-element-src-loading':{
    // v1.4.37-beta72 (uBlock round) — AdGuard's element-src block: a
    // matching tag whose src matches the pattern/regex never gets the src.
    // Covers scripts created through createElement + the live DOM pass.
    var tg=(a1||'').slice(0,7).toLowerCase();
    try{
     var oct=document.createElement;
     document.createElement=function(t){var el=oct.apply(document,arguments);try{if(String(t).toLowerCase()===tg){var osa=el.setAttribute;el.setAttribute=function(nm,vu){try{if(String(nm).toLowerCase()==='src'&&hit(a2,String(vu)))return;}catch(e){}return osa.apply(this,arguments);};}}catch(e){}return el;};
    }catch(e){}
    try{
     if(tg==='script'&&window.HTMLScriptElement){var dsc=Object.getOwnPropertyDescriptor(HTMLScriptElement.prototype,'src');if(dsc&&dsc.set){Object.defineProperty(HTMLScriptElement.prototype,'src',{get:dsc.get,set:function(v){try{if(hit(a2,String(v)))return;}catch(e){}dsc.set.call(this,v);},configurable:true});}}
    }catch(e){}
    DOM.push(function(){try{var es=document.querySelectorAll(tg+'[src]');for(var k=0;k<es.length;k++){try{if(hit(a2,es[k].getAttribute('src')||''))es[k].removeAttribute('src');}catch(e){}}}catch(e){}});
    break;}
   case 'prevent-eval-if':{
    var nd2=(a1||'').toLowerCase(),oe2=window.eval;
    window.eval=function(s){try{if(nd2&&hit(a1,String(s)))throw new Error('[Bolt]');}catch(e){if(e&&e.message==='[Bolt]')throw e;}
     if(!oe2)return undefined;return oe2.call(window,s);
    };
    break;}
   case 'noeval':{
    window.eval=function(){throw new Error('[Bolt]');};
    break;}
   case 'noeval-if':{
    var nd2=(a1||'').toLowerCase(),oe2=window.eval;
    window.eval=function(s){
     try{if(nd2&&(String(s)).toLowerCase().indexOf(nd2)>=0)throw new Error('[Bolt]');}catch(e){}
     if(!oe2)return undefined;return oe2.call(window,s);
    };
    break;}
   case 'nowebrtc':{
    window.RTCPeerConnection=undefined;window.webkitRTCPeerConnection=undefined;
    break;}
   case 'window.open-defuser':case 'nopop':{
    window.open=function(){return null;};
    break;}
   case 'noopfn':case 'noopfuncif':{
    var w=a1?walkC(a1):null;
    if(w)try{w[1][w[2]]=function(){};}catch(e){}
    break;}
   case 'set-attr':case 'trusted-set-attr':{
    DOM.push(function(){try{var es=document.querySelectorAll(a1);for(var k=0;k<es.length;k++)try{es[k].setAttribute(a2,a3);}catch(e){}}catch(e){}});
    break;}
   case 'remove-attr':{
    var as=a1.indexOf(' ')>0?a1.split(' '):[a1];
    DOM.push(function(){try{var es=document.querySelectorAll(a2);for(var k=0;k<es.length;k++)for(var q=0;q<as.length;q++)try{es[k].removeAttribute(as[q]);}catch(e){}}catch(e){}});
    break;}
   case 'remove-class':case 'add-class':case 'toggle-class':{
    var cls=a1.indexOf(' ')>0?a1.split(' '):[a1];
    var add=n==='add-class';
    DOM.push(function(){try{var es=document.querySelectorAll(a2);for(var k=0;k<es.length;k++)for(var q=0;q<cls.length;q++)try{if(add)es[k].classList.add(cls[q]);else if(n==='toggle-class')es[k].classList.toggle(cls[q]);else es[k].classList.remove(cls[q]);}catch(e){}}catch(e){}});
    break;}
   case 'no-window-open-if':case 'nowoif':case 'prevent-window-open':{
    var ow=window.open;
    if(!a1||a1==='*'){window.open=function(){return null;};break;}
    window.open=function(u){try{if(hit(a1,String(u||'')))return null;}catch(e){}return ow?ow.apply(window,arguments):null;};
    break;}
   case 'no-settimeout-if':case 'nostif':{
    var nstp=a1,nstd=a2,ost=window.setTimeout;
    window.setTimeout=function(f,ms){try{if(tmL(nstp,nstd,f,ms))return 0;}catch(e){}return ost.apply(window,arguments);};
    break;}
   case 'no-setinterval-if':case 'nosiif':{
    var nsip=a1,nsid=a2,osi=window.setInterval;
    window.setInterval=function(f,ms){try{if(tmL(nsip,nsid,f,ms))return 0;}catch(e){}return osi.apply(window,arguments);};
    break;}
   case 'no-requestanimationframe-if':case 'norafif':{
    var orf=window.requestAnimationFrame;
    if(orf)window.requestAnimationFrame=function(f){try{if(a1&&hit(a1,String(f)))return 0;}catch(e){}return orf.call(window,f);};
    break;}
   case 'no-xhr-if':case 'prevent-xhr':{
    try{
     var xo=XMLHttpRequest.prototype.open;
     XMLHttpRequest.prototype.open=function(m,u){try{this.__boltX=(a1&&hit(a1,String(u||'')));}catch(e){}return xo.apply(this,arguments);};
     var xs=XMLHttpRequest.prototype.send;
     XMLHttpRequest.prototype.send=function(){try{if(this.__boltX){var self=this;setTimeout(function(){try{self.readyState=4;self.status=0;self.responseText='';self.response='';if(typeof self.onerror==='function')self.onerror();if(typeof self.onreadystatechange==='function')self.onreadystatechange();}catch(e){}},0);return;}}catch(e){}return xs.apply(this,arguments);};
    }catch(e){}
    break;}
   case 'remove-cookie':case 'cookie-remover':{
    var clrc=function(){try{
      var cs=document.cookie?document.cookie.split(';'):[];
      for(var k=0;k<cs.length;k++){
        var nm=cs[k].split('=')[0].trim();
        if(!a1||hit(a1,nm)){
          var ps=location.pathname.split('/');
          for(var q=0;q<ps.length;q++){
            var pth=ps.slice(0,q+1).join('/')||'/';
            document.cookie=nm+'=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path='+pth;
          }
        }
      }
    }catch(e){}};
    clrc();DOM.push(clrc);setTimeout(clrc,1500);setTimeout(clrc,5000);
    break;}
   case 'set-cookie':case 'trusted-set-cookie':{
    try{document.cookie=a1;}catch(e){}
    break;}
   case 'set-cookie-reload':{
    try{document.cookie=a1;}catch(e){}
    DOM.push(function(){try{if(!window.__boltCr){window.__boltCr=1;location.reload();}}catch(e){}});
    break;}
   case 'set-local-storage-item':case 'trusted-set-local-storage-item':case 'set-session-storage-item':{
    try{var st=n.indexOf('session')>=0?window.sessionStorage:window.localStorage;if(st){if(a2==='remove')st.removeItem(a1);else st.setItem(a1,a2);}}catch(e){}
    break;}
   case 'href-sanitizer':{
    DOM.push(function(){try{var es=document.querySelectorAll(a1||'a[href]');for(var k=0;k<es.length;k++){try{var h=es[k].getAttribute('href')||'';var m=h.match(/[?&](?:url|u|to|target|redirect|r)=([^&]+)/i);if(m){var d=decodeURIComponent(m[1]);if(/^https?:/i.test(d))es[k].setAttribute('href',d);}}catch(e){}}}catch(e){}});
    break;}
   case 'json-prune':case 'json-edit':case 'json-prune-fetch-response':case 'json-prune-xhr-response':case 'json-edit-fetch-response':case 'json-edit-fetch-request':case 'json-edit-xhr-response':case 'jsonl-edit-xhr-response':case 'trusted-json-edit-fetch-response':case 'trusted-json-edit-fetch-request':{
    try{
     var oj=JSON.parse;var props=(a1||'').split(' ');
     var prune=function(o){try{if(o&&typeof o==='object'&&props.length){for(var kk in o){try{if(o.hasOwnProperty(kk)&&hit(props.join(' '),kk)){try{delete o[kk];}catch(e){}continue;}}catch(e){}if(o[kk]&&typeof o[kk]==='object')prune(o[kk]);}}}catch(e){}};
     JSON.parse=function(){var r=oj.apply(JSON,arguments);try{prune(r);}catch(e){}return r;};
    }catch(e){}
    break;}
   case 'remove-node-text':case 'rmnt':{
    DOM.push(function(){try{if(!document.body||!document.createTreeWalker)return;var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);var nn;while((nn=w.nextNode())){try{if(a1&&hit(a1,nn.nodeValue)&&(!a2||(nn.parentElement&&nn.parentElement.matches&&nn.parentElement.matches(a2))))nn.nodeValue='';}catch(e){}}}catch(e){}});
    break;}
   case 'replace-node-text':case 'rpnt':case 'trusted-replace-node-text':{
    DOM.push(function(){try{if(!document.body||!document.createTreeWalker)return;var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);var nn;while((nn=w.nextNode())){try{if(a1&&hit(a1,nn.nodeValue))nn.nodeValue=(a2||'');}catch(e){}}}catch(e){}});
    break;}
   case 'nano-sib':case 'nano-stb':{
    try{if(!window.nano){window.nano={};}try{window.nano.emit=function(){};window.nano.on=function(){};}catch(e){}}catch(e){}
    break;}
   case 'nobab':case 'nofab':{
    try{var objs=['blockAdBlock','fuckAdBlock'];for(var oi=0;oi<objs.length;oi++){var ob=window[objs[oi]];if(ob){try{ob.onDetected=function(){};ob.onNotDetected=function(){};ob.on=function(){};ob.setOption=function(){};ob.check=function(){};ob.emitEvent=function(){};}catch(e){}}}}catch(e){}
    break;}
   case 'popads':case 'popads-dummy':{
    try{if(!window.PopAds){window.PopAds=function(){};}try{window.PopAds.prototype={};}catch(e){}}catch(e){}
    break;}
   case 'disable-newtab-links':{
    try{document.addEventListener('click',function(ev){try{var el=ev.target;while(el&&el.tagName!=='A')el=el.parentElement;if(el)el.removeAttribute('target');}catch(e){}},true);}catch(e){}
    break;}
   case 'refresh-defuser':{
    DOM.push(function(){try{var ms=document.querySelectorAll('meta[http-equiv="refresh" i]');for(var k=0;k<ms.length;k++)ms[k].remove();}catch(e){}});
    break;}
   case 'prevent-innerhtml':{
    try{var dsc=Object.getOwnPropertyDescriptor(Element.prototype,'innerHTML');if(dsc&&dsc.set){Object.defineProperty(Element.prototype,'innerHTML',{get:dsc.get,set:function(v){try{if(a1&&hit(a1,String(v)))return;}catch(e){}return dsc.set.call(this,v);},configurable:true});}}catch(e){}
    break;}
  }
 }catch(e){}
}
function domPass(){try{for(var i=0;i<DOM.length;i++)DOM[i]();}catch(e){}}
function ready(){try{domPass();}catch(e){}}
if(document.readyState==='loading'){try{document.addEventListener('DOMContentLoaded',ready);}catch(e){}}
else ready();
try{
 var t0=Date.now();
 // v1.4.37-beta64 — THE STREAMING THROTTLE (the scriptlet family's domPass
 // sweep): the old observer ran domPass on EVERY mutation batch — a
 // per-token scriptlet re-pass on a streaming SPA. THE LAW NOW: one
 // trailing pass per ~500 ms window (the timer re-arms on every batch;
 // the pass always lands 500 ms after the last one); the empty-list and
 // the 10 s retirement laws ride INSIDE the pass, unchanged.
 var tm=null;
 var mo=new MutationObserver(function(){
  if(tm)clearTimeout(tm);
  tm=setTimeout(function(){
   if(DOM.length===0){try{mo.disconnect();}catch(e){}return;}
   if(Date.now()-t0>10000){try{mo.disconnect();}catch(e){}return;}
   try{domPass();}catch(e){}
  },500);
 });
 mo.observe(document.documentElement||document,{childList:true,subtree:true});
}catch(e){}
}catch(e){}})();
""";

    /** v1.3.80 — the bounded JS pass for PROCEDURAL :has-text() rules
     *  ("##sel:has-text(Sponsored)"): querySelectorAll(sel) per rule, hide
     *  (class bolt-ph) every element whose text contains the literal needle.
     *  Bounds: 80 rules, 3000 elements and 50 ms per pass, a 400 ms-debounced
     *  MutationObserver for 60 s. Empty string when nothing applies.
     *  listsOn: LIST-derived rules only when the adblock is on; the user's
     *  own site rules always run. */
    public String proceduralJs(String host, List<String> siteFilters, boolean listsOn) {
        // v1.4.37-beta97 — the user's own :has-text() rules keep running
        // while the list engine is cold; only the LIST half waits for ready.
        final boolean listsReady = ready;
        // v1.4.37-beta63 — THE PRESET'S PROCEDURAL GATE (same split as
        // the scriptlet gate): the LIST half of the :has-text() runtime
        // is ON only under strong/ultra/custom (the balanced default
        // drops it — the deliberate, named trade; the fast tier keeps
        // it off); the USER's own per-site rules always ride.
        final boolean procOn = presetProc(sPreset);
        List<String[]> rules = new ArrayList<>();
        if (listsOn && procOn && listsReady && host != null && !host.isEmpty()) collectPairs(procHost, host, rules);
        // user site rules first (explicit intent), then globals
        if (siteFilters != null) {
            for (String f : siteFilters) {
                String sel = f == null ? null : (f.contains("##")
                        ? f.substring(f.indexOf("##") + 2).trim() : null);
                if (sel == null) continue;
                int ht = sel.indexOf(":has-text(");
                if (ht < 0) continue;
                String base = sel.substring(0, ht).trim();
                int open = ht + 9;
                int close = matchingParen(sel, open);
                if (close < 0) continue;
                String arg = sel.substring(open + 1, close);
                if (arg.startsWith("/") && arg.endsWith("/") && arg.length() > 1)
                    arg = arg.substring(1, arg.length() - 1);
                if (base.isEmpty() || arg.isEmpty() || arg.length() > 200
                        || base.contains("\\") || base.contains("\"") || base.contains("'")
                        || arg.contains("\"") || arg.contains("'") || arg.contains("(")) continue;
                rules.add(new String[]{ base, arg });
            }
        }
        if (listsOn && procOn && listsReady) rules.addAll(procGlobal);
        if (rules.isEmpty()) return "";
        if (rules.size() > 80) rules = new ArrayList<>(rules.subList(0, 80));
        StringBuilder arr = new StringBuilder("[");
        for (String[] r : rules) {
            arr.append("['").append(jsq(r[0])).append("','").append(jsq(r[1])).append("'],");
        }
        arr.setLength(arr.length() - 1);
        arr.append("]");
        return PROC_JS_TEMPLATE.replace("__RULES__", arr.toString());
    }

    /** JS-string-escape a selector/needle for the single-quoted array. */
    private static String jsq(String s) {
        return s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n").replace("\r", "");
    }

    private static void collectPairs(Map<String, List<String[]>> map, String host, List<String[]> out) {
        String h = host;
        while (h != null && !h.isEmpty()) {
            List<String[]> l = map.get(h);
            if (l != null) out.addAll(l);
            int dot = h.indexOf('.');
            h = dot > 0 ? h.substring(dot + 1) : null;
        }
    }

    /** does host (or any parent domain) appear in the set? */
    private static boolean hostInSet(Set<String> set, String host) {
        String h = host;
        while (h != null && !h.isEmpty()) {
            if (set.contains(h)) return true;
            int dot = h.indexOf('.');
            h = dot > 0 ? h.substring(dot + 1) : null;
        }
        return false;
    }

    /** v1.3.80 — the procedural pass template. __RULES__ becomes
     *  [['base','needle'],…]. The __boltProc guard makes re-injection at
     *  onPageCommitVisible + onPageFinished a no-op (first wins). */
    private static final String PROC_JS_TEMPLATE = """
(function(){try{
if(window.__boltProc)return;window.__boltProc=1;
var R=__RULES__;
var S=0;
function style(){if(S)return;S=1;var s=document.createElement('style');s.textContent='.bolt-ph{display:none!important;visibility:hidden!important;}';(document.head||document.documentElement).appendChild(s);}
function run(){
 var t0=Date.now();
 try{style();}catch(e){}
 var n=0;
 try{
  for(var i=0;i<R.length&&n<3000&&Date.now()-t0<50;i++){
   var els;try{els=document.querySelectorAll(R[i][0]);}catch(e){continue;}
   var nd=R[i][1].toLowerCase();
   for(var k=0;k<els.length&&n<3000;k++){
    var el=els[k];
    try{
     if(!el.classList.contains('bolt-ph')&&(el.textContent||'').toLowerCase().indexOf(nd)>=0){el.classList.add('bolt-ph');n++;}
    }catch(e){}
   }
  }
 }catch(e){}
}
// v1.4.37-beta62 — THE LAZY FIRST PASS (the cosmetic diet's per-page CPU
// leg): the first run rides DOMContentLoaded (the scriptlet runtime's own
// shape) instead of document-start — at document-start the DOM is near-
// EMPTY (the walk matches nothing; pure waste on the first-paint critical
// path), and the MutationObserver sweep below re-runs the pass as the DOM
// arrives anyway. A document already past loading runs IMMEDIATELY (the
// readyState check — same as the scriptlet family).
function first(){try{run();}catch(e){}}
if(document.readyState==='loading'){try{document.addEventListener('DOMContentLoaded',first);}catch(e){}}
else first();
var tm=null;
try{
 var mo=new MutationObserver(function(){if(tm)clearTimeout(tm);tm=setTimeout(run,400);});
 mo.observe(document.documentElement,{childList:true,subtree:true});
 setTimeout(function(){try{mo.disconnect();}catch(e){}},60000);
}catch(e){}
}catch(e){}})();
""";

    private void collect(Map<String, List<String>> map, String host, Set<String> out) {
        String h = host;
        while (h != null && !h.isEmpty()) {
            List<String> l = map.get(h);
            if (l != null) out.addAll(l);
            int dot = h.indexOf('.');
            h = dot > 0 ? h.substring(dot + 1) : null;
        }
    }

    // ------------------------------------------------------------------ adult

    public boolean isAdultHost(String host) {
        if (host == null || host.isEmpty()) return false;
        String base = Fx.baseDomain(host);
        return adultDomains.contains(base);
    }

    // ------------------------------------------------------------------ adnet

    // v1.4.37-beta78 (T1) — THE AD-NETWORK HOST SET IS RETIRED (the beta76
    // ADNET_HOSTS + isAdNetworkHost + every consult leg reverted): the set
    // over-blocked CONTENT — usestoryteller.com IS the cricinfo stories
    // widget the owner reads ("the stories in cricinfo did not load at all
    // with adblock on"); zergnet/plista/engageya are the same
    // content-recommendation class and nativo is native-ad/content-shaped —
    // blocking them cut the page's own content widgets (the b64
    // site-break lesson repeated). THE CONTENT-INTEGRITY LAW: the standard
    // EasyList/EasyPrivacy block the unambiguous ad/tracker hosts; a
    // CONTENT widget is NEVER blocked — instant_load_probe_beta78 gates
    // every future ad-network addition (an addition that cuts a content
    // widget fails the probe and dies).

    private void seedAdult() {
        String[] d = {
                "pornhub.com", "xvideos.com", "xnxx.com", "xhamster.com", "redtube.com",
                "youporn.com", "tube8.com", "brazzers.com", "playboy.com", "penthouse.com",
                "onlyfans.com", "stripchat.com", "chaturbate.com", "livejasmin.com",
                "camsoda.com", "myfreecams.com", "bongacams.com", "cam4.com", "camster.com",
                "porn.com", "pornhd.com", "porntrex.com", "pornone.com", "porner300.com",
                "eporner.com", "spankbang.com", "txxx.com", "hbrowse.com", "hentaicity.com",
                "hanime.tv", "hentai2read.com", "nhentai.net", "hentaihaven.com",
                "adultsite.com", "adultswim.com", "4chan.org", "8chan.moe", "xchan.com",
                "motherless.com", "efukt.com", "dailymotion.com/adult", "imgur.com/r/nsfw",
                "reddit.com/r/nsfw", "tumblr.com/tagged/nsfw", "twitter.com/search?q=nsfw",
                "liveleak.com", "bestgore.com", "xyyp isolated", "blacked.com", "vixen.com",
                "tushy.com", "babes.com", "twistys.com", "digitalplayground.com",
                "realitykings.com", "bangbros.com", "naughtyamerica.com", "wicked.com",
                "deeper.com", "milf.com", "nudespuri.com", "nude-gals.com", "alsangels.com",
                "femjoy.com", "metart.com", "domai.com", "hegre.com", "watch4beauty.com",
                "eroticbeauty.com", "sexart.com", "the-life-erotic.com", "rylskyart.com",
                "watchersweb.com", "voyeurweb.com", "homeclips.com", "redclouds.com",
                "amateurgirls.com", "abbywinters.com", "girlsoutwest.com", "alscan.com",
                "ftvmembers.com", "ftvgirls.com", "nubiles.net", "littlecaprice.com",
                "pornhubpremium.com", "xtapes.to", "pornvibe.org", "porn00.org", "pornv.im",
                "pornleech.is", "sxyprn.com", "yespornplease.com", "pron.tv", "porndig.com",
                "yourporn.sexy", "cpmlink.net/adult", "1337x.to/adult", "thepiratebay.org/adult",
                "rarbg.to/adult", "torrentz2.eu/adult", "limetorrents.info/adult",
                "katcr.co/adult", "eztv.ag/adult", "yts.lt/adult", "openload.co/adult",
                "mp4mania.adult", "klwap.adult", "mallumv.adult", "tamilgun.adult",
                "tamilrockers.adult", "isaidub.adult", "moviesda.adult", "kuttymovies.adult",
                "jiorockers.adult", "todaypk.adult", "movierulz.adult", "filmywap.adult",
                "9xmovies.adult", "worldfree4u.adult", "desirockers.adult", "apnetv.adult",
                "watchseries.adult", "putlocker.adult", "gomovies.adult", "123movies.adult",
                "fmovies.adult", "sflix.adult", "hurawatch.adult", "soap2day.adult",
                "myflixer.adult", "vumoo.adult", "lookmovie.adult", "primewire.adult"
        };
        for (String x : d) if (!x.contains("/") && !x.contains(" ")) adultDomains.add(x);
    }
}
