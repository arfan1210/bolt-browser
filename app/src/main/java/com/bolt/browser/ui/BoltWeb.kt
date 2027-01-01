package com.bolt.browser.ui

import android.content.Context
import android.view.ActionMode
import android.webkit.WebView

/**
 * v1.3.38 — the content WebView as its own class (menu item 10's selection
 * bubble actions; new code → Kotlin per the README language rule).
 *
 * The ONLY reason this class exists: text-selection ActionModes are started
 * BY the WebView through View.startActionMode — overriding it here is the
 * one interception point where our selection-action items can join the
 * system's floating menu (Search / Translate / Copy / QR beam, via
 * SelectionActions). Every Tab's WebView is built through Tab.buildWeb,
 * which instantiates BoltWeb instead of plain WebView — no other
 * behavior changes.
 *
 * v1.3.39 — LINK PREVIEW CARDS (menu-3 #4) ride the browser's existing
 * long-press hit-test handler (BrowserActivity.handleLongPress routes
 * SRC_ANCHOR presses to util/LinkPreview); no extra touch tracking here —
 * one long-press, one popup.
 *
 * v1.3.78 — THE FRESH-RECT GUARANTEE (the field report: "when I select
 * something like text by holding, the cut, copy, select all menu for some
 * reason appear at the very top of the screen, far from the text I
 * selected"). The FloatingActionMode positions its toolbar from the
 * selection rect Chromium reports at creation time — and after the
 * keyboard/inset resize churn a heavy session produces, that first rect
 * can be stale (mapped against a viewport the renderer has since
 * re-laid-out), which clamps the toolbar to the window's top. The
 * ActionMode's own invalidateContentRect() re-asks the callback (and
 * repositions the popup against the CURRENT view geometry); posting it
 * twice after start lets the correct rect land once the selection has
 * settled. Harmless when the first rect was already right — the rect
 * just re-reports identical.
 */
open class BoltWeb(context: Context) : WebView(context) {

    /** set by the browser; wraps every selection ActionMode callback. */
    @JvmField var actionModeWrapper: ((ActionMode.Callback) -> ActionMode.Callback)? = null

    /** v1.4.37-beta2 (P6) — a text-selection ActionMode is LIVE (set true
     *  in startActionMode when a mode opens, false in SelectionActions'
     *  onDestroyActionMode): the pull-to-refresh gate reads this — a
     *  selection must never turn into a refresh. */
    @JvmField var actionModeActive = false

    // ------------------------------------------------------------ v1.4.37-beta35 (P7)
    // THE AUTOFILL STRUCTURE DIAG (the field: "are your diagnostics not
    // able to pinpoint the issues?" — the pw-fill ladder's missing rungs):
    // the framework asking the WebView for its (virtual) autofill structure
    // is the PROOF the opt-in reached the view; the commit itself still
    // names its fate through the pw google filled/nofill lines. Deduped —
    // one line per 4 s per view.

    private var lastAfDiag = 0L

    override fun onProvideAutofillVirtualStructure(
            structure: android.view.ViewStructure, flags: Int) {
        super.onProvideAutofillVirtualStructure(structure, flags)
        afDiag("virt")
    }

    override fun onProvideAutofillStructure(
            structure: android.view.ViewStructure, flags: Int) {
        super.onProvideAutofillStructure(structure, flags)
        afDiag("top")
    }

    private fun afDiag(kind: String) {
        try {
            val now = android.os.SystemClock.uptimeMillis()
            if (now - lastAfDiag < 4000L) return
            lastAfDiag = now
            com.bolt.browser.util.Diag.log(
                    context.applicationContext, "af structure kind=" + kind)
        } catch (_: Throwable) {}
    }

    override fun startActionMode(callback: ActionMode.Callback): ActionMode? {
        val w = actionModeWrapper
        val mode = if (w != null) super.startActionMode(w.invoke(callback))
                else super.startActionMode(callback)
        freshRect(mode)
        if (mode != null) actionModeActive = true
        return mode
    }

    override fun startActionMode(callback: ActionMode.Callback, type: Int): ActionMode? {
        val w = actionModeWrapper
        val mode = if (w != null) super.startActionMode(w.invoke(callback), type)
                else super.startActionMode(callback, type)
        freshRect(mode)
        if (mode != null) actionModeActive = true
        return mode
    }

    /** v1.3.78 — ask the ActionMode to re-read its content rect once the
     *  selection (and any concurrent layout) has settled. */
    private fun freshRect(mode: ActionMode?) {
        if (mode == null) return
        post { try { mode.invalidateContentRect() } catch (_: Throwable) {} }
        postDelayed({ try { mode.invalidateContentRect() } catch (_: Throwable) {} }, 350)
    }

    // ------------------------------------------------------------ v1.4.37-beta76 (T3)
    // THE WEBVIEW INPUT PROBE (the brain's beta76 brief: the center-tap
    // drop needed the WebView-level arrival witness — the page-side
    // pointerup counter alone cannot tell a dispatch drop from a synth
    // miss). The DOWN/UP arrival stamps: monotonic counters stamped in
    // onTouchEvent BEFORE the super call (observation only — the delivery
    // is never altered, the super's own answer returns untouched; a view
    // whose onTouchEvent runs AT ALL has received the input, whatever it
    // does next). The touch-drop diagnostic reads the DOWN counter around
    // a tap (the baseline before the child delivery at the DOWN-note, the
    // re-read at the ~800 ms check): advanced = the input ARRIVED at the
    // WebView (arrived=1); unchanged = it never did (the dispatch-drop
    // class). The UP counter rides beside it (the release witness — a
    // future round's read).
    // v1.4.37-beta77 (T2) — THE UP WITNESS READ: the drop-check now reads
    // the UP counter the same baseline/re-read way (the 'touch synth'
    // line's up= bit): the UP that never reaches the WebView names the
    // release-consumed class against the renderer-synth one (up=1, no
    // page pointerup). The stamps stay observation-only.

    @JvmField var inputDownSeq = 0L
    @JvmField var inputUpSeq = 0L

    override fun onTouchEvent(event: android.view.MotionEvent): Boolean {
        try {
            val a = event.actionMasked
            if (a == android.view.MotionEvent.ACTION_DOWN) inputDownSeq++
            else if (a == android.view.MotionEvent.ACTION_UP) inputUpSeq++
        } catch (_: Throwable) {}
        return super.onTouchEvent(event)
    }
}
