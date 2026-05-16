"""
YouTube Newsletter Generator - Main Script
Ties together all the pieces: fetch videos → get transcripts → write articles → send email
Tracks processed videos to avoid sending duplicates.
"""

from logger_config import logger
from get_videos import main as fetch_videos
from get_transcripts import get_transcripts_for_videos
from write_articles import write_articles_for_videos
from send_email import send_newsletter
from video_tracker import filter_new_videos, mark_videos_processed, get_processed_count


def run():
    """
    Run the full newsletter pipeline.
    """
    try:
        logger.info("=" * 60)
        logger.info("  YOUTUBE NEWSLETTER GENERATOR")
        logger.info("=" * 60)
        logger.info(f"  Previously processed: {get_processed_count()} videos")

        # Step 1: Fetch latest videos from your channels
        logger.info("\n📺 STEP 1: Fetching latest videos...\n")
        videos = fetch_videos()

        if not videos:
            logger.warning("No videos found. Check your channel list.")
            return

        # Step 1b: Filter out already-processed videos
        logger.info("\n🔍 Checking for new videos...\n")
        new_videos = filter_new_videos(videos)

        if not new_videos:
            logger.info("No new videos to process. All videos have been sent before.")
            logger.info("=" * 60)
            return

        logger.info(f"\n  → {len(new_videos)} new video(s) to process\n")

        # Step 2: Get transcripts for those videos
        # (Logging already handled inside get_transcripts_for_videos)
        videos_with_transcripts = get_transcripts_for_videos(new_videos)

        if not videos_with_transcripts:
            logger.warning("No transcripts available for any videos.")
            return

        # Step 3: Generate articles using AI
        # (Logging already handled inside write_articles_for_videos)
        articles = write_articles_for_videos(videos_with_transcripts)

        if not articles:
            logger.warning("No articles generated.")
            return

        # Step 3b: Mark videos as processed (article generated)
        mark_videos_processed(videos_with_transcripts, status="processed")
        logger.info(f"\n  ✓ Generated and marked {len(videos_with_transcripts)} video(s) as processed")

        # Step 4: Send the newsletter via email
        logger.info("\n📧 STEP 4: Sending newsletter...\n")
        success = send_newsletter(articles)

        # Step 5: Mark videos as sent (only if email sent successfully)
        if success:
            from video_tracker import mark_videos_sent
            mark_videos_sent(videos_with_transcripts)
            logger.info(f"\n  ✓ Sent and marked {len(videos_with_transcripts)} video(s) as sent")
        else:
            logger.error("\n  ✗ Failed to send newsletter. Check your GMAIL credentials or SMTP logs.")
            logger.info("  Articles are saved and marked as 'processed', but not 'sent'. You can send them manually from the dashboard.")

        logger.info("\n" + "=" * 60)
        logger.info("  DONE!")
        logger.info("=" * 60)

        return articles

    except Exception as e:
        logger.critical(f"\n  ‼ FATAL ERROR in pipeline: {e}", exc_info=True)
        return None


if __name__ == "__main__":
    run()
