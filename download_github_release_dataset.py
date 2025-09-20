#!/usr/bin/env python3
"""
Download DogFaceNet Dataset from GitHub Release
"""

import os
import urllib.request
import zipfile
import json
from pathlib import Path
import shutil
import requests
import re

def get_github_release_assets():
    """Get the actual download URLs from GitHub release API"""
    print("🔍 Getting GitHub release information...")
    
    try:
        # GitHub API endpoint for releases
        api_url = "https://api.github.com/repos/GuillaumeMougeot/DogFaceNet/releases"
        
        response = requests.get(api_url)
        if response.status_code == 200:
            releases = response.json()
            
            if releases:
                latest_release = releases[0]
                print(f"📋 Found release: {latest_release['name']}")
                print(f"📅 Published: {latest_release['published_at']}")
                
                assets = latest_release.get('assets', [])
                print(f"📦 Assets available: {len(assets)}")
                
                for asset in assets:
                    print(f"   • {asset['name']} ({asset['size']:,} bytes)")
                    print(f"     Download URL: {asset['browser_download_url']}")
                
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

def download_github_release_dataset():
    """Download the DogFaceNet dataset from GitHub release"""
    print("🐕 Downloading DogFaceNet Dataset from GitHub Release")
    print("=" * 70)
    print("Source: https://github.com/GuillaumeMougeot/DogFaceNet/releases/")
    print("This is the original dataset from the DogFaceNet project!")
    print()
    
    # Get release assets
    assets = get_github_release_assets()
    
    if not assets:
        print("❌ No assets found in GitHub release")
        return None
    
    # Create datasets directory
    datasets_path = Path("Datasets")
    datasets_path.mkdir(exist_ok=True)
    
    github_path = datasets_path / "DogFaceNet_GitHub_Release"
    github_path.mkdir(exist_ok=True)
    
    # Find the dataset asset (look for zip files)
    dataset_asset = None
    for asset in assets:
        if asset['name'].endswith('.zip') and 'dataset' in asset['name'].lower():
            dataset_asset = asset
            break
    
    if not dataset_asset:
        # If no specific dataset zip, take the first zip file
        for asset in assets:
            if asset['name'].endswith('.zip'):
                dataset_asset = asset
                break
    
    if not dataset_asset:
        print("❌ No dataset zip file found in release assets")
        return None
    
    print(f"📥 Downloading: {dataset_asset['name']}")
    print(f"📊 Size: {dataset_asset['size']:,} bytes ({dataset_asset['size']/1024/1024:.1f} MB)")
    
    # Download file
    filename = dataset_asset['name']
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
        
        urllib.request.urlretrieve(dataset_asset['browser_download_url'], filepath, progress_hook)
        print(f"\n✅ Download completed: {filepath}")
        
        # Extract zip file
        print(f"📦 Extracting {filename}...")
        with zipfile.ZipFile(filepath, 'r') as zip_ref:
            zip_ref.extractall(github_path)
        print(f"✅ Extraction completed")
        
        # Remove zip file to save space
        filepath.unlink()
        
        # Organize for recognition system
        organized_path = organize_github_release_dataset(github_path)
        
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

def organize_github_release_dataset(dataset_path):
    """Organize GitHub release dataset for the recognition system"""
    print(f"\n📁 Organizing GitHub Release Dataset")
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
    
    # Copy dog folders to Database (starting from Dog_3000 to avoid conflicts)
    start_id = 3000
    
    for i, dog_folder in enumerate(dog_folders[:50]):  # Limit to first 50 dogs for testing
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
            print(f"   📊 Processed {i + 1}/{min(50, len(dog_folders))} dogs...")
    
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
    print("🐕 GitHub Release DogFaceNet Dataset Downloader")
    print("=" * 70)
    print("This will download the original DogFaceNet dataset")
    print("from the GitHub releases and add it to your existing database.")
    print()
    
    # Download and organize
    result_path = download_github_release_dataset()
    
    if result_path:
        print(f"\n🎉 GitHub Release Dataset Setup Complete!")
        print(f"📊 Database: {result_path}")
        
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
        
        print(f"\n💡 Benefits of having multiple datasets:")
        print(f"   • More dog variety for testing")
        print(f"   • Different image qualities and styles")
        print(f"   • Better recognition accuracy testing")
        print(f"   • Comprehensive dataset coverage")
        
    else:
        print("❌ GitHub release dataset setup failed")
        print("💡 You can try:")
        print("   1. Check your internet connection")
        print("   2. Try again later")
        print("   3. Download manually from GitHub releases")

if __name__ == "__main__":
    main()


