import json, csv, sys, os
from google import genai

with open("/root/.env") as f:
    for line in f:
        if line.startswith("GEMINI_API_KEY"):
            os.environ["GEMINI_API_KEY"] = line.strip().split("=",1)[1]

try:
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
except Exception as e:
    print("Error initializing Gemini API:", e)
    sys.exit(1)

if not os.path.exists("raw_videos.json"):
    print("raw_videos.json not found!")
    sys.exit(1)

with open("raw_videos.json", "r", encoding="utf-8") as f:
    videos = json.load(f)

csv_filename = "videos_rich.csv"
with open(csv_filename, "w", encoding="utf-8", newline="") as f:
    writer = csv.writer(f)
    writer.writerow([
        "Video ID", "Title", "URL", "Duration (sec)", "Views",
        "Clickbait Score (1-10)", "Kategori", "İzleyici Hissi", "CTA Tavsiyesi"
    ])

    for i, v in enumerate(videos):
        vid = v.get("id", "")
        title = v.get("title", "")
        url = v.get("url", "")
        duration = v.get("duration", 0)
        views = v.get("view_count", "")

        # Optional: Print progress but clear line to avoid spamming
        print(f"[{i+1}/{len(videos)}] Processing: {title[:40]}...")

        try:
            r = client.models.generate_content(
                model="gemini-2.0-flash",
                contents=f"""Şu YouTube video başlığını analiz et. SADECE 4 değeri virgülle ayırarak yaz, başka bir açıklama yapma:
1. CLICKBAIT SKORU: 1 ile 10 arası puan (10 çok clickbait)
2. KATEGORİ: Eğitim | Eğlence | Vlog | Haber | Sağlık | İnceleme
3. İZLEYİCİ HİSSİ: Merak | Korku | Bilgi | Aciliyet | Komedi
4. TAVSİYE: (Başlığı nasıl daha iyi yapabiliriz? 3-4 kelime)

BAŞLIK: {title}"""
            )
            # e.g., "8, Sağlık, Merak, Soru cümlesi ekleyin"
            ans = r.text.strip().split(',')
            if len(ans) >= 4:
                cb = ans[0].strip()
                cat = ans[1].strip()
                feel = ans[2].strip()
                advice = ",".join(ans[3:]).strip()
            else:
                cb, cat, feel, advice = "Belirsiz", "Belirsiz", "Belirsiz", r.text.strip()[:50]
        except Exception as e:
            cb, cat, feel, advice = "Hata", "Hata", "Hata", str(e)

        writer.writerow([vid, title, url, duration, views, cb, cat, feel, advice])

print(f"TAMAMLANDI --> {csv_filename}")
