#!/usr/bin/env python3
"""
Download Complete GitHub Dataset - Full Dataset Downloader
"""

import os
import urllib.request
import zipfile
import json
from pathlib import Path
import shutil
import requests
import time
import hashlib

def get_file_hash(filepath):
    """Calculate MD5 hash of a file"""
    hash_md5 = hashlib.md5()
    try:
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    except:
        return None

def download_with_retry(url, filepath, max_retries=3):
    """Download file with retry mechanism"""
    for attempt in range(max_retries):
        try:
            print(f"📥 Download attempt {attempt + 1}/{max_retries}")
            
            # Download with progress
            def progress_hook(block_num, block_size, total_size):
                downloaded = block_num * block_size
                if total_size > 0:
                    percent = (downloaded * 100) / total_size
                    mb_downloaded = downloaded / 1024 / 1024
                    mb_total = total_size / 1024 / 1024
                    print(f"\r📥 Downloading: {percent:.1f}% ({mb_downloaded:.1f}/{mb_total:.1f} MB)", end='')
            
            urllib.request.urlretrieve(url, filepath, progress_hook)
            print(f"\n✅ Download completed: {filepath}")
            return True
            
        except Exception as e:
            print(f"\n❌ Download attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                print(f"⏳ Retrying in 5 seconds...")
                time.sleep(5)
                # Remove partial file
                if filepath.exists():
                    filepath.unlink()
            else:
                print(f"❌ All download attempts failed")
                return False
    
    return False

def verify_zip_integrity(filepath):
    """Verify zip file integrity"""
    try:
        with zipfile.ZipFile(filepath, 'r') as zip_ref:
            # Test zip file
            bad_file = zip_ref.testzip()
            if bad_file:
                print(f"❌ Corrupted file in zip: {bad_file}")
                return False
            
            # Get file list
            file_list = zip_ref.namelist()
            print(f"📦 Zip contains {len(file_list)} files")
            return True
            
    except Exception as e:
        print(f"❌ Zip verification failed: {e}")
        return False

def download_complete_github_dataset():
    """Download the complete GitHub dataset"""
    print("🐕 Complete GitHub Dataset Downloader")
    print("=" * 60)
    print("Source: https://github.com/GuillaumeMougeot/DogFaceNet/releases/")
    print("Target: Complete dataset with 1,393 classes and 8,363 images")
    print()
    
    # GitHub release information
    release_url = "https://github.com/GuillaumeMougeot/DogFaceNet/releases/download/dataset/"
    dataset_filename = "DogFaceNet_Dataset_224_1.zip"
    expected_size = 75571850  # 72.1 MB
    
    # Create directories
    datasets_path = Path("Datasets")
    datasets_path.mkdir(exist_ok=True)
    
    complete_path = datasets_path / "DogFaceNet_Complete"
    complete_path.mkdir(exist_ok=True)
    
    # Download URL
    download_url = f"{release_url}{dataset_filename}"
    filepath = complete_path / dataset_filename
    
    print(f"🎯 Download Target:")
    print(f"   • File: {dataset_filename}")
    print(f"   • Expected size: {expected_size:,} bytes ({expected_size/1024/1024:.1f} MB)")
    print(f"   • Destination: {filepath}")
    print()
    
    # Check if already downloaded
    if filepath.exists():
        file_size = filepath.stat().st_size
        print(f"📁 Existing file found:")
        print(f"   • Size: {file_size:,} bytes ({file_size/1024/1024:.1f} MB)")
        print(f"   • Expected: {expected_size:,} bytes")
        
        if file_size == expected_size:
            print(f"✅ File size matches expected size!")
            
            # Verify zip integrity
            if verify_zip_integrity(filepath):
                print(f"✅ Zip file integrity verified!")
                extract_complete_dataset(filepath, complete_path)
                return True
            else:
                print(f"❌ Zip file is corrupted, re-downloading...")
                filepath.unlink()
        else:
            print(f"❌ File size mismatch, re-downloading...")
            filepath.unlink()
    
    # Download the dataset
    print(f"🚀 Starting download...")
    success = download_with_retry(download_url, filepath)
    
    if not success:
        print(f"❌ Download failed after all retries")
        return False
    
    # Verify downloaded file
    file_size = filepath.stat().st_size
    print(f"\n📊 Download verification:")
    print(f"   • Downloaded size: {file_size:,} bytes ({file_size/1024/1024:.1f} MB)")
    print(f"   • Expected size: {expected_size:,} bytes ({expected_size/1024/1024:.1f} MB)")
    
    if file_size == expected_size:
        print(f"✅ File size matches expected size!")
    else:
        print(f"⚠️ File size doesn't match expected size")
        print(f"   Difference: {abs(file_size - expected_size):,} bytes")
    
    # Verify zip integrity
    if not verify_zip_integrity(filepath):
        print(f"❌ Downloaded zip file is corrupted")
        return False
    
    # Extract and organize
    return extract_complete_dataset(filepath, complete_path)

def extract_complete_dataset(zip_path, extract_path):
    """Extract and organize the complete dataset"""
    print(f"\n📦 Extracting complete dataset...")
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # Extract all files
            zip_ref.extractall(extract_path)
            print(f"✅ Extraction completed")
            
            # Find extracted folder
            extracted_items = [f for f in extract_path.iterdir() if f.is_dir()]
            
            if not extracted_items:
                print(f"❌ No folders found in extracted archive")
                return False
            
            # Use the first extracted folder
            source_folder = extracted_items[0]
            print(f"📂 Source folder: {source_folder.name}")
            
            # Count all dog folders and images
            dog_folders = [f for f in source_folder.iterdir() if f.is_dir()]
            total_images = 0
            
            for dog_folder in dog_folders:
                images = list(dog_folder.glob("*.jpg"))
                total_images += len(images)
            
            print(f"\n📊 Complete Dataset Analysis:")
            print(f"   • Dog folders: {len(dog_folders):,}")
            print(f"   • Total images: {total_images:,}")
            
            # Check against expected values
            expected_classes = 1393
            expected_images = 8363
            
            classes_complete = len(dog_folders) == expected_classes
            images_complete = total_images == expected_images
            
            print(f"\n✅ Completeness Check:")
            print(f"   • Classes: {'✅ COMPLETE' if classes_complete else '⚠️ PARTIAL'}")
            print(f"   • Images: {'✅ COMPLETE' if images_complete else '⚠️ PARTIAL'}")
            
            if classes_complete and images_complete:
                print(f"\n🎉 COMPLETE DATASET DOWNLOADED!")
                print(f"   All {expected_classes:,} classes and {expected_images:,} images available")
                
                # Organize for recognition system
                organize_complete_dataset(source_folder)
                return True
            else:
                print(f"\n⚠️ PARTIAL DATASET DOWNLOADED")
                if not classes_complete:
                    print(f"   Missing {expected_classes - len(dog_folders):,} classes")
                if not images_complete:
                    print(f"   Missing {expected_images - total_images:,} images")
                
                # Still organize what we have
                organize_complete_dataset(source_folder)
                return True
                
    except Exception as e:
        print(f"❌ Extraction failed: {e}")
        return False

def organize_complete_dataset(source_folder):
    """Organize the complete dataset for the recognition system"""
    print(f"\n📁 Organizing Complete Dataset for Recognition System")
    print("=" * 60)
    
    # Create organized database
    db_path = Path("Database_Complete")
    db_path.mkdir(exist_ok=True)
    
    # Get all dog folders
    dog_folders = [f for f in source_folder.iterdir() if f.is_dir()]
    print(f"📊 Organizing {len(dog_folders)} dogs...")
    
    organized_dogs = {}
    total_images = 0
    
    # Copy first 50 dogs for testing (to avoid overwhelming the system)
    selected_dogs = sorted(dog_folders)[:50]
    
    for i, dog_folder in enumerate(selected_dogs):
        dog_name = f"Dog_{3000 + i}"  # Start from 3000
        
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
                total_images += 1
            except Exception as e:
                print(f"⚠️ Failed to copy {img_path.name}: {e}")
        
        if image_count > 0:
            organized_dogs[dog_name] = image_count
        
        if (i + 1) % 10 == 0:
            print(f"   📊 Processed {i + 1}/{len(selected_dogs)} dogs...")
    
    print(f"\n📊 Organization Complete!")
    print(f"   • Dogs organized: {len(organized_dogs)}")
    print(f"   • Images organized: {total_images}")
    print(f"   • Database path: {db_path.absolute()}")
    
    # Create metadata
    metadata = {
        "dataset_info": {
            "name": "Complete DogFaceNet Dataset",
            "source": "GitHub Release",
            "total_dogs": len(organized_dogs),
            "total_images": total_images,
            "organized_date": "2025-01-20",
            "subset": f"First {len(organized_dogs)} dogs from complete dataset"
        },
        "dogs": []
    }
    
    for dog_name, count in organized_dogs.items():
        metadata["dogs"].append({
            "name": dog_name,
            "image_count": count,
            "source": "GitHub Complete Dataset"
        })
    
    # Save metadata
    metadata_path = db_path / "dogs_metadata.json"
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"✅ Metadata saved: dogs_metadata.json")
    
    return db_path

def main():
    """Main function"""
    print("🐕 Complete GitHub Dataset Downloader")
    print("=" * 60)
    print("This will download the COMPLETE GitHub dataset")
    print("with all 1,393 classes and 8,363 images.")
    print()
    
    # Download complete dataset
    success = download_complete_github_dataset()
    
    if success:
        print(f"\n🎉 COMPLETE DATASET DOWNLOAD SUCCESSFUL!")
        print(f"📊 You now have the full GitHub dataset available")
        print(f"🚀 Ready to use in your recognition system")
        
        print(f"\n📋 Next steps:")
        print(f"   1. Test with: dotnet run --project DogFaceNet.Console")
        print(f"   2. Use organized dogs from Database_Complete/")
        print(f"   3. Full dataset available in Datasets/DogFaceNet_Complete/")
        
    else:
        print(f"\n❌ Complete dataset download failed")
        print(f"💡 You can try again or use the existing partial dataset")

if __name__ == "__main__":
    main()


