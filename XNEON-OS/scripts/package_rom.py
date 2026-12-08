#!/usr/bin/env python3
"""Assemble work/system.img, generate block OTA, and package & sign XNEON-OS-1.0-SM-J200G.zip."""

import hashlib
import json
import os
import shutil
import struct
import subprocess
import time
import zipfile

BASE = "/workspace/xneon-os-sm-j200g/XNEON-OS"
BASELINE = os.path.join(BASE, "baseline_unpacked")
WORK = os.path.join(BASE, "work")
ASSETS = os.path.join(BASE, "assets")
KEYS = os.path.join(BASE, "keys")
RELEASES = os.path.join(BASE, "releases")

ORIG_IMG = os.path.join(BASELINE, "system.img")
WORK_IMG = os.path.join(WORK, "system.img")
STAGE9_CFG = os.path.join(WORK, "stage9_cfg")
BUILT_DIR = os.path.join(WORK, "apks_built")
RRO_DIR = os.path.join(WORK, "rro_apks")
REKEY_MANIFEST = os.path.join(WORK, "rekey_manifest.json")

OUT_ZIP = os.path.join(RELEASES, "XNEON-OS-1.0-SM-J200G.zip")


def run(cmd, **kwargs):
    return subprocess.run(cmd, check=True, **kwargs)


def debugfs_exists(img: str, path: str) -> bool:
    p = subprocess.run(["debugfs", "-R", f"stat {path}", img], capture_output=True, text=True)
    return p.returncode == 0 and "Inode:" in p.stdout


def debugfs_ls_names(img: str, path: str) -> list:
    p = subprocess.run(["debugfs", "-R", f"ls -l {path}", img], capture_output=True, text=True)
    if p.returncode != 0:
        return []
    names = []
    for line in p.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 8 and parts[-1] not in (".", ".."):
            names.append((parts[1], parts[-1]))
    return names


def collect_rm_tree(img: str, path: str, cmds: list):
    """Recursively emit debugfs rm/rmdir commands for an ext4 directory tree."""
    if not debugfs_exists(img, path):
        return
    for mode, name in debugfs_ls_names(img, path):
        child = f"{path}/{name}"
        if mode.startswith("40"):
            collect_rm_tree(img, child, cmds)
        else:
            cmds.append(f"cd /{path}")
            cmds.append(f"rm {name}")
    parent = os.path.dirname(path)
    base = os.path.basename(path)
    cmds.append(f"cd /{parent}" if parent else "cd /")
    cmds.append(f"rmdir {base}")
    cmds.append("cd /")


def emit_replace_file(img: str, host_file: str, ext4_path: str, mode_oct: str,
                      selinux_ctx: str, cmds: list):
    parent = os.path.dirname(ext4_path)
    base = os.path.basename(ext4_path)
    exists = debugfs_exists(img, ext4_path)
    cmds.append(f"cd /{parent}" if parent else "cd /")
    if exists:
        cmds.append(f"rm {base}")
    cmds.append(f"write {host_file} {base}")
    cmds.append(f"sif {base} mode {mode_oct}")
    cmds.append(f"sif {base} uid 0")
    cmds.append(f"sif {base} gid 0")
    cmds.append(f"ea_set {base} security.selinux {selinux_ctx}\\000")
    cmds.append("cd /")


def emit_mkdir(img: str, ext4_dir: str, selinux_ctx: str, cmds: list):
    if not debugfs_exists(img, ext4_dir):
        parent = os.path.dirname(ext4_dir)
        base = os.path.basename(ext4_dir)
        cmds.append(f"cd /{parent}" if parent else "cd /")
        cmds.append(f"mkdir {base}")
        cmds.append(f"sif {base} mode 040755")
        cmds.append(f"sif {base} uid 0")
        cmds.append(f"sif {base} gid 0")
        cmds.append(f"ea_set {base} security.selinux {selinux_ctx}\\000")
        cmds.append("cd /")


def build_system_img():
    print("Copying baseline system.img -> work/system.img ...")
    shutil.copyfile(ORIG_IMG, WORK_IMG)

    manifest = json.load(open(REKEY_MANIFEST, "r", encoding="utf-8"))
    cmds = []

    # 1. Replace built APKs (and remove stale oat/ directories for modified APKs)
    for sys_path, host_apk in manifest["built"].items():
        if not os.path.exists(host_apk):
            raise RuntimeError(f"Missing built APK: {host_apk}")
        is_overlay = sys_path.startswith("system/product/overlay/")
        ctx = "u:object_r:vendor_overlay_file:s0" if is_overlay else "u:object_r:system_file:s0"
        emit_replace_file(WORK_IMG, host_apk, sys_path, "0100644", ctx, cmds)
        parent = os.path.dirname(sys_path)
        oat_dir = f"{parent}/oat"
        if parent != "system/framework" and debugfs_exists(WORK_IMG, oat_dir):
            collect_rm_tree(WORK_IMG, oat_dir, cmds)

    # 2. Replace re-signed untouched APKs (preserving existing oat/ since classes.dex is unchanged!)
    for sys_path, info in manifest["rekeyed"].items():
        host_apk = info["file"]
        is_overlay = sys_path.startswith("system/product/overlay/")
        ctx = "u:object_r:vendor_overlay_file:s0" if is_overlay else "u:object_r:system_file:s0"
        emit_replace_file(WORK_IMG, host_apk, sys_path, "0100644", ctx, cmds)

    # 3. Install brand-new XneonExperience.apk + privapp whitelist
    emit_mkdir(WORK_IMG, "system/product/priv-app/XneonExperience", "u:object_r:system_file:s0", cmds)
    emit_replace_file(
        WORK_IMG,
        os.path.join(BUILT_DIR, "XneonExperience.apk"),
        "system/product/priv-app/XneonExperience/XneonExperience.apk",
        "0100644",
        "u:object_r:system_file:s0",
        cmds,
    )
    emit_replace_file(
        WORK_IMG,
        os.path.join(WORK, "privapp_whitelist_com.xneon.experience.xml"),
        "system/product/etc/permissions/privapp_whitelist_com.xneon.experience.xml",
        "0100644",
        "u:object_r:system_file:s0",
        cmds,
    )

    # 4. Install all 8 XNEON RRO overlay APKs
    for fn in sorted(os.listdir(RRO_DIR)):
        if not fn.endswith(".apk"):
            continue
        folder = os.path.splitext(fn)[0]
        ov_dir = f"system/product/overlay/{folder}"
        emit_mkdir(WORK_IMG, ov_dir, "u:object_r:vendor_overlay_file:s0", cmds)
        emit_replace_file(
            WORK_IMG,
            os.path.join(RRO_DIR, fn),
            f"{ov_dir}/{fn}",
            "0100644",
            "u:object_r:vendor_overlay_file:s0",
            cmds,
        )

    # 5. Remove dead LineageOS Updater app & whitelist
    if debugfs_exists(WORK_IMG, "system/priv-app/Updater"):
        collect_rm_tree(WORK_IMG, "system/priv-app/Updater", cmds)
    if debugfs_exists(WORK_IMG, "system/etc/permissions/privapp_whitelist_org.lineageos.updater.xml"):
        cmds.append("rm system/etc/permissions/privapp_whitelist_org.lineageos.updater.xml")

    # 6. Install XNEON bootanimation & synthesized OGG audio suite
    emit_replace_file(
        WORK_IMG,
        os.path.join(ASSETS, "bootanimation/bootanimation.zip"),
        "system/media/bootanimation.zip",
        "0100644",
        "u:object_r:system_file:s0",
        cmds,
    )
    audio_dir = os.path.join(ASSETS, "audio")
    audio_map = {
        "Xneon_Pulse.ogg": "system/product/media/audio/ringtones/Xneon_Pulse.ogg",
        "Xneon_Chime.ogg": "system/product/media/audio/notifications/Xneon_Chime.ogg",
        "Xneon_Horizon.ogg": "system/product/media/audio/alarms/Xneon_Horizon.ogg",
        "Effect_Tick.ogg": "system/product/media/audio/ui/Effect_Tick.ogg",
        "Lock.ogg": "system/product/media/audio/ui/Lock.ogg",
        "Unlock.ogg": "system/product/media/audio/ui/Unlock.ogg",
        "ChargingStarted.ogg": "system/product/media/audio/ui/ChargingStarted.ogg",
        "LowBattery.ogg": "system/product/media/audio/ui/LowBattery.ogg",
    }
    for src_name, dst_path in audio_map.items():
        emit_replace_file(
            WORK_IMG,
            os.path.join(audio_dir, src_name),
            dst_path,
            "0100644",
            "u:object_r:system_file:s0",
            cmds,
        )

    # 7. Install Stage 9 props, plat_mac_permissions.xml, and otacerts.zip
    emit_replace_file(
        WORK_IMG,
        os.path.join(STAGE9_CFG, "system_build.prop"),
        "system/build.prop",
        "0100600",
        "u:object_r:system_file:s0",
        cmds,
    )
    emit_replace_file(
        WORK_IMG,
        os.path.join(STAGE9_CFG, "product_build.prop"),
        "system/product/build.prop",
        "0100600",
        "u:object_r:system_file:s0",
        cmds,
    )
    emit_replace_file(
        WORK_IMG,
        os.path.join(STAGE9_CFG, "default.prop"),
        "default.prop",
        "0100600",
        "u:object_r:rootfs:s0",
        cmds,
    )
    emit_replace_file(
        WORK_IMG,
        os.path.join(STAGE9_CFG, "plat_mac_permissions.xml"),
        "system/etc/selinux/plat_mac_permissions.xml",
        "0100644",
        "u:object_r:mac_perms_file:s0",
        cmds,
    )
    emit_replace_file(
        WORK_IMG,
        os.path.join(STAGE9_CFG, "otacerts.zip"),
        "system/etc/security/otacerts.zip",
        "0100644",
        "u:object_r:system_file:s0",
        cmds,
    )

    cmd_file = os.path.join(WORK, "debugfs_apply.cmds")
    with open(cmd_file, "w", encoding="utf-8") as f:
        f.write("\n".join(cmds) + "\n")

    print(f"Applying {len(cmds)} debugfs operations to work/system.img ...")
    res = subprocess.run(["debugfs", "-w", "-f", cmd_file, WORK_IMG], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"debugfs failed: {res.stderr}")
    # Check for errors in stderr (debugfs prints errors without always returning non-zero)
    errs = [l for l in res.stderr.splitlines() if l.strip() and not l.startswith("debugfs ")]
    if errs:
        print("debugfs messages (first 15):", "\n".join(errs[:15]))
        for e in errs:
            if any(k in e for k in ("File not found", "Ext2 file already exists", "No such", "error", "Usage:")):
                raise RuntimeError(f"debugfs command error: {e}")

    print("Running e2fsck -fn on work/system.img ...")
    chk = subprocess.run(["e2fsck", "-fn", WORK_IMG], capture_output=True, text=True)
    print(chk.stdout)
    if chk.returncode != 0:
        raise RuntimeError(f"e2fsck failed on work/system.img:\n{chk.stderr}")


def img_to_sdat_and_brotli(img_path: str, out_dir: str):
    """Convert raw ext4 system.img into Android OTA v4 system.transfer.list + system.new.dat.br."""
    BLOCK_SIZE = 4096
    ZERO_BLK = b"\x00" * BLOCK_SIZE
    total_size = os.path.getsize(img_path)
    assert total_size % BLOCK_SIZE == 0
    total_blocks = total_size // BLOCK_SIZE

    new_ranges = []
    zero_ranges = []
    new_blocks_count = 0

    dat_path = os.path.join(out_dir, "system.new.dat")
    tl_path = os.path.join(out_dir, "system.transfer.list")
    br_path = os.path.join(out_dir, "system.new.dat.br")
    patch_path = os.path.join(out_dir, "system.patch.dat")

    print(f"Scanning {total_blocks} blocks of {img_path} for block OTA generation ...")
    cur_type = None
    cur_start = 0

    with open(img_path, "rb") as fin, open(dat_path, "wb") as fdat:
        for blk_idx in range(total_blocks):
            blk = fin.read(BLOCK_SIZE)
            btype = "zero" if blk == ZERO_BLK else "new"
            if btype == "new":
                fdat.write(blk)
                new_blocks_count += 1
            if btype != cur_type:
                if cur_type is not None:
                    (new_ranges if cur_type == "new" else zero_ranges).append((cur_start, blk_idx))
                cur_type = btype
                cur_start = blk_idx
        if cur_type is not None:
            (new_ranges if cur_type == "new" else zero_ranges).append((cur_start, total_blocks))

    def fmt_range_cmds(op: str, ranges: list, max_blocks_per_cmd: int = 1024):
        lines = []
        # Split oversized runs cleanly so recovery never needs huge buffers
        split_ranges = []
        for s, e in ranges:
            while e - s > max_blocks_per_cmd:
                split_ranges.append((s, s + max_blocks_per_cmd))
                s += max_blocks_per_cmd
            if e > s:
                split_ranges.append((s, e))

        # Group up to 8 pairs per line
        for i in range(0, len(split_ranges), 4):
            chunk = split_ranges[i:i + 4]
            nums = [str(len(chunk) * 2)]
            for s, e in chunk:
                nums.extend([str(s), str(e)])
            lines.append(f"{op} " + ",".join(nums))
        return lines

    tl_lines = [
        "4",
        str(new_blocks_count),
        "0",
        "0",
        f"erase 2,0,{total_blocks}",
    ]
    tl_lines.extend(fmt_range_cmds("new", new_ranges))
    tl_lines.extend(fmt_range_cmds("zero", zero_ranges))

    with open(tl_path, "w", encoding="ascii", newline="\n") as f:
        f.write("\n".join(tl_lines) + "\n")
    open(patch_path, "wb").close()

    print(f"Compressing system.new.dat ({new_blocks_count * BLOCK_SIZE} bytes) with brotli -q 4 ...")
    if os.path.exists(br_path):
        os.remove(br_path)
    run(["brotli", "-q", "4", "-o", br_path, dat_path])
    os.remove(dat_path)
    print(f"Generated {br_path}: {os.path.getsize(br_path)} bytes, transfer.list lines: {len(tl_lines)}")


def sign_whole_zip_signapk(unsigned_zip: str, out_zip: str):
    """JAR-sign via jarsigner then append AOSP SignApk whole-file EOCD signature block."""
    jar_signed = unsigned_zip + ".jar.zip"
    shutil.copyfile(unsigned_zip, jar_signed)
    run([
        "jarsigner",
        "-keystore", os.path.join(KEYS, "releasekey.p12"),
        "-storetype", "PKCS12",
        "-storepass", "xneon",
        "-sigalg", "SHA256withRSA",
        "-digestalg", "SHA-256",
        "-sigfile", "CERT",
        jar_signed,
        "releasekey",
    ])

    sz = os.path.getsize(jar_signed)
    with open(jar_signed, "rb") as f:
        f.seek(max(0, sz - 256))
        tail = f.read()
    eocd_rel = tail.rfind(b"PK\x05\x06")
    if eocd_rel < 0:
        raise RuntimeError("Could not locate ZIP EOCD")
    eocd_off = max(0, sz - 256) + eocd_rel
    comm_len = struct.unpack("<H", tail[eocd_rel + 20:eocd_rel + 22])[0]
    if comm_len != 0:
        raise RuntimeError(f"Expected 0 archive comment length before SignApk signing, got {comm_len}")

    # Sign bytes [0 .. eocd_off + 20] streamingly via openssl cms
    to_sign_len = eocd_off + 20
    signed_input = unsigned_zip + ".tosign.bin"
    with open(jar_signed, "rb") as src, open(signed_input, "wb") as dst:
        rem = to_sign_len
        while rem > 0:
            chunk = src.read(min(4 * 1024 * 1024, rem))
            dst.write(chunk)
            rem -= len(chunk)

    sig_der = unsigned_zip + ".sig.der"
    run([
        "openssl", "cms", "-sign",
        "-binary",
        "-in", signed_input,
        "-signer", os.path.join(KEYS, "releasekey.x509.pem"),
        "-inkey", os.path.join(KEYS, "releasekey.key.pem"),
        "-outform", "DER",
        "-noattr",
        "-md", "sha256",
        "-out", sig_der,
    ])
    os.remove(signed_input)

    sig_bytes = open(sig_der, "rb").read()
    os.remove(sig_der)

    prefix = b"signed by SignApk\x00"
    total_comment_len = len(prefix) + len(sig_bytes) + 6
    footer = struct.pack("<HHH", len(sig_bytes) + 6, 0xFFFF, total_comment_len)
    comment = prefix + sig_bytes + footer

    os.makedirs(os.path.dirname(out_zip), exist_ok=True)
    with open(jar_signed, "rb") as src, open(out_zip, "wb") as dst:
        rem = eocd_off + 20
        while rem > 0:
            c = src.read(min(4 * 1024 * 1024, rem))
            dst.write(c)
            rem -= len(c)
        dst.write(struct.pack("<H", total_comment_len))
        dst.write(comment)

    os.remove(jar_signed)
    print(f"Signed whole-file OTA ZIP -> {out_zip} ({os.path.getsize(out_zip)} bytes)")


def package_zip():
    ota_stage = os.path.join(WORK, "ota_stage")
    if os.path.exists(ota_stage):
        shutil.rmtree(ota_stage)
    os.makedirs(ota_stage, exist_ok=True)

    img_to_sdat_and_brotli(WORK_IMG, ota_stage)

    # Copy recovery updater binary & backuptool from verified baseline
    os.makedirs(os.path.join(ota_stage, "META-INF/com/google/android"), exist_ok=True)
    os.makedirs(os.path.join(ota_stage, "META-INF/com/android"), exist_ok=True)
    os.makedirs(os.path.join(ota_stage, "install/bin"), exist_ok=True)

    shutil.copy2(os.path.join(BASELINE, "META-INF/com/google/android/update-binary"),
                 os.path.join(ota_stage, "META-INF/com/google/android/update-binary"))
    shutil.copy2(os.path.join(BASELINE, "install/bin/backuptool.sh"),
                 os.path.join(ota_stage, "install/bin/backuptool.sh"))
    shutil.copy2(os.path.join(BASELINE, "install/bin/backuptool.functions"),
                 os.path.join(ota_stage, "install/bin/backuptool.functions"))
    shutil.copy2(os.path.join(BASELINE, "boot.img"),
                 os.path.join(ota_stage, "boot.img"))
    shutil.copy2(os.path.join(KEYS, "releasekey.x509.pem"),
                 os.path.join(ota_stage, "META-INF/com/android/otacert"))

    ts = int(time.time())
    metadata = (
        f"ota-required-cache=0\n"
        f"ota-type=BLOCK\n"
        f"post-build=samsung/j2ltejv/j2lte:5.1.1/LMY47X/J200FXXS3ARI1:user/release-keys\n"
        f"post-build-incremental=XNEON-OS-1.0-SM-J200G\n"
        f"post-sdk-level=29\n"
        f"post-security-patch-level=2021-07-05\n"
        f"post-timestamp={ts}\n"
        f"pre-device=j2lte,j2ltedd,j2ltedx\n"
    )
    open(os.path.join(ota_stage, "META-INF/com/android/metadata"), "w", encoding="ascii").write(metadata)

    updater_script = '''assert(getprop("ro.product.device") == "j2lte" || getprop("ro.build.product") == "j2lte" ||
       getprop("ro.product.device") == "j2ltedd" || getprop("ro.build.product") == "j2ltedd" ||
       getprop("ro.product.device") == "j2ltedx" || getprop("ro.build.product") == "j2ltedx" || abort("E3004: This package is for device: j2lte,j2ltedd,j2ltedx; this device is " + getprop("ro.product.device") + "."););
ui_print("========================================");
ui_print("   XNEON OS 1.0  |  WE INVENT.");
ui_print("   XNEON Technologies");
ui_print("   Founder & Lead: Shivansh Ranjan Tripathi");
ui_print("   Device: Samsung Galaxy J2 (SM-J200G)");
ui_print("   Base: Android 10 / LineageOS 17.1");
ui_print("========================================");
package_extract_dir("install", "/tmp/install");
set_metadata_recursive("/tmp/install", "uid", 0, "gid", 0, "dmode", 0755, "fmode", 0644);
set_metadata_recursive("/tmp/install/bin", "uid", 0, "gid", 0, "dmode", 0755, "fmode", 0755);
run_program("/tmp/install/bin/backuptool.sh", "backup", "/dev/block/platform/13540000.dwmmc0/by-name/SYSTEM", "ext4");
ui_print("Installing XNEON OS 1.0 system image...");
show_progress(0.900000, 0);
block_image_update("/dev/block/platform/13540000.dwmmc0/by-name/SYSTEM", package_extract_file("system.transfer.list"), "system.new.dat.br", "system.patch.dat") ||
  abort("E1001: Failed to update system image.");
show_progress(0.020000, 10);
run_program("/tmp/install/bin/backuptool.sh", "restore", "/dev/block/platform/13540000.dwmmc0/by-name/SYSTEM", "ext4");
ui_print("Flashing verified boot image...");
package_extract_file("boot.img", "/dev/block/platform/13540000.dwmmc0/by-name/BOOT");
show_progress(0.100000, 10);
set_progress(1.000000);
ui_print("XNEON OS 1.0 installation complete.");
'''
    open(os.path.join(ota_stage, "META-INF/com/google/android/updater-script"), "w", encoding="ascii").write(updater_script)

    unsigned_zip = os.path.join(WORK, "XNEON-OS-1.0-SM-J200G.unsigned.zip")
    if os.path.exists(unsigned_zip):
        os.remove(unsigned_zip)

    print("Creating unsigned OTA archive ...")
    with zipfile.ZipFile(unsigned_zip, "w") as z:
        # Store metadata first, keep compressed dat.br stored (already brotli compressed)
        for root_d, _, files in os.walk(ota_stage):
            for fn in sorted(files):
                full = os.path.join(root_d, fn)
                rel = os.path.relpath(full, ota_stage).replace(os.sep, "/")
                ctype = zipfile.ZIP_STORED if rel == "system.new.dat.br" else zipfile.ZIP_DEFLATED
                z.write(full, rel, compress_type=ctype)

    sign_whole_zip_signapk(unsigned_zip, OUT_ZIP)
    os.remove(unsigned_zip)


if __name__ == "__main__":
    build_system_img()
    package_zip()
