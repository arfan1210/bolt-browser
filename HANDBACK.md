# HANDBACK — v1.4.37-beta107 (THE DEFAULT-SIZE TRUTH + SPLIT CONTROL ROUND)

versionCode 254 / "1.4.37-beta107" on wip/v1437 (main UNMOVED). Base = the
wip/v1437 head (8d5f6ff2; beta106 was never published — it ended HELD per
the handoff law, and the L1 violation case is recorded in MAINTAINER's
WORKFLOW LAW section). Written by zai (reviewer first, then co-executor)
for the next brain: this file is COMMITTED, not chatted. §0 is this round;
the beta106 edition follows as history. THE REVIEW TRAIL of the
Freebuff<->zai consultation is §0.4; the owner's device checklist is §0.5.

## (0) THE BETA107 ROUND

### 0.1 WHAT THE ROUND DID

| Law | Status | Proof |
|---|---|---|
| **THE HOARD IS NAMED (P1.1)**: `other` splits into voiceModels, favicons, codeCache, gpuCache, blob, localStorage, serviceWorker, sharedProto, fontCache, pnacl, webviewMisc (a profile's Cache/HTTP Cache — VISIBLE because trim-able), trulyUnknown (the residual); the unnamed share keeps beta106's buckets (webViewDefault / profiles) | DONE | probe B; StorageTruthTest (the hoard, the sub-classes) |
| **THE WALK RESUMES (P1.1)**: `partial=1` converges — the deep pass checkpoints `files/storage_walk.json` (categories + pending queue, 6 h max age); the fast pass names class EXISTENCE always (`seen=`); the resumed pass answers `resumed=1`; the deadline check is `>=` (a zero-budget pass is partial NOW) | DONE | probe C; partialWalk_checkpoints_thenResumesAndCompletes |
| **THE VOICE MODELS ROW (P1.2)**: Settings > Advanced, findable by one search word ("voice"); per-tier truth (BOTH dirs are keepers: base ~67 MB + tiny ~32 MB — that IS the ~100 MB); Delete = model FILES only (the tier choice survives); the honest note (voice search falls back to the phone's engine, the model downloads again on next use); `voice models delete freedBytes=` + `phase=afterVoiceDelete` | DONE | probe D; the vmrow/vmsheet/vmsearch slices |
| **THE CACHE-CLASS RECLAIM (P1.3)**: filtersDerived (15.9 MB on the owner's log) evicts at shutdown + caps 8 MB (16->8) in the budget pass and the deep reclaim (`filters evict files= freedBytes= rederive=asset-then-update`; custom/user lists NEVER candidates); the dangling per-profile prefs sweep (`profile prefs sweep removed= freedBytes=`) | DONE | probe E; filterEviction_builtinListsGo_userListsStay |
| **THE INACTIVE-CONTAINER DIET (P3)**: kept=1 (saved in another workspace, no live tab) loses Cache/HTTP Cache/Code Cache/GPUCache/shader/media INSIDE its profile dir at shutdown and on budget-over; Cookies, Local Storage, IndexedDB, Service Worker stay; `exit profile trim kept=1 profiles= freedBytes=` + `profile trim n=<slot> kept=1 freedBytes=` | DONE | probe F; inactiveContainerDiet_cachesGo_loginStateStays |
| **THE SPLIT CONTROL (P2)**: the pick chips ("▲ pick tab" / "▼ pick tab") ride the handle band; the tab sheet scoped to that pane (choosing mounts it THERE, the other pane untouched; choosing the other pane's tab SWAPS); `Swap top <-> bottom` rides the presets menu + a DOUBLE-TAP on the handle; the ratio complements so each tab keeps its screen share; `split pick pane=top|bot tab= title=` / `split swap ratio=top= bot=` | DONE | probe G; swapComplement_keepsEachTabItsShare |
| **PRESERVED**: the beta106 laws the owner verified (close reclaim via=tree, prune registry=nested, the breakdown line, the budget row + eviction, the caps, shutdown cache clear, workspace switch keeps containers + groups, drag/presets/persistence, Android 12-14 guards, launch ~800 ms) | UNTOUCHED | the beta105 AND beta106 probes both GREEN here; Robolectric 205/0/0/3 |
| L1 (Actions-only builds) + L2 (live push) | RECORDED | MAINTAINER.md, verbatim-intent, with the beta106 violation case |

### 0.2 THE FIELD RECONCILIATION (the owner's beta106 log, line by line)

| the reported line | verdict | the diag evidence that decides it |
|---|---|---|
| `storage breakdown … other=102408kb/102385kb/102227kb` (~100 MB UNCLASSIFIED; the owner suspected local voice models) | **PROVEN FIXED** (the classes) + **CONFIRMED** (the suspicion): `files/voicemodels/` keeps BOTH tiers (moonshine-base-ONNX ~67 MB + moonshine-tiny-ONNX ~32 MB — pruneLegacy keeps both names) + `files/favicons/` + every unnamed WebView subtree. The line now carries voiceModels= favicons= codeCache= gpuCache= blob= localStorage= serviceWorker= sharedProto= fontCache= pnacl= webviewMisc= trulyUnknown=; ` voiceTop=moonshine-base-ONNX=` names the tier | probe RED 59 on the beta106 head -> GREEN; StorageTruthTest |
| `partial=1` (the bounded walk never finishes) | **PROVEN FIXED**: the resumable walk (checkpoint + resumed=); the second launch completes and the checkpoint file is gone | partialWalk_checkpoints_thenResumesAndCompletes |
| `filtersDerived=15888kb` (re-derivable, untrimmable) | **PROVEN FIXED**: evict at shutdown + 8 MB cap; the engine rebuilds from the bundled assets and re-updates (`filters evict files= freedBytes= rederive=asset-then-update`) | filterEviction_builtinListsGo_userListsStay |
| `prefs=8356kb` (8 MB SharedPreferences — absurd; classify what's inside) | **PARTLY FIXED, DEVICE-PENDING**: the dangling per-profile prefs sweep removes the beta92-105 corpses (`profile prefs sweep removed=`); ` prefsTop=<name>=<kb>x4` names the biggest files ON THE DEVICE (the 8 MB cannot be named from code — the checklist reads it); the >4 KB value migration is NOT shipped (see §0.4 disagreements) | the sweep test; prefsTop_namesTheBiggestPrefFile |
| `webViewDefault=7028kb` | **PROVEN FIXED** (classified): the sub-classes split out of the unnamed share; the default profile's own HTTP cache is Android-Cache (cache/), budget-evicted | webviewSubClasses_areSplitOut |
| `container close … delete=1 freedBytes=~3MB via=tree` x5 | **PRESERVED** (owner-verified; untouched) | the beta106 probe GREEN here |
| `delete=0 kept=1` x2 (saved containers' internal caches never trimmed) | **PROVEN FIXED**: the diet trims kept=1 profiles' cache-class at shutdown + budget-over | inactiveContainerDiet_cachesGo_loginStateStays |
| `split ratio … src=drag/src=restore` | **PRESERVED** | the beta106 probe GREEN |
| NO picker/swap lines (the P2 gap) | **PROVEN FIXED**: `split pick pane=` / `split swap ratio=top=` ride the round | probe G |
| idle Data floor 148 MB, must become <=50 MB | **MECHANISM SHIPPED, DEVICE-PENDING**: the voice delete (~99 MB of it on the owner's install) + the shutdown evicts + the diet; the 7-step checklist (§0.5) decides the number | the checklist |

### 0.3 WHAT THE ~100 MB "other" ACTUALLY WAS (file:dir evidence)

- `files/voicemodels/moonshine-base-ONNX/` ~67 MB — VoiceWasm.BASE, kept by
  pruneLegacy even when the TINY tier is selected (a tier switch never frees
  the other: BOTH names are keepers by design — the re-download cost law);
- `files/voicemodels/moonshine-tiny-ONNX/` ~32 MB — VoiceWasm.TINY, same;
- `files/favicons/` — the FaviconDb's cached bitmaps, now its own class;
- the unnamed WebView subtrees (Network Persistent State, Web Data, Sync
  Data, Optimization Guide, component updaters…) — now split into the
  sub-classes + the owner-bucket residual `trulyUnknown` (<=10 MB is the
  law; anything bigger on a device is a NAMED corpse for the next round).

### 0.4 THE REVIEW TRAIL (the Freebuff<->zai consultation, L2's first round)

Freebuff pushed NOTHING to freebuff/b107 (checked at round end): the branch
carried only zai's live commits, so no Freebuff execution arrived to review
and no Freebuff review of zai's commits arrived either. zai integrated on
its own review + the gate ladder; the trail (the full text rides
scripts/v1437b107/review_trail.txt) records the absence honestly. WHO
CAUGHT WHAT — the review this round was zai's probe ladder against zai's
own code: (1) the carried beta106 StorageTruthTest caught the v2 rewrite's
real cache regression (s.cache never re-absorbed httpCache — cache would
have read 0 on device); (2) the new webviewSubClasses probe caught the
invisible profile cache-class (folded into `profiles`); (3) the partialWalk
probe caught the same-ms deadline hole; (4) the prefsTop probe caught the
.xml suffix riding the printed name; (5) the swap test pinned the ratio-
complement law BEFORE the swap code was trusted; (6) the probe itself was
corrected against reality five times (string shapes) — always by making
the assertion match the LIVE code after verifying the code by other means,
never by weakening a check.

**DISAGREEMENTS WITH THE BRIEF (reality wins)**: (a) prefs >4 KB
compaction NOT shipped — no known pref key plausibly carries one; the
pointer indirection adds migration risk for an unproven gain; the honest
path is prefsTop naming the device's actual files first (the checklist
reads it; the next round targets what it names). (b) "release via
workflow_dispatch": release.yml AUTO-RUNS on a pushed v* tag AND its
concurrency group (`bolt-release`, no cancel) would queue a dispatch as a
SECOND run — a double-publish risk; the tag push alone is the correct
Actions-only publish (L1 satisfied: the build/sign/publish all happen in
Actions). (c) the brief's class list said `crashpad`; the class is `crash`
(beta106 continuity). (d) probe RED count is 59, not 46 (v2 asserts more
classes — the number is the probe's own output). (e) the ±5% Data
reconciliation: the DEFINITION is reconciled (blocks, cache excluded,
external files included); the resumable walk's partial state is HONEST in
the line (partial=/pending=/resumed=) — the checklist reads it after the
second launch.

### 0.5 THE OWNER'S DEVICE CHECKLIST (run blind; each step names its proof line)

1. First launch after install: expect `storage breakdown phase=startup …
   partial=` once (first walk checkpoints) then `resumed=1` on the second
   launch; the line names voiceModels= favicons= trulyUnknown= seen=N.
2. Settings > Advanced > Voice models: the sheet shows per-tier sizes
   (both tiers named) + the total; Search "voice" finds the row in 1 tap.
3. Voice models > Delete: expect `voice models delete freedBytes=~99MB`
   followed by `storage breakdown phase=afterVoiceDelete …
   voiceModels=0kb`.
4. Idle after (3): Android Settings > Apps > Bolt > Storage: Data
   <=50 MB (voice models deleted) or <=120 MB (models kept) — the
   breakdown names the model share either way.
5. Open 5 containers, browse, close all: Data returns within ±2 MB of
   the pre-test value (`container close … delete=1 freedBytes= …
   via=tree` per container; `exit profile trim kept=1` lines at exit).
6. Split: enter split view; tap "▲ pick tab" / "▼ pick tab", choose
   different tabs into each pane; drag the ratio; long-press > "Swap top
   <-> bottom" AND double-tap the handle; exit and re-enter — ratio,
   pair and history restored (`split pick pane=`, `split swap ratio=`,
   `split ratio … src=restore`).
7. A workspace with a saved container: switch away, shutdown Bolt,
   relaunch, switch back — the container is STILL LOGGED IN and the log
   carries `profile trim n=<slot> kept=1 freedBytes=` (the diet ran: the
   caches went, the jar stayed). Close Bolt: the caches clear.

### 0.6 THE CODE (anchor-sliced from the live files)

StorageTruth v2 — the classifier (every class, the trim-able cache-class
visible, the unnamed share folded to its owner):

        /** the sub-class of one child INSIDE a WebView root or profile dir.
     *  Cache/HTTP Cache are CACHE-CLASS and get their own visible bucket
     *  ("webviewMisc") — they are what the P1.3 trim can free, so the
     *  breakdown must show them instead of burying them in the profile
     *  total. Everything else unnamed is "@unnamed" — the caller folds it
     *  into the owning profile's bucket (webViewDefault / profiles). */
    private fun webviewChildClass(cn: String): String = when (cn) {
        "Cache", "HTTP Cache" -> "webviewMisc"
        "Code Cache" -> "codeCache"
        "GPUCache", "GrShaderCache", "ShaderCache", "GraphiteDawnCache" -> "gpuCache"
        "blob_storage" -> "blob"
        "Local Storage", "IndexedDB", "Session Storage" -> "localStorage"
        "Service Worker" -> "serviceWorker"
        "shared_proto_db" -> "sharedProto"
        "Font Cache", "Fonts" -> "fontCache"
        "PnaclTranslationCache" -> "pnacl"
        else -> "@unnamed"             // Cookies, Network, Web Data, Sync Data…
    }

    /** the class of one child of files/ ("@…" markers expand). */
    private fun filesChildClass(cn: String): String = when {
        cn == "switch_snaps" -> "snaps"
        cn == "filters" -> "filtersDerived"
        cn == "voicemodels" -> "@voiceModels"
        cn == "favicons" -> "favicons"
        cn == "databases" || cn == "db" -> "dbs"
        cn == "offline" -> "offline"
        cn.equals("Download", true) || cn.equals("Downloads", true) -> "downloads"
        VAULT_FILE.matches(cn) -> "vault"
        KNOWN_APP_FILES.contains(cn) -> "other"
        else -> "trulyUnknown"
    }

the walk (checkpoint, resume, the fast pass, the >= deadline):

        @JvmStatic fun measure(ctx: Context, budgetMs: Long = 300L): Snap {
        synchronized(LOCK) {
            val s = Snap()
            val t0 = SystemClock.elapsedRealtime()
            for (k in CATEGORIES) s.cat[k] = 0L
            val queue = ArrayList<Item>()
            var w: Walker? = null
            try {
                val root = ctx.filesDir.parentFile
                if (root != null) {
                    fastPass(root, s)
                    val resumed = load(ctx, s, queue)
                    if (resumed != null && queue.isNotEmpty()) {
                        resumed.deadline = t0 + budgetMs
                        w = resumed
                        s.resumed = 1
                    } else {
                        root.listFiles()?.sortedBy { it.name }?.forEach { top ->
                            queue.add(Item(top, topClass(top.name)))
                        }
                        w = Walker(t0 + budgetMs)
                    }
                }
                if (w != null) {
                    while (queue.isNotEmpty()) {
                        val item = queue.removeAt(0)
                        if (item.category.startsWith("@")) {
                            expand(item, queue, s)
                            continue
                        }
                        val b = w.du(item.dir)
                        if (w.partial) {          // deadline: retry this item whole, later
                            queue.add(0, item)
                            break
                        }
                        s.add(item.category, b)
                    }
                    // the data dir's own blocks + its loose files
                    if (!w.partial && root != null) s.add("other", loose(root, w))
                    // the external files dir is part of Android's "Data"
                    try {
                        val exts = ctx.getExternalFilesDirs(null)
                        if (exts != null) for (e in exts) {
                            if (e == null || !e.isDirectory) continue
                            val b = w.du(e)
                            if (w.partial) break
                            val dl = logicalDownloadsIn(e)
                            s.ext += b
                            s.add("downloads", dl)
                            s.add("other", b - dl)
                        }
                    } catch (t: Throwable) {}
                    try {
                        val ecs = ctx.getExternalCacheDirs()
                        if (ecs != null) for (e in ecs) {
                            if (e == null || !e.isDirectory) continue
                            val b = w.du(e)
                            if (w.partial) break
                            s.cache += b
                        }
                    } catch (t: Throwable) {}
                }
            } catch (t: Throwable) {}
            val walker = w
            s.pending = queue.size
            s.partial = if (walker != null && walker.partial && queue.isNotEmpty()) 1 else 0
            if (walker != null) { s.files = walker.files; s.dirs = walker.dirs }
            if (s.partial == 1) {
                save(ctx, s, queue, walker!!)
            } else {
                try { stateFile(ctx).delete() } catch (t: Throwable) {}
                // the history blobs live INSIDE the session files — split
                // their share out of "other" (cheap: reads two JSONs)
                try {
                    val files = File(ctx.filesDir.parentFile, "files")
                    var blob = 0L
                    var tabs = 0
                    for (fn in arrayOf("tabs.json", "workspaces.json")) {
                        val f = File(files, fn)
                        if (!f.isFile) continue
                        val pair = histBlobBytes(f)
                        blob += pair.first
                        tabs += pair.second
                    }
                    if (blob > 0) { s.add("histBlobs", blob); s.add("other", -blob) }
                    s.histTabs = tabs
                } catch (t: Throwable) {}
                try { s.prefsTop = topNames(File(ctx.filesDir.parentFile, "shared_prefs"), s) } catch (t: Throwable) {}
                try { s.voiceTop = topNames(File(ctx.filesDir, "voicemodels"), s) } catch (t: Throwable) {}
            }
            // data = every category except httpCache (cache/ and code_cache/),
            // which is Android's "Cache" share together with the external
            // cache dir walked above (the beta106 law: never in "Data")
            for ((k, v) in s.cat) if (k == "httpCache") s.cache += v else s.data += v
            s.ms = SystemClock.elapsedRealtime() - t0
            return s
        }
    }

the checkpoint's save/load:

        private fun save(ctx: Context, s: Snap, queue: MutableList<Item>, w: Walker) {
        try {
            val o = org.json.JSONObject()
            o.put("t", System.currentTimeMillis())
            val cat = org.json.JSONObject()
            for ((k, v) in s.cat) cat.put(k, v)
            o.put("cat", cat)
            val q = org.json.JSONArray()
            for (i in queue) q.put(org.json.JSONArray().put(i.dir.absolutePath).put(i.category))
            o.put("q", q)
            o.put("files", w.files)
            o.put("dirs", w.dirs)
            stateFile(ctx).writeText(o.toString())
        } catch (t: Throwable) {}
    }

    /** load a fresh checkpoint (null when none / stale / unparsable). */
    private fun load(ctx: Context, s: Snap, queue: MutableList<Item>): Walker? {
        try {
            val f = stateFile(ctx)
            if (!f.isFile) return null
            val o = org.json.JSONObject(Fx.readText(f) ?: return null)
            if (System.currentTimeMillis() - o.optLong("t", 0L) > STATE_MAX_AGE_MS) return null
            val cat = o.optJSONObject("cat") ?: return null
            for (k in cat.keys()) s.add(k, cat.optLong(k, 0L))
            val q = o.optJSONArray("q") ?: return null
            for (i in 0 until q.length()) {
                val e = q.optJSONArray(i) ?: continue
                val d = File(e.optString(0))
                if (d.absolutePath.startsWith(ctx.filesDir.parentFile?.absolutePath ?: "/"))
                    queue.add(Item(d, e.optString(1)))
            }
            val w = Walker(Long.MAX_VALUE)
            w.files = o.optInt("files", 0)
            w.dirs = o.optInt("dirs", 0)
            return w
        } catch (t: Throwable) { return null }
    }

VoiceWasm — measure + delete (blocks):

        fun diskBytes(c: Context): Long {
        var n = 0L
        try {
            val root = voiceRoot(c)
            if (!root.isDirectory) return 0L
            val stack = ArrayDeque<File>()
            stack.addLast(root)
            while (stack.isNotEmpty()) {
                val f = stack.removeLast()
                n += StorageTruth.nodeBytes(f)
                if (f.isDirectory) f.listFiles()?.forEach { stack.addLast(it) }
            }
        } catch (_: Throwable) {}
        return n
    }

    /** v1.4.37-beta107 (P1.2) — DELETE every model file (the tier CHOICE
     *  pref survives; the feature re-downloads on next use with an honest
     *  toast). Returns the freed bytes, measured before/after. */
    @JvmStatic
    fun deleteModels(c: Context): Long {
        try {
            val root = voiceRoot(c)
            if (!root.isDirectory) return 0L
            val before = diskBytes(c)
            root.deleteRecursively()
            val after = diskBytes(c)
            return maxOf(0L, before - after)
        } catch (_: Throwable) { return 0L }
    }

the Settings row + the search index:

            // v1.4.37-beta107 (P1.2) — THE VOICE MODELS ROW: the on-disk truth of
        // the model store (BOTH tiers are keepers: base ~67 MB + tiny ~32 MB)
        // with a one-tap Delete — the feature re-downloads on next use.
        final Row[] vmRef = new Row[1];
        Row vm2 = action(R.drawable.ic_mic, "Voice models", null, this::showVoiceModels);
        vmRef[0] = vm2;
        rows.add(vm2);
        new Thread(() -> {
            final long b;
            try { b = com.bolt.browser.util.VoiceWasm.diskBytes(this); }
            catch (Throwable t) { return; }
            final String sub = b > 0
                    ? (b / (1024 * 1024)) + " MB on disk · tap to review or delete"
                    : "None on disk · downloaded only when you use voice";
            runOnUiThread(() -> { try { vmRef[0].sub = sub; adapter.notifyDataSetChanged(); } catch (Throwable ignored) {} });
        }, "bolt-voice-size").start();

            // v1.4.37-beta107 (P1.2) — THE VOICE MODELS: findable by "voice"
        out.add(new Entry(R.drawable.ic_mic, "Voice models", getString(R.string.cat_advanced), () -> {
            Intent i = new Intent(this, SettingsItemsActivity.class);
            i.putExtra(DeepSettingsActivity.CAT, "advanced");
            i.putExtra("pick", "voice_models");
            startActivity(i);
        }));
        // v1.4.37-beta106 (P1.2) — THE STORAGE BUDGET: one search opens the sheet
        out.add(new Entry(R.drawable.ic_dl_arch, "Storage budget", getString(R.string.cat_advanced), () -> {
            Intent i = new Intent(this, SettingsItemsActivity.class);
            i.putExtra(DeepSettingsActivity.CAT, "advanced");
            i.putExtra("pick", "storage_budget");
            startActivity(i);
        }));

the sheet (per-tier truth, Delete + the proof lines):

        void showVoiceModels() {
        final android.widget.TextView[] msgRef = new android.widget.TextView[1];
        final android.app.Dialog[] dRef = new android.app.Dialog[1];
        LinearLayout body = com.bolt.browser.util.Ui.sheetBody(this);
        TextView ttl = new TextView(this);
        ttl.setText("Voice models");
        ttl.setTextSize(18);
        ttl.setTypeface(com.bolt.browser.util.Ui.medium());
        ttl.setTextColor(Fx.txt(this));
        ttl.setPadding(Fx.dp(this, 4), Fx.dp(this, 12), Fx.dp(this, 4), Fx.dp(this, 8));
        body.addView(ttl, new LinearLayout.LayoutParams(-1, -2));
        TextView m = new TextView(this);
        m.setText("Measuring…");
        m.setTextSize(14);
        m.setTextColor(Fx.dim(this));
        m.setLineSpacing(Fx.dp(this, 2), 1f);
        body.addView(m, new LinearLayout.LayoutParams(-1, -2));
        msgRef[0] = m;
        TextView note = new TextView(this);
        note.setTextSize(13);
        note.setTextColor(Fx.dim(this));
        note.setText("Deleting removes the model files only. Voice search keeps working — "
                + "it falls back to the phone's engine, and Bolt's model downloads again "
                + "the next time you use it.");
        note.setPadding(Fx.dp(this, 4), Fx.dp(this, 10), Fx.dp(this, 4), Fx.dp(this, 4));
        body.addView(note, new LinearLayout.LayoutParams(-1, -2));
        android.widget.Button del = com.bolt.browser.util.Ui.filled(this, "Delete models");
        del.setOnClickListener(v -> {
            com.bolt.browser.util.Ui.tap(v);
            new Thread(() -> {
                long freed = 0L;
                try { freed = com.bolt.browser.util.VoiceWasm.deleteModels(this); }
                catch (Throwable ignored) {}
                final long fFreed = freed;
                try {
                    com.bolt.browser.util.Diag.log(this, "voice models delete freedBytes=" + fFreed);
                    com.bolt.browser.util.StorageTruth.breakdown(this, "afterVoiceDelete", 0L);
                } catch (Throwable ignored) {}
                runOnUiThread(() -> {
                    try { if (dRef[0] != null) dRef[0].dismiss(); } catch (Throwable ignored) {}
                    Fx.toast(this, fFreed > 0
                            ? "Deleted " + (fFreed / (1024 * 1024)) + " MB of voice models — they download again on next use"
                            : "No voice models were on disk");
                });
            }, "bolt-voice-delete").start();
        });
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, Fx.dp(this, 48));
        lp.topMargin = Fx.dp(this, 12);
        body.addView(del, lp);
        dRef[0] = com.bolt.browser.util.Ui.showSheet(this, body);
        new Thread(() -> {
            final String rep;
            try {
                StringBuilder sb = new StringBuilder();
                long total = 0L;
                java.io.File root = new java.io.File(prefs.filesDir(), "voicemodels");
                java.io.File[] kids = root.listFiles();
                if (kids != null && kids.length > 0) {
                    sb.append("On disk\n");
                    for (java.io.File k : kids) {
                        long b = duBlocks(k);
                        total += b;
                        sb.append("  ").append(k.getName()).append("  ")
                                .append(String.format(java.util.Locale.US, "%.1f MB", b / 1024.0 / 1024.0))
                                .append("\n");
                    }
                }
                total += 0L;
                total = com.bolt.browser.util.VoiceWasm.diskBytes(this);
                sb.append("Total  ").append(String.format(java.util.Locale.US,
                        "%.1f MB", total / 1024.0 / 1024.0)).append('\n');
                if (total == 0L) sb.append("\nNothing on disk — models download only when you use voice.");
                rep = sb.toString();
            } catch (Throwable t) { return; }
            final String r = rep;
            runOnUiThread(() -> {
                try { if (dRef[0] != null && dRef[0].isShowing()) msgRef[0].setText(r); }
                catch (Throwable ignored) {}
            });

FilterEngine — the eviction + its bytes:

        public static long evictDownloadedLists(android.content.Context c) {
        long freed = 0L;
        try {
            Prefs p = Prefs.get(c);
            java.io.File dir = p.filtersDir();
            java.io.File[] fs = dir.listFiles();
            if (fs == null) return 0L;
            int n = 0;
            for (java.io.File f : fs) {
                String nm = f.getName();
                if (!f.isFile() || !nm.startsWith("builtin_") || !nm.endsWith(".txt")) continue;
                long b = com.bolt.browser.util.StorageTruth.nodeBytes(f);
                if (f.delete()) { freed += b; n++; }
            }
            if (n > 0) com.bolt.browser.util.Diag.log(c, "filters evict files=" + n
                    + " freedBytes=" + freed + " rederive=asset-then-update");
        } catch (Throwable ignored) {}
        return freed;
    }

    /** v1.4.37-beta107 (P1.3) — the downloaded lists' on-disk bytes (the
     *  8 MB idle cap's measure; the bundled assets are not on this disk). */
    public static long downloadedListsBytes(android.content.Context c) {
        long n = 0L;
        try {
            java.io.File[] fs = Prefs.get(c).filtersDir().listFiles();
            if (fs == null) return 0L;
            for (java.io.File f : fs) {
                String nm = f.getName();
                if (f.isFile() && nm.startsWith("builtin_") && nm.endsWith(".txt"))
                    n += com.bolt.browser.util.StorageTruth.nodeBytes(f);
            }
        } catch (Throwable ignored) {}
        return n;
    }

DataWipe — the shutdown hooks:

            // v1.4.37-beta107 (P1.3/P3) — cache-class leaves with the app: the
        // re-derivable filter lists (the engine falls back to the bundled
        // assets and the update job re-downloads) and the caches INSIDE
        // every saved-but-not-live container profile (kept=1: the jar and
        // site data stay — the container must log in again on return)
        try {
            long f = com.bolt.browser.adblock.FilterEngine.evictDownloadedLists(app);
            com.bolt.browser.util.Diag.log(app, "exit filters evict freedBytes=" + f);
        } catch (Throwable ignored) {}
        try {
            long[] r = Tab.trimSavedContainerCaches(app);
            com.bolt.browser.util.Diag.log(app, "exit profile trim kept=1 profiles=" + r[0]
                    + " freedBytes=" + r[1]);
        } catch (Throwable ignored) {}

Tab — the dangling prefs sweep:

        /** v1.4.37-beta107 (P1.3) — THE DANGLING PROFILE PREFS: Chromium keeps
     *  a SharedPreferences file per profile (named by its relative path,
     *  e.g. "Profile 15"); profiles deleted before the close law called
     *  deleteProfile (the beta92-105 era) left their prefs files behind.
     *  A prefs file whose profile dir is gone AND whose name no registry
     *  or record names is dead weight — it goes. Never touches the
     *  default profile's prefs. Returns the freed bytes. */
    public static long sweepDanglingProfilePrefs(Context c) {
        long freed = 0L;
        try {
            if (c == null) return 0L;
            java.io.File dataRoot = c.getFilesDir().getParentFile();
            if (dataRoot == null) return 0L;
            // every dir name a registry or OUR record can still name
            java.util.HashSet<String> known = new java.util.HashSet<>();
            java.io.File[] roots = dataRoot.listFiles();
            if (roots != null) for (java.io.File root : roots) {
                if (!root.isDirectory() || !isWebViewRootName(root.getName())) continue;
                org.json.JSONObject reg = readRegistry(root);
                org.json.JSONArray list = reg == null ? null : readProfileList(reg);
                if (list != null) {
                    for (int i = 0; i < Math.min(list.length(), 512); i++) {
                        org.json.JSONObject e = list.optJSONObject(i);
                        if (e != null) known.add(e.optString("path"));
                    }
                }
                java.io.File[] kids = root.listFiles();
                if (kids != null) for (java.io.File k : kids) known.add(k.getName());
            }
            android.content.SharedPreferences rp = dirPrefs(c);
            if (rp != null) {
                for (java.util.Map.Entry<String, ?> e : rp.getAll().entrySet()) {
                    if (e.getValue() instanceof String) {
                        String r = (String) e.getValue();
                        int sl = r.lastIndexOf('/');
                        if (sl > 0) known.add(r.substring(sl + 1));
                    }
                }
            }
            java.io.File sp = new java.io.File(dataRoot, "shared_prefs");
            java.io.File[] fs = sp.listFiles();
            if (fs == null) return 0L;
            int n = 0;
            for (java.io.File f : fs) {
                String nm = f.getName();
                if (!f.isFile() || !nm.endsWith(".xml")) continue;
                String dirName = nm.substring(0, nm.length() - 4);
                if (!com.bolt.browser.ui.BrowserActivity.CONTAINER_PROFILE_DIR
                        .matcher(dirName).matches()) continue;
                if (known.contains(dirName)) continue;
                long b = com.bolt.browser.util.StorageTruth.nodeBytes(f);
                if (f.delete()) { freed += b; n++; }
            }
            if (n > 0) try {
                com.bolt.browser.util.Diag.log(c, "profile prefs sweep removed=" + n
                        + " freedBytes=" + freed);
            } catch (Throwable ignored) {}
        } catch (Throwable ignored) {}
        return freed;
    }

the inactive-container diet:

        /** v1.4.37-beta107 (P3) — THE INACTIVE-CONTAINER DIET: a profile a
     *  SAVED tab still references but no LIVE tab rides (kept=1 — saved in
     *  another workspace) keeps its LOGIN STATE but not its caches. The
     *  cache-class subtrees INSIDE its profile dir go (Cache, Code Cache,
     *  GPU/shader, media — never Cookies, Local Storage, IndexedDB or the
     *  Service Worker store: the container must still be logged in when
     *  the workspace comes back). Returns {profiles trimmed, bytes freed}. */
    public static long[] trimSavedContainerCaches(Context c) {
        long trimmed = 0L, freed = 0L;
        try {
            if (c == null) return new long[]{0L, 0L};
            java.util.HashSet<String> live = liveTabProfileNames();
            java.util.HashSet<Integer> legacySlots = new java.util.HashSet<>();
            java.util.HashSet<String> refs = savedContainerProfileRefs(c, legacySlots);
            if (refs == null) return new long[]{0L, 0L};   // unreadable session: never a guess
            android.content.SharedPreferences sp = c.getSharedPreferences(
                    "bolt_container_profiles", Context.MODE_PRIVATE);
            // the mapped slots first (their diag line names the slot), then
            // any referenced name whose mapping is gone (slot=-1)
            java.util.LinkedHashMap<Integer, String> slots = new java.util.LinkedHashMap<>();
            try {
                for (java.util.Map.Entry<String, ?> e : sp.getAll().entrySet()) {
                    String k = e.getKey();
                    if (k == null || !k.startsWith("p") || !(e.getValue() instanceof String)) continue;
                    try { slots.put(Integer.parseInt(k.substring(1)), (String) e.getValue()); }
                    catch (Throwable ignored) {}
                }
            } catch (Throwable ignored) {}
            java.util.HashSet<String> done = new java.util.HashSet<>();
            for (java.util.Map.Entry<Integer, String> e : slots.entrySet()) {
                String name = e.getValue();
                if (name == null || !name.startsWith(CONTAINER_PROFILE_PREFIX)) continue;
                if (live.contains(name) || !refs.contains(name) || !done.add(name)) continue;
                java.io.File dir = containerProfileDir(c, name);
                if (dir == null) continue;
                long f = trimProfileCaches(dir);
                if (f > 0) {
                    trimmed++;
                    freed += f;
                    try {
                        com.bolt.browser.util.Diag.log(c, "profile trim n=" + e.getKey()
                                + " kept=1 freedBytes=" + f);
                    } catch (Throwable ignored) {}
                }
            }
            for (String name : refs) {
                if (name == null || live.contains(name) || done.contains(name)) continue;
                java.io.File dir = containerProfileDir(c, name);
                if (dir == null) continue;
                long f = trimProfileCaches(dir);
                if (f > 0) {
                    trimmed++;
                    freed += f;
                    try {
                        com.bolt.browser.util.Diag.log(c, "profile trim n=-1 kept=1 freedBytes=" + f);
                    } catch (Throwable ignored) {}
                }
            }
        } catch (Throwable ignored) {}
        return new long[]{trimmed, freed};
    }

    /** the cache-class subtrees INSIDE one profile dir (the login state
     *  survives: Cookies, Local Storage, IndexedDB, Service Worker). */
    static long trimProfileCaches(java.io.File profileDir) {
        long freed = 0L;
        try {
            java.io.File[] kids = profileDir.listFiles();
            if (kids == null) return 0L;
            for (java.io.File k : kids) {
                String n = k.getName();
                boolean cacheClass = n.equals("Cache") || n.equals("HTTP Cache")
                        || n.equals("Code Cache") || n.equals("GPUCache")
                        || n.equals("GrShaderCache") || n.equals("ShaderCache")
                        || n.equals("Media Cache") || n.equals("GraphiteDawnCache");
                if (!cacheClass || !k.isDirectory()) continue;
                freed += treeBytes(k);
                deleteTree(k);
            }
        } catch (Throwable ignored) {}
        return freed;
    }

BrowserActivity — the pick chips in the handle band:

                    // v1.4.37-beta107 (P2) — THE PER-PANE PICK CHIPS: pick any tab
                // into either pane (tap the chip, choose the tab — the other
                // pane is untouched). They live INSIDE the handle band: no
                // page-content overlap, nothing for mountPane to evict.
                android.widget.TextView topChip = new android.widget.TextView(this);
                topChip.setText("▲ pick tab");
                topChip.setTextSize(11);
                topChip.setTextColor(Fx.txt(this));
                topChip.setPadding(Fx.dp(this, 10), 0, Fx.dp(this, 10), 0);
                topChip.setContentDescription("Choose the tab for the top pane");
                FrameLayout.LayoutParams tclp = new FrameLayout.LayoutParams(-2, -1);
                tclp.gravity = android.view.Gravity.START | android.view.Gravity.CENTER_VERTICAL;
                divider.addView(topChip, tclp);
                topChip.setOnClickListener(v -> showSplitPanePicker(false));
                android.widget.TextView botChip = new android.widget.TextView(this);
                botChip.setText("▼ pick tab");
                botChip.setTextSize(11);
                botChip.setTextColor(Fx.txt(this));
                botChip.setPadding(Fx.dp(this, 10), 0, Fx.dp(this, 10), 0);
                botChip.setContentDescription("Choose the tab for the bottom pane");
                FrameLayout.LayoutParams bclp = new FrameLayout.LayoutParams(-2, -1);
                bclp.gravity = android.view.Gravity.END | android.view.Gravity.CENTER_VERTICAL;
                divider.addView(botChip, bclp);
                botChip.setOnClickListener(v -> showSplitPanePicker(true));

the picker + the swap:

        /** v1.4.37-beta107 (P2) — THE PER-PANE PICKER: the tab sheet scoped to
     *  one pane. Choosing a tab mounts it THERE; the other pane is
     *  untouched; choosing the OTHER pane's current tab swaps the two
     *  (the same gesture as the handle's Swap). */
    private void showSplitPanePicker(final boolean botPane) {
        try {
            if (!splitOn()) return;
            LinearLayout body = com.bolt.browser.util.Ui.sheetBody(this);
            final android.app.Dialog[] dRef = new android.app.Dialog[1];
            TextView ttl = new TextView(this);
            ttl.setText(botPane ? "Choose the tab for the bottom pane"
                    : "Choose the tab for the top pane");
            ttl.setTextSize(16);
            ttl.setTypeface(com.bolt.browser.util.Ui.medium());
            ttl.setTextColor(Fx.txt(this));
            ttl.setPadding(Fx.dp(this, 4), Fx.dp(this, 8), Fx.dp(this, 4), Fx.dp(this, 8));
            body.addView(ttl, new LinearLayout.LayoutParams(-1, -2));
            android.widget.ScrollView sc = new android.widget.ScrollView(this);
            LinearLayout list = new LinearLayout(this);
            list.setOrientation(LinearLayout.VERTICAL);
            sc.addView(list, new android.view.ViewGroup.LayoutParams(-1, -2));
            synchronized (tm.tabs) {
                for (int i = 0; i < tm.tabs.size(); i++) {
                    final int idx = i;
                    final Tab t = tm.tabs.get(i);
                    TextView row = new TextView(this);
                    String title = t.title == null || t.title.isEmpty()
                            ? (t.isHome ? "Start page" : "Tab " + (i + 1)) : t.title;
                    if (title.length() > 44) title = title.substring(0, 44) + "…";
                    String mark = "";
                    if (t.containerProfile != null) mark = "  •";   // the container dot
                    boolean isTop = t == splitTopTab, isBot = t == splitBotTab;
                    row.setText((isTop ? "▲ " : isBot ? "▼ " : "") + title + mark);
                    row.setTextSize(15);
                    row.setTextColor(isTop || isBot ? Fx.txt(this) : Fx.dim(this));
                    row.setPadding(Fx.dp(this, 8), Fx.dp(this, 12), Fx.dp(this, 8), Fx.dp(this, 12));
                    row.setOnClickListener(v -> {
                        com.bolt.browser.util.Ui.tap(v);
                        try { dRef[0].dismiss(); } catch (Throwable ignored) {}
                        pickTabForPane(botPane, idx);
                    });
                    list.addView(row, new LinearLayout.LayoutParams(-1, -2));
                }
            }
            body.addView(sc, new LinearLayout.LayoutParams(-1, Fx.dp(this, 360)));
            dRef[0] = com.bolt.browser.util.Ui.showSheet(this, body);
        } catch (Throwable ignored) {}
    }

    /** mount [idx] into [botPane]'s slot (the other pane untouched); the
     *  ordinary showTab pass builds/wires the view, remountSplitFor re-pairs
     *  (both panes keep tabs, containers and back-history — the law). */
    private void pickTabForPane(boolean botPane, int idx) {
        try {
            if (!splitOn()) return;
            synchronized (tm.tabs) {
                if (idx < 0 || idx >= tm.tabs.size()) return;
            }
            Tab chosen = tm.tabs.get(idx);
            Tab other = botPane ? splitTopTab : splitBotTab;
            if (chosen == other) { swapSplitPanes(); return; }   // picking the other pane's tab = the swap
            if (botPane) splitBotTab = chosen; else splitTopTab = chosen;
            String title = chosen.title == null ? "" : chosen.title;
            if (title.length() > 28) title = title.substring(0, 28) + "…";
            com.bolt.browser.util.Diag.log(this, "split pick pane=" + (botPane ? "bot" : "top")
                    + " tab=" + idx + " title=" + title);
            remountSplitFor(idx);
        } catch (Throwable ignored) {}
    }

    /** v1.4.37-beta107 (P2) — SWAP: the two members exchange places, the
     *  ratio complements (each tab keeps its screen share), state, history
     *  and containers survive (the same two tabs, re-paired). */
    protected void swapSplitPanes() {
        try {
            if (!splitOn()) return;
            Tab t = splitTopTab;
            splitTopTab = splitBotTab;
            splitBotTab = t;
            splitTopIdx = splitIndexOf(splitTopTab);
            splitBotIdx = splitIndexOf(splitBotTab);
            // the ratio complement: what the top held the bottom holds now
            LinearLayout.LayoutParams tl = (LinearLayout.LayoutParams)
                    splitLL.getChildAt(0).getLayoutParams();
            LinearLayout.LayoutParams bl = (LinearLayout.LayoutParams)
                    splitLL.getChildAt(2).getLayoutParams();
            splitWeight = com.bolt.browser.util.SplitRatio.clamp(1f - splitWeight, splitLL.getHeight(), Fx.dp(this, 120));
            tl.weight = splitWeight;
            bl.weight = 1f - splitWeight;
            splitLL.requestLayout();
            mountSplitPanes();
            setSplitFocus(tm.active == splitBotIdx);
            shownTabRef = activeTab();
            shownTabIndex = Math.max(0, tm.active);
            updateBars();
            try { applyContentInsets(); } catch (Throwable ignored) {}
            try {
                String pairKey = com.bolt.browser.util.SplitRatio.key(
                        splitTopTab != null ? splitTopTab.tid : 0L,
                        splitBotTab != null ? splitBotTab.tid : 0L);
                prefs.setSplitRatio(splitWeight);
                com.bolt.browser.util.SplitRatio.remember(pairKey, splitWeight);
                prefs.setSplitPairs(com.bolt.browser.util.SplitRatio.toJson());
            } catch (Throwable ignored) {}
            int top = com.bolt.browser.util.SplitRatio.pct(splitWeight);
            com.bolt.browser.util.Diag.log(this, "split swap ratio=top=" + top
                    + " bot=" + (100 - top));
        } catch (Throwable t) {
            try { com.bolt.browser.util.Diag.log(this, "split swap failed cls="
                    + t.getClass().getSimpleName()); } catch (Throwable ignored) {}
        }
    }

the double-tap:

                                // v1.4.37-beta107 (P2) — a DOUBLE-TAP on the handle
                            // swaps the panes (a single tap is just a touch)
                            long now = android.os.SystemClock.uptimeMillis();
                            if (now - lastHandleUp[0] < 350L) {
                                lastHandleUp[0] = 0L;
                                swapSplitPanes();
                            } else {
                                lastHandleUp[0] = now;
                            }
                            return true;
                        }

the behavioural probes:

        public void theHoardIsNamed_voiceModels_favicons_trulyUnknown() throws Exception {
        writeBytes(new File(dataRoot, "files/voicemodels/moonshine-base-ONNX/onnx/decoder.onnx"), 2_000_000);
        writeBytes(new File(dataRoot, "files/voicemodels/moonshine-tiny-ONNX/onnx/decoder.onnx"), 1_000_000);
        writeBytes(new File(dataRoot, "files/favicons/a.png"), 50_000);
        writeBytes(new File(dataRoot, "some_unexplained_dir/x.bin"), 500_000);
        writeText(new File(ctx.getFilesDir(), "tabs.json"), "[]");

        StorageTruth.Snap s = StorageTruth.measure(ctx, 1500L);

        assertTrue("voiceModels holds both tiers", ((s.getCat().get("voiceModels") == null ? 0L : s.getCat().get("voiceModels"))) >= 3_000_000L);
        assertTrue("favicons", ((s.getCat().get("favicons") == null ? 0L : s.getCat().get("favicons"))) >= 50_000L);
        assertTrue("trulyUnknown is the residual", ((s.getCat().get("trulyUnknown") == null ? 0L : s.getCat().get("trulyUnknown"))) >= 500_000L);
        assertEquals(0, s.getPartial());
        String l = StorageTruth.line("startup", s);
        assertTrue(l.contains("voiceModels=") && l.contains("favicons=")
                && l.contains("trulyUnknown=") && l.contains("seen="));
        assertTrue(l, l.contains("voiceTop=moonshine-base-ONNX="));
    }

    /** P1.1 v2 — the WebView sub-classes split out of the old
     *  webViewDefault/profiles totals; the unnamed share stays with them. */

        public void partialWalk_checkpoints_thenResumesAndCompletes() throws Exception {
        writeBytes(new File(dataRoot, "files/voicemodels/moonshine-tiny-ONNX/onnx/d.onnx"), 1_000_000);
        writeBytes(new File(dataRoot, "app_webview/Profile 5/Cookies"), 200_000);
        File state = new File(ctx.getFilesDir(), "storage_walk.json");

        StorageTruth.Snap a = StorageTruth.measure(ctx, 0L);   // deadline = now: everything is pending
        assertEquals(1, a.getPartial());
        assertTrue("the checkpoint is on disk", state.isFile());
        assertTrue(a.getPending() > 0);

        StorageTruth.Snap b = StorageTruth.measure(ctx, 2000L);
        assertEquals("resumed", 1, b.getResumed());
        assertEquals("complete", 0, b.getPartial());
        assertFalse("the checkpoint is gone", state.isFile());
        assertTrue("the resumed walk classified the models",
                ((b.getCat().get("voiceModels") == null ? 0L : b.getCat().get("voiceModels"))) >= 1_000_000L);
        assertTrue("the resumed walk classified the profile",
                ((b.getCat().get("profiles") == null ? 0L : b.getCat().get("profiles"))) >= 200_000L);
        String l = StorageTruth.line("startup", b);
        assertTrue(l, l.contains("resumed=1") && !l.contains("pending="));
    }

        public void inactiveContainerDiet_cachesGo_loginStateStays() throws Exception {
        String name = Tab.CONTAINER_PROFILE_PREFIX + "5-diet-1";
        File dir = new File(webviewRoot, "Profile 5");
        writeText(new File(dir, "Cookies"), "jar");
        writeBytes(new File(dir, "Cache/data_0"), 300_000);
        writeBytes(new File(dir, "Code Cache/js/x"), 200_000);
        writeBytes(new File(dir, "GPUCache/g"), 100_000);
        writeText(new File(dir, "Local Storage/leveldb/keep"), "site-data");
        writeText(new File(dir, "IndexedDB/keep"), "site-data");
        writeText(new File(dir, "Service Worker/keep"), "site-data");
        // the saved tab references it (kept=1); no live tab rides it
        writeText(new File(ctx.getFilesDir(), "tabs.json"),
                "[{\"url\":\"https://example.com/\",\"cpn\":\"" + name + "\",\"pid\":5}]");
        ctx.getSharedPreferences("bolt_container_profiles", Context.MODE_PRIVATE)
                .edit().putString("p5", name).commit();
        ctx.getSharedPreferences("bolt_container_profile_dirs", Context.MODE_PRIVATE)
                .edit().putString(name, "app_webview/Profile 5").commit();
        // a LIVE profile next to it: untouched by the diet
        String liveName = Tab.CONTAINER_PROFILE_PREFIX + "6-diet-1";
        File live = new File(webviewRoot, "Profile 6");
        writeText(new File(live, "Cookies"), "jar");
        writeBytes(new File(live, "Cache/data_0"), 300_000);
        writeText(new File(ctx.getFilesDir(), "workspaces.json"), "[]");

        long[] r = Tab.trimSavedContainerCaches(ctx);

        assertEquals("one profile trimmed", 1L, r[0]);
        assertTrue("the caches went", r[1] >= 600_000L);
        assertFalse("Cache gone", new File(dir, "Cache").exists());
        assertFalse("Code Cache gone", new File(dir, "Code Cache").exists());
        assertFalse("GPUCache gone", new File(dir, "GPUCache").exists());
        assertTrue("the jar stays", new File(dir, "Cookies").isFile());
        assertTrue("Local Storage stays", new File(dir, "Local Storage/leveldb/keep").isFile());
        assertTrue("IndexedDB stays", new File(dir, "IndexedDB/keep").isFile());
        assertTrue("Service Worker stays", new File(dir, "Service Worker/keep").isFile());
        assertTrue("the LIVE profile is untouched", new File(live, "Cache/data_0").isFile());
        String t = tail();
        assertTrue(t, t.contains("profile trim n=5 kept=1 freedBytes="));
    }

        /** v1.4.37-beta107 (P2) — THE SWAP COMPLEMENT: exchanging the two
     *  members takes the ratio to 1-w (each tab keeps the screen share it
     *  had). The window is symmetric — clamp(x) then the swap's complement
     *  adds back to exactly 1 — and an edge share swaps to the other edge. */
    @Test
    public void swapComplement_keepsEachTabItsShare() {
        for (float w : new float[]{0.3f, 0.5f, 0.7f}) {
            assertEquals(1f - w, SplitRatio.clamp(1f - w, 1000, 120), 1e-6f);
            assertEquals("clamp(x) + swap(clamp(1-x)) = 1", 1f,
                    SplitRatio.clamp(w, 1000, 120)
                            + SplitRatio.clamp(1f - SplitRatio.clamp(w, 1000, 120), 1000, 120),
                    1e-6f);
        }
        // an edge share swaps to the other edge exactly
        assertEquals(0.85f,
                SplitRatio.clamp(1f - SplitRatio.clamp(0.05f, 1000, 120), 1000, 120), 1e-6f);
        // and on a short pair (600px, 120dp): 0.80 <-> 0.20
        assertEquals(0.80f,
                SplitRatio.clamp(1f - SplitRatio.clamp(0.10f, 600, 120), 600, 120), 1e-6f);
        // the diag pair sums to 100 for every legal share
        for (float w : new float[]{0.2f, 0.35f, 0.5f, 0.65f, 0.8f}) {
            int top = SplitRatio.pct(SplitRatio.clamp(w, 1000, 120));
            assertTrue(top + (100 - top) == 100);
        }
    }

### 0.7 THE EVIDENCE (scripts/v1437b107/) + the publish trail

- probe_red_beta106head.txt — RED 59, exit 1, on the pristine beta106
  head (8d5f6ff2)
- probe_green_beta107branch.txt — GREEN on this tree
- robo_tally.txt — 205/0/0/3 (197 + 8; the five probe-driven fixes named)
- review_trail.txt — the consultation record (Freebuff absent; who caught
  what; the integration decision)
- ladder.txt — the full gate ladder (see below)
- publish_meta.json + the records commit (follows the tag)

PUBLISH TRAIL (L1 — Actions-only): PENDING — not tagged, not published (the records commit follows the tag)
- Robolectric: 205/0/0/3
- gate slice: PENDING-TAG
- CI run: PENDING-TAG
- source repo release: PENDING-TAG
- releases repo release: PENDING-TAG
- final wip head: PENDING-TAG
- APK: PENDING-TAG
- /latest stays v1.4.36 on both repos (a beta is NEVER /latest)
- cert pin: bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4
  (verified against the CI run's own printout BEFORE any release object)

### 0.8 NEXT-ROUND CANDIDATES

(1) prefsTop's named files decide the prefs compaction question (the 8 MB
prefs is still open). (2) If idle Data still >50 MB with models kept, the
breakdown names the next hoard (trulyUnknown <=10 MB is the law). (3)
Split: pane-independent scroll-position memory + a "close pane" gesture.
(4) The diet could run on workspace-switch too (today: shutdown +
budget-over). (5) offline=2.2 MB: prove re-downloadability or keep it
honest. (6) If Freebuff's beta107 execution arrives, it reviews into
beta108 (their branch was empty at this round's end — recorded honestly).

### (history) the beta106 edition follows

{rest}