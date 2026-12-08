#!/usr/bin/env python3
"""Customize and rebuild TrebuchetQuickStep.apk as XNEON Home."""

import os
import shutil
import sys
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import apk_tools

WORK = "/workspace/xneon-os-sm-j200g/XNEON-OS/work"
ASSETS = "/workspace/xneon-os-sm-j200g/XNEON-OS/assets"
DEC = os.path.join(WORK, "dec/TrebuchetQuickStep")
OUT = os.path.join(WORK, "apks_built/TrebuchetQuickStep.apk")


def main():
    if not os.path.exists(DEC):
        apk_tools.decode_apk(os.path.join(WORK, "apks_orig/TrebuchetQuickStep.apk"), DEC)

    # 1. Branding strings
    strings_p = os.path.join(DEC, "res/values/strings.xml")
    stxt = open(strings_p, "r", encoding="utf-8").read()
    stxt = stxt.replace('<string name="lineageos_app_name">Trebuchet</string>',
                        '<string name="lineageos_app_name">XNEON Home</string>')
    stxt = stxt.replace('<string name="google_folder_title">Google</string>',
                        '<string name="google_folder_title">XNEON Tools</string>')
    open(strings_p, "w", encoding="utf-8").write(stxt)

    # 2. XNEON Dark OLED & Cyan Launcher Theme styling
    styles_p = os.path.join(DEC, "res/values/styles.xml")
    ytxt = open(styles_p, "r", encoding="utf-8").read()
    style_repls = {
        '<item name="android:colorPrimary">#ff212121</item>': '<item name="android:colorPrimary">#ff0b0e14</item>',
        '<item name="allAppsNavBarScrimColor">#80000000</item>': '<item name="allAppsNavBarScrimColor">#cc000000</item>',
        '<item name="allAppsScrimColor">#ea212121</item>': '<item name="allAppsScrimColor">#f205070b</item>',
        '<item name="folderDotColor">#ff464646</item>': '<item name="folderDotColor">#ff00e5ff</item>',
        '<item name="folderFillColor">#dd3c4043</item>': '<item name="folderFillColor">#e8121722</item>',
        '<item name="folderFillColor">#ff3c4043</item>': '<item name="folderFillColor">#ff121722</item>',
        '<item name="folderIconBorderColor">#ff80868b</item>': '<item name="folderIconBorderColor">#ff00e5ff</item>',
        '<item name="popupColorPrimary">#3c4043</item>': '<item name="popupColorPrimary">#121722</item>',
        '<item name="popupColorSecondary">#5f6368</item>': '<item name="popupColorSecondary">#1a2130</item>',
        '<item name="popupColorTertiary">#757575</item>': '<item name="popupColorTertiary">#232c3e</item>',
    }
    for old, new in style_repls.items():
        ytxt = ytxt.replace(old, new)
    open(styles_p, "w", encoding="utf-8").write(ytxt)

    # 3. Colors: accent & dark surface alignment
    colors_p = os.path.join(DEC, "res/values/colors.xml")
    ctxt = open(colors_p, "r", encoding="utf-8").read()
    color_repls = {
        'name="icon_background">#e0e0e0': 'name="icon_background">#0b0e14',
        'name="launcher_bg_color">#884e8391': 'name="launcher_bg_color">#cc05070b',
        'name="material_deep_teal_200">#ff80cbc4': 'name="material_deep_teal_200">#ff00e5ff',
        'name="material_deep_teal_500">#ff008577': 'name="material_deep_teal_500">#ff008ba3',
        'name="preference_fallback_accent_color">#ff008577': 'name="preference_fallback_accent_color">#ff00e5ff',
        'name="design_dark_default_color_background">#141414': 'name="design_dark_default_color_background">#05070b',
        'name="design_dark_default_color_surface">#141414': 'name="design_dark_default_color_surface">#0b0e14',
        'name="design_dark_default_color_secondary">#03dac6': 'name="design_dark_default_color_secondary">#00e5ff',
    }
    for old, new in color_repls.items():
        ctxt = ctxt.replace(old, new)
    open(colors_p, "w", encoding="utf-8").write(ctxt)

    # 4. Clean XNEON default 4x5 workspace (and 5x5) without missing Google stubs
    ws_xml = '''<?xml version="1.0" encoding="utf-8"?>
<favorites xmlns:launcher="http://schemas.android.com/apk/res-auto/com.android.launcher3">
    <resolve launcher:container="-101" launcher:screen="0" launcher:x="0" launcher:y="0">
        <favorite launcher:uri="#Intent;action=android.intent.action.DIAL;end" />
        <favorite launcher:uri="tel:123" />
        <favorite launcher:uri="#Intent;action=android.intent.action.CALL_BUTTON;end" />
    </resolve>
    <resolve launcher:container="-101" launcher:screen="1" launcher:x="1" launcher:y="0">
        <favorite launcher:uri="#Intent;action=android.intent.action.MAIN;category=android.intent.category.APP_MESSAGING;end" />
        <favorite launcher:uri="sms:" />
        <favorite launcher:uri="smsto:" />
    </resolve>
    <resolve launcher:container="-101" launcher:screen="2" launcher:x="2" launcher:y="0">
        <favorite launcher:uri="#Intent;action=android.intent.action.MAIN;category=android.intent.category.APP_BROWSER;end" />
        <favorite launcher:uri="http://www.example.com/" />
    </resolve>
    <resolve launcher:container="-101" launcher:screen="3" launcher:x="3" launcher:y="0">
        <favorite launcher:uri="#Intent;action=android.intent.action.MAIN;category=android.intent.category.APP_CONTACTS;end" />
    </resolve>
    <resolve launcher:container="-101" launcher:screen="4" launcher:x="4" launcher:y="0">
        <favorite launcher:uri="#Intent;action=android.media.action.STILL_IMAGE_CAMERA;end" />
        <favorite launcher:uri="#Intent;action=android.intent.action.CAMERA_BUTTON;end" />
    </resolve>

    <!-- Screen 0: XNEON Clock & Date Widget + Core XNEON Controls -->
    <appwidget
        launcher:className="com.android.alarmclock.DigitalAppWidgetProvider"
        launcher:packageName="com.android.deskclock"
        launcher:screen="0"
        launcher:spanX="4"
        launcher:spanY="2"
        launcher:x="0"
        launcher:y="0" />

    <favorite
        launcher:className="com.xneon.experience.MainActivity"
        launcher:packageName="com.xneon.experience"
        launcher:screen="0"
        launcher:x="0"
        launcher:y="3" />
    <favorite
        launcher:className="com.xneon.experience.FeaturesActivity"
        launcher:packageName="com.xneon.experience"
        launcher:screen="0"
        launcher:x="1"
        launcher:y="3" />
    <favorite
        launcher:className="com.android.settings.Settings"
        launcher:packageName="com.android.settings"
        launcher:screen="0"
        launcher:x="2"
        launcher:y="3" />
    <folder launcher:screen="0" launcher:title="@string/google_folder_title" launcher:x="3" launcher:y="3">
        <favorite launcher:className="com.android.documentsui.files.FilesActivity" launcher:packageName="com.android.documentsui" />
        <favorite launcher:className="com.android.calculator2.Calculator" launcher:packageName="com.android.calculator2" />
        <favorite launcher:className="com.android.deskclock.DeskClock" launcher:packageName="com.android.deskclock" />
        <favorite launcher:className="org.lineageos.recorder.RecorderActivity" launcher:packageName="org.lineageos.recorder" />
        <favorite launcher:className="org.lineageos.audiofx.ActivityMusic" launcher:packageName="org.lineageos.audiofx" />
        <favorite launcher:className="com.android.gallery3d.app.GalleryActivity" launcher:packageName="com.android.gallery3d" />
    </folder>

    <!-- Screen 1: Media & Utilities -->
    <appwidget
        launcher:className="org.lineageos.eleven.appwidgets.AppWidgetLarge"
        launcher:packageName="org.lineageos.eleven"
        launcher:screen="1"
        launcher:spanX="4"
        launcher:spanY="2"
        launcher:x="0"
        launcher:y="0" />
    <favorite
        launcher:className="org.lineageos.eleven.ui.activities.HomeActivity"
        launcher:packageName="org.lineageos.eleven"
        launcher:screen="1"
        launcher:x="0"
        launcher:y="3" />
    <resolve launcher:screen="1" launcher:x="1" launcher:y="3">
        <favorite launcher:uri="#Intent;action=android.intent.action.MAIN;category=android.intent.category.APP_EMAIL;end" />
        <favorite launcher:uri="mailto:" />
    </resolve>
    <resolve launcher:screen="1" launcher:x="2" launcher:y="3">
        <favorite launcher:uri="#Intent;action=android.intent.action.MAIN;category=android.intent.category.APP_CALENDAR;end" />
    </resolve>
    <resolve launcher:screen="1" launcher:x="3" launcher:y="3">
        <favorite launcher:uri="#Intent;action=android.intent.action.MAIN;category=android.intent.category.APP_GALLERY;end" />
        <favorite launcher:uri="#Intent;type=images/*;end" />
    </resolve>
</favorites>
'''
    for ws in ("default_workspace_4x5.xml", "default_workspace_5x5.xml"):
        open(os.path.join(DEC, "res/xml", ws), "w", encoding="utf-8").write(ws_xml)

    # 5. Replace launcher icon bitmaps with XNEON Home icon
    emblem = Image.open(os.path.join(ASSETS, "brand/xneon_emblem_512.png")).convert("RGBA")
    full_icon = Image.open(os.path.join(ASSETS, "brand/xneon_icon_512.png")).convert("RGBA")
    sizes = {"mipmap-mdpi": 48, "mipmap-hdpi": 72, "mipmap-xhdpi": 96, "mipmap-xxhdpi": 144}
    fg_sizes = {"mipmap-mdpi": 108, "mipmap-hdpi": 162, "mipmap-xhdpi": 216, "mipmap-xxhdpi": 324}
    for mdir, sz in sizes.items():
        p = os.path.join(DEC, "res", mdir, "ic_launcher_home.png")
        if os.path.exists(p):
            full_icon.resize((sz, sz), Image.LANCZOS).save(p)
        fp = os.path.join(DEC, "res", mdir, "ic_launcher_home_foreground.png")
        if os.path.exists(fp):
            fsz = fg_sizes[mdir]
            canvas = Image.new("RGBA", (fsz, fsz), (0, 0, 0, 0))
            inner = int(fsz * 0.62)
            em_resized = emblem.resize((inner, inner), Image.LANCZOS)
            off = (fsz - inner) // 2
            canvas.paste(em_resized, (off, off), em_resized)
            canvas.save(fp)

    apk_tools.build_and_sign_apk(DEC, OUT, key_role="releasekey", copy_original=False)
    print("Built XNEON Home (TrebuchetQuickStep.apk) ->", OUT)


if __name__ == "__main__":
    main()
