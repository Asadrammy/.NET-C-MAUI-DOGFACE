@echo off
echo Pushing DogFaceNet to GitHub...

echo.
echo Step 1: Initializing Git repository (if not already done)
git init

echo.
echo Step 2: Adding all files (respecting .gitignore)
git add .

echo.
echo Step 3: Committing changes
git commit -m "Initial commit: DogFaceNet Dog Face Recognition System

- Complete C# .NET 10 implementation
- MAUI-compatible architecture
- ONNX Runtime integration
- Console application interface
- Core recognition engine
- Clean repository structure (excluding large files)"

echo.
echo Step 4: Setting remote origin
git remote add origin https://github.com/Asadrammy/DogFaceNet.git

echo.
echo Step 5: Pushing to GitHub
git branch -M main
git push -u origin main

echo.
echo Repository successfully pushed to GitHub!
echo You can view it at: https://github.com/Asadrammy/DogFaceNet

echo.
echo Note: Users will need to download ONNX models separately
echo See README.md for model download instructions

pause
