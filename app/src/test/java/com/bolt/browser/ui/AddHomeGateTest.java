package com.bolt.browser.ui;

import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;
import org.robolectric.shadows.ShadowDialog;

import com.bolt.browser.core.Tab;
import com.bolt.browser.core.TabManager;

import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta25 — THE ORPHANED-WRAP GATE (the "adding website to home or
 * bolt home does not work" corpse). THE FIELD REPORT: tapping Add to home
 * did nothing at all — no sheet, no toast, on BOTH destinations (browser
 * home + launcher).
 *
 * THE CORPSE (alive since beta8's stock-dialog retirement): the ZEN
 * rework re-added the name field to the new sheet body but left the OLD
 * dialog's `wrap.addView(etName, …)` behind — etName had TWO parents, the
 * second addView threw IllegalStateException, and menuAction's
 * catch-all swallowed it: the whole addShortcut() died SILENTLY before
 * any sheet could show.
 *
 * THE GATE drives the REAL round-trip under Robolectric — the real
 * BrowserActivity, the real ZEN sheet, the real folder chooser, the real
 * Prefs write — so the orphaned-wrap shape can never come back unnoticed:
 *  - leg 1: Add to browser home → folder chooser → Home row → the tile
 *    LANDS in prefs.speeddial() with the page's url;
 *  - leg 2: Add to launcher → the pin request fires on a launcher that
 *    supports pinning (the Realme field shape), the success toast shows.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class AddHomeGateTest {

    private static final String URL1 = "https://gate.example.org/addhome";
    private static final String URL2 = "https://gate.example.org/pin";

    /** a loaded, non-home page on the active tab (the field shape the
     *  Add to home tile requires — the guard toast never fires). */
    private static BrowserActivity loadedPage(String url, String title) {
        final BrowserActivity a =
                Robolectric.buildActivity(BrowserActivity.class).setup().get();
        // settle anything the launch path left open so getLatestDialog()
        // below answers OUR sheet, never a launch artifact
        android.app.Dialog d0 = ShadowDialog.getLatestDialog();
        if (d0 != null) { try { d0.dismiss(); } catch (Throwable ignored) {} }
        Tab t = TabManager.get(a).current();
        t.isHome = false;
        t.url = url;
        t.title = title;
        return a;
    }

    /** leg 1 — the browser-home round-trip: the sheet opens (the corpse
     *  ate exactly this), the folder chooser follows, and the tile lands
     *  in the speed dial with the page's url. */
    @Test
    public void addShortcut_browserHome_roundTrip_landsTheTile() {
        BrowserActivity a = loadedPage(URL1, "Gate Page");
        // THE CORPSE'S LINE: this call threw IllegalStateException (etName
        // had two parents) and menuAction swallowed it — no sheet, no
        // write, nothing. On the fixed tree it opens the ZEN form sheet.
        a.addShortcut();

        android.app.Dialog d = ShadowDialog.getLatestDialog();
        assertNotNull("the add-shortcut sheet opened (the orphaned-wrap "
                + "corpse ate it before beta25)", d);
        View home = rowWithText(d.getWindow().getDecorView(),
                a.getString(com.bolt.browser.R.string.add_to_browser_home));
        assertNotNull("the browser-home button is in the sheet", home);
        clickableAncestor(home).performClick();

        // STEP TWO: the folder chooser sheet follows the browser-home pick
        android.app.Dialog d2 = ShadowDialog.getLatestDialog();
        assertNotNull("the folder chooser opened after the pick", d2);
        View row = rowWithText(d2.getWindow().getDecorView(),
                a.getString(com.bolt.browser.R.string.home));
        assertNotNull("the top-level Home row is in the chooser", row);
        clickableAncestor(row).performClick();

        // THE WRITE: the tile carries the page's url into the speed dial
        boolean found = false;
        org.json.JSONArray sd =
                com.bolt.browser.util.Prefs.get(a).speeddial();
        for (int i = 0; i < sd.length(); i++) {
            org.json.JSONObject o = sd.optJSONObject(i);
            if (o != null && URL1.equals(o.optString("url"))) { found = true; break; }
        }
        assertTrue("the shortcut landed in the browser-home speed dial "
                + "(title+url)", found);
    }

    /** leg 2 — the launcher door: on a launcher that supports pinning
     *  (the Realme field shape), the tap fires the pin request and the
     *  success toast shows — never the silent corpse death. */
    @Test
    public void addShortcut_launcherDoor_firesThePinRequest() {
        BrowserActivity a = loadedPage(URL2, "Pin Page");
        android.content.pm.ShortcutManager sm =
                a.getSystemService(android.content.pm.ShortcutManager.class);
        org.robolectric.shadows.ShadowShortcutManager ssm =
                org.robolectric.shadow.api.Shadow.extract(sm);
        ssm.setIsRequestPinShortcutSupported(true);

        a.addShortcut();
        android.app.Dialog d = ShadowDialog.getLatestDialog();
        assertNotNull("the add-shortcut sheet opened", d);
        View launch = rowWithText(d.getWindow().getDecorView(),
                a.getString(com.bolt.browser.R.string.add_to_launcher));
        assertNotNull("the launcher door is in the sheet", launch);
        clickableAncestor(launch).performClick();

        // the honest toast (not "Shortcut failed", not "Launcher does not
        // support shortcuts" — the pin request itself was accepted)
        String ok = a.getString(com.bolt.browser.R.string.shortcut_added);
        assertTrue("the pin request fired and the success toast showed",
                org.robolectric.shadows.ShadowToast.showedToast(ok)
                        || shadowSawThePin(sm));
    }

    /** the shadow's own record of the request (the pin-accepted shape —
     *  Robolectric's ShortcutManager shadow may either toast-path or
     *  record; either proves the flow reached requestPinShortcut). */
    private static boolean shadowSawThePin(
            android.content.pm.ShortcutManager sm) {
        try {
            for (android.content.pm.ShortcutInfo s : sm.getPinnedShortcuts()) {
                if (s.getIntent() != null
                        && s.getIntent().getData() != null
                        && URL2.equals(s.getIntent().getData().toString())) {
                    return true;
                }
            }
        } catch (Throwable ignored) {}
        return false;
    }

    // -------------------------------------------------- the QsDockProbe shapes

    private static View rowWithText(View root, String text) {
        if (root instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) root;
            for (int i = 0; i < g.getChildCount(); i++) {
                View hit = rowWithText(g.getChildAt(i), text);
                if (hit != null) return hit;
            }
            return null;
        }
        if (root instanceof TextView && text.equals(((TextView) root).getText().toString()))
            return root;
        return null;
    }

    private static View clickableAncestor(View v) {
        View cur = v;
        while (cur != null) {
            if (cur.isClickable() && cur.hasOnClickListeners()) return cur;
            cur = cur.getParent() instanceof View ? (View) cur.getParent() : null;
        }
        return v;
    }
}
