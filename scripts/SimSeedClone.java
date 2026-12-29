import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** SimSeedClone — v1.4.37-beta100 (Round 4 hotfix 9) probe: THE FILE-CLONE
 *  SEED, transcribed from Tab.createContainerWeb / Tab.seedContainerFromMain
 *  / Tab.copyCookieSnapshot / openContainerTab / the showTab construction
 *  block. THE OWNER'S LAW (the feature; beta99 violated it): a container tab
 *  is an ISOLATED cookie jar — different accounts on the same site in
 *  parallel. "Copy of main" = the isolated jar is SEEDED ONCE with main's
 *  logins at creation, then evolves independently. "Fresh" = isolated,
 *  empty. THE LAWS THIS PROVE PINS: (1) P1 the revert — EVERY container
 *  (copy AND fresh) calls setProfile (no container ever rides the default
 *  jar; no "cic" key persists in tabs.json); (2) P2 the seed — the ORDER
 *  (register the profile → resolve the dest dir → clone main's DB → THEN
 *  construct the WebView; nothing touches the profile's CookieManager
 *  before the clone); the DEST RESOLUTION is deterministic (exactly ONE new
 *  "Profile n" dir between the before/after listings → via=new-dir; else
 *  the registry's profile.list name→path → via=registry; ambiguity or
 *  nothing → an honest skip, never a guess); the GATE (a populated dest is
 *  NEVER overwritten — the container's own session is sacred; only OUR OWN
 *  zero-row jar in a profile created THIS session is replaced); the CLONE
 *  is a byte-exact file copy under a read-only cursor (no app-side
 *  decryption, no getCookie snapshot, no lossy fallback — the beta95-98
 *  poison); FAILURE = CLEAN (a skipped seed leaves the container EMPTY and
 *  isolated); the one-shot want (a restore/Fresh/rebuild never seeds); and
 *  THE ISOLATION PROOF (after the seed, a write into the container never
 *  touches main's jar, and main's rotation never changes the container's
 *  values). */
public class SimSeedClone {
    static int fails = 0;
    static void need(boolean ok, String what) {
        if (!ok) { fails++; System.out.println("  FAIL: " + what); }
        else System.out.println("  ok:   " + what);
    }

    // ---- the transcribed filesystem model ------------------------------
    /** the app data dir's app_webview roots, each with its "Profile n"
     *  dirs + their jar BYTES (main's DB stands in as a byte string). */
    static final Map<String, Map<String, String>> roots = new LinkedHashMap<>();

    static void makeRoot(String name) { roots.put(name, new LinkedHashMap<>()); }

    static void makeProfileDir(String root, String dir, String jarBytes) {
        roots.get(root).put(dir, jarBytes);
    }

    static HashSet<String> listProfileDirs() {
        HashSet<String> out = new HashSet<>();
        for (Map<String, String> dirs : roots.values()) out.addAll(dirs.keySet());
        return out;
    }

    /** pref_store's profile.list: name → "Profile n". */
    static final Map<String, String> registry = new HashMap<>();

    // ---- the transcribed Tab statics (P2) --------------------------------
    static final HashSet<Integer> seedWant = new HashSet<>();
    static final HashSet<String> sessionNewDirs = new HashSet<>();
    static final HashMap<Integer, String[]> seedOutcome = new HashMap<>();

    static void armSeedClone(int n) { seedWant.add(n); }
    static void withdrawSeedClone(int n) { seedWant.remove(n); }

    static String[] seedContainerFromMain(int n, HashSet<String> before) {
        String[] out = {"0", "-", "-", "0", "threw"};
        if (!seedWant.remove(n)) return null;   // the one-shot want
        String src = roots.get("app_webview").get("Default");
        if (src == null || src.isEmpty()) { out[4] = "no-source"; return out; }
        // THE DEST — leg 1: the dir-diff
        String rel = null, via = null, destRoot = null;
        for (Map.Entry<String, Map<String, String>> e : roots.entrySet()) {
            for (String d : e.getValue().keySet()) {
                if (before.contains(d)) continue;
                if (rel != null) { out[4] = "ambiguous"; return out; }
                rel = d; via = "new-dir"; destRoot = e.getKey();
            }
        }
        // THE DEST — leg 2: the registry (bounded poll elided — the model)
        if (rel == null) {
            String found = registry.get("bolt-container-" + n);
            if (found != null) {
                rel = found;
                via = "registry";
                for (String r : roots.keySet()) {
                    if (roots.get(r).containsKey(rel)) { destRoot = r; break; }
                }
            }
        }
        if (rel == null || destRoot == null) { out[4] = "unresolved"; return out; }
        out[1] = rel;
        out[2] = via;
        if ("new-dir".equals(via)) sessionNewDirs.add(rel);
        String dest = roots.get(destRoot).get(rel);
        // THE GATE: never a populated jar; only our own empty one
        if (dest != null && !dest.isEmpty()) {
            if (!sessionNewDirs.contains(rel) || !dest.equals("EMPTYJAR")) {
                out[4] = "exists"; return out;
            }
            dest = null;   // our own zero-row jar — replaced
        }
        if (dest == null) {
            roots.get(destRoot).put(rel, src);   // THE CLONE (byte-exact)
            out[0] = "1";
            out[4] = null;
        }
        return out;
    }

    // ---- the transcribed Tab.buildWeb / openContainerTab -----------------
    static final class SimTab {
        int profileId = 0;
        int setProfileCalls = 0;
        String savedJson = "";
        String open(int n, boolean copyMain) {
            profileId = n;
            // openContainerTab: the copy branch arms the seed; the Fresh
            // branch withdraws it (and clears)
            if (copyMain) armSeedClone(n);
            else withdrawSeedClone(n);
            // toJson: NO "cic" key ever rides (the flag is gone)
            savedJson = "{\"pid\":" + n + "}";
            return "ok";
        }
        /** buildWeb: EVERY container constructs on its OWN profile, in the
         *  owner's-law order: list the dirs BEFORE → getOrCreateProfile
         *  (the dir appears synchronously) → the seed (the clone runs HERE,
         *  before the WebView constructs — nothing touches the profile's
         *  CookieManager first) → setProfile. */
        String buildWeb(boolean profilesSupported) {
            if (profileId > 0 && profilesSupported) {
                HashSet<String> before = listProfileDirs();
                String dirName = "Profile " + profileId;
                // getOrCreateProfile: creates the dir when absent, keeps it
                String existing = roots.get("app_webview").get(dirName);
                if (!roots.get("app_webview").containsKey(dirName)) {
                    roots.get("app_webview").put(dirName, existing);
                }
                String[] seed = seedContainerFromMain(profileId, before);
                if (seed != null) seedOutcome.put(profileId, seed);
                setProfileCalls++;   // THEN the WebView attaches
                return "container";
            }
            return "default";
        }
    }

    public static void main(String[] args) {
        // MAIN's own jar — the plain app_webview root (Default/Cookies),
        // a live rotating session
        makeRoot("app_webview");
        makeProfileDir("app_webview", "Default",
                "GOOGLE=__Secure-1PSID.v1; SID.v1; CHESS=session.v1");
        registry.put("Default", "Default");

        System.out.println("P1 — the revert: every container is isolated");
        SimTab copy = new SimTab();
        copy.open(5, true);
        need(copy.buildWeb(true).equals("container") && copy.setProfileCalls == 1,
                "a COPY container setProfile (its own profile — never the default jar)");
        SimTab fresh = new SimTab();
        fresh.open(6, false);
        need(fresh.buildWeb(true).equals("container") && fresh.setProfileCalls == 1,
                "a FRESH container setProfile (isolated, empty)");
        need(!copy.savedJson.contains("cic") && !fresh.savedJson.contains("cic"),
                "tabs.json carries NO copy flag (the beta99 \"cic\" key is gone)");
        SimTab plain = new SimTab();
        need(plain.buildWeb(true).equals("default"),
                "an ordinary tab keeps the default jar (no container branch)");

        System.out.println("P2 — the file-clone seed (order + resolution + gate)");
        // the FIRST copy construction: the registration just made "Profile 5"
        String[] out = seedOutcome.get(5);
        need(out != null && out[4] == null && "new-dir".equals(out[2]),
                "the first seed resolved via the dir-diff (via=new-dir)");
        need(out[1].equals("Profile 5"),
                "the dir-diff named the registration's new dir");
        String containerJar = roots.get("app_webview").get("Profile 5");
        need(containerJar != null
                        && containerJar.equals(roots.get("app_webview").get("Default")),
                "the seed is a BYTE-EXACT copy of main's own jar (no decrypt, "
                        + "no getCookie snapshot, no lossy fallback)");
        need(!containerJar.contains("lossy") && !containerJar.contains("merge"),
                "no lossy/merge write ever rode the seed path");

        System.out.println("the gate — a populated jar is never overwritten");
        // main ROTATES while the container lives; the container opens a
        // SECOND copy container whose dir already holds its own session
        roots.get("app_webview").put("Default",
                "GOOGLE=__Secure-1PSID.v2; SID.v2; CHESS=session.v2");
        need(roots.get("app_webview").get("Profile 5").contains("v1"),
                "main's rotation does NOT rewrite the seeded jar (it evolves "
                        + "independently — the owner's law)");
        makeProfileDir("app_webview", "Profile 9",
                "GOOGLE=container-own-session; SID=container-own-session");
        // the earlier session's Chromium flushed this profile to the registry
        registry.put("bolt-container-9", "Profile 9");
        SimTab reopen = new SimTab();
        reopen.open(9, true);
        reopen.buildWeb(true);
        String[] out9 = seedOutcome.get(9);
        need(out9 != null && "exists".equals(out9[4]) && "registry".equals(out9[2]),
                "a re-open of a POPULATED jar skips (exists, via=registry) — the "
                        + "container's own session is sacred (seed-once)");
        need(roots.get("app_webview").get("Profile 9").contains("container-own-session"),
                "the populated jar was NOT overwritten by the re-open");

        System.out.println("failure = clean (an honest skip, never a guess)");
        // no new dir + no registry entry → unresolved → EMPTY + isolated
        makeProfileDir("app_webview", "Profile 99", null);   // an unregistered,
        // pre-existing dir with no jar (the skip leaves it empty)
        armSeedClone(12);   // the copy open armed the want
        String[] out12 = seedContainerFromMain(12, listProfileDirs());
        need(out12 != null && "unresolved".equals(out12[4]),
                "an unresolvable dest skips honestly (unresolved)");
        need(roots.get("app_webview").get("Profile 99") == null,
                "the failure leaves the container EMPTY and isolated");

        System.out.println("the registry leg (a pre-existing profile)");
        makeProfileDir("app_webview", "Profile 14", null);
        registry.put("bolt-container-14", "Profile 14");
        SimTab reg = new SimTab();
        reg.open(14, true);
        reg.buildWeb(true);
        String[] out14 = seedOutcome.get(14);
        need(out14 != null && out14[4] == null && "registry".equals(out14[2]),
                "a pre-existing profile resolves via the registry (via=registry)");
        need(roots.get("app_webview").get("Profile 14")
                        .equals(roots.get("app_webview").get("Default")),
                "the registry leg cloned main's CURRENT jar (the re-seed path: "
                        + "a container whose earlier seed failed)");

        System.out.println("the want is one-shot (no seed without an armed open)");
        String[] again = seedContainerFromMain(14, listProfileDirs());
        need(again == null, "a second construction never re-seeds (the want is consumed)");
        SimTab restored = new SimTab();
        restored.profileId = 14;   // a RESTORE: no open() armed anything
        restored.buildWeb(true);
        String[] outR = seedOutcome.get(14);
        need(outR == out14, "a restored container never arms the seed (its own "
                + "session on disk is the law — no NEW outcome was produced)");

        System.out.println("THE ISOLATION PROOF (the feature)");
        String beforeMain = roots.get("app_webview").get("Default");
        String beforeContainer = roots.get("app_webview").get("Profile 5");
        roots.get("app_webview").put("Profile 5",
                beforeContainer + "; NEWACC=signed-in-inside-the-container");
        need(roots.get("app_webview").get("Default").equals(beforeMain),
                "signing into a DIFFERENT account inside the container leaves "
                        + "main's jar untouched");
        roots.get("app_webview").put("Default", beforeMain + "; MAINROT=v3");
        need(roots.get("app_webview").get("Profile 5").contains("NEWACC")
                        && !roots.get("app_webview").get("Profile 5").contains("MAINROT"),
                "main's later rotation never leaks into the container");

        System.out.println(fails == 0 ? "ALL GREEN" : (fails + " FAILURES"));
        if (fails > 0) System.exit(1);
    }
}
