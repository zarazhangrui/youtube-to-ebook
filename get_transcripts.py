"""
Part 2: Extract Transcripts from YouTube Videos
This script uses the Supadata API to fetch transcripts reliably.
Unlike the youtube-transcript-api library, Supadata doesn't get blocked by YouTube.
"""

import os
import time
import requests
import json
from dotenv import load_dotenv
from youtube_transcript_api import YouTubeTranscriptApi
from logger_config import logger

# Load the API key from .env file
load_dotenv()
SUPADATA_API_KEY = os.getenv("SUPADATA_API_KEY")

# Supadata API endpoint for transcripts (works for YouTube, TikTok, Instagram, etc.)
SUPADATA_TRANSCRIPT_URL = "https://api.supadata.ai/v1/transcript"

# Cache configuration
CACHE_DIR = os.path.join(os.path.dirname(__file__), "data", "cache", "transcripts")
if not os.path.exists(CACHE_DIR):
    os.makedirs(CACHE_DIR)


def get_transcript(video_id):
    """
    Get the transcript for a YouTube video.
    Checks local cache first, then tries Supadata API, then falls back to free API.
    """
    # 0. Check cache first
    cache_file = os.path.join(CACHE_DIR, f"{video_id}.txt")
    if os.path.exists(cache_file):
        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content:
                    logger.info(f"  ✓ Found cached transcript for {video_id}")
                    return content
        except Exception as e:
            logger.warning(f"  ⚠ Error reading cache for {video_id}: {e}")

    # 1. Try Supadata if API key is configured
    transcript = None
    if SUPADATA_API_KEY and SUPADATA_API_KEY != "your_supadata_api_key_here":
        try:
            # Build the YouTube URL from the video ID
            youtube_url = f"https://www.youtube.com/watch?v={video_id}"

            # Make the API request to Supadata
            response = requests.get(
                SUPADATA_TRANSCRIPT_URL,
                params={
                    "url": youtube_url,
                    "text": "true"
                },
                headers={
                    "x-api-key": SUPADATA_API_KEY
                },
                timeout=60
            )

            if response.status_code == 200:
                data = response.json()
                if "content" in data and data["content"]:
                    transcript = data["content"].strip()
                elif "transcript" in data:
                    segments = data["transcript"]
                    if segments:
                        transcript = " ".join(seg.get("text", "") for seg in segments).strip()
            
            # Handle specific failure cases to provide better feedback
            if response.status_code == 401:
                logger.warning(f"  ⚠ Supadata API key is invalid. Falling back to free service...")
            elif response.status_code == 429:
                logger.warning(f"  ⚠ Supadata rate limit exceeded. Falling back to free service...")
            elif response.status_code == 404:
                logger.warning(f"  ⚠ Supadata couldn't find a transcript. Falling back to free service...")
            elif response.status_code != 200:
                logger.warning(f"  ⚠ Supadata API error ({response.status_code}). Falling back to free service...")

        except Exception as e:
            logger.error(f"  ⚠ Supadata connection error: {e}. Falling back to free service...")
    else:
        logger.info(f"  ℹ Supadata API key not configured. Using free service...")

    # 2. Fallback to youtube-transcript-api if no transcript yet
    if not transcript:
        try:
            transcript_list = YouTubeTranscriptApi.get_transcript(video_id)
            if transcript_list:
                transcript = " ".join(seg.get("text", "") for seg in transcript_list).strip()
        except Exception as e:
            if "Subtitles are disabled" in str(e):
                logger.error(f"  ✗ Subtitles are disabled for this video")
            else:
                logger.error(f"  ✗ Fallback failed: {str(e)[:100]}")

    # 3. Save to cache if successful
    if transcript:
        try:
            with open(cache_file, "w", encoding="utf-8") as f:
                f.write(transcript)
        except Exception as e:
            logger.warning(f"  ⚠ Failed to save transcript to cache: {e}")

    return transcript


def get_transcripts_for_videos(videos):
    """
    Get transcripts for a list of videos.
    Takes the video list from get_videos.py and adds transcripts.
    """
    logger.info("\n📝 STEP 2: Extracting transcripts...\n")
    logger.info("=" * 60)

    for i, video in enumerate(videos):
        logger.info(f"Processing: {video['title'][:50]}...")

        transcript = get_transcript(video["video_id"])

        if transcript:
            video["transcript"] = transcript
            word_count = len(transcript.split())
            logger.info(f"  ✓ Got {word_count} words\n")
        else:
            video["transcript"] = None
            logger.info(f"  ✗ No transcript available\n")

        # Small delay between requests to be nice to the API
        if i < len(videos) - 1:
            time.sleep(1)

    # Filter out videos without transcripts
    videos_with_transcripts = [v for v in videos if v.get("transcript")]

    logger.info("=" * 60)
    logger.info(f"Got transcripts for {len(videos_with_transcripts)} of {len(videos)} videos")

    return videos_with_transcripts


# Test it standalone
if __name__ == "__main__":
    # Test with a sample video
    test_video_id = "dQw4w9WgXcQ"  # Rick Astley - Never Gonna Give You Up
    print("Testing Supadata transcript extraction...")
    print(f"API Key configured: {'Yes' if SUPADATA_API_KEY and SUPADATA_API_KEY != 'your_supadata_api_key_here' else 'No'}")
    transcript = get_transcript(test_video_id)
    if transcript:
        print(f"Got transcript! First 200 chars:\n{transcript[:200]}...")
    else:
        print("Failed to get transcript")
