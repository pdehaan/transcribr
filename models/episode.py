from typing import Optional

from pydantic import BaseModel


class Episode(BaseModel):
    id: str
    podcast_id: str
    title: str
    summary: str
    link: str
    image: Optional[str] = None
    enclosure_href: str
    enclosure_length: int = 0
    published: str
    duration: str
    explicit: bool = False
    episode_type: str
    transcript_url: Optional[str]
