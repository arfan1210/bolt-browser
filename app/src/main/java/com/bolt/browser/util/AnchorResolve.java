package com.bolt.browser.util;

/**
 * v1.4.37-beta3 (P4) — THE ANCHOR RESOLVE DOOR (PURE, gate-compiled).
 *
 * The field corpse: "long-press on links (Google results) opens
 * NOTHING; only the legacy image menu works for images". The beta2 gate
 * decided on the SYNCHRONOUS getHitTestResult alone and its NONE exit
 * sat BEFORE the async requestFocusNodeHref resolver was built — a
 * wrapped/redirect anchor (Google's /url?q=… hops, js-click anchors)
 * never reached any resolver. The fix: the primary door resolves the
 * anchor by TOUCH COORDINATES in the page itself
 * (elementFromPoint(x,y).closest('a') — works on wrapped, redirect and
 * js-click anchors), requestFocusNodeHref stays the secondary; the
 * themed sheet opens for ANY resolved http(s) href; the image rows keep
 * their own door; text selection is never stolen (no anchor resolved =>
 * the plain return-false path).
 */
public final class AnchorResolve {

    /** no menu (plain text — the selection path stays). */
    public static final int DOOR_NONE = 0;
    /** the themed link sheet (any resolved http(s) href). */
    public static final int DOOR_SHEET = 1;
    /** the image menu (the sync image hit — the legacy rows). */
    public static final int DOOR_IMAGE = 2;

    private AnchorResolve() {}

    /**
     * the in-page probe: resolves the element under the finger to its
     * nearest anchor href (plus an image src when the element is one).
     * v1.4.37-beta4 (P4): the anchor resolves FIRST — the image door
     * never outranks it — the walk crosses SHADOW-DOM boundaries (the
     * composed ancestor chain: getRootNode().host), and the coordinate
     * scale is computed IN-PAGE (visualViewport.scale — the deprecated
     * WebView.getScale() no longer reflects pinch zoom; it stays the
     * fallback argument). Coordinates are VIEW px.
     * Never throws; a null/undefined reply is the no-anchor answer.
     * v1.4.37-beta32 (P6) — THE DARK-FIX FIELDS ride the SAME probe:
     *   s — a CSS selector for the element under the finger (id first,
     *       then its class chain, then the tag; digits/quotes stripped —
     *       the darkFixCss parser's shape), for the manual dark-fix
     *       picker (the field's ask: hold an element -> invert it).
     *   t — the element's OWN direct text length (child text nodes):
     *       a text-bearing element keeps the native text-selection
     *       long-press; a picture/container element opens the dark
     *       picker sheet instead (the dead-end corpse: door=selection
     *       resolved NOTHING for non-anchor containers).
     */
    public static String probeJs(float xView, float yView, float scale) {
        return "(function(){try{var sc=(window.visualViewport&&visualViewport.scale)||"
                + trim(scale) + ";"
                + "var x=" + trim(xView) + "/sc,y=" + trim(yView) + "/sc;"
                + "var e=document.elementFromPoint(x,y);"
                + "if(!e)return JSON.stringify({h:'',i:'',s:'',t:0});"
                + "var a=null,href='',n=e;"
                + "while(n){"
                + "a=n.closest?n.closest('a'):null;"
                + "if(a&&(a.href||'')){href=a.href;break;}"
                + "var root=n.getRootNode?n.getRootNode():null;"
                + "if(root&&root.host){n=root.host;}else break;}"
                + "var img=(e.tagName==='IMG')?e:(a?a.querySelector('img'):null);"
                // v1.4.37-beta32 (P6) — the element's own DIRECT text
                // (child TEXT nodes only — a link's label counts on the
                // link, a container's paragraph text counts on the
                // paragraph; a logo/card wrapper carries none)
                + "var tw=0;try{for(var ci=0;ci<e.childNodes.length;ci++){"
                + "var nd=e.childNodes[ci];"
                + "if(nd.nodeType===3&&nd.textContent)tw+=nd.textContent.trim().length;}}catch(x){}"
                // v1.4.37-beta32 (P6) — the dark-fix selector: id > class
                // chain > tag (no quotes, no spaces — the darkFixCss
                // parser's law; a numeric-start class is escaped, the
                // rest ride verbatim)
                + "var s='';try{var tn=(e.tagName||'').toLowerCase();"
                + "var id=e.id?String(e.id):'';"
                + "var cn=e.className;"
                + "if(cn&&cn.baseVal!==undefined)cn=cn.baseVal;"
                + "cn=cn?String(cn):'';"
                + "if(id&&!/^\\d/.test(id)&&/[\\w-]+$/.test(id)){s='#'+id;}"
                + "else{var parts=cn.split(/\\s+/).filter(function(p){return p&&!/^\\d/.test(p)&&/^[\\w-]+$/.test(p);});"
                + "if(parts.length){var css=[tn];"
                + "for(var pi=0;pi<parts.length&&pi<2;pi++)css.push('.'+parts[pi]);"
                + "s=css.join('');}"
                + "else{s=tn;}}"
                + "if(a){var aid=a.id,acl=(a.className&&a.className.baseVal!==undefined)?a.className.baseVal:a.className;"
                + "if(aid&&!/^\\d/.test(aid)&&/[\\w-]+$/.test(aid)){s='#'+aid;}}"
                + "}catch(x){}"
                + "return JSON.stringify({h:href,i:img?(img.src||''):'',s:s,t:tw});"
                + "}catch(err){return ''}})();";
    }

    private static String trim(float v) {
        return Float.toString(v);   // "120.0" — the digits the probe needs
    }

    /**
     * the door decision for a long-press answer.
     *
     * @param hitType    the SYNC HitTestResult type (0 = unknown — the
     *                   wrapped-anchor class the coordinates door owns)
     * @param href       the RESOLVED anchor href (any door's answer)
     * @param imageExtra the sync image extra (an image hit's src)
     */
    public static int door(int hitType, String href, String imageExtra) {
        if (HitTestGate.isResolvable(href)) return DOOR_SHEET;
        if (imageExtra != null && !imageExtra.trim().isEmpty()
                && (hitType == HitTestGate.HT_IMAGE_TYPE
                    || hitType == HitTestGate.HT_SRC_IMAGE_ANCHOR_TYPE)) {
            return DOOR_IMAGE;
        }
        return DOOR_NONE;
    }
}
