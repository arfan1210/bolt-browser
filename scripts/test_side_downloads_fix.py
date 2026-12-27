#!/usr/bin/env python3
"""Side-branch gate for the downloads fixes + batch selection.

Run locally with: python3 scripts/test_side_downloads_fix.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAIL = 0


def need(ok, msg):
    global FAIL
    print(("PASS " if ok else "FAIL ") + msg)
    if not ok:
        FAIL += 1


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


de = read("app/src/main/java/com/bolt/browser/core/DownloadEngine.java")
da = read("app/src/main/java/com/bolt/browser/ui/DownloadsActivity.java")
kt = read("app/src/main/java/com/bolt/browser/ui/DlAdapter.kt")
row = read("app/src/main/res/layout/item_dl_list.xml")
card = read("app/src/main/res/layout/item_dl_card.xml")
strings = read("app/src/main/res/values/strings.xml")
flow = read(".github/workflows/side-release.yml")

print("A. HOLD-UNTIL-CONFIRM (no save or completion before the rename confirm)")
need("while (a.length() > 200)" not in de,
     "the 200-record trim is gone from persist()")
need("for (Item it : items) if (!it.prewarming) a.put(it.toJson());" in de,
     "an unconfirmed prewarm is not persisted into downloads.json")
need("THE HOLD-UNTIL-CONFIRM LAW" in de and "it.prewarmReady = true;" in de
     and "parked = true;" in de,
     "the prewarm parks the finished .part instead of saving it")
need("if (prewarm) it.prewarming = true;" in de
     and "return enqueueInternal(url, name, mime, ua, referer, true);" in de,
     "the prewarm flag is set before the worker can claim the item")
need("if (it.prewarmReady) {" in de
     and "it.status = ST_QUEUED;" in de,
     "adoptPrewarm queues the local save leg (no second fetch)")
need("else if (!it.prewarming && it.status == ST_FAILED)" in de
     and "!it.prewarming && it.status == ST_DONE" in de,
     "a prewarm never fires completion or failure UI before confirm")
need("for (Item it : items) if (!it.prewarming) out.add(it);" in de,
     "unconfirmed prewarms stay hidden from the list, shelf and notification")
need("THE PREWARM LAW" in de and "public long prewarm(" in de
     and "public boolean adoptPrewarm(" in de and "public boolean isPrewarm(" in de,
     "the one-time-link prewarm API survives")

print("B. THE BATCH-SELECTION FEATURE")
need("private boolean selecting = false;" in da
     and "private final java.util.LinkedHashSet<Long> selectedIds" in da,
     "the activity carries selection mode + selected ids")
need("private void enterSelection()" in da
     and ("private void exitSelection()" in da
          or "protected void exitSelection()" in da)  # v1.4.37-beta85: the override visibility fixed (javac law)
     and "private void toggleSelection(DownloadEngine.Item it)" in da,
     "enter / exit / toggle selection exist")
need("R.string.select_all, items.size()" in da and "R.string.deselect_all" in da,
     "Select all / Deselect all is wired")
need("private void batchShare()" in da and "private void batchPause()" in da
     and "private void batchRetry()" in da and "private void batchRemove()" in da,
     "batch Share / Pause / Retry / Remove actions exist")
need("ACTION_SEND_MULTIPLE" in da and "setClipData(clip)" in da,
     "batch share sends multiple files with URI grants")
need("getString(R.string.remove_selected_q, picks.size())" in da
     and "eng.delete(it.id);" in da,
     "batch remove asks first and deletes every selected entry")
need("fun isSelecting(): Boolean" in kt and "fun isSelected(id: Long): Boolean" in kt
     and "fun onToggleSelect(it: Item)" in kt,
     "the adapter host exposes selection state")
need("bindCheck(h.check, d, selecting)" in kt
     and "host.onToggleSelect(d)" in kt,
     "rows and cards toggle selection instead of opening files")
need('android:id="@+id/iv_dl_check"' in row
     and 'android:id="@+id/iv_dl_check"' in card,
     "both layouts carry the selection check control")
need('name="select_downloads"' in strings
     and 'name="remove_selected_q"' in strings,
     "the new strings exist")

print("C. THE SIDE RELEASE")
need("gh release create" in flow and "--prerelease" in flow,
     "a push publishes a prerelease")
need("NOTES=" in flow and "--notes" in flow  # v1.4.37-beta85 re-point (2026-12-27, the merge): the notes ladder law
     and "1.4.37-beta99" in flow,
     "the side release notes ladder rides (the downloads round's "
     "own notes rode the workflow's earlier ladder rungs; the "
     "later feat rounds superseded them — the beta85 merge keeps "
     "the ladder whole)")

if FAIL:
    print("%d FAILURE(S)" % FAIL)
    sys.exit(1)
print("ALL GREEN")
