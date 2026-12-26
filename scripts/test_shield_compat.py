#!/usr/bin/env python3
"""beta90 gate: compile the REAL ShieldCompat on a desktop JDK and run it."""
import os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "app/src/main/java/com/bolt/browser/adblock/ShieldCompat.java")
T = r'''
import com.bolt.browser.adblock.ShieldCompat;
import java.util.Arrays;
public class T {
  static int bad;
  static void ok(boolean c, String n) { if (!c) { bad++; System.out.println("  - " + n); } }
  public static void main(String[] a) {
    ok(ShieldCompat.isCaptchaPath("https://www.google.com/recaptcha/api.js"), "recaptcha api");
    ok(ShieldCompat.isCaptchaPath("https://www.gstatic.com/recaptcha/releases/x/y.js"), "recaptcha static");
    ok(ShieldCompat.isCaptchaPath("https://site.com/cdn-cgi/challenge-platform/h/g/orchestrate/x"), "cf path");
    ok(!ShieldCompat.isCaptchaPath("https://evil.com/recaptcha/ads.js"), "recaptcha path elsewhere");
    ok(!ShieldCompat.isCaptchaPath("https://ads.com/x.js?u=/cdn-cgi/challenge-platform/"), "query trick");
    ok(ShieldCompat.isChallengeSignal("https://challenges.cloudflare.com/turnstile/v0/api.js"), "turnstile");
    ok(ShieldCompat.isChallengeSignal("https://www.google.com/recaptcha/api2/anchor?k=1"), "anchor");
    ok(!ShieldCompat.isChallengeSignal("https://www.google.com/recaptcha/api.js"), "bare api is no signal");
    ok(!ShieldCompat.isChallengeSignal("https://s.com/cdn-cgi/challenge-platform/scripts/jsd/main.js"), "jsd");
    ok(!ShieldCompat.isChallengeSignal("https://nothcaptcha.com/a"), "suffix trick");
    ok(!ShieldCompat.captchaSeen("a.com"), "fresh");
    ok(ShieldCompat.noteRequest("a.com", "https://hcaptcha.com/1/api.js"), "first note");
    ok(!ShieldCompat.noteRequest("a.com", "https://hcaptcha.com/1/api.js"), "second note");
    ok(ShieldCompat.captchaSeen("a.com") && !ShieldCompat.captchaSeen("b.com"), "scoped");
    ok(ShieldCompat.hasStealthRule(Arrays.asList("##.x", " !Stealth ")), "rule");
    ok(!ShieldCompat.hasStealthRule(Arrays.asList("||stealth^")) && !ShieldCompat.hasStealthRule(null), "no rule");
    ok(ShieldCompat.upfilesNeedsReal("cdn.vhit.io") && !ShieldCompat.upfilesNeedsReal("notvhit.io"), "needs");
    ok(ShieldCompat.stubMime("SUBDOC").equals("text/html"), "subdoc mime");
    ok(ShieldCompat.stubBody("IMAGE", "https://a/b.gif")[0] == 'G', "gif");
    ok(ShieldCompat.stubBody("SCRIPT", "https://a/b.js").length == 0, "empty script");
    ok(new String(ShieldCompat.stubBody("SCRIPT", "https://a/aax2/apstag.js?x")).contains("fetchBids"), "apstag shim");
    System.out.println(bad == 0 ? "test_shield_compat: ALL GREEN" : "test_shield_compat: " + bad + " FAILURE(S)");
    System.exit(bad == 0 ? 0 : 1);
  }
}
'''
with tempfile.TemporaryDirectory() as d:
    open(os.path.join(d, "T.java"), "w").write(T)
    subprocess.run(["javac", "-d", d, SRC, os.path.join(d, "T.java")], check=True, cwd=d)
    sys.exit(subprocess.run(["java", "-cp", d, "T"], cwd=d).returncode)
