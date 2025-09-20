@echo off
echo 🤖 Trinetra 2.0 - Training System Launcher
echo ============================================================
echo 🎯 Choose your training option:
echo ============================================================
echo.
echo 1. 🚀 Start Automated Training (3-hour sessions)
echo 2. 📊 Launch Training Dashboard
echo 3. 📦 Install Dependencies
echo 4. 📖 View Training Documentation
echo 5. ❌ Exit
echo.
echo ============================================================
set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" (
    echo.
    echo 🚀 Starting Automated Training System...
    call start_training.bat
) else if "%choice%"=="2" (
    echo.
    echo 📊 Launching Training Dashboard...
    call start_dashboard.bat
) else if "%choice%"=="3" (
    echo.
    echo 📦 Installing Dependencies...
    call install_dependencies.bat
) else if "%choice%"=="4" (
    echo.
    echo 📖 Opening Training Documentation...
    start README_TRAINING.md
) else if "%choice%"=="5" (
    echo.
    echo 👋 Goodbye!
    exit
) else (
    echo.
    echo ❌ Invalid choice. Please try again.
    pause
    goto :eof
)

pause 