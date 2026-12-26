package com.bolt.browser.util

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RadialGradient
import android.graphics.Shader
import android.widget.HorizontalScrollView
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import java.io.File
import java.io.FileOutputStream
import kotlin.math.min
import kotlin.math.sin

/**
 * v1.3.39 — BUILT-IN ABSTRACT WALLPAPERS (new code → Kotlin).
 *
 * Field request: "give some nice default home wallpapers to choose from
 * (abstract patterns for dark mode and light modes, around 5 wallpapers
 * should suffice)."
 *
 * Ten patterns, rendered for BOTH lightnesses: five icon-themed presets
 * (Volt, Pika, Wizard, Frost, Neon) port the AI Studio wallpaper art, while
 * Dawn, Tide, Orbit, Grid and Shards retain the original native set. All are
 * procedural and saved through the SAME wallpaper.jpg slot as custom photos,
 * so existing dim/blur/crop controls continue to work.
 */
object DefaultWallpapers {

    val NAMES = arrayOf("Volt", "Pika", "Wizard", "Frost", "Neon",
            "Dawn", "Tide", "Orbit", "Grid", "Shards")

    // {dark A, dark B, light A, light B} — base gradient ends
    private val PALETTES = arrayOf(
            intArrayOf(0xFF0A1C45.toInt(), 0xFF060B1E.toInt(), 0xFF1D4ED8.toInt(), 0xFF2563EB.toInt()), // Volt
            intArrayOf(0xFF423007.toInt(), 0xFF181104.toInt(), 0xFFFEF08A.toInt(), 0xFFFDE047.toInt()), // Pika
            intArrayOf(0xFF1E1138.toInt(), 0xFF0C071B.toInt(), 0xFF3B1E6D.toInt(), 0xFF1E1138.toInt()), // Wizard
            intArrayOf(0xFF081226.toInt(), 0xFF0D2B4C.toInt(), 0xFF16355B.toInt(), 0xFF38BDF8.toInt()), // Frost
            intArrayOf(0xFF050712.toInt(), 0xFF120926.toInt(), 0xFF0B0F24.toInt(), 0xFF1D1138.toInt()), // Neon
            intArrayOf(0xFF221A3E.toInt(), 0xFF0B0B12.toInt(), 0xFFF6E7FF.toInt(), 0xFFEDE6FA.toInt()), // Dawn
            intArrayOf(0xFF0E2A33.toInt(), 0xFF08131A.toInt(), 0xFFDDF3F7.toInt(), 0xFFE8F1F6.toInt()), // Tide
            intArrayOf(0xFF251436.toInt(), 0xFF0D0A1A.toInt(), 0xFFFDE9F2.toInt(), 0xFFF0E8F8.toInt()), // Orbit
            intArrayOf(0xFF152318.toInt(), 0xFF0A0F0B.toInt(), 0xFFE9F4E6.toInt(), 0xFFEFF4EC.toInt()), // Grid
            intArrayOf(0xFF301B18.toInt(), 0xFF120908.toInt(), 0xFFFBEADF.toInt(), 0xFFF4E7DC.toInt())  // Shards
    )

    // {dark accent 1, dark accent 2, light accent 1, light accent 2}
    private val ICON_INKS = arrayOf(
            intArrayOf(0xFF38BDF8.toInt(), 0xFF2563EB.toInt(), 0xFFE0F2FE.toInt(), 0xFF38BDF8.toInt()),
            intArrayOf(0xFFFACC15.toInt(), 0xFFEF4444.toInt(), 0xFFFFFFFF.toInt(), 0xFFF59E0B.toInt()),
            intArrayOf(0xFFFDE047.toInt(), 0xFF9333EA.toInt(), 0xFFFEF08A.toInt(), 0xFFA855F7.toInt()),
            intArrayOf(0xFFE0F2FE.toInt(), 0xFF38BDF8.toInt(), 0xFFFFFFFF.toInt(), 0xFFBAE6FD.toInt()),
            intArrayOf(0xFF22D3EE.toInt(), 0xFFE879F9.toInt(), 0xFF22D3EE.toInt(), 0xFFF43F5E.toInt())
    )

    /** render pattern [idx] (dark or light) into a w×h bitmap. */
    @JvmStatic
    fun render(c: Context, idx: Int, dark: Boolean, w: Int, h: Int): Bitmap {
        val i = ((idx % NAMES.size) + NAMES.size) % NAMES.size
        val pal = PALETTES[i]
        val a = if (dark) pal[0] else pal[2]
        val b = if (dark) pal[1] else pal[3]
        val bmp = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888)
        val cv = Canvas(bmp)
        val p = Paint(Paint.ANTI_ALIAS_FLAG)

        p.shader = android.graphics.LinearGradient(0f, 0f, w * 0.25f, h.toFloat(), a, b,
                Shader.TileMode.CLAMP)
        cv.drawRect(0f, 0f, w.toFloat(), h.toFloat(), p)
        p.shader = null

        val aa = if (dark) 0x4C else 0x5E
        // v1.4.37-beta7 (P6) — THE WARM HARMONIZATION (the field audit: the
        // old violet/teal accents clashed with the Zen warm obsidian/paper
        // + terracotta): the pattern inks ride the SAME warm family the
        // tokens own — the muted violet stays (the private accent's
        // cousin), the teal becomes the warm amber companion.
        val secondary = if (i < ICON_INKS.size) ICON_INKS[i][if (dark) 0 else 2]
                else if (dark) 0xFF9A7BFF.toInt() else 0xFF7B5CFF.toInt()
        val tertiary = if (i < ICON_INKS.size) ICON_INKS[i][if (dark) 1 else 3]
                else if (dark) ZenTokens.ACCENT_DARK else ZenTokens.ACCENT_LIGHT
        when (i) {
            0 -> volt(cv, w, h, secondary, tertiary)
            1 -> meadow(cv, w, h, secondary, tertiary, dark)
            2 -> arcane(cv, w, h, secondary, tertiary)
            3 -> himalaya(cv, w, h, secondary, tertiary)
            4 -> prism(cv, w, h, secondary, tertiary)
            5 -> dawn(cv, w, h, secondary, tertiary, aa)
            6 -> tide(cv, w, h, secondary, tertiary, aa, dark)
            7 -> orbit(cv, w, h, secondary, tertiary, aa)
            8 -> grid(cv, w, h, secondary, tertiary, aa)
            else -> shards(cv, w, h, secondary, tertiary, aa)
        }
        return bmp
    }

    private fun alphaOf(rgb: Int, alpha: Int): Int = (rgb and 0x00FFFFFF) or (alpha shl 24)

    private fun polygon(cv: Canvas, p: Paint, points: FloatArray) {
        val path = Path()
        path.moveTo(points[0], points[1])
        var i = 2
        while (i < points.size) {
            path.lineTo(points[i], points[i + 1])
            i += 2
        }
        path.close()
        cv.drawPath(path, p)
    }

    /** Volt: bright radial charge, a quiet bolt watermark, and diagonal traces. */
    private fun volt(cv: Canvas, w: Int, h: Int, blue: Int, cyan: Int) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        val r = min(w, h) * 0.62f
        p.shader = RadialGradient(w * 0.68f, h * 0.22f, r,
                alphaOf(cyan, 0x62), alphaOf(cyan, 0), Shader.TileMode.CLAMP)
        cv.drawCircle(w * 0.68f, h * 0.22f, r, p)
        p.shader = RadialGradient(w * 0.25f, h * 0.82f, r * 0.9f,
                alphaOf(blue, 0x55), alphaOf(blue, 0), Shader.TileMode.CLAMP)
        cv.drawCircle(w * 0.25f, h * 0.82f, r * 0.9f, p)
        p.shader = null
        p.color = alphaOf(0xFFFFFFFF.toInt(), 0x12)
        polygon(cv, p, floatArrayOf(w * .64f, h * .12f, w * .80f, h * .12f,
                w * .68f, h * .35f, w * .80f, h * .35f, w * .54f, h * .58f,
                w * .61f, h * .39f, w * .48f, h * .39f))
        p.style = Paint.Style.STROKE
        p.strokeWidth = maxOf(1f, w * 0.0025f)
        p.color = alphaOf(cyan, 0x35)
        val traces = Path().apply {
            moveTo(-w * .02f, h * .72f); lineTo(w * .30f, h * .52f)
            lineTo(w * .52f, h * .62f); lineTo(w * 1.02f, h * .36f)
        }
        cv.drawPath(traces, p)
        p.strokeWidth *= .6f
        p.color = alphaOf(0xFFFFFFFF.toInt(), 0x24)
        val trace2 = Path().apply {
            moveTo(-w * .02f, h * .80f); lineTo(w * .34f, h * .58f)
            lineTo(w * .54f, h * .68f); lineTo(w * 1.02f, h * .42f)
        }
        cv.drawPath(trace2, p)
    }

    /** Pika: warm sun glow, soft cheek lights and a stepped tail-bolt motif. */
    private fun meadow(cv: Canvas, w: Int, h: Int, gold: Int, ember: Int, dark: Boolean) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        val r = min(w, h) * .62f
        p.shader = RadialGradient(w * .5f, h * .20f, r,
                alphaOf(gold, if (dark) 0x52 else 0x78), alphaOf(gold, 0), Shader.TileMode.CLAMP)
        cv.drawCircle(w * .5f, h * .20f, r, p)
        for (x in floatArrayOf(w * .12f, w * .88f)) {
            p.shader = RadialGradient(x, h * .82f, min(w, h) * .26f,
                    alphaOf(ember, if (dark) 0x36 else 0x45), alphaOf(ember, 0), Shader.TileMode.CLAMP)
            cv.drawCircle(x, h * .82f, min(w, h) * .26f, p)
        }
        p.shader = null
        p.color = alphaOf(gold, if (dark) 0x20 else 0x38)
        polygon(cv, p, floatArrayOf(w * .60f, h * .22f, w * .80f, h * .22f,
                w * .74f, h * .32f, w * .65f, h * .32f, w * .69f, h * .39f,
                w * .59f, h * .39f, w * .61f, h * .47f, w * .52f, h * .47f,
                w * .53f, h * .38f, w * .62f, h * .38f, w * .59f, h * .30f,
                w * .55f, h * .30f))
        p.style = Paint.Style.STROKE
        p.strokeWidth = maxOf(1f, w * .002f)
        p.color = alphaOf(gold, if (dark) 0x22 else 0x35)
        cv.drawCircle(w * .19f, h * .23f, min(w, h) * .12f, p)
        cv.drawCircle(w * .82f, h * .76f, min(w, h) * .16f, p)
        p.style = Paint.Style.FILL
        p.color = alphaOf(0xFFFFFFFF.toInt(), 0x45)
        cv.drawCircle(w * .80f, h * .18f, w * .006f, p)
        cv.drawCircle(w * .18f, h * .51f, w * .008f, p)
        cv.drawCircle(w * .76f, h * .56f, w * .009f, p)
    }

    /** Wizard: a dim arcane orb, fine constellation lines, and star points. */
    private fun arcane(cv: Canvas, w: Int, h: Int, gold: Int, violet: Int) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        val cx = w * .62f
        val cy = h * .32f
        val r = min(w, h) * .50f
        p.shader = RadialGradient(cx, cy, r,
                alphaOf(gold, 0x4A), alphaOf(violet, 0), Shader.TileMode.CLAMP)
        cv.drawCircle(cx, cy, r, p)
        p.shader = null
        p.style = Paint.Style.STROKE
        p.strokeWidth = maxOf(1f, w * .002f)
        p.color = alphaOf(gold, 0x30)
        cv.drawCircle(cx, cy, min(w, h) * .20f, p)
        p.color = alphaOf(violet, 0x20)
        cv.drawCircle(cx, cy, min(w, h) * .30f, p)
        val pts = arrayOf(
                floatArrayOf(w*.15f,h*.22f), floatArrayOf(w*.34f,h*.16f),
                floatArrayOf(w*.50f,h*.25f), floatArrayOf(w*.65f,h*.15f),
                floatArrayOf(w*.82f,h*.21f), floatArrayOf(w*.23f,h*.48f),
                floatArrayOf(w*.76f,h*.63f), floatArrayOf(w*.28f,h*.78f),
                floatArrayOf(w*.58f,h*.74f))
        val links = arrayOf(intArrayOf(0,1), intArrayOf(1,2), intArrayOf(2,3),
                intArrayOf(3,4), intArrayOf(1,5), intArrayOf(5,7), intArrayOf(7,8), intArrayOf(8,6))
        p.color = alphaOf(gold, 0x3A)
        for (link in links) cv.drawLine(pts[link[0]][0], pts[link[0]][1],
                pts[link[1]][0], pts[link[1]][1], p)
        p.style = Paint.Style.FILL
        p.color = alphaOf(0xFFFFF7D6.toInt(), 0xB0)
        for ((x, y) in pts) cv.drawCircle(x, y, w * .004f, p)
        cv.drawCircle(cx, cy, w * .008f, p)
    }

    /** Frost: layered mountain silhouettes, snow caps and cold stars. */
    private fun himalaya(cv: Canvas, w: Int, h: Int, snow: Int, ice: Int) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        p.color = alphaOf(ice, 0x42)
        polygon(cv, p, floatArrayOf(
                0f, h * .75f, w * .14f, h * .64f, w * .26f, h * .70f,
                w * .42f, h * .55f, w * .58f, h * .69f, w * .72f, h * .57f,
                w.toFloat(), h * .70f, w.toFloat(), h.toFloat(), 0f, h.toFloat()))
        p.color = alphaOf(0xFF07182C.toInt(), 0x88)
        polygon(cv, p, floatArrayOf(
                0f, h * .82f, w * .12f, h * .71f, w * .25f, h * .78f,
                w * .42f, h * .62f, w * .56f, h * .75f, w * .70f, h * .64f,
                w * .83f, h * .73f, w.toFloat(), h * .65f, w.toFloat(), h.toFloat(), 0f, h.toFloat()))
        p.color = alphaOf(snow, 0xB0)
        polygon(cv, p, floatArrayOf(w*.42f,h*.62f,w*.48f,h*.72f,w*.43f,h*.69f,
                w*.39f,h*.72f,w*.35f,h*.67f))
        p.color = alphaOf(0xFFDDF4FF.toInt(), 0xA0)
        polygon(cv, p, floatArrayOf(w*.70f,h*.64f,w*.76f,h*.73f,w*.71f,h*.70f,
                w*.67f,h*.73f,w*.64f,h*.69f))
        p.color = alphaOf(0xFFFFFFFF.toInt(), 0x9A)
        val stars = arrayOf(floatArrayOf(.15f,.28f),floatArrayOf(.30f,.39f),
                floatArrayOf(.48f,.26f),floatArrayOf(.65f,.37f),floatArrayOf(.84f,.27f),
                floatArrayOf(.22f,.51f),floatArrayOf(.76f,.48f))
        for ((x, y) in stars) cv.drawCircle(w*x, h*y, w*.003f, p)
        p.style = Paint.Style.STROKE
        p.strokeWidth = maxOf(1f, w*.0015f)
        p.color = alphaOf(snow, 0x76)
        for ((cx, cy) in arrayOf(Pair(w*.26f,h*.31f), Pair(w*.82f,h*.44f))) {
            cv.drawLine(cx-w*.012f, cy, cx+w*.012f, cy, p)
            cv.drawLine(cx, cy-h*.012f, cx, cy+h*.012f, p)
        }
    }

    /** Neon: refracted cyan-magenta light from a small glass prism. */
    private fun prism(cv: Canvas, w: Int, h: Int, cyan: Int, pink: Int) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        p.shader = RadialGradient(w*.20f, h*.74f, min(w,h)*.42f,
                alphaOf(0xFFFFFFFF.toInt(), 0x38), alphaOf(cyan, 0), Shader.TileMode.CLAMP)
        cv.drawCircle(w*.20f, h*.74f, min(w,h)*.42f, p)
        p.shader = null
        val colors = intArrayOf(cyan, pink, 0xFFFDE047.toInt(), 0xFFF43F5E.toInt())
        for (i in colors.indices) {
            p.color = alphaOf(colors[i], 0x26)
            val y = h * (.24f + i * .07f)
            polygon(cv, p, floatArrayOf(w*.24f,h*.74f,w*1.04f,y,w*1.04f,y+h*.06f))
        }
        p.color = alphaOf(cyan, 0x42)
        polygon(cv, p, floatArrayOf(w*.20f,h*.76f,w*.31f,h*.89f,w*.09f,h*.89f))
        p.style = Paint.Style.STROKE
        p.strokeWidth = maxOf(1f, w*.003f)
        p.color = alphaOf(0xFFF8FAFC.toInt(), 0x98)
        val prism = Path().apply {
            moveTo(w*.20f,h*.76f); lineTo(w*.31f,h*.89f); lineTo(w*.09f,h*.89f); close()
        }
        cv.drawPath(prism, p)
        p.color = alphaOf(pink, 0x52)
        cv.drawLine(w*.20f,h*.76f,w*.20f,h*.89f,p)
    }

    /** soft radial "sunrise" blobs. */
    private fun dawn(cv: Canvas, w: Int, h: Int, a1: Int, a2: Int, aa: Int) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        val blobs = listOf(
                Triple(w * 0.78f, h * 0.16f, (min(w, h) * 0.7f) to a1),
                Triple(w * 0.18f, h * 0.72f, (min(w, h) * 0.8f) to a2),
                Triple(w * 0.62f, h * 0.90f, (min(w, h) * 0.5f) to a1))
        for ((x, y, s) in blobs) {
            val r = s.first
            val col = s.second
            p.shader = RadialGradient(x, y, r, alphaOf(col, aa + 0x14), alphaOf(col, 0x00),
                    Shader.TileMode.CLAMP)
            cv.drawCircle(x, y, r, p)
        }
        p.shader = null
    }

    /** layered sine waves. */
    private fun tide(cv: Canvas, w: Int, h: Int, a1: Int, a2: Int, aa: Int, dark: Boolean) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        p.strokeWidth = w * 0.012f
        p.style = Paint.Style.STROKE
        for (k in 0 until 5) {
            val phase = k * 0.9f
            val amp = h * (0.055f + k * 0.016f)
            val col = if (k % 2 == 0) a1 else a2
            p.color = alphaOf(col, (if (dark) aa - k * 8 else aa + 0x0A))
            val path = Path()
            var x = 0f
            while (x <= w) {
                val y = h * (0.32f + k * 0.1f) + amp * sin((x / w * 2.2 * Math.PI).toFloat() + phase)
                if (x == 0f) path.moveTo(x, y) else path.lineTo(x, y)
                x += w / 48f
            }
            cv.drawPath(path, p)
        }
    }

    /** concentric rings around an off-center point. */
    private fun orbit(cv: Canvas, w: Int, h: Int, a1: Int, a2: Int, aa: Int) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        p.style = Paint.Style.STROKE
        val cx = w * 0.7f
        val cy = h * 0.3f
        for (k in 1..6) {
            p.strokeWidth = w * (0.006f + k * 0.0025f)
            p.color = alphaOf(if (k % 2 == 0) a1 else a2, (aa - k * 5).coerceAtLeast(0x10))
            cv.drawCircle(cx, cy, min(w, h) * k * 0.16f, p)
        }
        p.style = Paint.Style.FILL
        p.shader = RadialGradient(cx, cy, min(w, h) * 0.34f,
                alphaOf(a1, aa + 0x1E), alphaOf(a1, 0x00), Shader.TileMode.CLAMP)
        cv.drawCircle(cx, cy, min(w, h) * 0.34f, p)
    }

    /** dot grid with a radial emphasis fade. */
    private fun grid(cv: Canvas, w: Int, h: Int, a1: Int, a2: Int, aa: Int) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        val step = min(w, h) / 14f
        val r = step * 0.16f
        val cx = w * 0.3f
        val cy = h * 0.4f
        var y = step / 2
        while (y < h) {
            var x = step / 2
            while (x < w) {
                val d = Math.hypot((x - cx).toDouble(), (y - cy).toDouble()).toFloat()
                val near = Math.max(0f, 1f - d / (min(w, h) * 1.2f))
                p.color = alphaOf(if (((x / step).toInt() + (y / step).toInt()) % 2 == 0) a1 else a2,
                        (aa * (0.25f + near * 0.75f)).toInt())
                cv.drawCircle(x, y, r * (0.7f + near * 0.9f), p)
                x += step
            }
            y += step
        }
    }

    /** angled translucent bands (mountain-shard feel). */
    private fun shards(cv: Canvas, w: Int, h: Int, a1: Int, a2: Int, aa: Int) {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        for (k in 0 until 7) {
            val col = if (k % 3 == 0) a2 else a1
            p.color = alphaOf(col, (aa - k * 6).coerceAtLeast(0x10))
            val path = Path()
            val x0 = -w * 0.2f + k * w * 0.17f
            path.moveTo(x0, h * 1.05f)
            path.lineTo(x0 + w * 0.42f, h * 1.05f)
            path.lineTo(x0 + w * 0.76f, -h * 0.05f)
            path.lineTo(x0 + w * 0.34f, -h * 0.05f)
            path.close()
            cv.drawPath(path, p)
        }
    }

    /** persist pattern [idx] as the active wallpaper (background thread,
     *  UI callback on success). Mirrors HomeWallpaper.apply's contract. */
    @JvmStatic
    fun applyAsWallpaper(a: android.app.Activity, idx: Int, done: Runnable?) {
        val dark = Prefs.get(a).isDark()
        Thread({
            var ok = false
            try {
                val bmp = render(a, idx, dark, 1080, 1920)
                val out = File(Prefs.get(a).filesDir(), "wallpaper.jpg")
                FileOutputStream(out).use { bmp.compress(Bitmap.CompressFormat.JPEG, 90, it) }
                bmp.recycle()
                ok = out.exists() && out.length() > 0
            } catch (t: Throwable) { }
            val finalOk = ok
            a.runOnUiThread {
                if (finalOk) {
                    Prefs.get(a).set("homeWallpaper", true)
                    Fx.homeGen++   // v1.3.53: home rebuild channel — never a browser recreate
                    Fx.toast(a, "Wallpaper set — " + NAMES[((idx % NAMES.size) + NAMES.size) % NAMES.size])
                    if (done != null) try { done.run() } catch (t: Throwable) { }
                } else {
                    Fx.toast(a, a.getString(com.bolt.browser.R.string.wallpaper_pick_failed))
                }
            }
        }, "bolt-defwp").start()
    }

    /** picker sheet: ten themed thumbnails in a horizontal strip → tap applies. */
    @JvmStatic
    fun showPicker(a: android.app.Activity) {
        try {
            val list = Ui.sheetBody(a)
            val tv = TextView(a)
            tv.text = "Built-in wallpapers"
            tv.textSize = 18f
            tv.typeface = Ui.medium()
            tv.setTextColor(Fx.txt(a))
            tv.setPadding(Fx.dp(a, 6), Fx.dp(a, 12), Fx.dp(a, 6), Fx.dp(a, 8))
            list.addView(tv, LinearLayout.LayoutParams(-1, -2))

            // Port AI Studio's icon-to-wallpaper shortcut. The native launcher
            // set uses Volt at index 3 (AI Studio calls that slot Frost), so
            // both Bolt and Volt map to the blue Volt wallpaper.
            val iconWallpaper = when (Prefs.get(a).appIcon()) {
                1 -> 1 // Pika
                2 -> 2 // Wizard
                4 -> 4 // Neon
                else -> 0 // default Bolt or Volt
            }
            val match = Ui.quiet(a, "Match app icon · ${NAMES[iconWallpaper]}")
            match.setOnClickListener {
                Ui.tap(it)
                applyAsWallpaper(a, iconWallpaper, null)
            }
            val mlp = LinearLayout.LayoutParams(-1, Fx.dp(a, 44))
            mlp.bottomMargin = Fx.dp(a, 8)
            list.addView(match, mlp)

            val strip = LinearLayout(a)
            strip.orientation = LinearLayout.HORIZONTAL
            val dark = Prefs.get(a).isDark()
            val size = Fx.dp(a, 96)
            for (i in NAMES.indices) {
                val idx = i
                val col = LinearLayout(a)
                col.orientation = LinearLayout.VERTICAL
                col.gravity = android.view.Gravity.CENTER_HORIZONTAL
                col.setPadding(Fx.dp(a, 6), Fx.dp(a, 8), Fx.dp(a, 6), Fx.dp(a, 8))
                col.setBackgroundResource(com.bolt.browser.R.drawable.bg_card)
                val iv = ImageView(a)
                val bmp = render(a, idx, dark, 120, 200)
                iv.setImageBitmap(bmp)
                iv.scaleType = ImageView.ScaleType.CENTER_CROP
                col.addView(iv, LinearLayout.LayoutParams(size, Fx.dp(a, 160)))
                val name = TextView(a)
                name.text = NAMES[idx]
                name.textSize = 12f
                name.typeface = Ui.medium()
                name.setTextColor(Fx.txt(a))
                name.gravity = android.view.Gravity.CENTER
                col.addView(name, LinearLayout.LayoutParams(size, -2))
                col.setOnClickListener {
                    Ui.tap(it)
                    applyAsWallpaper(a, idx, null)
                }
                MenuCards.explain(col, a, NAMES[idx],
                        "Built-in abstract wallpaper (${if (dark) "dark" else "light"} palette). " +
                                "Applies instantly; dim/blur/crop still adjustable in the wallpaper studio.")
                val lp = LinearLayout.LayoutParams(-2, -2)
                lp.rightMargin = Fx.dp(a, 10)
                strip.addView(col, lp)
            }
            val hs = HorizontalScrollView(a)
            hs.setHorizontalScrollBarEnabled(false)
            hs.addView(strip)
            list.addView(hs, LinearLayout.LayoutParams(-1, -2))

            val note = TextView(a)
            note.text = "Rendered on-device for the current mode — patterns for dark and light."
            note.textSize = 13f
            note.setTextColor(Fx.dim(a))
            note.setPadding(Fx.dp(a, 16), Fx.dp(a, 10), Fx.dp(a, 16), Fx.dp(a, 6))
            list.addView(note, LinearLayout.LayoutParams(-1, -2))

            Ui.showSheet(a, list)
        } catch (t: Throwable) { }
    }
}
