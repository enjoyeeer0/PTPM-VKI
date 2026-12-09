from pathlib import Path
import unittest
from unittest.mock import patch

import requests

from src.database import DatabaseRepository
from src.parser import ForumParser


FIXTURES = Path(__file__).with_name("fixtures")
TEST_URL = "https://news.ycombinator.com/item?id=8863"


class ForumParserTests(unittest.TestCase):
    def setUp(self):
        self.parser = ForumParser()

    @patch("src.parser.requests.get")
    def test_parse_page_extracts_comments_and_preserves_html(self, get):
        get.return_value.content = (FIXTURES / "thread.html").read_bytes()

        comments = self.parser.parse_page(TEST_URL)

        self.assertEqual([comment["id"] for comment in comments], [101, 102, 103])
        self.assertEqual(
            comments[0],
            {"id": 101, "name": "anna",
             "message": "Первое сообщение. <em>Разметка сохраняется.</em>"},
        )
        self.assertEqual(comments[1]["name"], "ivan")
        self.assertEqual(get.call_args.args, (TEST_URL,))
        self.assertIn("User-Agent", get.call_args.kwargs["headers"])
        self.assertGreater(get.call_args.kwargs["timeout"], 0)

    @patch("src.parser.requests.get")
    def test_parse_page_returns_empty_list_for_thread_without_comments(self, get):
        get.return_value.content = (FIXTURES / "empty_thread.html").read_bytes()
        self.assertEqual(self.parser.parse_page(TEST_URL), [])

    @patch("src.parser.requests.get")
    def test_parse_page_propagates_http_error(self, get):
        get.return_value.raise_for_status.side_effect = requests.HTTPError("404")
        with self.assertRaises(requests.HTTPError):
            self.parser.parse_page(TEST_URL)

    def test_save_to_db_inserts_comments_and_skips_existing_ids(self):
        repository = DatabaseRepository(":memory:")
        self.addCleanup(repository.close)
        repository.add(101, "anna", "Уже сохранённый комментарий")
        comments = self.parser.parse_html((FIXTURES / "thread.html").read_bytes())

        self.assertEqual(self.parser.save_to_db(comments, repository), 2)
        self.assertEqual(self.parser.save_to_db(comments, repository), 0)
        self.assertEqual(repository.get_by_id(101)["message"], "Уже сохранённый комментарий")
        self.assertEqual(repository.get_by_id(102), comments[1])
