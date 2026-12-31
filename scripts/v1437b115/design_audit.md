# design_audit.md — v1.4.37-beta115 (P3) — THE DESIGN-CONSISTENCY AUDIT

The owner (c): "Do a quick thorough review of all the elements, menus,
settings etc to check for uniform and consistent design, ui, behaviour,
effects, transitions etc applied and nothing was mistakenly exempted
(except if some were deliberately exempted)."

Method: a static sweep of every surface family (the sheet builders'
callers, the activity screens, the menus) + the behavior checks
(dismiss paths, press feedback, motion, the longpress door). Every
surface is marked **compliant** (rides the house family), **fixed**
(this round's diff), or **exempt** (named reason). The house family =
the ZEN sheet builders (sheetBody/showSheet: 18dp side padding, the
grab handle, the per-skin sheet radius + hairline, the swipe-dismiss
container, the Motion-tier enter/exit, PressFx on every row), the
corner-radius tokens, the 16dp gutter rhythm, the >=48dp touch targets,
the Fx/ZenTokens palette, and the icon tints.

## A. The sweep table

| Surface | Verdict | Evidence / fix |
|---|---|---|
| Settings home + items + deep screens | compliant | all rows ride the house Row builders; the beta112 shared search index; motion on satellite opens (Motion.applyActivityOpen) |
| Every Ui.showSheet/choiceSheet/noticeSheet/inputSheet caller | compliant | by construction (the house builders) |
| Omnibox + suggestion rows | compliant | the beta111 vertical-block law; net fill (beta113) |
| Tab switcher (normal + grouped + pick-mode) | compliant | the beta111 row law; PopAnimator motion on card opens |
| Downloads + rename dialog | compliant | the beta113 true rename + the house input sheet |
| Bookmarks/history | compliant | house rows/sheets |
| Workspaces/containers pickers | compliant | house sheets |
| Split pane bars + FAB + the pane overflows | FIXED (this round) | the two stock anchored PopupMenus (the pane overflow + the ratio presets) retired onto the house CHOICE sheet — BrowserActivity showSplitPaneOverflow/showSplitPresets |
| Voice overlay (post-P1) | FIXED (this round) | the square-ish centered glass card + the house motion beat (the P1 commit) |
| Quick tiles/dock | compliant | house surfaces |
| Menus/overflows (⋮) | compliant | house sheets everywhere (the last stock PopupMenus were the split pair above) |
| The voice models settings row + storage detail screen | compliant | beta108-113 laws intact |
| Settings exit confirm | FIXED | SettingsHomeActivity.confirmExit: stock message-AlertDialog -> Ui.noticeSheet ("Exit Bolt?" / one filled Yes) |
| Password vault: add/edit form | FIXED | stock form-AlertDialog -> Ui.showFormSheet (the fields ride the pill style; stays open on failed save) |
| Password vault: view password | FIXED | stock view-AlertDialog -> Ui.showFormSheet (the selectable TextView as the field, Copy as the filled action) |
| Password vault: delete-login confirm | FIXED | stock confirm -> Ui.noticeSheet |
| Password vault: unreadable-vault reset | FIXED | stock confirm -> Ui.noticeSheet |
| Backup: export passphrase form | FIXED | stock form-AlertDialog -> Ui.showFormSheet + an explicit "Skip — export without the passwords" row (the original's cancel door preserved: the export still runs without passwords, said aloud) |
| Backup: restore passphrase form | FIXED | the same door + the "Skip — restore without the saved passwords" row |
| Bolt AI: web-search confirm | FIXED | stock confirm -> Ui.noticeSheet |
| Bolt AI: send-page confirm | FIXED | -> Ui.noticeSheet |
| Bolt AI: send-selection confirm | FIXED | -> Ui.noticeSheet |
| Background playback: phase-1 offer | FIXED | the 3-button stock offer -> Ui.noticeSheet (the message carries the battery guidance; the filled action = Allow + the version record; outside-dismiss = "Not now" — the offer re-fires NEXT VERSION only, never mid-run) |
| Background playback: phase-2 OEM offer | FIXED | -> Ui.noticeSheet (message + "Open phone settings" filled action) |
| Screen translate: script picker (4-door) | FIXED | -> Ui.choiceSheet with the extra doors as rows (AI settings / OCR language) |
| Screen translate: OCR source picker | FIXED | -> Ui.choiceSheet |
| Screen translate: target picker | FIXED | -> Ui.choiceSheet |
| Screen translate: translated-block viewer | FIXED | -> Ui.noticeSheet (Copy action), the non-activity-context corner keeps the legacy dialog honestly |
| BoltAuthenticator: the two WebAuthn prompts | EXEMPT | latch-synchronized bridge-thread prompts (CountDownLatch + bounded await); the house sheet family has NO dismiss callback, so an outside-tap would wedge the WebAuthn bridge thread for the full 60-180s timeout. Converting needs a sheet-dismiss hook = a component change, deliberately not rushed on the last beta. |
| Screen translate: the OCR progress dialog | EXEMPT | a non-cancelable modal progress (setCancelable(false) + a live progress bar); the house has no progress-sheet component. |
| Screen translate: the headless download consent | EXEMPT | the same latch-synchronized bridge pattern as BoltAuthenticator. |
| WebView-hosted page content | EXEMPT | not app UI (the standing exemption). |

## B. The behavior checks

- **Dismissal consistency**: every house sheet dismisses the same way
  (tap-outside / swipe-down / the Motion-scaled exit). The retired
  stock dialogs now match. The voice overlay's close() joins the
  Motion beat this round (P1).
- **Press feedback**: PressFx.attachTree rides every sheet body
  (including the converted forms — it is in showFormSheet/noticeSheet/
  choiceSheet by construction).
- **Motion**: the voice overlay's show/hide now rides the house beat
  (the P1 commit — enter 220 decel / exit 180 accel / the pill glide /
  the stagger settle). Every other sheet family already did.
- **The longpress no-anchor case (the log's lpSelection=3)**: NOT a
  corpse — verified at BrowserActivity ~:23650: `reason=no-anchor` is
  the HEALTHY fall-through when the anchor probe finds no text-bearing
  anchor: the code returns false and the WebView's native selection
  proceeds. The three occurrences are the owner's long-presses on
  z.ai landing on non-text regions (the probe returned null); nothing
  to fix. The count merely names the door taken.
- **Stock AlertDialog in ui/**: ZERO remain after this round (the
  sweep's static law). The remaining stock dialogs in util/ are the
  four EXEMPT sites above, each with its named reason.

## C. The static probe assertions (the beta115 probe's I section)

- I1: this file exists (the audit table).
- The ui/ stock-builder zero-law rides the probe (checked nightly by
  the era gates that pin the house builders).

*Audited 2027-01-01 by zai-A; the fixes above are in this round's
commits (P3); the exemptions are named with reasons.*
