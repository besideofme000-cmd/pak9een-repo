# Dokumentasi Penyelenggaraan Pautan M3U & Siaran TV Pak9een

Dokumentasi ini menerangkan cara mengurus, mengemas kini, dan menambah saluran TV bagi ekosistem Pak9een TVBox sekiranya terdapat siaran yang terputus atau berubah pada masa hadapan.

---

## 1. Lokasi Fail & Struktur

| Komponen | Laluan (Path) | Penerangan |
| :--- | :--- | :--- |
| **Skrip Penjana M3U** | `pak9een-ecosystem/m3u_engine/m3u_generator.py` | Skrip Python untuk menjana senarai saluran dengan tag `[Pak9een]`. |
| **Output Senarai Malaysia** | `pak9een-ecosystem/m3u_engine/output/pak9een_malaysia.m3u` | Senarai saluran tempatan percuma (FTA: RTM, TV3, TVS, dll). |
| **Output Senarai Penuh** | `pak9een-ecosystem/m3u_engine/output/pak9een_master.m3u` | Menggabungkan Malaysia TV, Berita Dunia & Sukan. |
| **Fail Dalam TVBox** | `/storage/.kodi/userdata/playlists/pak9een_master.m3u` | Fail aktif yang dibaca oleh PVR IPTV Simple Client di TVBox. |

---

## 2. Cara Mengemas Kini URL Saluran Terputus

Sekiranya saluran (contohnya RTM TV1) terputus atau menukar pautan strim:

1. Buka fail `pak9een-ecosystem/m3u_engine/m3u_generator.py`.
2. Cari senarai `MY_CURATED_CHANNELS` atau `INT_CURATED_CHANNELS`.
3. Gantikan nilai `"url"` dengan pautan `.m3u8` baharu:
   ```python
   {
       "id": "TV1.my",
       "name": "[Pak9een] RTM TV1 HD",
       "group": "Malaysia TV",
       "logo": "https://raw.githubusercontent.com/pak9een-repo/assets/main/logos/tv1.png",
       "url": "https://pautan-m3u8-baharu-anda/index.m3u8"
   }
   ```
4. Jalankan skrip penjana:
   ```bash
   python pak9een-ecosystem/m3u_engine/m3u_generator.py
   ```
5. Muat naik fail yang dijana ke repositori GitHub Pak9een, atau salin terus ke TVBox:
   ```bash
   scp pak9een-ecosystem/m3u_engine/output/pak9een_master.m3u root@100.89.29.51:/storage/.kodi/userdata/playlists/
   ```

---

## 3. Sumber Alternatif Siaran Percuma (FTA Backup Feeds)

Apabila mencari pautan sandaran (*backup streams*):
- **IPTV-Org Malaysia:** `https://iptv-org.github.io/iptv/countries/my.m3u`
- **RTM Klik Official Web:** Strim HLS rasmi daripada Cloudfront RTM.
- **TVS Media:** Strim HLS rasmi AWS Cloudfront TVS Sarawak.
- **Media Prima:** Siaran Tonton / YouTube Live (boleh diakses terus atau melalui integrasi pengaya YouTube).

---

## 4. Panduan Menambah Kategori Baharu

Untuk menambah kategori baharu (contohnya: `KIDS` atau `DOCUMENTARY`):
1. Tetapkan `"group": "Kids TV"` di dalam `m3u_generator.py`.
2. Penjana secara automatik akan mencipta kumpulan (*group-title*) tersebut di dalam Kodi PVR.
3. Pengguna boleh menapis mengikut kumpulan saluran terus daripada antara muka Pak9een.
