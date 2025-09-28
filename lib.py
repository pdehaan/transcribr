import asyncio
import os
import re
from pathlib import Path

import httpx
from slugify import slugify

import queries
from models.episode import Episode
from models.podcast import Podcast


def download_latest_transcript():
    res = queries.episodes__select_latest_without_transcript()
    if res:
        print(res)
        id, title, enclosure_href = res
        download_mp3(href=enclosure_href, slug=id)


def download_mp3(href: str, slug: str):
    dest_filepath = Path("tmp") / f"{slug}.mp3"
    if not os.path.isfile(dest_filepath):
        asyncio.run(download_file_streamed(href, dest_filepath))
        print(f"File downloaded successfully: {dest_filepath}")
    else:
        print(f"File already downloaded: {dest_filepath}")


async def download_file_streamed(url: str, output_path: str | Path) -> None:
    async with httpx.AsyncClient(follow_redirects=True) as client:
        async with client.stream("GET", url) as response:
            response.raise_for_status()  # Raise an exception for bad status codes (4xx or 5xx)
            with open(output_path, "wb") as f:
                async for chunk in response.aiter_bytes():
                    f.write(chunk)


def parse_podcast(data) -> Podcast:
    title = data.get("title")
    return Podcast(
        id=slugify(title),  # data.get("podcast_guid"),
        title=title,
        subtitle=data.get("subtitle"),
        updated=data.get("updated"),
        author=data.get("author"),
        summary=data.get("summary") or data.get("content"),
        image=data.get("image", {}).get("href"),
        link=data.get("link"),
        explicit=data.get("itunes_explicit") or False,
        type=data.get("itunes_type"),
    )


def parse_episode(data, podcast_id: str) -> Episode:
    title = data.get("title") or data.get("itunes_title")
    summary = data.get("summary") or data.get("summary_detail", {}).get("base")
    enclosure = [link for link in data.get("links", []) if link["rel"] == "enclosure"]
    enclosure = enclosure[0] if len(enclosure) else {}

    # TODO: get better guid here. Probably "{poscast_id}-{published-yyyy-mm-dd}-{sha.7 of data['id']}"
    id = data.get("id")

    return Episode(
        id=id,
        podcast_id=podcast_id,
        title=title,
        summary=summary,
        enclosure_length=int(enclosure.get("length", "0")),
        enclosure_href=str(enclosure.get("href")),
        link=data.get("link"),
        image=data.get("image", {}).get("href"),
        published=data.get("published"),
        duration=data.get("itunes_duration"),
        explicit=data.get("itunes_explicit") or False,
        episode_type=data.get("itunes_episodetype"),
        transcript_url=data.get("podcast_transcript", {}).get("url"),
    )


def process_transcript(csv_path):
    mp3_path = re.sub(r".csv$", ".mp3", csv_path)
    csv_filename = os.path.basename(csv_path)

    id = os.path.splitext(csv_filename)[0]
    with open(csv_path, "r") as fp:
        csv = fp.read()

    # TODO: Extract ID3 from .mp3 file (and store as JSON blob).
    # TODO: Extract unique speaker names from .csv file (and store as JSON blob).
    # TODO: Convert transcript to .md text field (but won't have accurate speaker names until ).
    queries.episodes__update_transcript(id, csv)

    try:
        print(f"Deleting files: {id}.*")
        os.remove(csv_path)
        os.remove(mp3_path)
    except OSError as e:
        print(f"Error deleting file: {e}")
