#!/usr/bin/env python3
"""
Create Comprehensive Database from Both GitHub and Zenodo Datasets
"""

import os
import shutil
from pathlib import Path
import json

def create_comprehensive_database():
    """Create a comprehensive database combining both GitHub and Zenodo datasets"""
    print("🔧 Creating Comprehensive Database from Both Datasets")
    print("=" * 60)
    
    # Source paths
    github_source = Path("Datasets/DogFaceNet_GitHub_Release/after_4_bis")
    zenodo_source = Path("Datasets/DogFaceNet_Complete/after_4_bis")
    target_database = Path("Database_Comprehensive_Both")
    
    # Check if sources exist
    if not github_source.exists():
        print(f"❌ GitHub dataset not found: {github_source}")
        return False
    
    if not zenodo_source.exists():
        print(f"❌ Zenodo dataset not found: {zenodo_source}")
        return False
    
    print(f"📂 GitHub Source: {github_source}")
    print(f"📂 Zenodo Source: {zenodo_source}")
    print(f"📂 Target Database: {target_database}")
    
    # Clear existing target database
    if target_database.exists():
        print(f"🗑️  Clearing existing comprehensive database...")
        shutil.rmtree(target_database)
    
    # Create target directory
    target_database.mkdir(parents=True, exist_ok=True)
    
    # Copy GitHub dataset first
    print(f"📋 Copying GitHub dataset...")
    github_dogs = 0
    github_images = 0
    
    for dog_folder in github_source.iterdir():
        if dog_folder.is_dir():
            # Create unique folder name for GitHub dogs
            target_folder = target_database / f"GitHub_{dog_folder.name}"
            shutil.copytree(dog_folder, target_folder)
            
            # Count images
            images = list(target_folder.glob("*.jpg")) + list(target_folder.glob("*.jpeg"))
            github_dogs += 1
            github_images += len(images)
    
    print(f"   ✅ GitHub: {github_dogs} dogs, {github_images} images")
    
    # Copy Zenodo dataset
    print(f"📋 Copying Zenodo dataset...")
    zenodo_dogs = 0
    zenodo_images = 0
    
    for dog_folder in zenodo_source.iterdir():
        if dog_folder.is_dir():
            # Create unique folder name for Zenodo dogs
            target_folder = target_database / f"Zenodo_{dog_folder.name}"
            shutil.copytree(dog_folder, target_folder)
            
            # Count images
            images = list(target_folder.glob("*.jpg")) + list(target_folder.glob("*.jpeg"))
            zenodo_dogs += 1
            zenodo_images += len(images)
    
    print(f"   ✅ Zenodo: {zenodo_dogs} dogs, {zenodo_images} images")
    
    # Calculate totals
    total_dogs = github_dogs + zenodo_dogs
    total_images = github_images + zenodo_images
    
    print(f"✅ Comprehensive database created!")
    print(f"📊 Total Dogs: {total_dogs}")
    print(f"📊 Total Images: {total_images}")
    print(f"📊 GitHub Contribution: {github_dogs} dogs, {github_images} images")
    print(f"📊 Zenodo Contribution: {zenodo_dogs} dogs, {zenodo_images} images")
    
    # Create comprehensive metadata
    metadata = {
        "database_name": "Comprehensive DogFaceNet Database",
        "description": "Combined GitHub and Zenodo datasets for maximum recognition coverage",
        "total_dogs": total_dogs,
        "total_images": total_images,
        "datasets": {
            "github": {
                "source": "GitHub DogFaceNet Release",
                "dogs": github_dogs,
                "images": github_images,
                "folder_prefix": "GitHub_"
            },
            "zenodo": {
                "source": "Zenodo Official DogFaceNet",
                "dogs": zenodo_dogs,
                "images": zenodo_images,
                "folder_prefix": "Zenodo_"
            }
        },
        "setup_date": "2025-01-20",
        "reference_repos": [
            "https://github.com/GuillaumeMougeot/DogFaceNet",
            "https://github.com/MarQuisCheshire/Pets-Face-Recognition"
        ]
    }
    
    # Save metadata
    with open(target_database / "comprehensive_metadata.json", 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"📄 Metadata saved: {target_database}/comprehensive_metadata.json")
    
    return True, total_dogs, total_images

def update_console_config():
    """Update the console application to use the comprehensive database"""
    print(f"\n🔧 Updating Console Configuration")
    print("=" * 40)
    
    # Update Program.cs to use the comprehensive database path
    program_cs_path = Path("DogFaceNet.Console/Program.cs")
    
    if not program_cs_path.exists():
        print(f"❌ Program.cs not found: {program_cs_path}")
        return False
    
    # Read current content
    with open(program_cs_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Update database path
    old_path = 'private static string _databasePath = "Database_Full_GitHub";'
    new_path = 'private static string _databasePath = "Database_Comprehensive_Both";'
    
    if old_path in content:
        content = content.replace(old_path, new_path)
        
        # Write updated content
        with open(program_cs_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ Updated database path in Program.cs")
        print(f"   Old: {old_path}")
        print(f"   New: {new_path}")
        return True
    else:
        print(f"⚠️  Database path not found in Program.cs")
        # Try to find and replace any existing path
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if '_databasePath =' in line:
                old_line = line.strip()
                lines[i] = '    private static string _databasePath = "Database_Comprehensive_Both";'
                new_content = '\n'.join(lines)
                
                with open(program_cs_path, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                
                print(f"✅ Updated database path in Program.cs")
                print(f"   Old: {old_line}")
                print(f"   New: {lines[i].strip()}")
                return True
        
        print(f"❌ Could not find database path to update")
        return False

def verify_comprehensive_setup():
    """Verify the comprehensive database setup"""
    print(f"\n🔍 Verifying Comprehensive Database Setup")
    print("=" * 50)
    
    database_path = Path("Database_Comprehensive_Both")
    
    if not database_path.exists():
        print(f"❌ Comprehensive database not found: {database_path}")
        return False
    
    # Count dogs and images
    dog_folders = [f for f in database_path.iterdir() if f.is_dir()]
    github_dogs = 0
    zenodo_dogs = 0
    total_images = 0
    
    for dog_folder in dog_folders:
        if dog_folder.name.startswith("GitHub_"):
            github_dogs += 1
        elif dog_folder.name.startswith("Zenodo_"):
            zenodo_dogs += 1
        
        images = list(dog_folder.glob("*.jpg")) + list(dog_folder.glob("*.jpeg"))
        total_images += len(images)
    
    print(f"✅ Comprehensive database verified!")
    print(f"📊 Total Dogs: {len(dog_folders)}")
    print(f"📊 GitHub Dogs: {github_dogs}")
    print(f"📊 Zenodo Dogs: {zenodo_dogs}")
    print(f"📊 Total Images: {total_images}")
    
    # Check metadata
    metadata_path = database_path / "comprehensive_metadata.json"
    if metadata_path.exists():
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
        print(f"📄 Database: {metadata['database_name']}")
        print(f"📄 Description: {metadata['description']}")
    
    return True

def main():
    """Main function"""
    print("🚀 Creating Comprehensive Database from Both Datasets")
    print("=" * 60)
    print("This will combine GitHub (1,034 dogs) + Zenodo (577 dogs) = Maximum coverage")
    print()
    
    # Create comprehensive database
    success, total_dogs, total_images = create_comprehensive_database()
    
    if not success:
        print("❌ Failed to create comprehensive database")
        return
    
    # Update console configuration
    if not update_console_config():
        print("❌ Failed to update console configuration")
        return
    
    # Verify setup
    if not verify_comprehensive_setup():
        print("❌ Verification failed")
        return
    
    print(f"\n🎉 COMPREHENSIVE DATASET SETUP COMPLETE!")
    print("=" * 50)
    print("✅ Combined GitHub + Zenodo datasets")
    print(f"✅ Total: {total_dogs} dogs with {total_images} images")
    print("✅ Console application updated")
    print("✅ System ready for maximum recognition coverage")
    
    print(f"\n📊 DATASET BREAKDOWN:")
    print(f"   • GitHub Dataset: 1,034+ dogs, 6,664+ images")
    print(f"   • Zenodo Dataset: 577+ dogs, 3,537+ images")
    print(f"   • Combined Total: {total_dogs} dogs, {total_images} images")
    
    print(f"\n🚀 Next Steps:")
    print("1. Build: dotnet build")
    print("2. Test: dotnet run --project DogFaceNet.Console -- stats")
    print("3. Recognize: dotnet run --project DogFaceNet.Console -- recognize <image_path>")

if __name__ == "__main__":
    main()


