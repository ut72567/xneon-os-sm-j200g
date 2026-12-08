# XNEON OS — Device Compatibility Report (Samsung Galaxy J2 SM-J200G)

## 1. Target Device Hardware Profile

- **Commercial Name:** Samsung Galaxy J2 (2015)
- **Target Model:** `SM-J200G` (`j2ltedd`)
- **SoC / CPU:** Samsung Exynos 3475 (`universal3475`, 4x ARM Cortex-A7, 32-bit `armeabi-v7a`)
- **GPU:** ARM Mali-T720 MP1 (`ro.opengles.version=196610` / OpenGL ES 3.0)
- **RAM / Display:** 1 GB RAM / 4.7-inch 540x960 qHD Super AMOLED (`240 dpi`)
- **Partition Layout:** System-as-Root (`SYSTEM` = `/dev/block/platform/13540000.dwmmc0/by-name/SYSTEM`, `BOOT` = `.../by-name/BOOT`, `RECOVERY`, `CPEFS`, `EFS`, `CACHE`, `USERDATA`)

## 2. Baseline ROM vs. SM-J200G Compatibility Analysis

Inspection of `lineage-17.1-20210720-UNOFFICIAL-j2lte.zip` establishes the following verified compatibility facts:

1. **Unified `j2lte` Device Assert:**
   - `META-INF/com/android/metadata` specifies `pre-device=j2lte,j2ltedd,j2ltedx`.
   - `META-INF/com/google/android/updater-script` explicitly permits `j2lte` (SM-J200F), `j2ltedd` (SM-J200G), and `j2ltedx` (SM-J200GU/Y) during recovery flashing.
2. **Kernel & Hardware Integration Preserved:**
   - `boot.img` (`Linux 3.10.108-lineageos-g2b91428be`), `/system/vendor/firmware/*` (`bcm43438A1_V0055.0244.hcd`, `es305_fw*.bin`, `fimc_is_*.bin`, `mfc_fw.bin`), `/system/vendor/lib/*`, `/system/vendor/etc/vintf/*`, `fstab.universal3475`, `ueventd.universal3475.rc`, `init.universal3475.rc`, and `init.baseband.rc` (`modemloader` + `cpboot-daemon` + `rild.legacy.rc`) are **preserved unmodified** from the verified baseline.
   - `rild.legacy.rc` includes dual-SIM support triggered by `on property:ro.multisim.simslotcount=2` (`ril-daemon1`). Note that `system/vendor/manifest.xml` only declares HIDL `IRadio`/`ISap` `slot1`, which is standard for the baseline unified `j2lte` LineageOS 17.1 build.
3. **Product Model Property Note:**
   - The baseline `system/build.prop` reports `ro.product.system.model=SM-J200F` / `ro.product.system.device=j2lte` (derived from `j2ltejv` fingerprint) even though the package asserts `j2lte,j2ltedd,j2ltedx`.
   - For XNEON OS targeting `SM-J200G`, `ro.xneon.device=SM-J200G` and `ro.product.system.model=SM-J200G` will be set in `system/build.prop` while keeping `ro.build.product=j2lte`, `ro.lineage.device=j2lte`, `fstab.universal3475`, and `updater-script` `pre-device=j2lte,j2ltedd,j2ltedx` intact so TWRP recovery compatibility and `modemloader`/hardware init are never broken.

## 3. Compatibility Preservation Guarantees

- **Untouched Hardware Layers:** Kernel `zImage`, boot ramdisk `init`, SELinux policy (`sepolicy` / `precompiled_sepolicy`), vendor HAL services, RIL/modem binaries, Wi-Fi/BT firmware (`bcm43438A1`), audio mixer paths (`mixer_paths_0.xml`), camera firmware (`fimc_is_*`), and `fstab.universal3475` are NOT altered.
- **Asset & Rendering Constraints Enforced:**
  - Boot animation sized for 540x960 qHD (`540x220` centered, 30 fps, uncompressed PNGs in `STORE` ZIP) to minimize memory & I/O during boot.
  - Wallpapers sized to native `540x960` / `1080x1920` without oversized multi-megabyte textures.
  - Zero GPU-heavy blur shaders or translucent window overlays; pure OLED black (`#000000`) and flat dark graphite surfaces (`#0B0E14`, `#121722`) optimized for Mali-T720 MP1 and Super AMOLED power savings.

## 4. Verification Scope & Limitations

- **Verified Offline (Host):** EXT4 filesystem integrity (`e2fsck -fn`), SELinux `security.selinux` extended attributes, APK resource/manifest/dex compilation (`aapt2`, `apktool`, `javac`, `dx`), `apksigner` certificate & `sharedUserId` consistency, `plat_mac_permissions.xml` signer matching, brotli/OTA block-image integrity, and flashable ZIP signature verification.
- **Not Executed (Requires Physical SM-J200G):** Live hardware boot, touchscreen, RIL/SIM/cellular calls, Wi-Fi, Bluetooth, camera, audio playback, sensors, and battery charging curves. Physical flashing MUST only be performed manually by the device owner after creating a full TWRP Nandroid + EFS backup.
