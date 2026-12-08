# XNEON OS — ROM Baseline Specification

## 1. Baseline Identity & Checksums

- **Source ZIP:** `lineage-17.1-20210720-UNOFFICIAL-j2lte.zip`
  - **SHA-256:** `c423687371f08ae86344b9f491f8bb866460e6f345370405fd6375f645eb8cbe`
- **Base OS:** LineageOS 17.1 (`ro.lineage.build.version=17.1`, `ro.lineage.version=17.1-20210720-UNOFFICIAL-j2lte`)
- **Android Version:** Android 10 (`ro.build.version.release=10`, API / SDK `29`, `QQ3A.200805.001`)
- **Security Patch Level:** `2021-07-05` (`ro.lineage.build.vendor_security_patch=2018-04-01`)
- **Build Date:** `Tue Jul 20 16:00:07 +03 2021` (`1626786007`)
- **Build Type / Tags:** `userdebug` / `test-keys` (original builder: `wecouldcalliteven@natsuki`)

## 2. Partition & Filesystem Layout

- **Architecture:** System-as-Root (SAR), non-Treble (`ro.treble.enabled=false`), `ro.vndk.version=29`, `ro.vndk.lite=true`
- **ABI:** 32-bit ARMv7-A (`armeabi-v7a,armeabi`), `ro.zygote=zygote32`, `cortex-a7`
- **Boot Partition (`boot.img`):**
  - **SHA-256:** `88ee0afb74a74e4f56caa0d367f5060e2c8cfe46fb3b2ed989038657c949f86d`
  - **Size:** 6,803,472 bytes (`page_size=2048`, `kernel=5,586,296`, `ramdisk=770,152`, `second=0`)
  - **Kernel:** `Linux version 3.10.108-lineageos-g2b91428be (nobody@android-build) (gcc version 4.8 (GCC) ) #1 SMP PREEMPT Tue Jul 20 16:41:04 +03 2021`
  - **Kernel Cmdline:** `buildvariant=userdebug`
  - **Boot Ramdisk:** Contains SAR early `init` (`1,376,320` bytes) + mountpoint dirs (`apex`, `debug_ramdisk`, `dev`, `mnt`, `proc`, `sys`)
- **System Partition (`system.img`):**
  - **SHA-256 (decompressed raw ext4):** `515d449d837ce45e2789dbf323935f37598526e9e611d93fb26b5ec9709513f7`
  - **SHA-256 (`system.new.dat.br`):** `56a71597f86ddc11762bc89ef728c8a3e9231c5332c44b693939d1bcac103eb8`
  - **Total Size:** 2,147,483,648 bytes (2.0 GiB, 524,288 x 4 KiB blocks, 131,072 inodes)
  - **Used / Free Space:** 268,164 blocks used (~1,047.5 MiB), 256,124 blocks free (~1,000.5 MiB); 3,845 used inodes / 127,227 free inodes
  - **Root Structure:** SAR root (`/`) holds `init`, `init*.rc`, `fstab.universal3475`, `default.prop`, `sepolicy`, `ueventd.universal3475.rc`, `/system`, and symlinks `/vendor -> /system/vendor`, `/product -> /system/product`, `/etc -> /system/etc`, `/bin -> /system/bin`

## 3. Baseline Application & Signature Inventory

149 APKs are present across `system/framework`, `system/app`, `system/priv-app`, `system/product/app`, `system/product/priv-app`, and `system/product/overlay` (total ~503.7 MB):

| Key Group | Original Cert SHA-256 Prefix | Count | SELinux `seinfo` (`plat_mac_permissions.xml`) | Representative APKs |
| --- | --- | --- | --- | --- |
| AOSP `platform` test-key | `c8a2e9bccf597c2f` | 70 | `platform` | `framework-res.apk`, `org.lineageos.platform-res.apk`, `Settings.apk`, `SystemUI.apk`, `LineageParts.apk`, `TeleService.apk`, `SamsungDoze.apk`, `Snap.apk`, `Gallery2.apk`, `LineageBlackTheme.apk` |
| AOSP `testkey` | `a40da80a59d170ca` | 65 | `default` | `TrebuchetQuickStep.apk`, `DeskClock.apk`, `Etar.apk`, `ExactCalculator.apk`, `Jelly.apk`, `messaging.apk`, `Eleven.apk`, `ThemePicker.apk`, `Backgrounds.apk`, `Updater.apk`, AOSP overlays |
| AOSP `shared` test-key | `28bbfe4a7b97e746` | 7 | `default` | `Contacts.apk`, `Dialer.apk`, `ContactsProvider.apk`, `BlockedNumberProvider.apk`, `CallLogBackup.apk`, `UserDictionaryProvider.apk`, `LatinIME.apk` |
| AOSP `media` test-key | `465983f7791f2abe` | 4 | `media` | `DownloadProvider.apk`, `DownloadProviderUi.apk`, `MediaProvider.apk`, `MtpDocumentsProvider.apk` |
| AOSP `networkstack` | `e1dbadce60dc080d` | 3 | `network_stack` | `NetworkStack.apk`, `NetworkPermissionConfig.apk`, `CaptivePortalLogin.apk` |

## 4. Hardware / Memory Baseline Configuration

- **LCD Density:** `ro.sf.lcd_density=240` (540x960 qHD Super AMOLED)
- **Low-RAM Flag:** `ro.config.low_ram=true`
- **ART Heap / Dexopt:** `dalvik.vm.heapstartsize=8m`, `dalvik.vm.heapgrowthlimit=128m`, `dalvik.vm.heapsize=512m`, `dalvik.vm.usejit=true`, `pm.dexopt.first-boot=quicken`, `pm.dexopt.boot=verify`
- **VM & Storage (`init.target.rc`):** `swappiness=160`, `vfs_cache_pressure=50`, `min_free_kbytes=32768`, `cpusets` pinned for 4 Cortex-A7 cores (`0-3` foreground/top-app, `0` background, `0-1` system-background)
- **Baseline Boot Animation:** `/system/media/bootanimation.zip` (1,184,963 bytes, `540 180 60`, 480 PNG frames across `part0`..`part4`)
- **Baseline Security Note:** Baseline `system/build.prop` sets `ro.secure=0`, `ro.adb.secure=0`, `ro.debuggable=1`, `persist.service.adb.enable=1` (because baseline is `userdebug`). Production XNEON OS release configuration will harden `ro.adb.secure=1` and `ro.secure=1`.
