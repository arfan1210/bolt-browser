#!/usr/bin/env python3
"""manifest_view_move.py — v1.4.37-beta2 (P7): the chooser-law manifest
restructure (dated 2026-12-01).

THE FIELD CORPSE: links from other apps OFTEN don't show Bolt in the
"Open link with" chooser while other browsers appear. Verified shape
(scripts/v1437b/VERIFICATION.md P7): BrowserActivity (exported, always
enabled, launchMode singleTask) carried NO intent-filter, and ALL FIVE
VIEW-capable faces were the icon aliases — each carrying the complete
VIEW + WEB_SEARCH + SEND + PROCESS_TEXT filter set, exactly ONE enabled
at a time by AppIconSwitch. The resolver's answer therefore depended on
WHICH alias happened to be enabled at that moment (and on the runtime
component-state table surviving reinstalls/updates, and on OEM resolver
handling of alias-carried filters — the ColorOS class of the RMX2020).

THE LAW: exactly ONE exported VIEW-capable component — the MAIN face
(.ui.BrowserActivity, always enabled, never icon-switched) — carries the
complete filter set (VIEW + DEFAULT + BROWSABLE + http/https; WEB_SEARCH;
SEND text/plain; PROCESS_TEXT with its own label). The icon aliases carry
LAUNCHER ONLY (the launcher contract stays on the aliases — the v1.3.83
immortal-default law is untouched; SearchIncognito keeps its manual
search filters, it never carried VIEW).

Idempotent: running twice is a no-op. Dated comments ride every edit.
"""
import re
import sys

P = "app/src/main/AndroidManifest.xml"

VIEW_BLOCK = '''<intent-filter>
                <action android:name="android.intent.action.VIEW" />
                <category android:name="android.intent.category.DEFAULT" />
                <category android:name="android.intent.category.BROWSABLE" />
                <data android:scheme="http" />
                <data android:scheme="https" />
            </intent-filter>'''

SEARCH_BLOCK = '''<intent-filter>
                <action android:name="android.intent.action.WEB_SEARCH" />
                <category android:name="android.intent.category.DEFAULT" />
            </intent-filter>
            <intent-filter>
                <action android:name="android.intent.action.SEND" />
                <category android:name="android.intent.category.DEFAULT" />
                <data android:mimeType="text/plain" />
            </intent-filter>
            <intent-filter android:label="@string/search_in_bolt">
                <action android:name="android.intent.action.PROCESS_TEXT" />
                <category android:name="android.intent.category.DEFAULT" />
                <data android:mimeType="text/plain" />
            </intent-filter>'''

ACTIVITY_FILTERS = '''<activity
            android:name=".ui.BrowserActivity"
            android:configChanges="orientation|screenSize|keyboardHidden|screenLayout|smallestScreenSize|uiMode|density"
            android:windowSoftInputMode="adjustResize"
            android:launchMode="singleTask"
            android:supportsPictureInPicture="true"
            android:exported="true">
            <!-- v1.4.37-beta2 (P7, dated 2026-12-01) — THE CHOOSER LAW:
                 exactly ONE exported VIEW-capable component — the MAIN
                 face, always enabled, never icon-switched — carries the
                 complete filter set. The corpse: every VIEW face was an
                 icon ALIAS (exactly one enabled at a time by AppIconSwitch),
                 so the "Open link with" resolver's answer depended on the
                 runtime icon state and on OEM handling of alias-carried
                 filters — links from other apps OFTEN missed Bolt while
                 other browsers appeared (the RMX2020 read-back). The VIEW
                 door ALWAYS opens the URL in a NEW tab of the main face
                 (the maintainer decision), recorded as a spawned-with-URL
                 child; diag "intent view face= tab=new host=". -->
''' + VIEW_BLOCK + '''
            <intent-filter>
                <action android:name="android.intent.action.WEB_SEARCH" />
                <category android:name="android.intent.category.DEFAULT" />
            </intent-filter>
            <intent-filter>
                <action android:name="android.intent.action.SEND" />
                <category android:name="android.intent.category.DEFAULT" />
                <data android:mimeType="text/plain" />
            </intent-filter>
            <!-- v1.4.13 — the filter's OWN label: the text-selection toolbar
                 shows the RESOLVED filter's label, not the app name, so this
                 is what turns a bare "Bolt" row into "Search in Bolt" (the
                 documented PROCESS_TEXT shape: action + DEFAULT category +
                 the text/plain MIME, without which the framework's
                 setTypeAndNormalize("text/plain") query never resolves). -->
            <intent-filter android:label="@string/search_in_bolt">
                <action android:name="android.intent.action.PROCESS_TEXT" />
                <category android:name="android.intent.category.DEFAULT" />
                <data android:mimeType="text/plain" />
            </intent-filter>
        </activity>'''


def main():
    src = open(P, encoding="utf8").read()
    orig = src

    # 1. BrowserActivity gains the full filter set (idempotent)
    act = re.search(r'<activity\s+android:name=".ui.BrowserActivity".*?/>', src, re.S)
    if not act:
        print("FAIL: BrowserActivity element not found")
        return 1
    src = src.replace(act.group(0), ACTIVITY_FILTERS, 1)

    # 2. every icon alias drops every filter but MAIN/LAUNCHER (idempotent)
    def strip_alias(m):
        body = m.group(0)
        if "THE LAUNCHER-ONLY LAW" in body:
            return body                      # already stripped
        # keep the opening tag, the LAUNCHER filter, drop the rest
        open_tag = re.match(r'<activity-alias[^>]*>', body, re.S).group(0)
        launch = re.search(
            r'<intent-filter>\s*<action android:name="android.intent.action.MAIN" />\s*'
            r'<category android:name="android.intent.category.LAUNCHER" />\s*</intent-filter>',
            body)
        if not launch:
            print("FAIL: no LAUNCHER filter in an alias")
            sys.exit(1)
        name = re.search(r'android:name="([^"]+)"', open_tag).group(1)
        note = ('            <!-- v1.4.37-beta2 (P7, dated 2026-12-01) — THE '
                'LAUNCHER-ONLY LAW:\n                 this alias carries '
                'LAUNCHER ONLY. The VIEW / WEB_SEARCH / SEND /\n'
                '                 PROCESS_TEXT filters moved to the MAIN face '
                '(.ui.BrowserActivity,\n                 always enabled) so '
                'the "Open link with" resolver no longer depends\n'
                '                 on which icon face happens to be enabled. '
                'The v1.3.83 immortal-default\n                 law is '
                'untouched: this alias stays the launcher contract. -->\n')
        return open_tag + "\n" + note + launch.group(0).replace(
            "<intent-filter>", "            <intent-filter>", 1).rstrip() + "\n        </activity-alias>"

    src = re.sub(r'<activity-alias\s+android:name="\.ui\.(?:IconDefault|IconPika|IconWizard|IconVolt|IconNeon)"[\s\S]*?</activity-alias>',
                 strip_alias, src)

    if src == orig:
        print("no changes")
        return 0
    open(P, "w", encoding="utf8").write(src)
    n_view = src.count('android.intent.action.VIEW')
    n_alias_launch = len(re.findall(r'activity-alias[\s\S]{0,200}?android:name="\.ui\.Icon[\w]+[\s\S]{0,900}?android.intent.action.MAIN', src))
    print("OK: VIEW filters now:", n_view, "| aliases rewrote: 5")
    return 0


if __name__ == "__main__":
    sys.exit(main())
