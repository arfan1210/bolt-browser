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

    // ---- v1.4.37-beta112 (P1, qwen) — the corrected v10 contract --------
    // Mirror of VoiceSearch's TinyASR live state (applyTinyEvents +
    // buildTinyLive + the additive stopAndDecodeTiny). Kept in lockstep with
    // the Kotlin; the beta112 instant probe mirrors the same logic against
    // the live source. Upstream truth (pinned c2e03f26, tinyasr.h v10 +
    // session.rs finish_here): commit APPENDS; replace fires ONLY with
    // tinypar (Bolt never loads it); display() emits an EMPTY partial after
    // a sentence freezes.

    private static final class LiveMirror {
        final StringBuilder committed = new StringBuilder();
        String partial = "";

        void apply(TinyAsr.ParsedEvents ev) {
            if (!ev.getCommit().trim().isEmpty()) {
                if (committed.length() > 0) committed.append(' ');
                committed.append(ev.getCommit());
            }
            if (ev.getReplace() != null) {
                committed.setLength(0);
                committed.append(ev.getReplace());
            }
            if (ev.getPartialEvents() > 0) {
                partial = ev.getPartial();
            } else if (!ev.getCommit().trim().isEmpty() || ev.getReplace() != null) {
                partial = "";
            }
        }

        String live() {
            String c = committed.toString().trim();
            String p = partial.trim();
            if (c.isEmpty()) return p;
            if (p.isEmpty()) return c;
            return c + " " + p;
        }
    }

    private static TinyAsr.ParsedEvents ev(String json) {
        return TinyAsr.parseEvents(json);
    }

    private static String commitJson(String words) {
        StringBuilder sb = new StringBuilder("[{\"type\":\"commit\",\"words\":[");
        String[] ws = words.split(" ");
        for (int i = 0; i < ws.length; i++) {
            if (i > 0) sb.append(',');
            sb.append("{\"text\":\"").append(ws[i]).append("\"}");
        }
        return sb.append("]}]").toString();
    }

    @Test
    public void stalePartialClearedOnEmptyPartial() {
        // The owner's doubling root: the sentence commits, upstream sends an
        // EMPTY partial (open drained), the stale full-sentence partial must
        // die — else live() = committed + stale partial = doubled.
        LiveMirror m = new LiveMirror();
        m.apply(ev("[{\"type\":\"partial\",\"open\":[{\"text\":\"What\"},{\"text\":\"is\"}],"
                + "\"tail\":[{\"text\":\"the\"},{\"text\":\"fastest\"},{\"text\":\"way\"}]}]"));
        m.apply(ev(commitJson("What is the fastest way")));
        m.apply(ev("[{\"type\":\"partial\",\"open\":[],\"tail\":[]}]"));
        assertEquals("the empty partial clears the stale one",
                "What is the fastest way", m.live());
        assertEquals(5, TinyAsr.wordCount(m.live()));
    }

    @Test
    public void additiveFinishKeepsStreamedSentenceWhenFinishEmpty() {
        // The owner's commits=43 words=0: the sentence already froze during
        // streaming; finish emits nothing. The additive contract keeps the
        // streamed sentence ONCE (the beta110 reset discarded it).
        LiveMirror m = new LiveMirror();
        m.apply(ev(commitJson("What is the fastest way to solve a Rubik's cube")));
        m.apply(ev("[{\"type\":\"partial\",\"open\":[],\"tail\":[]}]"));
        String streamed = m.live();
        // finish = [] (no open words left) -> apply nothing, keep commits
        m.apply(ev("[]"));
        String fin = m.live().trim();
        assertEquals("finish-empty keeps the streamed sentence", streamed, fin);
        assertEquals(10, TinyAsr.wordCount(fin));
        assertNull("a single utterance is not a duplicate", TinyAsr.dedupeHalves(fin));
    }

    @Test
    public void livePreviewNeverDoubledAcrossCommit() {
        // Full streaming shape: partials build the sentence, it commits, the
        // empty partial clears — the live preview is ONE sentence throughout.
        LiveMirror m = new LiveMirror();
        m.apply(ev("[{\"type\":\"partial\",\"open\":[{\"text\":\"What\"}],\"tail\":[{\"text\":\"is\"}]}]"));
        m.apply(ev("[{\"type\":\"partial\",\"open\":[{\"text\":\"What\"},{\"text\":\"is\"}],"
                + "\"tail\":[{\"text\":\"the\"},{\"text\":\"fastest\"},{\"text\":\"way\"}]}]"));
        m.apply(ev(commitJson("What is the fastest way")));
        m.apply(ev("[{\"type\":\"partial\",\"open\":[{\"text\":\"to\"}],\"tail\":[{\"text\":\"solve\"}]}]"));
        assertEquals("What is the fastest way to solve", m.live());
        m.apply(ev(commitJson("to solve a Rubik's cube")));
        m.apply(ev("[{\"type\":\"partial\",\"open\":[],\"tail\":[]}]"));
        assertEquals("What is the fastest way to solve a Rubik's cube", m.live());
        assertEquals(10, TinyAsr.wordCount(m.live()));
    }

    @Test
    public void ownerNearDuplicateCollapses() {
        // The owner's EXACT delivered string (89 chars): two near-duplicate
        // halves (the second an ASR mis-hear). ED=3/9=33% — over the 30%
        // belt, caught by the prefix-anchored rule (first 4 tokens shared).
        String t = "What is the fastestry to solve Ruby's cube? "
                + "What is the fastestry to solve a rubbery ski?";
        String out = TinyAsr.dedupeHalves(t);
        assertNotNull("the owner's doubled near-duplicate collapses", out);
        int w = TinyAsr.wordCount(out);
        assertTrue("kept one half (got " + w + " words: " + out + ")",
                w >= 7 && w <= 9);
    }

    @Test
    public void sharedPrefixDistinctSentencesNotCollapsed() {
        // Guard: two sentences that SHARE the first 4 tokens but say very
        // different things must NOT collapse (the prefix rule also requires
        // <=40% token-ED).
        String t = "what is the fastest way to solve a rubik's cube "
                + "what is the fastest way to cook dinner for my family tonight";
        assertNull("shared-prefix but distinct sentences are never collapsed",
                TinyAsr.dedupeHalves(t));
    }
}
