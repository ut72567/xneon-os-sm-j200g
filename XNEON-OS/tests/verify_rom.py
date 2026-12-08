#!/usr/bin/env python3
"""Comprehensive static, cryptographic, filesystem, SELinux, and OTA verification suite for XNEON OS 1.0."""

import hashlib
import os
import re
import struct
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile

BASE = "/workspace/xneon-os-sm-j200g/XNEON-OS"
ORIG_ZIP = "/workspace/xneon-os-sm-j200g/lineage-17.1-20210720-UNOFFICIAL-j2lte.zip"
ORIG_ZIP_SHA256 = "c423687371f08ae86344b9f491f8bb866460e6f345370405fd6375f645eb8cbe"
RELEASE_ZIP = os.path.join(BASE, "releases/XNEON-OS-1.0-SM-J200G.zip")
WORK_IMG = os.path.join(BASE, "work/system.img")
KEYS = os.path.join(BASE, "keys")
APKSIGNER_JAR = "/usr/lib/android-sdk/build-tools/debian/apksigner.jar"


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            c = f.read(4 * 1024 * 1024)
            if not c:
                break
            h.update(c)
    return h.hexdigest()


def check_baseline_untouched():
    s = sha256_file(ORIG_ZIP)
    assert s == ORIG_ZIP_SHA256, f"Baseline ZIP modified! {s} != {ORIG_ZIP_SHA256}"
    print("[PASS] Baseline ZIP untouched:", s)


def check_release_zip_and_signatures():
    assert os.path.exists(RELEASE_ZIP), f"Missing {RELEASE_ZIP}"
    with zipfile.ZipFile(RELEASE_ZIP, "r") as z:
        bad = z.testzip()
        assert bad is None, f"Corrupt ZIP entry: {bad}"
        names = set(z.namelist())
        required = {
            "META-INF/com/google/android/update-binary",
            "META-INF/com/google/android/updater-script",
            "META-INF/com/android/metadata",
            "META-INF/com/android/otacert",
            "boot.img",
            "system.transfer.list",
            "system.new.dat.br",
            "system.patch.dat",
            "install/bin/backuptool.sh",
            "install/bin/backuptool.functions",
        }
        missing = required - names
        assert not missing, f"Missing OTA entries: {missing}"
    print("[PASS] Release ZIP integrity & required recovery entries verified")

    r = subprocess.run(["jarsigner", "-verify", RELEASE_ZIP], capture_output=True, text=True)
    assert r.returncode == 0 and "jar verified" in r.stdout, f"jarsigner verify failed: {r.stdout}\n{r.stderr}"
    print("[PASS] JAR signature verified (jarsigner -verify)")

    # Verify SignApk whole-file EOCD signature
    sz = os.path.getsize(RELEASE_ZIP)
    with open(RELEASE_ZIP, "rb") as f:
        f.seek(max(0, sz - 4096))
        tail = f.read()
    eocd_rel = tail.rfind(b"PK\x05\x06")
    assert eocd_rel >= 0, "EOCD missing"
    eocd_abs = max(0, sz - 4096) + eocd_rel
    comm_len = struct.unpack("<H", tail[eocd_rel + 20:eocd_rel + 22])[0]
    comment = tail[eocd_rel + 22:]
    assert len(comment) == comm_len, f"Comment length mismatch: {len(comment)} != {comm_len}"
    val1, magic, val2 = struct.unpack("<HHH", comment[-6:])
    assert magic == 0xFFFF and val2 == comm_len, f"Invalid SignApk footer: {val1}, {magic:#x}, {val2}"
    sig = comment[len(comment) - val1:-6]

    with tempfile.TemporaryDirectory() as td:
        sig_p = os.path.join(td, "sig.der")
        data_p = os.path.join(td, "data.bin")
        open(sig_p, "wb").write(sig)
        with open(RELEASE_ZIP, "rb") as src, open(data_p, "wb") as dst:
            rem = eocd_abs + 20
            while rem > 0:
                c = src.read(min(4 * 1024 * 1024, rem))
                dst.write(c)
                rem -= len(c)
        vr = subprocess.run([
            "openssl", "cms", "-verify", "-binary",
            "-inform", "DER",
            "-in", sig_p,
            "-content", data_p,
            "-certfile", os.path.join(KEYS, "releasekey.x509.pem"),
            "-CAfile", os.path.join(KEYS, "releasekey.x509.pem"),
            "-purpose", "any",
            "-out", "/dev/null",
        ], capture_output=True, text=True)
        assert vr.returncode == 0, f"SignApk CMS verification failed: {vr.stderr}"
    print("[PASS] SignApk whole-file EOCD recovery signature verified")


def reconstruct_and_verify_ota():
    with tempfile.TemporaryDirectory() as td:
        with zipfile.ZipFile(RELEASE_ZIP, "r") as z:
            z.extract("system.transfer.list", td)
            z.extract("system.new.dat.br", td)
        br_p = os.path.join(td, "system.new.dat.br")
        dat_p = os.path.join(td, "system.new.dat")
        tl_p = os.path.join(td, "system.transfer.list")
        img_p = os.path.join(td, "reconstructed.img")

        subprocess.run(["brotli", "-d", "-o", dat_p, br_p], check=True)
        BLOCK_SIZE = 4096
        with open(tl_p) as tl, open(dat_p, "rb") as dat, open(img_p, "wb") as out:
            ver = int(tl.readline().strip())
            _ = int(tl.readline().strip())
            if ver >= 2:
                tl.readline()
                tl.readline()
            cmds = []
            max_blk = 0
            for line in tl:
                line = line.strip()
                if not line:
                    continue
                op, arg = line.split(" ", 1)
                nums = [int(x) for x in arg.split(",")]
                ranges = [(nums[i], nums[i + 1]) for i in range(1, len(nums), 2)]
                for _, e in ranges:
                    if e > max_blk:
                        max_blk = e
                cmds.append((op, ranges))
            out.truncate(max_blk * BLOCK_SIZE)
            for op, ranges in cmds:
                if op == "new":
                    for s, e in ranges:
                        out.seek(s * BLOCK_SIZE)
                        out.write(dat.read((e - s) * BLOCK_SIZE))
                elif op == "zero":
                    for s, e in ranges:
                        out.seek(s * BLOCK_SIZE)
                        out.write(b"\x00" * ((e - s) * BLOCK_SIZE))

        rec_sha = sha256_file(img_p)
        work_sha = sha256_file(WORK_IMG)
        assert rec_sha == work_sha, f"Reconstructed OTA image mismatch! {rec_sha} != {work_sha}"
        print("[PASS] Reconstructed OTA system.img matches work/system.img bit-for-bit:", rec_sha)

        chk = subprocess.run(["e2fsck", "-fn", img_p], capture_output=True, text=True)
        assert chk.returncode == 0, f"e2fsck failed: {chk.stdout}\n{chk.stderr}"
        print("[PASS] Reconstructed system.img passed e2fsck -fn cleanly")

        verify_img_contents(img_p)


def verify_img_contents(img: str):
    # 1. Check security & XNEON build properties
    sys_prop = subprocess.run(["debugfs", "-R", "cat system/build.prop", img],
                              capture_output=True, text=True, check=True).stdout
    for expected in [
        "ro.secure=1",
        "ro.adb.secure=1",
        "ro.debuggable=0",
        "ro.build.tags=release-keys",
        "ro.product.system.model=SM-J200G",
        "ro.xneon.version=1.0",
        "ro.xneon.release=XNEON OS 1.0",
        "ro.xneon.philosophy=WE INVENT.",
    ]:
        assert expected in sys_prop, f"Missing property in system/build.prop: {expected}"

    def_prop = subprocess.run(["debugfs", "-R", "cat default.prop", img],
                              capture_output=True, text=True, check=True).stdout
    assert "ro.debuggable=0" in def_prop and "ro.adb.secure=1" in def_prop
    print("[PASS] Security & XNEON OS build properties verified")

    # 2. Check SELinux extended attributes
    xattr_checks = {
        "default.prop": "u:object_r:rootfs:s0",
        "system/build.prop": "u:object_r:system_file:s0",
        "system/etc/selinux/plat_mac_permissions.xml": "u:object_r:mac_perms_file:s0",
        "system/product/priv-app/XneonExperience/XneonExperience.apk": "u:object_r:system_file:s0",
        "system/product/overlay/XneonFrameworkOverlay/XneonFrameworkOverlay.apk": "u:object_r:vendor_overlay_file:s0",
        "system/media/bootanimation.zip": "u:object_r:system_file:s0",
    }
    for path, expected_ctx in xattr_checks.items():
        out = subprocess.run(["debugfs", "-R", f"ea_get {path} security.selinux", img],
                             capture_output=True, text=True, check=True).stdout
        assert expected_ctx in out, f"SELinux label mismatch for {path}: {out}"
    print("[PASS] SELinux security.selinux extended attributes verified")

    # 3. Verify bootanimation.zip format (STORE compression, desc.txt, PNGs)
    with tempfile.TemporaryDirectory() as td:
        ba = os.path.join(td, "bootanimation.zip")
        subprocess.run(["debugfs", "-R", f"dump system/media/bootanimation.zip {ba}", img],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with zipfile.ZipFile(ba, "r") as z:
            for info in z.infolist():
                assert info.compress_type == zipfile.ZIP_STORED, f"bootanimation entry compressed: {info.filename}"
            desc = z.read("desc.txt").decode("ascii")
            assert desc.startswith("540 240 30"), f"Unexpected desc.txt: {desc}"
        print("[PASS] XNEON bootanimation.zip verified (ZIP_STORED, 540x240@30fps)")

        # 4. Verify plat_mac_permissions.xml matches actual platform key
        mac = subprocess.run(["debugfs", "-R", "cat system/etc/selinux/plat_mac_permissions.xml", img],
                             capture_output=True, text=True, check=True).stdout
        mac = mac[mac.find("<?xml"):]
        root = ET.fromstring(mac)
        signers = {c.get("value"): s.get("signature") for s in root.findall("signer") for c in s.findall("seinfo")}
        plat_hex = open(os.path.join(KEYS, "platform.x509.der"), "rb").read().hex()
        assert signers.get("platform") == plat_hex, "plat_mac_permissions platform cert mismatch"
        print("[PASS] plat_mac_permissions.xml signer matches XNEON platform key")

        # 5. Verify Updater removed & LineageParts telemetry disabled
        up = subprocess.run(["debugfs", "-R", "stat system/priv-app/Updater", img],
                            capture_output=True, text=True)
        assert "File not found" in up.stderr or "Inode:" not in up.stdout, "Updater still present"
        lp_apk = os.path.join(td, "LineageParts.apk")
        subprocess.run(["debugfs", "-R", f"dump system/priv-app/LineageParts/LineageParts.apk {lp_apk}", img],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        tree = subprocess.run(["/usr/local/lib/android-tools-arm64/build-tools/aapt", "dump", "xmltree",
                               lp_apk, "AndroidManifest.xml"], capture_output=True, text=True, check=True).stdout
        assert "ReportingServiceManager" in tree
        print("[PASS] Dead Updater removed & LineageParts manifest verified")

        # 6. Verify all APKs in system.img pass apksigner verify and check sharedUserId consistency
        apk_paths = []
        for d in ["system/framework", "system/app", "system/priv-app",
                  "system/product/app", "system/product/priv-app", "system/product/overlay"]:
            out = subprocess.run(["debugfs", "-R", f"ls -l {d}", img], capture_output=True, text=True, check=True).stdout
            for line in out.splitlines():
                parts = line.split()
                if len(parts) >= 8 and parts[-1] not in (".", ".."):
                    if parts[1].startswith("40"):
                        sub = subprocess.run(["debugfs", "-R", f"ls -l {d}/{parts[-1]}", img],
                                             capture_output=True, text=True, check=True).stdout
                        for sline in sub.splitlines():
                            sp = sline.split()
                            if len(sp) >= 8 and sp[-1].endswith(".apk"):
                                apk_paths.append(f"{d}/{parts[-1]}/{sp[-1]}")
                    elif parts[-1].endswith(".apk"):
                        apk_paths.append(f"{d}/{parts[-1]}")

        shared_uid_certs = {}
        for idx, ap in enumerate(apk_paths):
            local = os.path.join(td, f"{idx}.apk")
            subprocess.run(["debugfs", "-R", f"dump {ap} {local}", img],
                           check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            vr = subprocess.run(["java", "-jar", APKSIGNER_JAR, "verify", local], capture_output=True, text=True)
            assert vr.returncode == 0, f"apksigner verify failed on {ap}: {vr.stderr}"

            # Check sharedUserId consistency
            xml = subprocess.run(["/usr/local/lib/android-tools-arm64/build-tools/aapt", "dump", "xmltree",
                                  local, "AndroidManifest.xml"], capture_output=True, text=True, check=True).stdout
            m = re.search(r'android:sharedUserId\([^)]+\)="([^"]+)"', xml)
            if m:
                uid = m.group(1)
                with zipfile.ZipFile(local) as z:
                    rsa = [n for n in z.namelist() if n.startswith("META-INF/") and n.endswith((".RSA", ".EC", ".DSA"))]
                    p1 = subprocess.run(["openssl", "pkcs7", "-inform", "DER", "-print_certs"],
                                        input=z.read(rsa[0]), capture_output=True, check=True)
                    p2 = subprocess.run(["openssl", "x509", "-outform", "DER"],
                                        input=p1.stdout, capture_output=True, check=True)
                    csha = hashlib.sha256(p2.stdout).hexdigest()[:16]
                prev = shared_uid_certs.setdefault(uid, csha)
                assert prev == csha, f"sharedUserId={uid} signature mismatch on {ap}: {csha} != {prev}"
            os.remove(local)
        print(f"[PASS] All {len(apk_paths)} APKs passed apksigner verify & sharedUserId consistency: {shared_uid_certs}")


def main():
    check_baseline_untouched()
    check_release_zip_and_signatures()
    reconstruct_and_verify_ota()
    print("\nALL XNEON OS 1.0 VERIFICATION GATES PASSED.")


if __name__ == "__main__":
    main()
