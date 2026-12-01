import com.bolt.browser.util.QrCore;
import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.File;

/**
 * v1.4.35 probe harness — runs the REAL QrCore (and QrPreviewGeom when the
 * tree carries it) standalone on the desktop JVM for the probe suite.
 * Modes:
 *   decode <img>                 -> HIT <text> dims=WxH | MISS dims=WxH
 *   greenness <img>              -> the greenness-plane decode only
 *   (the QrPreviewGeom leg lives in QrGeomHarness.java)
 */
public class QrProbeHarness {
    public static void main(String[] a) throws Exception {
        String cmd = a[0];
        if (cmd.equals("decode")) {
            BufferedImage im = ImageIO.read(new File(a[1]));
            int w = im.getWidth(), h = im.getHeight();
            int[] px = new int[w * h];
            im.getRGB(0, 0, w, h, px, 0, w);
            String r = QrCore.decodeRobust(px, w, h);
            System.out.println((r == null ? "MISS" : "HIT " + r) + " dims=" + w + "x" + h);
            return;
        }
        if (cmd.equals("greenness")) {
            BufferedImage im = ImageIO.read(new File(a[1]));
            int w = im.getWidth(), h = im.getHeight();
            int[] px = new int[w * h];
            im.getRGB(0, 0, w, h, px, 0, w);
            byte[] g = QrCore.greennessOfArgb(px, w, h);
            String r = QrCore.decodeGreenness(g, w, h);
            System.out.println((r == null ? "MISS" : "HIT " + r) + " dims=" + w + "x" + h);
            return;
        }
        System.out.println("UNKNOWN CMD");
        System.exit(2);
    }
}
