from typing import Optional

from pydantic import BaseModel


class Podcast(BaseModel):
    id: str
    title: str
    subtitle: Optional[str] = None
    summary: Optional[str] = None
    author: str
    image: str
    link: Optional[str] = None
    explicit: bool = False
    type: str
    updated: str
    etag: Optional[str] = None
    last_modified: Optional[str] = None
