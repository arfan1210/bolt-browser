#!/usr/bin/env python3
"""build_handback_beta82.py — anchor-slices the beta82 feature regions out of
the LIVE files (never hand-typed — the beta50 law) into HANDBACK.md's section 3."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rd(p):
    return open(os.path.join(ROOT, p), encoding="utf8", errors="replace").read()


def slice_between(src, start, end, keep_start=True):
    a = src.find(start)
    assert a >= 0, "anchor not found: " + start[:60]
    if keep_start:
        b = src.find(end, a + len(start))
        assert b > a, "end anchor not found: " + end[:60]
        return src[a:b]
    b = src.find(end, a)
    return src[a:b]


KT = rd("app/src/main/java/com/bolt/browser/util/ShieldLevelControl.kt")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
QT = rd("app/src/main/java/com/bolt/browser/util/QuickTiles.java")

kt_head = slice_between(KT, "class ShieldLevelControl(", "    override fun onMeasure")
kt_touch = slice_between(KT, "    override fun onTouchEvent(e: MotionEvent): Boolean {",
                         "    override fun onDraw(canvas: Canvas) {")
kt_palette = slice_between(KT, "    companion object {", "}\n", keep_start=True)[:1800]
ba_header = slice_between(BA, "    protected View shieldPillHeader(long all, String saved) {",
                          "    /** v1.4.37-beta81 (P1) \u2014 the detent for a preset id")
ba_paint = slice_between(BA, "    protected void paintShieldBadge(TextView badge, TextView caption, int d,",
                         "    /** v1.4.37-beta81 (P1) \u2014 the detent for a preset id")
ba_walk = slice_between(BA, "    private List<Tab> tabSwipeOrder() {",
                        "    /**\n     * v1.3.38 FIELD FIX")
qt_default = slice_between(QT, "    public static final String[] DEFAULT = {",
                          "    /** the beta11 default (the migration's comparison key, verbatim). */")
qt_chain = slice_between(QT, "        // the dated default-upgrade chain (the migration law): the beta11",
                         "        } catch (Throwable ignored) {}\n        return out;")

open("/tmp/hb_slices.py.out", "w").write("OK")
import json
json.dump({"kt_head": kt_head, "kt_touch": kt_touch, "kt_palette": kt_palette,
           "ba_header": ba_header, "ba_paint": ba_paint, "ba_walk": ba_walk,
           "qt_default": qt_default, "qt_chain": qt_chain},
          open("/tmp/hb_slices.json", "w"))
print("slices ok:",
      "kt_head", len(kt_header := kt_head), "kt_touch", len(kt_touch),
      "ba_header", len(ba_header), "ba_walk", len(ba_walk),
      "qt_default", len(qt_default), "qt_chain", len(qt_chain))
