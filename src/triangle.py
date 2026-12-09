import logging
import math


logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())


class TriangleCalculator:
    def calculate(self, side_a: str, side_b: str, side_c: str) -> tuple[str, list[tuple[int, int]]]:
        raw_sides = (side_a, side_b, side_c)
        try:
            short, middle, base = sorted(map(float, raw_sides))
        except (ValueError, TypeError):
            logger.warning("Стороны %r: все три значения должны быть числами.", raw_sides)
            return "", [(-2, -2)] * 3

        if not all(map(math.isfinite, (short, middle, base))) or short <= 0 or short <= base - middle:
            logger.warning("Стороны %r: из этих длин нельзя построить треугольник.", raw_sides)
            return "не треугольник", [(-1, -1)] * 3

        if short == base:
            triangle_type = "равносторонний"
        elif short == middle or middle == base:
            triangle_type = "равнобедренный"
        else:
            triangle_type = "разносторонний"

        # Делаем основание единичным, чтобы координаты не зависели от масштаба сторон.
        ratio_short = short / base
        ratio_middle = middle / base
        x = (1 + ratio_short**2 - ratio_middle**2) / 2
        height = math.sqrt(max(0.0, ratio_short**2 - x**2))
        # Даже очень плоский треугольник должен оставаться различимым на сетке.
        pixel_height = max(1, round(height * 99))
        vertices = [(0, 99), (99, 99), (round(x * 99), 99 - pixel_height)]
        logger.info("Стороны %r: %s, вершины %s.", raw_sides, triangle_type, vertices)
        return triangle_type, vertices
