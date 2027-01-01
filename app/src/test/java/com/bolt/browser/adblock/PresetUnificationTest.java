package com.bolt.browser.adblock;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertTrue;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

/**
 * v1.4.37-beta117 (P2, zai-1) — THE PRESET UNIFICATION (the owner's (c)).
 *
 * ONE enum everywhere: off ("") / low / strong / ultra. LOW is the old
 * "fast" tier (the same list set, the same gates); ULTRA is the FULL list
 * set (the old uBlock level + the old seven-list ultra merged) and — the
 * PRIME LAW — it keeps the beta87 field sheet cap (128 KB), never the old
 * ultra's uncapped sheet. The retired ids answer through the legacy-alias
 * arms exactly as their successors do, so a value that resurfaces past
 * the Prefs migration can never change a gate.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class PresetUnificationTest {

    private static final String[] BUILT_INS = FilterEngine.BUILTIN_KEYS;

    @Test
    public void low_isTheOldFastTier_listSetAndGates() {
        for (String k : BUILT_INS) {
            assertEquals("low parses exactly the old fast set (" + k + ")",
                    FilterEngine.presetListOn("fast", k), FilterEngine.presetListOn("low", k));
        }
        assertTrue(FilterEngine.presetListOn("low", "easylist"));
        assertFalse("the tracker leg is not low's", FilterEngine.presetListOn("low", "easyprivacy"));
        assertEquals(0, FilterEngine.presetSheetBudget("low"));
        assertFalse(FilterEngine.presetScriptlets("low"));
        assertFalse(FilterEngine.presetProc("low"));
        assertFalse("low runs no heavy wave", FilterEngine.presetHeavyWave("low"));
    }

    @Test
    public void strong_isUnchanged() {
        for (String k : BUILT_INS) {
            assertEquals(FilterEngine.presetListOn("balanced", k), FilterEngine.presetListOn("strong", k));
        }
        assertTrue(FilterEngine.presetListOn("strong", "agcookie"));
        assertEquals(96_000, FilterEngine.presetSheetBudget("strong"));
        assertTrue(FilterEngine.presetScriptlets("strong"));
        assertTrue(FilterEngine.presetProc("strong"));
    }

    @Test
    public void ultra_isTheFullListSet_underTheFieldSheetCap() {
        for (String k : BUILT_INS) {
            assertTrue("ultra parses every built-in (" + k + ")", FilterEngine.presetListOn("ultra", k));
            assertEquals("the legacy ublock id answers the same (" + k + ")",
                    FilterEngine.presetListOn("ublock", k), FilterEngine.presetListOn("ultra", k));
        }
        assertEquals("the full set keeps the beta87 field sheet cap — never the uncapped sheet",
                128_000, FilterEngine.presetSheetBudget("ultra"));
        assertEquals(FilterEngine.presetSheetBudget("ublock"), FilterEngine.presetSheetBudget("ultra"));
        assertTrue(FilterEngine.presetScriptlets("ultra"));
        assertTrue(FilterEngine.presetProc("ultra"));
        assertTrue(FilterEngine.presetHeavyWave("ultra"));
    }

    @Test
    public void theTiersAreMonotonic_lowSubsetOfStrongSubsetOfUltra() {
        for (String k : BUILT_INS) {
            if (FilterEngine.presetListOn("low", k)) assertTrue(FilterEngine.presetListOn("strong", k));
            if (FilterEngine.presetListOn("strong", k)) assertTrue(FilterEngine.presetListOn("ultra", k));
        }
    }

    @Test
    public void prefs_migrateTheRetiredIds_atTheReadDoor_once() {
        android.content.Context c = org.robolectric.RuntimeEnvironment.getApplication();
        com.bolt.browser.util.Prefs p = com.bolt.browser.util.Prefs.get(c);
        p.setFilterPreset("fast");
        assertEquals("low", p.filterPreset());
        p.setFilterPreset("ublock");
        assertEquals("ultra", p.filterPreset());
        p.setFilterPreset("balanced");
        assertEquals("strong", p.filterPreset());
        p.setFilterPreset("ultra");
        assertEquals("ultra", p.filterPreset());
        // an EMPTY preset is the beta63 "unset -> derive the default" law
        // (pre-existing, untouched: Off is the master switch, the preset
        // keeps the last tier) — it is not a retired id and never migrates
        p.setFilterPreset("");
        assertEquals("strong", p.filterPreset());
        p.setFilterPreset("strong");
    }
}
