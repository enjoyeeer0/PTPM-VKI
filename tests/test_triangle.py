import unittest

from src.triangle import TriangleCalculator


class TriangleTests(unittest.TestCase):
    def setUp(self):
        self.calculate = TriangleCalculator().calculate

    def test_equal_sides_are_equilateral(self):
        self.assertEqual(self.calculate("5", "5", "5")[0], "равносторонний")

    def test_equal_shorter_sides_are_isosceles(self):
        self.assertEqual(self.calculate("4", "4", "5")[0], "равнобедренный")

    def test_equal_longer_sides_are_isosceles(self):
        self.assertEqual(self.calculate("3", "5", "5")[0], "равнобедренный")

    def test_three_different_sides_are_scalene(self):
        self.assertEqual(self.calculate("3", "4", "5")[0], "разносторонний")

    def test_decimal_sides_are_parsed(self):
        self.assertEqual(self.calculate("1.5", "1.5", "2.0")[0], "равнобедренный")

    def test_surrounding_whitespace_is_accepted(self):
        self.assertEqual(self.calculate(" 3 ", "\t4", "5\n")[0], "разносторонний")

    def test_scientific_notation_is_accepted(self):
        self.assertEqual(self.calculate("3e-2", "4e-2", "5e-2")[0], "разносторонний")

    def test_changing_the_order_of_sides_keeps_the_result(self):
        self.assertEqual(self.calculate("5", "3", "4"), self.calculate("3", "4", "5"))

    def test_right_triangle_has_the_expected_coordinates(self):
        self.assertEqual(self.calculate("3", "4", "5")[1], [(0, 99), (99, 99), (36, 51)])

    def test_coordinates_are_three_integer_pairs(self):
        _, points = self.calculate("2", "2", "3")
        self.assertEqual(len(points), 3)
        for x, y in points:
            self.assertIsInstance(x, int)
            self.assertIsInstance(y, int)

    def test_scaled_vertices_stay_inside_the_field(self):
        _, points = self.calculate("1234", "1234", "1400")
        for vertex in points:
            self.assertTrue(all(0 <= coordinate < 100 for coordinate in vertex))

    def test_thin_valid_triangle_has_a_vertex_above_its_base(self):
        triangle_type, points = self.calculate("1", "1", "1.999999")
        self.assertEqual(triangle_type, "равнобедренный")
        self.assertLess(points[2][1], points[0][1])

    def test_zero_side_returns_numeric_error(self):
        self.assertEqual(self.calculate("0", "4", "5"), ("не треугольник", [(-1, -1)] * 3))

    def test_negative_side_returns_numeric_error(self):
        self.assertEqual(self.calculate("3", "-4", "5"), ("не треугольник", [(-1, -1)] * 3))

    def test_degenerate_triangle_returns_numeric_error(self):
        self.assertEqual(self.calculate("1", "2", "3"), ("не треугольник", [(-1, -1)] * 3))

    def test_side_longer_than_other_two_returns_numeric_error(self):
        self.assertEqual(self.calculate("1", "2", "5"), ("не треугольник", [(-1, -1)] * 3))

    def test_text_instead_of_side_returns_parse_error(self):
        self.assertEqual(self.calculate("три", "4", "5"), ("", [(-2, -2)] * 3))

    def test_empty_string_returns_parse_error(self):
        self.assertEqual(self.calculate("3", "", "5"), ("", [(-2, -2)] * 3))

    def test_decimal_comma_returns_parse_error(self):
        self.assertEqual(self.calculate("1,5", "1.5", "2"), ("", [(-2, -2)] * 3))

    def test_nan_returns_numeric_error(self):
        self.assertEqual(self.calculate("nan", "4", "5"), ("не треугольник", [(-1, -1)] * 3))

    def test_infinity_returns_numeric_error(self):
        self.assertEqual(self.calculate("3", "4", "inf"), ("не треугольник", [(-1, -1)] * 3))

    def test_large_sides_can_be_scaled(self):
        self.assertEqual(self.calculate("3e200", "4e200", "5e200")[1], [(0, 99), (99, 99), (36, 51)])

    def test_small_sides_can_be_scaled(self):
        self.assertEqual(self.calculate("3e-200", "4e-200", "5e-200")[1], [(0, 99), (99, 99), (36, 51)])
