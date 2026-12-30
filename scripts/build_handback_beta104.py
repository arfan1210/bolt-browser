#!/usr/bin/env python3
"""build_handback_beta104.py — appends the beta104 feature slices (anchor-
sliced verbatim from the LIVE files, never hand-typed) to HANDBACK.md.
Idempotent: an existing beta104 section is replaced. Fails if any anchor
cannot resolve, a slice is too small/unbounded or unsafe tokens appear."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rd(p):
    return open(os.path.join(ROOT, p), encoding="utf8", errors="replace").read()


def sl(src, start, end, label, max_bytes=6000):
    a = src.find(start)
    if a < 0:
        sys.exit("anchor missing (%s): %s" % (label, start[:60]))
    b = src.find(end, a + len(start))
    if b <= a:
        sys.exit("end anchor missing (%s): %s" % (label, end[:60]))
    out = src[a:b]
    if len(out.strip()) < 20 or len(out.encode("utf8")) > max_bytes:
        sys.exit("slice size bad (%s): %d" % (label, len(out.encode("utf8"))))
    if not out.endswith("\n"):
        out += "\n"
    return out


TAB = rd("app/src/main/java/com/bolt/browser/core/Tab.java")
BA = rd("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
TM = rd("app/src/main/java/com/bolt/browser/core/TabManager.java")
WK = rd("app/src/main/java/com/bolt/browser/util/Workspaces.kt")
WA = rd("app/src/main/java/com/bolt/browser/ui/WorkspacesActivity.kt")
MC = rd("app/src/main/java/com/bolt/browser/media/MediaControlService.java")
MANI = rd("app/src/main/AndroidManifest.xml")
APP = rd("app/src/main/java/com/bolt/browser/BoltApp.java")
TF = rd("app/src/test/java/com/bolt/browser/core/ContainerSeedTest.java")
WT = rd("app/src/test/java/com/bolt/browser/util/WorkspacesTabTest.java")

parts = []
parts.append("""
# HANDBACK — v1.4.37-beta104 (Round 4 HOTFIX 13: PERSISTENT CONTAINER IDENTITY + LEGACY RECLAIM + WORKSPACE HISTORY + ANDROID 12–14 COMPAT)

versionCode 251 / "1.4.37-beta104". Base: beta103 vc250.

## 1. A1/A2 — persistent container identity (Tab.java + BrowserActivity.java + TabManager.java)
""")
parts.append("```java\n" + sl(TAB,
    "    /** v1.4.37-beta104 (A1) — does slot [n] already have a persistent",
    "    /** v1.4.37-beta101 (P1) — allocate + persist a BRAND-NEW profile name for",
    "hasContainerProfile") + "```\n")
parts.append("```java\n" + sl(TAB,
    "        // v1.4.37-beta104 (A1/A2): resolve the tab's persistent profile name",
    "        if (profileId > 0 && !incognito && containerProfilesSupported(c)) {",
    "buildWebResolve") + "```\n")
parts.append("```java\n" + sl(BA,
    "            // v1.4.37-beta104 (A1): a slot WITH a persisted identity reattaches",
    "            // Always clear stale injection flags for this slot first.",
    "openContainerTabIdentity", 3000) + "```\n")
parts.append("```java\n" + sl(TM,
    '                    case "cpn": {',
    "                    default: jr.skipValue();",
    "tabManagerCpn", 1500) + "```\n")

parts.append("""
## 2. A3 — legacy bolt-container-* reclaim (Tab.java + BoltApp.java)
""")
parts.append("```java\n" + sl(TAB,
    "                // v1.4.37-beta104 (A3) — THE LEGACY RECLAIM: registered",
    "                }\n            }\n        } catch (Throwable ignored) {}",
    "legacyReclaim", 3000) + "```\n")
parts.append("```java\n" + sl(TAB,
    "    /** v1.4.37-beta104 (A3) — app-start sweep",
    "    /** v1.4.37-beta35 (P4/P8) — THE SCHEME-TRUTH RESOLVER",
    "sweepMethod", 1500) + "```\n")
parts.append("```java\n" + sl(APP,
    "            // v1.4.37-beta104 (A3) — reclaim abandoned container profiles",
    "            registerActivityLifecycleCallbacks(new ActivityLifecycleCallbacks() {",
    "boltAppSweep", 800) + "```\n")

parts.append("""
## 3. A4 — workspace back-history + cpn restore (Workspaces.kt + WorkspacesActivity.kt)
""")
parts.append("```kotlin\n" + sl(WK,
    "    /** v1.4.37-beta104 (A2/A4) — restore the tab's persistent container",
    "    /** the live GROUPS array, copied (the snapshot owns a stable record). */",
    "restoreTabIdentity", 2000) + "```\n")
parts.append("```kotlin\n" + sl(WA,
    '                if (o.has("pid")) { val pd = o.optInt("pid"); if (pd > 0) t.profileId = pd }',
    '                if (o.has("ca")) t.createdAt = o.optLong("ca")',
    "workspaceSwitchRestore", 600) + "```\n")

parts.append("""
## 4. C1–C13 — Android 12–14 compatibility (MediaControlService.java + manifest)
""")
parts.append("```xml\n" + sl(MANI,
    '    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_DATA_SYNC" />',
    '    <uses-permission android:name="android.permission.VIBRATE" />',
    "manifestExactAlarm", 700) + "```\n")
parts.append("```java\n" + sl(MC,
    "            androidx.core.content.ContextCompat.registerReceiver(this, screenRx, f,",
    "        } catch (Throwable ignored) {}",
    "screenReceiver", 900) + "```\n")
parts.append("```java\n" + sl(MC,
    "            // v1.4.37-beta104 (C6): explicit mediaPlayback type via",
    "        } catch (Throwable ignored) { }\n    }",
    "mediaForeground", 900) + "```\n")
parts.append("```java\n" + sl(MC,
    "            // v1.4.37-beta104 (C8): Android 12+ exact-alarm permission gate.",
    "        } catch (Throwable t) {",
    "exactAlarmGuard", 1400) + "```\n")
parts.append("```java\n" + sl(MC,
    "                androidx.core.content.ContextCompat.registerReceiver(this, noisy,",
    "                noisyRegistered = true;",
    "noisyReceiver", 700) + "```\n")

parts.append("""
## 5. Probes (ContainerSeedTest.java + WorkspacesTabTest.java)
""")
parts.append("```java\n" + sl(TF,
    "    /** v1.4.37-beta104 (A1) — a slot's persisted profile identity is stable",
    "    /** v1.4.37-beta102 (P2) — seedCopyArmed reflects the one-shot copy want",
    "beta104Tests", 5000) + "```\n")
parts.append("```java\n" + sl(WT,
    "    @Test\n    public void restoreTabIdentity_restoresHistAndContainerProfile()",
    "    // end beta104 workspace probes",
    "workspaceTest", 1500) + "```\n")

section = "".join(parts)
hb = rd("HANDBACK.md")
marker = "# HANDBACK — v1.4.37-beta104 ("
if marker in hb:
    hb = hb[:hb.index(marker)].rstrip() + "\n"
hb = hb.rstrip() + "\n\n" + section.strip() + "\n"
if "{S_" in section or "{trail}" in section:
    sys.exit("placeholder token in generated section")
# balanced code fences
if hb.count("```") % 2 != 0:
    sys.exit("unbalanced code fences in HANDBACK.md")
open(os.path.join(ROOT, "HANDBACK.md"), "w", encoding="utf8").write(hb)
print("HANDBACK beta104 section written: %d bytes total" % len(hb.encode("utf8")))
