"""
Part 3: Transform Transcripts into Magazine Articles using Claude AI
Takes raw video transcripts and turns them into polished, readable articles.
"""

import os
import anthropic
import requests
import json
from dotenv import load_dotenv
from tqdm import tqdm
from logger_config import logger

# Load environment variables
load_dotenv()
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
LOCAL_MODEL_URL = os.getenv("LOCAL_MODEL_URL", "http://localhost:1234/api/v1/chat")
LOCAL_MODEL_NAME = os.getenv("LOCAL_MODEL_NAME", "qwen/qwen3.6-35b-a3b")
LOCAL_MODEL_SYSTEM_PROMPT = os.getenv("LOCAL_MODEL_SYSTEM_PROMPT", "You are a skilled magazine writer. Transform this YouTube video transcript into a well-written, engaging article.")

# Fallback configuration
FORCE_LOCAL_MODEL = False
IS_PLACEHOLDER_KEY = ANTHROPIC_API_KEY in [None, "", "your_anthropic_api_key_here"]

# Cache configuration
ARTICLE_CACHE_DIR = os.path.join(os.path.dirname(__file__), "data", "cache", "articles")
if not os.path.exists(ARTICLE_CACHE_DIR):
    os.makedirs(ARTICLE_CACHE_DIR)

# Create the Claude client only if a valid API key is provided
client = None
if not IS_PLACEHOLDER_KEY:
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
else:
    logger.info("  ℹ Anthropic API key is missing or placeholder. Using local model by default.")
    FORCE_LOCAL_MODEL = True


def write_article(video, language="en"):
    """
    Use AI to transform a video transcript into a magazine-style article.
    language: "en" for English, "zh" for Chinese.
    """
    video_id = video.get('video_id', 'unknown')
    cache_file = os.path.join(ARTICLE_CACHE_DIR, f"{video_id}_{language}.md")

    # 0. Check cache first (skip for 'unknown' IDs to avoid test collisions)
    if video_id != 'unknown' and os.path.exists(cache_file):
        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    logger.info(f"  ✓ Found cached {language} article for {video_id}")
                    return content
        except Exception as e:
            logger.warning(f"  ⚠ Error reading article cache: {e}")

    # Prompt selection based on language
    if language == "zh":
        prompt_lang_instruction = "Write the article in Simplified Chinese. Use a professional yet engaging style suitable for a high-end magazine like 'Caixin' or 'TMTPost'."
    else:
        prompt_lang_instruction = "Write the article in English. Think New Yorker or The Atlantic style."

    prompt = f"""You are a skilled magazine writer. Transform this YouTube video transcript into a well-written, engaging article.

VIDEO TITLE: {video['title']}
CHANNEL: {video['channel']}
VIDEO URL: {video['url']}

VIDEO DESCRIPTION:
{video.get('description', 'No description available')}

TRANSCRIPT:
{video['transcript']}

---

Remix this YouTube transcript into a magazine article. Guidelines:
- {prompt_lang_instruction}
- Use the video title and description to correct any transcription errors, especially names of people, companies, or technical terms.
- Start with an engaging headline (different from the video title)
- The audience is a curious individual who is generally smart but not a specialist.
- Capture the key insights, especially contrarian viewpoints, memorable anecdotes, and surprising insights.
- Do NOT include phrases like "In this video" - write it as a standalone article. Assume the reader has zero context.
- Format the article in clean markdown."""

    global FORCE_LOCAL_MODEL
    article = None

    # 1. Try Claude (if not forced to local)
    if client and not FORCE_LOCAL_MODEL:
        try:
            # Estimate total length for progress bar (often longer than transcript for short ones, shorter for long ones)
            transcript_len = len(video.get('transcript', ''))
            est_total = max(2000, transcript_len) 
            pbar = tqdm(total=est_total, desc=f"  [Claude] Generating {language}", unit="char", leave=False)
            
            article = ""
            with client.messages.stream(
                model="claude-sonnet-4-20250514",
                max_tokens=8000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            ) as stream:
                for text in stream.text_stream:
                    article += text
                    pbar.update(len(text))
            
            pbar.close()
        except Exception as e:
            if 'pbar' in locals(): pbar.close()
            logger.error(f"  ⚠ Claude API error: {e}")
            if "401" in str(e) or "authentication_error" in str(e):
                logger.error("  ‼ Authentication failed. Switching to local model.")
                FORCE_LOCAL_MODEL = True
            elif "429" in str(e):
                logger.error("  ‼ Rate limit exceeded. Switching to local model.")
                FORCE_LOCAL_MODEL = True
            else:
                logger.info("  ℹ Attempting fallback to local model for this request...")

    # 2. Try local model if Claude failed or was skipped
    if not article:
        logger.info(f"  → Generating {language} article with local model ({LOCAL_MODEL_NAME})...")
        try:
            payload = {
                "model": LOCAL_MODEL_NAME,
                "system_prompt": LOCAL_MODEL_SYSTEM_PROMPT if language == "en" else "你是一位资深的杂志主笔，请将这个视频转录内容改写为一篇深度、引人入胜的中文报道。",
                "input": prompt,
                "stream": True  # Request streaming
            }
            
            # Simple progress bar for local model
            pbar = tqdm(desc=f"  [Local] Generating {language}", unit="char", leave=False)
            
            response = requests.post(LOCAL_MODEL_URL, json=payload, timeout=600, stream=True)
            response.raise_for_status()
            
            article = ""
            for line in response.iter_lines():
                if line:
                    try:
                        line_text = line.decode('utf-8')
                        if line_text.startswith('data: '):
                            line_text = line_text[6:]
                        
                        if line_text.strip() == "[DONE]":
                            break
                            
                        data = json.loads(line_text)
                        
                        # Flexible parsing based on observed formats
                        chunk = None
                        if "choices" in data and len(data["choices"]) > 0:
                            delta = data["choices"][0].get("delta", {})
                            if "content" in delta:
                                chunk = delta["content"]
                            elif "message" in data["choices"][0]:
                                chunk = data["choices"][0]["message"].get("content", "")
                        elif data.get("type") == "message.delta" and "content" in data:
                            # Skip if this is reasoning (some models have a 'type' or 'role' in the delta)
                            if data.get("role") == "reasoning" or data.get("content_type") == "reasoning":
                                continue
                            chunk = data["content"]
                        elif data.get("type") == "chat.end" and "result" in data and not article:
                            # Only use the final result if we haven't received any deltas
                            chunk = data["result"].get("output")
                        elif "output" in data and not article: 
                            chunk = data["output"]
                        elif "response" in data and not article: 
                            chunk = data["response"]
                        
                        if chunk:
                            if isinstance(chunk, list):
                                for part in chunk:
                                    if isinstance(part, dict):
                                        if part.get("type") == "reasoning":
                                            continue
                                        text = part.get("text", part.get("content", ""))
                                        if text:
                                            article += text
                                            pbar.update(len(text))
                                    else:
                                        text = str(part)
                                        article += text
                                        pbar.update(len(text))
                            elif isinstance(chunk, str):
                                article += chunk
                                pbar.update(len(chunk))
                            
                    except Exception as json_e:
                        # Some models might send raw text or different formats
                        continue
            
            pbar.close()
            
            if article:
                logger.info(f"  ℹ Final article length: {len(article)} characters")
            else:
                logger.warning(f"  ⚠ Article is empty after processing")
                
        except requests.exceptions.HTTPError as e:
            if 'pbar' in locals(): pbar.close()
            logger.error(f"  ✗ Local model HTTP error: {e}")
            if e.response is not None:
                logger.error(f"  ✗ Response body: {e.response.text}")
        except Exception as e:
            if 'pbar' in locals(): pbar.close()
            logger.error(f"  ✗ Error generating {language} article with local model: {e}")
            import traceback
            logger.error(traceback.format_exc())

    # 3. Save to cache if successful (skip for 'unknown' IDs)
    if article and video_id != 'unknown':
        try:
            with open(cache_file, "w", encoding="utf-8") as f:
                f.write(article)
        except Exception as e:
            logger.warning(f"  ⚠ Failed to save {language} article to cache: {e}")

    return article


def write_articles_for_videos(videos):
    """
    Generate bilingual (EN and ZH) articles for all videos.
    """
    logger.info("\n✍️ STEP 3: Writing bilingual articles with AI...\n")
    if client and not FORCE_LOCAL_MODEL:
        logger.info("Using Claude AI (Sonnet 4)...")
    else:
        logger.info(f"Using local model ({LOCAL_MODEL_NAME})...")
    logger.info("=" * 60)

    articles = []
    
    # Progress bar for the overall video batch
    batch_pbar = tqdm(videos, desc="Batch Processing", unit="video")

    for video in batch_pbar:
        logger.info(f"Processing Video: {video['title'][:50]}...")
        batch_pbar.set_description(f"Processing: {video['title'][:30]}...")

        # Generate English version
        article_en = write_article(video, language="en")
        
        # Generate Chinese version
        article_zh = write_article(video, language="zh")

        if article_en and article_zh:
            articles.append({
                "title": video["title"],
                "channel": video["channel"],
                "url": video["url"],
                "article_en": article_en,
                "article_zh": article_zh
            })
            logger.info(f"  ✓ Bilingual articles generated!\n")
        elif article_en or article_zh:
            # If only one version is successful, we still append but note it
            articles.append({
                "title": video["title"],
                "channel": video["channel"],
                "url": video["url"],
                "article_en": article_en if article_en else "English version failed to generate.",
                "article_zh": article_zh if article_zh else "中文版生成失败。"
            })
            logger.info(f"  ⚠ Partially generated (EN: {'✓' if article_en else '✗'}, ZH: {'✓' if article_zh else '✗'})\n")
        else:
            logger.error(f"  ✗ Failed to generate any version for: {video['title'][:50]}\n")

    logger.info("=" * 60)
    logger.info(f"Generated bilingual content for {len(articles)} videos")

    return articles


# Test it standalone
if __name__ == "__main__":
    # Test with a mock video using the user's specific text
    test_video = {
        "video_id": "test_simplicity",
        "title": "The Power of Simplicity",
        "channel": "Antigravity Labs",
        "url": "https://youtube.com/watch?v=test",
        "transcript": "Hello everyone, today we're going to talk about something really exciting. I've been working on this project for months and I can't wait to share it with you. The main idea is simple but powerful..."
    }

    print("\n🚀 Testing bilingual article generation pipeline...\n")
    results = write_articles_for_videos([test_video])
    
    if results:
        article_data = results[0]
        print(f"\n✅ SUCCESSFULLY GENERATED BILINGUAL CONTENT")
        print(f"Title: {article_data['title']}")
        print("-" * 30)
        print(f"English Article Snippet (First 200 chars):\n{article_data['article_en'][:200]}...")
        print("-" * 30)
        print(f"Chinese Article Snippet (First 200 chars):\n{article_data['article_zh'][:200]}...")
        print("-" * 30)
    else:
        print("\n❌ Failed to generate articles.")
