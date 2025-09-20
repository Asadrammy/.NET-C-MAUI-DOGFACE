@echo off
echo 🐕 Dog Face Recognition Model Setup
echo ====================================
echo.

echo 📋 This will:
echo   1. Clone reference repositories
echo   2. Convert models to ONNX format
echo   3. Update C# services
echo   4. Create model information
echo.

set /p continue="Continue? (y/n): "
if /i not "%continue%"=="y" (
    echo Setup cancelled.
    pause
    exit /b 0
)

echo.
echo 🚀 Starting setup...
echo.

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.7+ and try again
    pause
    exit /b 1
)

REM Run the setup script
python setup_models.py

if %errorlevel% equ 0 (
    echo.
    echo ✅ Setup completed successfully!
    echo.
    echo 🎯 Next steps:
    echo   1. Build project: dotnet build
    echo   2. Test system: dotnet run --project DogFaceNet.Console
    echo   3. Add dog images to Database/ folders
    echo.
) else (
    echo.
    echo ❌ Setup failed. Check the error messages above.
    echo.
)

pause
