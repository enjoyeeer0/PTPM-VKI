import unittest

from src.Delivery import calculate_delivery_cost


INVALID = (-1, "0000-00-00")


class DeliveryTests(unittest.TestCase):
    def test_base_price_and_one_day_for_short_distance(self):
        self.assertEqual(calculate_delivery_cost(1, 100, "обычный"), (700, "2026-09-04"))

    def test_minimum_weight_is_accepted(self):
        self.assertEqual(calculate_delivery_cost(0.1, 100, "обычный"), (700, "2026-09-04"))

    def test_weight_below_minimum_is_rejected(self):
        self.assertEqual(calculate_delivery_cost(0.09, 100, "обычный"), INVALID)

    def test_maximum_weight_is_accepted(self):
        self.assertEqual(calculate_delivery_cost(50, 100, "обычный"), (1050, "2026-09-04"))

    def test_weight_above_maximum_is_rejected(self):
        self.assertEqual(calculate_delivery_cost(50.01, 100, "обычный"), INVALID)

    def test_negative_weight_is_rejected(self):
        self.assertEqual(calculate_delivery_cost(-1, 100, "обычный"), INVALID)

    def test_zero_weight_is_rejected(self):
        self.assertEqual(calculate_delivery_cost(0, 100, "обычный"), INVALID)

    def test_infinite_weight_is_rejected(self):
        self.assertEqual(calculate_delivery_cost(float("inf"), 100, "обычный"), INVALID)

    def test_minimum_distance_is_accepted(self):
        self.assertEqual(calculate_delivery_cost(1, 1, "обычный"), (205, "2026-09-04"))

    def test_distance_below_minimum_is_rejected(self):
        self.assertEqual(calculate_delivery_cost(1, 0, "обычный"), INVALID)

    def test_maximum_distance_is_accepted(self):
        self.assertEqual(calculate_delivery_cost(1, 5000, "обычный"), (25200, "2026-09-13"))

    def test_distance_above_maximum_is_rejected(self):
        self.assertEqual(calculate_delivery_cost(1, 5001, "обычный"), INVALID)

    def test_unknown_package_type_is_rejected(self):
        self.assertEqual(calculate_delivery_cost(1, 100, "неизвестный"), INVALID)

    def test_five_kg_use_base_tariff(self):
        self.assertEqual(calculate_delivery_cost(5, 100, "обычный")[0], 700)

    def test_above_five_kg_use_medium_tariff(self):
        self.assertEqual(calculate_delivery_cost(5.01, 100, "обычный")[0], 840)

    def test_just_below_twenty_kg_use_medium_tariff(self):
        self.assertEqual(calculate_delivery_cost(19.99, 100, "обычный")[0], 840)

    def test_twenty_kg_use_heavy_tariff(self):
        self.assertEqual(calculate_delivery_cost(20, 100, "обычный")[0], 1050)

    def test_fragile_package_has_a_surcharge(self):
        self.assertEqual(calculate_delivery_cost(1, 100, "хрупкий")[0], 1000)

    def test_dangerous_package_has_a_surcharge(self):
        self.assertEqual(calculate_delivery_cost(1, 100, "опасный")[0], 1700)

    def test_weight_surcharge_is_applied_before_package_fee(self):
        self.assertEqual(calculate_delivery_cost(20, 100, "хрупкий")[0], 1350)

    def test_five_hundred_km_takes_one_day(self):
        self.assertEqual(calculate_delivery_cost(1, 500, "обычный")[1], "2026-09-04")

    def test_one_thousand_km_takes_two_days(self):
        self.assertEqual(calculate_delivery_cost(1, 1000, "обычный")[1], "2026-09-05")

    def test_express_halves_duration_at_long_distance(self):
        self.assertEqual(calculate_delivery_cost(1, 2000, "обычный", True)[1], "2026-09-05")

    def test_express_costs_more_than_regular_delivery(self):
        standard_cost, _ = calculate_delivery_cost(1, 2000, "обычный")
        express_cost, _ = calculate_delivery_cost(1, 2000, "обычный", True)
        self.assertGreater(express_cost, standard_cost)

    def test_express_does_not_arrive_on_dispatch_date(self):
        self.assertEqual(calculate_delivery_cost(1, 100, "обычный", True)[1], "2026-09-04")

    def test_nan_weight_is_rejected(self):
        self.assertEqual(calculate_delivery_cost(float("nan"), 100, "обычный"), INVALID)
