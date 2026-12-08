# XNEON OS — Modification & Transformation Plan

## 1. Engineering Scope & Honesty Boundary

Because full AOSP/LineageOS 17.1 C++/Java platform source and kernel source are **not** present in the workspace, XNEON OS 1.0 is engineered using a **hybrid ROM transformation + native Android 10 APK compilation pipeline** on top of the verified `lineage-17.1-20210720-UNOFFICIAL-j2lte.zip` baseline:

- **What CAN and WILL be genuinely transformed & compiled:**
  1. **Native Android 10 Java Applications (`javac` + API 29 `android.jar` + `aapt2` + `dx` + `apksigner`):**
     - `XneonExperience.apk` (`com.xneon.experience`, `android.uid.system` privileged app): Houses the first-class **About XNEON OS** suite (including all 5 subpages A–E reading live system properties, `/proc/version`, `/proc/meminfo`, CPU/ABI/display specs, and `NOTICE.html.gz`) and the **XNEON Features** control center backed by real `Settings.System` / `Settings.Global` / `OverlayManager` (`cmd overlay`) / animation-scale / display-density & power controls.
  2. **Runtime Resource Overlays (RRO APKs compiled via `apktool`/`aapt2`):**
     - `XneonFrameworkOverlay.apk` (default XNEON OLED dark system surfaces, Electric Cyan `#00E5FF` accent, XNEON branding strings/dialogs, restrained animation curves)
     - `XneonSystemUIOverlay.apk` & `XneonSettingsOverlay.apk`
     - Selectable XNEON Accent Overlays (`XneonAccentCyan`, `XneonAccentEmerald`, `XneonAccentViolet`, `XneonAccentSolar`, `XneonAccentCrimson`)
     - XNEON Icon Pack & Font Overlays
  3. **Deep System APK Customizations (`apktool 3.0.3` + `aapt2` + `smali` + `zipalign` + `apksigner`):**
     - `framework-res.apk`: XNEON default wallpaper, system dark surface colors, Electric Cyan accent defaults, OS branding strings (preserving legal/upstream strings where required), low-RAM animation/surface defaults.
     - `SystemUI.apk`: XNEON OLED Quick Settings tiles & panel styling, Electric Cyan active tiles, brightness slider, dark notification shade & card surfaces, status bar spacing/clock/battery styling, XNEON lock-screen clock/date/battery typography & layout, clean recent-apps styling.
     - `Settings.apk`: XNEON Settings redesign (OLED black/graphite theme, custom XNEON category icons, top-level **XNEON Features** and **About XNEON OS** entries wired directly into `XneonExperience` Activities, removing/replacing Lineage branding in user-facing Settings headers/about screens).
     - `TrebuchetQuickStep.apk` (`XNEON Home`): XNEON launcher identity, dark drawer/search styling, 4x5 grid tuned for 540x960, XNEON icon & clock/date widget styling.
     - `LineageSetupWizard.apk` -> branded XNEON Welcome / Setup experience; `ThemePicker.apk` & `Backgrounds.apk` -> populated with original XNEON wallpapers and accent presets; core apps (`DeskClock`, `ExactCalculator`, `Etar`, `Jelly`, `Gallery2`, `Eleven`, `messaging`, `Dialer`, `Contacts`, `DocumentsUI`, `PackageInstaller`, `AudioFX`, `Snap`, `Recorder`) -> XNEON labels, dark-first colors, and consistent XNEON launcher icons.
  4. **Boot, Audio & Visual Assets:**
     - Original `bootanimation.zip` (`540x220 @ 30fps`, `STORE` ZIP) featuring XNEON emblem + `WE INVENT.`
     - Original XNEON wallpapers (`540x960` / `1080x1920`)
     - Original synthesized XNEON OGG Vorbis ringtone, notification, alarm, and UI sounds
  5. **System Properties, Performance & Security:**
     - `system/build.prop`, `system/product/build.prop`, `default.prop`: XNEON OS 1.0 identity (`ro.xneon.*`), production signing tags (`release-keys`), hardened `ro.adb.secure=1` and `ro.secure=1`, `SM-J200G` model identity while preserving `j2lte` device/HAL compatibility, and clean `init.xneon.rc` low-RAM tuning without altering kernel/voltage/thermal tables.
  6. **Cryptographic Signing & Block-OTA Packaging:**
     - Dedicated XNEON OS RSA-2048 release keys (`platform`, `releasekey`, `shared`, `media`), synchronized `plat_mac_permissions.xml` and `otacerts.zip`, stale `oat/` cleanup for modified APKs, `debugfs` ext4 injection preserving `uid`/`gid`/`mode` and `security.selinux` xattrs, `e2fsck -fn` validation, `img2sdat` v4 + Brotli compression, and SignApk whole-ZIP signing of `XNEON-OS-1.0-SM-J200G.zip`.

- **What CANNOT be rebuilt from source without the AOSP/kernel source tree (and is therefore preserved untouched from the verified baseline):**
  - Linux kernel (`boot.img` `zImage`) and SAR `init` binary
  - Compiled SELinux binary policies (`sepolicy`, `precompiled_sepolicy`, `plat_sepolicy_and_mapping.sha256`)
  - Native C/C++ HALs, RIL (`libsec-ril.so`), `surfaceflinger`, `bootanimation` binary, and vendor blobs
  - Bootclasspath DEX/OAT (`framework.jar`, `services.jar`, `boot-*.art`/`.oat`) — kept untouched for maximum ART boot stability on 1 GB RAM; all framework-level branding and behavioral customizations are delivered through `framework-res.apk`, RRO overlays, `SystemUI.apk`, `Settings.apk`, `XneonExperience.apk`, and system properties.

## 2. Staged Execution Roadmap

- **Stage 0:** Inspection, baseline checksums, workspace & documentation (Current)
- **Stage 1:** XNEON Design System tokens, RRO overlay templates, XNEON signing keys & scripts
- **Stage 2:** Original XNEON `bootanimation.zip`, wallpapers, icons, and OGG audio assets
- **Stage 3:** `TrebuchetQuickStep` (XNEON Home) & Lock Screen transformation
- **Stage 4:** `SystemUI.apk` full OLED/Cyan transformation (Status Bar, QS, Notifications, Recents, Nav)
- **Stage 5–7:** Native `XneonExperience.apk` (About XNEON OS + XNEON Features) + `Settings.apk` complete redesign
- **Stage 8:** Core system applications branding & theming audit
- **Stage 9:** Performance, memory (`low_ram`), and security (`ro.adb.secure=1`, `release-keys`) hardening
- **Stage 10–12:** Full `system.img` assembly, `e2fsck` + static verification suite, `XNEON-OS-1.0-SM-J200G.zip` packaging, and release documentation
