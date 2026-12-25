package com.bolt.browser.util

import android.graphics.Canvas
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RadialGradient
import android.graphics.Shader
import kotlin.math.cos
import kotlin.math.min
import kotlin.math.sin

/**
 * Neon app open / close: the launcher icon built out of light.
 *
 * ONE timeline, t = 0 (dark) .. 1 (the complete app icon):
 * prism assembles -> flashlight beam enters it -> refracted rays leave the
 * tip -> the icon's thunder fills from the prism outwards.
 * Open plays t forwards and close plays it backwards, so the exit is always
 * the exact reverse of how the light formed the icon.
 *
 * All geometry is the neon launcher icon's own (64 x 64 art units).
 */
class NeonLightFx {

    private val fill = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.FILL }
    private val line = Paint(Paint.ANTI_ALIAS_FLAG).apply {
        style = Paint.Style.STROKE
        strokeCap = Paint.Cap.ROUND
        strokeJoin = Paint.Join.ROUND
    }

    private val boltPts = floatArrayOf(
        36.5f, 7.5f, 49.5f, 7.5f, 38f, 24.5f, 52.5f, 24.5f, 22f, 49.5f, 30f, 30f, 18.5f, 30f)
    private val bolt = Path().apply {
        moveTo(boltPts[0], boltPts[1])
        for (i in 2 until boltPts.size step 2) lineTo(boltPts[i], boltPts[i + 1])
        close()
    }
    private val prism = Path().apply {
        moveTo(14.5f, 44.5f); lineTo(22.5f, 56.5f); lineTo(8.5f, 56.5f); close()
    }
    private val wedgeCyan = Path().apply {
        moveTo(18.5f, 49.5f); lineTo(32f, 29f); lineTo(24f, 44f); close()
    }
    private val wedgePink = Path().apply {
        moveTo(18.5f, 49.5f); lineTo(47f, 26f); lineTo(30f, 42f); close()
    }

    private val shard = Path()

    /**
     * @param t     formation amount, 0 = nothing, 1 = the complete icon
     * @param alpha master opacity (the caller fades the whole scene in/out)
     */
    fun draw(c: Canvas, w: Float, h: Float, t: Float, alpha: Float) {
        if (alpha <= 0.004f || w <= 0f || h <= 0f) return
        val assemble = smooth(seg(t, 0.00f, 0.24f))
        val beam = smooth(seg(t, 0.22f, 0.40f))
        val rays = smooth(seg(t, 0.37f, 0.52f))
        val front = seg(t, 0.41f, 0.93f)

        val s = min(w * 0.84f / 50f, h * 0.56f / 49f)
        val save = c.save()
        c.translate(w * 0.5f - 27.5f * s, h * 0.5f - 32f * s)
        c.scale(s, s)

        // the flashlight: a soft source glow that exists only while light is on
        if (beam > 0.01f) {
            glow(c, 15.4f, 50.6f, 23f, 0x22D3EE, 0.24f * beam * alpha)
            glow(c, 2.5f, 54.5f, 7f, 0xFFFFFF, 0.75f * beam * alpha)
        }

        drawRefraction(c, rays, front, alpha)
        drawBolt(c, front, alpha)
        drawPrism(c, assemble, beam, alpha)
        drawBeam(c, beam, alpha)
        drawPhotons(c, front, alpha)
        c.restoreToCount(save)
    }

    /** how far along the prism-tip -> far-end axis a point sits (0..1). */
    private fun along(x: Float, y: Float): Float =
        (((x - 22f) * 27.5f + (y - 49.5f) * -42f) / 2520.25f).coerceIn(0f, 1f)

    /** soft light envelope: wide feather, so light fades away rather than wipes. */
    private fun lit(u: Float, front: Float): Float =
        smooth(((front * (1f + FEATHER) - u) / FEATHER).coerceIn(0f, 1f))

    /** the icon's spectrum, with the light envelope baked into each stop. */
    private fun spectrum(front: Float, alpha: Float, white: Boolean): Shader {
        val n = 25
        val colors = IntArray(n)
        val stops = FloatArray(n)
        for (i in 0 until n) {
            val u = i / (n - 1f)
            stops[i] = u
            val rgb = if (white) 0xFFFFFF else hue(u)
            colors[i] = argb(rgb, lit(u, front) * alpha)
        }
        return LinearGradient(22f, 49.5f, 49.5f, 7.5f, colors, stops, Shader.TileMode.CLAMP)
    }

    private fun hue(u: Float): Int {
        val g = (-0.077f + 1.17f * u).coerceIn(0f, 1f)
        var i = 0
        while (i < HUE_AT.size - 2 && g > HUE_AT[i + 1]) i++
        val k = ((g - HUE_AT[i]) / (HUE_AT[i + 1] - HUE_AT[i])).coerceIn(0f, 1f)
        return mix(HUE[i], HUE[i + 1], k)
    }

    private fun drawBolt(c: Canvas, front: Float, alpha: Float) {
        if (front <= 0.001f) return
        // the whole letter dims a little as the light drains out of it
        val power = (0.45f + 0.55f * smooth((front * 1.5f).coerceAtMost(1f))) * alpha

        val halo = spectrum(front, 1f, false)
        line.shader = halo
        for (k in 0 until HALO_W.size) {
            line.strokeWidth = HALO_W[k]
            line.alpha = (HALO_A[k] * power * 255f).toInt()
            c.drawPath(bolt, line)
        }
        fill.shader = halo
        fill.alpha = (power * 255f).toInt()
        c.drawPath(bolt, fill)

        line.shader = spectrum(front, 0.62f, true)
        line.strokeWidth = 0.95f
        line.alpha = (power * 255f).toInt()
        c.drawPath(bolt, line)
        line.shader = null
        fill.shader = null
        line.alpha = 255
        fill.alpha = 255
    }

    /** refracted light: the icon's two faint wedges plus a ray to every corner. */
    private fun drawRefraction(c: Canvas, rays: Float, front: Float, alpha: Float) {
        if (rays <= 0.004f) return
        val ex = 21.5f
        val ey = 49.5f

        var sv = c.save()
        c.translate(18.5f, 49.5f)
        c.scale(rays, rays)
        c.translate(-18.5f, -49.5f)
        fill.color = argb(0x22D3EE, 0.26f * rays * alpha)
        c.drawPath(wedgeCyan, fill)
        fill.color = argb(0xE879F9, 0.22f * rays * alpha)
        c.drawPath(wedgePink, fill)
        c.restoreToCount(sv)

        sv = c.save()
        for (i in 0 until boltPts.size step 2) {
            val x = boltPts[i]
            val y = boltPts[i + 1]
            if (y > 45f) continue // the tip is the exit point itself
            val u = along(x, y)
            val reach = rays * (0.35f + 0.65f * lit(u * 0.8f, front))
            // brightest while light is travelling, faint once the letter is solid
            val a = rays * (0.10f + 0.68f * (1f - lit(u, front))) * alpha
            val tx = ex + (x - ex) * reach
            val ty = ey + (y - ey) * reach
            line.color = argb(hue(u), a * 0.35f)
            line.strokeWidth = 1.7f
            c.drawLine(ex, ey, tx, ty, line)
            line.color = argb(mix(hue(u), 0xFFFFFF, 0.45f), a)
            line.strokeWidth = 0.42f
            c.drawLine(ex, ey, tx, ty, line)
        }
        c.restoreToCount(sv)
    }

    private fun drawPrism(c: Canvas, assemble: Float, beam: Float, alpha: Float) {
        if (assemble <= 0.004f) return
        if (assemble >= 0.999f) {
            fill.shader = LinearGradient(
                8.5f, 44.5f, 22.5f, 56.5f,
                intArrayOf(argb(0xFFFFFF, 0.50f), argb(0xC4B5FD, 0.22f), argb(0x22D3EE, 0.34f)),
                floatArrayOf(0f, 0.55f, 1f), Shader.TileMode.CLAMP)
            fill.alpha = (alpha * 255f).toInt()
            c.drawPath(prism, fill)
            fill.shader = null
            fill.alpha = 255
            line.color = argb(0xF1F5F9, 0.9f * alpha)
            line.strokeWidth = 1.15f
            c.drawPath(prism, line)
        } else {
            drawShards(c, assemble, alpha)
        }
        if (beam > 0.6f) {
            val k = (beam - 0.6f) / 0.4f
            glow(c, 21.5f, 49.5f, 6.5f, 0xFFFFFF, 0.6f * k * alpha)
            fill.color = argb(0xFFFFFF, 0.72f * k * alpha)
            c.drawCircle(21.5f, 49.5f, 2.2f, fill)
        }
    }

    /** the prism as 16 glass shards that fly together / crumble apart. */
    private fun drawShards(c: Canvas, assemble: Float, alpha: Float) {
        val n = 4
        var index = 0
        for (row in 0 until n) {
            for (col in 0 until 2 * row + 1) {
                index++
                val down = col % 2 == 1
                val j = col / 2
                // triangle corners on the barycentric grid of the prism
                val ax = px(row, j, n); val ay = py(row, n)
                val bx: Float; val by: Float; val cx: Float; val cy: Float
                if (down) {
                    bx = px(row, j + 1, n); by = py(row, n)
                    cx = px(row + 1, j + 1, n); cy = py(row + 1, n)
                } else {
                    bx = px(row + 1, j, n); by = py(row + 1, n)
                    cx = px(row + 1, j + 1, n); cy = py(row + 1, n)
                }
                val mx = (ax + bx + cx) / 3f
                val my = (ay + by + cy) / 3f
                val seed = ((index * 37) % 16) / 16f
                val here = smooth(((assemble - seed * 0.45f) / 0.55f).coerceIn(0f, 1f))
                if (here <= 0.004f) continue
                val away = 1f - here
                val ang = index * 2.39996f
                val dx = (mx - 15.5f) * 1.7f * away + cos(ang) * 4.5f * away
                val dy = (my - 52.5f) * 1.7f * away + sin(ang) * 4.5f * away - 2f * away
                val sv = c.save()
                c.translate(dx, dy)
                c.rotate((seed - 0.5f) * 260f * away, mx, my)
                shard.reset()
                shard.moveTo(ax, ay); shard.lineTo(bx, by); shard.lineTo(cx, cy); shard.close()
                fill.color = argb(if (index % 3 == 0) 0x22D3EE else 0xC4B5FD, 0.34f * here * alpha)
                c.drawPath(shard, fill)
                line.color = argb(0xF1F5F9, (0.25f + 0.55f * away) * here * alpha)
                line.strokeWidth = 0.34f
                c.drawPath(shard, line)
                c.restoreToCount(sv)
            }
        }
    }

    /** grid point j (0..row) on row [row] of the prism, apex to base. */
    private fun py(row: Int, n: Int): Float = 44.5f + 12f * row / n
    private fun px(row: Int, j: Int, n: Int): Float =
        14.5f + (8f * j - 6f * (row - j)) / n

    /** source -> prism face, then through the glass to the exit node. */
    private fun drawBeam(c: Canvas, beam: Float, alpha: Float) {
        if (beam <= 0.004f) return
        val outer = (beam / 0.55f).coerceAtMost(1f)
        val ox = 2.5f + 8.7f * outer
        val oy = 54.5f - 3.7f * outer
        line.color = argb(0xFFFFFF, 0.26f * alpha)
        line.strokeWidth = 2.8f
        c.drawLine(2.5f, 54.5f, ox, oy, line)
        line.color = argb(0xFFFFFF, alpha)
        line.strokeWidth = 1.25f
        c.drawLine(2.5f, 54.5f, ox, oy, line)
        var hx = ox
        var hy = oy
        val inner = ((beam - 0.55f) / 0.45f).coerceIn(0f, 1f)
        if (inner > 0f) {
            hx = 11.5f + 8.5f * inner
            hy = 50.8f - 0.8f * inner
            line.color = argb(0xFFFFFF, 0.92f * alpha)
            line.strokeWidth = 1.1f
            c.drawLine(11.5f, 50.8f, hx, hy, line)
        }
        if (beam < 0.995f) glow(c, hx, hy, 3.6f, 0xFFFFFF, 0.9f * alpha)
    }

    /** motes of light riding the edge of the envelope, in or out. */
    private fun drawPhotons(c: Canvas, front: Float, alpha: Float) {
        val busy = 4f * front * (1f - front)
        if (busy <= 0.02f) return
        for (i in 0 until 22) {
            val seed = (i * 0.618034f) % 1f
            var u = seed + front * 1.6f
            u -= u.toInt()
            val near = 1f - kotlin.math.abs(u - front).coerceAtMost(0.45f) / 0.45f
            val a = busy * near * alpha
            if (a <= 0.02f) continue
            val side = ((i * 0.754878f) % 1f - 0.5f) * 19f * (0.25f + u)
            val x = 22f + 27.5f * u + 0.84f * side
            val y = 49.5f - 42f * u + 0.55f * side
            glow(c, x, y, 1.8f, hue(u), 0.55f * a)
            fill.color = argb(0xFFFFFF, a)
            c.drawCircle(x, y, 0.28f + 0.22f * seed, fill)
        }
    }

    private fun glow(c: Canvas, x: Float, y: Float, r: Float, rgb: Int, a: Float) {
        if (a <= 0.004f) return
        fill.shader = RadialGradient(x, y, r, argb(rgb, a), argb(rgb, 0f), Shader.TileMode.CLAMP)
        fill.color = 0xFFFFFFFF.toInt()
        c.drawCircle(x, y, r, fill)
        fill.shader = null
    }

    private fun seg(p: Float, a: Float, b: Float): Float =
        ((p - a) / (b - a)).coerceIn(0f, 1f)

    private fun smooth(t: Float): Float = t * t * (3f - 2f * t)

    private fun argb(rgb: Int, a: Float): Int =
        ((a.coerceIn(0f, 1f) * 255f).toInt() shl 24) or (rgb and 0x00FFFFFF)

    private fun mix(a: Int, b: Int, t: Float): Int {
        val r = (((a shr 16) and 0xFF) + ((((b shr 16) and 0xFF) - ((a shr 16) and 0xFF)) * t)).toInt()
        val g = (((a shr 8) and 0xFF) + ((((b shr 8) and 0xFF) - ((a shr 8) and 0xFF)) * t)).toInt()
        val bl = ((a and 0xFF) + (((b and 0xFF) - (a and 0xFF)) * t)).toInt()
        return (r shl 16) or (g shl 8) or bl
    }

    private companion object {
        const val FEATHER = 0.55f
        val HUE = intArrayOf(0x22D3EE, 0x818CF8, 0xE879F9, 0xF43F5E, 0xFDE047)
        val HUE_AT = floatArrayOf(0f, 0.28f, 0.56f, 0.80f, 1f)
        val HALO_W = floatArrayOf(6.4f, 4.2f, 2.4f)
        val HALO_A = floatArrayOf(0.07f, 0.12f, 0.22f)
    }
}
