import sqlite3
import unittest

from src.database import DatabaseRepository


class DatabaseRepositoryTests(unittest.TestCase):
    def setUp(self):
        self.repository = DatabaseRepository(":memory:")
        self.addCleanup(self.repository.close)

    def test_add_accepts_maximum_field_lengths(self):
        username, message = "я" * 256, "м" * 8096
        self.assertTrue(self.repository.add(1, username, message))
        self.assertEqual(self.repository.get_by_id(1)["message"], message)

    def test_add_rejects_duplicate_id_without_overwriting(self):
        self.repository.add(1, "anna", "Исходный текст")
        with self.assertRaises(sqlite3.IntegrityError):
            self.repository.add(1, "ivan", "Новый текст")
        self.assertEqual(self.repository.get_by_id(1)["name"], "anna")

    def test_add_rejects_values_with_incorrect_types(self):
        cases = [("1", "anna", "text"), (True, "anna", "text"),
                 (1, 42, "text"), (1, "anna", None)]
        for values in cases:
            with self.subTest(values=values), self.assertRaises(TypeError):
                self.repository.add(*values)

    def test_add_rejects_oversize_fields(self):
        for username, message in [("a" * 257, "text"), ("anna", "x" * 8097)]:
            with self.subTest(lengths=(len(username), len(message))):
                with self.assertRaises(ValueError):
                    self.repository.add(1, username, message)
        self.assertIsNone(self.repository.get_by_id(1))

    def test_get_by_id_returns_all_fields(self):
        self.repository.add(5, "anna", "<b>Привет</b>")
        self.assertEqual(
            self.repository.get_by_id(5),
            {"id": 5, "name": "anna", "message": "<b>Привет</b>"},
        )

    def test_get_by_id_returns_none_for_missing_comment(self):
        self.assertIsNone(self.repository.get_by_id(42))

    def test_get_by_name_returns_only_exact_matches_in_id_order(self):
        self.repository.add(3, "anna", "Третье")
        self.repository.add(2, "anna2", "Второе")
        self.repository.add(1, "anna", "Первое")
        self.assertEqual(
            [comment["id"] for comment in self.repository.get_by_name("anna")],
            [1, 3],
        )

    def test_get_by_name_returns_empty_list_for_unknown_author(self):
        self.repository.add(1, "anna", "Текст")
        self.assertEqual(self.repository.get_by_name("unknown"), [])

    def test_update_changes_only_message(self):
        self.repository.add(1, "anna", "До обновления")
        self.assertTrue(self.repository.update(1, "После обновления"))
        self.assertEqual(
            self.repository.get_by_id(1),
            {"id": 1, "name": "anna", "message": "После обновления"},
        )

    def test_update_returns_false_for_missing_comment(self):
        self.assertFalse(self.repository.update(42, "Новый текст"))
        self.assertIsNone(self.repository.get_by_id(42))

    def test_update_rejects_oversize_message_and_keeps_original(self):
        self.repository.add(1, "anna", "Исходный текст")
        with self.assertRaises(ValueError):
            self.repository.update(1, "x" * 8097)
        self.assertEqual(self.repository.get_by_id(1)["message"], "Исходный текст")

    def test_delete_removes_existing_comment(self):
        self.repository.add(1, "anna", "Текст")
        self.assertTrue(self.repository.delete(1))
        self.assertIsNone(self.repository.get_by_id(1))

    def test_delete_returns_false_for_missing_comment(self):
        self.assertFalse(self.repository.delete(42))
