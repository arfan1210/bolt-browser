package com.bolt.browser.util;

import android.app.Dialog;
import android.text.Editable;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.EditText;
import android.widget.TextView;

import org.junit.After;
import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.Shadows;
import org.robolectric.annotation.Config;
import org.robolectric.shadows.ShadowDialog;

import java.util.ArrayList;
import java.util.List;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta113 (P3) — THE GEMINI-SPEC VOICE SHEET.
 *
 * The owner: "The button layouts and the entire voice input screen look
 * unpolished. Redesign it per the Gemini design below." This walks the REAL
 * overlay (VoiceSearch.launch under Robolectric; TinyASR not downloaded, so
 * the sheet lands in its download-needed state) and pins the design's
 * anatomy: the two-option selector capsule (TinyASR | System Speech), the
 * live status pill, the Live Transcript card (Clear + tap-to-edit + the
 * footer's "Transcribing" — never "Translating"), and the Cancel / coral
 * mic / Done action bar with the pause toggle.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class VoiceOverlaySheetTest {

    private android.app.Activity a;

    @After
    public void tearDown() {
        try { VoiceSearch.onPermissionResult(false); } catch (Throwable ignored) {}
        try {
            java.lang.reflect.Field f = VoiceSearch.class.getDeclaredField("pendingLaunch");
            f.setAccessible(true); f.set(null, null);
        } catch (Throwable ignored) {}
        try { if (a != null) a.finish(); } catch (Throwable ignored) {}
        try {
            java.lang.reflect.Field f = Prefs.class.getDeclaredField("instance");
            f.setAccessible(true); f.set(null, null);
        } catch (Throwable ignored) {}
    }

    private Dialog sheet() {
        a = Robolectric.buildActivity(android.app.Activity.class).setup().get();
        // RECORD_AUDIO granted: launch() would otherwise park in pendingLaunch
        // waiting for the runtime permission dialog and never show the sheet.
        Shadows.shadowOf(a.getApplication()).grantPermissions(
                android.Manifest.permission.RECORD_AUDIO);
        assertTrue("the overlay launches", VoiceSearch.launch(a, false,
                s -> {}, null));
        Dialog d = ShadowDialog.getLatestDialog();
        assertNotNull("the voice sheet shows", d);
        return d;
    }

    private static void collectTexts(View v, List<TextView> out) {
        if (v instanceof TextView && !(v instanceof EditText) && !(v instanceof Button))
            out.add((TextView) v);
        if (v instanceof Button) out.add((Button) v);
        if (v instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) v;
            for (int i = 0; i < g.getChildCount(); i++) collectTexts(g.getChildAt(i), out);
        }
    }

    private static boolean hasText(View v, String want) {
        List<TextView> all = new ArrayList<>();
        collectTexts(v, all);
        for (TextView t : all)
            if (String.valueOf(t.getText()).contains(want)) return true;
        return false;
    }

    private static View byDesc(View root, String want) {
        if (root == null) return null;
        CharSequence cd = root.getContentDescription();
        if (cd != null && want.contentEquals(cd)) return root;
        if (root instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) root;
            for (int i = 0; i < g.getChildCount(); i++) {
                View r = byDesc(g.getChildAt(i), want);
                if (r != null) return r;
            }
        }
        return null;
    }

    @Test
    public void selectorPill_singleActive_followsTheActualEngine() {
        Dialog d = sheet();
        View decor = d.getWindow().getDecorView();
        View pill = byDesc(decor, "Active engine segment");
        assertNotNull("the coral pill carries its description", pill);
        // flush the selRoot.post sizing + positioning pass
        org.robolectric.shadows.ShadowLooper.idleMainLooper();
        // fresh prefs -> TinyASR is the ACTIVE engine (the default) -> the
        // pill must sit on the LEFT (TinyASR) half. v1.4.37-beta114 (P1):
        // beta113's inverted argument put it on the SYSTEM half exactly
        // when TinyASR was active — the owner's Image B.
        int w = pill.getParent() instanceof View ? ((View) pill.getParent()).getWidth() : 0;
        assertTrue("parent laid out", w > 0);
        assertTrue("TinyASR active -> the pill sits on the TinyASR (left) half",
                pill.getTranslationX() < w / 2f);
        // flipping to System moves the pill to the right half — exactly one
        // active side at a time, never both.
        View sysLabel = findTextView(decor, "System");
        assertNotNull("the System half is tappable", sysLabel);
        sysLabel.performClick();
        org.robolectric.shadows.ShadowLooper.idleMainLooper();
        assertTrue("System selected -> the pill sits on the System (right) half",
                pill.getTranslationX() >= w / 2f);
        // and back to TinyASR (the listener rides the tinyHalf LinearLayout,
        // the label's clickable parent)
        View tinyLabel = findTextView(decor, "TinyASR");
        assertNotNull(tinyLabel);
        View tinyHalf = (View) tinyLabel.getParent();
        tinyHalf.performClick();
        org.robolectric.shadows.ShadowLooper.idleMainLooper();
        assertTrue("TinyASR re-selected -> the pill returns to the left half",
                pill.getTranslationX() < w / 2f);
    }

    private static View findTextView(View root, String want) {
        if (root instanceof TextView
                && want.contentEquals(((TextView) root).getText())) return root;
        if (root instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) root;
            for (int i = 0; i < g.getChildCount(); i++) {
                View r = findTextView(g.getChildAt(i), want);
                if (r != null) return r;
            }
        }
        return null;
    }

    /**
     * v1.4.37-beta114 (P4) — THE LIVE-TRANSCRIPT PIN. The owner: "the live
     * transcripts don't show the texts loading up as I am speaking and only
     * loads up in the search bar after I am completely done speaking". The
     * binding law: every streaming event (partial, then commit) renders into
     * the transcript card's EditText IMMEDIATELY — committed words stay,
     * the partial tail follows, the omnibox only commits on Done. This
     * constructs the REAL overlay (the private nested class — the house
     * reflection pattern), shows it, drives REAL event batches through its
     * own streaming door (TinyAsr.parseEvents' own JSON shape), and reads
     * the card it owns.
     */
    @Test
    public void liveTranscript_rendersEveryStreamingEvent_asItArrives() throws Exception {
        a = Robolectric.buildActivity(android.app.Activity.class).setup().get();
        Shadows.shadowOf(a.getApplication()).grantPermissions(
                android.Manifest.permission.RECORD_AUDIO);
        Class<?> ov = Class.forName("com.bolt.browser.util.VoiceSearch$VoiceOverlay");
        java.lang.reflect.Constructor<?> ctor = ov.getDeclaredConstructor(
                android.app.Activity.class, boolean.class,
                java.util.function.Consumer.class, java.util.function.Consumer.class);
        ctor.setAccessible(true);
        Object overlay = ctor.newInstance(a, false,
                (java.util.function.Consumer<String>) s -> {}, null);
        java.lang.reflect.Method show = ov.getDeclaredMethod("show");
        show.setAccessible(true);
        show.invoke(overlay);
        org.robolectric.shadows.ShadowLooper.idleMainLooper();
        Dialog d = ShadowDialog.getLatestDialog();
        assertNotNull("the overlay's own sheet shows", d);
        List<EditText> eds = new ArrayList<>();
        collectEdits(d.getWindow().getDecorView(), eds);
        assertEquals("one editable transcript area", 1, eds.size());
        EditText et = eds.get(0);

        java.lang.reflect.Method handler = ov.getDeclaredMethod("handleTinyJson", String.class);
        handler.setAccessible(true);

        // a partial event mid-utterance -> the card shows the words NOW
        String p1 = "[{\"type\":\"partial\",\"open\":[{\"text\":\"hello\"}]}]";
        handler.invoke(overlay, p1);
        assertTrue("the partial renders while speaking",
                et.getText().toString().contains("hello"));

        // the tail grows -> the card follows
        String p2 = "[{\"type\":\"partial\",\"open\":[{\"text\":\"hello\"}],"
                + "\"tail\":[{\"text\":\"world\"}]}]";
        handler.invoke(overlay, p2);
        assertTrue("the growing partial replaces the stale one",
                et.getText().toString().contains("hello world"));

        // a commit freezes those words; the next partial rides after them
        String c1 = "[{\"type\":\"commit\",\"words\":[{\"text\":\"hello\"},"
                + "{\"text\":\"world\"}]},{\"type\":\"partial\",\"tail\":"
                + "[{\"text\":\"its\"}]}]";
        handler.invoke(overlay, c1);
        assertTrue("committed words stay + the live tail follows",
                et.getText().toString().contains("hello world its"));

        // the transcript NEVER blanks between events (the beta112
        // single-utterance correctness is untouched)
        assertTrue("the transcript stayed live (never blank between events)",
                et.getText().toString().contains("hello"));
    }

    @Test
    public void theSheetCarriesTheGeminiAnatomy() {
        Dialog d = sheet();
        View decor = d.getWindow().getDecorView();
        // (A) the two-option selector — TinyASR the recommended default.
        // v1.4.37-beta115 (P1.1): the pills read the SHORT labels exactly
        // ("TinyASR" / "System" — the owner: "The texts of the models are
        // too big with the brackets and details") and the detail moved to
        // the line under the selector.
        assertNotNull("the TinyASR pill reads the short label",
                findTextView(decor, "TinyASR"));
        assertNotNull("the System pill reads the short label",
                findTextView(decor, "System"));
        assertTrue("the detail line carries the moved detail",
                hasText(decor, "Offline"));
        assertTrue("no bracketed label text anywhere",
                !hasText(decor, "(Offline,") && !hasText(decor, "(Built-i"));
        // no retired strings reachable in the voice UI (owner b + Image B)
        assertTrue("no Fast tier anywhere", !hasText(decor, "Fast"));
        assertTrue("no Base tier anywhere", !hasText(decor, "Base"));
        assertTrue("no 'Use built-in voice instead'",
                !hasText(decor, "Use built-in voice instead"));
        // (D) the Live Transcript card
        assertTrue("the card title", hasText(decor, "Live Transcript"));
        assertTrue("the Clear pill", hasText(decor, "Clear"));
        assertTrue("the footer says Transcribing (never Translating)",
                hasText(decor, "Transcribing speech in real-time"));
        assertTrue(!hasText(decor, "Translating"));
        assertTrue("the edit hint rides the footer", hasText(decor, "Tap text to edit"));
        // the transcript area is a REAL EditText (tap to edit)
        List<EditText> eds = new ArrayList<>();
        collectEdits(decor, eds);
        assertEquals("one editable transcript area", 1, eds.size());
        // (E) the action bar
        assertTrue("Cancel pill", hasText(decor, "Cancel"));
        assertTrue("Done pill (or its download state)", hasText(decor, "Done")
                || hasText(decor, "Download"));
        assertTrue("the mic's caption", hasText(decor, "Tap to pause"));
        // (B) the live status pill
        assertTrue("the status pill", hasText(decor, "Listening..."));
        // the song leg stays reachable (the shipped music-search feature)
        assertTrue("the Song chip", hasText(decor, "Song"));
    }

    private static void collectEdits(View v, List<EditText> out) {
        if (v instanceof EditText) out.add((EditText) v);
        if (v instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) v;
            for (int i = 0; i < g.getChildCount(); i++) collectEdits(g.getChildAt(i), out);
        }
    }

    @Test
    public void theMicTogglesPause_resumeKeepsTheTranscript() {
        Dialog d = sheet();
        View decor = d.getWindow().getDecorView();
        View mic = byDesc(decor, "Pause or resume listening");
        assertNotNull("the coral mic carries its description", mic);
        // pause: the caption flips + the pill reads Paused (no text discard)
        Editable before = null;
        List<EditText> eds = new ArrayList<>();
        collectEdits(decor, eds);
        if (!eds.isEmpty()) before = eds.get(0).getText();
        mic.performClick();
        assertTrue("the caption flips to resume", hasText(decor, "Tap to resume"));
        assertTrue("the pill reads Paused", hasText(decor, "Paused"));
        if (before != null)
            assertEquals("pausing never discards the transcript",
                    before.toString(), eds.get(0).getText().toString());
        // resume: back to listening
        mic.performClick();
        assertTrue(hasText(decor, "Tap to pause"));
    }

    @Test
    public void clearEmptiesTheTranscript() {
        Dialog d = sheet();
        View decor = d.getWindow().getDecorView();
        List<EditText> eds = new ArrayList<>();
        collectEdits(decor, eds);
        EditText et = eds.get(0);
        et.setText("some live words");
        View clear = findButton(decor, "Clear");
        assertNotNull(clear);
        clear.performClick();
        assertEquals("Clear empties the transcript", "", et.getText().toString());
    }

    private static View findButton(View root, String label) {
        if (root instanceof Button && label.contentEquals(((Button) root).getText()))
            return root;
        if (root instanceof ViewGroup) {
            ViewGroup g = (ViewGroup) root;
            for (int i = 0; i < g.getChildCount(); i++) {
                View r = findButton(g.getChildAt(i), label);
                if (r != null) return r;
            }
        }
        return null;
    }

    /** v1.4.37-beta113 (P3, zai-B review fix) — THE MIC IS THE EDIT DOOR'S
     * EXIT, never a listening toggle: before the fix the mic's resume
     * branch restarted the engine under the OPEN editor, letting live
     * partials clobber the user's in-progress edits (and the System
     * lane's onResults could deliver the ENGINE's text, discarding the
     * open edit session). The exit stays PAUSED and the edits survive —
     * the edited text becomes the TinyASR resume base. */
    @Test
    public void micDuringEdit_exitsEditMode_staysPaused_andKeepsTheEdits() {
        Dialog d = sheet();
        View decor = d.getWindow().getDecorView();
        List<EditText> eds = new ArrayList<>();
        collectEdits(decor, eds);
        EditText et = eds.get(0);
        // enter the edit mode: the transcript becomes an open editor
        et.performClick();
        assertTrue("tapping the text opens the editor", et.isFocusable());
        et.setText("my fixed words");
        // the mic during edit: closes the editor, does NOT resume listening
        View mic = byDesc(decor, "Pause or resume listening");
        assertNotNull(mic);
        mic.performClick();
        assertFalse("the editor closed (read-only again)", et.isFocusable());
        assertTrue("the pill reads Paused", hasText(decor, "Paused"));
        assertTrue("the caption invites the resume", hasText(decor, "Tap to resume"));
        assertEquals("the user's edits survive the mic tap",
                "my fixed words", et.getText().toString());
    }

    /** v1.4.37-beta114 (P1 review, zai-B) — THE MID-SESSION TAP GUARD. The
     * P1 always-route law restarted the engine when the owner tapped the
     * half that was ALREADY the active engine mid-utterance — startTiny
     * wipes tinyCommitted (and runOnlineLane resets the sys memory),
     * silently clearing the live transcript. Tapping the active half with
     * a LIVE lane is a no-op now (the pill re-asserts); a dead lane still
     * routes (the stuck-pill fix holds). Drives the REAL overlay with the
     * live-lane state injected through the house reflection door (a
     * never-started TinyAsr.Capture + committed words in the buffer). */
    @Test
    public void segmentTap_onTheActiveHalfMidSession_neverClearsTheTranscript() throws Exception {
        a = Robolectric.buildActivity(android.app.Activity.class).setup().get();
        Shadows.shadowOf(a.getApplication()).grantPermissions(
                android.Manifest.permission.RECORD_AUDIO);
        Class<?> ov = Class.forName("com.bolt.browser.util.VoiceSearch$VoiceOverlay");
        java.lang.reflect.Constructor<?> ctor = ov.getDeclaredConstructor(
                android.app.Activity.class, boolean.class,
                java.util.function.Consumer.class, java.util.function.Consumer.class);
        ctor.setAccessible(true);
        Object overlay = ctor.newInstance(a, false,
                (java.util.function.Consumer<String>) s -> {}, null);
        java.lang.reflect.Method show = ov.getDeclaredMethod("show");
        show.setAccessible(true);
        show.invoke(overlay);
        org.robolectric.shadows.ShadowLooper.idleMainLooper();
        Dialog d = ShadowDialog.getLatestDialog();
        assertNotNull(d);
        View decor = d.getWindow().getDecorView();

        // inject a LIVE TinyASR lane: a never-started Capture (no mic, no
        // native engine — the guard only checks it is non-null) + committed
        // words in the buffer
        Object cap = new TinyAsr.Capture(f -> null, (arr, n) -> null, null);
        java.lang.reflect.Field capF = ov.getDeclaredField("tinyCapture");
        capF.setAccessible(true);
        capF.set(overlay, cap);
        java.lang.reflect.Field comF = ov.getDeclaredField("tinyCommitted");
        comF.setAccessible(true);
        StringBuilder committed = (StringBuilder) comF.get(overlay);
        committed.setLength(0);
        committed.append("hello live words");

        // TinyASR is the ACTIVE engine (the default) with a live lane ->
        // tapping ITS half must NOT restart (the restart zeroes the buffer)
        View tinyLabel = findTextView(decor, "TinyASR");
        assertNotNull(tinyLabel);
        View tinyHalf = (View) tinyLabel.getParent();
        tinyHalf.performClick();
        org.robolectric.shadows.ShadowLooper.idleMainLooper();
        assertEquals("tapping the ACTIVE half mid-session keeps the transcript",
                "hello live words", committed.toString());

        // the mirrored System guard: System active + a live recognizer ->
        // tapping ITS half keeps the visible text (runOnlineLane would
        // reset it to a fresh Listening…)
        TinyAsr.setActive(a, false);
        capF.set(overlay, null);
        java.lang.reflect.Field srF = ov.getDeclaredField("sysSr");
        srF.setAccessible(true);
        srF.set(overlay, android.speech.SpeechRecognizer.createSpeechRecognizer(a));
        List<EditText> eds = new ArrayList<>();
        collectEdits(decor, eds);
        eds.get(0).setText("sys live words");
        View sysLabel = findTextView(decor, "System");
        assertNotNull(sysLabel);
        sysLabel.performClick();
        org.robolectric.shadows.ShadowLooper.idleMainLooper();
        assertEquals("tapping the ACTIVE System half mid-session keeps the text",
                "sys live words", eds.get(0).getText().toString());

        // a DEAD lane still routes (the stuck-pill fix holds): no capture,
        // TinyASR active, model absent -> the tap re-routes to the offer
        TinyAsr.setActive(a, true);
        srF.set(overlay, null);
        eds.get(0).setText("stale state");
        tinyHalf.performClick();
        org.robolectric.shadows.ShadowLooper.idleMainLooper();
        assertFalse("a dead lane still re-routes (the download offer replaces the state)",
                "stale state".contentEquals(eds.get(0).getText()));
    }
}
