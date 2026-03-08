import sys
import json
import yt_dlp
from datetime import datetime

if len(sys.argv) < 2:
    print("Usage: python3 fetch_youtube.py <channel_url_or_handle> [--deep]")
    sys.exit(1)

target = sys.argv[1]
deep_mode = "--deep" in sys.argv

if not target.startswith("http"):
    if not target.startswith("@"):
        target = "@" + target
    target = f"https://www.youtube.com/{target}/videos"
elif not ("/videos" in target or "/shorts" in target):
    target = target.rstrip("/") + "/videos"

# We must NOT use flat extraction if we want likes, specific upload dates, and comments.
ydl_opts = {
    'extract_flat': False,
    'quiet': True,
    'playlistend': 30,  # Limit to 30 to keep execution time reasonable (~30-60s)
    'dump_single_json': True,
}

if deep_mode:
    print("DEEP DIVE MODU AKTİF: Yorumlar da çekiliyor...")
    ydl_opts['getcomments'] = True
    ydl_opts['extractor_args'] = {'youtube': ['max_comments=15']} # Limit to top 15 comments per video
else:
    print("STANDART MOD: Videoların tüm ana metrikleri (Beğeni, Yükleme Tarihi vs) çekiliyor...")
    ydl_opts['getcomments'] = False

try:
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(target, download=False)
        
        if 'entries' not in info:
            print("No videos found.")
            sys.exit(1)
            
        entries = list(info['entries'])
        print(f"Found {len(entries)} videos. Saving to raw_videos.json...")
        
        # We will parse out only what we need to save space, but we have everything now!
        clean_entries = []
        for v in entries:
            if not v: continue
            video_data = {
                "id": v.get("id"),
                "title": v.get("title"),
                "url": v.get("webpage_url", v.get("url")),
                "duration": v.get("duration"),
                "view_count": v.get("view_count"),
                "like_count": v.get("like_count"),
                "comment_count": v.get("comment_count"),
                "upload_date": v.get("upload_date"),
                "tags": v.get("tags", []),
                "comments": []
            }
            if deep_mode and "comments" in v and v["comments"]:
                # Grab the top text of comments
                for c in v.get("comments", [])[:15]:
                    video_data["comments"].append(c.get("text"))
            clean_entries.append(video_data)
            
        with open("raw_videos.json", "w", encoding="utf-8") as f:
            json.dump(clean_entries, f, ensure_ascii=False, indent=2)

except Exception as e:
    print("Error fetching videos:", str(e))
    sys.exit(1)
