import logging

from .database import TriangleRepository, TriangleResult
from .interfaces import ResultSender, UserInput
from .triangle import TriangleCalculator


logger = logging.getLogger(__name__)

ERROR_MESSAGES = {
    "": "Все три стороны должны быть числами.",
    "не треугольник": "Из этих длин нельзя построить треугольник.",
}


class Controller:
    def __init__(
        self,
        user_input: UserInput,
        calculator: TriangleCalculator,
        repository: TriangleRepository,
        sender: ResultSender,
    ):
        self.user_input = user_input
        self.calculator = calculator
        self.repository = repository
        self.sender = sender

    def run(self) -> TriangleResult:
        sides = self.user_input.read_sides()
        result = self.repository.get(sides)
        if result is None:
            triangle_type, _ = self.calculator.calculate(*sides)
            result = TriangleResult(triangle_type, ERROR_MESSAGES.get(triangle_type, ""))
            self.repository.add(sides, result)
            logger.info("Новый результат сохранён в базе.")
        else:
            logger.info("Результат взят из базы.")

        self.sender.send(result.error_message or result.triangle_type)
        return result
