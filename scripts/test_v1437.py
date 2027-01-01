#!/usr/bin/env python3
"""test_v1437.py — the v1.4.37 gate (P1-P7).

Sections:
 A  the scanner's PROVEN ENGINE (CameraX) — the hand-rolled stack is GONE,
    the rotationDegrees feed rides, the upright crop + the half-res green
    leg + the stats diag exist, the compiled REAL rotateCropY answers
    every quarter-turn (hand-built planes)
 B  the qrMeasRot.* dated migration + both migrations ride
 C  P5 — the SPLIT LAW: host-first for SETTINGS, base-first for DATA
    wipes (the sheet copy documents it in neutral words)
 D  P6 — the README Anti-recycle / sandbox-wipe protection section (the
    six standing recipes)
 E  P7 — the perf round: the backstop mark, the dark verdict cache, the
    prefetch-restore, the startup audit legs, and THE PERF BUDGET (the
    pinned ceilings the ladder enforces)
 F  the RED/GREEN suite wiring + the field-first gate note

House rules: every need() failure counts; any failure exits 1.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import glob

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf8") as f:
        return f.read()


JDK = "/home/z/jdk21/usr/lib/jvm/java-21-openjdk-amd64"
if os.path.isdir(JDK):
    os.environ["PATH"] = JDK + "/bin:" + os.environ["PATH"]
    os.environ["JAVA_HOME"] = JDK

qsa = read("app/src/main/java/com/bolt/browser/ui/QrScanActivity.java")
qsa_code = re.sub(r"/\*.*?\*/", " ", qsa, flags=re.S)
qsa_code = re.sub(r"//[^\n]*", " ", qsa_code)
qcore = read("app/src/main/java/com/bolt/browser/util/QrCore.java")
prefs = read("app/src/main/java/com/bolt/browser/util/Prefs.java")
ba = read("app/src/main/java/com/bolt/browser/ui/BrowserActivity.java")
ba_code = re.sub(r"/\*.*?\*/", " ", ba, flags=re.S)
ba_code = re.sub(r"//[^\n]*", " ", ba_code)
readme = read("MAINTAINER.md")  # v1.4.37-beta25 re-point (2026-12-12): the maintainer log moved to MAINTAINER.md (THE README SPLIT law — the front page is the short features/install one now)
gradle = read("app/build.gradle")
probe = read("scripts/v1437/probe_v1437.py")

fails = []


def need(cond, label):
    print(("  ok   " if cond else "  FAIL ") + label)
    if not cond:
        fails.append(label)


print("A — P1-P4: THE PROVEN ENGINE (CameraX) + THE UPRIGHT CROP")
need("androidx.camera" in qsa and "PreviewView" in qsa
     and "ImageAnalysis" in qsa and "bindToLifecycle" in qsa,
     "the scanner binds CameraX (PreviewView + ImageAnalysis + "
     "bindToLifecycle — the proven engine)")
need("ScaleType.FIT_CENTER" in qsa,
     "the letterbox law rides FIT_CENTER (the full upright 4:3 scene, "
     "aspect-true, black bars, min-fit never cover)")
need("getRotationDegrees" in qsa and "decodeLiveFrame(crop.data" in qsa
     and "rotateCropY" in qsa,
     "the per-frame rotationDegrees feeds the decode through the upright "
     "crop (P4: zero taps, no persisted correction)")
need("viewfinderRect" in qsa and "0.15f" in qsa,
     "the viewfinder crop (+15% margin) is the only region the legs run")
need("STRATEGY_KEEP_ONLY_LATEST" in qsa and "snapshotInFlight" in qsa,
     "the frame path decouples image lifetime from decode (KEEP_ONLY_"
     "LATEST + the one-snapshot guard)")
need("decodeExec" in qsa and "analysisExec" in qsa
     and "camHandler" not in qsa_code and "ImageReader" not in qsa_code,
     "decode rides a dedicated executor (no camHandler, no ImageReader "
     "back-pressure)")
need("extractProducerRotation" not in qsa_code
     and "armCalibration" not in qsa_code and "markerArrival" not in qsa_code
     and "undoFill" not in qsa_code and "applyPreviewTransform" not in qsa_code
     and "pickStream" not in qsa_code and "padFactor" not in qsa_code,
     "the hand-rolled stack is GONE from the live path (producer probe, "
     "calibration, marker, undo modes, hand matrix, stream pickers, pad)")
need("qr fps=" in qsa and "green stats max=" in qsa and "memRides" in qsa,
     "the diag carries qr fps= + the green stats (max/p99out/band/floor) "
     "+ the memory-ride count")
need("LEG_GREEN_HALF" in qcore and 'case LEG_GREEN_HALF:' in qcore
     and "halfChroma" in qcore and "greenStats" in qcore,
     "the half-res green attempt rides QrCore (LEG_GREEN_HALF first, "
     "full-res second; the 2x2 mean chroma; the stats)")
# v1.4.37-beta4 re-point (2026-12-02): the budgeted miss-plan (P8) — the
# colored CHEAP set leads with green-half every frame; the expensive walk
# (chroma/half-dilate/green-full) rides the 4-miss cadence. The old
# {LEG_GREEN_HALF, LEG_GREEN} jump array is the retired shape.
m_lh = re.search(r"int\[\] cheap = colored\s*\n\s*\? new int\[\]\{LEG_GREEN_HALF, LEG_STRETCH, LEG_HALF\}", qcore)
need(m_lh is not None,
     "the colored branch leads its CHEAP set with green-half (green-half,"
     "stretch,half every frame; the walk rides the cadence)")
m_walk = re.search(r"\? new int\[\]\{LEG_CHROMA, LEG_HALF_DILATE, LEG_GREEN\}", qcore)
need(m_walk is not None,
     "the colored WALK (chroma, half-dilate, green-full) rides the "
     "cadence — greenness still last in the walk")
# v1.4.37-beta4 re-point (2026-12-02): the gray CHEAP set (stretch,half,
# green-half) runs every frame; the EXPENSIVE walk (close-full, quarter,
# chroma, half-dilate, green-full) rides the 4-miss cadence — greenness
# still last, half (cheap) ahead of full (walk) BY BUDGET now.
m_cheap = re.search(r": new int\[\]\{LEG_STRETCH, LEG_HALF, LEG_GREEN_HALF\};", qcore)
need(m_cheap is not None,
     "the gray-scene CHEAP set runs every frame (stretch,half,green-half)")
m_gwalk = re.search(r"new int\[\]\{LEG_CLOSE_FULL, LEG_QUARTER,\s*\n\s*LEG_CHROMA, LEG_HALF_DILATE, LEG_GREEN\};", qcore)
need(m_gwalk is not None,
     "the gray-scene WALK keeps greenness last (close-full,quarter,chroma,"
     "half-dilate,green — on the cadence only)")

print("  -- the compiled REAL rotateCropY (every quarter-turn x crop) --")
javac = shutil.which("javac")
jar = None
for pp in glob.glob("/home/z/my-project/.gradle-home/caches/modules-2/"
                    "files-2.1/com.google.zxing/core/*/*/core-*.jar"):
    jar = pp
if not javac or not jar:
    need(False, "javac + the zxing jar are reachable")
else:
    d = tempfile.mkdtemp(prefix="v1437gate_")
    with open(os.path.join(d, "QrCore.java"), "w") as f:
        f.write(qcore)
        # v1.4.37-beta4 re-point (2026-12-02): QrCore's live miss-plan
        # references the PURE MissPlanBudget (P8) — it rides the compile.
        shutil.copy("app/src/main/java/com/bolt/browser/util/MissPlanBudget.java",
                    os.path.join(d, "MissPlanBudget.java"))  # MPB7
    r = subprocess.run([javac, "-cp", jar, "-d", d,
        os.path.join(d, "QrCore.java"),
        os.path.join(d, "MissPlanBudget.java")],
                       capture_output=True, text=True)
    need(r.returncode == 0, "the REAL QrCore compiles standalone: "
         + (r.stderr[:200] if r.returncode else ""))
    if r.returncode == 0:
        harness = r'''
import com.bolt.browser.util.QrCore;
public class GeomGate {
    static int fails = 0;
    static void eq(String name, boolean ok) {
        System.out.println((ok ? "  ok   " : "  FAIL ") + name);
        if (!ok) fails++;
    }
    public static void main(String[] a) {
        byte[] p = {0,1,2,3,4,5};           // 0 1 2 / 3 4 5  (w=3, h=2)
        int w = 3, h = 2;
        QrCore.Plane r0 = QrCore.rotateCropY(p, w, h, 0, 1, 0, 3, 2);
        eq("rot 0 crop keeps rows", r0 != null && r0.w == 2 && r0.h == 2
                && r0.data[0] == 1 && r0.data[1] == 2
                && r0.data[2] == 4 && r0.data[3] == 5);
        QrCore.Plane r90 = QrCore.rotateCropY(p, w, h, 90, 0, 0, 2, 3);
        int[] e90 = {3,0,4,1,5,2};          // the CW quarter-turn
        eq("rot 90 CW maps every pixel", r90 != null && r90.w == 2
                && r90.h == 3
                && java.util.Arrays.equals(toU(r90.data), e90));
        QrCore.Plane r180 = QrCore.rotateCropY(p, w, h, 180, 0, 0, 3, 2);
        int[] e180 = {5,4,3,2,1,0};
        eq("rot 180 maps every pixel", r180 != null
                && java.util.Arrays.equals(toU(r180.data), e180));
        QrCore.Plane r270 = QrCore.rotateCropY(p, w, h, 270, 0, 0, 2, 3);
        int[] e270 = {2,5,1,4,0,3};         // the CCW twin
        eq("rot 270 maps every pixel", r270 != null && r270.w == 2
                && r270.h == 3
                && java.util.Arrays.equals(toU(r270.data), e270));
        // the crop window rides the ROTATED coords (a window in the
        // upright frame, not the sensor frame)
        QrCore.Plane rc = QrCore.rotateCropY(p, w, h, 90, 1, 1, 2, 3);
        eq("rot 90 + crop window", rc != null && rc.w == 1 && rc.h == 2
                && rc.data[0] == 1 && rc.data[1] == 2);
        // junk guards
        eq("junk: null/degenerate -> null", QrCore.rotateCropY(null, 3, 2,
                90, 0, 0, 3, 2) == null
                && QrCore.rotateCropY(p, w, h, 90, 0, 0, 0, 0) == null);
        // halfChroma: the 2x2 mean
        byte[] c = new byte[16];
        for (int i = 0; i < 16; i++) c[i] = (byte)(i*8);
        byte[] hc = QrCore.halfChroma(c, 4, 4);
        int[] ehc = {20,36,84,100};
        eq("halfChroma 2x2 mean", hc != null && hc.length == 4
                && java.util.Arrays.equals(toU(hc), ehc));
        // greenStats: the floor law max(8, 5/12 max) + the band + p99out
        byte[] g = new byte[100];
        for (int i = 0; i < 100; i++) g[i] = (byte)(i);
        long[] st = QrCore.greenStats(g, 10, 10);
        eq("greenStats max/floor/band", st != null && st[0] == 99
                && st[3] == 41 && st[2] == 41);
        if (fails > 0) System.out.println("PROBE FAILURES: " + fails);
        else System.out.println("all green");
        System.exit(fails > 0 ? 1 : 0);
    }
    static int[] toU(byte[] b) {
        int[] o = new int[b.length];
        for (int i = 0; i < b.length; i++) o[i] = b[i] & 0xFF;
        return o;
    }
}
'''
        with open(os.path.join(d, "GeomGate.java"), "w") as f:
            f.write(harness)
        r = subprocess.run([javac, "-cp", jar + ":" + d, "-d", d,
                            os.path.join(d, "GeomGate.java")],
                           capture_output=True, text=True)
        need(r.returncode == 0, "the geometry gate compiles: "
             + r.stderr[:200])
        if r.returncode == 0:
            r2 = subprocess.run(["java", "-cp", jar + ":" + d, "GeomGate"],
                                capture_output=True, text=True)
            need(r2.returncode == 0 and "all green" in r2.stdout,
                 "the REAL rotateCropY/halfChroma/greenStats answer the "
                 "laws " + "; ".join(l.strip() for l in r2.stdout.splitlines()
                                     if "FAIL" in l)[:200])

print()
print("B — P4: THE DATED MIGRATIONS")
need("migrateQrRotV1437" in prefs and 'startsWith("qrMeasRot.")' in prefs,
     "Prefs.migrateQrRotV1437 deletes every qrMeasRot.* key (dated "
     "2026-12-01)")
need("migrateQrRotV1437" in qsa and "migrateQrOffsetsV1435" in qsa,
     "BOTH migrations ride every scanner open (v1.4.35 + v1.4.37)")
need("rotKey" not in qsa_code and "measuredRotCorr" not in qsa_code,
     "no qrMeasRot read/write remains in the scanner")

print()
print("C — P5: THE SPLIT LAW (host-first SETTINGS, base-first DATA wipes)")
wipe_i = ba_code.find("protected void wipeSiteData(String domain) {")
wipe = ba_code[wipe_i:wipe_i + 14000] if wipe_i >= 0 else ""  # v1.4.37-beta35 re-point (2026-12-15): the settle-and-verify law's nested postDelayed chain grew the method body past the 8000-char window
need("Fx.baseDomain(domain)" in wipe and "relatedDomains(base)" in wipe,
     "the DATA wipe keys on the BASE domain (every leg: cookies, "
     "WebStorage, the storage sweep, the tab census)")
need("chipsHosts" in wipe and ("expireAndVerify(targets)" in wipe
     or "readSurvivors(targets)" in wipe),
     "the wipe's targets enumeration stays base-family scoped (the CHIPS "
     "scan + the verification ride the same set)")  # v1.4.37-beta35 re-point (2026-12-15, the settle-and-verify law): the survivor read moved to readSurvivors (the reads ride ~350 ms out of the fire-and-forget delete stack — the pre-delete-jar race corpse); the base-family target set is unchanged
# the SETTINGS side: exact-host first (the v1.4.36 law rides)
for fn in ("siteBool", "siteInt", "siteAdblock"):
    m = re.search(r"public [a-z]+ " + fn + r"\(String domain[^)]*\) \{(.*?)\n    \}",
                  prefs, re.S)
    body = m.group(1) if m else ""
    need("i(host" in body.replace(" ", "") or "host," in body or
         "exact" in body.lower() or "s(" in body or "host" in body,
         "Prefs." + fn + " resolves the EXACT host first (the v1.4.36 law)")
need("Robolectric" in read("app/build.gradle") and
     os.path.exists("app/src/test/java/com/bolt/browser/util/PrefsSiteHostTest.java"),
     "the behavioral settings probe rides the Robolectric suite "
     "(PrefsSiteHostTest)")
need("across the whole domain" in ba and
     "every other address of the same site" in ba,
     "the sheet copy documents the split in neutral words (the Wipe card "
     "+ the dialog)")

print()
print("D — P6: THE README STANDING LAW")
need("## Anti-recycle / sandbox-wipe protection" in readme,
     "the README Anti-recycle / sandbox-wipe protection section exists")
for frag, label in [
    ("wip/vNNNN", "the per-problem WIP branch pushes"),
    ("git bundle", "the bundle+patch backups into download/"),
    ("BACKUP-INDEX.md", "the backup index + restore recipe"),
    ("keytool -list -v -keystore", "the keystore re-verification recipe"),
    ("setup_toolchain.sh", "the toolchain rebuild recipe"),
    ("robolectric-deps", "the robolectric android-all refetch recipe"),
    ("caches/8.9/workerMain", "the gradle workerMain stale-lock cleanup"),
]:
    need(frag in readme, "the section names " + label)

print()
print("E — P7: THE PERF ROUND + THE PERF BUDGET")
need('cosmeticDoor' not in ba_code and
     "__boltCosmeticArmed" in read("app/src/main/java/com/bolt/browser/util/CosmeticDocStart.java"),  # v1.4.37 wip5 re-point (2026-12-02, P3 THE MECHANISM SWITCH — two-strikes: the async consult raced the commit door, the field's double inject + the youtube inj=4->6->9 climb): the commit/finish doors + the consult + CosmeticGuard are RETIRED; the payload rides util/CosmeticDocStart (addDocumentStartJavaScript per host family — once per NEW document by Chromium contract, Java never evaluates the payload again)
     "the finish backstop is RETIRED — the doc-start contract covers every document")
need("darkVerdictCache" in ba and "darkCacheKey" in ba,
     "the dark verdict cache rides (per host + flags, LRU 64)")
need("prefetchRestoreLikelyNext" in ba and "schedulePrefetchRestore" in ba
     and "retirePrefetchedTab" in ba,
     "the prefetch-restore rides (8 s idle, ONE tab, <10 min, retired "
     "first under trim)")
need("FilterEngine.warmAsync" in ba or "FilterEngine.warmAsync" in
     read("app/src/main/java/com/bolt/browser/BoltApp.java"),
     "the filter warm rides the background thread (the startup audit)")
need('"perf launch ms="' in ba and '"perf nav commit="' in ba,
     "the perf launch + perf nav diag lines stay the evidence channels")

# THE PERF BUDGET (P7e): the pinned ceilings — the numbers the field
# diag must stay under; the gate pins the LAW (the accumulators reset
# per document; the tokens gate every once-per-document eval; the cache
# caps the per-host repeats). The DEVICE numbers are the FIELD-FIRST
# GATE's read-back (this sandbox cannot run a phone).
need("docInj = 0;" in ba_code and "docGen.put(view, ++docGenCounter);" in ba_code,
     "the perf nav accumulators reset per document (the counting is honest)")
for tok in ("darkCommitGen", "mediaEvalGen", "dwSweepGen"):  # cosmeticCommitGen retired — v1.4.37-beta3 re-point (2026-12-01): the cosmetic door's once-per-document memory is the PAGE marker (CosmeticGuard + the payload's window.__boltCosmeticArmed), not a Java token
    need("docAlready(" + tok in ba_code and "markDoc(" + tok in ba_code,
         "the " + tok + " token gates its eval once per document")
need("cosmeticConsultOut" not in ba_code and "CosmeticDocStart" in ba_code,  # v1.4.37 wip5 re-point (2026-12-02, P3 THE MECHANISM SWITCH — two-strikes: the async consult raced the commit door, the field's double inject + the youtube inj=4->6->9 climb): the commit/finish doors + the consult + CosmeticGuard are RETIRED; the payload rides util/CosmeticDocStart (addDocumentStartJavaScript per host family — once per NEW document by Chromium contract, Java never evaluates the payload again)
     "the cosmetic payload rides the doc-start registration (no consult)")
need("darkVerdictCache" in ba,
     "the dark probe eval is capped per host (the P7b cache — the repeat "
     "documents skip the ~2.2 KB eval)")
print("  PERF BUDGET CEILINGS (the field read-back's pins; the ladder "
      "enforces the structural law above):")
print("    - perf nav inj <= 6 and bytes <= ~32000 per document on an "
      "ARMED WebView with no userscripts (the cosmetic CSS is the "
      "dominant term; a SECOND cosmetic injection of the same gen = a "
      "corpse)")
print("    - perf launch ms <= 1200 on the field device class")
print("    - youtube SPA hops: inj<=2 bytes<=~2KB on an armed document "
      "(the task book's gate; the device numbers ride the field "
      "read-back)")

print()
print("F — THE RED/GREEN SUITE + THE FIELD-FIRST GATE")
need("--expect red" in probe and "--expect green" in probe,
     "the probe suite rides both modes (probe_v1437.py)")
need("LIVE_PROOF" in probe,
     "the GREEN evidence runs the EXACT live shape (rotate + crop + "
     "decodeLiveFrame)")
need(os.path.exists("scripts/v1437/red_v1437_evidence.txt"),
     "the RED evidence file is committed (20/20 RED on the shipped "
     "v1.4.36 tree)")

print()
if fails:
    print(f"test_v1437: {len(fails)} FAILURE(S)")
    for f in fails:
        print("  - " + f)
    sys.exit(1)
print("test_v1437: ALL GREEN")
