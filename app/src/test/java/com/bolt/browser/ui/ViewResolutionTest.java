package com.bolt.browser.ui;

import android.content.Intent;
import android.net.Uri;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta2 (P7) — THE CHOOSER-LAW MANIFEST PROBE (the
 * intent-resolution rung the round's gate pins).
 *
 * The corpse: ALL VIEW-capable faces were icon ALIASES (exactly one
 * enabled at a time by AppIconSwitch) — the "Open link with" resolver's
 * answer depended on the runtime icon state and on OEM handling of
 * alias-carried filters, so links from other apps OFTEN missed Bolt
 * while other browsers appeared. THE LAW: exactly ONE exported
 * VIEW-capable component — the MAIN face (.ui.BrowserActivity, always
 * enabled, never icon-switched); the icon aliases carry LAUNCHER ONLY.
 *
 * v1.4.37-beta117 (P5, zai-2) — THE BETA2 BOUNDARY (links vs files): the
 * LINK doors (http/https + BROWSABLE) stay on the MAIN face — the beta2
 * RMX2020 corpse was exactly those. The FILE doors (DEFAULT + file and
 * content schemes + the Bolt-renders-it mimes: html, xhtml, plain, any
 * text-class, xml, svg, plus the .mht family incl. the MiXplorer
 * octet-stream+path case) ride the THEMED ALIAS SET — the chooser row
 * for .html and .mht then draws the CURRENT themed icon (the owner's
 * Image C corpse: the row wore the main face's default black-square
 * icon). Exactly one alias enabled at all times; the flip is
 * enable-first (AppIconSwitch.apply).
 *
 * Robolectric resolves against the REAL merged manifest, so these
 * probes are the install-time guarantee, not a source pin.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class ViewResolutionTest {

    private static final String CLASS_BASE = "com.bolt.browser";

    private String packageName() {
        return RuntimeEnvironment.application.getPackageName();
    }

    private android.content.pm.ResolveInfo viewResolve() {
        Intent i = new Intent(Intent.ACTION_VIEW);
        i.setData(Uri.parse("https://example.edu/page"));
        i.addCategory(Intent.CATEGORY_BROWSABLE);
        i.setPackage(packageName());
        return RuntimeEnvironment.application.getPackageManager()
                .resolveActivity(i, android.content.pm.PackageManager.MATCH_DEFAULT_ONLY);
    }

    @Test
    public void viewLink_resolvesTheMainFace() {
        android.content.pm.ResolveInfo ri = viewResolve();
        assertNotNull("an http(s) VIEW+BROWSABLE+DEFAULT intent resolves", ri);
        assertEquals("the resolver lands on the MAIN face (never an alias)",
                ".ui.BrowserActivity",
                ri.activityInfo == null ? "?"
                        : (ri.activityInfo.targetActivity != null
                                ? "(alias) " + ri.activityInfo.name
                                : ri.activityInfo.name.replace(CLASS_BASE, "")));
    }

    @Test
    public void viewLink_resolvesEvenWithNoAliasEnabled() {
        // THE CORPSE ROW: every icon alias DISABLED — the old shape had
        // zero VIEW faces; the main face must answer regardless
        android.content.pm.PackageManager pm =
                RuntimeEnvironment.application.getPackageManager();
        try {
            pm.setComponentEnabledSetting(
                    new android.content.ComponentName(packageName(), CLASS_BASE + ".ui.IconDefault"),
                    android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_DISABLED,
                    android.content.pm.PackageManager.DONT_KILL_APP);
            assertNotNull("the VIEW door survives a zero-alias moment "
                    + "(the resolver no longer depends on the icon state)",
                    viewResolve());
        } finally {
            pm.setComponentEnabledSetting(
                    new android.content.ComponentName(packageName(), CLASS_BASE + ".ui.IconDefault"),
                    android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_DEFAULT,
                    android.content.pm.PackageManager.DONT_KILL_APP);
        }
    }

    @Test
    public void launcherContract_stillOnTheAliases() {
        // the v1.3.83 immortal-default law is untouched: the alias fronts
        // the launcher, and it still resolves MAIN/LAUNCHER (queryIntent —
        // Robolectric's resolveActivity handles alias targets differently
        // from the runtime resolver; the QUERY is the honest contract)
        Intent main = new Intent(Intent.ACTION_MAIN);
        main.addCategory(Intent.CATEGORY_LAUNCHER);
        main.setPackage(packageName());
        // flags=0: the LAUNCHER category never carries CATEGORY_DEFAULT, and
        // the framework's MATCH_DEFAULT_ONLY launcher special-case is not
        // modeled by Robolectric's shadow — flags=0 is the honest contract
        java.util.List<android.content.pm.ResolveInfo> list =
                RuntimeEnvironment.application.getPackageManager()
                        .queryIntentActivities(main, 0);
        assertTrue("a launcher face exists (the alias answers MAIN/LAUNCHER)",
                !list.isEmpty());
        assertEquals("the launcher face is the IconDefault alias",
                CLASS_BASE + ".ui.IconDefault", list.get(0).activityInfo.name);
    }

    @Test
    public void searchFaces_stillResolve() {
        // the v1.4.12 system search entries ride the MAIN face now — the
        // PROCESS_TEXT row (the text-selection toolbar) still resolves
        Intent pt = new Intent(Intent.ACTION_PROCESS_TEXT);
        pt.setType("text/plain");
        pt.setPackage(packageName());
        android.content.pm.ResolveInfo ri = RuntimeEnvironment.application
                .getPackageManager().resolveActivity(pt, 0);
        assertNotNull("PROCESS_TEXT resolves (the Search in Bolt row)", ri);
    }

    // ---------------- v1.4.37-beta117 (P5, zai-2): the FILE doors ----

    // v1.4.37-beta117 note (zai-2): the QUERY is the honest contract for
    // alias doors (the beta89 precedent in this file — Robolectric's
    // resolveActivity handles alias targets differently from the runtime
    // resolver); every file-door probe queries the full answer set.
    private java.util.List<android.content.pm.ResolveInfo> fileQuery(String uri, String mime) {
        Intent i = new Intent(Intent.ACTION_VIEW);
        i.setDataAndType(Uri.parse(uri), mime);
        i.setPackage(packageName());
        return RuntimeEnvironment.application.getPackageManager()
                .queryIntentActivities(i, android.content.pm.PackageManager.MATCH_DEFAULT_ONLY);
    }

    private static boolean isAlias(android.content.pm.ResolveInfo ri) {
        return ri.activityInfo != null && ri.activityInfo.targetActivity != null;
    }

    @Test
    public void fileHtml_resolvesTheEnabledAlias_notTheMainFace() {
        java.util.List<android.content.pm.ResolveInfo> rs =
                fileQuery("content://downloads/foo.html", "text/html");
        assertTrue("a file text/html VIEW intent resolves", !rs.isEmpty());
        for (android.content.pm.ResolveInfo ri : rs) {
            assertTrue("the file door lands on an ALIAS (the themed-icon row)",
                    isAlias(ri));
        }
        assertEquals("the enabled alias is IconDefault (the shipped default)",
                CLASS_BASE + ".ui.IconDefault", rs.get(0).activityInfo.name);
    }

    @Test
    public void fileMht_octetStreamPath_resolvesTheAlias() {
        // the owner's (f) exact case: MiXplorer hands an .mht with the
        // unknown-mime octet-stream + the extension in the path
        java.util.List<android.content.pm.ResolveInfo> rs =
                fileQuery("content://media/external/downloads/notes.mht",
                        "application/octet-stream");
        assertTrue("the MiXplorer-style .mht resolves the alias door", !rs.isEmpty());
        assertTrue(isAlias(rs.get(0)));
    }

    @Test
    public void fileDoor_followsTheIconTheme_theRowWearsTheCurrentIcon() {
        // the owner's (g): switch the icon theme -> the chooser row's icon
        // follows. THE ROBOLECTRIC TRUTH: the shadow's queryIntentActivities
        // ignores the component-enabled state (probed this round), so the
        // honest pin is the STATE AppIconSwitch.apply leaves — exactly ONE
        // alias enabled (the runtime resolver + the real chooser draw the
        // ENABLED alias's themed icon; the device checklist's item 5
        // verifies the real thing).
        android.content.pm.PackageManager pm =
                RuntimeEnvironment.application.getPackageManager();
        String def = CLASS_BASE + ".ui.IconDefault";
        String pika = CLASS_BASE + ".ui.IconPika";
        try {
            com.bolt.browser.util.AppIconSwitch.apply(RuntimeEnvironment.getApplication(), 1);
            assertEquals("the theme flip leaves PIKA enabled (the chooser's row)",
                    android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_ENABLED,
                    pm.getComponentEnabledSetting(
                            new android.content.ComponentName(packageName(), pika)));
            assertEquals("the theme flip leaves DEFAULT disabled",
                    android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_DISABLED,
                    pm.getComponentEnabledSetting(
                            new android.content.ComponentName(packageName(), def)));
            // the real activity is never flipped (the beta2 law's pass 3)
            assertEquals("the MAIN face stays at its manifest default",
                    android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_DEFAULT,
                    pm.getComponentEnabledSetting(
                            new android.content.ComponentName(packageName(),
                                    CLASS_BASE + ".ui.BrowserActivity")));
            // back to the default theme: Default alone carries the door
            com.bolt.browser.util.AppIconSwitch.apply(RuntimeEnvironment.getApplication(), 0);
            assertEquals("the default theme restores DEFAULT enabled",
                    android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_ENABLED,
                    pm.getComponentEnabledSetting(
                            new android.content.ComponentName(packageName(), def)));
            assertEquals("and PIKA off again",
                    android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_DISABLED,
                    pm.getComponentEnabledSetting(
                            new android.content.ComponentName(packageName(), pika)));
        } finally {
            pm.setComponentEnabledSetting(new android.content.ComponentName(packageName(), pika),
                    android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_DEFAULT,
                    android.content.pm.PackageManager.DONT_KILL_APP);
            pm.setComponentEnabledSetting(new android.content.ComponentName(packageName(), def),
                    android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_DEFAULT,
                    android.content.pm.PackageManager.DONT_KILL_APP);
        }
    }

    @Test
    public void linkDoor_neverAnswersAFileIntent_theBoundaryHolds() {
        // THE BETA2 BOUNDARY: the MAIN face carries the LINK doors only —
        // with every alias disabled (a moment that never persists, but the
        // boundary's proof), a file text/html intent must NOT resolve to
        // the MAIN face (the old black-square row's source).
        android.content.pm.PackageManager pm =
                RuntimeEnvironment.application.getPackageManager();
        String def = CLASS_BASE + ".ui.IconDefault";
        try {
            pm.setComponentEnabledSetting(new android.content.ComponentName(packageName(), def),
                    android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_DISABLED,
                    android.content.pm.PackageManager.DONT_KILL_APP);
            java.util.List<android.content.pm.ResolveInfo> rs =
                    fileQuery("content://downloads/foo.html", "text/html");
            for (android.content.pm.ResolveInfo ri : rs) {
                assertFalse("no file door on the MAIN face (the row can never "
                                + "wear the old default icon)",
                        ri.activityInfo.name.endsWith(".ui.BrowserActivity"));
            }
        } finally {
            pm.setComponentEnabledSetting(new android.content.ComponentName(packageName(), def),
                    android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_DEFAULT,
                    android.content.pm.PackageManager.DONT_KILL_APP);
        }
    }
}
