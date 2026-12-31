/*
 * JNI bridge between com.bolt.browser.util.TinyAsrNative and the TinyASR C API
 * (github.com/dkaraush/tinyasr, C API version 10, Apache-2.0).
 *
 * Built on the CI runner from the pinned upstream revision; the resulting
 * stripped libtinyasr_jni.so is downloaded on demand into
 * filesDir/voice/tinyasr/ and loaded with System.load(path).
 */
#define _GNU_SOURCE
#include <android/log.h>
#include <jni.h>
#include <sched.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "tinyasr.h"

static __thread char g_last_err[256];

static void set_err(const char *e) {
    if (e == NULL) e = "";
    snprintf(g_last_err, sizeof g_last_err, "%s", e);
}

static int pin_to_big_cores(void) {
#ifdef __linux__
    static int cap[CPU_SETSIZE];
    int n = 0, max = 0, big = 0;
    for (; n < CPU_SETSIZE; n++) {
        char path[64];
        snprintf(path, sizeof path, "/sys/devices/system/cpu/cpu%d/cpu_capacity", n);
        FILE *f = fopen(path, "r");
        if (f == NULL) break;
        if (fscanf(f, "%d", &cap[n]) != 1) cap[n] = 0;
        fclose(f);
        if (cap[n] > max) max = cap[n];
    }
    cpu_set_t set;
    CPU_ZERO(&set);
    for (int i = 0; i < n; i++) {
        if (max > 0 && cap[i] * 10 >= max * 9) {
            CPU_SET(i, &set);
            big++;
        }
    }
    if (big > 0) sched_setaffinity(0, sizeof set, &set);
    return big;
#else
    return 0;
#endif
}

static char *dup_utf(JNIEnv *env, jstring s) {
    if (s == NULL) return NULL;
    const char *c = (*env)->GetStringUTFChars(env, s, NULL);
    if (c == NULL) return NULL;
    char *d = strdup(c);
    (*env)->ReleaseStringUTFChars(env, s, c);
    return d;
}

JNIEXPORT jint JNICALL
Java_com_bolt_browser_util_TinyAsrNative_nativeVersion(JNIEnv *env, jclass clazz) {
    (void)env; (void)clazz;
    return (jint)tinyasr_version();
}

JNIEXPORT jlong JNICALL
Java_com_bolt_browser_util_TinyAsrNative_nativeLoadFile(JNIEnv *env, jclass clazz,
                                                       jstring asrPath, jstring vadPath,
                                                       jint threads) {
    (void)clazz;
    char *ap = dup_utf(env, asrPath);
    char *vp = dup_utf(env, vadPath);
    char err[256] = {0};
    set_err("");
    tinyasr_models *m = NULL;
    if (ap != NULL && vp != NULL) {
        m = tinyasr_load_file(ap, vp, err, sizeof err);
    }
    if (m == NULL) {
        set_err(err[0] ? err : "cannot read model/VAD file");
        __android_log_print(ANDROID_LOG_ERROR, "tinyasr", "load_file: %s", g_last_err);
    }
    free(ap);
    free(vp);
    if (m != NULL) {
        int big = pin_to_big_cores();
        int t = threads;
        if (t <= 0) t = big > 0 ? big : 2;
        if (t > 4) t = 4;
        tinyasr_set_threads(m, (uint32_t)t);
    }
    return (jlong)(intptr_t)m;
}

JNIEXPORT jstring JNICALL
Java_com_bolt_browser_util_TinyAsrNative_nativeLastError(JNIEnv *env, jclass clazz) {
    (void)clazz;
    return (*env)->NewStringUTF(env, g_last_err);
}

JNIEXPORT void JNICALL
Java_com_bolt_browser_util_TinyAsrNative_nativeFree(JNIEnv *env, jclass clazz, jlong m) {
    (void)env; (void)clazz;
    tinyasr_free((tinyasr_models *)(intptr_t)m);
}

JNIEXPORT jint JNICALL
Java_com_bolt_browser_util_TinyAsrNative_nativeChunkMs(JNIEnv *env, jclass clazz, jlong m) {
    (void)env; (void)clazz;
    return (jint)tinyasr_chunk_ms((const tinyasr_models *)(intptr_t)m);
}

JNIEXPORT jint JNICALL
Java_com_bolt_browser_util_TinyAsrNative_nativeLangCount(JNIEnv *env, jclass clazz, jlong m) {
    (void)env; (void)clazz;
    return (jint)tinyasr_lang_count((const tinyasr_models *)(intptr_t)m);
}

JNIEXPORT jstring JNICALL
Java_com_bolt_browser_util_TinyAsrNative_nativeLang(JNIEnv *env, jclass clazz, jlong m, jint i) {
    (void)clazz;
    const char *c = tinyasr_lang((const tinyasr_models *)(intptr_t)m, (uint32_t)i);
    return c == NULL ? NULL : (*env)->NewStringUTF(env, c);
}

JNIEXPORT jint JNICALL
Java_com_bolt_browser_util_TinyAsrNative_nativePinFast(JNIEnv *env, jclass clazz) {
    (void)env; (void)clazz;
    return (jint)pin_to_big_cores();
}

JNIEXPORT void JNICALL
Java_com_bolt_browser_util_TinyAsrNative_nativeSetThreads(JNIEnv *env, jclass clazz,
                                                          jlong m, jint n) {
    (void)env; (void)clazz;
    tinyasr_set_threads((tinyasr_models *)(intptr_t)m, (uint32_t)(n < 1 ? 1 : n));
}

JNIEXPORT jlong JNICALL
Java_com_bolt_browser_util_TinyAsrNative_nativeSessionNew(JNIEnv *env, jclass clazz,
                                                          jlong m, jstring lang,
                                                          jint beam, jint lowCpu) {
    (void)clazz;
    char *l = dup_utf(env, lang);
    char err[256] = {0};
    set_err("");
    tinyasr_session *s = tinyasr_session_new((const tinyasr_models *)(intptr_t)m,
                                             l, NULL, (uint32_t)beam,
                                             (int)lowCpu, err, sizeof err);
    if (s == NULL) set_err(err[0] ? err : "session_new failed");
    free(l);
    return (jlong)(intptr_t)s;
}

JNIEXPORT jstring JNICALL
Java_com_bolt_browser_util_TinyAsrNative_nativeSessionPush(JNIEnv *env, jclass clazz,
                                                           jlong s, jfloatArray pcm, jint n) {
    (void)clazz;
    if (s == 0 || pcm == NULL || n <= 0) return NULL;
    jfloat *p = (*env)->GetFloatArrayElements(env, pcm, NULL);
    if (p == NULL) return NULL;
    const char *r = tinyasr_session_push((tinyasr_session *)(intptr_t)s, p, (size_t)n);
    jstring out = r == NULL ? NULL : (*env)->NewStringUTF(env, r);
    (*env)->ReleaseFloatArrayElements(env, pcm, p, JNI_ABORT);
    return out;
}

JNIEXPORT jstring JNICALL
Java_com_bolt_browser_util_TinyAsrNative_nativeSessionFinish(JNIEnv *env, jclass clazz,
                                                             jlong s) {
    (void)clazz;
    if (s == 0) return NULL;
    const char *r = tinyasr_session_finish((tinyasr_session *)(intptr_t)s);
    return r == NULL ? NULL : (*env)->NewStringUTF(env, r);
}

JNIEXPORT jstring JNICALL
Java_com_bolt_browser_util_TinyAsrNative_nativeSessionLang(JNIEnv *env, jclass clazz, jlong s) {
    (void)clazz;
    if (s == 0) return NULL;
    const char *r = tinyasr_session_lang((const tinyasr_session *)(intptr_t)s);
    return r == NULL ? NULL : (*env)->NewStringUTF(env, r);
}

JNIEXPORT void JNICALL
Java_com_bolt_browser_util_TinyAsrNative_nativeSessionFree(JNIEnv *env, jclass clazz, jlong s) {
    (void)env; (void)clazz;
    tinyasr_session_free((tinyasr_session *)(intptr_t)s);
}
