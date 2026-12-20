@echo off
chcp 65001 >nul
setlocal
set "EXE="
for /f "delims=" %%F in ('dir /b /o-d "%~dp0dist\*_DEBUG.exe" 2^>nul') do (
    if not defined EXE set "EXE=%~dp0dist\%%F"
)
if not defined EXE (
    echo DEBUG-EXE не найден. Соберите: python build.py --debug --clean
    pause
    exit /b 1
)
echo Запускается: %EXE%
"%EXE%" > "%~dp0debug_log.txt" 2>&1
echo Готово. Откройте debug_log.txt
pause
