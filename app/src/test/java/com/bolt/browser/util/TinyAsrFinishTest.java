package com.bolt.browser.util;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.annotation.Config;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

/**
 * v1.4.37-beta110 (P3) — THE TINYASR FINISH CONTRACT + DEDUPE BELT:
 * session_finish re-decodes the WHOLE utterance; its output REPLACES the
 * streaming preview (never appends), and a near-duplicate pair is collapsed.
 */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 34)
public class TinyAsrFinishTest {

    @Test
    public void dedupeCollapsesDuplicateHalves() {
        String t = "what is the fastest way to solve a rubik's cube "
                + "what is the fastest way to solve a rubiks cube";
        String out = TinyAsr.dedupeHalves(t);
        assertNotNull("the duplicated pair is collapsed", out);
        int w = TinyAsr.wordCount(out);
        assertTrue("kept one half (got " + w + " words: " + out + ")",
                w >= 8 && w <= 10);
    }

    @Test
    public void dedupeLeavesDistinctSentencesAlone() {
        String t = "open the settings app today and check the storage page for the cache";
        assertNull("two different halves are never collapsed", TinyAsr.dedupeHalves(t));
    }

    @Test
    public void finishReplaceResetsStreamingCommits() {
        // the streaming preview committed the live words...
        TinyAsr.ParsedEvents p1 = TinyAsr.parseEvents(
                "[{\"type\":\"commit\",\"words\":[{\"text\":\"What\"},{\"text\":\"is\"},"
                        + "{\"text\":\"the\"},{\"text\":\"fastest\"},{\"text\":\"way\"}]}]");
        assertEquals(5, TinyAsr.wordCount(p1.getCommit()));
        // ...then finish re-decodes the whole utterance with a replace event
        TinyAsr.ParsedEvents p2 = TinyAsr.parseEvents(
                "[{\"type\":\"replace\",\"words\":[{\"text\":\"What\"},{\"text\":\"is\"},"
                        + "{\"text\":\"the\"},{\"text\":\"fastest\"},{\"text\":\"way\"},"
                        + "{\"text\":\"to\"},{\"text\":\"solve\"},{\"text\":\"a\"},"
                        + "{\"text\":\"Rubik's\"},{\"text\":\"cube\"}]}]");
        // THE FINISH CONTRACT: reset before applying; replace wins
        StringBuilder committed = new StringBuilder(p1.getCommit());
        committed.setLength(0);
        if (p2.getReplace() != null) committed.append(p2.getReplace());
        assertEquals(10, TinyAsr.wordCount(committed.toString()));
        assertNull("a clean finish is not a duplicate", TinyAsr.dedupeHalves(committed.toString()));
    }

    @Test
    public void twoSentenceFinishKeepsBothOnce() {
        TinyAsr.ParsedEvents p = TinyAsr.parseEvents(
                "[{\"type\":\"commit\",\"words\":[{\"text\":\"Hello\"},{\"text\":\"world\"}]},"
                        + "{\"type\":\"commit\",\"words\":[{\"text\":\"Goodbye\"},{\"text\":\"moon\"}]}]");
        assertEquals(4, TinyAsr.wordCount(p.getCommit()));
        assertNull(TinyAsr.dedupeHalves(p.getCommit()));
    }
}
