package com.bolt.browser.adblock;

import android.content.Context;

import java.io.File;
import java.io.InputStream;

/**
 * v1.4.37-beta22 (P1) — THE TEST-FILTER SEED (the size round's gate
 * companion). The six big lists left the APK (assets -> app/src/test/
 * resources/filters — the same unmodified snapshots beta21 bundled); on
 * device they arrive through the FIRST-RUN FETCH into
 * filesDir/filters/builtin_&lt;key&gt;.txt (the exact path "Update all"
 * has always written and builtinList() prefers). This seeder writes the
 * SAME files, through the same names, before a gate calls the real
 * load() — so the probe bars keep measuring the REAL engine over the
 * REAL lists through the REAL delivery path, exactly the shipped shape.
 *
 * Idempotent: an existing, guard-passing file is never rewritten (the
 * suite shares one sandbox and one filtersDir).
 */
public final class TestFilterSeed {

    /** the seeded keys (the beta21 bundled set minus the still-bundled
     *  Peter Lowe, which the APK itself carries). */
    private static final String[] SEED_KEYS =
            FilterEngine.DOWNLOADED_DEFAULTS;

    public static void seed(Context c) {
        seedKeys(c, SEED_KEYS);
    }

    /** v1.4.37-beta23 (P2) — the opt-in legs (agmobile, agurltrack,
     *  agcookie, hzpro) for ProbeHostsGateTest's CAPABILITY bar: the
     *  same delivery path, keyed by OPTIN_LEGACY_KEYS. */
    public static void seedOptIns(Context c) {
        seedKeys(c, FilterEngine.OPTIN_LEGACY_KEYS);
    }

    private static void seedKeys(Context c, String[] keys) {
        try {
            File dir = com.bolt.browser.util.Prefs.get(c).filtersDir();
            if (!dir.exists()) dir.mkdirs();
            for (String key : keys) {
                File f = FilterEngine.builtinUpdateFile(
                        com.bolt.browser.util.Prefs.get(c), key);
                if (f.exists() && f.length() > FilterEngine.builtinGuard(key)) {
                    continue;   // already seeded (the shared sandbox)
                }
                InputStream in = FilterEngine.class.getClassLoader()
                        .getResourceAsStream("filters/" + key + ".txt");
                if (in == null) {
                    throw new IllegalStateException("test resource missing: "
                            + "filters/" + key + ".txt (the size round moved the "
                            + "assets to app/src/test/resources — the probe gates "
                            + "seed from there; run from the repo root)");
                }
                java.io.ByteArrayOutputStream bo =
                        new java.io.ByteArrayOutputStream();
                byte[] b = new byte[65536];
                int n;
                while ((n = in.read(b)) > 0) bo.write(b, 0, n);
                try { in.close(); } catch (Throwable ignored) {}
                String txt = new String(bo.toByteArray(),
                        java.nio.charset.StandardCharsets.UTF_8);
                com.bolt.browser.util.Fx.writeText(f, txt);
            }
        } catch (Throwable t) {
            throw new IllegalStateException("filter seeding failed", t);
        }
    }

    private TestFilterSeed() {}
}
