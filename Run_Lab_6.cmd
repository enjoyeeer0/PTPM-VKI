@echo off
setlocal
chcp 65001 >nul
set "PYTHONUTF8=1"
pushd "%~dp0" || exit /b 1
set "LAB_PYTHON=.venv\Scripts\python.exe"

if not exist "%LAB_PYTHON%" (
    echo Готовлю Python для ЛР6...
    py -3 -m venv .venv || python -m venv .venv || goto failed
)
"%LAB_PYTHON%" -B -c "import selenium" >nul 2>&1
if errorlevel 1 (
    echo Устанавливаю Selenium. Для первого запуска нужен интернет.
    "%LAB_PYTHON%" -m pip --disable-pip-version-check install -r requirements.txt || goto failed
)
if not defined CHROMEDRIVER if exist "chromedriver.exe" set "CHROMEDRIVER=%CD%\chromedriver.exe"
if defined CHROMEDRIVER goto run_tests
if not exist "..\ChromeDriver_158_win64.zip" goto run_tests
rem Используем драйвер из комплекта только для Chrome сборки 158.0.8127.
powershell -NoProfile -Command "$paths = @($env:ProgramFiles, ${env:ProgramFiles(x86)}, $env:LOCALAPPDATA) | Where-Object { $_ } | ForEach-Object { Join-Path $_ 'Google\Chrome\Application\chrome.exe' }; $chrome = $paths | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1; if (-not $chrome -or (Get-Item -LiteralPath $chrome).VersionInfo.ProductVersion -notlike '158.0.8127.*') { exit 1 }; if (-not (Test-Path -LiteralPath '.venv\chromedriver-win64\chromedriver.exe')) { Expand-Archive -LiteralPath '..\ChromeDriver_158_win64.zip' -DestinationPath '.venv' -ErrorAction Stop }; exit 0"
if not errorlevel 1 set "CHROMEDRIVER=%CD%\.venv\chromedriver-win64\chromedriver.exe"

:run_tests
if /i "%~1"=="show" goto show
echo.
echo ЛР6. Запускаю девять проверок Search Filter. Обычно это занимает около минуты.
"%LAB_PYTHON%" -B -m unittest discover -s tests -v 2>&1 || goto failed
goto finished

:show
set "SHOW_BROWSER=1"
"%LAB_PYTHON%" -B -m unittest discover -s tests -v -k test_applies_account_and_payee_filters_together 2>&1 || goto failed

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
