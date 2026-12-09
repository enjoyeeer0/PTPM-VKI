@echo off
setlocal
chcp 65001 >nul
set "PYTHONUTF8=1"
pushd "%~dp0" || exit /b 1
set "LAB_PYTHON=.venv\Scripts\python.exe"

if not exist "%LAB_PYTHON%" (
    echo Готовлю локальное окружение Python для ЛР3...
    py -3 -m venv .venv || python -m venv .venv || goto failed
)
if /i "%~1"=="show" goto show
echo ЛР3. Проверяю контроллер, ввод, SQLite и имитацию отправки.
"%LAB_PYTHON%" -B -m unittest discover -s tests -v 2>&1 || goto failed
echo Для демонстрации с ручным вводом запусти Run_Lab_3.cmd show.
goto done

:show
"%LAB_PYTHON%" -B -m src || goto failed

:done
echo Готово. Нажми любую клавишу для выхода.
pause >nul
popd
exit /b 0

:failed
echo Запуск не завершился. Посмотри сообщение выше.
pause >nul
popd
exit /b 1
