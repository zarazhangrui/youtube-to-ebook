import os
import json
import requests
from dotenv import load_dotenv
from write_articles import write_article
from logger_config import logger

# Load environment variables
load_dotenv()

def debug_generation(video_id="vUARtyOvh5U"):
    """
    Debug the article generation for a specific video.
    """
    # 1. Load mock video data
    transcript_path = os.path.join("data", "cache", "transcripts", f"{video_id}.txt")
    if not os.path.exists(transcript_path):
        print(f"Error: Transcript not found at {transcript_path}")
        # List available transcripts
        print("Available transcripts:")
        for f in os.listdir("data/cache/transcripts"):
            if f.endswith(".txt"):
                print(f"  - {f[:-4]}")
        return

    with open(transcript_path, "r", encoding="utf-8") as f:
        transcript = f.read()

    # Mock video object
    video = {
        "video_id": video_id,
        "title": "Inside Abridge: The AI Listening to 100 Million Doctor Visits",
        "channel": "Latent Space",
        "url": f"https://www.youtube.com/watch?v={video_id}",
        "description": "Debug run",
        "transcript": transcript
    }

    # IMPORTANT: Delete existing cache for this video to force generation
    cache_file_en = os.path.join("data", "cache", "articles", f"{video_id}_en.md")
    cache_file_zh = os.path.join("data", "cache", "articles", f"{video_id}_zh.md")
    if os.path.exists(cache_file_en):
        os.remove(cache_file_en)
        print(f"Removed cached English article for {video_id}")
    if os.path.exists(cache_file_zh):
        os.remove(cache_file_zh)
        print(f"Removed cached Chinese article for {video_id}")

    print("\n" + "="*60)
    print(f"DEBUGGING GENERATION FOR: {video_id}")
    print("="*60)

    # 2. Test English generation
    print("\n--- Testing English Generation ---")
    try:
        article_en = write_article(video, language="en")
        if article_en:
            print(f"\n[SUCCESS] English article generated. Length: {len(article_en)}")
            print("Preview:\n", article_en[:500] + "...")
        else:
            print("\n[FAILED] English article generation returned None.")
    except Exception as e:
        print(f"\n[ERROR] English generation crashed: {e}")
        import traceback
        traceback.print_exc()

    # 3. Test Chinese generation
    print("\n--- Testing Chinese Generation ---")
    article_zh = write_article(video, language="zh")
    
    if article_zh:
        print("\n[SUCCESS] Chinese article generated.")
        print(f"Length: {len(article_zh)} characters")
        print("First 200 chars:", article_zh[:200])
    else:
        print("\n[FAILED] Chinese article generation failed.")

if __name__ == "__main__":
    import sys
    vid = "vUARtyOvh5U"
    if len(sys.argv) > 1:
        vid = sys.argv[1]
    
    debug_generation(vid)
