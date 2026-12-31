package com.bolt.browser.util;

import android.content.Context;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;

/**
 * v1.4.37-beta110 (P1.1) — THE CRASH RECORD.
 *
 * The owner's beta109 log had a process death (split pick -> cold restart)
 * with NO stack anywhere: the v1.3.20 handler wrote the stack to diag.log,
 * but that path allocates a StringWriter + printStackTrace and can be lost
 * when the crash is an OOM. This class writes a SMALL, PRIVACY-SAFE record
 * first: exception class, thread name and the top 12 stack frames (class +
 * method + line only — never the message, never a URL/cookie/token/path).
 *
 * Files: files/crash/last.txt (consumed at the next launch, which logs
 * "crash last=<sig> top=<frame>" and Storage's crash class counts it).
 */
public final class CrashLog {

    private static volatile boolean pending = false;

    private CrashLog() {}

    private static File dir(Context c) { return new File(c.getFilesDir(), "crash"); }
    private static File lastFile(Context c) { return new File(dir(c), "last.txt"); }

    /** write the minimal record + the capture diag line. Never throws. */
    public static void write(Context c, Thread t, Throwable e) {
        try {
            if (c == null || e == null) return;
            Context app = c.getApplicationContext() == null ? c : c.getApplicationContext();
            String sig = safe(e.getClass().getName(), 120);
            StackTraceElement[] st = e.getStackTrace();
            String top = "?";
            if (st != null && st.length > 0 && st[0] != null) {
                top = safe(st[0].getClassName() + "." + st[0].getMethodName()
                        + ":" + st[0].getLineNumber(), 160);
            }
            StringBuilder sb = new StringBuilder(1024);
            sb.append("sig=").append(sig).append('\n');
            sb.append("top=").append(top).append('\n');
            sb.append("thread=").append(safe(t == null ? "?" : t.getName(), 60)).append('\n');
            sb.append("stack=");
            int n = 0;
            if (st != null) {
                for (StackTraceElement f : st) {
                    if (f == null) continue;
                    sb.append('\n').append(safe(f.getClassName() + "." + f.getMethodName()
                            + ":" + f.getLineNumber(), 180));
                    if (++n >= 12) break;
                }
            }
            sb.append('\n');
            File d = dir(app);
            if (!d.isDirectory()) d.mkdirs();
            File tmp = new File(d, "last.tmp");
            FileOutputStream o = null;
            try {
                o = new FileOutputStream(tmp);
                o.write(sb.toString().getBytes(StandardCharsets.UTF_8));
                try { o.getFD().sync(); } catch (Throwable ignored) {}
            } finally {
                if (o != null) try { o.close(); } catch (Throwable ignored) {}
            }
            File dst = lastFile(app);
            if (dst.exists()) dst.delete();
            if (!tmp.renameTo(dst)) {
                // rename refused: write straight to the target as the fallback
                FileOutputStream o2 = null;
                try {
                    o2 = new FileOutputStream(dst);
                    o2.write(sb.toString().getBytes(StandardCharsets.UTF_8));
                } finally {
                    if (o2 != null) try { o2.close(); } catch (Throwable ignored) {}
                }
                try { tmp.delete(); } catch (Throwable ignored) {}
            }
            Diag.logSync(app, "crash caught sig=" + sig + " top=" + top);
        } catch (Throwable ignored) {}
    }

    /** class/method/line names only — never messages or user data. */
    private static String safe(String s, int max) {
        if (s == null) return "";
        StringBuilder b = new StringBuilder(Math.min(s.length(), max));
        for (int i = 0; i < s.length() && b.length() < max; i++) {
            char ch = s.charAt(i);
            boolean ok = (ch >= 'A' && ch <= 'Z') || (ch >= 'a' && ch <= 'z')
                    || (ch >= '0' && ch <= '9') || ch == '.' || ch == '_' || ch == '$'
                    || ch == ':' || ch == '-' || ch == '/';
            b.append(ok ? ch : '_');
        }
        return b.toString();
    }

    /** {sig, top} of the last record, or null when none. */
    public static String[] peekLast(Context c) {
        try {
            File f = lastFile(c);
            if (!f.isFile() || f.length() <= 0 || f.length() > 8192) return null;
            byte[] raw = new byte[(int) f.length()];
            FileInputStream in = new FileInputStream(f);
            int off = 0;
            try {
                while (off < raw.length) {
                    int r = in.read(raw, off, raw.length - off);
                    if (r < 0) break;
                    off += r;
                }
            } finally { try { in.close(); } catch (Throwable ignored) {} }
            String txt = new String(raw, 0, off, StandardCharsets.UTF_8);
            String sig = "?", top = "?";
            for (String line : txt.split("\n")) {
                if (line.startsWith("sig=")) sig = line.substring(4).trim();
                else if (line.startsWith("top=")) top = line.substring(4).trim();
            }
            return new String[]{sig, top};
        } catch (Throwable t) { return null; }
    }

    public static void clearLast(Context c) {
        try {
            File f = lastFile(c);
            if (f.exists()) f.delete();
        } catch (Throwable ignored) {}
    }

    public static boolean hasPending() { return pending; }
    public static void setPending(boolean v) { pending = v; }
    public static void clearPending() { pending = false; }
}
