# THE v1.4.37 STABLE — POST-PUBLISH VERIFICATION (2027-01-01, all independently verified)

## THE PUBLISH FACTS
- CI RUN: 53162241698 — SUCCESS
  https://github.com/arfan1210/bolt-browser/actions/runs/53162241698
  (run-1 53158834104 FAILED at the ladder: the beta80-era arena needle —
  the merged-tree lesson; run-2 53160603685 CANCELLED externally mid-
  Robolectric, healthy through build + the full 216-gate ladder, no
  release created; run-3 = the publish. Each failure's cause + fix
  recorded in ceremony.md.)
- TAG: v1.4.37 -> de59d5fa (tag object 52896e81 -> the run-1-fix head;
  the ORIGINAL merge commit was a3c2b262)
- MAIN: 3db44398 -> a3c2b262 (the merge) -> de59d5fa (the run-1 fix);
  wip/v1437 synced (the cherry-picks b79928fc + 55d9abbd)
- RELEASES (both prerelease=FALSE, both /latest):
  https://github.com/arfan1210/bolt-browser/releases/tag/v1.4.37
  https://github.com/arfan1210/bolt-browser-releases/releases/tag/v1.4.37
- /latest: v1.4.37 on BOTH repos (was v1.4.36)

## THE APK (anonymous download-back, both repos)
- name: Bolt-v1.4.37.apk | size: 2,657,260 B (< the 3,000,000 law)
- sha256: 10ef5c67251a62bfdad2706c385c202ebd5913236c8a6d602d40ed192f659ac2
- md5: c3742d51cf99f75fe63552aaca410aaa
- the two repos' copies: BYTE-IDENTICAL (cmp)
- aapt2 badging: versionCode='265' versionName='1.4.37'
- CERT PIN (apksigner on the downloaded APK):
  bcd57eb42ca770a340f78ad64b56999d6238f88ab194cc8c787ee46082938ae4 — EXACT
- the TinyASR on-demand assets ride both releases:
  Bolt-tinyasr-arm64.so (1,808,136 B) + Bolt-tinyasr-engine.json (372 B)

## THE CEREMONY'S OWN CI COST: 3 runs
run-1 the merged-tree reconciliation (the beta80 arena needle — the
ladder must run on the MERGED commit, not the pre-merge branch); run-2
cancelled externally mid-Robolectric (healthy; no release created; the
same-commit re-fire recorded honestly — if the owner's hand stopped it
deliberately, this file names the fact); run-3 the SUCCESS.
