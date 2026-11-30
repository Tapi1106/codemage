@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Install-CodeMage.ps1"
if errorlevel 1 echo Instalace se nedokoncila. Podrobnosti jsou vyse.
pause
