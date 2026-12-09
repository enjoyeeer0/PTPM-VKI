@echo off
setlocal
chcp 65001 >nul
set "PYTHONUTF8=1"
pushd "%~dp0" || exit /b 1
set "LAB_PYTHON=.venv\Scripts\python.exe"

if not exist "%LAB_PYTHON%" (
    echo Готовлю Python для ЛР5...
    py -3 -m venv .venv || python -m venv .venv || goto failed
)
"%LAB_PYTHON%" -B -c "import bs4, lxml.etree, requests" >nul 2>&1
if errorlevel 1 (
    echo Устанавливаю библиотеки. Для первого запуска нужен интернет.
    "%LAB_PYTHON%" -m pip --disable-pip-version-check install -r requirements.txt || goto failed
)

if /i "%~1"=="live" goto live
echo.
echo ЛР5. Проверка базы данных и парсера
"%LAB_PYTHON%" -B -m unittest discover -s tests -v 2>&1 || goto failed
echo.
echo ЛР5. Три учебных комментария и повторное сохранение
"%LAB_PYTHON%" -B demo.py --db :memory: --repeat || goto failed
goto finished

:live
echo ЛР5. Загрузка комментариев с Hacker News
"%LAB_PYTHON%" -B demo.py --url "https://news.ycombinator.com/item?id=8863" --db hn.sqlite3 || goto failed

:finished
echo.
echo Готово. Нажми любую клавишу для выхода.
pause >nul
popd
exit /b 0

:failed
echo.
echo Запуск не завершился. Посмотри текст выше и раздел «Если что-то пошло не так» в памятке.
pause >nul
popd
exit /b 1
