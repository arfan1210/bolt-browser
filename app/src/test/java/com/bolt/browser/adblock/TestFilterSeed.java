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

    /**
     * v1.4.37-beta26 (P1) — THE CATALOG SEED (the web-killer corpse's
     * gate companion). THE CORPSE: the beta24/25 field died because the
     * seeded gates measured only the seven DEFAULT lists while the
     * maintainer's own device ran "all the filters" — uBlock's privacy
     * list line 1964 ("*$strict3p,ipaddress=0.0.0.0,domain=~localhost|…")
     * degraded, under the old unknown-option fallthrough, into a
     * catch-all .* regex that blocked EVERY request on every non-
     * localhost page; every CONNECT was tunnel-refused and no page
     * loaded. THE LAW: the gate's fixture set must mirror the FIELD's
     * maximum state — the maintainer enables every catalog list, so the
     * gate seeds every catalog list (the six DOWNLOAD_CATALOG slots,
     * default-on here for the seed only; the DEVICE defaults are
     * unchanged). TunnelBlockGateTest's negative bar drives this set.
     */
    public static void seedCatalog(Context c) {
        String[] keys = new String[FilterEngine.DOWNLOAD_CATALOG.length];
        for (int i = 0; i < keys.length; i++)
            keys[i] = FilterEngine.DOWNLOAD_CATALOG[i][0];
        seedKeys(c, keys);
    }

    private static void seedKeys(Context c, String[] keys) {
        try {
            // v1.4.37-beta63 — THE SUITE'S ERA PIN (the preset round's test
            // companion): the seeding gates measure the ENGINE over the
            // seeded set through the raw list_ prefs' all-on defaults —
            // exactly the pre-preset era's shape. Without this pin, the
            // one-time preset migration (balanced for a clean sandbox,
            // strong when files exist) would decide what the gates parse
            // by TEST ORDER instead of by the gates' own laws (the shared
            // suite prefs + the shared process singleton: whichever test
            // reads filterPreset FIRST writes the era for everyone). "custom"
            // IS the raw-prefs read: every seeded built-in parses, the
            // probe bars keep measuring the same all-on set they always
            // measured. The preset-era defaults (balanced out of the box,
            // the four tiers) are pinned by the static gates
            // (test_v1484 + preset_probe_beta63), not by this runtime suite.
            com.bolt.browser.util.Prefs.get(c).setFilterPreset("custom");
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
