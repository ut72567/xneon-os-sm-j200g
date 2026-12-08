#!/usr/bin/env python3
"""Stage 8: Brand, theme, and harden core XNEON OS system applications."""

import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(__file__))
import apk_tools

WORK = "/workspace/xneon-os-sm-j200g/XNEON-OS/work"
ORIG = os.path.join(WORK, "apks_orig")
BUILT = os.path.join(WORK, "apks_built")
DEC_ROOT = os.path.join(WORK, "dec")


def patch_common_palette(dec_dir: str):
    """Align common Material/Lineage teal/blue accent and dark surface tokens to XNEON tokens."""
    for rel in ("res/values/colors.xml", "res/values-night/colors.xml"):
        p = os.path.join(dec_dir, rel)
        if not os.path.exists(p):
            continue
        txt = open(p, "r", encoding="utf-8").read()
        repls = {
            "#167c80": "#00e5ff",
            "#ff167c80": "#ff00e5ff",
            "#ff80cbc4": "#ff00e5ff",
            "#ff008577": "#ff008ba3",
            "#ff009688": "#ff00b8d4",
            "#ff00796b": "#ff008ba3",
            "#ff1a73e8": "#ff00b8d4",
            "#ff8ab4f8": "#ff00e5ff",
            "#ff212121": "#ff05070b",
            "#ff303030": "#ff0b0e14",
            "#ff424242": "#ff121722",
            "#ff202124": "#ff05070b",
            "#ff3c4043": "#ff121722",
            "#141414": "#05070b",
        }
        for old, new in repls.items():
            txt = txt.replace(old, new)
        open(p, "w", encoding="utf-8").write(txt)


def transform_setup_wizard():
    dec = os.path.join(DEC_ROOT, "LineageSetupWizard")
    apk_tools.decode_apk(os.path.join(ORIG, "LineageSetupWizard.apk"), dec)

    str_p = os.path.join(dec, "res/values/strings.xml")
    stxt = open(str_p, "r", encoding="utf-8").read()
    stxt = stxt.replace('<string name="os_name">LineageOS</string>', '<string name="os_name">XNEON OS</string>')
    stxt = stxt.replace('<string name="setup_services">LineageOS features</string>',
                        '<string name="setup_services">XNEON OS Features</string>')
    stxt = stxt.replace("LineageOS phone", "XNEON OS device")
    stxt = stxt.replace("LineageOS's", "XNEON OS")
    stxt = stxt.replace("to LineageOS.", "for diagnostics.")
    open(str_p, "w", encoding="utf-8").write(stxt)

    patch_common_palette(dec)
    apk_tools.build_and_sign_apk(dec, os.path.join(BUILT, "LineageSetupWizard.apk"), key_role="platform")
    shutil.rmtree(dec)
    print("Built LineageSetupWizard.apk")


def transform_lineage_parts():
    dec = os.path.join(DEC_ROOT, "LineageParts")
    apk_tools.decode_apk(os.path.join(ORIG, "LineageParts.apk"), dec)

    # Disable LineageStats telemetry components cleanly in AndroidManifest.xml
    mf_p = os.path.join(dec, "AndroidManifest.xml")
    mtxt = open(mf_p, "r", encoding="utf-8").read()
    for comp in ("ReportingServiceManager", "ReportingService", "StatsUploadJobService"):
        mtxt = re.sub(
            rf'(<(?:receiver|service)\b[^>]*android:name="[^"]*{comp}"[^>]*?)android:enabled="true"',
            r'\1android:enabled="false"',
            mtxt,
        )
        # If StatsUploadJobService lacked android:enabled, inject android:enabled="false"
        if f'{comp}"' in mtxt and f'{comp}"' in mtxt:
            mtxt = re.sub(
                rf'(<service\b(?![^>]*android:enabled=)[^>]*android:name="[^"]*{comp}")',
                r'\1 android:enabled="false"',
                mtxt,
            )
    open(mf_p, "w", encoding="utf-8").write(mtxt)

    str_p = os.path.join(dec, "res/values/strings.xml")
    stxt = open(str_p, "r", encoding="utf-8").read()
    stxt = stxt.replace('<string name="lineageparts_title">LineageOS Settings</string>',
                        '<string name="lineageparts_title">XNEON System Controls</string>')
    stxt = stxt.replace('<string name="privacy_settings_category">LineageOS</string>',
                        '<string name="privacy_settings_category">XNEON OS</string>')
    stxt = stxt.replace('<string name="egg_title">LineageOS Easter Egg</string>',
                        '<string name="egg_title">XNEON OS Easter Egg</string>')
    open(str_p, "w", encoding="utf-8").write(stxt)

    patch_common_palette(dec)
    apk_tools.build_and_sign_apk(dec, os.path.join(BUILT, "LineageParts.apk"), key_role="platform")
    shutil.rmtree(dec)
    print("Built LineageParts.apk (telemetry disabled)")


def transform_user_app(name: str, key_role: str, label_repls: dict):
    dec = os.path.join(DEC_ROOT, name)
    apk_tools.decode_apk(os.path.join(ORIG, f"{name}.apk"), dec)
    patch_common_palette(dec)

    str_p = os.path.join(dec, "res/values/strings.xml")
    if os.path.exists(str_p) and label_repls:
        stxt = open(str_p, "r", encoding="utf-8").read()
        for old, new in label_repls.items():
            stxt = stxt.replace(old, new)
        open(str_p, "w", encoding="utf-8").write(stxt)

    out_apk = os.path.join(BUILT, f"{name}.apk")
    apk_tools.build_and_sign_apk(dec, out_apk, key_role=key_role)
    shutil.rmtree(dec)
    print(f"Built {name}.apk")


def main():
    os.makedirs(BUILT, exist_ok=True)
    # Clean any partial dec dirs
    if os.path.exists(DEC_ROOT):
        for d in os.listdir(DEC_ROOT):
            shutil.rmtree(os.path.join(DEC_ROOT, d))

    if not os.path.exists(os.path.join(BUILT, "LineageSetupWizard.apk")):
        transform_setup_wizard()
    if not os.path.exists(os.path.join(BUILT, "LineageParts.apk")):
        transform_lineage_parts()

    apps = [
        ("Jelly", "releasekey", {">Browser<": ">XNEON Browser<"}),
        ("Eleven", "releasekey", {">Music<": ">XNEON Music<"}),
        ("DeskClock", "releasekey", {}),
        ("ExactCalculator", "releasekey", {}),
        ("messaging", "releasekey", {}),
        ("Recorder", "releasekey", {}),
        ("AudioFX", "platform", {}),
        ("DocumentsUI", "platform", {}),
        ("PackageInstaller", "platform", {}),
    ]
    for name, role, repls in apps:
        if os.path.exists(os.path.join(BUILT, f"{name}.apk")):
            print(f"Skipping already built {name}.apk")
            continue
        transform_user_app(name, role, repls)


if __name__ == "__main__":
    main()
