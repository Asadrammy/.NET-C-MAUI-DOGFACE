#!/usr/bin/env python3
"""
Simple Dataset Downloader for Dog Face Recognition
"""

import os
import urllib.request
import zipfile
import json
from pathlib import Path
import shutil

def download_and_organize_dataset(url, dataset_name="custom_dataset"):
    """Download dataset and organize it for the recognition system"""
    print(f"🐕 Downloading & Organizing Dataset: {dataset_name}")
    print("=" * 60)
    
    # Create datasets directory
    datasets_path = Path("Datasets")
    datasets_path.mkdir(exist_ok=True)
    
    dataset_path = datasets_path / dataset_name
    dataset_path.mkdir(exist_ok=True)
    
    # Download file
    filename = url.split("/")[-1]
    if not filename:
        filename = "dataset.zip"
    
    filepath = dataset_path / filename
    
    print(f"📥 Downloading from: {url}")
    print(f"📁 Saving to: {filepath}")
    
    try:
        # Download with progress
        def progress_hook(block_num, block_size, total_size):
            downloaded = block_num * block_size
            if total_size > 0:
                percent = (downloaded * 100) / total_size
                print(f"\r📥 Downloading: {percent:.1f}% ({downloaded:,}/{total_size:,} bytes)", end='')
        
        urllib.request.urlretrieve(url, filepath, progress_hook)
        print(f"\n✅ Download completed: {filepath}")
        
        # Extract if it's a zip file
        if filename.endswith('.zip'):
            print(f"📦 Extracting {filename}...")
            with zipfile.ZipFile(filepath, 'r') as zip_ref:
                zip_ref.extractall(dataset_path)
            print(f"✅ Extraction completed")
            
            # Remove zip file to save space
            filepath.unlink()
        
        # Organize dataset
        organized_path = organize_for_recognition_system(dataset_path)
        
        return organized_path
        
    except Exception as e:
        print(f"\n❌ Download failed: {e}")
        return None

def organize_for_recognition_system(dataset_path):
    """Organize dataset for the recognition system"""
    print(f"\n📁 Organizing Dataset for Recognition System")
    print("=" * 50)
    
    # Find all images
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.webp']
    all_images = []
    
    for ext in image_extensions:
        all_images.extend(dataset_path.rglob(f"*{ext}"))
        all_images.extend(dataset_path.rglob(f"*{ext.upper()}"))
    
    print(f"📊 Found {len(all_images)} images")
    
    if len(all_images) == 0:
        print("❌ No images found in dataset")
        return None
    
    # Create organized structure in Database folder
    db_path = Path("Database")
    db_path.mkdir(exist_ok=True)
    
    # Organize by trying to detect dog names from folder structure
    dog_folders = {}
    
    for img_path in all_images:
        # Try to determine dog name from folder structure
        relative_path = img_path.relative_to(dataset_path)
        path_parts = relative_path.parts
        
        # Look for meaningful folder names
        dog_name = "Unknown"
        if len(path_parts) > 1:
            # Use parent folder name as dog name
            potential_name = path_parts[-2]
            # Filter out common non-dog folder names
            if potential_name.lower() not in ['images', 'data', 'train', 'test', 'val', 'raw', 'processed']:
                dog_name = potential_name
            elif len(path_parts) > 2:
                # Try grandparent folder
                potential_name = path_parts[-3]
                if potential_name.lower() not in ['images', 'data', 'train', 'test', 'val', 'raw', 'processed']:
                    dog_name = potential_name
        
        # Clean up dog name
        dog_name = dog_name.replace('_', ' ').replace('-', ' ').title()
        dog_name = ''.join(c for c in dog_name if c.isalnum() or c in ' ')
        dog_name = dog_name.strip()
        
        if not dog_name or dog_name == "Unknown":
            dog_name = f"Dog_{len(dog_folders) + 1}"
        
        # Create dog folder in Database
        dog_folder = db_path / dog_name
        dog_folder.mkdir(exist_ok=True)
        
        # Copy image with proper naming
        existing_images = list(dog_folder.glob("*.jpg")) + list(dog_folder.glob("*.jpeg")) + list(dog_folder.glob("*.png"))
        new_name = f"{dog_name}_{len(existing_images) + 1}.jpg"
        new_path = dog_folder / new_name
        
        # Convert to JPEG if needed
        try:
            shutil.copy2(img_path, new_path)
        except:
            # If copy fails, try to convert
            try:
                from PIL import Image
                img = Image.open(img_path)
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                img.save(new_path, 'JPEG')
            except:
                # If all else fails, just copy with original name
                new_path = dog_folder / img_path.name
                shutil.copy2(img_path, new_path)
        
        if dog_name not in dog_folders:
            dog_folders[dog_name] = 0
        dog_folders[dog_name] += 1
    
    print(f"\n📊 Organized Dataset:")
    for dog_name, count in dog_folders.items():
        print(f"   • {dog_name}: {count} images")
    
    # Update metadata
    metadata = {
        "dataset_info": {
            "name": dataset_path.name,
            "total_dogs": len(dog_folders),
            "total_images": len(all_images),
            "organized_date": "2025-01-20",
            "description": f"Dataset organized from {dataset_path.name}"
        },
        "dogs": [
            {"name": name, "image_count": count}
            for name, count in dog_folders.items()
        ],
        "usage_instructions": {
            "console_commands": {
                "recognize": "recognize <image_path>",
                "stats": "stats"
            },
            "supported_formats": [".jpg", ".jpeg", ".png", ".bmp", ".webp"]
        }
    }
    
    metadata_path = db_path / "dogs_metadata.json"
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"✅ Dataset organized in: Database/")
    print(f"✅ Metadata updated: dogs_metadata.json")
    
    return db_path

def main():
    """Main function"""
    print("🐕 Simple Dataset Downloader for Dog Face Recognition")
    print("=" * 70)
    
    print("📋 This tool will:")
    print("   1. Download dataset from URL")
    print("   2. Organize images by dog names")
    print("   3. Set up for recognition system")
    print("   4. Update database metadata")
    print()
    
    # Get dataset URL
    dataset_url = input("Enter dataset URL: ").strip()
    
    if not dataset_url:
        print("❌ No URL provided")
        return
    
    # Download and organize
    result_path = download_and_organize_dataset(dataset_url)
    
    if result_path:
        print(f"\n🎉 Dataset Setup Complete!")
        print(f"📊 Database: {result_path}")
        
        print(f"\n🚀 Ready to test:")
        print(f"   1. dotnet run --project DogFaceNet.Console")
        print(f"   2. Try: stats (to see loaded dogs)")
        print(f"   3. Try: recognize Database\\<DogName>\\<image>.jpg")
        
        print(f"\n✅ Your dataset is ready for dog face recognition!")
    else:
        print("❌ Dataset setup failed")

if __name__ == "__main__":
    main()


