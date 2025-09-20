#!/usr/bin/env python3
"""
Setup Full GitHub Dataset as Recognition Database
"""

import os
import shutil
from pathlib import Path
import json

def setup_full_github_database():
    """Setup the full GitHub dataset as the recognition database"""
    print("🔧 Setting up Full GitHub Dataset as Recognition Database")
    print("=" * 60)
    
    # Source and target paths
    github_source = Path("Datasets/DogFaceNet_GitHub_Release/after_4_bis")
    target_database = Path("Database_Full_GitHub")
    
    if not github_source.exists():
        print(f"❌ GitHub dataset not found: {github_source}")
        return False
    
    print(f"📂 Source: {github_source}")
    print(f"📂 Target: {target_database}")
    
    # Clear existing target database
    if target_database.exists():
        print(f"🗑️  Clearing existing database...")
        shutil.rmtree(target_database)
    
    # Copy the entire GitHub dataset
    print(f"📋 Copying full GitHub dataset...")
    shutil.copytree(github_source, target_database)
    
    # Count the results
    dog_folders = [f for f in target_database.iterdir() if f.is_dir()]
    total_images = 0
    
    for dog_folder in dog_folders:
        images = list(dog_folder.glob("*.jpg")) + list(dog_folder.glob("*.jpeg"))
        total_images += len(images)
    
    print(f"✅ Database setup complete!")
    print(f"📊 Dogs: {len(dog_folders)}")
    print(f"📊 Images: {total_images}")
    
    # Create metadata
    metadata = {
        "database_name": "Full GitHub DogFaceNet Dataset",
        "source": "GitHub Release",
        "total_dogs": len(dog_folders),
        "total_images": total_images,
        "setup_date": "2025-01-20",
        "description": "Complete GitHub DogFaceNet dataset with 1,034+ dogs for recognition"
    }
    
    with open(target_database / "database_metadata.json", 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"📄 Metadata saved: {target_database}/database_metadata.json")
    
    return True

def update_console_config():
    """Update the console application to use the full database"""
    print(f"\n🔧 Updating Console Configuration")
    print("=" * 40)
    
    # Update Program.cs to use the new database path
    program_cs_path = Path("DogFaceNet.Console/Program.cs")
    
    if not program_cs_path.exists():
        print(f"❌ Program.cs not found: {program_cs_path}")
        return False
    
    # Read current content
    with open(program_cs_path, 'r') as f:
        content = f.read()
    
    # Update database path
    old_path = 'private static string _databasePath = "Datasets/DogFaceNet_GitHub_Release/after_4_bis";'
    new_path = 'private static string _databasePath = "Database_Full_GitHub";'
    
    if old_path in content:
        content = content.replace(old_path, new_path)
        
        # Write updated content
        with open(program_cs_path, 'w') as f:
            f.write(content)
        
        print(f"✅ Updated database path in Program.cs")
        print(f"   Old: {old_path}")
        print(f"   New: {new_path}")
        return True
    else:
        print(f"⚠️  Database path not found in Program.cs")
        return False

def verify_setup():
    """Verify the full database setup"""
    print(f"\n🔍 Verifying Full Database Setup")
    print("=" * 40)
    
    database_path = Path("Database_Full_GitHub")
    
    if not database_path.exists():
        print(f"❌ Database not found: {database_path}")
        return False
    
    # Count dogs and images
    dog_folders = [f for f in database_path.iterdir() if f.is_dir()]
    total_images = 0
    
    for dog_folder in dog_folders:
        images = list(dog_folder.glob("*.jpg")) + list(dog_folder.glob("*.jpeg"))
        total_images += len(images)
    
    print(f"✅ Database verified!")
    print(f"📊 Dogs: {len(dog_folders)}")
    print(f"📊 Images: {total_images}")
    
    # Check metadata
    metadata_path = database_path / "database_metadata.json"
    if metadata_path.exists():
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
        print(f"📄 Metadata: {metadata['database_name']}")
    
    return True

def main():
    """Main function"""
    print("🚀 Setting up Full GitHub Dataset for Recognition")
    print("=" * 60)
    print("This will configure the system to use all 1,034+ dogs from GitHub dataset")
    print()
    
    # Setup full database
    if not setup_full_github_database():
        print("❌ Failed to setup full database")
        return
    
    # Update console configuration
    if not update_console_config():
        print("❌ Failed to update console configuration")
        return
    
    # Verify setup
    if not verify_setup():
        print("❌ Verification failed")
        return
    
    print(f"\n🎉 FULL DATASET SETUP COMPLETE!")
    print("=" * 40)
    print("✅ Full GitHub dataset (1,034+ dogs, 6,664+ images) is now configured")
    print("✅ Console application updated to use the full database")
    print("✅ System ready for recognition with complete dataset")
    
    print(f"\n🚀 Next Steps:")
    print("1. Build the project: dotnet build")
    print("2. Test recognition: dotnet run --project DogFaceNet.Console -- stats")
    print("3. Recognize images: dotnet run --project DogFaceNet.Console -- recognize <image_path>")

if __name__ == "__main__":
    main()


