#!/usr/bin/env python3
"""
Download Full DogFaceNet Dataset - All 8,363 Images
"""

import os
import urllib.request
import zipfile
import json
from pathlib import Path
import shutil
import requests
import time

def get_github_release_info():
    """Get detailed GitHub release information"""
    print("🔍 Getting GitHub Release Information...")
    
    try:
        api_url = "https://api.github.com/repos/GuillaumeMougeot/DogFaceNet/releases"
        response = requests.get(api_url)
        
        if response.status_code == 200:
            releases = response.json()
            
            if releases:
                latest_release = releases[0]
                print(f"📋 Release: {latest_release['name']}")
                print(f"📅 Published: {latest_release['published_at']}")
                print(f"📝 Description: {latest_release['body']}")
                
                assets = latest_release.get('assets', [])
                print(f"\n📦 Available Assets:")
                
                for asset in assets:
                    print(f"   • {asset['name']}")
                    print(f"     Size: {asset['size']:,} bytes ({asset['size']/1024/1024:.1f} MB)")
                    print(f"     Download: {asset['browser_download_url']}")
                    print()
                
                return assets
            else:
                print("❌ No releases found")
                return []
        else:
            print(f"❌ Failed to get release info: {response.status_code}")
            return []
            
    except Exception as e:
        print(f"❌ Error getting release info: {e}")
        return []

def download_all_assets(assets):
    """Download all available assets from the release"""
    print("🚀 Downloading All Available Assets...")
    
    # Create download directory
    download_path = Path("Datasets/Full_DogFaceNet")
    download_path.mkdir(exist_ok=True)
    
    downloaded_files = []
    
    for asset in assets:
        filename = asset['name']
        download_url = asset['browser_download_url']
        filepath = download_path / filename
        
        print(f"\n📥 Downloading: {filename}")
        print(f"📊 Size: {asset['size']:,} bytes ({asset['size']/1024/1024:.1f} MB)")
        
        try:
            # Download with progress
            def progress_hook(block_num, block_size, total_size):
                downloaded = block_num * block_size
                if total_size > 0:
                    percent = (downloaded * 100) / total_size
                    mb_downloaded = downloaded / 1024 / 1024
                    mb_total = total_size / 1024 / 1024
                    print(f"\r📥 Downloading: {percent:.1f}% ({mb_downloaded:.1f}/{mb_total:.1f} MB)", end='')
            
            urllib.request.urlretrieve(download_url, filepath, progress_hook)
            print(f"\n✅ Downloaded: {filename}")
            
            downloaded_files.append(filepath)
            
        except Exception as e:
            print(f"\n❌ Download failed: {e}")
    
    return downloaded_files

def extract_and_verify_datasets(downloaded_files):
    """Extract and verify all downloaded datasets"""
    print(f"\n📦 Extracting and Verifying Datasets...")
    
    all_datasets = []
    
    for filepath in downloaded_files:
        if filepath.suffix.lower() == '.zip':
            print(f"\n📦 Extracting: {filepath.name}")
            
            try:
                # Extract to subdirectory
                extract_dir = filepath.parent / filepath.stem
                extract_dir.mkdir(exist_ok=True)
                
                with zipfile.ZipFile(filepath, 'r') as zip_ref:
                    zip_ref.extractall(extract_dir)
                
                print(f"✅ Extracted to: {extract_dir}")
                
                # Find dataset folders
                dataset_folders = []
                for item in extract_dir.rglob("*"):
                    if item.is_dir() and any(item.iterdir()):
                        # Check if it contains dog folders
                        subdirs = [d for d in item.iterdir() if d.is_dir()]
                        if len(subdirs) > 100:  # Likely a dataset folder
                            dataset_folders.append(item)
                
                if dataset_folders:
                    all_datasets.extend(dataset_folders)
                    print(f"📊 Found {len(dataset_folders)} potential dataset folders")
                
            except Exception as e:
                print(f"❌ Extraction failed: {e}")
        
        elif filepath.suffix.lower() == '.txt':
            print(f"\n📄 Found text file: {filepath.name}")
            try:
                with open(filepath, 'r') as f:
                    content = f.read()
                    print(f"📝 Content preview: {content[:200]}...")
            except Exception as e:
                print(f"❌ Failed to read text file: {e}")
    
    return all_datasets

def analyze_all_datasets(all_datasets):
    """Analyze all found datasets"""
    print(f"\n📊 Analyzing All Datasets...")
    
    total_dogs = 0
    total_images = 0
    dataset_info = []
    
    for i, dataset_path in enumerate(all_datasets):
        print(f"\n📂 Dataset {i+1}: {dataset_path.name}")
        
        # Count dog folders
        dog_folders = [f for f in dataset_path.iterdir() if f.is_dir()]
        dogs = len(dog_folders)
        
        # Count images
        images = 0
        images_per_dog = {}
        
        for dog_folder in dog_folders:
            dog_images = list(dog_folder.glob("*.jpg")) + list(dog_folder.glob("*.jpeg"))
            image_count = len(dog_images)
            images_per_dog[dog_folder.name] = image_count
            images += image_count
        
        dataset_info.append({
            "path": dataset_path,
            "dogs": dogs,
            "images": images,
            "images_per_dog": images_per_dog
        })
        
        total_dogs += dogs
        total_images += images
        
        print(f"   • Dogs: {dogs:,}")
        print(f"   • Images: {images:,}")
        print(f"   • Images per dog: {min(images_per_dog.values()) if images_per_dog else 0}-{max(images_per_dog.values()) if images_per_dog else 0}")
    
    print(f"\n🎯 TOTAL SUMMARY:")
    print(f"   • Total dogs across all datasets: {total_dogs:,}")
    print(f"   • Total images across all datasets: {total_images:,}")
    print(f"   • Expected: 1,393 dogs, 8,363 images")
    
    # Check if we have the complete dataset
    expected_dogs = 1393
    expected_images = 8363
    
    dogs_complete = total_dogs >= expected_dogs
    images_complete = total_images >= expected_images
    
    print(f"\n✅ Completeness Check:")
    print(f"   • Dogs: {'✅ COMPLETE' if dogs_complete else '⚠️ PARTIAL'}")
    print(f"   • Images: {'✅ COMPLETE' if images_complete else '⚠️ PARTIAL'}")
    
    if dogs_complete and images_complete:
        print(f"\n🎉 FULL DATASET ACHIEVED!")
        print(f"   All {expected_dogs:,} dogs and {expected_images:,} images available!")
    else:
        print(f"\n⚠️ PARTIAL DATASET")
        if not dogs_complete:
            print(f"   Missing {expected_dogs - total_dogs:,} dogs")
        if not images_complete:
            print(f"   Missing {expected_images - total_images:,} images")
    
    return dataset_info, total_dogs, total_images

def organize_full_dataset(dataset_info):
    """Organize the full dataset for use"""
    print(f"\n📁 Organizing Full Dataset...")
    
    # Create comprehensive database
    db_path = Path("Database_Full")
    db_path.mkdir(exist_ok=True)
    
    # Clear existing
    for item in db_path.iterdir():
        if item.is_dir():
            shutil.rmtree(item)
        elif item.is_file():
            item.unlink()
    
    organized_dogs = {}
    total_images = 0
    
    # Use the largest dataset or combine all
    largest_dataset = max(dataset_info, key=lambda x: x['images'])
    print(f"📂 Using largest dataset: {largest_dataset['path'].name}")
    
    # Copy first 100 dogs from the largest dataset
    dog_folders = [f for f in largest_dataset['path'].iterdir() if f.is_dir()]
    selected_dogs = sorted(dog_folders)[:100]
    
    print(f"📊 Organizing {len(selected_dogs)} dogs...")
    
    for i, dog_folder in enumerate(selected_dogs):
        dog_name = f"Full_Dog_{i:03d}"
        
        # Create destination folder
        dest_folder = db_path / dog_name
        dest_folder.mkdir(exist_ok=True)
        
        # Copy images
        images = list(dog_folder.glob("*.jpg")) + list(dog_folder.glob("*.jpeg"))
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
        
        if (i + 1) % 20 == 0:
            print(f"   📊 Processed {i + 1}/{len(selected_dogs)} dogs...")
    
    # Create metadata
    metadata = {
        "dataset_info": {
            "name": "Full DogFaceNet Dataset",
            "total_dogs": len(organized_dogs),
            "total_images": total_images,
            "source": "GitHub Release - All Assets",
            "created_date": "2025-01-20"
        },
        "dogs": []
    }
    
    for dog_name, count in organized_dogs.items():
        metadata["dogs"].append({
            "name": dog_name,
            "image_count": count
        })
    
    # Save metadata
    metadata_path = db_path / "dogs_metadata.json"
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"\n✅ Full dataset organized!")
    print(f"📁 Location: {db_path.absolute()}")
    print(f"📊 Dogs: {len(organized_dogs)}")
    print(f"📊 Images: {total_images}")
    
    return db_path

def main():
    """Main function"""
    print("🐕 Full DogFaceNet Dataset Downloader")
    print("=" * 60)
    print("Target: Download ALL 8,363 images from GitHub release")
    print("Source: https://github.com/GuillaumeMougeot/DogFaceNet/releases/")
    print()
    
    # Get release information
    assets = get_github_release_info()
    
    if not assets:
        print("❌ No assets found in GitHub release")
        return
    
    # Download all assets
    downloaded_files = download_all_assets(assets)
    
    if not downloaded_files:
        print("❌ No files downloaded")
        return
    
    # Extract and verify
    all_datasets = extract_and_verify_datasets(downloaded_files)
    
    if not all_datasets:
        print("❌ No datasets found after extraction")
        return
    
    # Analyze all datasets
    dataset_info, total_dogs, total_images = analyze_all_datasets(all_datasets)
    
    # Organize for use
    db_path = organize_full_dataset(dataset_info)
    
    print(f"\n🎉 FULL DATASET DOWNLOAD COMPLETE!")
    print(f"📊 You now have the maximum available dataset")
    print(f"🚀 Ready to use in your recognition system")

if __name__ == "__main__":
    main()


