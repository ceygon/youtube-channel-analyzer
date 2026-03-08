# YouTube Channel Analyzer 🚀

Built by **Ceyhun Özgür Gönül** - AI Powered Social Media Intelligence.

An AI-powered automation tool to scrape YouTube channel videos and analyze their titles/tags for Clickbait score, Audience Sentiment, and CTA recommendations using Gemini/Ollama. Built for Digital Agencies and Researchers.

## Features
- **Zero API Quotas:** Uses `yt-dlp` to fetch channel metadata (views, duration, titles) without touching the restricted official YouTube Data API.
- **AI-Enrichment:** Connects to Gemini API (or local Ollama) to score each video title for engagement metrics.
- **Agency Ready CSV:** Outputs a rich CSV (`videos_rich.csv`) ready to be plugged into LLM prompts for closing client pitches.

## Installation

1. Clone this repository to your VPS or local machine.
2. Install the required dependencies:
   ```bash
   pip3 install yt-dlp pandas requests google-genai
   ```
3. Set your API Key in your `~/.env` file:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```
4. Make the wrapper script executable:
   ```bash
   chmod +x youtube_analyze.sh
   ```

## Usage

Simply run the bash wrapper and provide the target YouTube handle:
```bash
# Example:
./youtube_analyze.sh @targetChannelName
```

### What happens behind the scenes?
1. `fetch_youtube.py` pulls the last 100 media records from the channel URL.
2. `enrich_youtube.py` analyzes the raw data with AI and appends Clickbait, Sentiment, and Recommendation scores.
3. A `videos_rich.csv` file is saved in the auto-generated timestamped run folder.
