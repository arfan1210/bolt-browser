# v1.4.37-beta118 — POST-PUBLISH VERIFICATION (2027-01-02; the download-back checks run anonymously, the release flags read with the token)

## THE PUBLISH FACTS
- CI RUN: 53179828866 — SUCCESS (run 4)
  https://github.com/arfan1210/bolt-browser/actions/runs/53179828866
- TAG: v1.4.37-beta118 -> commit 6acd2f19 (tag object 9f1e07e0)
- CI's own numbers on the released build: the gate ladder 217 commands green;
  ROBOLECTRIC TALLY tests=324 failures=0 errors=0 skipped=3
- RELEASES (both prerelease=TRUE):
  https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37-beta118  (id 506775822)
  https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37-beta118  (id 506775864)
- /latest: v1.4.37 on BOTH repos (unchanged — this is a prerelease)

## THE APK (download-back from both repos)
- name: Bolt-v1.4.37-beta118.apk | size: 2,657,272 B (< the 3,000,000 law)
- sha256: 5db72997070e02136bdf8460164a0992945634f32668ca8b0a193609a336d954
- md5:    9366ff0ad9f1b2862c60ac90c3b0a41b
- the two repos' copies: BYTE-IDENTICAL
- aapt2 badging: versionCode='266' versionName='1.4.37-beta118'
- CERT PIN (apksigner on the downloaded APK):
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 — EXACT
- assets on both releases: the APK + Bolt-tinyasr-arm64.so (1,808,136 B) + Bolt-tinyasr-engine.json (372 B)

## THE ROUND'S CI COST: 4 runs (each cause + fix in review_trail.md)
- run 1 (53172742088): environmental — the Robolectric runtime jar could not be
  fetched into an empty cache (324/324 failed with one cause).
- run 2 (53174193419): a cross-test coupling this round's new gate introduced
  (the parse-memory skip handed a neighbour gate a fractional build) — fixed
  by restoring the shared engine + forcing each gate's own full parse.
- run 3 (53177260360): the CI test heap — `maxHeapSize` never ran on CI (the
  roboDir trap, second instance); an OutOfMemoryError and a silently dead
  full-set parse. Fixed; the heap is unconditional now.
- run 4 (53179828866): SUCCESS.

## WHAT IS STILL OPEN
- THE OWNER'S DEVICE CHECK (HANDBACK 0.6): YouTube under Ultra on this APK.
- /latest IS STILL v1.4.37, which carries the defect. A corrected stable
  (versionCode above 266) should follow the device check.
- Ad-block effectiveness through the tunnel on a mainstream ad-network key is
  88% (405/459) — unchanged by this fix, below the brief's 95% target.
