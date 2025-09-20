#!/usr/bin/env python3
"""
Create Sample Dog Dataset for Testing
"""

import os
import json
from pathlib import Path
from PIL import Image, ImageDraw
import random

def create_sample_dog_image(name, size=(224, 224), color_scheme=None):
    """Create a simple sample dog image for testing"""
    if color_scheme is None:
        color_schemes = [
            ("brown", "tan", "black"),      # Golden Retriever-like
            ("black", "white", "gray"),     # Border Collie-like
            ("brown", "black", "white"),    # German Shepherd-like
            ("gold", "brown", "cream"),     # Labrador-like
            ("gray", "white", "black"),     # Husky-like
        ]
        color_scheme = random.choice(color_schemes)
    
    # Create image with random background
    img = Image.new('RGB', size, color_scheme[0])
    draw = ImageDraw.Draw(img)
    
    # Draw simple dog-like shape
    # Head (circle)
    head_center = (size[0]//2, size[1]//3)
    head_radius = size[0]//4
    draw.ellipse([head_center[0]-head_radius, head_center[1]-head_radius,
                  head_center[0]+head_radius, head_center[1]+head_radius], 
                 fill=color_scheme[1])
    
    # Ears
    ear_size = head_radius//3
    draw.ellipse([head_center[0]-head_radius-ear_size//2, head_center[1]-head_radius//2,
                  head_center[0]-head_radius+ear_size, head_center[1]+ear_size], 
                 fill=color_scheme[2])
    draw.ellipse([head_center[0]+head_radius-ear_size, head_center[1]-head_radius//2,
                  head_center[0]+head_radius+ear_size//2, head_center[1]+ear_size], 
                 fill=color_scheme[2])
    
    # Eyes
    eye_size = 8
    draw.ellipse([head_center[0]-head_radius//2, head_center[1]-head_radius//3,
                  head_center[0]-head_radius//2+eye_size, head_center[1]-head_radius//3+eye_size], 
                 fill="black")
    draw.ellipse([head_center[0]+head_radius//2-eye_size, head_center[1]-head_radius//3,
                  head_center[0]+head_radius//2, head_center[1]-head_radius//3+eye_size], 
                 fill="black")
    
    # Nose
    nose_size = 6
    draw.ellipse([head_center[0]-nose_size//2, head_center[1],
                  head_center[0]+nose_size//2, head_center[1]+nose_size], 
                 fill="black")
    
    # Add some text to identify the dog
    try:
        from PIL import ImageFont
        # Try to use a default font
        font_size = 16
        font = ImageFont.load_default()
    except:
        font = None
    
    text = f"{name}"
    text_bbox = draw.textbbox((0, 0), text, font=font)
    text_width = text_bbox[2] - text_bbox[0]
    text_height = text_bbox[3] - text_bbox[1]
    
    text_x = (size[0] - text_width) // 2
    text_y = size[1] - text_height - 10
    
    draw.text((text_x, text_y), text, fill="white", font=font)
    
    return img

def create_dataset():
    """Create a comprehensive sample dataset"""
    print("🐕 Creating Sample Dog Dataset")
    print("=" * 40)
    
    # Ensure database directory exists
    db_path = Path("Database")
    db_path.mkdir(exist_ok=True)
    
    # Define sample dogs with different characteristics
    sample_dogs = [
        {
            "name": "Buddy",
            "count": 5,
            "color_scheme": ("brown", "tan", "black"),
            "description": "Golden Retriever-like, friendly and energetic"
        },
        {
            "name": "Max",
            "count": 4,
            "color_scheme": ("black", "white", "gray"),
            "description": "Border Collie-like, intelligent and active"
        },
        {
            "name": "Bella",
            "count": 3,
            "color_scheme": ("gold", "brown", "cream"),
            "description": "Labrador-like, gentle and loyal"
        },
        {
            "name": "Charlie",
            "count": 4,
            "color_scheme": ("gray", "white", "black"),
            "description": "Husky-like, independent and playful"
        },
        {
            "name": "Luna",
            "count": 3,
            "color_scheme": ("brown", "black", "white"),
            "description": "German Shepherd-like, protective and smart"
        }
    ]
    
    # Create dog folders and images
    all_dogs = []
    total_images = 0
    
    for dog_info in sample_dogs:
        dog_name = dog_info["name"]
        dog_folder = db_path / dog_name
        dog_folder.mkdir(exist_ok=True)
        
        print(f"📁 Creating {dog_name} folder...")
        
        # Create multiple images for each dog (different angles/lighting)
        for i in range(dog_info["count"]):
            img = create_sample_dog_image(
                dog_name, 
                size=(224, 224),
                color_scheme=dog_info["color_scheme"]
            )
            
            # Save image
            img_path = dog_folder / f"{dog_name}_{i+1}.png"
            img.save(img_path)
            total_images += 1
            
            print(f"   ✅ Created {img_path.name}")
        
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
            "description": "Sample dog dataset for testing Dog Face Recognition system"
        },
        "dogs": all_dogs,
        "usage_instructions": {
            "add_dog": "Use 'add <image_path> <dog_name>' command",
            "recognize": "Use 'recognize <image_path>' command",
            "supported_formats": [".jpg", ".jpeg", ".png", ".bmp", ".webp"]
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
    
    print(f"\n✅ Dataset creation complete!")
    print(f"\n🚀 Ready to test recognition:")
    print(f"   1. Install .NET 10 SDK")
    print(f"   2. Build: dotnet build")
    print(f"   3. Run: dotnet run --project DogFaceNet.Console")
    print(f"   4. Test: recognize Database/Buddy/Buddy_1.png")
    
    return True

if __name__ == "__main__":
    try:
        create_dataset()
    except Exception as e:
        print(f"❌ Error creating dataset: {e}")
        print("Note: PIL (Pillow) is required. Install with: pip install Pillow")


