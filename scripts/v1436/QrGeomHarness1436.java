import com.bolt.browser.util.QrPreviewGeom;

/**
 * v1.4.36 probe harness — the QrPreviewGeom leg. Compiles only on trees
 * that carry the class; the v1.4.35 RED run uses the theta-law transcription
 * (the probe strips the marked v1.4.36 block on a tree that predates it —
 * the same trick QrProbeHarness rides for the greenness leg).
 *
 * geom sensor display producer user vw vh bw bh aw ah [posture]
 *   theta=  net=  upright=  content=  chain=  [postDisp= postNet= postContent=]
 * rotcorr measuredArrival predictedArrival
 *   corr=
 */
public class QrGeomHarness {
    public static void main(String[] a) throws Exception {
        String cmd = a[0];
        if (cmd.equals("geom")) {
            int sensor = Integer.parseInt(a[1]);
            int display = Integer.parseInt(a[2]);
            int producer = Integer.parseInt(a[3]);
            int user = Integer.parseInt(a[4]);
            int vw = Integer.parseInt(a[5]);
            int vh = Integer.parseInt(a[6]);
            int bw = Integer.parseInt(a[7]);
            int bh = Integer.parseInt(a[8]);
            int aw = Integer.parseInt(a[9]);
            int ah = Integer.parseInt(a[10]);
            int theta = QrPreviewGeom.thetaFor(sensor, display, producer, user);
            float[] undo = QrPreviewGeom.undoFill(bw, bh, vw, vh);
            // v1.4.36 STRIP-MARKER: probe strips this block on pre-1436 trees
            int net = QrPreviewGeom.netDisplayed(producer, theta);
            float[] up = QrPreviewGeom.uprightDims(aw, ah, net);
            float s = QrPreviewGeom.letterboxScale(up[0], up[1], vw, vh);
            float chain = QrPreviewGeom.chainAnisotropy(bw, bh, vw, vh);
            StringBuilder sb = new StringBuilder();
            sb.append("theta=").append(theta)
              .append(" net=").append(net)
              .append(" undo=").append(undo[0]).append("x").append(undo[1])
              .append(" upright=").append(Math.round(up[0])).append("x").append(Math.round(up[1]))
              .append(" s=").append(s)
              .append(" content=").append(Math.round(up[0] * s)).append("x").append(Math.round(up[1] * s))
              .append(" chain=").append(chain);
            if (a.length > 11) {
                int posture = Integer.parseInt(a[11]);
                int disp = QrPreviewGeom.displayDegForPosture(posture);
                int pTheta = QrPreviewGeom.thetaFor(sensor, disp, producer, user);
                int pNet = QrPreviewGeom.netDisplayed(producer, pTheta);
                float[] pUp = QrPreviewGeom.uprightDims(aw, ah, pNet);
                float pS = QrPreviewGeom.letterboxScale(pUp[0], pUp[1], vw, vh);
                sb.append(" postDisp=").append(disp)
                  .append(" postTheta=").append(pTheta)
                  .append(" postNet=").append(pNet)
                  .append(" postContent=").append(Math.round(pUp[0] * pS))
                  .append("x").append(Math.round(pUp[1] * pS));
            }
            System.out.println(sb);
            return;
        }
        if (cmd.equals("rotcorr")) {
            int arrival = Integer.parseInt(a[1]);
            int model = Integer.parseInt(a[2]);
            System.out.println("corr=" + QrPreviewGeom.rotCorrection(arrival, model));
            return;
        }
        System.out.println("UNKNOWN CMD");
    }
}
