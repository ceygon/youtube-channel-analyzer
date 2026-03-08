import sys
import json
import yt_dlp
from datetime import datetime

if len(sys.argv) < 2:
    print("Usage: python3 fetch_youtube.py <channel_url_or_handle>")
    sys.exit(1)

target = sys.argv[1]
if not target.startswith("http"):
    if not target.startswith("@"):
        target = "@" + target
    target = f"https://www.youtube.com/{target}"

ydl_opts = {
    'extract_flat': True,
    'quiet': True,
    'playlistend': 100,  # Grab up to 100 recent videos
}

print(f"Fetching videos from {target} (up to 100)...")
with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    info = ydl.extract_info(target, download=False)
    
    if 'entries' not in info:
        print("No videos found.")
        sys.exit(1)
        
    entries = list(info['entries'])
    print(f"Found {len(entries)} videos. Saving to raw_videos.json...")
    
    with open("raw_videos.json", "w", encoding="utf-8") as f:
        json.dump(entries, f, ensure_ascii=False, indent=2)
