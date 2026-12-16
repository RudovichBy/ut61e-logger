@echo off
chcp 65001 >nul
echo Запуск DEBUG-версии UT61E Logger...
echo Лог сохраняется в debug_log.txt
"%~dp0dist\UT61E_Logger_v3.8.1-alpha.1_DEBUG.exe" > "%~dp0debug_log.txt" 2>&1
echo.
echo Готово. Откройте debug_log.txt и пришлите содержимое.
pause
