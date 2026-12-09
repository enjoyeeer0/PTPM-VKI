from argparse import ArgumentParser
from contextlib import closing
from pathlib import Path

import requests

from src.database import DatabaseRepository
from src.parser import ForumParser


FIXTURE = Path(__file__).parent / "tests" / "fixtures" / "thread.html"


def main() -> None:
    arguments = ArgumentParser(description="Загрузить комментарии Hacker News в SQLite.")
    arguments.add_argument("--url", help="URL обсуждения. По умолчанию берётся учебный HTML-файл.")
    arguments.add_argument("--db", default="comments.sqlite3", help="Путь к файлу базы SQLite.")
    arguments.add_argument("--repeat", action="store_true", help="Повторить сохранение в ту же базу.")
    args = arguments.parse_args()

    parser = ForumParser()
    try:
        if args.url:
            comments = parser.parse_page(args.url)
        else:
            comments = parser.parse_html(FIXTURE.read_bytes())
    except (requests.RequestException, OSError) as error:
        arguments.exit(1, f"Не удалось прочитать страницу: {error}\n")

    with closing(DatabaseRepository(args.db)) as repository:
        added = parser.save_to_db(comments, repository)
        print(f"Найдено: {len(comments)}. Добавлено: {added}. База: {args.db}")
        if comments:
            comment = repository.get_by_id(comments[0]["id"])
            print(f"Первая запись из базы: {comment}")
        if args.repeat:
            added_again = parser.save_to_db(comments, repository)
            print(f"Повторная загрузка тех же комментариев. Добавлено: {added_again}.")


if __name__ == "__main__":
    main()
