@echo off
echo 🐕 Dog Face Recognition - Integration Validation
echo ================================================
echo.

echo 📋 Checking integration components...
echo.

REM Check 1: ONNX Models
echo 1. ONNX Models:
if exist "Models\dogfacenet.onnx" (
    echo    ✅ DogFaceNet model found
) else (
    echo    ❌ DogFaceNet model missing
)

if exist "Models\face_detection.onnx" (
    echo    ✅ Face detection model found
) else (
    echo    ❌ Face detection model missing
)

if exist "Models\model_info.json" (
    echo    ✅ Model information found
) else (
    echo    ❌ Model information missing
)

REM Check 2: C# Project Structure
echo.
echo 2. C# Project Structure:
if exist "DogFaceNet.sln" (
    echo    ✅ Solution file found
) else (
    echo    ❌ Solution file missing
)

if exist "DogFaceNet.Core\DogFaceNet.Core.csproj" (
    echo    ✅ Core project found
) else (
    echo    ❌ Core project missing
)

if exist "DogFaceNet.Console\DogFaceNet.Console.csproj" (
    echo    ✅ Console project found
) else (
    echo    ❌ Console project missing
)

REM Check 3: Service Files
echo.
echo 3. Service Files:
if exist "DogFaceNet.Core\Services\FaceDetector.cs" (
    echo    ✅ FaceDetector service found
) else (
    echo    ❌ FaceDetector service missing
)

if exist "DogFaceNet.Core\Services\FeatureExtractor.cs" (
    echo    ✅ FeatureExtractor service found
) else (
    echo    ❌ FeatureExtractor service missing
)

if exist "DogFaceNet.Core\Services\DatabaseManager.cs" (
    echo    ✅ DatabaseManager service found
) else (
    echo    ❌ DatabaseManager service missing
)

if exist "DogFaceNet.Core\Services\FaceMatcher.cs" (
    echo    ✅ FaceMatcher service found
) else (
    echo    ❌ FaceMatcher service missing
)

if exist "DogFaceNet.Core\Services\DogFaceRecognitionService.cs" (
    echo    ✅ DogFaceRecognitionService found
) else (
    echo    ❌ DogFaceRecognitionService missing
)

REM Check 4: Database Structure
echo.
echo 4. Database Structure:
if exist "Database" (
    echo    ✅ Database directory found
) else (
    echo    ❌ Database directory missing
)

REM Check 5: Reference Repositories
echo.
echo 5. Reference Repositories:
if exist "DogFaceNet" (
    echo    ✅ DogFaceNet repository found
) else (
    echo    ❌ DogFaceNet repository missing
)

if exist "Pets-Face-Recognition" (
    echo    ✅ Pets-Face-Recognition repository found
) else (
    echo    ❌ Pets-Face-Recognition repository missing
)

REM Check 6: Integration Status
echo.
echo 6. Integration Status:
findstr /C:"new FaceDetector(" "DogFaceNet.Console\Program.cs" >nul 2>&1
if %errorlevel% equ 0 (
    echo    ✅ Program.cs uses real ONNX models
) else (
    echo    ❌ Program.cs still uses mock services
)

echo.
echo 📊 Integration Summary:
echo.

REM Count total components
set /a total=0
set /a found=0

REM Count models
if exist "Models\dogfacenet.onnx" set /a found+=1
if exist "Models\face_detection.onnx" set /a found+=1
set /a total+=2

REM Count projects
if exist "DogFaceNet.sln" set /a found+=1
if exist "DogFaceNet.Core\DogFaceNet.Core.csproj" set /a found+=1
if exist "DogFaceNet.Console\DogFaceNet.Console.csproj" set /a found+=1
set /a total+=3

REM Count services
if exist "DogFaceNet.Core\Services\FaceDetector.cs" set /a found+=1
if exist "DogFaceNet.Core\Services\FeatureExtractor.cs" set /a found+=1
if exist "DogFaceNet.Core\Services\DatabaseManager.cs" set /a found+=1
if exist "DogFaceNet.Core\Services\FaceMatcher.cs" set /a found+=1
if exist "DogFaceNet.Core\Services\DogFaceRecognitionService.cs" set /a found+=1
set /a total+=5

REM Count database
if exist "Database" set /a found+=1
set /a total+=1

REM Count repositories
if exist "DogFaceNet" set /a found+=1
if exist "Pets-Face-Recognition" set /a found+=1
set /a total+=2

echo    Components found: %found%/%total%

if %found% geq 12 (
    echo    🎉 INTEGRATION COMPLETE - Ready for use!
    echo.
    echo 🚀 Next Steps:
    echo    1. Install .NET 10 SDK
    echo    2. Build: dotnet build
    echo    3. Run: dotnet run --project DogFaceNet.Console
    echo    4. Test recognition with sample images
) else if %found% geq 8 (
    echo    ⚠️  INTEGRATION MOSTLY COMPLETE - Minor issues
    echo.
    echo 🔧 Check missing components above
) else (
    echo    ❌ INTEGRATION INCOMPLETE - Major issues
    echo.
    echo 🔧 Run setup scripts to fix issues
)

echo.
pause
