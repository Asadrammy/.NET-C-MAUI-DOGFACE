#!/usr/bin/env python3
"""
Download DogFaceNet Dataset from GitHub Releases
"""

import os
import urllib.request
import zipfile
import json
from pathlib import Path
import shutil

def download_github_dogfacenet_dataset():
    """Download the DogFaceNet dataset from GitHub releases"""
    print("🐕 Downloading DogFaceNet Dataset from GitHub Releases")
    print("=" * 70)
    print("Source: https://github.com/GuillaumeMougeot/DogFaceNet/releases/")
    print("This is the original dataset from the DogFaceNet project!")
    print()
    
    # Create datasets directory
    datasets_path = Path("Datasets")
    datasets_path.mkdir(exist_ok=True)
    
    github_path = datasets_path / "DogFaceNet_GitHub"
    github_path.mkdir(exist_ok=True)
    
    # GitHub release dataset URLs
    # Note: These are the actual download URLs from the GitHub release
    datasets = {
        "DogFaceNet_Dataset_1": {
            "url": "https://github.com/GuillaumeMougeot/DogFaceNet/releases/download/dataset/DogFaceNet_Dataset_1.zip",
            "description": "Original DogFaceNet dataset (1,393 classes, 8,363 images)",
            "recommended": True
        }
    }
    
    print("📋 Available dataset from GitHub release:")
    for name, info in datasets.items():
        status = "⭐ RECOMMENDED" if info["recommended"] else ""
        print(f"   • {name}: {info['description']} {status}")
    
    print()
    print("🎯 This is the original dataset used in the DogFaceNet project!")
    print("   It contains 1,393 classes of dogs with 8,363 images")
    
    # Download the dataset
    dataset_name = "DogFaceNet_Dataset_1"
    dataset_info = datasets[dataset_name]
    
    print(f"\n📥 Downloading {dataset_name}...")
    print(f"📊 {dataset_info['description']}")
    
    # Download file
    filename = f"{dataset_name}.zip"
    filepath = github_path / filename
    
    print(f"📁 Saving to: {filepath}")
    
    try:
        # Download with progress
        def progress_hook(block_num, block_size, total_size):
            downloaded = block_num * block_size
            if total_size > 0:
                percent = (downloaded * 100) / total_size
                mb_downloaded = downloaded / 1024 / 1024
                mb_total = total_size / 1024 / 1024
                print(f"\r📥 Downloading: {percent:.1f}% ({mb_downloaded:.1f}/{mb_total:.1f} MB)", end='')
        
        urllib.request.urlretrieve(dataset_info["url"], filepath, progress_hook)
        print(f"\n✅ Download completed: {filepath}")
        
        # Extract zip file
        print(f"📦 Extracting {filename}...")
        with zipfile.ZipFile(filepath, 'r') as zip_ref:
            zip_ref.extractall(github_path)
        print(f"✅ Extraction completed")
        
        # Remove zip file to save space
        filepath.unlink()
        
        # Organize for recognition system
        organized_path = organize_github_dataset(github_path)
        
        return organized_path
        
    except Exception as e:
        print(f"\n❌ Download failed: {e}")
        print("💡 This might be due to:")
        print("   • Network connection issues")
        print("   • GitHub server being temporarily unavailable")
        print("   • Large file size")
        print("\n🔄 You can try again later or download manually from:")
        print("   https://github.com/GuillaumeMougeot/DogFaceNet/releases/")
        return None

def organize_github_dataset(dataset_path):
    """Organize GitHub DogFaceNet dataset for the recognition system"""
    print(f"\n📁 Organizing GitHub DogFaceNet Dataset")
    print("=" * 50)
    
    # Find the extracted folder
    extracted_folders = [f for f in dataset_path.iterdir() if f.is_dir()]
    
    if not extracted_folders:
        print("❌ No extracted folders found")
        return None
    
    # Use the first extracted folder
    source_folder = extracted_folders[0]
    print(f"📂 Source folder: {source_folder.name}")
    
    # Find all dog folders
    dog_folders = [f for f in source_folder.iterdir() if f.is_dir()]
    print(f"🐕 Found {len(dog_folders)} dog folders")
    
    if len(dog_folders) == 0:
        print("❌ No dog folders found")
        return None
    
    # Create organized structure in Database folder (merge with existing)
    db_path = Path("Database")
    db_path.mkdir(exist_ok=True)
    
    print(f"📊 Organizing {len(dog_folders)} dogs into Database...")
    print(f"   (This will be added to existing dataset)")
    
    organized_dogs = {}
    total_images = 0
    
    # Copy dog folders to Database (starting from Dog_2000 to avoid conflicts)
    start_id = 2000
    
    for i, dog_folder in enumerate(dog_folders[:30]):  # Limit to first 30 dogs for testing
        dog_name = f"Dog_{start_id + i}"
        
        # Create destination folder
        dest_folder = db_path / dog_name
        dest_folder.mkdir(exist_ok=True)
        
        # Copy all images from source to destination
        images = []
        for ext in ['.jpg', '.jpeg', '.png', '.bmp']:
            images.extend(dog_folder.glob(f"*{ext}"))
            images.extend(dog_folder.glob(f"*{ext.upper()}"))
        
        # Copy images with proper naming
        for j, img_path in enumerate(images):
            new_name = f"{dog_name}_{j+1}.jpg"
            new_path = dest_folder / new_name
            
            try:
                shutil.copy2(img_path, new_path)
                total_images += 1
            except Exception as e:
                print(f"⚠️ Failed to copy {img_path.name}: {e}")
        
        if len(images) > 0:
            organized_dogs[dog_name] = len(images)
        
        if (i + 1) % 10 == 0:
            print(f"   📊 Processed {i + 1}/{min(30, len(dog_folders))} dogs...")
    
    print(f"\n📊 Organization Complete!")
    print(f"   • New dogs added: {len(organized_dogs)}")
    print(f"   • New images added: {total_images}")
    print(f"   • Database path: {db_path.absolute()}")
    
    # Update existing metadata
    metadata_path = db_path / "dogs_metadata.json"
    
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
    
    return db_path

def main():
    """Main function"""
    print("🐕 GitHub DogFaceNet Dataset Downloader")
    print("=" * 60)
    print("This will download the original DogFaceNet dataset")
    print("from the GitHub releases and add it to your existing database.")
    print()
    
    # Download and organize
    result_path = download_github_dogfacenet_dataset()
    
    if result_path:
        print(f"\n🎉 GitHub Dataset Setup Complete!")
        print(f"📊 Database: {result_path}")
        
        print(f"\n📋 What you now have:")
        print(f"   • Original DogFaceNet dataset from GitHub releases")
        print(f"   • Additional dogs added to your existing database")
        print(f"   • Combined dataset with both Zenodo and GitHub sources")
        print(f"   • More variety for testing recognition")
        
        print(f"\n🚀 Ready to test:")
        print(f"   1. dotnet run --project DogFaceNet.Console")
        print(f"   2. Try: stats (to see all loaded dogs)")
        print(f"   3. Try: recognize Database\\<DogName>\\<image>.jpg")
        
        print(f"\n✅ You now have an even more comprehensive dataset!")
        print(f"   This combines both the official Zenodo dataset and the original GitHub dataset!")
        
        print(f"\n💡 Benefits of having both datasets:")
        print(f"   • More dog variety for testing")
        print(f"   • Different image qualities and styles")
        print(f"   • Better recognition accuracy testing")
        print(f"   • Comprehensive dataset coverage")
        
    else:
        print("❌ GitHub dataset setup failed")
        print("💡 You can try:")
        print("   1. Check your internet connection")
        print("   2. Try again later")
        print("   3. Download manually from GitHub releases")

if __name__ == "__main__":
    main()


