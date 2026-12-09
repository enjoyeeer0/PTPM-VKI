import sys
import unittest


KNOWN_DELIVERY_FAILURES = {
    "test_express_costs_more_than_regular_delivery",
    "test_express_does_not_arrive_on_dispatch_date",
    "test_nan_weight_is_rejected",
}


def main() -> int:
    runner = unittest.TextTestRunner(stream=sys.stdout, verbosity=2)
    loader = unittest.defaultTestLoader

    print("ЛР2. Тесты проекта «Треугольник»", flush=True)
    triangle_result = runner.run(loader.discover("tests", pattern="test_triangle.py"))

    print("\nЛР2. Тесты оригинального модуля доставки", flush=True)
    delivery_result = runner.run(loader.discover("tests", pattern="test_delivery.py"))

    failures = {test.id().rsplit(".", 1)[-1] for test, _ in delivery_result.failures}
    if triangle_result.wasSuccessful() and failures == KNOWN_DELIVERY_FAILURES and not delivery_result.errors:
        print("\nВоспроизведены три дефекта из отчёта. Код Delivery.py сохранён в выданном виде.")
        return 0

    print("\nРезультат отличается от отчёта. Проверь вывод тестов выше.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
