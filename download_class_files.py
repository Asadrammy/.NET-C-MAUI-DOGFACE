#!/usr/bin/env python3
"""
Download Class Files from GitHub Release
"""

import urllib.request
import os
from pathlib import Path

def download_class_files():
    """Download the class files mentioned in the GitHub release"""
    print("📄 Downloading Class Files from GitHub Release")
    print("=" * 50)
    
    # Class files mentioned in the release
    class_files = [
        "classes_test.txt",
        "classes_train.txt"
    ]
    
    # Create directory
    class_path = Path("Datasets/Class_Files")
    class_path.mkdir(exist_ok=True)
    
    # Base URL for GitHub release downloads
    base_url = "https://github.com/GuillaumeMougeot/DogFaceNet/releases/download/dataset/"
    
    downloaded_files = []
    
    for filename in class_files:
        print(f"\n📥 Downloading: {filename}")
        
        url = f"{base_url}{filename}"
        filepath = class_path / filename
        
        try:
            urllib.request.urlretrieve(url, filepath)
            
            # Check file size
            file_size = filepath.stat().st_size
            print(f"✅ Downloaded: {filename} ({file_size:,} bytes)")
            
            # Read and display content preview
            with open(filepath, 'r') as f:
                lines = f.readlines()
                print(f"📝 Contains {len(lines)} lines")
                print(f"📄 First 5 lines:")
                for i, line in enumerate(lines[:5]):
                    print(f"   {i+1}: {line.strip()}")
                if len(lines) > 5:
                    print(f"   ... and {len(lines)-5} more lines")
            
            downloaded_files.append(filepath)
            
        except Exception as e:
            print(f"❌ Failed to download {filename}: {e}")
    
    return downloaded_files

def analyze_class_files(class_files):
    """Analyze the class files to understand the dataset structure"""
    print(f"\n📊 Analyzing Class Files...")
    
    all_classes = set()
    
    for filepath in class_files:
        if filepath.exists():
            print(f"\n📄 Analyzing: {filepath.name}")
            
            try:
                with open(filepath, 'r') as f:
                    lines = f.readlines()
                
                classes = [line.strip() for line in lines if line.strip()]
                all_classes.update(classes)
                
                print(f"   • Contains {len(classes)} classes")
                print(f"   • Sample classes: {classes[:5]}")
                
            except Exception as e:
                print(f"❌ Failed to analyze {filepath}: {e}")
    
    print(f"\n🎯 Total Unique Classes: {len(all_classes)}")
    print(f"📋 Expected Classes: 1,393")
    
    if len(all_classes) == 1393:
        print(f"✅ ALL EXPECTED CLASSES FOUND!")
    else:
        print(f"⚠️ Missing {1393 - len(all_classes)} classes")
    
    return all_classes

def main():
    """Main function"""
    print("📄 GitHub Release Class Files Downloader")
    print("=" * 50)
    print("Downloading class files to understand complete dataset structure")
    print()
    
    # Download class files
    class_files = download_class_files()
    
    if class_files:
        # Analyze class files
        all_classes = analyze_class_files(class_files)
        
        print(f"\n🎉 Class Files Analysis Complete!")
        print(f"📊 Found {len(all_classes)} unique classes")
        
        if len(all_classes) == 1393:
            print(f"✅ Complete dataset structure identified!")
        else:
            print(f"⚠️ Partial dataset structure (missing some classes)")
    
    else:
        print(f"\n❌ No class files downloaded")

if __name__ == "__main__":
    main()


