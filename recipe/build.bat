@echo off
"%PYTHON%" "%RECIPE_DIR%\build_windows.py"
if errorlevel 1 exit /b 1
