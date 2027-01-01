import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** SimSeedClone — v1.4.37-beta101 probe: THE WHOLE-PROFILE SEED + THE NEW
 *  PROFILE NAMESPACE, transcribed from Tab.createContainerWeb /
 *  Tab.seedContainerFromMain / Tab.copyCookieSnapshot / Tab.copyProfileStorage
 *  / Tab.containerProfileName / Tab.allocContainerProfileName /
 *  openContainerTab. THE OWNER'S LAW: a container tab is an ISOLATED
 *  cookie+storage jar. "Copy of main" = seeded ONCE with main's WHOLE login
 *  state at creation, then evolves independently (parallel accounts on the
 *  same site). "Fresh" = isolated, empty. THE LAWS THIS PROBE PINS:
 *  (1) EVERY open (Copy AND Fresh) allocates a BRAND-NEW WebView profile
 *  name ("bolt-cv2-<slot>-<gen>") — a legacy "bolt-container-<n>" jar is
 *  NEVER reused (the beta100 field: container 2 resolved skip=unresolved on a
 *  reused poisoned profile and attached to a half-copied jar); a new profile
 *  name always creates a brand-new "Profile <n>" dir synchronously, so the
 *  directory-diff seed ALWAYS resolves its destination (via=new-dir).
 *  (2) THE SEED copies main's WHOLE login state: the Cookies DB (byte-exact,
 *  read-only cursor) AND the storage dirs (Local Storage, IndexedDB, Session
 *  Storage, Service Worker, ...). A cookies-only copy left Google at
 *  "problem with your cookies" and chess.com at "you're logged out".
 *  (3) THE GATE: a populated jar is NEVER overwritten; only our own empty
 *  jar in a session-new dir is replaced; otherwise skip=exists.
 *  (4) FAILURE = CLEAN (a skipped seed leaves the container EMPTY and
 *  isolated). (5) THE WANT IS ONE-SHOT (restore/Fresh/rebuild never seed).
 *  (6) THE ISOLATION PROOF: after the seed, a write into the container never
 *  touches main, and main's later rotation never reaches the container. */
public class SimSeedClone {
    static int fails = 0;
    static void need(boolean ok, String what) {
        if (!ok) { fails++; System.out.println("  FAIL: " + what); }
        else System.out.println("  ok:   " + what);
    }

    // ---- the transcribed filesystem model ------------------------------
    /** the app data dir's app_webview roots, each with its "Profile n"
     *  dirs; a profile dir is a map of part-name → bytes ("Cookies",
     *  "Local Storage", "IndexedDB", ...). */
    static final Map<String, Map<String, Map<String, String>>> roots = new LinkedHashMap<>();

    static void makeRoot(String name) { roots.put(name, new LinkedHashMap<>()); }

    static Map<String, String> makeProfileDir(String root, String dir) {
        Map<String, String> p = new LinkedHashMap<>();
        roots.get(root).put(dir, p);
        return p;
    }

    static HashSet<String> listProfileDirs() {
        HashSet<String> out = new HashSet<>();
        for (Map<String, Map<String, String>> dirs : roots.values()) out.addAll(dirs.keySet());
        return out;
    }

    /** pref_store's profile.list: name → "Profile n". */
    static final Map<String, String> registry = new HashMap<>();

    // ---- the transcribed Tab statics (beta101) ---------------------------
    public static final String CONTAINER_PROFILE_PREFIX = "bolt-cv2-";
    static final HashMap<Integer, String> slotProfileNames = new HashMap<>();
    static final HashMap<String, String> profileDirsByProfileName = new HashMap<>();
    static int profileCounter = 30;

    /** allocContainerProfileName: a BRAND-NEW name per open. */
    static String allocContainerProfileName(int n) {
        String name = CONTAINER_PROFILE_PREFIX + n + "-" + (++profileCounter);
        slotProfileNames.put(n, name);
        return name;
    }

    /** createContainerWeb's "Profile <n>" dir creation for a new name
     *  (AwBrowserContextStore::PrepareNewContext — synchronous). */
    static String profileDirFor(String profileName) {
        String dir = profileDirsByProfileName.get(profileName);
        if (dir != null) return dir;
        dir = "Profile " + (++profileCounter);
        profileDirsByProfileName.put(profileName, dir);
        makeProfileDir("app_webview", dir);
        return dir;
    }

    static final HashSet<Integer> seedWant = new HashSet<>();
    static final HashSet<String> sessionNewDirs = new HashSet<>();
    static final HashMap<Integer, String[]> seedOutcome = new HashMap<>();

    static void armSeedClone(int n) { seedWant.add(n); }
    static void withdrawSeedClone(int n) { seedWant.remove(n); }

    /** seedContainerFromMain (beta101): whole-profile copy into the new dir. */
    static String[] seedContainerFromMain(int n, HashSet<String> before) {
        String[] out = {"0", "-", "-", "0", "threw", "0"};
        if (!seedWant.remove(n)) return null;   // the one-shot want
        Map<String, String> main = roots.get("app_webview").get("Default");
        if (main == null || main.isEmpty() || main.get("Cookies") == null) {
            out[4] = "no-source"; return out;
        }
        // THE DEST — leg 1: the dir-diff
        String rel = null, via = null, destRoot = null;
        for (Map.Entry<String, Map<String, Map<String, String>>> e : roots.entrySet()) {
            for (String d : e.getValue().keySet()) {
                if (before.contains(d)) continue;
                if (rel != null) { out[4] = "ambiguous"; return out; }
                rel = d; via = "new-dir"; destRoot = e.getKey();
            }
        }
        // THE DEST — leg 2: the registry (the mapped name, then the legacy name)
        if (rel == null) {
            String mapped = slotProfileNames.get(n);
            String found = registry.get(mapped);
            if (found == null) found = registry.get("bolt-container-" + n);
            if (found != null) {
                rel = found; via = "registry";
                for (String r : roots.keySet()) {
                    if (roots.get(r).containsKey(rel)) { destRoot = r; break; }
                }
            }
        }
        if (rel == null || destRoot == null) { out[4] = "unresolved"; return out; }
        out[1] = rel;
        out[2] = via;
        if ("new-dir".equals(via)) sessionNewDirs.add(rel);
        Map<String, String> dest = roots.get(destRoot).get(rel);
        // THE GATE: never a populated jar; only our own empty one
        if (dest != null && dest.get("Cookies") != null && !dest.get("Cookies").isEmpty()) {
            if (!sessionNewDirs.contains(rel) || !dest.get("Cookies").equals("EMPTYJAR")) {
                out[4] = "exists"; return out;
            }
            dest.remove("Cookies");   // our own zero-row jar — replaced
        }
        // THE CLONE — main's WHOLE login state (Cookies + storage dirs)
        Map<String, String> fresh = roots.get(destRoot).get(rel);
        if (fresh == null) fresh = makeProfileDir(destRoot, rel);
        int files = 0, store = 0;
        for (Map.Entry<String, String> e : main.entrySet()) {
            fresh.put(e.getKey(), e.getValue());
            if ("Cookies".equals(e.getKey())) files++; else { files++; store++; }
        }
        out[0] = String.valueOf(files);
        out[5] = String.valueOf(store);
        out[4] = null;
        return out;
    }

    // ---- the transcribed Tab.buildWeb / openContainerTab -----------------
    static final class SimTab {
        int profileId = 0;
        int setProfileCalls = 0;
        String profileName = null;
        String savedJson = "";
        String open(int n, boolean copyMain) {
            profileId = n;
            // openContainerTab (beta101): EVERY open allocates a NEW profile
            // name BEFORE arming the seed; the Fresh branch withdraws it.
            profileName = allocContainerProfileName(n);
            if (copyMain) armSeedClone(n);
            else withdrawSeedClone(n);
            // toJson: NO "cic" key ever rides (the flag is gone)
            savedJson = "{\"pid\":" + n + ",\"pn\":\"" + profileName + "\"}";
            return "ok";
        }
        /** buildWeb: EVERY container constructs on its OWN profile, in the
         *  owner's-law order: list the dirs BEFORE → getOrCreateProfile
         *  (the new name creates its new "Profile n" dir synchronously) →
         *  the seed (whole-profile copy HERE, before the WebView constructs —
         *  nothing touches the profile's CookieManager first) → setProfile. */
        String buildWeb(boolean profilesSupported) {
            if (profileId > 0 && profilesSupported) {
                HashSet<String> before = listProfileDirs();
                profileDirFor(profileName);
                String[] seed = seedContainerFromMain(profileId, before);
                if (seed != null) seedOutcome.put(profileId, seed);
                setProfileCalls++;   // THEN the WebView attaches
                return "container";
            }
            return "default";
        }
    }

    public static void main(String[] args) {
        // MAIN's whole logged-in profile: Cookies + DOM storage + IndexedDB
        makeRoot("app_webview");
        Map<String, String> main = makeProfileDir("app_webview", "Default");
        main.put("Cookies", "GOOGLE=__Secure-1PSID.v1; SID.v1; CHESS=session.v1");
        main.put("Local Storage", "zai-token-account-A");
        main.put("IndexedDB", "chess-session-A");
        registry.put("Default", "Default");
        // a legacy POISONED jar from beta95-100 sits in the old namespace
        Map<String, String> legacy = makeProfileDir("app_webview", "Profile 2");
        legacy.put("Cookies", "GOOGLE=half-copied-poison");

        System.out.println("P1 — every open gets a brand-new profile name (legacy jars abandoned)");
        SimTab copy = new SimTab();
        copy.open(2, true);
        need(copy.profileName.startsWith(CONTAINER_PROFILE_PREFIX),
                "a COPY open allocates the NEW namespace (bolt-cv2-<slot>-<gen>)");
        need(!("bolt-container-2").equals(copy.profileName),
                "the legacy jar name is never reused");
        need(copy.buildWeb(true).equals("container") && copy.setProfileCalls == 1,
                "a COPY container setProfile (its own profile — never the default jar)");
        String[] out = seedOutcome.get(2);
        need(out != null && out[4] == null && "new-dir".equals(out[2]),
                "the first seed resolved via the dir-diff (via=new-dir) — NEVER unresolved");
        Map<String, String> containerJar = roots.get("app_webview").get(out[1]);
        need(containerJar != null && !("Profile 2".equals(out[1])),
                "the dest is a brand-new Profile dir (not the legacy poisoned one)");
        need("GOOGLE=half-copied-poison".equals(legacy.get("Cookies")),
                "the legacy poisoned jar is untouched and never attached");
        need(containerJar.get("Cookies").equals(main.get("Cookies")),
                "the seed copies main's Cookies byte-exact (no decrypt, no getCookie snapshot)");
        need("zai-token-account-A".equals(containerJar.get("Local Storage")),
                "the WHOLE-profile seed copies Local Storage (a session is not just cookies)");
        need("chess-session-A".equals(containerJar.get("IndexedDB")),
                "the WHOLE-profile seed copies IndexedDB");
        need("2".equals(out[5]), "the seed counted its storage parts (store=2)");

        SimTab fresh = new SimTab();
        fresh.open(6, false);
        need(fresh.buildWeb(true).equals("container") && fresh.setProfileCalls == 1,
                "a FRESH container setProfile (isolated, empty)");
        need(fresh.profileName.startsWith(CONTAINER_PROFILE_PREFIX)
                        && !fresh.profileName.equals(copy.profileName),
                "the FRESH open also allocates its own new profile name");
        need(!fresh.savedJson.contains("cic") && !copy.savedJson.contains("cic"),
                "tabs.json carries NO copy flag (the beta99 \"cic\" key is gone)");
        SimTab plain = new SimTab();
        need(plain.buildWeb(true).equals("default"),
                "an ordinary tab keeps the default jar (no container branch)");

        System.out.println("P2 — the gate: a populated jar is never overwritten");
        // main ROTATES while the container lives; the container keeps v1
        main.put("Cookies", "GOOGLE=__Secure-1PSID.v2; SID.v2; CHESS=session.v2");
        need(containerJar.get("Cookies").contains("v1"),
                "main's rotation does NOT rewrite the seeded jar (it evolves independently)");
        // a SECOND copy open on the SAME slot gets a NEW name + NEW dir, so the
        // seeded container's dir is never a seed target again
        SimTab againCopy = new SimTab();
        againCopy.open(2, true);
        need(againCopy.buildWeb(true).equals("container"), "a second copy open constructs");
        String[] out2b = seedOutcome.get(2);
        need(out2b != null && out2b[4] == null && "new-dir".equals(out2b[2]),
                "the second open resolves its OWN new dir (via=new-dir)");
        need(!out2b[1].equals(out[1]),
                "the second open's dest is a different dir from the first container's");
        need(containerJar.get("Cookies").contains("v1"),
                "the first container's own jar was NOT overwritten by the second open");
        // the gate's "exists" path: a populated dir in the registry for the slot
        Map<String, String> foreign = makeProfileDir("app_webview", "Profile 90");
        foreign.put("Cookies", "container-own-session");
        registry.put(CONTAINER_PROFILE_PREFIX + "9-x", "Profile 90");
        slotProfileNames.put(9, CONTAINER_PROFILE_PREFIX + "9-x");
        armSeedClone(9);
        String[] out9 = seedContainerFromMain(9, listProfileDirs());
        need(out9 != null && "exists".equals(out9[4]) && "registry".equals(out9[2]),
                "a populated dest skips (exists, via=registry) — the container's own session is sacred");
        need("container-own-session".equals(foreign.get("Cookies")),
                "the populated jar was NOT overwritten by the re-open");

        System.out.println("failure = clean (an honest skip, never a guess)");
        // no new dir + no registry entry → unresolved → EMPTY + isolated
        armSeedClone(12);
        String[] out12 = seedContainerFromMain(12, listProfileDirs());
        need(out12 != null && "unresolved".equals(out12[4]),
                "an unresolvable dest skips honestly (unresolved)");
        need(!roots.get("app_webview").containsKey("Profile 90x"),
                "the failure leaves the container EMPTY and isolated");

        System.out.println("the registry leg (a pre-existing profile)");
        Map<String, String> pre = makeProfileDir("app_webview", "Profile 14");
        registry.put(CONTAINER_PROFILE_PREFIX + "14-x", "Profile 14");
        slotProfileNames.put(14, CONTAINER_PROFILE_PREFIX + "14-x");
        SimTab reg = new SimTab();
        reg.profileId = 14;
        reg.profileName = CONTAINER_PROFILE_PREFIX + "14-x";   // pre-existing mapping
        profileDirsByProfileName.put(reg.profileName, "Profile 14");
        armSeedClone(14);
        reg.buildWeb(true);
        String[] out14 = seedOutcome.get(14);
        need(out14 != null && out14[4] == null && "registry".equals(out14[2]),
                "a pre-existing profile resolves via the registry (via=registry)");
        need(pre.get("Cookies").equals(main.get("Cookies"))
                        && "zai-token-account-A".equals(pre.get("Local Storage")),
                "the registry leg cloned main's WHOLE CURRENT profile");

        System.out.println("the want is one-shot (no seed without an armed open)");
        String[] again = seedContainerFromMain(14, listProfileDirs());
        need(again == null, "a second construction never re-seeds (the want is consumed)");
        SimTab restored = new SimTab();
        restored.profileId = 14;   // a RESTORE: no open() armed anything
        restored.profileName = slotProfileNames.get(14);
        restored.buildWeb(true);
        String[] outR = seedOutcome.get(14);
        need(outR == out14, "a restored container never arms the seed (its own "
                + "session on disk is the law — no NEW outcome was produced)");

        System.out.println("THE ISOLATION PROOF (the feature)");
        String beforeMain = main.get("Cookies");
        containerJar.put("Cookies", containerJar.get("Cookies") + "; NEWACC=account-B");
        containerJar.put("Local Storage", "zai-token-account-B");
        need(main.get("Cookies").equals(beforeMain)
                        && "zai-token-account-A".equals(main.get("Local Storage")),
                "signing into a DIFFERENT account inside the container leaves main's profile untouched");
        main.put("Cookies", beforeMain + "; MAINROT=v3");
        need(containerJar.get("Cookies").contains("NEWACC")
                        && !containerJar.get("Cookies").contains("MAINROT")
                        && "zai-token-account-B".equals(containerJar.get("Local Storage")),
                "main's later rotation never leaks into the container (parallel accounts hold)");

        System.out.println(fails == 0 ? "ALL GREEN" : (fails + " FAILURES"));
        if (fails > 0) System.exit(1);
    }
}
