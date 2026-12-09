@echo off
setlocal
chcp 65001 >nul
set "PYTHONUTF8=1"
pushd "%~dp0" || exit /b 1
set "LAB_PYTHON=.venv\Scripts\python.exe"

if not exist "%LAB_PYTHON%" (
    echo Готовлю локальное окружение Python для ЛР2...
    py -3 -m venv .venv || python -m venv .venv || goto failed
)
"%LAB_PYTHON%" -B run_checks.py || goto failed
echo Готово. Открой «Отчет_ЛР2.docx» для объяснения падений.
pause >nul
popd
exit /b 0

:failed
echo Запуск не завершился. Посмотри сообщение выше.
pause >nul
popd
exit /b 1
