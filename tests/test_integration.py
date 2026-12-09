from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import runpy
import unittest
from unittest.mock import Mock, patch

from src.controller import Controller
from src.database import TriangleRepository, TriangleResult
from src.interfaces import ConsoleInput, ConsoleSender, ResultSender, UserInput
from src.triangle import TriangleCalculator


class ControllerIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.database = TriangleRepository(":memory:")
        self.addCleanup(self.database.close)
        self.calculator = Mock(spec=TriangleCalculator, wraps=TriangleCalculator())
        self.reader = Mock(spec=UserInput)
        self.sender = Mock(spec=ResultSender)
        self.controller = Controller(self.reader, self.calculator, self.database, self.sender)

    def test_console_input_is_calculated_saved_and_sent(self):
        controller = Controller(ConsoleInput(), TriangleCalculator(), self.database, self.sender)
        with patch("builtins.input", side_effect=["3", "4", "5"]) as read:
            result = controller.run()
        expected = TriangleResult("разносторонний", "")
        self.assertEqual(read.call_count, 3)
        self.assertEqual(result, expected)
        self.assertEqual(self.database.get(("3", "4", "5")), expected)
        self.sender.send.assert_called_once_with("разносторонний")

    def test_second_request_uses_the_database_and_sends_again(self):
        self.reader.read_sides.return_value = ("4", "4", "5")
        first = self.controller.run()
        second = self.controller.run()
        self.assertEqual(second, first)
        self.calculator.calculate.assert_called_once_with("4", "4", "5")
        self.assertEqual(self.sender.send.call_count, 2)
        self.sender.send.assert_called_with("равнобедренный")

    def test_numeric_error_is_saved_and_sent(self):
        self.reader.read_sides.return_value = ("1", "2", "5")
        expected = TriangleResult("не треугольник", "Из этих длин нельзя построить треугольник.")
        self.assertEqual(self.controller.run(), expected)
        self.assertEqual(self.database.get(("1", "2", "5")), expected)
        self.sender.send.assert_called_once_with(expected.error_message)

    def test_text_input_error_is_saved_and_reused(self):
        self.reader.read_sides.return_value = ("три", "4", "5")
        expected = TriangleResult("", "Все три стороны должны быть числами.")
        self.assertEqual(self.controller.run(), expected)
        self.assertEqual(self.controller.run(), expected)
        self.assertEqual(self.database.get(("три", "4", "5")), expected)
        self.calculator.calculate.assert_called_once()

    def test_changing_one_side_creates_a_new_record(self):
        self.reader.read_sides.side_effect = [("3", "3", "3"), ("3", "4", "4")]
        self.assertEqual(self.controller.run().triangle_type, "равносторонний")
        self.assertEqual(self.controller.run().triangle_type, "равнобедренный")
        self.assertIsNotNone(self.database.get(("3", "3", "3")))
        self.assertIsNotNone(self.database.get(("3", "4", "4")))
        self.assertEqual(self.calculator.calculate.call_count, 2)

    def test_removing_record_causes_next_request_to_recalculate(self):
        sides = ("3", "4", "5")
        self.reader.read_sides.return_value = sides
        self.assertFalse(self.database.delete(sides))
        self.controller.run()
        self.assertTrue(self.database.delete(sides))
        self.assertIsNone(self.database.get(sides))
        self.controller.run()
        self.assertEqual(self.calculator.calculate.call_count, 2)

    def test_non_finite_side_is_recorded_as_numeric_error(self):
        self.reader.read_sides.return_value = ("3", "nan", "5")
        result = self.controller.run()
        self.assertEqual(result.triangle_type, "не треугольник")
        self.sender.send.assert_called_once_with(result.error_message)


class RepositoryTests(unittest.TestCase):
    def test_saved_result_survives_reopening_the_database(self):
        sides = ("4", "4", "5")
        expected = TriangleResult("равнобедренный", "")
        with TemporaryDirectory() as directory:
            path = Path(directory) / "triangles.sqlite3"
            with closing(TriangleRepository(path)) as database:
                database.add(sides, expected)
            with closing(TriangleRepository(path)) as database:
                self.assertEqual(database.get(sides), expected)

    def test_same_key_does_not_replace_the_saved_result(self):
        sides = ("3", "3", "3")
        expected = TriangleResult("равносторонний", "")
        with closing(TriangleRepository(":memory:")) as database:
            database.add(sides, expected)
            database.add(sides, TriangleResult("разносторонний", ""))
            self.assertEqual(database.get(sides), expected)


class ConsoleTests(unittest.TestCase):
    @patch("builtins.print")
    def test_sender_simulates_transfer_in_the_console(self, output):
        ConsoleSender().send("результат")
        output.assert_called_once_with("Имитация отправки: результат")

    def test_command_line_writes_a_result_and_a_log(self):
        with TemporaryDirectory() as directory:
            database_path = Path(directory) / "triangles.sqlite3"
            log_path = Path(directory) / "triangle.log"
            arguments = ["src", "--db", str(database_path), "--log", str(log_path)]
            with (
                patch("sys.argv", arguments),
                patch("builtins.input", side_effect=["3", "4", "5"]),
                patch("builtins.print") as output,
            ):
                runpy.run_module("src", run_name="__main__")
            output.assert_any_call("Имитация отправки: разносторонний")
            self.assertIn("разносторонний", log_path.read_text(encoding="utf-8"))
            with closing(TriangleRepository(database_path)) as database:
                self.assertEqual(database.get(("3", "4", "5")), TriangleResult("разносторонний", ""))
