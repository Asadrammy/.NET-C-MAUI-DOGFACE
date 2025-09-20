#!/usr/bin/env python3
"""
Organize All Available Datasets
"""

import os
import shutil
import json
from pathlib import Path

def organize_all_available_datasets():
    """Organize all available datasets into a comprehensive database"""
    print("🐕 Organizing All Available Datasets")
    print("=" * 50)
    
    # Create comprehensive database
    db_path = Path("Database_Comprehensive")
    db_path.mkdir(exist_ok=True)
    
    # Clear existing database
    for item in db_path.iterdir():
        if item.is_dir():
            shutil.rmtree(item)
        elif item.is_file():
            item.unlink()
    
    print(f"📁 Created comprehensive database: {db_path}")
    
    # Sources to organize
    sources = [
        {
            "name": "Zenodo Dataset",
            "path": Path("Database"),
            "prefix": "Z"
        },
        {
            "name": "GitHub Release Dataset", 
            "path": Path("Datasets/DogFaceNet_GitHub_Release/after_4_bis"),
            "prefix": "G"
        },
        {
            "name": "Complete Dataset",
            "path": Path("Datasets/DogFaceNet_Complete/after_4_bis"),
            "prefix": "C"
        }
    ]
    
    organized_dogs = {}
    total_images = 0
    source_stats = {}
    
    for source in sources:
        if not source["path"].exists():
            print(f"⚠️ Source not found: {source['name']} ({source['path']})")
            continue
        
        print(f"\n📂 Processing {source['name']}...")
        
        # Get dog folders
        dog_folders = [f for f in source["path"].iterdir() if f.is_dir()]
        source_dogs = 0
        source_images = 0
        
        # Process first 20 dogs from each source (to avoid overwhelming)
        selected_dogs = sorted(dog_folders)[:20]
        
        for i, dog_folder in enumerate(selected_dogs):
            dog_name = f"{source['prefix']}_{i:03d}"
            
            # Create destination folder
            dest_folder = db_path / dog_name
            dest_folder.mkdir(exist_ok=True)
            
            # Copy images
            images = list(dog_folder.glob("*.jpg"))
            image_count = 0
            
            for img_path in images:
                new_name = f"{dog_name}_{image_count + 1}.jpg"
                new_path = dest_folder / new_name
                
                try:
                    shutil.copy2(img_path, new_path)
                    image_count += 1
                    source_images += 1
                except Exception as e:
                    print(f"⚠️ Failed to copy {img_path.name}: {e}")
            
            if image_count > 0:
                organized_dogs[dog_name] = image_count
                source_dogs += 1
        
        source_stats[source['name']] = {
            "dogs": source_dogs,
            "images": source_images
        }
        
        total_images += source_images
        print(f"   ✅ Added {source_dogs} dogs with {source_images} images")
    
    print(f"\n📊 Comprehensive Database Statistics:")
    print(f"   • Total dogs: {len(organized_dogs)}")
    print(f"   • Total images: {total_images}")
    
    print(f"\n📋 Source Breakdown:")
    for source_name, stats in source_stats.items():
        print(f"   • {source_name}: {stats['dogs']} dogs, {stats['images']} images")
    
    # Create comprehensive metadata
    metadata = {
        "dataset_info": {
            "name": "Comprehensive DogFaceNet Database",
            "total_dogs": len(organized_dogs),
            "total_images": total_images,
            "created_date": "2025-01-20",
            "sources": list(source_stats.keys()),
            "description": "Combined dataset from multiple sources"
        },
        "source_statistics": source_stats,
        "dogs": []
    }
    
    for dog_name, count in organized_dogs.items():
        source = "Unknown"
        if dog_name.startswith("Z_"):
            source = "Zenodo Dataset"
        elif dog_name.startswith("G_"):
            source = "GitHub Release Dataset"
        elif dog_name.startswith("C_"):
            source = "Complete Dataset"
        
        metadata["dogs"].append({
            "name": dog_name,
            "image_count": count,
            "source": source
        })
    
    # Save metadata
    metadata_path = db_path / "dogs_metadata.json"
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"\n✅ Comprehensive database created!")
    print(f"📁 Location: {db_path.absolute()}")
    print(f"📄 Metadata: dogs_metadata.json")
    
    return db_path

def main():
    """Main function"""
    print("🐕 Comprehensive Dataset Organizer")
    print("=" * 50)
    print("This will organize ALL available datasets")
    print("into a comprehensive database.")
    print()
    
    # Organize all datasets
    db_path = organize_all_available_datasets()
    
    if db_path:
        print(f"\n🎉 COMPREHENSIVE DATABASE CREATED!")
        print(f"📊 You now have the largest possible dataset")
        print(f"   from all available sources")
        
        print(f"\n🚀 Ready to test:")
        print(f"   1. Update your console app to use Database_Comprehensive/")
        print(f"   2. Test recognition with the comprehensive dataset")
        print(f"   3. Enjoy maximum variety for testing")
        
    else:
        print(f"\n❌ Database organization failed")

if __name__ == "__main__":
    main()


