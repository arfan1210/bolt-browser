package com.bolt.browser.util;

import android.content.Context;

import java.io.File;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;
import java.util.ArrayDeque;

/**
 * v1.3.20 — tiny persistent diagnostics log (renderer deaths, uncaught
 * exceptions, app starts). Lives in the app's private files dir; capped so it
 * can never grow unbounded. Purpose: the v1.3.18/19 "YouTube crashes" field
 * reports could never be backed by a logcat capture (no PC / no adb on the
 * user side) — every future "it crashed" report now carries evidence: the
 * diag log is one tap away from the crash-notice page (Bolt.copyDiag() copies
 * it to the clipboard, the user pastes it into chat).
 *
 * v1.3.29 — BUFFERED writes. The v1.3.28 field log showed the chatty lines
 * (rendererPolicies/trim/media events) firing up to ~1 Hz while backgrounded,
 * and every single Diag.log did open+write+close on a FileOutputStream plus a
 * new SimpleDateFormat — real I/O burn in the exact state we are trying to
 * make cheap. log() now appends to an in-memory buffer flushed (a) when 64
 * lines are pending, (b) every 5 s by a daemon flusher, (c) before any read.
 * The lines that must SURVIVE the process dying (app start, PROC_KILL
 * forensics, watchdog recovery, uncaught exceptions) go through logSync(),
 * which flushes everything immediately. Buffering may lose the final <5 s of
 * chatty lines at a hard kill — the keepalive evidence channel (the
 * media_heartbeat file + logSync lines) is unaffected.
 *
 * Deliberately dependency-free and never-throwing: diagnostics must be the
 * last thing standing when things go wrong.
 *
 * v1.4.37-beta39 (P0) — THE LOG SURVIVAL LAW (the maintainer's #1: the
 * 64 KB CAP did f.delete() when crossed — the WHOLE log wiped mid-test,
 * the field's "logs refresh on reload": a session's evidence evaporated
 * the moment the chatty diag layer crossed 64 KB, so every "send me
 * the log" ask answered itself with a half-empty file). THE FIX, three
 * laws: (a) ROTATE-KEEP-TAIL — crossing the cap now rotates diag.log
 * to diag.log.1 (the previous rotation's .1 dies; tail() reads BOTH
 * files oldest-first so the exported log keeps continuity) and the
 * rotate names itself (diag rotate kept=N bytes=N); never delete-all
 * again. CAP raised 64 KB -> 512 KB (the brief's band; ~2x with .1 on
 * disk = bounded at ~1 MB). (b) THE FLUSH DOOR — public flush() for the
 * lifecycle: BrowserActivity.onStop/onPause AND BoltApp's
 * onActivityStopped (startedActivities==0) flush the buffer BEFORE the
 * OS can kill the process — the buffered <5 s window never loses more
 * evidence at an app switch. (c) THE TRIM/STOP SLEEP LEG rides BoltApp
 * (onTrimMemory >= MODERATE sleeps the background tabs' renderers; the
 * full stop sleeps idle-per-policy tabs — the 92-tab process kill
 * class). See BoltApp for the tabs slept= lines.
 */
public final class Diag {

    private static final String NAME = "diag.log";
    /** the rotated predecessor (the rotate-keep-tail law's other half). */
    private static final String NAME1 = "diag.log.1";
    private static final long CAP = 512 * 1024;  // v1.4.37-beta39: 64K->512K (the log-survival law)
    private static final int FLUSH_LINES = 64;
    private static final long FLUSH_MS = 5_000;
    private static final Object LOCK = new Object();
    private static final ArrayDeque<String> PENDING = new ArrayDeque<>();
    private static Thread FLUSHER = null;
    private static Context APPCTX = null;        // application context only — no leaks

    private Diag() {}

    /** timestamped line (buffered — see class doc).
     * v1.4.37-beta30 (P10) — THE FLUSH-HOP LAW (the field: the browser
     * feels a bit laggy while tapping places to shift the cursor while
     * typing): the touch path logs (edgeNav/ptr/pw lines fire on nearly
     * every tap), and when the 64-line buffer filled, flushLocked() ran
     * the real file open+write+close ON THE MAIN THREAD mid-gesture — a
     * several-ms stall exactly when the user touched. The size-triggered
     * flush now HOPS to a background executor when the caller is the
     * main thread (logSync keeps its synchronous contract — evidence
     * lines that must survive the process still write immediately). */
    public static void log(Context c, String line) {
        try {
            boolean hop = false;
            synchronized (LOCK) {
                PENDING.add(stamp() + " " + line);
                ensureFlusherLocked(c);
                if (PENDING.size() >= FLUSH_LINES) {
                    if (android.os.Looper.myLooper()
                            == android.os.Looper.getMainLooper()) {
                        hop = true;      // never write files on the UI thread
                    } else {
                        flushLocked();
                    }
                }
            }
            if (hop) {
                try {
                    FLUSH_EXEC.execute(() -> {
                        try {
                            synchronized (LOCK) { flushLocked(); }
                        } catch (Throwable ignored) {}
                    });
                } catch (Throwable ignored) {}
            }
        } catch (Throwable ignored) {
            // diagnostics must never crash the app
        }
    }

    /** v1.4.37-beta30 (P10) — the single background flush lane. */
    private static final java.util.concurrent.ExecutorService FLUSH_EXEC =
            java.util.concurrent.Executors.newSingleThreadExecutor(r -> {
                Thread t = new Thread(r, "bolt-diag-flush");
                t.setDaemon(true);
                return t;
            });

    /** v1.4.37-beta39 (P0) — THE FLUSH DOOR: synchronous flush for the
     *  lifecycle callers (BrowserActivity.onStop/onPause,
     *  BoltApp.onActivityStopped) so the buffer persists BEFORE the OS
     *  can kill the process at an app switch. Never throws. */
    public static void flush(Context c) {
        try {
            synchronized (LOCK) {
                ensureFlusherLocked(c);
                flushLocked();
            }
        } catch (Throwable ignored) {
        }
    }

    /** timestamped line written IMMEDIATELY (plus everything pending) — for
     *  evidence that must survive the process dying mid-write. */
    public static void logSync(Context c, String line) {
        try {
            synchronized (LOCK) {
                PENDING.add(stamp() + " " + line);
                ensureFlusherLocked(c);
                flushLocked();
            }
        } catch (Throwable ignored) {
        }
    }

    private static String stamp() {
        // v1.4.37-beta17 (P5) — THE STAMP DIET: this ran a fresh
        // SimpleDateFormat allocation + clone per line on the 284 call
        // sites' paths (several in gesture/scroll-adjacent code —
        // edgeNav, ptr, media events). SimpleDateFormat is NOT
        // thread-safe so a shared instance could corrupt; a ThreadLocal
        // formatter is both free after the first line per thread and
        // safe on every thread.
        try {
            java.text.SimpleDateFormat f = STAMP_FMT.get();
            if (f == null) {
                f = new java.text.SimpleDateFormat(
                        "MM-dd HH:mm:ss.SSS", java.util.Locale.US);
                STAMP_FMT.set(f);
            }
            return f.format(new java.util.Date());
        } catch (Throwable t) {
            return "-- --:--:--.---";
        }
    }

    private static final ThreadLocal<java.text.SimpleDateFormat> STAMP_FMT =
            new ThreadLocal<>();

    private static void ensureFlusherLocked(Context c) {
        try {
            if (APPCTX == null && c != null) {
                android.content.Context ac = c.getApplicationContext();
                APPCTX = ac != null ? ac : c;   // v1.4.37-beta103: null-safe
            }
        } catch (Throwable ignored) {}
        if (FLUSHER != null && FLUSHER.isAlive()) return;
        try {
            FLUSHER = new Thread(() -> {
                while (true) {
                    try { Thread.sleep(FLUSH_MS); } catch (InterruptedException e) { return; }
                    try {
                        synchronized (LOCK) { flushLocked(); }
                    } catch (Throwable ignored) {}
                }
            }, "bolt-diag");
            FLUSHER.setDaemon(true);
            FLUSHER.start();
        } catch (Throwable ignored) {}
    }

    /** LOCK must be held. Writes all pending lines in ONE file open/write/close.
     * v1.4.37-beta39 (P0) — ROTATE-KEEP-TAIL: a file over CAP rotates to
     * diag.log.1 (the old .1 dies) instead of being deleted wholesale —
     * the mid-test wipe ("logs refresh on reload") is dead; the kept
     * half stays readable through tail() reading BOTH files. */
    private static void flushLocked() {
        if (PENDING.isEmpty() && APPCTX == null) return;
        if (PENDING.isEmpty()) return;
        if (APPCTX == null) return;
        try {
            File dir = APPCTX.getFilesDir();
            if (dir == null) return;
            //noinspection ResultOfMethodCallIgnored
            dir.mkdirs();
            File f = new File(dir, NAME);
            long kept = 0;
            if (f.exists() && f.length() > CAP) {
                try {
                    kept = f.length();              // captured BEFORE the rename
                    File old1 = new File(dir, NAME1);
                    //noinspection ResultOfMethodCallIgnored
                    old1.delete();                    // the previous rotation dies
                    // v1.4.37-beta103 (P1): a refused rename must not leave
                    // a rotate marker claiming a .1 that does not exist
                    if (!f.renameTo(old1)) kept = 0;   // NEVER delete-all: the tail lives
                } catch (Throwable ignored) {
                    kept = 0;   // a failed rotate falls through to the append
                    // (the cap is soft — the never-throw law)
                }
            }
            StringBuilder sb = new StringBuilder(PENDING.size() * 96);
            while (!PENDING.isEmpty()) sb.append(PENDING.poll()).append('\n');
            if (kept > 0) {
                // the rotation's own marker rides at the head of the fresh
                // file: kept = the bytes that survived into .1, bytes = the
                // bytes this flush wrote into the fresh file
                sb.insert(0, stamp() + " diag rotate kept=" + kept
                        + " bytes=" + sb.length() + '\n');
            }
            try (FileOutputStream out = new FileOutputStream(f, true)) {
                out.write(sb.toString().getBytes(StandardCharsets.UTF_8));
            }
        } catch (Throwable ignored) {
            // diagnostics must never crash the app
        }
    }

    /** v1.4.37-beta103 (P1) — API-24-safe file read (java.nio.file.Files
     *  is API 26+; on Android 7.x tail() threw and the copied log came back
     *  empty). Never throws; null on any failure. */
    private static byte[] readFileBytes(File f) {
        java.io.FileInputStream in = null;
        try {
            in = new java.io.FileInputStream(f);
            java.io.ByteArrayOutputStream out = new java.io.ByteArrayOutputStream(
                    (int) Math.min(Math.max(0L, f.length()), 1024L * 1024L) + 64);
            byte[] buf = new byte[16384];
            int r;
            while ((r = in.read(buf)) > 0) out.write(buf, 0, r);
            return out.toByteArray();
        } catch (Throwable t) {
            return null;
        } finally {
            if (in != null) { try { in.close(); } catch (Throwable ignored) {} }
        }
    }

    /** last {@code maxChars} of the log ("" when empty).
     * v1.4.37-beta39 (P0) — reads .1 THEN the live file (the rotate's
     * kept half stays part of the exported evidence). */
    public static String tail(Context c, int maxChars) {
        try {
            synchronized (LOCK) {
                ensureFlusherLocked(c);
                flushLocked();
            }
            File dir = c.getFilesDir();
            StringBuilder sb = new StringBuilder();
            try {
                File f1 = new File(dir, NAME1);
                if (f1.exists() && f1.length() > 0) {
                    byte[] b = readFileBytes(f1);
                    if (b != null) sb.append(new String(b, StandardCharsets.UTF_8));
                    if (sb.length() > 0 && sb.charAt(sb.length() - 1) != '\n') {
                        sb.append('\n');
                    }
                }
            } catch (Throwable ignored) {}
            File f = new File(dir, NAME);
            if (f.exists()) {
                byte[] b = readFileBytes(f);
                if (b != null) sb.append(new String(b, StandardCharsets.UTF_8));
            }
            String s = sb.toString();
            return s.length() > maxChars ? s.substring(s.length() - maxChars) : s;
        } catch (Throwable t) {
            return "";
        }
    }

    /**
     * v1.3.21 — summary of the PREVIOUS session's trouble (the one that ended
     * before the current "app start" line was written). Returns null when the
     * previous session was clean, otherwise a short human-readable line the
     * startup stability dialog shows ("2 renderer restarts, 1 error, 1 repair").
     * This is the field-evidence channel: the user taps Copy and pastes the
     * report in chat — the diag log then carries the WebView version, renderer
     * didCrash/priority fingerprints and full exception stacks.
     */
    public static String lastSessionSummary(Context c) {
        try {
            synchronized (LOCK) {
                ensureFlusherLocked(c);
                flushLocked();
            }
            // v1.4.37-beta39 (P0): the rotation pair reads as ONE log —
            // a session that straddled a rotation keeps its markers
            File dir = c.getFilesDir();
            StringBuilder sb = new StringBuilder();
            try {
                File f1 = new File(dir, NAME1);
                if (f1.exists() && f1.length() > 0) {
                    byte[] b = readFileBytes(f1);
                    if (b != null) sb.append(new String(b, StandardCharsets.UTF_8));
                    if (sb.length() > 0 && sb.charAt(sb.length() - 1) != '\n') {
                        sb.append('\n');
                    }
                }
            } catch (Throwable ignored) {}
            File f = new File(dir, NAME);
            if (f.exists()) {
                byte[] b = readFileBytes(f);
                if (b != null) sb.append(new String(b, StandardCharsets.UTF_8));
            }
            String[] lines = sb.toString().split("\n");
            // lastStart = current session's "app start" (already written by
            // BoltApp before any activity runs); prevStart = the session before
            int lastStart = -1, prevStart = -1;
            for (int i = lines.length - 1; i >= 0; i--) {
                if (!lines[i].contains("app start ")) continue;
                if (lastStart == -1) { lastStart = i; continue; }
                prevStart = i;
                break;
            }
            if (lastStart == -1 || prevStart == -1) return null;
            if (lastStart - prevStart > 500)
                return "previous session ended abruptly (log rotated)";
            int rendererGone = 0, uncaught = 0, repairs = 0;
            for (int i = prevStart + 1; i < lastStart; i++) {
                if (lines[i].contains("rendererGone")) rendererGone++;
                else if (lines[i].contains("UNCAUGHT")) uncaught++;
                else if (lines[i].contains("REPAIR")) repairs++;
            }
            if (rendererGone == 0 && uncaught == 0) return null;
            StringBuilder out = new StringBuilder();
            if (rendererGone > 0) out.append(rendererGone).append(rendererGone == 1
                    ? " renderer restart" : " renderer restarts");
            if (uncaught > 0) {
                if (out.length() > 0) out.append(", ");
                out.append(uncaught).append(uncaught == 1 ? " error" : " errors");
            }
            if (repairs > 0) {
                if (out.length() > 0) out.append(", ");
                out.append(repairs).append(repairs == 1 ? " repair" : " repairs");
            }
            return out.toString();
        } catch (Throwable t) {
            return null;
        }
    }
}
