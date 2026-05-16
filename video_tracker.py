"""
Video Tracker: Keeps track of which videos have already been processed.
This prevents sending duplicate articles for the same video.
"""

import os
import json
from datetime import datetime
from logger_config import logger

# File to store processed video IDs
TRACKER_FILE = os.path.join(os.path.dirname(__file__), "processed_videos.json")


def load_processed_videos():
    """
    Load the list of already-processed video IDs from file.
    """
    if os.path.exists(TRACKER_FILE):
        with open(TRACKER_FILE, "r") as f:
            return json.load(f)
    return {"videos": {}}


def save_processed_videos(data):
    """
    Save the processed videos list to file.
    """
    with open(TRACKER_FILE, "w") as f:
        json.dump(data, f, indent=2)


def is_video_processed(video_id):
    """
    Check if a video has already been processed (either article generated or email sent).
    """
    data = load_processed_videos()
    return video_id in data["videos"]


def is_video_sent(video_id):
    """
    Check if a video newsletter has already been sent.
    """
    data = load_processed_videos()
    video = data["videos"].get(video_id)
    if not video:
        return False
    # If status is missing, we assume it's 'sent' (backward compatibility)
    return video.get("status") == "sent" or "status" not in video


def mark_video_processed(video_id, title, channel, status="processed"):
    """
    Mark a video as processed. 
    Status can be "processed" (article generated) or "sent" (email sent).
    """
    data = load_processed_videos()
    data["videos"][video_id] = {
        "title": title,
        "channel": channel,
        "processed_at": datetime.now().isoformat(),
        "status": status
    }
    save_processed_videos(data)


def update_video_status(video_id, status):
    """
    Update the status of an already processed video.
    """
    data = load_processed_videos()
    if video_id in data["videos"]:
        data["videos"][video_id]["status"] = status
        data["videos"][video_id]["updated_at"] = datetime.now().isoformat()
        save_processed_videos(data)
        return True
    return False


def filter_new_videos(videos):
    """
    Filter out videos that have already been processed (article generated).
    Returns only new videos.
    """
    new_videos = []

    for video in videos:
        if is_video_processed(video["video_id"]):
            logger.info(f"  ⏭ Skipping (already processed): {video['title'][:50]}...")
        else:
            new_videos.append(video)

    return new_videos


def mark_videos_processed(videos, status="processed"):
    """
    Mark multiple videos as processed.
    """
    for video in videos:
        mark_video_processed(video["video_id"], video["title"], video["channel"], status=status)


def mark_videos_sent(videos):
    """
    Mark multiple videos as sent.
    """
    for video in videos:
        update_video_status(video["video_id"], "sent")


def get_processed_count():
    """
    Get the total number of videos we've processed (article generated).
    """
    data = load_processed_videos()
    return len(data["videos"])


def get_sent_count():
    """
    Get the total number of videos we've sent.
    """
    data = load_processed_videos()
    return sum(1 for v in data["videos"].values() if v.get("status") == "sent" or "status" not in v)


# Utility to view/manage processed videos
if __name__ == "__main__":
    data = load_processed_videos()
    print(f"Total processed videos: {len(data['videos'])}\n")

    for video_id, info in data["videos"].items():
        status = info.get("status", "sent")
        print(f"• [{status.upper()}] {info['channel']}: {info['title'][:50]}")
        print(f"  Processed: {info['processed_at']}\n")
