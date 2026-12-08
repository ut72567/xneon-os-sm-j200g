# XNEON OS — Project Inventory

**Product:** XNEON OS 1.0  
**Organization:** XNEON Technologies  
**Founder & CEO / Lead Developer:** Shivansh Ranjan Tripathi  
**Target Device:** Samsung Galaxy J2 (`SM-J200G` / `j2ltedd`, unified `j2lte` platform)  
**Inspection Date:** 2026-12-08

---

## 1. Input Artifacts Available in Workspace

| Item | Path | Size | SHA-256 | Notes |
| --- | --- | --- | --- | --- |
| Baseline Flashable ROM ZIP | `/workspace/xneon-os-sm-j200g/lineage-17.1-20210720-UNOFFICIAL-j2lte.zip` | 453,147,746 bytes | `c423687371f08ae86344b9f491f8bb866460e6f345370405fd6375f645eb8cbe` | Complete SignApk-signed block-based OTA ZIP; preserved untouched |
| AOSP / LineageOS Full Source Tree | *Not present* | — | — | No full AOSP/LineageOS 17.1 source checkout exists on disk |
| Device Tree / Kernel / Vendor Source | *Not present* | — | — | No `device/samsung/j2lte` or `kernel/samsung/exynos3475` source on disk |

## 2. Development Host & Build Environment

- **Host OS:** Ubuntu 20.04.6 LTS (`Focal Fossa`), Linux kernel `4.14.256`, `aarch64`
- **CPU / RAM / Disk:** 8 cores, 3,640 MB RAM (+ 2,047 MB swap), 15 GB available disk space on `/workspace/xneon-os-sm-j200g`
- **Installed ROM & APK Engineering Toolchain:**
  - `OpenJDK 11.0.27` (`java`, `javac`, `keytool`, `jarsigner`, `jar`)
  - `apktool 3.0.3` (`/usr/local/lib/apktool/apktool_3.0.3.jar`) with `framework-res.apk` (`1.apk`) and `org.lineageos.platform-res.apk` (`63.apk`) installed
  - Static `aarch64` Android SDK Build-Tools 2.20 (`aapt2`, `aapt`, `zipalign`, `aidl`, `dexdump`, `mke2fs`, `e2fsdroid`) at `/usr/local/lib/android-tools-arm64/`
  - Android 10 (API 29) SDK platform `/usr/local/lib/android-tools-arm64/platforms/android-29/android.jar`
  - `dalvik-exchange` (`dx`), `apksigner`, `e2fsprogs 1.45.5` (`debugfs`, `e2fsck`, `tune2fs`, `resize2fs`), `android-sdk-libsparse-utils`, `brotli`, `openssl`, `python3` + `PIL` (Pillow), `node` (with `zlib` brotli), `zip`/`unzip`
- **Physical Device / Emulator:** None attached (`adb` has no target device; physical device verification cannot be performed in this environment).

## 3. Baseline ZIP Package Contents

| Entry | Length (bytes) | Purpose |
| --- | --- | --- |
| `META-INF/com/android/metadata` | 322 | Block OTA metadata (`pre-device=j2lte,j2ltedd,j2ltedx`, `post-sdk-level=29`) |
| `META-INF/com/android/otacert` | 1,675 | OTA verification certificate |
| `META-INF/com/google/android/update-binary` | 1,609,284 | Recovery updater binary (ARM) |
| `META-INF/com/google/android/updater-script` | 1,431 | Device assert + `block_image_update` for `SYSTEM` + `BOOT` flash |
| `boot.img` | 6,803,472 | Android boot image (`ANDROID!`, kernel + SAR `init` ramdisk) |
| `system.new.dat.br` | 445,780,241 | Brotli-compressed block image data |
| `system.transfer.list` | 5,510 | Block transfer list (v4, 267,000 written blocks across 524,288-block image) |
| `system.patch.dat` | 0 | Empty (full block replacement) |
| `install/bin/backuptool.sh` & `.functions` | 2,233 / 1,028 | Addon.d backup/restore helpers |

## 4. Workspace Directory Structure (`XNEON-OS/`)

- `XNEON-OS/baseline_unpacked/` — Read-only unpacked baseline (`boot.img`, `system.img`, `META-INF/`, `install/`, `system.transfer.list`, `system.new.dat.br`)
- `XNEON-OS/work/` — Active working directory for modified `system.img` and staged artifacts
- `XNEON-OS/source/` — Original XNEON OS Java/Android source code, RRO overlays, design tokens, and XML customizations
- `XNEON-OS/assets/` — Original XNEON boot animation, wallpapers, system icons, and synthesized audio assets
- `XNEON-OS/keys/` — XNEON OS signing keystores (`platform`, `releasekey`, `shared`, `media`)
- `XNEON-OS/scripts/` — Reproducible build, APK patching, ext4 packaging, and OTA compression scripts
- `XNEON-OS/tests/` — Static, structural, manifest, permission, signature, and ext4 integrity verification suite
- `XNEON-OS/docs/` — Architecture, baseline, modification plan, and build status documentation
- `XNEON-OS/releases/` — Final signed flashable ROM package and SHA-256 manifests
