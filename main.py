"""
0. create a SQLite database.
1. feedparser to scrape a specific podcast feed and add podcast episodes to a table (using raw SQL or SQLModel/Alchemy)
2. create httpx method to chunk download attachment MP3s and store into a directory watched by MacWhisper Pro [and converted into a CSV|JSON transcript].
3. once transcript is complete (via watchdog), extract default speakers, MP3 ID3 tags, and update SQLite w/ transcript and data.
4. delete the CSV and MP3 to free up space.
5. go to step 2 and download another MP3 (based on most recent podcast episide without a transcript, sorted by publication date so we focus on newest episodes first).
"""

import json

import feedparser

import queries
from lib import parse_episode, parse_podcast


def main():
    res = feedparser.parse("https://feeds.captivate.fm/internet/")
    h: feedparser.FeedParserDict = res.headers  # pyright: ignore[reportAssignmentType]
    podcast = parse_podcast(res.get("feed") or {})
    podcast.etag = h.get("etag")  # pyright: ignore[reportAttributeAccessIssue]
    podcast.last_modified = h.get("last_modified")  # pyright: ignore[reportAttributeAccessIssue]

    # TODO: create SQLModel wrappers to INSERT OR IGNORE Podcast.
    # print(json.dumps(podcast.model_dump(), indent=2))

    episodes = [
        parse_episode(episode, podcast.id) for episode in res.get("entries") or []
    ]
    # TODO: Create SQLModel wrappers to bulk INSERT OR IGNORE Episodes.
    # print(json.dumps(episodes, indent=2))
    queries.episodes__insert(episodes)


if __name__ == "__main__":
    main()
