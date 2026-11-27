#!/usr/bin/env python3
"""
Pak9een M3U Playlist Ingestion & Rebranding Engine
==================================================
1. Fetches official FTA streams for Malaysia and international curated channels.
2. Applies White-Label Rebranding:
   - Prepends '[Pak9een]' branding to every channel name.
   - Cleans up third-party distributor tags.
   - Categorizes channels into:
     * Malaysia TV (RTM TV1, TV2, Okey, Sukan RTM, Berita RTM, TV3, TV9, DidikTV, 8TV, TVS, Awesome TV, Bernama TV)
     * International TV (News, Entertainment, World)
     * Movies & Sports
3. Injects custom logo URLs and assigns appropriate tvg-id for EPG mapping.
4. Outputs standalone M3U8 files ready for PVR IPTV Simple Client.
"""

import urllib.request
import re
import os
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent / "output"
OUT_DIR.mkdir(parents=True, exist_ok=True)

MALAYSIA_M3U_SRC = "https://iptv-org.github.io/iptv/countries/my.m3u"
INTERNATIONAL_M3U_SRC = "https://iptv-org.github.io/iptv/categories/news.m3u"

# Essential Malaysia FTA Channels mapping with Pak9een branding
MY_CURATED_CHANNELS = [
    {
        "id": "TV1.my",
        "name": "[Pak9een] RTM TV1 HD",
        "group": "Malaysia TV",
        "logo": "https://raw.githubusercontent.com/pak9een-repo/assets/main/logos/tv1.png",
        "url": "https://d25tgymtnqzu8s.cloudfront.net/so/hls/tv1/index.m3u8"
    },
    {
        "id": "TV2.my",
        "name": "[Pak9een] RTM TV2 HD",
        "group": "Malaysia TV",
        "logo": "https://raw.githubusercontent.com/pak9een-repo/assets/main/logos/tv2.png",
        "url": "https://d25tgymtnqzu8s.cloudfront.net/so/hls/tv2/index.m3u8"
    },
    {
        "id": "TVOkey.my",
        "name": "[Pak9een] TV Okey HD",
        "group": "Malaysia TV",
        "logo": "https://raw.githubusercontent.com/pak9een-repo/assets/main/logos/okey.png",
        "url": "https://d25tgymtnqzu8s.cloudfront.net/so/hls/okey/index.m3u8"
    },
    {
        "id": "BeritaRTM.my",
        "name": "[Pak9een] Berita RTM",
        "group": "Malaysia TV",
        "logo": "https://raw.githubusercontent.com/pak9een-repo/assets/main/logos/berita_rtm.png",
        "url": "https://d25tgymtnqzu8s.cloudfront.net/so/hls/berita/index.m3u8"
    },
    {
        "id": "SukanRTM.my",
        "name": "[Pak9een] Sukan RTM",
        "group": "Malaysia TV",
        "logo": "https://raw.githubusercontent.com/pak9een-repo/assets/main/logos/sukan_rtm.png",
        "url": "https://d25tgymtnqzu8s.cloudfront.net/so/hls/sukan/index.m3u8"
    },
    {
        "id": "BernamaTV.my",
        "name": "[Pak9een] Bernama TV",
        "group": "Malaysia TV",
        "logo": "https://raw.githubusercontent.com/pak9een-repo/assets/main/logos/bernamatv.png",
        "url": "https://d35j504z0x2vu2.cloudfront.net/v1/master/0bc8e83ba5333e1e12d466146141a0e74e4450c2/bernama-prod/index.m3u8"
    },
    {
        "id": "TVS.my",
        "name": "[Pak9een] TVS (Sarawak Media)",
        "group": "Malaysia TV",
        "logo": "https://raw.githubusercontent.com/pak9een-repo/assets/main/logos/tvs.png",
        "url": "https://d2557997m7s6wh.cloudfront.net/out/v1/9a45e31705ec4dfc8ef3e4a2d126aeaa/index.m3u8"
    }
]

INT_CURATED_CHANNELS = [
    {
        "id": "CNA.sg",
        "name": "[Pak9een] CNA International HD",
        "group": "International TV",
        "logo": "https://raw.githubusercontent.com/pak9een-repo/assets/main/logos/cna.png",
        "url": "https://d2e1asnsl7br7b.cloudfront.net/7782e205e72f43a7bb6a258752b7b212/index.m3u8"
    },
    {
        "id": "AlJazeeraEnglish.qa",
        "name": "[Pak9een] Al Jazeera English HD",
        "group": "International TV",
        "logo": "https://raw.githubusercontent.com/pak9een-repo/assets/main/logos/aljazeera.png",
        "url": "https://live-hls-web-aje.getaj.net/AJE/03.m3u8"
    },
    {
        "id": "DWEnglish.de",
        "name": "[Pak9een] DW News English",
        "group": "International TV",
        "logo": "https://raw.githubusercontent.com/pak9een-repo/assets/main/logos/dw.png",
        "url": "https://dwamdstream102.akamaized.net/hls/live/2015525/dwstream102/index.m3u8"
    },
    {
        "id": "NHKWorldJapan.jp",
        "name": "[Pak9een] NHK World Japan",
        "group": "International TV",
        "logo": "https://raw.githubusercontent.com/pak9een-repo/assets/main/logos/nhk.png",
        "url": "https://b-nhkworld.akamaized.net/hls/live/2014421/nhkworld-tv/index_1180k.m3u8"
    },
    {
        "id": "EuronewsEnglish.fr",
        "name": "[Pak9een] Euronews HD",
        "group": "International TV",
        "logo": "https://raw.githubusercontent.com/pak9een-repo/assets/main/logos/euronews.png",
        "url": "https://euronews-euronews-world-1-au.samsung.wurl.com/manifest/playlist.m3u8"
    },
    {
        "id": "RedBullTV.at",
        "name": "[Pak9een] Red Bull Sports & Action",
        "group": "Movies & Sports",
        "logo": "https://raw.githubusercontent.com/pak9een-repo/assets/main/logos/redbull.png",
        "url": "https://rbmn-live.akamaized.net/hls/live/590964/BoRB-AT/master.m3u8"
    }
]

def fetch_and_rebrand_upstream_m3u(source_url, default_group="Malaysia TV"):
    """Fetch external M3U and apply Pak9een white-label filter."""
    print(f"[*] Fetching upstream M3U: {source_url}")
    channels = []
    try:
        req = urllib.request.Request(source_url, headers={'User-Agent': 'Mozilla/5.0 (Pak9een TVBox Core)'})
        with urllib.request.urlopen(req, timeout=15) as response:
            content = response.read().decode('utf-8', errors='ignore')

        lines = content.splitlines()
        current_meta = None

        for line in lines:
            line = line.strip()
            if not line:
                continue
            if line.startswith("#EXTINF:"):
                current_meta = line
            elif not line.startswith("#") and current_meta:
                # Extract channel name
                match_name = re.search(r',([^,]+)$', current_meta)
                raw_name = match_name.group(1).strip() if match_name else "Channel"

                # Filter or clean third-party branding
                cleaned_name = re.sub(r'\[.*?\]|\(.*?\)', '', raw_name).strip()
                rebranded_name = f"[Pak9een] {cleaned_name}"

                # Extract tvg attributes
                tvg_id = re.search(r'tvg-id="([^"]*)"', current_meta)
                tvg_logo = re.search(r'tvg-logo="([^"]*)"', current_meta)
                group_title = re.search(r'group-title="([^"]*)"', current_meta)

                channels.append({
                    "id": tvg_id.group(1) if tvg_id else "",
                    "name": rebranded_name,
                    "group": default_group if not group_title else group_title.group(1),
                    "logo": tvg_logo.group(1) if tvg_logo else "",
                    "url": line
                })
                current_meta = None
    except Exception as e:
        print(f" [!] Warning: Could not fetch {source_url}: {e}")

    return channels

def generate_m3u_file(channel_list, output_path, epg_url="https://raw.githubusercontent.com/pak9een-repo/assets/main/epg/pak9een_guide.xml"):
    """Writes standardized M3U file with Pak9een metadata."""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f'#EXTM3U x-tvg-url="{epg_url}"\n')
        f.write("# Pak9een TVBox Official Curated Playlist\n")
        f.write("# Reverse Engineered & Rebranded (REA Engine)\n\n")

        for ch in channel_list:
            f.write(f'#EXTINF:-1 tvg-id="{ch.get("id","")}" tvg-name="{ch["name"]}" tvg-logo="{ch.get("logo","")}" group-title="{ch.get("group","Malaysia TV")}",{ch["name"]}\n')
            f.write(f'{ch["url"]}\n\n')

    print(f"[V] Generated M3U playlist: {output_path} ({len(channel_list)} channels)")

def main():
    print("=" * 60)
    print(" Pak9een M3U Ingestion & Rebranding Engine")
    print("=" * 60)

    # 1. Generate Curated Malaysia Pack
    my_out = OUT_DIR / "pak9een_malaysia.m3u"
    generate_m3u_file(MY_CURATED_CHANNELS, my_out)

    # 2. Generate Master All-In-One Pack (Malaysia + Int + Sports)
    master_channels = MY_CURATED_CHANNELS + INT_CURATED_CHANNELS
    master_out = OUT_DIR / "pak9een_master.m3u"
    generate_m3u_file(master_channels, master_out)

    print("\n[V] M3U Generation complete. Files ready in 'output/' folder.")

if __name__ == "__main__":
    main()
