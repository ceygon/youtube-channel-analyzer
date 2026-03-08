import json, csv, sys, os
from google import genai

deep_mode = "--deep" in sys.argv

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
    headers = [
        "Video ID", "Yükleme Tarihi", "Title", "URL", "Duration (sec)", "Views",
        "Likes", "Yorum Sayısı", "Etiketler (Tags)",
        "Clickbait Score (1-10)", "Kategori", "İzleyici Hissi", "CTA Tavsiyesi"
    ]
    if deep_mode:
        headers.append("Yorum Duygu Analizi (Sentiment)")
    writer.writerow(headers)

    for i, v in enumerate(videos):
        vid = v.get("id", "")
        title = v.get("title", "")
        url = v.get("url", "")
        duration = v.get("duration", 0)
        views = v.get("view_count", "")
        likes = v.get("like_count", "")
        comment_count = v.get("comment_count", "")
        upload_date = v.get("upload_date", "")
        tags = ", ".join(v.get("tags", [])[:5]) # Ilk 5 etkiketi al

        print(f"[{i+1}/{len(videos)}] Processing: {title[:40]}...")

        try:
            prompt = f"""Şu YouTube video başlığını analiz et. SADECE 4 değeri virgülle ayırarak yaz, başka bir açıklama yapma:
1. CLICKBAIT SKORU: 1 ile 10 arası puan (10 çok clickbait)
2. KATEGORİ: Eğitim | Eğlence | Vlog | Haber | Sağlık | İnceleme
3. İZLEYİCİ HİSSİ: Merak | Korku | Bilgi | Aciliyet | Komedi
4. TAVSİYE: (Başlığı nasıl daha iyi yapabiliriz? 3-4 kelime)

BAŞLIK: {title}"""
            r = client.models.generate_content(model="gemini-2.0-flash", contents=prompt)
            ans = r.text.strip().split(',')
            if len(ans) >= 4:
                cb = ans[0].strip(); cat = ans[1].strip(); feel = ans[2].strip(); advice = ",".join(ans[3:]).strip()
            else:
                cb, cat, feel, advice = "Belirsiz", "Belirsiz", "Belirsiz", r.text.strip()[:50]
        except Exception as e:
            cb, cat, feel, advice = "Hata", "Hata", "Hata", str(e)

        row = [vid, upload_date, title, url, duration, views, likes, comment_count, tags, cb, cat, feel, advice]

        if deep_mode:
            comments = v.get("comments", [])
            sentiment_summary = "Yorum Yok"
            if comments:
                comments_text = "\\n".join(comments[:10])
                try:
                    prompt_sentiment = f"""Şu yorumları analiz et ve BİR CÜMLE ile ajans diliyle özetle (Satın alma niyeti var mı, şikayet mi, bilgi odağı mı vs). 
YORUMLAR:
{comments_text}"""
                    r_sent = client.models.generate_content(model="gemini-2.0-flash", contents=prompt_sentiment)
                    sentiment_summary = r_sent.text.strip().replace('\\n', ' ')
                except:
                    sentiment_summary = "Analiz Hatası"
            row.append(sentiment_summary)

        writer.writerow(row)

print(f"TAMAMLANDI --> {csv_filename}")
