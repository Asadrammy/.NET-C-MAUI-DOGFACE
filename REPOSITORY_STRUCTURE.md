# DogFaceNet Repository Structure

This document outlines what files should be included in the GitHub repository for the DogFaceNet project.

## Files to Include in Repository

### Core Application Files
- `README.md` - Main project documentation
- `DogFaceNet.sln` - Visual Studio solution file
- `DogFaceNet.Core/` - Core library project
  - All `.cs` files (source code)
  - `DogFaceNet.Core.csproj` - Project file
- `DogFaceNet.Console/` - Console application project
  - All `.cs` files (source code)
  - `DogFaceNet.Console.csproj` - Project file
  - `Program.cs` - Main entry point

### Configuration Files
- `.gitignore` - Git ignore rules
- `REPOSITORY_STRUCTURE.md` - This documentation file

## Files Excluded from Repository

### Build Artifacts
- `bin/` directories - Compiled binaries
- `obj/` directories - Build intermediate files
- `*.dll`, `*.exe`, `*.pdb` - Compiled outputs

### Development and Testing Scripts
- All Python scripts (`*.py`) - Development/testing utilities
- Batch files (`*.bat`) - Local setup scripts
- PowerShell scripts (`*.ps1`) - Local testing scripts

### Large Data Files
- `Database*/` - Dog image databases (too large for GitHub)
- `Models*/` - ONNX model files (should be downloaded separately)
- `Datasets*/` - Training datasets
- `Pets-Face-Recognition/` - External project files

### Documentation and Reports
- All `*_REPORT.md` files - Test and analysis reports
- All `*_GUIDE.md` files - Implementation guides
- All `*_STATUS.md` files - Status reports
- All `*_SOLUTION.md` files - Problem solutions
- All `*.json` report files - Analysis results

### Temporary and Configuration Files
- `*.tmp`, `*.temp` - Temporary files
- `*.log` - Log files
- `*.bak`, `*.backup` - Backup files
- `fine_tuning_config.json` - Training configuration
- `training_requirements.txt` - Python dependencies

## Repository Setup Instructions

1. **Clone the repository**
2. **Download ONNX Models** (required for functionality):
   - Place `face_detection.onnx` in `Models/` directory
   - Place `dogfacenet.onnx` in `Models/` directory
   - See README.md for model sources

3. **Build the application**:
   ```bash
   dotnet build
   ```

4. **Run the application**:
   ```bash
   dotnet run --project DogFaceNet.Console
   ```

## Model Files Location

The ONNX models should be placed in:
```
Models/
├── face_detection.onnx    # Face detection model
└── dogfacenet.onnx       # Feature extraction model
```

These files are excluded from the repository due to their size but are required for the application to function.

## Database Structure

The application will create its own database structure at runtime:
```
Database/
├── dogs_metadata.json    # Created automatically
└── [DogName]/           # Created when adding dogs
    ├── photo1.jpg
    └── photo2.jpg
```

This structure is created automatically and doesn't need to be committed to the repository.

## Development Notes

- The repository contains only the source code and essential configuration files
- Large data files, models, and databases are excluded to keep the repository lightweight
- Users need to download models separately as described in the README
- The application is designed to work with minimal setup requirements
