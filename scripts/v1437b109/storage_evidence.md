# v1.4.37-beta109 P4 storage evidence (static design + expected log lines)

Owner beta108 evidence (RMX2020 Android 10, 11:44): Data 37.48 MB, Cache
15.53 MB, App 6.50 MB; in-app walk after voice delete data=32580kb (~31.8 MiB).
The <=50 MB idle-data law and <=40 MB stretch were met in beta108 and are
NOT regressed: no cache-class becomes a keeper and no new persistent store is
introduced.

| Class | beta108 found | beta109 action | Expected after |
|---|---|---|---|
| favicons | 2416kb (cap never fired) | 1 MB LRU sweep now runs at startup (BoltApp) and exit (CacheGuard); diag `favicons evict freedBytes=` | <=1 MB |
| no_backup incognito `.webview_boltinc` | 4112kb persisted | physical wipe of `app_webview_boltinc` + `no_backup/.webview_boltinc*` on incognito close/exit/cache-guard; diag `incognito wipe freedBytes=` | 0 kb |
| offline | 2240kb listed at 11:16 | classified as USER DATA (`files/offline`, saved .mht pages, never evicted; Storage report [U]) — brief's "freed at 10:54" difference noted here: the 11:16 line shows it present, and it is user data by design | present, honest |
| cache-guard line | `freed=6mb` beside ~10mb class list | `freedBy=cache:..,appcache:..,extcache:..,site:..,incognito:..,favicons:..` sums exactly to `freed=`; `found=` labels the post-sweep per-class list; `ls-kept` preserved | honest |
| ART/code_cache/installer gap | ~5.7 MB between Android Data 37.48 MB and in-app ~31.8 MiB | documented in Storage report and here: 1000-based vs KiB plus code_cache/ART/oat + installer files an app cannot read | explained |
| voice tiers | base 65432kb only, active default = base | verified active tier was the surviving one; per-model delete + keep-OFF shutdown evict preserved | 0 kb after delete |

Owner can verify by the checklist: delete models -> close Bolt -> reopen ->
Storage detail shows favicons <=1 MB, no incognito dir after private session,
cache-guard exit line sums honestly.
