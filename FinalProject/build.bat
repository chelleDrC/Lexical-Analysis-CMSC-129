@echo off
REM Builds the executable dist\IOLStudio.exe using PyInstaller.
REM Requires: pip install pyinstaller

pyinstaller --onefile --windowed --name IOLStudio main_window.py
if errorlevel 1 exit /b 1

echo Built dist\IOLStudio.exe
