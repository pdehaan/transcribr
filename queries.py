# TODO: Convert to SQLModel instead of raw sqlite3.

import sqlite3

DB_NAME = "transcribr.sqlite"

from models.episode import Episode
from models.podcast import Podcast


def podcasts__select():
    con = sqlite3.connect(DB_NAME)
    cur = con.cursor()
    sql = """
      SELECT p.*
      FROM podcasts p
      ORDER BY p.title ASC
    """
    res = cur.execute(sql).fetchall()
    con.close()

    return res


def episodes__update_transcript(id: str, csv: str):
    con = sqlite3.connect(DB_NAME)
    cur = con.cursor()
    sql = """
        UPDATE
            episodes
        SET
            transcript_csv = :transcript_csv
        WHERE
            id = :id
    """
    args = {"id": id, "transcript_csv": csv}
    cur.execute(sql, args)
    con.commit()


def episodes__insert(episodes: Episode | list[Episode]):
    if isinstance(episodes, Episode):
        episodes = [episodes]
    episodes_dict = [episode.model_dump() for episode in episodes]
    con = sqlite3.connect(DB_NAME)
    cur = con.cursor()
    sql = """
      INSERT OR IGNORE INTO episodes (id, title, podcast_id, published, enclosure_href, enclosure_length)
      VALUES (:id, :title, :podcast_id, :published, :enclosure_href, :enclosure_length)
    """
    res = cur.executemany(sql, episodes_dict)
    con.commit()


def episodes__select_latest_without_transcript():
    con = sqlite3.connect(DB_NAME)
    cur = con.cursor()
    sql = """
        SELECT e.id, e.title, e.enclosure_href
        FROM episodes e
        WHERE e.transcript_csv is null
        ORDER BY e.published DESC
    """
    res = cur.execute(sql).fetchone()
    con.close()
    return res


def podcast__insert(podcast: Podcast):
    """
    INSERT OR IGNORE INTO podcasts
    (id, title, subtitle, summary, author, image, link, explicit, type, updated, etag, last_modified)
    VALUES
    (:id, :title, :subtitle, :summary, :author, :image, :link, :explicit, :type, :updated, :etag, :last_modified)
    """
    pass
