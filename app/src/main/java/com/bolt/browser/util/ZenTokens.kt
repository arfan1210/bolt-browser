package com.bolt.browser.util

import android.content.Context
import android.graphics.drawable.GradientDrawable

/**
 * v1.4.37-beta6 (WIP 7, P1) — THE ZEN DESIGN TOKENS (the single source of
 * truth for the calm, frameless, single-surface redesign — the Zen
 * UI-overhaul round that replaces the neon "Obsidian Voltage" language of
 * wip6 with warm neutrals).
 *
 * THE PALETTE LAW: Warm Neutrals everywhere. The neon cyan (#38BDF8), the
 * electric indigo pair and the icy blue-blacks (#0E0E1A / #FAFAFF) are
 * GONE; the accent is ONE calm terracotta per mode (dark #E8846B, light
 * #D4644A) and the private/incognito accent is a muted violet #A78BFA.
 *
 * THE SPATIAL & SHAPE LAW (enforced globally):
 *   screen horizontal padding 16dp; card padding 16dp x 14dp;
 *   item gap 8dp; section gap 20dp; radii 16dp cards / 24dp sheets /
 *   999dp capsules; 0dp elevation and 0 drop-shadows EVERYWHERE —
 *   surfaces separate strictly with 1px hairlines
 *   ([hairline]); never nest bordered cards inside bordered cards.
 *
 * This object is intentionally dependency-free (plain Ints + dp math via
 * Fx) so every Java caller reads it directly; Volt.kt's constants now
 * DELEGATE here (the capsule/deck/start-page call sites keep compiling),
 * and Fx/GlassAdapt/Ui/LockActivity paint from the same values.
 */
object ZenTokens {

    // ---------------- Dark theme (warm obsidian) ----------------
    /** Canvas — the screen behind everything. */
    const val CANVAS_DARK = 0xFF131315.toInt()
    /** Card surface — grouped inset cards on the canvas. */
    const val CARD_DARK = 0xFF1C1C1F.toInt()
    /** Elevated pill / input surface. */
    const val ELEVATED_DARK = 0xFF252529.toInt()
    /** Hairline — 1px separators (9% white). */
    const val HAIRLINE_DARK = 0x18FFFFFF
    /** Primary text. */
    const val TEXT_DARK = 0xFFF2F1EE.toInt()
    /** Secondary text. */
    const val TEXT2_DARK = 0xFF9B9A97.toInt()
    /** The calm accent (dark mode). */
    const val ACCENT_DARK = 0xFFE8846B.toInt()

    // ---------------- Light theme (warm paper) ----------------
    const val CANVAS_LIGHT = 0xFFF6F5F2.toInt()
    const val CARD_LIGHT = 0xFFFFFFFF.toInt()
    const val ELEVATED_LIGHT = 0xFFECEAE4.toInt()
    const val HAIRLINE_LIGHT = 0x14000000
    const val TEXT_LIGHT = 0xFF1A1A1C.toInt()
    const val TEXT2_LIGHT = 0xFF6B6A66.toInt()
    const val ACCENT_LIGHT = 0xFFD4644A.toInt()

    // ---------------- Private / incognito accent (muted violet) ----------------
    const val ACCENT_INCOGNITO = 0xFFA78BFA.toInt()

    // ---------------- The translucent chrome fills (the floating capsule) ---------
    /** warm 80%-translucent obsidian glass (the floating capsule, dark). */
    const val GLASS_DARK = 0xCC1C1C1F.toInt()
    /** warm 80%-translucent paper glass (the floating capsule, light). */
    const val GLASS_LIGHT = 0xCCF6F5F2.toInt()

    // ---------------- Spatial & shape rules (dp) ----------------
    const val PAD_SCREEN_DP = 16
    const val PAD_CARD_H_DP = 16
    const val PAD_CARD_V_DP = 14
    const val GAP_ITEM_DP = 8
    const val GAP_SECTION_DP = 20
    const val RADIUS_CARD_DP = 16
    const val RADIUS_SHEET_DP = 24
    const val RADIUS_PILL_DP = 999

    // ---------------- readers ----------------
    @JvmStatic fun dark(c: Context): Boolean =
            com.bolt.browser.util.Prefs.get(c).isDark()

    @JvmStatic fun canvas(c: Context): Int =
            if (dark(c)) CANVAS_DARK else CANVAS_LIGHT

    @JvmStatic fun card(c: Context): Int =
            if (dark(c)) CARD_DARK else CARD_LIGHT

    @JvmStatic fun elevated(c: Context): Int =
            if (dark(c)) ELEVATED_DARK else ELEVATED_LIGHT

    @JvmStatic fun hairline(c: Context): Int =
            if (dark(c)) HAIRLINE_DARK else HAIRLINE_LIGHT

    @JvmStatic fun textPrimary(c: Context): Int =
            if (dark(c)) TEXT_DARK else TEXT_LIGHT

    @JvmStatic fun textSecondary(c: Context): Int =
            if (dark(c)) TEXT2_DARK else TEXT2_LIGHT

    /**
     * the ONE calm accent for the current mode.
     *
     * v1.4.37-beta10 (P3) — THE THEME-ACCORDANCE LAW (the maintainer's
     * field ask: "tabs highlight animation does not change to match the
     * other themes of the browser"): the zen accent READS the live
     * resolved accent (Fx.accent — the skin's signature in Auto mode, the
     * user's picked color otherwise) instead of pinning the Zen skin's
     * terracotta. Every zen surface that paints from this token — the
     * Arc-Pulse halo, the Lightning FX, the hint popup, the compact grid,
     * the Volt accent arms — follows the browser's theme exactly; on the
     * Zen skin itself the value is byte-identical (Fx.skinAccent mirrors
     * ACCENT_DARK/ACCENT_LIGHT), so the default look does not move.
     */
    @JvmStatic fun accent(c: Context): Int = Fx.accent(c)

    /** the private/incognito accent (both modes — muted violet). */
    @JvmStatic fun incognitoAccent(c: Context): Int = ACCENT_INCOGNITO

    /**
     * a readable glyph color ON the accent fill — delegated to Fx's
     * contrast-aware reader (a LIGHT accent — Mono's paper — flips to the
     * near-black label; the theme-accordance law's other half).
     */
    @JvmStatic fun onAccent(c: Context): Int = Fx.onAccent(c)

    // ---------------- drawables (Robolectric-safe: plain shapes) ----------------

    /**
     * A grouped inset CARD: the card surface, a 16dp radius, and the 1px
     * hairline (the ONLY separator — 0dp elevation by law). [radiusDp]
     * defaults to [RADIUS_CARD_DP]; 999 = the capsule/pill.
     */
    @JvmStatic
    @JvmOverloads
    fun cardBg(c: Context, radiusDp: Int = RADIUS_CARD_DP): GradientDrawable {
        val g = GradientDrawable()
        g.setColor(card(c))
        g.setCornerRadius(Fx.dp(c, radiusDp).toFloat())
        g.setStroke(Math.max(1, Fx.dp(c, 1)), hairline(c))
        return g
    }

    /**
     * The ELEVATED PILL (quick-toggle pills, inputs, the count chip): the
     * elevated surface in a full capsule with the hairline.
     */
    @JvmStatic fun pillBg(c: Context): GradientDrawable {
        val g = GradientDrawable()
        g.setColor(elevated(c))
        g.setCornerRadius(Fx.dp(c, RADIUS_PILL_DP).toFloat())
        g.setStroke(Math.max(1, Fx.dp(c, 1)), hairline(c))
        return g
    }

    /**
     * The SHEET background: the card surface with a 24dp top radius and
     * the hairline rim (Zen sheets — used by Ui's zen sheet arms).
     */
    @JvmStatic fun sheetBg(c: Context): GradientDrawable {
        val g = GradientDrawable()
        val r = Fx.dp(c, RADIUS_SHEET_DP).toFloat()
        g.setColor(card(c))
        g.setCornerRadii(floatArrayOf(r, r, r, r, 0f, 0f, 0f, 0f))
        g.setStroke(Math.max(1, Fx.dp(c, 1)), hairline(c))
        return g
    }

    /** an internal hairline DIVIDER view (1px, full width) for grouped cards. */
    @JvmStatic fun divider(c: Context): GradientDrawable {
        val g = GradientDrawable()
        g.setColor(hairline(c))
        // a 1px sheet: GradientDrawable has no exact-height concept; the
        // caller sets the view height to max(1, dp(1)) — this is the fill.
        g.setCornerRadius(0f)
        return g
    }
}
