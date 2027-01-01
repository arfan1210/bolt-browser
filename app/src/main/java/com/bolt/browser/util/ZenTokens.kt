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
    // v1.4.37-beta15 (P3) — THE LIST-GROUP BREATHING LAW (the maintainer's
    // field ask: "in the deep settings, increase the gap between the
    // lists a bit"): the gap a grouped card opens with grows 8 -> 10dp
    // and the section gap (the air between one list's last row and the
    // next list's label) grows 20 -> 26dp — the groups read as separate
    // cards with real air between them.
    // v1.4.37-beta16 (P3) — THE BREATHING ROUND 2 (the maintainer's field
    // verdict on beta15: "the lists in deep settings don't have any more
    // vertical space, so still feels too tightly packed"): the beta15
    // step was too shy to read as breathing — the group gap doubles to
    // 16dp and the section gap grows to 38dp (a full 30% more than
    // beta15, more than double the pre-beta15 air), so one list's card
    // visibly separates from the next instead of reading as one
    // continuous column.
    // v1.4.37-beta17 (P2) — THE ONE-RHYTHM LIST LAW (the maintainer's
    // ask: "make the line spaces between the lists a bit more
    // consistent in the deep settings"): the NUMBERS hold; the law is
    // CONSISTENCY — every list surface (BaseListActivity's decoration
    // AND the zen screens' margins) renders the same rhythm from these
    // two tokens: 16dp between rows/cards/label-to-content, 38dp
    // between lists. The label itself carries no air of its own (a
    // pure text component — Ui.sectionLabel).
    const val GAP_ITEM_DP = 16
    const val GAP_SECTION_DP = 38
    const val RADIUS_CARD_DP = 16
    const val RADIUS_SHEET_DP = 24
    const val RADIUS_PILL_DP = 999

    // ---------------- readers ----------------
    @JvmStatic fun dark(c: Context): Boolean =
            com.bolt.browser.util.Prefs.get(c).isDark()

    // ---------------- v1.4.37-beta13 (P6) THE SKIN-ACCORDANCE LAW ----------------
    // The per-skin zen SURFACE families (the maintainer's field ask: "I am
    // currently in aura theme, there is a wide variety of shades of purple
    // used in different places breaking immersion, check other modes and
    // fix. You can use similar but different shades for buttons/lists/
    // borders etc as seems nice"). THE CORPSE: every zen surface (the
    // sheets, the tiles, the menus, the editors) painted the SKIN-5 (Zen)
    // WARM NEUTRALS regardless of the live skin — on Aura the zen sheets
    // sat warm-grey against the browser's violet, a family of shades that
    // had nothing to do with each other. THE LAW: every skin now reads ITS
    // OWN family — the same calm zen HIERARCHY (canvas < card < elevated,
    // the hairline rim, the text pair — "similar but different shades for
    // buttons/lists/borders") in the SKIN'S OWN HUE, derived from its
    // palette. The Zen skin's own values are byte-identical (the constants
    // stay the single source for skin 5; Volt's delegations and every
    // reader follow the skin exactly).

    /** one skin's zen surface family (the reader's model). */
    private class Family(
            val canvas: Int, val card: Int, val elevated: Int,
            val hairline: Int, val text: Int, val text2: Int, val glass: Int)

    /** the live skin's id (5 = the Zen default). */
    private fun skinId(c: Context): Int =
            try { com.bolt.browser.util.Prefs.get(c).skin() } catch (t: Throwable) { 5 }

    private fun familyFor(c: Context, d: Boolean): Family {
        return when (skinId(c)) {
            0 -> if (d) Family(   // Classic — the cool neutrals
                    0xFF0E0E13.toInt(), 0xFF1A1A22.toInt(), 0xFF26262F.toInt(),
                    0x1CFFFFFF, 0xFFEDEDF2.toInt(), 0xFF9A9AA8.toInt(),
                    0xCC1A1A22.toInt())
                else Family(
                    0xFFFAFAFD.toInt(), 0xFFFFFFFF.toInt(), 0xFFEDEDF4.toInt(),
                    0x15000000, 0xFF1B1B20.toInt(), 0xFF6E6E7A.toInt(),
                    0xCCFAFAFD.toInt())
            1 -> if (d) Family(   // Aura — the violet glass family (the field report's skin)
                    0xFF0C0A1E.toInt(), 0xFF16122B.toInt(), 0xFF1E1A38.toInt(),
                    0x1CFFFFFF, 0xFFF2EFFF.toInt(), 0xFFC6B9F5.toInt(),
                    0xCC16122B.toInt())
                else Family(
                    0xFFF4F1FD.toInt(), 0xFFFFFFFF.toInt(), 0xFFECE9F9.toInt(),
                    0x15221A3E, 0xFF221A3E.toInt(), 0xFF6F6793.toInt(),
                    0xCCF4F1FD.toInt())
            2 -> if (d) Family(   // Mono — the true-blacks
                    0xFF000000.toInt(), 0xFF0A0A0A.toInt(), 0xFF181818.toInt(),
                    0x1FFFFFFF, 0xFFFFFFFF.toInt(), 0xFF8F8F8F.toInt(),
                    0xCC0A0A0A.toInt())
                else Family(
                    0xFFFFFFFF.toInt(), 0xFFFFFFFF.toInt(), 0xFFF1F1F1.toInt(),
                    0x14000000, 0xFF0A0A0A.toInt(), 0xFF767676.toInt(),
                    0xCCFFFFFF.toInt())
            3 -> if (d) Family(   // Origins — the warm umber family
                    0xFF1B150E.toInt(), 0xFF281F15.toInt(), 0xFF362A1C.toInt(),
                    0x1CFFFFFF, 0xFFF2E8D6.toInt(), 0xFFB09C77.toInt(),
                    0xCC281F15.toInt())
                else Family(
                    0xFFF0E9DB.toInt(), 0xFFFAF5EA.toInt(), 0xFFE5DCC8.toInt(),
                    0x143D3223, 0xFF3D3223.toInt(), 0xFF8C7F65.toInt(),
                    0xCCF0E9DB.toInt())
            4 -> if (d) Family(   // Pulse — the deep-indigo family
                    0xFF131033.toInt(), 0xFF201B4E.toInt(), 0xFF322A66.toInt(),
                    0x1CFFFFFF, 0xFFF0EDFF.toInt(), 0xFF9B93E8.toInt(),
                    0xCC201B4E.toInt())
                else Family(
                    0xFFF1EFFE.toInt(), 0xFFFFFFFF.toInt(), 0xFFE6E2FF.toInt(),
                    0x14221B47, 0xFF221B47.toInt(), 0xFF6F6A9C.toInt(),
                    0xCCF1EFFE.toInt())
            else -> if (d) Family(   // Zen (5) — the warm neutrals, unchanged
                    CANVAS_DARK, CARD_DARK, ELEVATED_DARK,
                    HAIRLINE_DARK, TEXT_DARK, TEXT2_DARK, GLASS_DARK)
                else Family(
                    CANVAS_LIGHT, CARD_LIGHT, ELEVATED_LIGHT,
                    HAIRLINE_LIGHT, TEXT_LIGHT, TEXT2_LIGHT, GLASS_LIGHT)
        }
    }

    private fun family(c: Context): Family = familyFor(c, dark(c))

    @JvmStatic fun canvas(c: Context): Int = family(c).canvas

    /** the skin's canvas for an EXPLICIT lightness (the adaptive glass
     *  paints both families by the PAGE's verdict, not the app mode). */
    @JvmStatic fun canvasOf(c: Context, dark: Boolean): Int =
            familyFor(c, dark).canvas

    /** the skin's hairline for an explicit lightness. */
    @JvmStatic fun hairlineOf(c: Context, dark: Boolean): Int =
            familyFor(c, dark).hairline

    @JvmStatic fun card(c: Context): Int = family(c).card

    @JvmStatic fun elevated(c: Context): Int = family(c).elevated

    @JvmStatic fun hairline(c: Context): Int = family(c).hairline

    @JvmStatic fun textPrimary(c: Context): Int = family(c).text

    @JvmStatic fun textSecondary(c: Context): Int = family(c).text2

    /** the translucent zen GLASS for the live skin (the capsule's fill). */
    @JvmStatic fun glass(c: Context): Int = family(c).glass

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
