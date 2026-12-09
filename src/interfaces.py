from abc import ABC, abstractmethod


class UserInput(ABC):
    @abstractmethod
    def read_sides(self) -> tuple[str, str, str]:
        """Прочитать три введённые стороны."""


class ConsoleInput(UserInput):
    def read_sides(self) -> tuple[str, str, str]:
        side_a = input("Сторона A: ")
        side_b = input("Сторона B: ")
        side_c = input("Сторона C: ")
        return side_a, side_b, side_c


class ResultSender(ABC):
    @abstractmethod
    def send(self, message: str) -> None:
        """Передать строку результата."""


class ConsoleSender(ResultSender):
    def send(self, message: str) -> None:
        print(f"Имитация отправки: {message}")
