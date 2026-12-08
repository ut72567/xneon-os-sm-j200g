#!/usr/bin/env python3
"""Transform and rebuild Settings.apk with XNEON branding, dark surfaces, icons, and top-level XNEON links."""

import math
import os
import sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(__file__))
import apk_tools

WORK = "/workspace/xneon-os-sm-j200g/XNEON-OS/work"
DEC = os.path.join(WORK, "dec/Settings")
OUT = os.path.join(WORK, "apks_built/Settings.apk")
PRIVAPP_XML_OUT = os.path.join(WORK, "privapp_whitelist_com.xneon.experience.xml")


def draw_xneon_gear(size: int) -> Image.Image:
    ss = 512
    img = Image.new("RGBA", (ss, ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    cx = cy = ss / 2.0
    r_outer = ss * 0.27
    r_inner = ss * 0.21
    # 8 precision gear teeth
    pts = []
    for i in range(16):
        a0 = math.radians(i * 22.5 - 5.5)
        a1 = math.radians(i * 22.5 + 5.5)
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + math.cos(a0) * r, cy + math.sin(a0) * r))
        pts.append((cx + math.cos(a1) * r, cy + math.sin(a1) * r))
    d.polygon(pts, fill=(0, 229, 255, 255))
    # Dark inner ring & glowing core
    r_hole = ss * 0.14
    d.ellipse([cx - r_hole, cy - r_hole, cx + r_hole, cy + r_hole], fill=(11, 14, 20, 255))
    r_core = ss * 0.065
    d.ellipse([cx - r_core, cy - r_core, cx + r_core, cy + r_core], fill=(0, 245, 160, 255))
    return img.resize((size, size), Image.LANCZOS)


def main():
    if not os.path.exists(DEC):
        apk_tools.decode_apk(os.path.join(WORK, "apks_orig/Settings.apk"), DEC)

    # 1. Top-level Settings entries (add XNEON Features + About XNEON OS)
    tl_p = os.path.join(DEC, "res/xml/top_level_settings.xml")
    tl_xml = '''<?xml version="1.0" encoding="utf-8"?>
<PreferenceScreen android:key="top_level_settings"
  xmlns:android="http://schemas.android.com/apk/res/android" xmlns:settings="http://schemas.android.com/apk/res-auto">
    <Preference android:icon="@drawable/ic_homepage_display" android:title="XNEON Features" android:key="top_level_xneon_features" android:summary="Accent colors, OLED theme, fonts, status bar &amp; tuning" android:order="-130">
        <intent android:targetPackage="com.xneon.experience" android:targetClass="com.xneon.experience.FeaturesActivity" />
    </Preference>
    <Preference android:icon="@drawable/ic_homepage_network" android:title="@string/network_dashboard_title" android:key="top_level_network" android:summary="@string/summary_placeholder" android:order="-120" android:fragment="com.android.settings.network.NetworkDashboardFragment" settings:controller="com.android.settings.network.TopLevelNetworkEntryPreferenceController" />
    <Preference android:icon="@drawable/ic_homepage_connected_device" android:title="@string/connected_devices_dashboard_title" android:key="top_level_connected_devices" android:summary="@string/summary_placeholder" android:order="-110" android:fragment="com.android.settings.connecteddevice.ConnectedDeviceDashboardFragment" settings:controller="com.android.settings.connecteddevice.TopLevelConnectedDevicesPreferenceController" />
    <Preference android:icon="@drawable/ic_homepage_apps" android:title="@string/app_and_notification_dashboard_title" android:key="top_level_apps_and_notifs" android:summary="@string/app_and_notification_dashboard_summary" android:order="-100" android:fragment="com.android.settings.applications.AppAndNotificationDashboardFragment" />
    <Preference android:icon="@drawable/ic_homepage_battery" android:title="@string/power_usage_summary_title" android:key="top_level_battery" android:summary="@string/summary_placeholder" android:order="-90" android:fragment="com.android.settings.fuelgauge.PowerUsageSummary" settings:controller="com.android.settings.fuelgauge.TopLevelBatteryPreferenceController" />
    <Preference android:icon="@drawable/ic_homepage_display" android:title="@string/display_settings" android:key="top_level_display" android:summary="@string/summary_placeholder" android:order="-80" android:fragment="com.android.settings.DisplaySettings" settings:controller="com.android.settings.display.TopLevelDisplayPreferenceController" />
    <Preference android:icon="@drawable/ic_homepage_sound" android:title="@string/sound_settings" android:key="top_level_sound" android:summary="@string/sound_dashboard_summary" android:order="-70" android:fragment="com.android.settings.notification.SoundSettings" />
    <Preference android:icon="@drawable/ic_homepage_storage" android:title="@string/storage_settings" android:key="top_level_storage" android:summary="@string/summary_placeholder" android:order="-60" android:fragment="com.android.settings.deviceinfo.StorageSettings" settings:controller="com.android.settings.deviceinfo.TopLevelStoragePreferenceController" />
    <Preference android:icon="@drawable/ic_homepage_privacy" android:title="@string/privacy_dashboard_title" android:key="top_level_privacy" android:summary="@string/privacy_dashboard_summary" android:order="-55" android:fragment="com.android.settings.privacy.PrivacyDashboardFragment" />
    <Preference android:icon="@drawable/ic_homepage_location" android:title="@string/location_settings_title" android:key="top_level_location" android:summary="@string/location_settings_loading_app_permission_stats" android:order="-50" android:fragment="com.android.settings.location.LocationSettings" settings:controller="com.android.settings.location.TopLevelLocationPreferenceController" />
    <Preference android:icon="@drawable/ic_homepage_security" android:title="@string/security_settings_title" android:key="top_level_security" android:summary="@string/summary_placeholder" android:order="-40" android:fragment="com.android.settings.security.SecuritySettings" settings:controller="com.android.settings.security.TopLevelSecurityEntryPreferenceController" />
    <Preference android:icon="@drawable/ic_homepage_accounts" android:title="@string/account_dashboard_title" android:key="top_level_accounts" android:summary="@string/summary_placeholder" android:order="-30" android:fragment="com.android.settings.accounts.AccountDashboardFragment" settings:controller="com.android.settings.accounts.TopLevelAccountEntryPreferenceController" />
    <Preference android:icon="@drawable/ic_homepage_accessibility" android:title="@string/accessibility_settings" android:key="top_level_accessibility" android:summary="@string/accessibility_settings_summary" android:order="-20" android:fragment="com.android.settings.accessibility.AccessibilitySettings" settings:controller="com.android.settings.accessibility.TopLevelAccessibilityPreferenceController" />
    <Preference android:icon="@drawable/ic_homepage_system_dashboard" android:title="@string/header_category_system" android:key="top_level_system" android:summary="@string/system_dashboard_summary" android:order="10" android:fragment="com.android.settings.system.SystemDashboardFragment" />
    <Preference android:icon="@drawable/ic_homepage_about" android:title="@string/about_settings" android:key="top_level_about_device" android:summary="@string/summary_placeholder" android:order="20" android:fragment="com.android.settings.deviceinfo.aboutphone.MyDeviceInfoFragment" settings:controller="com.android.settings.deviceinfo.aboutphone.TopLevelAboutDevicePreferenceController" />
    <Preference android:icon="@drawable/ic_homepage_about" android:title="About XNEON OS" android:key="top_level_about_xneon" android:summary="XNEON OS 1.0 • XNEON Technologies • WE INVENT." android:order="25">
        <intent android:targetPackage="com.xneon.experience" android:targetClass="com.xneon.experience.MainActivity" />
    </Preference>
    <Preference android:icon="@drawable/ic_homepage_support" android:title="@string/page_tab_title_support" android:key="top_level_support" android:summary="@string/support_summary" android:order="100" settings:controller="com.android.settings.support.SupportPreferenceController" />
</PreferenceScreen>
'''
    open(tl_p, "w", encoding="utf-8").write(tl_xml)

    # 2. Colors & XNEON homepage badge palette
    colors_p = os.path.join(DEC, "res/values/colors.xml")
    ctxt = open(colors_p, "r", encoding="utf-8").read()
    color_repls = {
        'name="homepage_about_background">#6f86da': 'name="homepage_about_background">#00b8d4',
        'name="homepage_accessibility_background">#5011c1': 'name="homepage_accessibility_background">#7c4dff',
        'name="homepage_accounts_background">#f15b8d': 'name="homepage_accounts_background">#ff4d6d',
        'name="homepage_app_and_notification_background">#ff7e0f': 'name="homepage_app_and_notification_background">#ff8f00',
        'name="homepage_battery_background">#258982': 'name="homepage_battery_background">#00c896',
        'name="homepage_connected_device_background">#72b70f': 'name="homepage_connected_device_background">#00e5ff',
        'name="homepage_display_background">#ffa727': 'name="homepage_display_background">#00e5ff',
        'name="homepage_generic_icon_background">#1a73e8': 'name="homepage_generic_icon_background">#00b8d4',
        'name="homepage_location_background">#2ec7dc': 'name="homepage_location_background">#00b8d4',
        'name="homepage_network_background">#2196f3': 'name="homepage_network_background">#0091ea',
        'name="homepage_privacy_background">#5e97f6': 'name="homepage_privacy_background">#2979ff',
        'name="homepage_security_background">#0f9d58': 'name="homepage_security_background">#00c853',
        'name="homepage_sound_background">#01b1af': 'name="homepage_sound_background">#00bfa5',
        'name="homepage_storage_background">#c14ce6': 'name="homepage_storage_background">#9d6bff',
        'name="homepage_support_background">#26459c': 'name="homepage_support_background">#1a2130',
        'name="homepage_system_background">#9e9e9e': 'name="homepage_system_background">#455a64',
    }
    for old, new in color_repls.items():
        ctxt = ctxt.replace(old, new)
    open(colors_p, "w", encoding="utf-8").write(ctxt)

    ncolors_p = os.path.join(DEC, "res/values-night/colors.xml")
    ntxt = open(ncolors_p, "r", encoding="utf-8").read()
    night_repls = {
        'name="contextual_card_background">@android:color/material_grey_900': 'name="contextual_card_background">#ff0b0e14',
        'name="dialog_background">@android:color/material_grey_800': 'name="dialog_background">#ff121722',
        'name="homepage_card_dismissal_background">@android:color/material_grey_900': 'name="homepage_card_dismissal_background">#ff0b0e14',
        'name="notification_importance_button_selected">#aecbfa': 'name="notification_importance_button_selected">#ff00e5ff',
        'name="notification_importance_selection_bg">@android:color/material_grey_800': 'name="notification_importance_selection_bg">#ff121722',
        'name="search_bar_background">@android:color/material_grey_800': 'name="search_bar_background">#ff121722',
    }
    for old, new in night_repls.items():
        ntxt = ntxt.replace(old, new)
    open(ncolors_p, "w", encoding="utf-8").write(ntxt)

    # 3. Strings
    str_p = os.path.join(DEC, "res/values/strings.xml")
    stxt = open(str_p, "r", encoding="utf-8").read()
    str_repls = {
        '<string name="settings_label">Settings</string>': '<string name="settings_label">XNEON Settings</string>',
        '<string name="search_menu">Search settings</string>': '<string name="search_menu">Search XNEON Settings</string>',
        '<string name="lineagelicense_title">LineageOS legal</string>': '<string name="lineagelicense_title">XNEON &amp; Open-Source Legal</string>',
    }
    for old, new in str_repls.items():
        stxt = stxt.replace(old, new)
    open(str_p, "w", encoding="utf-8").write(stxt)

    # 4. Settings Launcher Icons (dark #0B0E14 background + XNEON cyan gear foreground)
    buckets = {"mipmap-mdpi": 108, "mipmap-hdpi": 162, "mipmap-xhdpi": 216, "mipmap-xxhdpi": 324, "mipmap-xxxhdpi": 432}
    for mdir, sz in buckets.items():
        bg_p = os.path.join(DEC, "res", mdir, "ic_background.png")
        fg_p = os.path.join(DEC, "res", mdir, "ic_foreground.png")
        if os.path.exists(bg_p):
            Image.new("RGBA", (sz, sz), (11, 14, 20, 255)).save(bg_p)
        if os.path.exists(fg_p):
            draw_xneon_gear(sz).save(fg_p)

    # 5. Write privapp-permissions whitelist for com.xneon.experience
    open(PRIVAPP_XML_OUT, "w", encoding="utf-8").write('''<?xml version="1.0" encoding="utf-8"?>
<permissions>
    <privapp-permissions package="com.xneon.experience">
        <permission name="android.permission.BATTERY_STATS" />
        <permission name="android.permission.CHANGE_OVERLAY_PACKAGES" />
        <permission name="android.permission.MODIFY_DAY_NIGHT_MODE" />
        <permission name="android.permission.WRITE_SECURE_SETTINGS" />
    </privapp-permissions>
</permissions>
''')

    apk_tools.build_and_sign_apk(DEC, OUT, key_role="platform", copy_original=False)
    print("Built XNEON Settings ->", OUT)


if __name__ == "__main__":
    main()
