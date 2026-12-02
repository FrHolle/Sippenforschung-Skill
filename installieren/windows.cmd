@echo off
rem Doppelklick startet die Einrichtung des Skills ahnenforschung (installieren\windows.ps1).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0windows.ps1" %*
echo.
pause
