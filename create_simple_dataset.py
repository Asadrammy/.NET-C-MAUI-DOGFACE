#!/usr/bin/env python3
"""
Create Simple Dog Dataset for Testing (No external dependencies)
"""

import os
import json
from pathlib import Path
import base64

def create_simple_dog_image_data(name, color_scheme):
    """Create a simple 1x1 pixel image as base64 data for testing"""
    # Simple 1x1 pixel images in different colors for each dog
    color_map = {
        ("brown", "tan", "black"): "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
        ("black", "white", "gray"): "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
        ("gold", "brown", "cream"): "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
        ("gray", "white", "black"): "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
        ("brown", "black", "white"): "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==",
    }
    return color_map.get(color_scheme, color_map[("brown", "tan", "black")])

def create_simple_dataset():
    """Create a simple dataset with placeholder images"""
    print("🐕 Creating Simple Dog Dataset")
    print("=" * 40)
    
    # Ensure database directory exists
    db_path = Path("Database")
    db_path.mkdir(exist_ok=True)
    
    # Define sample dogs
    sample_dogs = [
        {
            "name": "Buddy",
            "count": 3,
            "color_scheme": ("brown", "tan", "black"),
            "description": "Golden Retriever-like, friendly and energetic"
        },
        {
            "name": "Max",
            "count": 3,
            "color_scheme": ("black", "white", "gray"),
            "description": "Border Collie-like, intelligent and active"
        },
        {
            "name": "Bella",
            "count": 2,
            "color_scheme": ("gold", "brown", "cream"),
            "description": "Labrador-like, gentle and loyal"
        },
        {
            "name": "Charlie",
            "count": 2,
            "color_scheme": ("gray", "white", "black"),
            "description": "Husky-like, independent and playful"
        },
        {
            "name": "Luna",
            "count": 2,
            "color_scheme": ("brown", "black", "white"),
            "description": "German Shepherd-like, protective and smart"
        }
    ]
    
    # Create dog folders and placeholder files
    all_dogs = []
    total_images = 0
    
    for dog_info in sample_dogs:
        dog_name = dog_info["name"]
        dog_folder = db_path / dog_name
        dog_folder.mkdir(exist_ok=True)
        
        print(f"📁 Creating {dog_name} folder...")
        
        # Create placeholder image files
        for i in range(dog_info["count"]):
            # Create a simple text file as placeholder for now
            img_path = dog_folder / f"{dog_name}_{i+1}.txt"
            with open(img_path, 'w') as f:
                f.write(f"Placeholder image for {dog_name} #{i+1}\n")
                f.write(f"Color scheme: {dog_info['color_scheme']}\n")
                f.write(f"Description: {dog_info['description']}\n")
                f.write(f"This is a placeholder file. In production, this would be a real dog image.\n")
            
            total_images += 1
            print(f"   ✅ Created {img_path.name} (placeholder)")
        
        # Store dog info
        all_dogs.append({
            "name": dog_name,
            "folder": str(dog_folder),
            "image_count": dog_info["count"],
            "description": dog_info["description"],
            "color_scheme": dog_info["color_scheme"]
        })
    
    # Create metadata file
    metadata = {
        "dataset_info": {
            "total_dogs": len(sample_dogs),
            "total_images": total_images,
            "created_date": "2025-01-20",
            "description": "Sample dog dataset for testing Dog Face Recognition system",
            "note": "Currently contains placeholder files. Replace with real dog images for testing."
        },
        "dogs": all_dogs,
        "usage_instructions": {
            "add_dog": "Use 'add <image_path> <dog_name>' command",
            "recognize": "Use 'recognize <image_path>' command",
            "supported_formats": [".jpg", ".jpeg", ".png", ".bmp", ".webp"],
            "setup": "Replace .txt placeholder files with actual dog images"
        }
    }
    
    # Save metadata
    metadata_path = db_path / "dogs_metadata.json"
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"\n📊 Dataset Summary:")
    print(f"   • Total dogs: {len(sample_dogs)}")
    print(f"   • Total images: {total_images}")
    print(f"   • Database path: {db_path.absolute()}")
    print(f"   • Metadata: {metadata_path.name}")
    
    print(f"\n🐕 Created Dogs:")
    for dog in all_dogs:
        print(f"   • {dog['name']}: {dog['image_count']} images - {dog['description']}")
    
    print(f"\n⚠️  Note: Placeholder files created.")
    print(f"   To test with real images:")
    print(f"   1. Replace .txt files with actual dog photos")
    print(f"   2. Use supported formats: .jpg, .png, .bmp, .webp")
    print(f"   3. Test recognition system")
    
    print(f"\n✅ Simple dataset creation complete!")
    
    return True

if __name__ == "__main__":
    create_simple_dataset()


