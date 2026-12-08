#!/usr/bin/env python3
"""Shared APK decompile, AVD-name sanitization, rebuild, zipalign, and signing utilities for XNEON OS."""

import os
import re
import shutil
import subprocess

APKTOOL_JAR = "/usr/local/lib/apktool/apktool_3.0.3.jar"
AAPT2_BIN = "/usr/local/lib/android-tools-arm64/build-tools/aapt2"
AAPT_BIN = "/usr/local/lib/android-tools-arm64/build-tools/aapt"
ZIPALIGN_BIN = "/usr/local/lib/android-tools-arm64/build-tools/zipalign"
ANDROID_JAR = "/usr/local/lib/android-tools-arm64/platforms/android-29/android.jar"
DX_JAR = "/usr/lib/android-sdk/build-tools/debian/lib/dx.jar"
APKSIGNER_JAR = "/usr/lib/android-sdk/build-tools/debian/apksigner.jar"
KEYS_DIR = "/workspace/xneon-os-sm-j200g/XNEON-OS/keys"


def run(cmd, **kwargs):
    """Run a subprocess command and raise on non-zero exit."""
    return subprocess.run(cmd, check=True, **kwargs)


def sanitize_avd_dollar_names(res_dir: str) -> int:
    """Rename $-prefixed inline AVD resource files and XML references so aapt2 2.20 compiles cleanly."""
    renamed = 0
    for dp, _, fn in os.walk(res_dir):
        for f in fn:
            if "$" in f:
                new_f = f.replace("$", "xneon_avd_")
                os.rename(os.path.join(dp, f), os.path.join(dp, new_f))
                renamed += 1
    if renamed == 0:
        return 0
    for dp, _, fn in os.walk(res_dir):
        for f in fn:
            if f.endswith(".xml"):
                p = os.path.join(dp, f)
                txt = open(p, "r", encoding="utf-8").read()
                if "$" in txt:
                    new_txt = re.sub(
                        r'(name=")([^"]*\$[^"]*)(")',
                        lambda m: m.group(1) + m.group(2).replace("$", "xneon_avd_") + m.group(3),
                        txt,
                    )
                    new_txt = re.sub(
                        r'(@[a-z0-9_]+/)([^\s"<]*\$[^\s"<]*)',
                        lambda m: m.group(1) + m.group(2).replace("$", "xneon_avd_"),
                        new_txt,
                    )
                    if new_txt != txt:
                        open(p, "w", encoding="utf-8").write(new_txt)
    return renamed


def decode_apk(apk_path: str, out_dir: str, no_src: bool = False) -> None:
    """Decode an APK with apktool 3.0.3."""
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    cmd = ["java", "-Xmx1536m", "-jar", APKTOOL_JAR, "d", "-f"]
    if no_src:
        cmd.append("-s")
    cmd.extend([apk_path, "-o", out_dir])
    run(cmd)


def build_and_sign_apk(dec_dir: str, out_apk: str, key_role: str = "platform", copy_original: bool = False) -> None:
    """Rebuild an apktool directory using aapt2, zipalign, and sign with XNEON OS keys."""
    sanitize_avd_dollar_names(os.path.join(dec_dir, "res"))
    tmp_unsigned = out_apk + ".unsigned.apk"
    tmp_aligned = out_apk + ".aligned.apk"
    os.makedirs(os.path.dirname(out_apk), exist_ok=True)
    cmd = ["java", "-Xmx1536m", "-jar", APKTOOL_JAR, "b", "--aapt", AAPT2_BIN]
    if copy_original:
        cmd.append("--copy-original")
    cmd.extend([dec_dir, "-o", tmp_unsigned])
    run(cmd)
    run([ZIPALIGN_BIN, "-f", "-p", "4", tmp_unsigned, tmp_aligned])
    sign_apk(tmp_aligned, out_apk, key_role=key_role)
    for p in (tmp_unsigned, tmp_aligned):
        if os.path.exists(p):
            os.remove(p)


def sign_apk(in_apk: str, out_apk: str, key_role: str = "platform") -> None:
    """Zipalign (if needed) and sign an APK with v1+v2+v3 signatures using XNEON keys."""
    pk8 = os.path.join(KEYS_DIR, f"{key_role}.pk8")
    cert = os.path.join(KEYS_DIR, f"{key_role}.x509.pem")
    tmp_aligned = out_apk + ".align_tmp.apk"
    run([ZIPALIGN_BIN, "-f", "-p", "4", in_apk, tmp_aligned])
    run([
        "java", "-jar", APKSIGNER_JAR, "sign",
        "--key", pk8,
        "--cert", cert,
        "--min-sdk-version", "29",
        "--v1-signing-enabled", "true",
        "--v2-signing-enabled", "true",
        "--out", out_apk,
        tmp_aligned,
    ])
    if os.path.exists(tmp_aligned):
        os.remove(tmp_aligned)
    run(["java", "-jar", APKSIGNER_JAR, "verify", out_apk])
