#!/usr/bin/env python3
"""Re-sign all untouched platform, testkey, and shared APKs with XNEON OS release keys."""

from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
import subprocess
import sys
import zipfile

sys.path.insert(0, os.path.dirname(__file__))
import apk_tools

IMG = "/workspace/xneon-os-sm-j200g/XNEON-OS/baseline_unpacked/system.img"
WORK = "/workspace/xneon-os-sm-j200g/XNEON-OS/work"
BUILT_DIR = os.path.join(WORK, "apks_built")
REKEY_DIR = os.path.join(WORK, "apks_rekeyed")
MANIFEST_PATH = os.path.join(WORK, "rekey_manifest.json")

CERT_TO_ROLE = {
    "c8a2e9bccf597c2f": "platform",
    "a40da80a59d170ca": "releasekey",
    "28bbfe4a7b97e746": "shared",
}


def list_all_apks():
    dirs = [
        "system/framework",
        "system/app",
        "system/priv-app",
        "system/product/app",
        "system/product/priv-app",
        "system/product/overlay",
    ]
    apks = []
    for d in dirs:
        out = subprocess.run(["debugfs", "-R", f"ls -l {d}", IMG], capture_output=True, text=True, check=True).stdout
        for line in out.splitlines():
            parts = line.split()
            if len(parts) >= 8 and parts[-1] not in (".", ".."):
                name = parts[-1]
                if parts[1].startswith("40"):
                    sub = subprocess.run(["debugfs", "-R", f"ls -l {d}/{name}", IMG],
                                         capture_output=True, text=True, check=True).stdout
                    for sline in sub.splitlines():
                        sp = sline.split()
                        if len(sp) >= 8 and sp[-1].endswith(".apk"):
                            apks.append(f"{d}/{name}/{sp[-1]}")
                elif name.endswith(".apk"):
                    apks.append(f"{d}/{name}")
    return apks


def get_cert_prefix(apk_path: str) -> str:
    with zipfile.ZipFile(apk_path) as z:
        rsa = [n for n in z.namelist() if n.startswith("META-INF/") and n.endswith((".RSA", ".EC", ".DSA"))]
        if not rsa:
            return "NONE"
        raw = z.read(rsa[0])
    p1 = subprocess.run(["openssl", "pkcs7", "-inform", "DER", "-print_certs"], input=raw, capture_output=True, check=True)
    p2 = subprocess.run(["openssl", "x509", "-outform", "DER"], input=p1.stdout, capture_output=True, check=True)
    return hashlib.sha256(p2.stdout).hexdigest()[:16]


def process_one(sys_path: str, built_names: set):
    base = os.path.basename(sys_path)
    if base in built_names:
        return ("BUILT", sys_path, os.path.join(BUILT_DIR, base))

    raw_out = os.path.join(REKEY_DIR, "raw", sys_path)
    os.makedirs(os.path.dirname(raw_out), exist_ok=True)
    subprocess.run(["debugfs", "-R", f"dump {sys_path} {raw_out}", IMG], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not zipfile.is_zipfile(raw_out):
        raise RuntimeError(f"Corrupt APK dump: {sys_path}")

    cert_pfx = get_cert_prefix(raw_out)
    role = CERT_TO_ROLE.get(cert_pfx)
    if role is None:
        os.remove(raw_out)
        return ("UNTOUCHED", sys_path, cert_pfx)

    signed_out = os.path.join(REKEY_DIR, "signed", sys_path)
    os.makedirs(os.path.dirname(signed_out), exist_ok=True)
    apk_tools.sign_apk(raw_out, signed_out, key_role=role)
    os.remove(raw_out)
    return ("REKEYED", sys_path, (signed_out, role))


def main():
    os.makedirs(REKEY_DIR, exist_ok=True)
    built_names = set(os.listdir(BUILT_DIR))
    apks = list_all_apks()
    print(f"Found {len(apks)} APKs in baseline system.img; built replacements: {len(built_names)}")

    manifest = {"built": {}, "rekeyed": {}, "untouched": {}}
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(process_one, p, built_names): p for p in apks}
        for fut in as_completed(futs):
            kind, sys_path, val = fut.result()
            if kind == "BUILT":
                manifest["built"][sys_path] = val
            elif kind == "REKEYED":
                manifest["rekeyed"][sys_path] = {"file": val[0], "role": val[1]}
            else:
                manifest["untouched"][sys_path] = val

    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
    print(f"Done: built={len(manifest['built'])}, rekeyed={len(manifest['rekeyed'])}, untouched={len(manifest['untouched'])}")


if __name__ == "__main__":
    main()
