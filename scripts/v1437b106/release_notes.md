**v1.4.37-beta106 (versionCode 253) — Round 4 HOTFIX 15: THE STORAGE-TRUTH + ADJUSTABLE-SPLIT ROUND**

Prerelease. `/latest` stays v1.4.36. Installs over beta105 (vc252) — or over
the mislabelled beta106 build of Freebuff's branch (vc253, equal version).

**The root cause of the beta105 log.** `container close … delete=0 freedBytes=0
via=none` ×7 and `container profiles prune removed=0`: WebView's `pref_store`
stores every pref by dotted path, so the profile list lives NESTED
(`{"profile":{"list":[…]}}`); beta92-105 read a flat top-level key — null on
every real device (the test fixtures wrote the flat shape). The close job
returned *before* `ProfileStore.deleteProfile`. Fixed, and made independent of
Chromium's registry: Bolt records `name → dir` itself at every container open,
the API delete always runs (the directory work on a worker — no UI stall), freed bytes are measured before/after in blocks,
and the sweep finally sees the old `Profile <n>` dirs (and no longer sweeps a
saved container whose slot mapping is missing — a beta105 gap this round's probes found).

**Storage truth.** A new breakdown measures the way Android does (blocks,
cache dirs excluded from "Data", external files included) by class, at
startup, at shutdown, after each container close and around a one-time deep
reclaim on upgrade (orphan profiles, crash dumps, over-cap snapshots and
filter data — never logins, passwords, bookmarks, history or downloads).
The budget is judged on that figure: evict-to ≤64 MB, hard warning ≥96 MB,
oldest-first HTTP-cache eviction, 32 MB cache cap. New settings row
**Storage budget** (Settings › Advanced, or search).

**Adjustable split divider.** 28 dp handle with a grip, live drag, each pane
≥120 dp, long-press for 30/50/70, the ratio remembered (global default + per
tab pair), `split ratio top= bot= src=drag|preset|restore` in the log.

**Caps:** history blobs 64 KB/tab + 4 MB/session (oldest first); snapshots
≤20 files / ≤8 MB; WebView HTTP cache ≤32 MB.

**Look for in the DevLog:** `container registry root=app_webview … shape=nested`,
`container profiles prune removed=N … untracked=N`, `storage deepReclaim freedMB=…`,
`storage breakdown phase=…`, `container close … delete=1 … dir=known why=close`,
`split ratio … src=…`.

**Proven by:** probe RED 46 on the pristine beta105 → GREEN; Robolectric
197/0/0/3 (ContainerRegistryTest, DeepReclaimTest, StorageTruthTest,
SplitRatioTest new; the nested registry is the behavioural RED on beta105);
gate ladder 205 rungs ALL GREEN; signer cert
`bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4`.
