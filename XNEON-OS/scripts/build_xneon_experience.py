#!/usr/bin/env python3
"""Compile, dex, package, zipalign, and sign XneonExperience.apk from Java source."""

import os
import shutil
import subprocess
import sys
import zipfile
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import apk_tools

SRC_ROOT = "/workspace/xneon-os-sm-j200g/XNEON-OS/source/xneon-experience"
ASSETS = "/workspace/xneon-os-sm-j200g/XNEON-OS/assets"
WORK = "/workspace/xneon-os-sm-j200g/XNEON-OS/work/xneon_exp_build"
OUT_APK = "/workspace/xneon-os-sm-j200g/XNEON-OS/work/apks_built/XneonExperience.apk"


def prepare_resources():
    res_dir = os.path.join(SRC_ROOT, "res")
    # Copy emblem & mipmap icons
    drw = os.path.join(res_dir, "drawable-xhdpi")
    os.makedirs(drw, exist_ok=True)
    em = Image.open(os.path.join(ASSETS, "brand/xneon_emblem_512.png")).convert("RGBA")
    em.resize((192, 192), Image.LANCZOS).save(os.path.join(drw, "xneon_emblem.png"))

    full = Image.open(os.path.join(ASSETS, "brand/xneon_icon_512.png")).convert("RGBA")
    for bucket, sz in [("mipmap-mdpi", 48), ("mipmap-hdpi", 72), ("mipmap-xhdpi", 96), ("mipmap-xxhdpi", 144)]:
        mdir = os.path.join(res_dir, bucket)
        os.makedirs(mdir, exist_ok=True)
        full.resize((sz, sz), Image.LANCZOS).save(os.path.join(mdir, "ic_launcher.png"))


def main():
    prepare_resources()
    if os.path.exists(WORK):
        shutil.rmtree(WORK)
    os.makedirs(WORK, exist_ok=True)
    gen_dir = os.path.join(WORK, "gen")
    cls_dir = os.path.join(WORK, "classes")
    os.makedirs(gen_dir, exist_ok=True)
    os.makedirs(cls_dir, exist_ok=True)

    res_zip = os.path.join(WORK, "res.zip")
    res_apk = os.path.join(WORK, "res_only.apk")
    dex_file = os.path.join(WORK, "classes.dex")
    unsigned_apk = os.path.join(WORK, "unsigned.apk")

    res_dir = os.path.join(SRC_ROOT, "res")
    manifest = os.path.join(SRC_ROOT, "AndroidManifest.xml")

    # 1. Compile resources and emit R.java
    subprocess.run([apk_tools.AAPT2_BIN, "compile", "--dir", res_dir, "-o", res_zip], check=True)
    subprocess.run([
        apk_tools.AAPT2_BIN, "link",
        "-o", res_apk,
        "-I", apk_tools.ANDROID_JAR,
        "--manifest", manifest,
        "--java", gen_dir,
        "--min-sdk-version", "29",
        "--target-sdk-version", "29",
        "--version-code", "1",
        "--version-name", "1.0",
        res_zip,
    ], check=True)

    # 2. Compile Java sources (target 1.7/1.8)
    java_files = []
    for base in (os.path.join(SRC_ROOT, "src"), gen_dir):
        for dp, _, fn in os.walk(base):
            for f in fn:
                if f.endswith(".java"):
                    java_files.append(os.path.join(dp, f))

    subprocess.run([
        "javac", "-source", "1.7", "-target", "1.7",
        "-bootclasspath", apk_tools.ANDROID_JAR,
        "-classpath", apk_tools.ANDROID_JAR,
        "-d", cls_dir,
    ] + java_files, check=True)

    # 3. Dex with dx.jar
    subprocess.run([
        "java", "-Xmx1024m", "-jar", apk_tools.DX_JAR,
        "--dex", "--output=" + dex_file, cls_dir,
    ], check=True)

    # 4. Combine resources APK + classes.dex
    with zipfile.ZipFile(res_apk, "r") as zin, zipfile.ZipFile(unsigned_apk, "w") as zout:
        for info in zin.infolist():
            zi = zipfile.ZipInfo(info.filename, date_time=(2026, 12, 8, 0, 0, 0))
            zi.compress_type = info.compress_type
            zout.writestr(zi, zin.read(info.filename))
        zi_dex = zipfile.ZipInfo("classes.dex", date_time=(2026, 12, 8, 0, 0, 0))
        zi_dex.compress_type = zipfile.ZIP_DEFLATED
        zout.write(dex_file, "classes.dex")

    os.makedirs(os.path.dirname(OUT_APK), exist_ok=True)
    apk_tools.sign_apk(unsigned_apk, OUT_APK, key_role="platform")
    print("Built XneonExperience.apk ->", OUT_APK)


if __name__ == "__main__":
    main()
