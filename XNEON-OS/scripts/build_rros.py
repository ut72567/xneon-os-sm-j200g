#!/usr/bin/env python3
"""Build XNEON OS Runtime Resource Overlay (RRO) APKs using aapt2 and XNEON OS signing keys."""

import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
import apk_tools

WORK_RRO = "/workspace/xneon-os-sm-j200g/XNEON-OS/work/rro_build"
OUT_RRO = "/workspace/xneon-os-sm-j200g/XNEON-OS/work/rro_apks"
FRAMEWORK_1 = "/root/.local/share/apktool/framework/1.apk"

ACCENTS = [
    ("XneonAccentCyan", "com.xneon.overlay.accent.cyan", "XNEON Cyan", "#00E5FF", "#008BA3", "platform"),
    ("XneonAccentEmerald", "com.xneon.overlay.accent.emerald", "XNEON Emerald", "#00F5A0", "#009E66", "platform"),
    ("XneonAccentViolet", "com.xneon.overlay.accent.violet", "XNEON Violet", "#9D6BFF", "#6533CC", "platform"),
    ("XneonAccentSolar", "com.xneon.overlay.accent.solar", "XNEON Solar", "#FFB300", "#C67C00", "platform"),
    ("XneonAccentCrimson", "com.xneon.overlay.accent.crimson", "XNEON Crimson", "#FF4D6D", "#C21842", "platform"),
]


def compile_rro(name: str, manifest_xml: str, res_files: dict, key_role: str = "platform") -> str:
    """Compile and sign a standalone RRO APK using aapt2 directly."""
    proj = os.path.join(WORK_RRO, name)
    if os.path.exists(proj):
        shutil.rmtree(proj)
    res_dir = os.path.join(proj, "res")
    os.makedirs(res_dir, exist_ok=True)
    manifest_path = os.path.join(proj, "AndroidManifest.xml")
    with open(manifest_path, "w", encoding="utf-8") as f:
        f.write(manifest_xml)
    for rel, content in res_files.items():
        fp = os.path.join(res_dir, rel)
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        with open(fp, "w", encoding="utf-8") as f:
            f.write(content)

    res_zip = os.path.join(proj, "res.zip")
    unsigned_apk = os.path.join(proj, f"{name}.unsigned.apk")
    out_apk = os.path.join(OUT_RRO, f"{name}.apk")
    os.makedirs(OUT_RRO, exist_ok=True)

    subprocess.run([apk_tools.AAPT2_BIN, "compile", "--dir", res_dir, "-o", res_zip], check=True)
    subprocess.run([
        apk_tools.AAPT2_BIN, "link",
        "-o", unsigned_apk,
        "-I", apk_tools.ANDROID_JAR,
        "-I", FRAMEWORK_1,
        "--manifest", manifest_path,
        "--min-sdk-version", "29",
        "--target-sdk-version", "29",
        "--version-code", "1",
        "--version-name", "1.0",
        "--no-auto-version",
        res_zip,
    ], check=True)
    apk_tools.sign_apk(unsigned_apk, out_apk, key_role=key_role)
    return out_apk


def main():
    if os.path.exists(OUT_RRO):
        shutil.rmtree(OUT_RRO)
    os.makedirs(OUT_RRO, exist_ok=True)

    built = []
    # 1. XNEON Accent Color Overlays (compatible with Android 10 ThemePicker + OverlayManager)
    for name, pkg, label, dark_hex, light_hex, role in ACCENTS:
        manifest = f'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="{pkg}">
    <overlay
        android:targetPackage="android"
        android:category="android.theme.customization.accent_color"
        android:priority="10" />
    <application
        android:label="{label}"
        android:hasCode="false"
        android:extractNativeLibs="false" />
</manifest>
'''
        res_files = {
            "values/colors.xml": f'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="accent_device_default_dark">{dark_hex}</color>
    <color name="accent_device_default_light">{light_hex}</color>
    <color name="accent_device_default_700">{light_hex}</color>
</resources>
''',
        }
        built.append(compile_rro(name, manifest, res_files, key_role=role))

    # 2. XNEON OLED Black Theme Overlay (enhances deep OLED #000000 & graphite #0B0E14/#121722 surfaces)
    oled_manifest = '''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="com.xneon.overlay.oledblack">
    <overlay
        android:targetPackage="android"
        android:priority="10" />
    <application
        android:label="XNEON OLED Black"
        android:hasCode="false"
        android:extractNativeLibs="false" />
</manifest>
'''
    oled_res = {
        "values-night/colors.xml": '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="material_grey_800">#1A2130</color>
    <color name="material_grey_850">#0B0E14</color>
    <color name="material_grey_900">#05070B</color>
    <color name="primary_dark_device_default_settings">#000000</color>
    <color name="primary_device_default_settings">#0B0E14</color>
    <color name="background_material_dark">#000000</color>
    <color name="background_floating_material_dark">#121722</color>
</resources>
''',
    }
    built.append(compile_rro("XneonOledBlack", oled_manifest, oled_res, key_role="platform"))

    # 3. XNEON Beveled Tech Icon Shape Overlay (adaptive_icon_shape)
    shape_manifest = '''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="com.xneon.overlay.iconshape.prism">
    <overlay
        android:targetPackage="android"
        android:category="android.theme.customization.adaptive_icon_shape"
        android:priority="10" />
    <application
        android:label="XNEON Prism"
        android:hasCode="false"
        android:extractNativeLibs="false" />
</manifest>
'''
    shape_res = {
        "values/bools.xml": '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <bool name="config_useRoundIcon">false</bool>
</resources>
''',
        "values/dimens.xml": '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <dimen name="config_bottomDialogCornerRadius">14.0dp</dimen>
    <dimen name="config_dialogCornerRadius">12.0dp</dimen>
</resources>
''',
        "values/strings.xml": '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="config_icon_mask">M50,2 C78,2 98,22 98,50 C98,78 78,98 50,98 C22,98 2,78 2,50 C2,22 22,2 50,2 Z</string>
</resources>
''',
    }
    built.append(compile_rro("XneonIconShapePrism", shape_manifest, shape_res, key_role="releasekey"))

    # 4. XNEON Static Framework Defaults Overlay (isStatic=true, priority=5)
    fw_manifest = '''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="com.xneon.overlay.framework">
    <overlay
        android:targetPackage="android"
        android:isStatic="true"
        android:priority="5" />
    <application
        android:label="XNEON Framework Defaults"
        android:hasCode="false"
        android:extractNativeLibs="false" />
</manifest>
'''
    fw_res = {
        "values/colors.xml": '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="accent_device_default_700">#ff008ba3</color>
    <color name="accent_device_default_dark">#ff00e5ff</color>
    <color name="accent_device_default_light">#ff008ba3</color>
    <color name="accent_material_dark">#ff00e5ff</color>
    <color name="material_grey_800">#ff1a2130</color>
    <color name="material_grey_850">#ff0b0e14</color>
    <color name="material_grey_900">#ff05070b</color>
    <color name="background_material_dark">#ff000000</color>
    <color name="background_floating_material_dark">#ff121722</color>
    <color name="primary_dark_material_settings">#ff000000</color>
    <color name="primary_material_settings">#ff0b0e14</color>
    <color name="perms_dangerous_grp_color">#ff00e5ff</color>
    <color name="perms_dangerous_perm_color">#ff00e5ff</color>
</resources>
''',
        "values/integers.xml": '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <integer name="config_defaultNightMode">2</integer>
</resources>
''',
        "values/strings.xml": '''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="config_mms_user_agent">XNEON-OS</string>
</resources>
''',
    }
    built.append(compile_rro("XneonFrameworkOverlay", fw_manifest, fw_res, key_role="platform"))

    print(f"Built {len(built)} XNEON RRO overlays:")
    for p in built:
        print(" ", p)


if __name__ == "__main__":
    main()
