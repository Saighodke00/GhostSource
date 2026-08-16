@echo off
:: run_ghidra.bat — Stage 1: Decompile a binary with Ghidra headless (Windows)
:: Usage:   run_ghidra.bat path\to\your_binary.exe
:: Output:  functions_export.json in the current directory
::
:: EDIT THIS PATH to wherever you unzipped the Ghidra release:
set GHIDRA_HOME=D:\Binary-to-Modern-Source\ghidra_12.1.2_PUBLIC_20260605\ghidra_12.1.2_PUBLIC

set BINARY=%~1
if "%BINARY%"=="" (
    echo Usage: run_ghidra.bat path\to\binary
    exit /b 1
)

set PROJECT_DIR=%~dp0ghidra_project
if not exist "%PROJECT_DIR%" mkdir "%PROJECT_DIR%"

echo [Stage 1] Running Ghidra headless analysis on: %BINARY%
echo This takes 1-5 minutes depending on binary size...

"%GHIDRA_HOME%\support\analyzeHeadless.bat" ^
    "%PROJECT_DIR%" BinLiftProject ^
    -import "%BINARY%" ^
    -postScript export_functions.java functions_export.json ^
    -scriptPath "%~dp0scripts" ^
    -deleteProject

echo.
echo Done. Output: functions_export.json
