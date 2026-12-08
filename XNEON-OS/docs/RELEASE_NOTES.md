# XNEON OS 1.0 Release Notes (`SM-J200G`)

**Release Tag:** `v1.0`  
**Package:** `XNEON-OS-1.0-SM-J200G.zip`  
**Size:** `474,240,994` bytes (~453 MiB)  
**SHA-256:** `8a104805597953d6970d3a4296e29028805e5852d136d649317fc9856c5cfd08`  
**Target Device:** Samsung Galaxy J2 (`SM-J200G` / `j2ltedd`, compatible with unified `j2lte` asserts `j2lte,j2ltedd,j2ltedx`)  
**Base:** Android 10 (API 29, `QQ3A.200805.001`) / LineageOS 17.1 (`20210720`)  

---

## What's Included in XNEON OS 1.0

### 1. Native XNEON Experience (`XneonExperience.apk`)
- **About XNEON OS (`MainActivity` + `SubpageActivity`):** Live system/build/kernel/memory/display readout and dedicated subpages covering XNEON Technologies, Development Team, Open Source & Licenses, Version Info, and System Hardware.
- **XNEON Features (`FeaturesActivity`):** Controls backed by Android 10 `UiModeManager`, `OverlayManager`, `Settings.Global`/`Settings.System`, and `PowerManager` (OLED Dark Mode, 5 XNEON accent color overlays, font & icon-shape switching, window/transition/animator scale presets, and power controls).

### 2. RRO Overlays (8 APKs)
- `XneonFrameworkOverlay.apk` (static framework defaults & dark mode)
- `XneonOledBlack.apk`
- `XneonIconShapePrism.apk`
- `XneonAccentCyan.apk`, `XneonAccentEmerald.apk`, `XneonAccentViolet.apk`, `XneonAccentSolar.apk`, `XneonAccentCrimson.apk`

### 3. Transformed System & Core APKs (16 Rebuilt APKs)
- Framework & System UI: `framework-res.apk`, `SystemUI.apk`, `Settings.apk`, `TrebuchetQuickStep.apk` (`XNEON Home`)
- Setup, Customization & Telemetry Hardening: `LineageSetupWizard.apk`, `LineageParts.apk` (telemetry components disabled), `Backgrounds.apk`, `AudioFX.apk`, `DocumentsUI.apk`, `PackageInstaller.apk`
- Core User Apps: `DeskClock.apk`, `ExactCalculator.apk`, `Jelly.apk`, `Recorder.apk`, `messaging.apk`, `Eleven.apk`
- Removed dead `Updater` APK and its priv-app whitelist.
- Re-signed 126 untouched platform/testkey/shared APKs with XNEON OS release keys (`platform`, `releasekey`, `shared`), while keeping 7 `networkstack` / `media` provider APKs consistent with `plat_mac_permissions.xml`.

### 4. Visual, Boot & Audio Identity
- Custom `bootanimation.zip` (`540x240 @ 30fps`, `ZIP_STORED`)
- Original XNEON wallpapers (`default_wallpaper_540.png`, `default_wallpaper_1080.png`, and curated dark/abstract/nature/space/urban wallpapers)
- Synthesized OGG Vorbis ringtone (`Xneon_Pulse.ogg`), notification (`Xneon_Chime.ogg`), alarm (`Xneon_Horizon.ogg`), and UI effects (`Effect_Tick.ogg`, `Lock.ogg`, `Unlock.ogg`, `ChargingStarted.ogg`, `LowBattery.ogg`)

### 5. Security & System Properties
- `ro.build.tags=release-keys`, `ro.secure=1`, `ro.adb.secure=1`, `ro.debuggable=0`
- `ro.product.system.model=SM-J200G` (with `j2lte` device/HAL compatibility intact)
- `ro.xneon.version=1.0`, `ro.xneon.release=XNEON OS 1.0`, `ro.xneon.philosophy=WE INVENT.`

---

## Known Limitations

- **Offline Build Environment:** Verification covers static, cryptographic, `e2fsck -fn`, SELinux extended attributes, APK signature/`sharedUserId` consistency, and block-OTA reconstruction checks on the host. Live hardware testing on a physical `SM-J200G` has not been performed in this workspace.
