#!/usr/bin/env python3
"""Patch and rebuild Backgrounds.apk and framework-res.apk with XNEON Stage 2 assets and design tokens."""

import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(__file__))
import apk_tools

WORK = "/workspace/xneon-os-sm-j200g/XNEON-OS/work"
ASSETS = "/workspace/xneon-os-sm-j200g/XNEON-OS/assets"
OUT_APKS = os.path.join(WORK, "apks_built")


def patch_backgrounds():
    dec = os.path.join(WORK, "dec/Backgrounds")
    wp_dir = os.path.join(ASSETS, "wallpapers")
    res_nodpi = os.path.join(dec, "res/drawable-nodpi")
    for fn in os.listdir(res_nodpi):
        src = os.path.join(wp_dir, fn)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(res_nodpi, fn))
    strings_p = os.path.join(dec, "res/values/strings.xml")
    txt = open(strings_p, "r", encoding="utf-8").read()
    txt = txt.replace(">Wallpapers<", ">XNEON Wallpapers<")
    open(strings_p, "w", encoding="utf-8").write(txt)

    out_apk = os.path.join(OUT_APKS, "Backgrounds.apk")
    apk_tools.build_and_sign_apk(dec, out_apk, key_role="releasekey", copy_original=False)
    print("Built Backgrounds.apk ->", out_apk)


def patch_framework_res():
    """Replace default_wallpaper.png entries inside framework-res.apk while keeping resources.arsc intact."""
    orig_apk = os.path.join(WORK, "apks_orig/framework-res.apk")
    wp_dir = os.path.join(ASSETS, "wallpapers")
    wp_map = {
        "res/drawable-hdpi-v4/default_wallpaper.png": os.path.join(wp_dir, "default_wallpaper_540.png"),
        "res/drawable-hdpi/default_wallpaper.png": os.path.join(wp_dir, "default_wallpaper_540.png"),
        "res/drawable-sw600dp-nodpi-v13/default_wallpaper.png": os.path.join(wp_dir, "default_wallpaper_1080.png"),
        "res/drawable-sw720dp-nodpi-v13/default_wallpaper.png": os.path.join(wp_dir, "default_wallpaper_1080.png"),
    }
    import zipfile
    tmp_zip = os.path.join(OUT_APKS, "framework-res.tmp.apk")
    replaced = []
    with zipfile.ZipFile(orig_apk, "r") as zin, zipfile.ZipFile(tmp_zip, "w") as zout:
        for info in zin.infolist():
            if info.filename.startswith("META-INF/"):
                continue
            data = zin.read(info.filename)
            if info.filename in wp_map:
                data = open(wp_map[info.filename], "rb").read()
                replaced.append(info.filename)
            zi = zipfile.ZipInfo(info.filename, date_time=(2026, 12, 8, 0, 0, 0))
            zi.compress_type = info.compress_type
            zout.writestr(zi, data)
    if not replaced:
        raise RuntimeError("No default_wallpaper.png entries found inside framework-res.apk")
    out_apk = os.path.join(OUT_APKS, "framework-res.apk")
    apk_tools.sign_apk(tmp_zip, out_apk, key_role="platform")
    os.remove(tmp_zip)
    print(f"Built framework-res.apk (replaced {replaced}) -> {out_apk}")


if __name__ == "__main__":
    os.makedirs(OUT_APKS, exist_ok=True)
    patch_backgrounds()
    patch_framework_res()
