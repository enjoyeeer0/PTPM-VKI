import sqlite3

import requests
from bs4 import BeautifulSoup

from .database import DatabaseRepository


class ForumParser:
    def parse_page(self, url: str) -> list[dict]:
        response = requests.get(url, headers={"User-Agent": "PTPM-Lab5/1.0"}, timeout=15)
        response.raise_for_status()
        return self.parse_html(response.content)

    def parse_html(self, html: str | bytes) -> list[dict]:
        soup = BeautifulSoup(html, "lxml")
        comments = []
        for row in soup.select("tr.athing.comtr[id]"):
            raw_id = str(row["id"])
            author = row.select_one('.comhead a[href^="user?id="]')
            content = row.select_one(".commtext")
            if not raw_id.isascii() or not raw_id.isdecimal():
                continue
            if author is None or content is None:
                continue
            comments.append({
                "id": int(raw_id),
                "name": author.get_text(strip=True),
                "message": content.decode_contents().strip(),
            })
        return comments

    def save_to_db(self, parsed_data: list[dict], repository: DatabaseRepository) -> int:
        inserted = 0
        for comment in parsed_data:
            try:
                repository.add(comment["id"], comment["name"], comment["message"])
            except sqlite3.IntegrityError as error:
                if error.sqlite_errorcode != sqlite3.SQLITE_CONSTRAINT_PRIMARYKEY:
                    raise
                continue
            inserted += 1
        return inserted
