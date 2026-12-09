from argparse import ArgumentParser
from contextlib import closing
import logging
from pathlib import Path
import sys

from .controller import Controller
from .database import TriangleRepository
from .interfaces import ConsoleInput, ConsoleSender
from .triangle import TriangleCalculator


def main() -> None:
    parser = ArgumentParser(description="Вычислить тип треугольника и сохранить его в SQLite.")
    parser.add_argument("--db", type=Path, default=Path("triangles.sqlite3"))
    parser.add_argument("--log", type=Path, default=Path("Logs/triangle.log"))
    args = parser.parse_args()
    args.log.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("src")
    previous_level = logger.level
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    with (
        closing(logging.StreamHandler(sys.stdout)) as console,
        closing(logging.FileHandler(args.log, encoding="utf-8")) as log_file,
        closing(TriangleRepository(args.db)) as repository,
    ):
        logger.setLevel(logging.INFO)
        for handler in (console, log_file):
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        try:
            Controller(ConsoleInput(), TriangleCalculator(), repository, ConsoleSender()).run()
        finally:
            logger.removeHandler(console)
            logger.removeHandler(log_file)
            logger.setLevel(previous_level)


main()
