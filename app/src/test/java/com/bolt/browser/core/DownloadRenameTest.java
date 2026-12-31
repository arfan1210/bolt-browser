package com.bolt.browser.core;

import android.content.Context;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.annotation.Config;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.lang.reflect.Field;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta113 (P6) — THE TRUE RENAME. The owner: "I should be able to
 * rename files and it should change the name of the file TRULY, not just in
 * the download records." DownloadEngine.rename mirrors deleteWithFile: the
 * DISK file is renamed (File.renameTo for paths,
 * DocumentsContract.renameDocument for content:// Uris) and the record
 * (name + finalUri) follows in the same persist() pass. These probes drive
 * a real file in the app's private dir through every honest-answer path.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class DownloadRenameTest {

    private static long seq = 900_000L;

    @SuppressWarnings("unchecked")
    private static DownloadEngine.Item inject(Context c, File f, String name)
            throws Exception {
        DownloadEngine eng = DownloadEngine.get(c);
        Field fl = DownloadEngine.class.getDeclaredField("items");
        fl.setAccessible(true);
        List<Object> items = (List<Object>) fl.get(eng);
        DownloadEngine.Item it = new DownloadEngine.Item();
        it.id = ++seq;
        it.status = DownloadEngine.ST_DONE;
        it.name = name;
        it.finalUri = "file://" + f.getAbsolutePath();
        items.add(it);
        return it;
    }

    private static File file(Context c, String leaf, String content) throws Exception {
        File dir = new File(c.getFilesDir(), "dlren");
        dir.mkdirs();
        File f = new File(dir, leaf);
        try (FileOutputStream o = new FileOutputStream(f)) {
            o.write(content.getBytes(StandardCharsets.UTF_8));
        }
        return f;
    }

    private static String read(File f) throws Exception {
        try (FileInputStream in = new FileInputStream(f)) {
            byte[] b = new byte[(int) f.length()];
            int off = 0;
            while (off < b.length) off += in.read(b, off, b.length - off);
            return new String(b, StandardCharsets.UTF_8);
        }
    }

    /** THE HEADLINE: the on-disk name TRULY changes — old gone, new present
     *  with the SAME bytes; the record follows; downloads.json carries it. */
    @Test
    public void rename_filePath_movesTheRealFile_andTheRecordFollows() throws Exception {
        Context c = RuntimeEnvironment.getApplication();
        String body = "PHOTO-BYTES-" + System.nanoTime();
        File f = file(c, "photo.jpg", body);
        DownloadEngine eng = DownloadEngine.get(c);
        DownloadEngine.Item it = inject(c, f, "photo.jpg");

        assertEquals(DownloadEngine.REN_OK, eng.rename(it.id, "holiday"));
        File renamed = new File(f.getParentFile(), "holiday.jpg");
        assertFalse("the old name is GONE from disk", f.exists());
        assertTrue("the new name exists on disk", renamed.isFile());
        assertEquals("the same bytes, the new name", body, read(renamed));
        assertEquals("the record follows: name", "holiday.jpg", it.name);
        assertEquals("the record follows: finalUri",
                "file://" + renamed.getAbsolutePath(), it.finalUri);
        // the engine is a singleton created with the FIRST test method's
        // context (Robolectric gives each method its own data dir) — ask IT
        // where downloads.json lives
        Field ctxf = DownloadEngine.class.getDeclaredField("ctx");
        ctxf.setAccessible(true);
        Context engCtx = (Context) ctxf.get(eng);
        String json = read(new File(engCtx.getFilesDir(), "downloads.json"));
        assertTrue("downloads.json carries the new name",
                json.contains("holiday.jpg"));
        assertFalse("downloads.json dropped the old name",
                json.contains("\"photo.jpg\""));
    }

    /** the owner did not retype the extension -> it is kept so the file
     *  stays typed; a retyped extension is respected. */
    @Test
    public void rename_keepsTheExtension_onlyWhenDropped() throws Exception {
        Context c = RuntimeEnvironment.getApplication();
        File f = file(c, "song.mp3", "AUDIO");
        DownloadEngine eng = DownloadEngine.get(c);
        DownloadEngine.Item it = inject(c, f, "song.mp3");
        assertEquals(DownloadEngine.REN_OK, eng.rename(it.id, "tune"));
        assertEquals("the extension is kept when dropped", "tune.mp3", it.name);

        File f2 = file(c, "note.txt", "TEXT");
        DownloadEngine.Item it2 = inject(c, f2, "note.txt");
        assertEquals(DownloadEngine.REN_OK, eng.rename(it2.id, "readme.md"));
        assertEquals("a retyped extension is respected", "readme.md", it2.name);
        assertTrue(new File(f2.getParentFile(), "readme.md").isFile());
    }

    /** File.renameTo on Linux REPLACES an existing target — the collision
     *  is checked FIRST and answered honestly, nothing clobbered. */
    @Test
    public void rename_collision_refusesAndClobbersNothing() throws Exception {
        Context c = RuntimeEnvironment.getApplication();
        File a = file(c, "a.pdf", "AAA");
        File b = file(c, "b.pdf", "BBB");
        DownloadEngine eng = DownloadEngine.get(c);
        DownloadEngine.Item it = inject(c, a, "a.pdf");

        assertEquals(DownloadEngine.REN_COLLISION, eng.rename(it.id, "b"));
        assertTrue("the original is untouched", a.isFile());
        assertEquals("the target was NOT clobbered", "BBB", read(b));
        assertEquals("the record is unchanged on refusal", "a.pdf", it.name);
    }

    /** honest answers for the degenerate cases. */
    @Test
    public void rename_honestFailures() throws Exception {
        Context c = RuntimeEnvironment.getApplication();
        DownloadEngine eng = DownloadEngine.get(c);
        File f = file(c, "gone.bin", "X");
        DownloadEngine.Item missing = inject(c, new File(f.getParentFile(), "nope.bin"), "gone.bin");
        f.delete();
        assertEquals(DownloadEngine.REN_MISSING, eng.rename(missing.id, "renamed"));

        File f2 = file(c, "bad.bin", "X");
        DownloadEngine.Item bad = inject(c, f2, "bad.bin");
        assertEquals(DownloadEngine.REN_BAD_NAME, eng.rename(bad.id, "  "));
        assertEquals(DownloadEngine.REN_BAD_NAME, eng.rename(bad.id, "a/b"));
        assertEquals(DownloadEngine.REN_BAD_NAME, eng.rename(bad.id, "a\\b"));

        // a content:// Uri with no provider behind it refuses honestly and
        // leaves the record alone (the SAF path's honest-fail half)
        DownloadEngine.Item saf = new DownloadEngine.Item();
        saf.id = ++seq;
        saf.status = DownloadEngine.ST_DONE;
        saf.name = "saf.bin";
        saf.finalUri = "content://com.bolt.no.such.provider/root/saf.bin";
        Field fl = DownloadEngine.class.getDeclaredField("items");
        fl.setAccessible(true);
        List<Object> items = (List<Object>) fl.get(eng);
        items.add(saf);
        assertEquals(DownloadEngine.REN_FAILED, eng.rename(saf.id, "renamed"));
        assertEquals("the record is unchanged on failure", "saf.bin", saf.name);

        // only COMPLETED downloads rename
        DownloadEngine.Item running = new DownloadEngine.Item();
        running.id = ++seq;
        running.status = DownloadEngine.ST_RUNNING;
        running.name = "inflight.bin";
        items.add(running);
        assertEquals(DownloadEngine.REN_NOT_DONE, eng.rename(running.id, "renamed"));
    }
}
