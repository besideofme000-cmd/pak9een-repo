#!/usr/bin/env python3
"""
Pak9een TVBox Repository Generator & Builder
============================================
Automates:
1. Zipping all add-ons located in the 'addons/' directory.
2. Generating the master 'addons.xml'.
3. Generating 'addons.xml.md5' and 'addons.xml.sha256' checksums.
4. Outputting everything to the distribution folder ready for GitHub upload.
"""

import os
import sys
import shutil
import hashlib
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ADDONS_SRC_DIR = BASE_DIR / "addons"
REPO_SRC_DIR = BASE_DIR / "repo" / "repository.pak9een"
DIST_DIR = BASE_DIR / "dist_repo"

def calculate_md5(file_path):
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()

def calculate_sha256(file_path):
    hash_sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()

def zip_addon(addon_dir, output_zip_path, addon_id):
    """Zip addon directory with proper Kodi structure (folder name at root)."""
    with zipfile.ZipFile(output_zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(addon_dir):
            # Exclude git or cache folders
            dirs[:] = [d for d in dirs if d not in ['.git', '__pycache__', '.github']]
            for file in files:
                if file.endswith('.pyc') or file == '.DS_Store':
                    continue
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, addon_dir)
                archive_name = os.path.join(addon_id, rel_path)
                zipf.write(full_path, archive_name)

def main():
    print("=" * 60)
    print(" Pak9een TVBox Repository Builder (REA Engine)")
    print("=" * 60)

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    addon_dirs = []
    # Include repository.pak9een itself
    if REPO_SRC_DIR.exists():
        addon_dirs.append(REPO_SRC_DIR)

    # Include addons in addons/
    if ADDONS_SRC_DIR.exists():
        for item in ADDONS_SRC_DIR.iterdir():
            if item.is_dir() and (item / "addon.xml").exists():
                addon_dirs.append(item)

    print(f"[*] Found {len(addon_dirs)} addons to package.")

    root_addons_xml = ET.Element("addons")

    for addon_path in addon_dirs:
        addon_xml_file = addon_path / "addon.xml"
        try:
            tree = ET.parse(addon_xml_file)
            addon_root = tree.getroot()
            addon_id = addon_root.get("id")
            addon_version = addon_root.get("version")
            print(f" [+] Processing: {addon_id} (v{addon_version})")

            # Append to master addons.xml
            root_addons_xml.append(addon_root)

            # Create addon target directory in dist
            target_addon_dist = DIST_DIR / addon_id
            target_addon_dist.mkdir(parents=True, exist_ok=True)

            # Copy icon and fanart if available
            for asset in ["icon.png", "fanart.jpg", "changelog.txt"]:
                asset_file = addon_path / asset
                if asset_file.exists():
                    shutil.copy2(asset_file, target_addon_dist / asset)

            # Create addon zip
            zip_filename = f"{addon_id}-{addon_version}.zip"
            zip_out_path = target_addon_dist / zip_filename
            zip_addon(addon_path, zip_out_path, addon_id)
            print(f"     -> Created: {zip_filename}")

        except Exception as e:
            print(f" [!] Error processing {addon_path}: {e}")

    # Write master addons.xml
    addons_xml_out = DIST_DIR / "addons.xml"
    rough_string = ET.tostring(root_addons_xml, encoding="utf-8")
    
    # Prettify and write header
    with open(addons_xml_out, "wb") as f:
        f.write(b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n')
        f.write(rough_string)

    print(f"[*] Generated: {addons_xml_out}")

    # Compute MD5 & SHA256
    md5_hash = calculate_md5(addons_xml_out)
    with open(DIST_DIR / "addons.xml.md5", "w") as f:
        f.write(md5_hash)
    print(f"[*] Generated MD5: {md5_hash}")

    sha256_hash = calculate_sha256(addons_xml_out)
    with open(DIST_DIR / "addons.xml.sha256", "w") as f:
        f.write(sha256_hash)
    print(f"[*] Generated SHA256: {sha256_hash}")

    print("\n[V] Repository build completed successfully in 'dist_repo/'!")
    print("[*] Push the contents of 'dist_repo/' to your GitHub repo (e.g. main branch).")

if __name__ == "__main__":
    main()
