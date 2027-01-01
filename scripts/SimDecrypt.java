import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import javax.crypto.spec.PBEKeySpec;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;
import java.util.TimeZone;
import javax.crypto.Cipher;
import javax.crypto.SecretKeyFactory;
import javax.crypto.spec.IvParameterSpec;
import javax.crypto.spec.SecretKeySpec;

/** SimDecrypt — v1.4.37-beta95 (Round 4 hotfix 4) probe: THE FAITHFUL
 *  DECRYPT-COPY's two laws, transcribed from core/CookieDb — the decrypt
 *  (tag "v10", PBKDF2-HMAC-SHA1(1, "peanuts", "saltysalt"), AES-128-CBC,
 *  IV = 16 spaces, PKCS padding, the v24 SHA256(host_key) prefix verified
 *  on the RAW bytes then skipped) and the Set-Cookie line built from the
 *  columns (Path / Domain / Secure / HttpOnly / SameSite / Expires).
 *  The probe ENCRYPTS with the same constants, then proves the round trip
 *  and every refusal (a wrong key, a mismatched host, a missing tag).
 *  (The REAL code runs under Robolectric — CookieDbTest; this Sim is the
 *  ladder's own compile-and-run instrument.) Fixtures ride the example
 *  family + the fixed readback hosts only (the privacy law). */
public class SimDecrypt {
    static int fails = 0;
    static void need(boolean ok, String what) {
        if (!ok) { fails++; System.out.println("  FAIL: " + what); }
        else System.out.println("  ok:   " + what);
    }

    static final byte[] V10_KEY = {(byte) 0xfd, 0x62, 0x1f, (byte) 0xe5, (byte) 0xa2,
            (byte) 0xb4, 0x02, 0x53, (byte) 0x9d, (byte) 0xfa, 0x14, 0x7c, (byte) 0xa9,
            0x27, 0x27, 0x78};
    static final byte[] EMPTY_KEY = {(byte) 0xd0, (byte) 0xd0, (byte) 0xec, (byte) 0x9c,
            0x7d, 0x77, (byte) 0xd4, 0x3a, (byte) 0xc5, 0x41, (byte) 0x87, (byte) 0xfa,
            0x48, 0x18, (byte) 0xd1, 0x7f};
    static final byte[] IV = new byte[16];
    static { for (int i = 0; i < 16; i++) IV[i] = 0x20; }

    static byte[] pbkdf2(String password) throws Exception {
        PBEKeySpec spec = new PBEKeySpec(password.toCharArray(),
                "saltysalt".getBytes(StandardCharsets.UTF_8), 1, 128);
        return SecretKeyFactory.getInstance("PBKDF2WithHmacSHA1").generateSecret(spec).getEncoded();
    }

    /** the ENCRYPT side (the test's own; never in the product) */
    static byte[] seal(byte[] key, byte[] plain) throws Exception {
        int pad = 16 - plain.length % 16;
        byte[] padded = new byte[plain.length + pad];
        System.arraycopy(plain, 0, padded, 0, plain.length);
        for (int i = plain.length; i < padded.length; i++) padded[i] = (byte) pad;
        Cipher c = Cipher.getInstance("AES/CBC/NoPadding");
        c.init(Cipher.ENCRYPT_MODE, new SecretKeySpec(key, "AES"), new IvParameterSpec(IV));
        byte[] enc = c.doFinal(padded);
        byte[] out = new byte[3 + enc.length];
        out[0] = 'v'; out[1] = '1'; out[2] = '0';
        System.arraycopy(enc, 0, out, 3, enc.length);
        return out;
    }

    /** CookieDb.decryptWith, transcribed */
    static byte[] decryptWith(byte[] key, byte[] enc) throws Exception {
        if (enc.length == 0 || enc.length % 16 != 0) return null;
        Cipher cipher = Cipher.getInstance("AES/CBC/NoPadding");
        cipher.init(Cipher.DECRYPT_MODE, new SecretKeySpec(key, "AES"), new IvParameterSpec(IV));
        byte[] plain = cipher.doFinal(enc);
        int pad = plain.length > 0 ? plain[plain.length - 1] & 0xff : 0;
        if (pad < 1 || pad > 16 || pad > plain.length) return null;
        for (int i = plain.length - pad; i < plain.length; i++) {
            if ((plain[i] & 0xff) != pad) return null;
        }
        byte[] body = new byte[plain.length - pad];
        System.arraycopy(plain, 0, body, 0, body.length);
        return body;
    }

    /** CookieDb.verified, transcribed */
    static String verified(byte[] plain, String hostKey, int dbver) throws Exception {
        if (plain == null) return null;
        int off = 0;
        if (dbver >= 24 && hostKey != null) {
            if (plain.length < 32) return null;
            byte[] hash = MessageDigest.getInstance("SHA-256").digest(hostKey.getBytes(StandardCharsets.UTF_8));
            for (int i = 0; i < 32; i++) if (plain[i] != hash[i]) return null;
            off = 32;
        }
        return new String(plain, off, plain.length - off, StandardCharsets.UTF_8);
    }

    /** CookieDb.decryptValue, transcribed */
    static String decryptValue(byte[] enc, String hostKey, int dbver) throws Exception {
        if (enc.length < 3 || enc[0] != 'v' || enc[1] != '1' || enc[2] != '0') return null;
        byte[] body = new byte[enc.length - 3];
        System.arraycopy(enc, 3, body, 0, body.length);
        byte[] plain = decryptWith(V10_KEY, body);
        if (plain == null || verified(plain, hostKey, dbver) == null) {
            plain = decryptWith(EMPTY_KEY, body);   // upstream's empty-password fallback
        }
        return verified(plain, hostKey, dbver);
    }

    /** CookieDb.setCookieLine, transcribed (the attrs of one row) */
    static String line(String host, String name, String value, String path, int secure,
                       int httponly, int samesite, int hasExpires, long expiresUtc) {
        StringBuilder sb = new StringBuilder(name).append('=').append(value);
        sb.append("; Path=").append(path == null || path.isEmpty() ? "/" : path);
        if (host.startsWith(".")) sb.append("; Domain=").append(host);
        boolean sec = secure != 0;
        if (sec) sb.append("; Secure");
        if (httponly != 0) sb.append("; HttpOnly");
        if (samesite == 1) sb.append("; SameSite=Lax");
        else if (samesite == 2) sb.append("; SameSite=Strict");
        else if (samesite == 0 && sec) sb.append("; SameSite=None");
        if (hasExpires != 0 && expiresUtc > 0) {
            SimpleDateFormat f = new SimpleDateFormat("EEE, dd MMM yyyy HH:mm:ss 'GMT'", Locale.US);
            f.setTimeZone(TimeZone.getTimeZone("GMT"));
            sb.append("; Expires=").append(f.format(new Date(expiresUtc / 1000 - 11644473600000L)));
        }
        return sb.toString();
    }

    public static void main(String[] args) throws Exception {
        System.out.println("A. THE KEY (upstream posix_key_provider.cc's literal bytes)");
        byte[] k = pbkdf2("peanuts");
        boolean same = k.length == 16;
        for (int i = 0; i < 16 && same; i++) same = k[i] == V10_KEY[i];
        need(same, "PBKDF2-HMAC-SHA1(1, 'peanuts', 'saltysalt') = fd621fe5a2b402539dfa147ca9272778");

        System.out.println("B. THE ROUND TRIP (a v10 blob -> the original value)");
        String host = ".google.com";
        String value = "SID=s3cr3t-\u00e9-value";
        byte[] h = MessageDigest.getInstance("SHA-256").digest(host.getBytes(StandardCharsets.UTF_8));
        byte[] v = value.getBytes(StandardCharsets.UTF_8);
        byte[] plain = new byte[h.length + v.length];
        System.arraycopy(h, 0, plain, 0, h.length);
        System.arraycopy(v, 0, plain, h.length, v.length);
        byte[] blob = seal(V10_KEY, plain);
        need("v10".equals(new String(blob, 0, 3, StandardCharsets.US_ASCII)), "the blob carries the v10 tag");
        String got = decryptValue(blob, host, 24);
        need(value.equals(got), "v24: the SHA256(host) prefix is verified then skipped -> the original value");
        need(decryptValue(blob, "accounts.google.com", 24) == null,
                "a MISMATCHED host answers null (the key check on the raw bytes)");
        byte[] old = seal(V10_KEY, v);
        need(value.equals(decryptValue(old, host, 23)), "a pre-24 blob (no prefix) decrypts on a v23 db");
        byte[] wrong = seal(new byte[16], plain);
        need(decryptValue(wrong, host, 24) == null, "a blob sealed with ANOTHER key never decrypts (not a silent pass)");
        need(decryptValue(new byte[3 + 17], host, 24) == null, "a non-block-multiple answers null");
        byte[] fb = seal(EMPTY_KEY, plain);
        need(value.equals(decryptValue(fb, host, 24)),
                "upstream's empty-password fallback key decrypts its own blob (hash intact)");
        byte[] notag = seal(V10_KEY, plain);
        notag[2] = 'x';
        need(decryptValue(notag, host, 24) == null, "a missing v10 tag answers null");

        System.out.println("C. THE SET-COOKIE LINE (every real attribute from the columns)");
        long exp = (System.currentTimeMillis() + 30L * 86400000L + 11644473600000L) * 1000L;
        String l1 = line(".google.com", "__Secure-1PSID", "g", "/", 1, 1, 0, 1, exp);
        need(l1.startsWith("__Secure-1PSID=g; Path=/; Domain=.google.com; Secure; HttpOnly; SameSite=None; Expires=")
                && l1.endsWith(" GMT"), "HttpOnly + Domain + Secure + SameSite=None + Expires ride: " + l1);
        String l2 = line("www.chess.com", "session", "c", "/", 0, 0, -1, 0, 0);
        need(l2.equals("session=c; Path=/"), "a host-only session cookie: no Domain, no Expires, no SameSite");
        String l3 = line("www.chess.com", "s", "c", "/", 0, 0, 0, 0, 0);
        need(l3.equals("s=c; Path=/"), "SameSite=None never rides without Secure");
        String l4 = line(".example.com", "s", "c", "/", 1, 0, 2, 0, 0);
        need(l4.equals("s=c; Path=/; Domain=.example.com; Secure; SameSite=Strict"), "SameSite=Strict from the column");
        System.out.println(fails == 0 ? "ALL GREEN — SimDecrypt" : "FAILURES: " + fails);
        System.exit(fails == 0 ? 0 : 1);
    }
}
