#!/usr/bin/env python3
"""
Pak9een TVBox Direct Deployer & Live Sync
========================================
Deploys the complete Pak9een Ecosystem directly to a target device (e.g. GMKTEC NucBox KB1)
running LibreELEC via SSH / SFTP or SCP.

Target Default in LibreELEC:
- Host: 100.89.29.51 (or local IP)
- Port: 22
- User: root
- Default Pass: libreelec
- Storage Root: /storage/
- Kodi Root: /storage/.kodi/
"""

import sys
import os
import shutil
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

def print_banner():
    print("=" * 65)
    print(" Pak9een TVBox Direct Deployer for GMKTEC NucBox KB1")
    print("=" * 65)

def generate_deploy_commands(target_ip="100.89.29.51", target_user="root"):
    """Generates precise SCP / Rsync / SSH commands to sync Pak9een files."""
    kodi_profile = BASE_DIR / "kodi_profile"
    skin_src = BASE_DIR / "addons" / "skin.pak9een"
    repo_src = BASE_DIR / "repo" / "repository.pak9een"
    splash_src = BASE_DIR / "assets" / "splash"

    print(f"\n[*] Target Device: {target_user}@{target_ip}")
    print("[*] Preparing deployment sequence...\n")

    steps = [
        ("1. Stop Kodi Service (Prevents file write lock)",
         f"ssh {target_user}@{target_ip} 'systemctl stop kodi'"),
        
        ("2. Copy Pak9een Boot Splash & OEM Logo to /flash (remount rw first)",
         f"ssh {target_user}@{target_ip} 'mount -o remount,rw /flash'\n"
         f"scp {splash_src}/oemlogo.png {target_user}@{target_ip}:/flash/oemlogo.png\n"
         f"scp {splash_src}/splash.png {target_user}@{target_ip}:/flash/splash.png\n"
         f"ssh {target_user}@{target_ip} 'mount -o remount,ro /flash'"),

        ("3. Deploy Pak9een Custom Skin (skin.pak9een)",
         f"ssh {target_user}@{target_ip} 'mkdir -p /storage/.kodi/addons/skin.pak9een'\n"
         f"scp -r {skin_src}/* {target_user}@{target_ip}:/storage/.kodi/addons/skin.pak9een/"),

        ("4. Deploy Pak9een Official Repository (repository.pak9een)",
         f"ssh {target_user}@{target_ip} 'mkdir -p /storage/.kodi/addons/repository.pak9een'\n"
         f"scp -r {repo_src}/* {target_user}@{target_ip}:/storage/.kodi/addons/repository.pak9een/"),

        ("5. Deploy Userdata Configuration (PVR, Keymaps, AdvancedSettings, Playlists)",
         f"scp -r {kodi_profile}/userdata/* {target_user}@{target_ip}:/storage/.kodi/userdata/"),

        ("6. Restart Kodi with Pak9een Kiosk Mode",
         f"ssh {target_user}@{target_ip} 'systemctl start kodi'")
    ]

    for title, cmd in steps:
        print(f"--- {title} ---")
        print(cmd)
        print()

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "100.89.29.51"
    print_banner()
    generate_deploy_commands(target)
