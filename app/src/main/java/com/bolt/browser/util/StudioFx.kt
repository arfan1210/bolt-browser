package com.bolt.browser.util

import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.LinearGradient
import android.graphics.Matrix
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RadialGradient
import android.graphics.RectF
import android.graphics.Shader
import kotlin.math.abs
import kotlin.math.ceil
import kotlin.math.exp
import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow
import kotlin.math.roundToInt

/**
 * 1:1 port of the AI Studio Frost and Neon Prism scenes
 * (Bolt-Browser-AI-Studio: FrostStormFx.tsx, NeonPrismFx.tsx, index.css).
 *
 * Every number is the source's own: SVG path data in viewBox units, layout in
 * CSS px (= dp here), keyframes with their cubic-bezier applied per keyframe
 * interval as CSS does. Change the web source first, then mirror it here.
 */
internal class StudioFx(private val density: Float) {

    // ------------------------------------------------------------- timing

    private class Bezier(private val x1: Float, private val y1: Float,
                         private val x2: Float, private val y2: Float) {
        private fun at(a: Float, b: Float, t: Float): Float {
            val u = 1f - t
            return 3f * u * u * t * a + 3f * u * t * t * b + t * t * t
        }

        operator fun invoke(x: Float): Float {
            if (x <= 0f) return 0f
            if (x >= 1f) return 1f
            var lo = 0f
            var hi = 1f
            repeat(22) {
                val mid = (lo + hi) / 2f
                if (at(x1, x2, mid) < x) lo = mid else hi = mid
            }
            return at(y1, y2, (lo + hi) / 2f)
        }
    }

    private val ease = Bezier(0.22f, 1f, 0.36f, 1f)
    private val fanEase = Bezier(0.16f, 1f, 0.3f, 1f)
    private val snowEase = Bezier(0.28f, 0.12f, 0.28f, 1f)
    private val easeOutCss = Bezier(0f, 0f, 0.58f, 1f)

    /** keys: each row is [offset, value...]; returns the values at [p]. */
    private fun track(keys: Array<FloatArray>, p: Float, e: Bezier): FloatArray {
        var i = 0
        while (i < keys.size - 2 && p > keys[i + 1][0]) i++
        val a = keys[i]
        val b = keys[i + 1]
        val t = e(((p - a[0]) / (b[0] - a[0])).coerceIn(0f, 1f))
        return FloatArray(a.size - 1) { a[it + 1] + (b[it + 1] - a[it + 1]) * t }
    }

    private fun k(vararg v: Float) = v

    // ------------------------------------------------------------- paints

    private val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val line = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE }
    private val bitmapPaint = Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)

    private fun solid(rgb: Int, alpha: Float = 1f): Paint {
        fill.shader = null
        fill.color = argb(rgb, alpha)
        return fill
    }

    private fun shaded(s: Shader, alpha: Float = 1f): Paint {
        fill.color = argb(0xFFFFFF, alpha)
        fill.shader = s
        return fill
    }

    private fun pen(rgb: Int, width: Float, alpha: Float = 1f, round: Boolean = true): Paint {
        line.color = argb(rgb, alpha)
        line.strokeWidth = width
        line.strokeCap = if (round) Paint.Cap.ROUND else Paint.Cap.BUTT
        line.strokeJoin = Paint.Join.ROUND
        return line
    }

    private fun argb(rgb: Int, alpha: Float): Int =
        ((alpha.coerceIn(0f, 1f) * 255f).roundToInt() shl 24) or (rgb and 0x00FFFFFF)

    /** SVG objectBoundingBox linear gradient: unit vector mapped onto [box]. */
    private fun boxGradient(box: RectF, x1: Float, y1: Float, x2: Float, y2: Float,
                            colors: IntArray, stops: FloatArray): Shader {
        val g = LinearGradient(x1, y1, x2, y2, colors, stops, Shader.TileMode.CLAMP)
        val m = Matrix()
        m.setScale(box.width(), box.height())
        m.postTranslate(box.left, box.top)
        g.setLocalMatrix(m)
        return g
    }

    private fun vertical(box: RectF, vararg stops: Pair<Float, Int>): Shader =
        boxGradient(box, 0f, 0f, 0f, 1f,
            IntArray(stops.size) { stops[it].second }, FloatArray(stops.size) { stops[it].first })

    /** CSS radial-gradient(rx ry at cx cy, ...) - an ellipse. */
    private fun ellipse(cx: Float, cy: Float, rx: Float, ry: Float,
                        colors: IntArray, stops: FloatArray): Shader {
        val g = RadialGradient(0f, 0f, 1f, colors, stops, Shader.TileMode.CLAMP)
        val m = Matrix()
        m.setScale(rx, ry)
        m.postTranslate(cx, cy)
        g.setLocalMatrix(m)
        return g
    }

    private fun poly(vararg v: Float): Path = Path().apply {
        moveTo(v[0], v[1])
        var i = 2
        while (i < v.size) { lineTo(v[i], v[i + 1]); i += 2 }
        close()
    }

    // ------------------------------------------------------------- blur

    /** Offscreen picture of viewBox area [area] at [res] pixels per unit. */
    private fun render(area: RectF, res: Float, draw: (Canvas) -> Unit): Bitmap {
        val bmp = Bitmap.createBitmap(
            max(1, ceil(area.width() * res).toInt()),
            max(1, ceil(area.height() * res).toInt()),
            Bitmap.Config.ARGB_8888)
        val c = Canvas(bmp)
        c.scale(res, res)
        c.translate(-area.left, -area.top)
        draw(c)
        return bmp
    }

    /**
     * True Gaussian blur on premultiplied pixels (works without a software
     * layer, which hardware canvases need for mask filters). [tint] non-null
     * turns it into a CSS drop-shadow: that colour, the source's blurred alpha.
     */
    private fun blurred(src: Bitmap, sigma: Float, tint: Int? = null, tintAlpha: Float = 1f): Bitmap {
        val w = src.width
        val h = src.height
        val px = IntArray(w * h)
        src.getPixels(px, 0, w, 0, 0, w, h)
        val ch = Array(4) { FloatArray(w * h) }
        for (i in px.indices) {
            val a = (px[i] ushr 24) / 255f
            ch[0][i] = a
            ch[1][i] = ((px[i] shr 16) and 255) / 255f * a
            ch[2][i] = ((px[i] shr 8) and 255) / 255f * a
            ch[3][i] = (px[i] and 255) / 255f * a
        }
        val r = ceil(sigma * 3f).toInt()
        val kernel = FloatArray(2 * r + 1) { exp(-((it - r).toFloat().pow(2)) / (2f * sigma * sigma)) }
        val sum = kernel.sum()
        for (i in kernel.indices) kernel[i] /= sum
        val tmp = FloatArray(w * h)
        for (c in ch) {
            for (y in 0 until h) for (x in 0 until w) {
                var v = 0f
                for (j in max(-r, -x)..min(r, w - 1 - x)) v += c[y * w + x + j] * kernel[j + r]
                tmp[y * w + x] = v
            }
            for (y in 0 until h) for (x in 0 until w) {
                var v = 0f
                for (j in max(-r, -y)..min(r, h - 1 - y)) v += tmp[(y + j) * w + x] * kernel[j + r]
                c[y * w + x] = v
            }
        }
        for (i in px.indices) {
            val a = ch[0][i]
            px[i] = when {
                tint != null -> argb(tint, a * tintAlpha)
                a <= 0.001f -> 0
                else -> argb(
                    (min(255f, ch[1][i] / a * 255f).roundToInt() shl 16) or
                        (min(255f, ch[2][i] / a * 255f).roundToInt() shl 8) or
                        min(255f, ch[3][i] / a * 255f).roundToInt(), a)
            }
        }
        val out = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888)
        out.setPixels(px, 0, w, 0, 0, w, h)
        return out
    }

    private fun blit(c: Canvas, bmp: Bitmap, area: RectF, res: Float) {
        c.drawBitmap(bmp, null, RectF(area.left, area.top,
            area.left + bmp.width / res, area.top + bmp.height / res), bitmapPaint)
    }

    private fun layer(c: Canvas, w: Float, h: Float, alpha: Float): Int =
        c.saveLayerAlpha(0f, 0f, w, h, (alpha.coerceIn(0f, 1f) * 255f).roundToInt())

    // ============================================================= FROST

    /* FrostStormFx.tsx: .bolt-frost-* run 2320 ms inside the 2400 ms overlay */
    private val skyKeys = arrayOf(k(0f, 0f), k(.16f, 1f), k(.74f, .92f), k(1f, 0f))
    private val flashKeys = arrayOf(k(0f, 0f), k(.16f, 0f), k(.26f, 1f), k(.36f, .3f),
        k(.46f, .85f), k(.72f, .25f), k(1f, 0f))
    private val cloudKeys = arrayOf(k(0f, 0f, -48f), k(.22f, 1f, 0f), k(.72f, .95f, 0f), k(1f, 0f, -38f))
    private val peakKeys = arrayOf(k(0f, 0f, 44f), k(.24f, 1f, 0f), k(.72f, .92f, 0f), k(1f, 0f, 34f))
    private val boltKeys = arrayOf(                                  // opacity, translateY, scale
        k(0f, 0f, -48f, .55f), k(.16f, 0f, -48f, .55f), k(.28f, 1f, 0f, 1.03f),
        k(.40f, .88f, 0f, 1f), k(.50f, 1f, 0f, 1.04f), k(.72f, .92f, 0f, 1f), k(1f, 0f, 18f, .92f))

    private val rim = Path().apply {
        moveTo(-60f, 0f); lineTo(1260f, 0f); lineTo(1260f, 158f)
        cubicTo(1210f, 205f, 1130f, 198f, 1075f, 162f)
        cubicTo(1020f, 220f, 915f, 215f, 860f, 172f)
        cubicTo(795f, 232f, 680f, 232f, 612f, 184f)
        cubicTo(545f, 238f, 422f, 232f, 365f, 178f)
        cubicTo(305f, 224f, 205f, 218f, 148f, 168f)
        cubicTo(88f, 212f, 12f, 204f, -60f, 156f)
        close()
    }
    private val dark = Path().apply {
        moveTo(-40f, 0f); lineTo(1240f, 0f); lineTo(1240f, 116f)
        cubicTo(1185f, 168f, 1098f, 162f, 1042f, 124f)
        cubicTo(982f, 178f, 880f, 172f, 820f, 128f)
        cubicTo(756f, 190f, 645f, 186f, 588f, 138f)
        cubicTo(518f, 196f, 408f, 186f, 350f, 132f)
        cubicTo(288f, 182f, 192f, 174f, 134f, 126f)
        cubicTo(76f, 172f, -2f, 162f, -40f, 120f)
        close()
    }
    /* bounding boxes of the drawn curves (not of their control points) */
    private val rimShader = vertical(RectF(-60f, 0f, 1260f, 220f),
        0f to 0xFF1E293B.toInt(), .72f to 0xFF334155.toInt(), 1f to 0xFF64748B.toInt())
    private val darkShader = vertical(RectF(-40f, 0f, 1240f, 177f),
        0f to 0xFF070C18.toInt(), .68f to 0xFF1E293B.toInt(), 1f to 0xFF334155.toInt())

    private val far = poly(0f, 320f, 0f, 212f, 86f, 164f, 142f, 184f, 238f, 112f, 318f, 158f,
        406f, 126f, 502f, 178f, 588f, 64f, 668f, 128f, 744f, 96f, 846f, 168f, 954f, 92f,
        1042f, 148f, 1136f, 118f, 1200f, 162f, 1200f, 320f)
    private val farShader = vertical(RectF(0f, 64f, 1200f, 320f),
        0f to 0xFFE0F2FE.toInt(), .52f to 0xFF64748B.toInt(), 1f to 0xFF1E293B.toInt())
    private val farCaps = listOf(
        Triple(poly(238f, 112f, 284f, 156f, 242f, 152f, 218f, 170f, 188f, 154f), 0xF0F9FF, .88f),
        Triple(poly(588f, 64f, 650f, 132f, 602f, 126f, 574f, 152f, 534f, 140f), 0xFFFFFF, .94f),
        Triple(poly(744f, 96f, 794f, 150f, 752f, 142f, 726f, 158f, 704f, 142f), 0xE0F2FE, .82f),
        Triple(poly(954f, 92f, 1012f, 148f, 968f, 138f, 936f, 156f, 902f, 138f), 0xF0F9FF, .86f))
    private val near = poly(0f, 320f, 0f, 238f, 112f, 188f, 204f, 224f, 322f, 176f, 442f, 232f,
        560f, 198f, 692f, 246f, 824f, 172f, 956f, 226f, 1086f, 178f, 1200f, 220f, 1200f, 320f)
    private val nearShader = vertical(RectF(0f, 172f, 1200f, 320f),
        0f to 0xFF334155.toInt(), .55f to 0xFF1E293B.toInt(), 1f to 0xFF0F172A.toInt())
    private val nearCaps = listOf(
        Triple(poly(112f, 188f, 162f, 218f, 124f, 214f, 96f, 226f, 74f, 212f), 0xBAE6FD, .72f),
        Triple(poly(322f, 176f, 382f, 216f, 336f, 206f, 302f, 222f, 272f, 204f), 0xE0F2FE, .78f),
        Triple(poly(824f, 172f, 888f, 214f, 842f, 206f, 806f, 224f, 774f, 202f), 0xE0F2FE, .80f),
        Triple(poly(1086f, 178f, 1138f, 212f, 1096f, 204f, 1064f, 220f, 1038f, 202f), 0xBAE6FD, .72f))
    private val mistShader = vertical(RectF(0f, 210f, 1200f, 320f),
        0f to 0x00E0F2FE, 1f to argb(0xBAE6FD, .46f))

    // SNOWY THUNDER — beta54: BIGGER strike + AGGRESSIVE zigzag angles
    // (deeper waist kink, wider arm throw, taller silhouette). Ice shader
    // + snow cap/shelf + ice facets; the app icon stays untouched.
    // Art spans x 20..198, y 6..348 → span 342 units (was 290).
    private val iceBody = poly(
        62f, 6f, 178f, 6f,          // wide crown
        108f, 128f, 198f, 128f,     // deep left kink + far right throw
        48f, 348f,                  // long aggressive tip
        112f, 168f, 20f, 168f)      // waist shelf + left barb
    private val iceShader = boxGradient(RectF(20f, 6f, 198f, 348f), .2f, 0f, .8f, 1f,
        intArrayOf(0xFFFFFFFF.toInt(), 0xFFF0F9FF.toInt(), 0xFFBAE6FD.toInt(), 0xFF38BDF8.toInt()),
        floatArrayOf(0f, .30f, .68f, 1f))
    private val iceFacets = listOf(
        Triple(poly(62f, 6f, 178f, 6f, 108f, 128f, 78f, 128f), 0xFFFFFF, .84f),
        Triple(poly(112f, 168f, 198f, 128f, 130f, 230f), 0xE0F2FE, .78f),
        Triple(poly(112f, 168f, 130f, 230f, 48f, 348f), 0x0EA5E9, .36f),
        Triple(poly(20f, 168f, 112f, 168f, 78f, 128f), 0x7DD3FC, .54f))
    // snow rides the crown and the waist shelf
    private val snowCap = Path().apply {
        moveTo(54f, 10f); quadTo(90f, -6f, 122f, 6f); quadTo(154f, -4f, 186f, 12f)
        quadTo(176f, 30f, 148f, 26f); quadTo(112f, 32f, 66f, 26f); close()
    }
    private val snowShelf = Path().apply {
        moveTo(108f, 124f); quadTo(142f, 112f, 186f, 130f); quadTo(174f, 146f, 142f, 142f)
        quadTo(116f, 144f, 102f, 136f); close()
    }

    private fun drawIce(c: Canvas) {
        c.save(); c.translate(4f, 6f); c.drawPath(iceBody, solid(0x0284C7, .42f)); c.restore()
        c.drawPath(iceBody, shaded(iceShader))
        c.drawPath(iceBody, pen(0xFFFFFF, 6.5f, round = false))
        for ((p, rgb, a) in iceFacets) c.drawPath(p, solid(rgb, a))
        c.drawPath(snowCap, solid(0xFFFFFF, .98f))
        c.drawPath(snowShelf, solid(0xFFFFFF, .95f))
    }

    /* the two chained CSS drop-shadows of the bolt, cached per displayed size */
    private var glowKey = 0f
    private var glowNear: Bitmap? = null
    private var glowFar: Bitmap? = null
    private var glowArea = RectF()
    private var glowRes = 1f

    private fun ensureBoltGlow(unit: Float) {
        if (glowKey == unit && glowNear != null) return
        // unit = dp per viewBox unit; one glow texel covers 5 dp
        val res = unit / 5f
        val pad = 200f / unit
        val area = RectF(-pad, -pad, 220f + pad, 360f + pad)  // crystal fits ~0..200 × 0..350
        val bolt = render(area, res) { drawIce(it) }
        val first = blurred(bolt, 26f / 5f, 0x7DD3FC, .85f)
        val composite = render(area, res) { blit(it, first, area, res); drawIce(it) }
        glowNear = first
        glowFar = blurred(composite, 60f / 5f, 0x38BDF8, .48f)
        glowArea = area
        glowRes = res
        glowKey = unit
    }

    /* helpers.ts buildSnowflakes(): left%, top%, size, driftX, fallY, spin, delay ms, opacity */
    private val flakes = arrayOf(
        k(.06f, .08f, 28f, 24f, 220f, 120f, 0f, .9f), k(.16f, .02f, 20f, -18f, 260f, -135f, 90f, .8f),
        k(.26f, .12f, 34f, 30f, 240f, 95f, 40f, .92f), k(.36f, .04f, 18f, -20f, 270f, -165f, 140f, .78f),
        k(.46f, .10f, 26f, 16f, 230f, 130f, 60f, .86f), k(.58f, .06f, 36f, -28f, 255f, -110f, 20f, .92f),
        k(.68f, .14f, 22f, 22f, 220f, 150f, 110f, .82f), k(.78f, .04f, 30f, -26f, 250f, -125f, 70f, .88f),
        k(.89f, .12f, 26f, -18f, 215f, 145f, 50f, .86f), k(.12f, .36f, 24f, 26f, 190f, -125f, 120f, .78f),
        k(.31f, .42f, 20f, -16f, 185f, 135f, 160f, .74f), k(.64f, .38f, 24f, 20f, 195f, -140f, 100f, .78f),
        k(.83f, .40f, 22f, -24f, 180f, 125f, 130f, .8f), k(.49f, .30f, 16f, 14f, 210f, 160f, 180f, .72f))

    /** SnowflakeGlyph, viewBox 40. */
    private fun drawGlyph(c: Canvas) {
        val w = pen(0xFFFFFF, 1.9f)
        for (deg in intArrayOf(0, 60, 120)) {
            c.save()
            c.rotate(deg.toFloat(), 20f, 20f)
            c.drawLine(20f, 3.5f, 20f, 36.5f, w)
            c.drawLine(15.8f, 8.5f, 20f, 12.5f, w); c.drawLine(20f, 12.5f, 24.2f, 8.5f, w)
            c.drawLine(15.8f, 31.5f, 20f, 27.5f, w); c.drawLine(20f, 27.5f, 24.2f, 31.5f, w)
            c.restore()
        }
        c.drawCircle(20f, 20f, 2.8f, solid(0xE0F2FE))
        c.drawCircle(20f, 20f, 2.8f, pen(0x38BDF8, 1f))
    }

    private val flakeGlows = HashMap<Float, Bitmap>()
    private val flakeArea = 24f          // CSS px of glow margin around a flake

    private fun flakeGlow(size: Float): Bitmap = flakeGlows.getOrPut(size) {
        val res = 0.5f                   // glow texels per CSS px
        val area = RectF(-flakeArea, -flakeArea, size + flakeArea, size + flakeArea)
        val src = render(area, res) { c -> c.scale(size / 40f, size / 40f); drawGlyph(c) }
        blurred(src, 8f * res, 0xBAE6FD, .85f)
    }

    private fun drawFlakes(c: Canvas, w: Float, h: Float, ms: Float) {
        for (f in flakes) {
            val p = ((ms - f[6]) / 2280f).coerceIn(0f, 1f)
            val alpha = track(arrayOf(k(0f, 0f), k(.18f, f[7]), k(.76f, f[7]), k(1f, 0f)), p, snowEase)[0]
            if (alpha <= 0.004f) continue
            val t = track(arrayOf(                                   // dx, dy, rotate, scale
                k(0f, 0f, -24f, 0f, .45f),
                k(.18f, f[3] * .2f, f[4] * .14f, f[5] * .2f, 1.04f),
                k(1f, f[3], f[4], f[5], .72f)), p, snowEase)
            val size = f[2]
            val half = size / 2f
            c.save()
            c.translate(f[0] * w + half + t[0], f[1] * h + half + t[1])
            c.rotate(t[2])
            c.scale(t[3], t[3])
            c.translate(-half, -half)
            val faded = alpha < .995f
            val id = if (faded) c.saveLayerAlpha(-flakeArea, -flakeArea, size + flakeArea,
                size + flakeArea, (alpha * 255f).roundToInt()) else 0
            blit(c, flakeGlow(size), RectF(-flakeArea, -flakeArea, size + flakeArea, size + flakeArea), 0.5f)
            c.scale(size / 40f, size / 40f)
            drawGlyph(c)
            if (faded) c.restoreToCount(id)
            c.restore()
        }
    }

    /** preserveAspectRatio "slice" into the box at (0, top) of size w x bh. */
    private fun slice(c: Canvas, w: Float, bh: Float, top: Float, alignBottom: Boolean) {
        val s = max(w / 1200f, bh / 320f)
        c.clipRect(0f, top, w, top + bh)
        c.translate((w - 1200f * s) / 2f, top + if (alignBottom) bh - 320f * s else 0f)
        c.scale(s, s)
    }

    /** beta53 — open/close choreography for the app-launch strikes. */
    companion object {
        const val MODE_LIVE = 0   // in-app (new tab / typed) — original beat
        const val MODE_OPEN = 1   // STARTUP: mountains up → clouds merge L/R → bolt
        const val MODE_CLOSE = 2  // SHUTDOWN: reverse order while fading
    }

    /**
     * [mode] selects the beat:
     *  - MODE_LIVE: the original AI Studio timeline (in-app overlay).
     *  - MODE_OPEN: mountains slide UP from below, clouds MERGE from left
     *    and right, then the ice bolt strikes DOWN. No hard band clips
     *    (the whole-canvas scale used to reveal rectangular cutouts).
     *  - MODE_CLOSE: the same stages reversed while everything fades.
     */
    fun frost(canvas: Canvas, widthPx: Float, heightPx: Float, elapsedMs: Float,
              mode: Int = MODE_LIVE) {
        val w = widthPx / density
        val h = heightPx / density
        val p = (elapsedMs / 2320f).coerceIn(0f, 1f)
        canvas.save()
        canvas.scale(density, density)

        // full-screen clip only — never a tight band (cutout law)
        canvas.clipRect(0f, 0f, w, h)

        when (mode) {
            MODE_OPEN -> frostOpen(canvas, w, h, p, elapsedMs)
            MODE_CLOSE -> frostClose(canvas, w, h, p, elapsedMs)
            else -> frostLive(canvas, w, h, p, elapsedMs)
        }
        canvas.restore()
    }

    /** the original beat (in-app strikes) — band clips intact for LIVE only. */
    private fun frostLive(c: Canvas, w: Float, h: Float, p: Float, ms: Float) {
        val sky = track(skyKeys, p, ease)[0]
        if (sky > 0.004f) {
            c.drawRect(0f, 0f, w, h, shaded(LinearGradient(0f, 0f, 0f, h,
                intArrayOf(argb(0x080E1C, .82f), argb(0x0F203A, .58f), argb(0x1C4A74, .34f), argb(0xBAE6FD, .28f)),
                floatArrayOf(0f, .42f, .76f, 1f), Shader.TileMode.CLAMP), sky))
        }
        val flash = track(flashKeys, p, ease)[0]
        if (flash > 0.004f) {
            val bh = h * .55f
            c.drawRect(0f, 0f, w, bh, shaded(ellipse(w * .5f, bh * .18f, w * .52f, bh * .85f,
                intArrayOf(argb(0xE0F2FE, .52f), argb(0x38BDF8, .24f), argb(0x38BDF8, 0f)),
                floatArrayOf(0f, .44f, .78f)), flash))
        }
        val cloud = track(cloudKeys, p, ease)
        if (cloud[0] > 0.004f) {
            c.save()
            c.translate(0f, cloud[1])
            val id = layer(c, w, min(h * .36f, 300f), cloud[0])
            slice(c, w, min(h * .36f, 300f), 0f, alignBottom = false)
            c.drawPath(rim, shaded(rimShader, .88f))
            c.drawPath(dark, shaded(darkShader))
            c.drawOval(RectF(290f, 144f, 910f, 220f), solid(0xBAE6FD, .22f))
            c.restoreToCount(id)
            c.restore()
        }
        val peak = track(peakKeys, p, ease)
        if (peak[0] > 0.004f) {
            val bh = min(h * .34f, 300f)
            c.save()
            c.translate(0f, peak[1])
            val id = c.saveLayerAlpha(0f, h - bh, w, h, (peak[0] * 255f).roundToInt())
            slice(c, w, bh, h - bh, alignBottom = true)
            c.drawPath(far, shaded(farShader, .9f))
            for ((path, rgb, a) in farCaps) c.drawPath(path, solid(rgb, a))
            c.drawPath(near, shaded(nearShader))
            for ((path, rgb, a) in nearCaps) c.drawPath(path, solid(rgb, a))
            c.drawRect(0f, 210f, 1200f, 320f, shaded(mistShader))
            c.restoreToCount(id)
            c.restore()
        }
        drawFlakes(c, w, h, ms)
        drawIceBolt(c, w, h, track(boltKeys, p, ease))
    }

    /**
     * APP OPEN — mountains rise from below the frame, cloud banks merge
     * from the left and right edges, then the icy bolt strikes down.
     * Soft stage alphas only (no rectangular band clips).
     */
    private fun frostOpen(c: Canvas, w: Float, h: Float, p: Float, ms: Float) {
        // sky / ambient
        val sky = (p / 0.18f).coerceIn(0f, 1f) *
            (1f - (p - 0.88f).coerceIn(0f, 1f) / 0.12f).coerceIn(0f, 1f)
        if (sky > 0.004f) {
            c.drawRect(0f, 0f, w, h, shaded(LinearGradient(0f, 0f, 0f, h,
                intArrayOf(argb(0x080E1C, .82f), argb(0x0F203A, .58f), argb(0x1C4A74, .34f), argb(0xBAE6FD, .28f)),
                floatArrayOf(0f, .42f, .76f, 1f), Shader.TileMode.CLAMP), sky))
        }

        // 1) MOUNTAINS slide UP from below (0 → 0.42)
        val mraw = (p / 0.42f).coerceIn(0f, 1f)
        val mEase = 1f - (1f - mraw) * (1f - mraw) * (1f - mraw) // easeOutCubic
        if (mEase > 0.002f) {
            val bh = min(h * .34f, 300f)
            val rise = (1f - mEase) * (bh + h * 0.08f) // start fully below
            c.save()
            c.translate(0f, rise)
            val id = c.saveLayerAlpha(0f, h - bh * 1.15f, w, h, (mEase * 255f).roundToInt())
            // slice without a hard top edge: clip to screen only, scale art
            val s = max(w / 1200f, bh / 320f)
            // place the 1200×320 art band so its bottom sits on the screen bottom
            c.translate((w - 1200f * s) / 2f, h - 320f * s)
            c.scale(s, s)
            c.drawPath(far, shaded(farShader, .9f))
            for ((path, rgb, a) in farCaps) c.drawPath(path, solid(rgb, a))
            c.drawPath(near, shaded(nearShader))
            for ((path, rgb, a) in nearCaps) c.drawPath(path, solid(rgb, a))
            c.drawRect(0f, 210f, 1200f, 320f, shaded(mistShader))
            c.restoreToCount(id)
            c.restore()
        }

        // 2) CLOUDS merge from LEFT and RIGHT (0.18 → 0.55)
        val craw = ((p - 0.18f) / 0.37f).coerceIn(0f, 1f)
        val cEase = 1f - (1f - craw) * (1f - craw)
        if (cEase > 0.002f) {
            val ch = min(h * .36f, 300f)
            val off = (1f - cEase) * w * 0.55f // halves start off-screen
            val id = c.saveLayerAlpha(0f, 0f, w, ch, (cEase * 255f).roundToInt())
            val s = max(w / 1200f, ch / 320f)
            // left bank
            c.save()
            c.clipRect(0f, 0f, w * 0.5f, ch)
            c.translate(-off + (w - 1200f * s) / 2f, 0f)
            c.scale(s, s)
            c.drawPath(rim, shaded(rimShader, .88f))
            c.drawPath(dark, shaded(darkShader))
            c.restore()
            // right bank (mirror enter)
            c.save()
            c.clipRect(w * 0.5f, 0f, w, ch)
            c.translate(off + (w - 1200f * s) / 2f, 0f)
            c.scale(s, s)
            c.drawPath(rim, shaded(rimShader, .88f))
            c.drawPath(dark, shaded(darkShader))
            c.restore()
            // center under-glow once merged
            if (cEase > 0.55f) {
                val ga = ((cEase - 0.55f) / 0.45f) * 0.22f
                c.drawOval(RectF(290f * s + (w - 1200f * s) / 2f - off * 0f,
                    144f * s, 910f * s + (w - 1200f * s) / 2f, 220f * s), solid(0xBAE6FD, ga))
            }
            c.restoreToCount(id)
        }

        drawFlakes(c, w, h, ms)

        // 3) BOLT strikes DOWN (0.42 → 1.0) — reveal after scene settles
        val braw = ((p - 0.42f) / 0.58f).coerceIn(0f, 1f)
        if (braw > 0.002f) {
            // strike: drop from above, settle, hold, soft exit
            val (bAlpha, bTy, bScale) = when {
                braw < 0.22f -> {
                    val t = braw / 0.22f
                    Triple((t * 1.2f).coerceIn(0f, 1f), -48f + 48f * t, 0.55f + 0.48f * t)
                }
                braw < 0.55f -> Triple(1f, 0f, 1.03f)
                braw < 0.85f -> Triple(0.95f, 0f, 1f)
                else -> {
                    val t = (braw - 0.85f) / 0.15f
                    Triple((1f - t).coerceIn(0f, 1f), 18f * t, 0.92f)
                }
            }
            val flashA = if (braw in 0.18f..0.40f) {
                val t = (braw - 0.18f) / 0.22f
                (1f - kotlin.math.abs(t * 2f - 1f)) * 0.55f
            } else 0f
            if (flashA > 0.01f) {
                val bh = h * .55f
                c.drawRect(0f, 0f, w, bh, shaded(ellipse(w * .5f, bh * .18f, w * .52f, bh * .85f,
                    intArrayOf(argb(0xE0F2FE, .52f), argb(0x38BDF8, .24f), argb(0x38BDF8, 0f)),
                    floatArrayOf(0f, .44f, .78f)), flashA))
            }
            drawIceBolt(c, w, h, floatArrayOf(bAlpha, bTy, bScale))
        }
    }

    /**
     * APP CLOSE — reverse of open while fading: bolt lifts away, clouds
     * split back to the edges, mountains sink below, sky dims out.
     */
    private fun frostClose(c: Canvas, w: Float, h: Float, p: Float, ms: Float) {
        // overall sad fade
        val fade = (1f - p * 0.95f).coerceIn(0f, 1f)
        if (fade <= 0.01f) return
        val id = c.saveLayerAlpha(0f, 0f, w, h, (fade * 255f).roundToInt())

        // sky dims
        val sky = (1f - p / 0.55f).coerceIn(0f, 1f)
        if (sky > 0.004f) {
            c.drawRect(0f, 0f, w, h, shaded(LinearGradient(0f, 0f, 0f, h,
                intArrayOf(argb(0x080E1C, .82f), argb(0x0F203A, .58f), argb(0x1C4A74, .34f), argb(0xBAE6FD, .28f)),
                floatArrayOf(0f, .42f, .76f, 1f), Shader.TileMode.CLAMP), sky))
        }

        // 1) BOLT lifts away first (0 → 0.30) — reverse of strike
        val braw = (p / 0.30f).coerceIn(0f, 1f)
        if (braw < 1f) {
            val t = braw
            val bAlpha = (1f - t).coerceIn(0f, 1f)
            val bTy = -48f * t          // rises back up
            val bScale = 1f - 0.45f * t
            drawIceBolt(c, w, h, floatArrayOf(bAlpha, bTy, bScale))
        }

        drawFlakes(c, w, h, ms * (1f - p)) // flakes thin out

        // 2) CLOUDS split apart L/R (0.20 → 0.60)
        val craw = ((p - 0.20f) / 0.40f).coerceIn(0f, 1f)
        if (craw < 1f && craw >= 0f) {
            val ch = min(h * .36f, 300f)
            val cEase = craw * craw // ease-in split
            val off = cEase * w * 0.55f
            val cAlpha = (1f - cEase).coerceIn(0f, 1f)
            val idC = c.saveLayerAlpha(0f, 0f, w, ch, (cAlpha * 255f).roundToInt())
            val s = max(w / 1200f, ch / 320f)
            c.save()
            c.clipRect(0f, 0f, w * 0.5f, ch)
            c.translate(-off + (w - 1200f * s) / 2f, 0f)
            c.scale(s, s)
            c.drawPath(rim, shaded(rimShader, .88f))
            c.drawPath(dark, shaded(darkShader))
            c.restore()
            c.save()
            c.clipRect(w * 0.5f, 0f, w, ch)
            c.translate(off + (w - 1200f * s) / 2f, 0f)
            c.scale(s, s)
            c.drawPath(rim, shaded(rimShader, .88f))
            c.drawPath(dark, shaded(darkShader))
            c.restore()
            c.restoreToCount(idC)
        }

        // 3) MOUNTAINS sink below (0.35 → 0.85)
        val mraw = ((p - 0.35f) / 0.50f).coerceIn(0f, 1f)
        if (mraw < 1f && mraw >= 0f) {
            val bh = min(h * .34f, 300f)
            val mEase = mraw * mraw * mraw // accelerate sink
            val sink = mEase * (bh + h * 0.08f)
            val mAlpha = (1f - mEase).coerceIn(0f, 1f)
            c.save()
            c.translate(0f, sink)
            val idM = c.saveLayerAlpha(0f, h - bh * 1.15f, w, h, (mAlpha * 255f).roundToInt())
            val s = max(w / 1200f, bh / 320f)
            c.translate((w - 1200f * s) / 2f, h - 320f * s)
            c.scale(s, s)
            c.drawPath(far, shaded(farShader, .9f))
            for ((path, rgb, a) in farCaps) c.drawPath(path, solid(rgb, a))
            c.drawPath(near, shaded(nearShader))
            for ((path, rgb, a) in nearCaps) c.drawPath(path, solid(rgb, a))
            c.drawRect(0f, 210f, 1200f, 320f, shaded(mistShader))
            c.restoreToCount(idM)
            c.restore()
        }

        c.restoreToCount(id)
    }

    /** shared ice-bolt draw (alpha, translateY, scale from frost keys). */
    private fun drawIceBolt(c: Canvas, w: Float, h: Float, bolt: FloatArray) {
        if (bolt[0] <= 0.004f) return
        // beta54 — BIGGER strike: 0.52 of the short side (was 0.42)
        val unit = min(w, h) * 0.52f / 342f
        ensureBoltGlow(unit)
        c.save()
        c.translate(w / 2f, h / 2f + bolt[1])
        c.scale(bolt[2] * unit, bolt[2] * unit)
        c.translate(-109f, -177f)  // new art center (x 20..198, y 6..348)
        val a = glowArea
        val id = c.saveLayerAlpha(a.left, a.top, a.right, a.bottom, (bolt[0] * 255f).roundToInt())
        blit(c, glowFar!!, a, glowRes)
        blit(c, glowNear!!, a, glowRes)
        drawIce(c)
        c.restoreToCount(id)
        c.restore()
    }

    // ============================================================= PRISM

    /* NeonPrismFx.tsx: .bolt-prism-* and .bolt-neon-hero run 2020 ms inside 2100 ms */
    private val washKeys = arrayOf(k(0f, 0f), k(.22f, 1f), k(.72f, .84f), k(1f, 0f))
    private val beamKeys = arrayOf(                                  // opacity, scaleX
        k(0f, 0f, 0f), k(.18f, 1f, 1f), k(.66f, .94f, 1f), k(.84f, 0f, 1f), k(1f, 0f, 1f))
    private val bodyKeys = arrayOf(                                  // opacity, scale
        k(0f, 0f, .65f), k(.18f, 1f, 1.04f), k(.32f, 1f, 1f), k(.72f, 1f, 1f), k(1f, 0f, .82f))
    private val fanKeys = arrayOf(                                   // opacity, scale
        k(0f, 0f, .08f), k(.16f, 0f, .08f), k(.36f, .92f, 1f), k(.74f, .72f, 1f), k(1f, 0f, 1.1f))
    private val heroKeys = arrayOf(                                  // opacity, scale, tx, ty
        k(0f, 0f, .16f, 0f, 0f), k(.18f, 0f, .16f, 0f, 0f), k(.36f, 1f, 1.01f, 0f, 0f),
        k(.54f, 1f, 1.04f, 0f, 0f), k(.74f, .96f, 1f, 0f, 0f), k(1f, 0f, 1.08f, 16f, -22f))

    private val hero = poly(398f, 54f, 572f, 54f, 432f, 272f, 620f, 272f, 208f, 520f, 308f, 320f, 168f, 320f)
    private val heroShader = boxGradient(RectF(168f, 54f, 620f, 520f), .12f, .92f, .88f, .06f,
        intArrayOf(0xFF22D3EE.toInt(), 0xFF818CF8.toInt(), 0xFFE879F9.toInt(),
            0xFFF43F5E.toInt(), 0xFFFDE047.toInt()),
        floatArrayOf(0f, .28f, .56f, .80f, 1f))
    private val prism = poly(152f, 470f, 202f, 558f, 102f, 558f)
    private val fanRays = listOf(
        Triple(poly(178f, 518f, 355f, 280f, 295f, 392f), 0x22D3EE, .22f),
        Triple(poly(180f, 520f, 510f, 255f, 365f, 380f), 0xE879F9, .19f),
        Triple(poly(182f, 522f, 575f, 145f, 430f, 305f), 0xFDE047, .13f))

    private fun drawHeroSource(c: Canvas) {
        c.drawPath(hero, shaded(heroShader))
        c.drawPath(hero, pen(0xFFFFFF, 4f, .82f, round = false))
    }

    /* #neon-bloom: blur 14, then 4.5 of THAT result; merged under the source */
    private var bloomWide: Bitmap? = null
    private var bloomSoft: Bitmap? = null
    private val bloomArea = RectF(100f, 0f, 690f, 580f)
    private val bloomRes = 0.25f

    private fun ensureBloom() {
        if (bloomWide != null) return
        val src = render(bloomArea, bloomRes) { drawHeroSource(it) }
        val first = blurred(src, 14f * bloomRes)
        bloomWide = first
        bloomSoft = blurred(first, 4.5f * bloomRes)
    }

    private fun scaleAbout(c: Canvas, ox: Float, oy: Float, sx: Float, sy: Float,
                           tx: Float = 0f, ty: Float = 0f) {
        c.translate(ox, oy)
        c.scale(sx, sy)
        c.translate(tx - ox, ty - oy)
    }

    fun prism(canvas: Canvas, widthPx: Float, heightPx: Float, elapsedMs: Float) {
        val w = widthPx / density
        val h = heightPx / density
        val p = (elapsedMs / 2020f).coerceIn(0f, 1f)
        canvas.save()
        canvas.scale(density, density)

        val wash = track(washKeys, p, easeOutCss)[0]
        if (wash > 0.004f) {
            canvas.drawRect(0f, 0f, w, h, shaded(ellipse(w * .28f, h * .76f, w * .36f, h * .32f,
                intArrayOf(argb(0xFFFFFF, .22f), argb(0x22D3EE, .16f), argb(0x22D3EE, 0f)),
                floatArrayOf(0f, .38f, .70f)), wash))
            canvas.drawRect(0f, 0f, w, h, shaded(ellipse(w * .52f, h * .48f, w * .60f, h * .56f,
                intArrayOf(argb(0xC084FC, .22f), argb(0x22D3EE, .12f), argb(0x22D3EE, 0f)),
                floatArrayOf(0f, .42f, .74f)), wash))
        }

        // the padded, centred <svg viewBox="0 0 700 660" meet>
        val pad = if (w >= 640f) 32f else 16f
        val boxW = min(w - 2 * pad, w * .92f)
        val boxH = min(h - 2 * pad, h * .86f)
        val s = min(boxW / 700f, boxH / 660f)
        canvas.save()
        canvas.clipRect((w - boxW) / 2f, (h - boxH) / 2f, (w + boxW) / 2f, (h + boxH) / 2f)
        canvas.translate((w - 700f * s) / 2f, (h - 660f * s) / 2f)
        canvas.scale(s, s)

        val beam = track(beamKeys, p, ease)
        if (beam[0] > 0.004f && abs(beam[1]) > 0.001f) {
            canvas.save()
            scaleAbout(canvas, 18f, 572f, beam[1], 1f)
            canvas.drawLine(18f, 572f, 128f, 528f, pen(0xFFFFFF, 9f, .26f * beam[0]))
            canvas.drawLine(18f, 572f, 128f, 528f, pen(0xFFFFFF, 3.2f, beam[0]))
            canvas.restore()
        }

        val fan = track(fanKeys, p, fanEase)
        if (fan[0] > 0.004f) {
            canvas.save()
            scaleAbout(canvas, 180f, 520f, fan[1], fan[1])
            for ((path, rgb, a) in fanRays) canvas.drawPath(path, solid(rgb, a * fan[0]))
            canvas.restore()
        }

        val bolt = track(heroKeys, p, ease)
        if (bolt[0] > 0.004f) {
            ensureBloom()
            canvas.save()
            scaleAbout(canvas, 208f, 520f, bolt[1], bolt[1], bolt[2], bolt[3])
            val a = bloomArea
            val id = canvas.saveLayerAlpha(a.left, a.top, a.right, a.bottom, (bolt[0] * 255f).roundToInt())
            blit(canvas, bloomWide!!, a, bloomRes)
            blit(canvas, bloomSoft!!, a, bloomRes)
            drawHeroSource(canvas)
            canvas.restoreToCount(id)
            canvas.restore()
        }

        val body = track(bodyKeys, p, ease)
        if (body[0] > 0.004f) {
            val a = body[0]
            canvas.save()
            scaleAbout(canvas, 152f, 528f, body[1], body[1])
            canvas.drawPath(prism, solid(0xFFFFFF, .28f * a))
            canvas.drawPath(prism, pen(0xF8FAFC, 3.5f, a, round = false))
            canvas.drawLine(126f, 528f, 178f, 522f, pen(0xFFFFFF, 3.2f, .95f * a))
            canvas.drawCircle(192f, 520f, 14f, solid(0xFFFFFF, .7f * a))
            canvas.restore()
        }
        canvas.restore()
        canvas.restore()
    }
}
