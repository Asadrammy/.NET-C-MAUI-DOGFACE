#!/usr/bin/env python3
"""
Find Dog Photos for Dataset
Helps locate and organize dog photos for the recognition system
"""

import os
import shutil
from pathlib import Path
import json

def find_dog_photos():
    """Find and organize dog photos for the dataset"""
    print("🐕 Finding Dog Photos for Dataset")
    print("=" * 50)
    
    # Common locations to search for images
    search_locations = [
        "C:\\Users\\%USERNAME%\\Pictures",
        "C:\\Users\\%USERNAME%\\Desktop", 
        "C:\\Users\\%USERNAME%\\Documents",
        "D:\\",
        "E:\\",
        "F:\\"
    ]
    
    # Expand environment variables
    expanded_locations = []
    for location in search_locations:
        expanded = os.path.expandvars(location)
        if os.path.exists(expanded):
            expanded_locations.append(expanded)
    
    print(f"🔍 Searching in {len(expanded_locations)} locations:")
    for loc in expanded_locations:
        print(f"   • {loc}")
    
    # Image extensions to look for
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.webp']
    
    found_images = []
    total_size = 0
    
    print(f"\n📸 Searching for images...")
    
    for location in expanded_locations:
        try:
            for root, dirs, files in os.walk(location):
                for file in files:
                    file_path = Path(root) / file
                    if file_path.suffix.lower() in image_extensions:
                        try:
                            size = file_path.stat().st_size
                            found_images.append({
                                'path': str(file_path),
                                'name': file_path.name,
                                'size': size,
                                'location': str(root)
                            })
                            total_size += size
                        except:
                            continue
        except PermissionError:
            print(f"   ⚠️  Permission denied: {location}")
        except Exception as e:
            print(f"   ⚠️  Error searching {location}: {e}")
    
    print(f"\n📊 Search Results:")
    print(f"   • Total images found: {len(found_images)}")
    print(f"   • Total size: {total_size:,} bytes ({total_size/1024/1024:.1f} MB)")
    
    if found_images:
        print(f"\n📸 Found Images:")
        
        # Group by location
        by_location = {}
        for img in found_images:
            loc = img['location']
            if loc not in by_location:
                by_location[loc] = []
            by_location[loc].append(img)
        
        for location, images in by_location.items():
            print(f"\n   📁 {location} ({len(images)} images):")
            for img in images[:5]:  # Show first 5 images
                size_mb = img['size'] / 1024 / 1024
                print(f"      • {img['name']} ({size_mb:.1f} MB)")
            if len(images) > 5:
                print(f"      ... and {len(images) - 5} more images")
    
    return found_images

def create_dataset_from_photos(photos, target_database="Database"):
    """Create dataset from found photos"""
    print(f"\n🐕 Creating Dataset from Found Photos")
    print("=" * 50)
    
    if not photos:
        print("❌ No photos found to create dataset")
        return False
    
    # Create database directory
    db_path = Path(target_database)
    db_path.mkdir(exist_ok=True)
    
    # Ask user to categorize photos
    print(f"\n📋 To create a proper dataset, you need to:")
    print(f"   1. Review the found images")
    print(f"   2. Identify which ones are dog photos")
    print(f"   3. Group them by dog name")
    print(f"   4. Copy them to the Database folder")
    
    print(f"\n💡 Suggested workflow:")
    print(f"   1. Look at the images in the locations above")
    print(f"   2. Identify dog photos and note their names")
    print(f"   3. Create folders in Database/ for each dog")
    print(f"   4. Copy dog photos to appropriate folders")
    print(f"   5. Test with: dotnet run --project DogFaceNet.Console")
    
    # Create a helper script
    helper_script = f"""
# Dog Photo Dataset Helper
# Copy this script and modify the paths below

import shutil
from pathlib import Path

# Example: Copy photos to database
# Replace these paths with your actual photo paths

# Dog 1: Buddy
# shutil.copy2("C:\\path\\to\\buddy1.jpg", "Database\\Buddy\\buddy1.jpg")
# shutil.copy2("C:\\path\\to\\buddy2.jpg", "Database\\Buddy\\buddy2.jpg")

# Dog 2: Max  
# shutil.copy2("C:\\path\\to\\max1.jpg", "Database\\Max\\max1.jpg")
# shutil.copy2("C:\\path\\to\\max2.jpg", "Database\\Max\\max2.jpg")

# Add more dogs as needed...

print("Photos copied to database!")
"""
    
    with open("copy_photos_to_dataset.py", "w") as f:
        f.write(helper_script)
    
    print(f"\n📄 Created helper script: copy_photos_to_dataset.py")
    print(f"   Edit this script with your actual photo paths")
    print(f"   Then run: python copy_photos_to_dataset.py")
    
    return True

def main():
    """Main function"""
    print("🐕 Dog Photo Dataset Creator")
    print("=" * 50)
    
    # Find photos
    photos = find_dog_photos()
    
    if photos:
        # Create dataset
        create_dataset_from_photos(photos)
        
        print(f"\n✅ Next Steps:")
        print(f"   1. Review the found images")
        print(f"   2. Edit copy_photos_to_dataset.py with your photo paths")
        print(f"   3. Run: python copy_photos_to_dataset.py")
        print(f"   4. Test: dotnet run --project DogFaceNet.Console")
        print(f"   5. Try: recognize Database\\Buddy\\buddy1.jpg")
    else:
        print(f"\n⚠️  No images found in common locations")
        print(f"   You can manually add dog photos to the Database folder")
        print(f"   Supported formats: .jpg, .jpeg, .png, .bmp, .webp")

if __name__ == "__main__":
    main()


