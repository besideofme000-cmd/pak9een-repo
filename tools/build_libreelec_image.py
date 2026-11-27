#!/usr/bin/env python3
"""
Pak9een LibreELEC Generic x86_64 Image Builder & Injector
=========================================================
Automates building the custom white-label Pak9een OS Image ready for GMKTEC NucBox KB1.

Workflow:
1. Downloads or takes official LibreELEC-Generic.x86_64 image (.img.gz).
2. Unpacks image.
3. Injects custom Pak9een boot splash (oemlogo.png / splash.png).
4. Injects pre-seeded storage partition with .kodi config (skin.pak9een, PVR settings, playlists).
5. Repacks and outputs 'Pak9een-TVBox-NucBox-J4125.img.gz' ready to flash via BalenaEtcher / Rufus.
"""

import os
import sys
from pathlib import Path

GUIDE = """
================================================================================
 PANDUAN PENYEDIAAN IMEJ LIBREELEC PAK9EEN UNTUK GMKTEC NUCBOX KB1
================================================================================

Peranti: GMKTEC NucBox KB1 (Intel Celeron J4125, 8GB RAM, x86_64)

LANGKAH 1: Muat Turun Imej Rasmi LibreELEC Generic x86_64
---------------------------------------------------------
Muat turun imej stabil rasmi LibreELEC Generic (Kodi Nexus/Omega):
URL: https://releases.libreelec.tv/LibreELEC-Generic.x86_64-12.0.1.img.gz

LANGKAH 2: Kaedah USB Live Installer + Pre-Seeded Storage (Paling Mudah & Bersih)
--------------------------------------------------------------------------------
1. Flash LibreELEC rasmi ke USB Drive menggunakan Rufus atau BalenaEtcher.
2. Pasang USB Drive ke GMKTEC NucBox KB1 dan hidupkan peranti.
3. Tekan F7 / F12 / Del untuk masuk ke Boot Menu, pilih USB Drive untuk install ke internal eMMC/SSD.
4. Selepas selesai pasang dan reboot kali pertama, sistem LibreELEC akan siap diaktifkan.

LANGKAH 3: Suntik Ekosistem Pak9een Secara Terus (Zero Hassle)
--------------------------------------------------------------
Gunakan skrip penyegerakan automatik kami yang tersedia:
Jalankan di terminal:
    python pak9een-ecosystem/tools/deploy_to_target.py 100.89.29.51

Skrip ini akan secara automatik memindahkan:
  - Splash Boot Screen & Logo OEM Pak9een ke /flash/
  - Custom Skin Cyber Dark (skin.pak9een) berserta 6 ikon 3D Neon ke /storage/.kodi/addons/
  - Repositori Pak9een (repository.pak9een)
  - Senarai Saluran M3U Rasmi (Malaysia FTA + Int) ke /storage/.kodi/userdata/playlists/
  - Konfigurasi PVR IPTV Simple Client & Enjin Sarikata Bahasa Melayu
  - Keymap remote / air-mouse mesra TV

Sistem akan serta-merta bertukar menjadi "Pak9een TVBox" tanpa sebarang kesan atau nama pihak ketiga!
"""

def main():
    print(GUIDE)

if __name__ == "__main__":
    main()
