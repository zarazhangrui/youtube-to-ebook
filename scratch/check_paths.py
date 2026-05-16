import os
from pathlib import Path
import video_tracker
import dashboard_dummy

PROJECT_DIR = Path(__file__).parent
DASHBOARD_TRACKER = PROJECT_DIR / "processed_videos.json"
TRACKER_FILE_FROM_MODULE = video_tracker.TRACKER_FILE

print(f"Current Directory: {os.getcwd()}")
print(f"Dashboard Tracker Path: {DASHBOARD_TRACKER}")
print(f"Module Tracker Path: {TRACKER_FILE_FROM_MODULE}")
print(f"Exists (Dashboard): {DASHBOARD_TRACKER.exists()}")
print(f"Exists (Module): {os.path.exists(TRACKER_FILE_FROM_MODULE)}")
