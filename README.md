# 📰 The Digest: YouTube-to-Ebook Newsletter

Transform your favorite YouTube channels into a beautifully curated, bilingual magazine delivered straight to your inbox and Kindle.

---

## 🌟 Key Features

*   **Bilingual Generation (EN/CN)**: Automatically generates side-by-side English and Chinese articles for every video.
*   **Magazine-Style Writing**: Uses AI to transform raw transcripts into polished, engaging articles (New Yorker/Atlantic style).
*   **Dual-Model Support**: Native support for **Claude 3.5 Sonnet** or local **LLMs** (via LM Studio/Ollama) with automatic fallback.
*   **High-Reliability Transcripts**: Integrated with **Supadata API** to bypass YouTube blocking and fetch high-quality transcripts.
*   **EPUB & Kindle Support**: Generates professional EPUB ebooks with clickable tables of contents.
*   **Interactive Dashboard**: A premium Streamlit-based web interface for managing channels, prompts, and schedules.
*   **Smart Tracking**: Distinguishes between "Processed" (article generated) and "Sent" (email delivered) states.
*   **Persistent Caching**: Saves transcripts and generated articles locally to prevent redundant API calls.

---

## 🚀 Quick Start

### 1. Installation

We recommend using [pixi](https://pixi.sh/) for a seamless, cross-platform environment setup.

```bash
# Clone the repository
git clone https://github.com/zarazhangrui/youtube-to-ebook.git
cd youtube-to-ebook

# Install dependencies using pixi
pixi install

# Or using standard pip
pip install -r requirements.txt
```

### 2. Configuration

Copy the example environment file and add your API keys:

```bash
cp .env.example .env
```

**Required Keys in `.env`:**
*   `YOUTUBE_API_KEY`: For fetching latest videos from channels.
*   `SUPADATA_API_KEY`: Highly recommended for reliable transcripts (get it at [supadata.ai](https://supadata.ai/)).
*   `ANTHROPIC_API_KEY`: For Claude AI. If left empty, the system will use your **Local Model**.
*   `GMAIL_ADDRESS` & `GMAIL_APP_PASSWORD`: For automated email delivery.

---

## 🔑 Getting API Keys

To get the most out of this tool, you'll need a few API keys:

1.  **YouTube Data API**: Required to fetch channel videos.
    *   Go to [Google Cloud Console](https://console.cloud.google.com/apis/credentials).
    *   Create a "YouTube Data API v3" key.
2.  **Supadata API**: Highly recommended for bypassing YouTube's transcript blocks.
    *   Sign up at [supadata.ai](https://supadata.ai/).
3.  **Anthropic API**: For the best magazine-style writing (Claude 3.5 Sonnet).
    *   Get it at [console.anthropic.com](https://console.anthropic.com/).
4.  **Gmail App Password**: For secure automated email delivery.
    *   Enable 2FA on your Google account and create an **App Password** at [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords).

### 3. Add Your Channels

Open `get_videos.py` and add your favorite YouTube channel handles to the `CHANNELS` list:

```python
CHANNELS = [
    "@LatentSpacePod",
    "@ycombinator",
    "@a16z",
    # ... add more here
]
```

### 4. Run the Pipeline

```bash
# Using pixi (recommended)
pixi run python main.py

# Standard python
python main.py
```

## Getting API Keys

### YouTube Data API (Free)
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable "YouTube Data API v3"
4. Create credentials → API Key
5. Copy to `.env`

### Anthropic API
1. Go to [Anthropic Console](https://console.anthropic.com/)
2. Create an API key
3. Copy to `.env`

### Supadata API (Recommended)
1. Go to [Supadata](https://supadata.ai/)
2. Create an account and get your API key
3. Copy to `.env`

### Gmail App Password (Optional)
1. Go to [Google Account Security](https://myaccount.google.com/security)
2. Enable **2-Step Verification**
3. Go to [App passwords](https://myaccount.google.com/apppasswords)
4. Generate a new app password for "Mail"
5. Copy the 16-character code to `.env`

## 🎨 Web Dashboard

Manage your newsletter studio through a beautiful web interface:

```bash
# Launch the dashboard
pixi run streamlit run dashboard.py
```

The dashboard allows you to:
*   **Add/Remove Channels**: Easily manage your subscription list.
*   **Customize Writing Style**: Edit the AI prompt directly in the UI.
*   **State Management**: Track which videos are generated vs. sent.
*   **Manual Send**: Send individual "Processed" articles that failed initial delivery.
*   **Archive**: Browse and download past EPUB/HTML newsletters.
*   **Scheduling**: Set up automatic weekly runs (macOS LaunchAgents).

---

## ⚡ Automation (Mac)

You can automate the newsletter to run on a schedule (e.g., every Wednesday at 7 AM) using the included macOS `LaunchAgent` templates:

1.  **Update Paths**: Open `run_newsletter.sh` and `com.youtube.newsletter.plist` and update the absolute paths to match your local installation.
2.  **Install the Plist**:
    ```bash
    cp com.youtube.newsletter.plist ~/Library/LaunchAgents/
    ```
3.  **Load the Task**:
    ```bash
    launchctl load ~/Library/LaunchAgents/com.youtube.newsletter.plist
    ```
4.  **Manual Test**: You can trigger the script anytime with `bash run_newsletter.sh`.

---

## 🤖 Local LLM Fallback

If you don't have an Anthropic API key, or prefer running models locally:

1.  Start your local server (e.g., **LM Studio** or **Ollama**).
2.  Ensure it is OpenAI-compatible (default: `http://localhost:1234/v1`).
3.  Configure your `.env`:
    ```bash
    LOCAL_MODEL_URL=http://localhost:1234/v1/chat/completions
    LOCAL_MODEL_NAME=your-model-name
    ```

---

## 📁 Project Structure

```text
├── main.py              # Main entry point (full pipeline)
├── dashboard.py         # Streamlit web dashboard
├── get_videos.py        # Channel management & video discovery
├── get_transcripts.py   # Transcript extraction (Supadata + Fallback)
├── write_articles.py    # AI article generation (Bilingual + Cache)
├── send_email.py        # EPUB generation & Gmail delivery
├── video_tracker.py     # State tracking (Processed vs Sent)
├── data/
│   └── cache/           # Persistent transcript & article storage
└── newsletters/         # Archive of generated files
```

---

## 🛡️ Known Issues & Solutions

*   **Cloud IP Blocking**: YouTube frequently blocks requests from cloud providers (AWS, GitHub Actions).
    *   **Solution**: Run the script locally on your Mac or use a `SUPADATA_API_KEY`.
*   **Gmail Authentication Errors**: standard passwords don't work with Gmail's SMTP.
    *   **Solution**: Use a 16-character **App Password**.
*   **Bilingual Text Truncation**: Sometimes the article is cut short during generation.
    *   **Solution**: Increase the `max_tokens` value in `write_articles.py`.
*   **Transcript Noise**: Auto-generated transcripts can be messy.
    *   **Solution**: The system automatically uses the video title and description to help the AI correct technical terms and proper nouns.

---

MIT License • Built with Claude AI & Antigravity
