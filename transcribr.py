"""
- [ ] create a SQLite database.
- [ ] feedparser to scrape a specific podcast feed and add podcast episodes to a table (using raw SQL or SQLModel/Alchemy)
- [ ] create httpx method to chunk download attachment MP3s and store into a directory watched by MacWhisper Pro [and converted into a CSV|JSON transcript].
- [ ] once transcript is complete (via watchdog), extract default speakers, MP3 ID3 tags, and update SQLite w/ transcript and data.
4. delete the CSV and MP3 to free up space.
5. go to step 2 and download another MP3 (based on most recent podcast episide without a transcript, sorted by publication date so we focus on newest episodes first).
"""

import logging
import time

from watchdog.events import FileSystemEvent, PatternMatchingEventHandler
from watchdog.observers import Observer

import lib

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger(__name__)


class CsvHandler(PatternMatchingEventHandler):
    def __init__(self):
        super().__init__(
            patterns=["*.csv"], ignore_directories=True, case_sensitive=False
        )

    def on_created(self, event: FileSystemEvent) -> None:
        logger.info(
            f"[csv] Watchdog recieved {event.event_type} event: {event.src_path}"
        )

        lib.process_transcript(event.src_path)
        lib.download_latest_transcript()
        # TODO:
        # - [ ] Extract ID3 info from MP3.
        # - [ ] Update SQLite w/ transcript CSV, default speakers JSON, ID3 JSON, Markdown trascript(?).
        # - [ ] Delete .csv and .mp3 files.
        # - [x] Query SQLite for next MP3 without a transcript (if any).


observer = Observer()
observer.schedule(CsvHandler(), path="tmp", recursive=False)
observer.start()

# Download an MP3 to start the transcript pipeline (if there are any pending episodes without a transcript).
lib.download_latest_transcript()

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\nQuitting...")
finally:
    observer.stop()
    observer.join()
