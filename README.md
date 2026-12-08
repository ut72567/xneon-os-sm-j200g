# XNEON OS 1.0 — Samsung Galaxy J2 (`SM-J200G` / `j2lte`)

**Organization:** XNEON Technologies  
**Founder & CEO / Lead Developer:** Shivansh Ranjan Tripathi  
**Philosophy:** `WE INVENT.`  
**Target Device:** Samsung Galaxy J2 (2015) — `SM-J200G` (`j2ltedd`, unified `j2lte` platform)  
**Platform Base:** Android 10 (API 29, `QQ3A.200805.001`) / LineageOS 17.1 (`20210720`)  

---

## Download Release ZIP

Download the signed recovery-flashable OTA package from the **GitHub Releases** page:

- **Latest Release:** [`XNEON-OS-1.0-SM-J200G.zip`](https://github.com/ut72567/xneon-os-sm-j200g/releases)
- **File Size:** `474,240,994` bytes (~453 MiB)
- **SHA-256:** `8a104805597953d6970d3a4296e29028805e5852d136d649317fc9856c5cfd08`

Verify the download before flashing:

```bash
sha256sum -c XNEON-OS/releases/SHA256SUMS
```

---

## Key Highlights

- **XNEON OLED Design System:** True OLED black (`#000000`) and dark graphite (`#0B0E14`, `#121722`) surfaces paired with Electric Cyan (`#00E5FF`) accents, tuned for the `SM-J200G` 540x960 Super AMOLED display and 1 GB RAM (`ro.config.low_ram=true`).
- **`XneonExperience.apk` (`com.xneon.experience`):** Native Android 10 privileged system app housing **About XNEON OS** (with live system/kernel/hardware telemetry and dedicated subpages) and **XNEON Features** (OLED dark mode, 5 XNEON accent color RRO overlays, fonts, icon shapes, animation scale presets, and power controls).
- **8 Runtime Resource Overlays (RROs):** `XneonFrameworkOverlay`, `XneonOledBlack`, `XneonIconShapePrism`, plus `XneonAccentCyan`, `XneonAccentEmerald`, `XneonAccentViolet`, `XneonAccentSolar`, and `XneonAccentCrimson`.
- **Transformed System UI, Launcher & Settings:** Customized `SystemUI.apk`, `TrebuchetQuickStep.apk` (`XNEON Home`), `Settings.apk`, `LineageSetupWizard.apk`, `LineageParts.apk` (telemetry components disabled), `Backgrounds.apk`, and core system apps.
- **Custom Boot & Audio Assets:** Original `540x240 @ 30fps` (`ZIP_STORED`) XNEON boot animation, custom XNEON wallpapers, and synthesized OGG Vorbis ringtone, notification, alarm, and UI audio.
- **Hardened Release Configuration & Signing:** Production build tags (`release-keys`), `ro.secure=1`, `ro.adb.secure=1`, `ro.debuggable=0`, dedicated XNEON RSA-2048 keys (`platform`, `releasekey`, `shared`, `media`), synchronized `plat_mac_permissions.xml` & `otacerts.zip`, and SignApk whole-file EOCD recovery signature.
- **Hardware Stability Preserved:** Original baseline Linux `3.10.108` kernel (`boot.img`), SAR `init`, compiled SELinux policy, RIL/modem blobs, Wi-Fi/BT firmware (`bcm43438A1`), and vendor HALs remain untouched.

---

## Flashing Instructions (TWRP Recovery)

> **Important Disclaimer:** No physical `SM-J200G` device was connected to the build host, so on-device hardware boot, cellular/RIL, Wi-Fi, Bluetooth, camera, audio, and sensors have **not** been tested on physical hardware. Always create a full **TWRP Nandroid + EFS backup** before flashing.

1. Ensure an unlocked bootloader and **TWRP** recovery for `j2lte` / `SM-J200G` are installed.
2. Boot into TWRP and make a full backup (`Boot`, `System`, `Data`, and **`EFS`**).
3. Copy `XNEON-OS-1.0-SM-J200G.zip` to internal storage or SD card (or use `adb sideload`).
4. For a clean install (recommended): **Wipe** -> Format/Wipe `Dalvik / ART Cache`, `Cache`, `System`, and `Data`.
5. **Install** -> select `XNEON-OS-1.0-SM-J200G.zip` -> swipe to flash.
6. Reboot System (first boot may take several minutes).

---

## Repository Structure

```text
XNEON-OS/
├── DEVICE_COMPATIBILITY.md   # SM-J200G hardware & compatibility analysis
├── assets/                   # Original bootanimation, wallpapers, icons, fonts & OGG audio
├── docs/                     # Baseline spec, modification plan, inventory, build status & release notes
├── keys/                     # Public X.509 certificates (private keys excluded via .gitignore)
├── releases/                 # SHA256SUMS manifest (flashable ZIP hosted in GitHub Releases)
├── scripts/                  # Reproducible APK, RRO, asset, ext4 & block-OTA build pipeline
├── source/                   # XNEON design tokens & native XneonExperience Java/XML source
└── tests/                    # Static, cryptographic, SELinux, ext4 & OTA verification suite
```

---

## Upstream Attribution

Built upon Android 10 (AOSP) and the `lineage-17.1-20210720-UNOFFICIAL-j2lte.zip` LineageOS 17.1 baseline for Samsung Galaxy J2 (`j2lte`).
