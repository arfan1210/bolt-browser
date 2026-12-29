import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;

/** SimRetryGuard — v1.4.37-beta98 (Round 4 hotfix 7) probe: the CLOBBER GUARD
 *  law, transcribed from BrowserActivity's clone/retry state
 *  machine. THE DIAGNOSIS THIS ROUND PROVES (the owner's beta97 log):
 *  "container merge rows=2104 set=1781 … verdict=merge" — the merge
 *  CARRIED 1781 faithful cookies — then "container clone=manager
 *  cookies=444 … retry=1" — the construction-time LOSSY retry ran over
 *  it — and "container jar readback … via=retry". THE ROOT CAUSE
 *  (BrowserActivity, the clone thread): the seed resolution
 *  `seedOk = "ok".equals(v2) && !held` accepted only the word "ok" —
 *  beta95/96 gave the carried verdicts their own words ("merge",
 *  "fallback-lossy") but never updated this line, so a CARRIED merge
 *  resolved the seed FAILED and the construction-time retry (whose
 *  guard is wantsCopy && seedState == SEED_FAILED) fired the legacy
 *  lossy copy (copyCookiesToJar — guessed attributes) over the carried
 *  jar. THE LAW NOW: (1) any completed copy (merge carried, fallback,
 *  even 0 cookies — the beta91 law) resolves the seed DONE, only a
 *  throw fails; (2) the carried branch seals the jar — seed DONE, the
 *  wants flag retired, the containerCarried flag set; (3) the
 *  construction guard skips a carried container; (4) the retry's own
 *  head no-ops for a carried jar or a DONE seed; (5) the retry's OWN
 *  legitimate class — a seed that FAILED at the OPEN-TIME PROBE (the
 *  manager materializes only after a WebView attaches) — still runs
 *  (the only leg there; no merge ever ran, nothing carried). */
public class SimRetryGuard {
    static int fails = 0;
    static void need(boolean ok, String what) {
        if (!ok) { fails++; System.out.println("  FAIL: " + what); }
        else System.out.println("  ok:   " + what);
    }

    // ---- the state machine, transcribed from BrowserActivity ----------
    static final int NONE = 0, PENDING = 1, DONE = 2, FAILED = 3;

    static final class Machine {
        final boolean beta97Law;          // the corpse's seedOk line vs the law
        final HashSet<Integer> wants = new HashSet<>();
        final HashSet<Integer> carried = new HashSet<>();
        final List<String> jar = new ArrayList<>();   // the container's jar lines
        int seed = NONE;
        String readbackLane = "-";

        Machine(boolean beta97Law) { this.beta97Law = beta97Law; }

        /** the open-time clone thread's copy block (the verdict machine). */
        String openTimeClone(boolean probeResolved, boolean mergeCarries, boolean copyThrows) {
            if (!probeResolved) {
                // cloneMainCookiesIntoContainer's dst==null path
                if (seed == PENDING) seed = FAILED;
                return "no-profile-cookie-manager";
            }
            String verdict = "ok";
            boolean held = false;
            if (mergeCarries) {
                verdict = "merge";
                jar.add("faithful __Secure-1PSID=…; Secure; HttpOnly; SameSite=None (merge)");
                if (!beta97Law) {
                    // v1.4.37-beta98 (P1) — the carried branch seals the jar
                    seed = DONE;
                    wants.clear();
                    carried.add(1);
                }
            } else if (copyThrows) {
                verdict = "threw";
            } else {
                verdict = "fallback-lossy";
            }
            // the seed resolution (the beta97 corpse line vs the beta98 law)
            boolean seedOk = beta97Law
                    ? "ok".equals(verdict) && !held
                    : !held && !"threw".equals(verdict);
            if (seedOk) seed = DONE;
            else if (seed == PENDING) seed = FAILED;
            return verdict;
        }

        /** the construction-time retry block's guard. */
        boolean constructionGuardFires() {
            boolean wantsCopy = wants.remove(1);   // one-shot, like the live remove
            return wantsCopy && seed == FAILED && !carried.contains(1);
        }

        /** retryContainerManagerClone: the head no-op + the lossy body. */
        void retry(boolean managerResolves) {
            if (!beta97Law && (carried.contains(1) || seed == DONE)) return;  // the head no-op
            if (managerResolves) {
                jar.add("guessed  name=value; Domain=<base>; SameSite=None; Secure (lossy retry)");
                if (seed == FAILED) seed = DONE;
                readbackLane = "retry";
            }
        }
    }

    public static void main(String[] args) {
        System.out.println("A. THE BETA97 CORPSE — the old seedOk line resolves a CARRIED merge FAILED");
        Machine old = new Machine(true);
        old.seed = PENDING;
        old.wants.add(1);
        String v = old.openTimeClone(true, true, false);
        need("merge".equals(v) && old.jar.size() == 1, "the merge carried a faithful cookie (verdict=merge)");
        need(old.seed == FAILED,
                "the corpse's law: seedOk accepted only \"ok\" — the CARRIED merge resolved the seed FAILED");
        boolean fired = old.constructionGuardFires();
        old.retry(true);
        need(fired && old.jar.size() == 2 && "retry".equals(old.readbackLane),
                "the retry fired over the carried jar — the lossy line landed beside the faithful one, "
                        + "the readback lane read via=retry (the owner's beta97 log)");

        System.out.println("B. THE BETA98 LAW — a carried jar is sealed");
        Machine now = new Machine(false);
        now.seed = PENDING;
        now.wants.add(1);
        v = now.openTimeClone(true, true, false);
        need("merge".equals(v) && now.seed == DONE && now.carried.contains(1) && now.wants.isEmpty(),
                "the carried branch seals: seed DONE + the carried flag + the wants flag retired");
        need(!now.constructionGuardFires(),
                "the construction guard never fires over a carried/DONE container");
        now.retry(true);
        need(now.jar.size() == 1 && !"retry".equals(now.readbackLane),
                "the retry head no-ops: NO lossy line over the faithful jar");
        now.wants.add(1);                       // even if the wants flag somehow survived
        now.retry(true);
        need(now.jar.size() == 1,
                "belt-and-braces: with wants force-present the HEAD no-op still holds");

        System.out.println("C. THE LEGITIMATE CLASS — the open-time PROBE failed (the retry's own case)");
        Machine probe = new Machine(false);
        probe.seed = PENDING;
        probe.wants.add(1);
        String pv = probe.openTimeClone(false, false, false);
        need("no-profile-cookie-manager".equals(pv) && probe.seed == FAILED && probe.jar.isEmpty(),
                "the open-time probe failed: no merge ever ran, nothing carried, the seed FAILED");
        boolean pf = probe.constructionGuardFires();
        probe.retry(true);
        need(pf && probe.jar.size() == 1 && probe.seed == DONE,
                "the retry still runs for its own class (the manager materializes only after "
                        + "a WebView attaches) — the ONLY leg, over an EMPTY jar (no clobber)");

        System.out.println("D. A THROWING COPY still owns the retry as its next try");
        Machine threw = new Machine(false);
        threw.seed = PENDING;
        threw.wants.add(1);
        threw.openTimeClone(true, false, true);
        need(threw.seed == FAILED && !threw.carried.contains(1),
                "a throw resolves the seed FAILED (the beta91 law: only a throw fails)");
        threw.retry(true);
        need(threw.jar.size() == 1 && threw.seed == DONE,
                "the retry may fire for a FAILED, not-carried container (the next try)");

        System.out.println(fails == 0 ? "ALL GREEN — SimRetryGuard" : "FAILURES: " + fails);
        System.exit(fails == 0 ? 0 : 1);
    }
}
