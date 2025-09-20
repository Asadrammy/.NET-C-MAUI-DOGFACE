#!/usr/bin/env python3
"""
Organize GitHub Release Dataset for Recognition System
"""

import os
import shutil
import json
from pathlib import Path

def organize_github_dataset():
    """Organize the GitHub release dataset and add to existing database"""
    print("🐕 Organizing GitHub Release Dataset")
    print("=" * 50)
    
    # Source and destination paths
    source_path = Path("Datasets/DogFaceNet_GitHub_Release/after_4_bis")
    dest_path = Path("Database")
    
    if not source_path.exists():
        print(f"❌ Source dataset not found: {source_path}")
        return False
    
    # Get all dog folders
    dog_folders = [f for f in source_path.iterdir() if f.is_dir()]
    print(f"📊 Found {len(dog_folders)} dog folders in GitHub dataset")
    
    # Select a subset for testing (first 30 dogs to add to existing 20)
    selected_dogs = sorted(dog_folders)[:30]
    print(f"🎯 Adding {len(selected_dogs)} dogs to existing database")
    
    organized_dogs = {}
    total_images = 0
    
    print(f"\n📁 Adding dogs to Database folder...")
    
    for i, dog_folder in enumerate(selected_dogs):
        dog_name = f"Dog_{2000 + i}"  # Start from 2000 to avoid conflicts
        
        # Create destination folder
        dest_folder = dest_path / dog_name
        dest_folder.mkdir(exist_ok=True)
        
        # Copy images
        images = list(dog_folder.glob("*.jpg"))
        image_count = 0
        
        for img_path in images:
            # Copy with proper naming
            new_name = f"{dog_name}_{image_count + 1}.jpg"
            new_path = dest_folder / new_name
            
            try:
                shutil.copy2(img_path, new_path)
                image_count += 1
                total_images += 1
            except Exception as e:
                print(f"⚠️ Failed to copy {img_path.name}: {e}")
        
        if image_count > 0:
            organized_dogs[dog_name] = image_count
            print(f"   ✅ {dog_name}: {image_count} images")
        
        if (i + 1) % 10 == 0:
            print(f"   📊 Processed {i + 1}/{len(selected_dogs)} dogs...")
    
    print(f"\n📊 Organization Complete!")
    print(f"   • New dogs added: {len(organized_dogs)}")
    print(f"   • New images added: {total_images}")
    print(f"   • Database path: {dest_path.absolute()}")
    
    # Update existing metadata
    metadata_path = dest_path / "dogs_metadata.json"
    
    # Load existing metadata
    existing_metadata = {}
    if metadata_path.exists():
        try:
            with open(metadata_path, 'r') as f:
                existing_metadata = json.load(f)
        except:
            existing_metadata = {}
    
    # Update metadata with new dogs
    if "dogs" not in existing_metadata:
        existing_metadata["dogs"] = []
    
    # Add new dogs to existing list
    for dog_name, count in organized_dogs.items():
        existing_metadata["dogs"].append({
            "name": dog_name,
            "image_count": count,
            "source": "GitHub Release",
            "source_id": dog_name.split("_")[1]
        })
    
    # Update dataset info
    if "dataset_info" not in existing_metadata:
        existing_metadata["dataset_info"] = {}
    
    existing_metadata["dataset_info"]["total_dogs"] = len(existing_metadata["dogs"])
    existing_metadata["dataset_info"]["total_images"] = sum(dog["image_count"] for dog in existing_metadata["dogs"])
    existing_metadata["dataset_info"]["updated_date"] = "2025-01-20"
    existing_metadata["dataset_info"]["sources"] = ["Zenodo Official Dataset", "GitHub Release Dataset"]
    
    # Save updated metadata
    with open(metadata_path, 'w') as f:
        json.dump(existing_metadata, f, indent=2)
    
    print(f"✅ Metadata updated: dogs_metadata.json")
    
    return True

def main():
    """Main function"""
    print("🐕 GitHub Dataset Organizer")
    print("=" * 40)
    print("This will add the GitHub release dataset")
    print("to your existing database.")
    print()
    
    # Organize dataset
    success = organize_github_dataset()
    
    if success:
        print(f"\n🎉 GitHub Dataset Organization Complete!")
        
        print(f"\n📋 What you now have:")
        print(f"   • Original DogFaceNet dataset from GitHub releases")
        print(f"   • Additional dogs added to your existing database")
        print(f"   • Combined dataset with multiple sources")
        print(f"   • More variety for testing recognition")
        
        print(f"\n🚀 Ready to test:")
        print(f"   1. dotnet run --project DogFaceNet.Console")
        print(f"   2. Try: stats (to see all loaded dogs)")
        print(f"   3. Try: recognize Database\\<DogName>\\<image>.jpg")
        
        print(f"\n✅ You now have an even more comprehensive dataset!")
        print(f"   This combines both the Zenodo dataset and the original GitHub dataset!")
        
    else:
        print("❌ GitHub dataset organization failed")

if __name__ == "__main__":
    main()


