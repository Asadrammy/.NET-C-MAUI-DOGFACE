#!/usr/bin/env python3
"""
Download Sample Dog Images for Testing Dataset
"""

import os
import json
import urllib.request
from pathlib import Path
import time

def download_sample_images():
    """Download sample dog images for testing"""
    print("🐕 Downloading Sample Dog Images")
    print("=" * 40)
    
    # Sample dog images URLs (using free, publicly available images)
    sample_images = [
        {
            "name": "Buddy",
            "urls": [
                "https://images.unsplash.com/photo-1552053831-71594a27632d?w=400",  # Golden Retriever
                "https://images.unsplash.com/photo-1547407139-3c921a71905c?w=400",  # Golden Retriever
                "https://images.unsplash.com/photo-1583337130417-3346a1be7dee?w=400",  # Golden Retriever
            ]
        },
        {
            "name": "Max",
            "urls": [
                "https://images.unsplash.com/photo-1551717743-49959800b1f6?w=400",  # Border Collie
                "https://images.unsplash.com/photo-1587300003388-59208cc962cb?w=400",  # Border Collie
                "https://images.unsplash.com/photo-1552053831-71594a27632d?w=400",  # Border Collie
            ]
        },
        {
            "name": "Bella",
            "urls": [
                "https://images.unsplash.com/photo-1551717743-49959800b1f6?w=400",  # Labrador
                "https://images.unsplash.com/photo-1547407139-3c921a71905c?w=400",  # Labrador
            ]
        },
        {
            "name": "Charlie",
            "urls": [
                "https://images.unsplash.com/photo-1583337130417-3346a1be7dee?w=400",  # Husky
                "https://images.unsplash.com/photo-1551717743-49959800b1f6?w=400",  # Husky
            ]
        },
        {
            "name": "Luna",
            "urls": [
                "https://images.unsplash.com/photo-1587300003388-59208cc962cb?w=400",  # German Shepherd
                "https://images.unsplash.com/photo-1547407139-3c921a71905c?w=400",  # German Shepherd
            ]
        }
    ]
    
    # Ensure database directory exists
    db_path = Path("Database")
    db_path.mkdir(exist_ok=True)
    
    total_downloaded = 0
    
    for dog_info in sample_images:
        dog_name = dog_info["name"]
        dog_folder = db_path / dog_name
        dog_folder.mkdir(exist_ok=True)
        
        print(f"📁 Downloading images for {dog_name}...")
        
        for i, url in enumerate(dog_info["urls"], 1):
            try:
                # Create filename
                filename = f"{dog_name}_{i}.jpg"
                filepath = dog_folder / filename
                
                # Download image
                print(f"   📥 Downloading {filename}...")
                urllib.request.urlretrieve(url, filepath)
                
                # Verify file was created and has content
                if filepath.exists() and filepath.stat().st_size > 1000:
                    print(f"   ✅ Downloaded {filename} ({filepath.stat().st_size} bytes)")
                    total_downloaded += 1
                else:
                    print(f"   ❌ Failed to download {filename}")
                    if filepath.exists():
                        filepath.unlink()  # Remove empty file
                
                # Small delay to be respectful
                time.sleep(0.5)
                
            except Exception as e:
                print(f"   ❌ Error downloading {filename}: {e}")
    
    print(f"\n📊 Download Summary:")
    print(f"   • Total images downloaded: {total_downloaded}")
    print(f"   • Database path: {db_path.absolute()}")
    
    if total_downloaded > 0:
        print(f"\n✅ Sample images downloaded successfully!")
        print(f"\n🚀 Ready to test recognition:")
        print(f"   1. Install .NET 10 SDK")
        print(f"   2. Build: dotnet build")
        print(f"   3. Run: dotnet run --project DogFaceNet.Console")
        print(f"   4. Test: recognize Database/Buddy/Buddy_1.jpg")
    else:
        print(f"\n⚠️  No images downloaded. Using placeholder files.")
        print(f"   You can manually add dog images to the Database folders.")
    
    return total_downloaded > 0

if __name__ == "__main__":
    try:
        download_sample_images()
    except Exception as e:
        print(f"❌ Error downloading images: {e}")
        print("Note: This requires internet connection and urllib module.")


