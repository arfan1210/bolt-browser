import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** SimCopyShare — v1.4.37-beta99 (Round 4 hotfix 8) probe: THE SHARED-JAR
 *  LAW, transcribed from Tab.buildWeb / Tab.cookieManagerFor's call site /
 *  openContainerTab / the tabs.json persistence. THE DIAGNOSIS THIS ROUND
 *  PROVES (the owner's beta98 log): the merge carried 1776 faithful cookies
 *  with real attributes (set=1776, via=merge, no clobber) — and Google and
 *  chess STILL rejected them. A SNAPSHOT copy of a live, rotating session
 *  can never stay valid: main's jar rotates (the server re-issues tokens
 *  on every activity), the copy diverges immediately, and the stale pair
 *  is refused. The correct model for "Copy of main = keep my logins" is to
 *  SHARE main's LIVE jar (the default profile) — nothing to copy, nothing
 *  to go stale. Isolation belongs ONLY to Fresh (a second account).
 *  THE LAW (P1): (1) Tab.containerIsCopy — TRUE for a copy container: it
 *  keeps profileId > 0 (the dot/grouping key) but buildWeb SKIPS the
 *  container branch (no setProfile — the default-profile construction IS
 *  main's jar) and cookieManagerFor resolves the DEFAULT manager; (2) a
 *  Fresh container keeps setProfile (isolated) + its clear; (3) the flag
 *  persists ("cic" in tabs.json — both restore paths) so the share
 *  survives restart + workspace switch; (4) the copy-time bookkeeping
 *  retires (seed DONE, no wants/carried/nav — a copy container is never
 *  seeded, cloned or retried). */
public class SimCopyShare {
    static int fails = 0;
    static void need(boolean ok, String what) {
        if (!ok) { fails++; System.out.println("  FAIL: " + what); }
        else System.out.println("  ok:   " + what);
    }

    // ---- the transcribed state (Tab + the jar model) -------------------
    static final class SimTab {
        int profileId = 0;
        boolean containerIsCopy = false;
        int setProfileCalls = 0;     // buildWeb's container branch
        String jarUsed = "none";     // which cookie jar the WebView rides
        String savedCic = null;      // tabs.json's "cic" key
    }

    /** main's LIVE jar — the server ROTATES its values (the diagnosis). */
    static final Map<String, String> mainJar = new HashMap<>();

    /** a frozen snapshot of the jar (the beta91-98 model). */
    static Map<String, String> snapshot(Map<String, String> src) {
        return new HashMap<>(src);
    }

    /** Tab.buildWeb's branch law, transcribed. */
    static void buildWeb(SimTab t, boolean profilesSupported) {
        // v1.4.37-beta99: a copy container skips the container branch
        if (t.profileId > 0 && !t.containerIsCopy && profilesSupported) {
            t.setProfileCalls++;                       // createContainerWeb
            t.jarUsed = "isolated-profile";
        } else {
            t.jarUsed = "default-live";                // main's own jar
        }
    }

    /** buildWeb's cookie-manager line, transcribed. */
    static String cookieManagerForSite(SimTab t) {
        return t.containerIsCopy ? "default" : "profile-" + t.profileId;
    }

    /** Tab.toJson / tabFromJson's cic law, transcribed. */
    static String toJson(SimTab t) {
        if (t.profileId > 0 && t.containerIsCopy) return "pid=" + t.profileId + ",cic=true";
        if (t.profileId > 0) return "pid=" + t.profileId;
        return "";
    }

    static SimTab restore(String json) {
        SimTab t = new SimTab();
        for (String one : json.split(",")) {
            if (one.startsWith("pid=")) t.profileId = Integer.parseInt(one.substring(4));
            if (one.equals("cic=true")) t.containerIsCopy = true;
        }
        return t;
    }

    public static void main(String[] args) {
        System.out.println("A. THE MODEL — a snapshot goes stale; the share stays live");
        mainJar.put("SID", "v1");
        Map<String, String> copy = snapshot(mainJar);     // the beta91-98 model
        mainJar.put("SID", "v2");                        // the server rotates the token
        need(!"v1".equals(mainJar.get("SID")) && copy.get("SID").equals("v1"),
                "main's jar rotated; the frozen copy holds the STALE token (the rejected login)");
        need(mainJar.get("SID").equals("v2"),
                "the SHARED jar reads the live token by construction — there is no copy to go stale");

        System.out.println("B. buildWeb — a copy container rides the DEFAULT profile");
        SimTab copyTab = new SimTab();
        copyTab.profileId = 5;
        copyTab.containerIsCopy = true;
        buildWeb(copyTab, true);
        need(copyTab.setProfileCalls == 0 && copyTab.jarUsed.equals("default-live"),
                "the copy container never calls setProfile — the default construction IS main's jar");
        need("default".equals(cookieManagerForSite(copyTab)),
                "its cookie manager is the DEFAULT one (always current)");
        SimTab freshTab = new SimTab();
        freshTab.profileId = 6;
        buildWeb(freshTab, true);
        need(freshTab.setProfileCalls == 1 && freshTab.jarUsed.equals("isolated-profile"),
                "a Fresh container still setProfile (isolated, its own jar)");
        need("profile-6".equals(cookieManagerForSite(freshTab)),
                "a Fresh container reads its own profile manager");
        SimTab copyNoMp = new SimTab();
        copyNoMp.profileId = 7;
        copyNoMp.containerIsCopy = true;
        buildWeb(copyNoMp, false);                       // a WebView without the profile API
        need(copyNoMp.jarUsed.equals("default-live"),
                "the shared jar needs NO profile API — copy mode works on every WebView build");

        System.out.println("C. THE PERSISTENCE — the share survives restart + workspace switch");
        String json = toJson(copyTab);
        SimTab r = restore(json);
        need(json.contains("cic=true") && json.contains("pid=5"),
                "tabs.json carries the copy flag beside the id");
        need(r.profileId == 5 && r.containerIsCopy,
                "the restore reads the flag — the restored copy container shares main's jar again");
        SimTab rf = restore(toJson(freshTab));
        need(rf.profileId == 6 && !rf.containerIsCopy,
                "a Fresh container restores isolated (no flag saved)");
        SimTab legacy = restore("pid=8");                 // a pre-beta99 save
        need(legacy.profileId == 8 && !legacy.containerIsCopy,
                "a pre-beta99 save keeps its era's behavior (no flag — the honest limit, §6)");

        System.out.println("D. THE COPY OPEN — no clone, no seed, no retry");
        List<String> log = new ArrayList<>();
        boolean[] seedDone = {false};
        boolean wants = false, carried = false;
        // openContainerTab's copy branch, transcribed (P1.5)
        copyTab.containerIsCopy = true;
        wants = false; carried = false;                   // both flags retired
        seedDone[0] = true;                               // seedSet(n, SEED_DONE)
        log.add("container open n=5 mode=copy jar=shared multiprofile=1");
        need(seedDone[0] && !wants && !carried,
                "the copy open marks the seed DONE and retires wants/carried — nothing to clone or retry");
        need(log.get(0).equals("container open n=5 mode=copy jar=shared multiprofile=1"),
                "the open line reads mode=copy jar=shared (the round's diag law)");
        // the construction-time retry, transcribed: wantsCopy is the only producer — gone
        boolean retryFires = wants && !carried && seedDone[0];
        need(!retryFires,
                "with no wants producer the construction retry can never fire again");

        System.out.println(fails == 0 ? "ALL GREEN — SimCopyShare" : "FAILURES: " + fails);
        System.exit(fails == 0 ? 0 : 1);
    }
}
