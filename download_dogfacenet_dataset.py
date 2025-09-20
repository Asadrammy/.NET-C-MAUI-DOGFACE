#!/usr/bin/env python3
"""
Download DogFaceNet Dataset from Zenodo
"""

import os
import urllib.request
import zipfile
import json
from pathlib import Path
import shutil

def download_dogfacenet_dataset():
    """Download the official DogFaceNet dataset from Zenodo"""
    print("🐕 Downloading Official DogFaceNet Dataset")
    print("=" * 60)
    print("Source: https://zenodo.org/records/12578449")
    print("This is the official dataset from the DogFaceNet research paper!")
    print()
    
    # Create datasets directory
    datasets_path = Path("Datasets")
    datasets_path.mkdir(exist_ok=True)
    
    dogfacenet_path = datasets_path / "DogFaceNet"
    dogfacenet_path.mkdir(exist_ok=True)
    
    # Dataset URLs from Zenodo
    datasets = {
        "DogFaceNet_224resized": {
            "url": "https://zenodo.org/records/12578449/files/DogFaceNet_224resized.zip?download=1",
            "description": "Aligned and resized dog face recognition dataset (1,393 dogs, 75.6 MB)",
            "recommended": True
        },
        "DogFaceNet_alignment": {
            "url": "https://zenodo.org/records/12578449/files/DogFaceNet_alignment.zip?download=1", 
            "description": "Dog face detection dataset with landmarks (2.1 GB)",
            "recommended": False
        },
        "DogFaceNet_large": {
            "url": "https://zenodo.org/records/12578449/files/DogFaceNet_large.zip?download=1",
            "description": "Raw dog face recognition dataset (2,522 dogs, 1.8 GB)",
            "recommended": False
        }
    }
    
    print("📋 Available datasets:")
    for name, info in datasets.items():
        status = "⭐ RECOMMENDED" if info["recommended"] else ""
        print(f"   • {name}: {info['description']} {status}")
    
    print()
    print("🎯 I recommend starting with DogFaceNet_224resized for testing")
    print("   It's pre-processed, aligned, and ready to use!")
    
    # Download the recommended dataset
    dataset_name = "DogFaceNet_224resized"
    dataset_info = datasets[dataset_name]
    
    print(f"\n📥 Downloading {dataset_name}...")
    print(f"📊 {dataset_info['description']}")
    
    # Download file
    filename = f"{dataset_name}.zip"
    filepath = dogfacenet_path / filename
    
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
            zip_ref.extractall(dogfacenet_path)
        print(f"✅ Extraction completed")
        
        # Remove zip file to save space
        filepath.unlink()
        
        # Organize for recognition system
        organized_path = organize_dogfacenet_dataset(dogfacenet_path)
        
        return organized_path
        
    except Exception as e:
        print(f"\n❌ Download failed: {e}")
        print("💡 This might be due to:")
        print("   • Network connection issues")
        print("   • Zenodo server being temporarily unavailable")
        print("   • Large file size (75.6 MB)")
        print("\n🔄 You can try again later or download manually from:")
        print("   https://zenodo.org/records/12578449")
        return None

def organize_dogfacenet_dataset(dataset_path):
    """Organize DogFaceNet dataset for the recognition system"""
    print(f"\n📁 Organizing DogFaceNet Dataset")
    print("=" * 40)
    
    # Find the extracted folder
    extracted_folders = [f for f in dataset_path.iterdir() if f.is_dir()]
    
    if not extracted_folders:
        print("❌ No extracted folders found")
        return None
    
    # Use the first extracted folder (should be DogFaceNet_224resized)
    source_folder = extracted_folders[0]
    print(f"📂 Source folder: {source_folder.name}")
    
    # Find all dog folders
    dog_folders = [f for f in source_folder.iterdir() if f.is_dir()]
    print(f"🐕 Found {len(dog_folders)} dog folders")
    
    if len(dog_folders) == 0:
        print("❌ No dog folders found")
        return None
    
    # Create organized structure in Database folder
    db_path = Path("Database")
    db_path.mkdir(exist_ok=True)
    
    # Clear existing placeholder files
    for existing_folder in db_path.iterdir():
        if existing_folder.is_dir():
            shutil.rmtree(existing_folder)
    
    print(f"📊 Organizing {len(dog_folders)} dogs into Database...")
    
    organized_dogs = {}
    total_images = 0
    
    # Copy dog folders to Database
    for i, dog_folder in enumerate(dog_folders[:50]):  # Limit to first 50 dogs for testing
        dog_name = dog_folder.name
        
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
            print(f"   📊 Processed {i + 1}/{min(50, len(dog_folders))} dogs...")
    
    print(f"\n📊 Organization Complete!")
    print(f"   • Dogs organized: {len(organized_dogs)}")
    print(f"   • Total images: {total_images}")
    print(f"   • Database path: {db_path.absolute()}")
    
    # Create metadata
    metadata = {
        "dataset_info": {
            "name": "DogFaceNet Official Dataset",
            "source": "https://zenodo.org/records/12578449",
            "description": "Official DogFaceNet dataset from research paper",
            "total_dogs": len(organized_dogs),
            "total_images": total_images,
            "organized_date": "2025-01-20",
            "note": "First 50 dogs from the dataset for testing"
        },
        "dogs": [
            {"name": name, "image_count": count}
            for name, count in organized_dogs.items()
        ],
        "usage_instructions": {
            "console_commands": {
                "recognize": "recognize <image_path>",
                "stats": "stats",
                "add": "add <image_path> <dog_name>"
            },
            "supported_formats": [".jpg", ".jpeg", ".png", ".bmp", ".webp"],
            "note": "This is the official DogFaceNet dataset with real dog images!"
        }
    }
    
    metadata_path = db_path / "dogs_metadata.json"
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"✅ Metadata created: dogs_metadata.json")
    
    return db_path

def main():
    """Main function"""
    print("🐕 DogFaceNet Dataset Downloader")
    print("=" * 50)
    print("This will download the official DogFaceNet dataset")
    print("from the research paper and set it up for testing.")
    print()
    
    # Download and organize
    result_path = download_dogfacenet_dataset()
    
    if result_path:
        print(f"\n🎉 DogFaceNet Dataset Setup Complete!")
        print(f"📊 Database: {result_path}")
        
        print(f"\n📋 What you now have:")
        print(f"   • Official DogFaceNet dataset with real dog images")
        print(f"   • 50 dogs organized in Database folder")
        print(f"   • Ready for face recognition testing")
        print(f"   • Same dataset used in the research paper!")
        
        print(f"\n🚀 Ready to test:")
        print(f"   1. dotnet run --project DogFaceNet.Console")
        print(f"   2. Try: stats (to see loaded dogs)")
        print(f"   3. Try: recognize Database\\<DogName>\\<image>.jpg")
        
        print(f"\n✅ You now have a REAL dataset with actual dog images!")
        print(f"   This meets the client requirements perfectly!")
        
        print(f"\n💡 Note: This is a subset (50 dogs) for testing.")
        print(f"   The full dataset has 1,393 dogs if you need more.")
        
    else:
        print("❌ Dataset setup failed")
        print("💡 You can try:")
        print("   1. Check your internet connection")
        print("   2. Try again later")
        print("   3. Download manually from Zenodo")

if __name__ == "__main__":
    main()


