#!/usr/bin/env python3
"""Transform and rebuild SystemUI.apk with XNEON Lock Screen, Status Bar, QS, Notifications, and Recents."""

import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import apk_tools

WORK = "/workspace/xneon-os-sm-j200g/XNEON-OS/work"
DEC = os.path.join(WORK, "dec/SystemUI")
OUT = os.path.join(WORK, "apks_built/SystemUI.apk")


def main():
    if not os.path.exists(DEC):
        apk_tools.decode_apk(os.path.join(WORK, "apks_orig/SystemUI.apk"), DEC)

    # 1. Colors (base + night)
    colors_p = os.path.join(DEC, "res/values/colors.xml")
    ctxt = open(colors_p, "r", encoding="utf-8").read()
    color_repls = {
        'name="GM2_blue_200">#aecbfa': 'name="GM2_blue_200">#80f2ff',
        'name="GM2_blue_300">#8ab4f8': 'name="GM2_blue_300">#00e5ff',
        'name="GM2_blue_600">#1a73e8': 'name="GM2_blue_600">#00b8d4',
        'name="GM2_blue_700">#1967d2': 'name="GM2_blue_700">#008ba3',
        'name="GM2_grey_700">#5f6368': 'name="GM2_grey_700">#1a2130',
        'name="GM2_grey_800">#3c4043': 'name="GM2_grey_800">#121722',
        'name="GM2_grey_900">#202124': 'name="GM2_grey_900">#05070b',
        'name="qs_tile_disabled_color">#9e9e9e': 'name="qs_tile_disabled_color">#64748b',
        'name="qs_tile_divider">#29ffffff': 'name="qs_tile_divider">#2600e5ff',
        'name="remote_input_accent">#eeeeee': 'name="remote_input_accent">#00e5ff',
        'name="preference_fallback_accent_color">#ff008577': 'name="preference_fallback_accent_color">#ff00e5ff',
    }
    for old, new in color_repls.items():
        ctxt = ctxt.replace(old, new)
    open(colors_p, "w", encoding="utf-8").write(ctxt)

    ncolors_p = os.path.join(DEC, "res/values-night/colors.xml")
    ntxt = open(ncolors_p, "r", encoding="utf-8").read()
    night_repls = {
        'name="biometric_dialog_accent">#ff80cbc4': 'name="biometric_dialog_accent">#ff00e5ff',
        'name="notification_divider_color">#212121': 'name="notification_divider_color">#1d2636',
        'name="notification_shade_background_color">@color/GM2_grey_900': 'name="notification_shade_background_color">#000000',
        'name="qs_customize_background">@color/GM2_grey_900': 'name="qs_customize_background">#05070b',
        'name="qs_customize_decoration">@color/GM2_grey_800': 'name="qs_customize_decoration">#121722',
    }
    for old, new in night_repls.items():
        ntxt = ntxt.replace(old, new)
    open(ncolors_p, "w", encoding="utf-8").write(ntxt)

    # 2. QS panel surface & drag handle drawables
    qs_bg_col_p = os.path.join(DEC, "res/color/qs_background_dark.xml")
    open(qs_bg_col_p, "w", encoding="utf-8").write('''<?xml version="1.0" encoding="utf-8"?>
<selector xmlns:android="http://schemas.android.com/apk/res/android">
    <item android:color="#ff0b0e14" />
</selector>
''')

    qs_bg_p = os.path.join(DEC, "res/drawable/qs_background_primary.xml")
    open(qs_bg_p, "w", encoding="utf-8").write('''<?xml version="1.0" encoding="utf-8"?>
<inset xmlns:android="http://schemas.android.com/apk/res/android">
    <shape>
        <solid android:color="@color/qs_background_dark" />
        <stroke android:width="1.0dp" android:color="#ff222c3f" />
        <corners android:radius="14.0dp" />
    </shape>
</inset>
''')

    drag_p = os.path.join(DEC, "res/drawable/qs_footer_drag_handle.xml")
    open(drag_p, "w", encoding="utf-8").write('''<?xml version="1.0" encoding="utf-8"?>
<shape android:shape="rectangle" xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#9900e5ff" />
    <corners android:radius="2.0dp" />
</shape>
''')

    # 3. XNEON Lock-Screen Clock Switch (adds clean XNEON cyan accent underline bar)
    kg_clock_p = os.path.join(DEC, "res/layout/keyguard_clock_switch.xml")
    open(kg_clock_p, "w", encoding="utf-8").write('''<?xml version="1.0" encoding="utf-8"?>
<com.android.keyguard.KeyguardClockSwitch
    android:layout_gravity="center|top"
    android:id="@id/keyguard_clock_container"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    xmlns:android="http://schemas.android.com/apk/res/android">
    <FrameLayout
        android:layout_gravity="center_horizontal"
        android:id="@id/clock_view"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_alignParentTop="true">
        <TextClock
            android:textColor="?wallpaperTextColor"
            android:gravity="center_horizontal"
            android:layout_gravity="center_horizontal"
            android:id="@id/default_clock_view"
            android:paddingBottom="@dimen/title_clock_padding"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:singleLine="true"
            android:format12Hour="@string/keyguard_widget_12_hours_format"
            android:format24Hour="@string/keyguard_widget_24_hours_format"
            android:elegantTextHeight="false"
            android:letterSpacing="0.04"
            style="@style/widget_big" />
        <TextClock
            android:textColor="?wallpaperTextColor"
            android:gravity="center_horizontal"
            android:layout_gravity="center|bottom"
            android:id="@id/default_clock_view_bold"
            android:visibility="invisible"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:singleLine="true"
            android:format12Hour="@string/keyguard_widget_12_hours_format"
            android:format24Hour="@string/keyguard_widget_24_hours_format"
            android:elegantTextHeight="false"
            android:letterSpacing="0.04"
            style="@style/widget_title_bold" />
        <View
            android:layout_gravity="center_horizontal|bottom"
            android:background="#cc00e5ff"
            android:layout_width="36.0dp"
            android:layout_height="2.0dp"
            android:layout_marginBottom="4.0dp" />
    </FrameLayout>
    <include
        android:id="@id/keyguard_status_area"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_below="@id/clock_view"
        layout="@layout/keyguard_status_area" />
</com.android.keyguard.KeyguardClockSwitch>
''')

    # 4. Strings: XNEON clock title + SM-J200G hardware-verified QS tiles
    str_p = os.path.join(DEC, "res/values/strings.xml")
    stxt = open(str_p, "r", encoding="utf-8").read()
    stxt = stxt.replace('<string name="clock_title_lineage">LineageOS</string>',
                        '<string name="clock_title_lineage">XNEON</string>')
    stxt = stxt.replace(
        '<string name="quick_settings_tiles_default">wifi,bt,dnd,flashlight,rotation,battery,cell,airplane,cast</string>',
        '<string name="quick_settings_tiles_default">wifi,bt,cell,flashlight,dnd,dark,saver,rotation,location,airplane</string>',
    )
    open(str_p, "w", encoding="utf-8").write(stxt)

    apk_tools.build_and_sign_apk(DEC, OUT, key_role="platform", copy_original=False)
    print("Built XNEON SystemUI ->", OUT)


if __name__ == "__main__":
    main()
