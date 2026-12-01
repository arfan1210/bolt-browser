import com.bolt.browser.util.QrPreviewGeom;

/**
 * v1.4.35 probe harness — the QrPreviewGeom leg (compiles only on trees
 * that carry the class; the v1.4.34 RED run uses the transcribed recipe
 * inside the probe instead).
 */
public class QrGeomHarness {
    public static void main(String[] a) throws Exception {
        int sensor = Integer.parseInt(a[0]);
        int display = Integer.parseInt(a[1]);
        int producer = Integer.parseInt(a[2]);
        int user = Integer.parseInt(a[3]);
        int vw = Integer.parseInt(a[4]);
        int vh = Integer.parseInt(a[5]);
        int bw = Integer.parseInt(a[6]);
        int bh = Integer.parseInt(a[7]);
        int theta = QrPreviewGeom.thetaFor(sensor, display, producer, user);
        float[] undo = QrPreviewGeom.undoFill(bw, bh, vw, vh);
        float[] up = QrPreviewGeom.uprightDims(bw, bh, theta);
        float s = QrPreviewGeom.letterboxScale(up[0], up[1], vw, vh);
        float chain = QrPreviewGeom.chainAnisotropy(bw, bh, vw, vh);
        System.out.println("theta=" + theta
                + " undo=" + undo[0] + "x" + undo[1]
                + " upright=" + Math.round(up[0]) + "x" + Math.round(up[1])
                + " s=" + s
                + " content=" + Math.round(up[0] * s) + "x" + Math.round(up[1] * s)
                + " chain=" + chain);
    }
}
