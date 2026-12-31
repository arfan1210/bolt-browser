package com.bolt.browser.util;

/**
 * v1.4.37-beta109 (P3) — JNI bindings for TinyASR (github.com/dkaraush/tinyasr,
 * Apache-2.0 incl. models; C API tinyasr.h version 10).
 *
 * The on-demand engine is NOT bundled in the APK: the release workflow
 * cross-compiles libtinyasr_jni.so for arm64-v8a and publishes it as a
 * release asset; the app downloads it into filesDir/voice/tinyasr/ and calls
 * System.load(path). Every call for one models object must come from the
 * same thread while a session runs — TinyAsrEngine serialises all calls on
 * one daemon thread.
 */
public final class TinyAsrNative {
    private static volatile boolean loaded = false;
    private static volatile String loadErr = "";

    private TinyAsrNative() {}

    public static synchronized boolean ensureLoaded(String soPath) {
        if (loaded) return true;
        try {
            System.load(soPath);
            loaded = true;
            loadErr = "";
            return true;
        } catch (Throwable t) {
            loadErr = t.getClass().getSimpleName() + ": " + String.valueOf(t.getMessage());
            return false;
        }
    }

    public static String loadError() { return loadErr; }

    public static native int nativeVersion();
    public static native long nativeLoadFile(String asrPath, String vadPath, int threads);
    public static native String nativeLastError();
    public static native void nativeFree(long models);
    public static native int nativeChunkMs(long models);
    public static native int nativeLangCount(long models);
    public static native String nativeLang(long models, int index);
    public static native int nativePinFast();
    public static native void nativeSetThreads(long models, int threads);

    public static native long nativeSessionNew(long models, String lang, int beam, int lowCpu);
    public static native String nativeSessionPush(long session, float[] pcm, int n);
    public static native String nativeSessionFinish(long session);
    public static native String nativeSessionLang(long session);
    public static native void nativeSessionFree(long session);
}
