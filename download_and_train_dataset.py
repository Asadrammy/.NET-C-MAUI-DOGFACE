#!/usr/bin/env python3
"""
Download Dataset and Train Dog Face Recognition Model
"""

import os
import urllib.request
import zipfile
import json
from pathlib import Path
import shutil

def download_dataset_from_url(url, dataset_name="custom_dataset"):
    """Download dataset from URL and organize it for training"""
    print(f"🐕 Downloading Dataset: {dataset_name}")
    print("=" * 60)
    
    # Create datasets directory
    datasets_path = Path("Datasets")
    datasets_path.mkdir(exist_ok=True)
    
    dataset_path = datasets_path / dataset_name
    dataset_path.mkdir(exist_ok=True)
    
    # Download file
    filename = url.split("/")[-1]
    filepath = dataset_path / filename
    
    print(f"📥 Downloading from: {url}")
    print(f"📁 Saving to: {filepath}")
    
    try:
        urllib.request.urlretrieve(url, filepath)
        print(f"✅ Download completed: {filepath}")
        
        # Extract if it's a zip file
        if filename.endswith('.zip'):
            print(f"📦 Extracting {filename}...")
            with zipfile.ZipFile(filepath, 'r') as zip_ref:
                zip_ref.extractall(dataset_path)
            print(f"✅ Extraction completed")
            
            # Remove zip file
            filepath.unlink()
        
        return dataset_path
        
    except Exception as e:
        print(f"❌ Download failed: {e}")
        return None

def organize_dataset_for_training(dataset_path):
    """Organize downloaded dataset for training"""
    print(f"\n📁 Organizing Dataset for Training")
    print("=" * 40)
    
    # Look for common dataset structures
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.webp']
    
    # Find all images
    all_images = []
    for ext in image_extensions:
        all_images.extend(dataset_path.rglob(f"*{ext}"))
        all_images.extend(dataset_path.rglob(f"*{ext.upper()}"))
    
    print(f"📊 Found {len(all_images)} images")
    
    if len(all_images) == 0:
        print("❌ No images found in dataset")
        return False
    
    # Create organized structure
    organized_path = dataset_path / "organized"
    organized_path.mkdir(exist_ok=True)
    
    # Try to organize by folder names or create generic structure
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
            if potential_name.lower() not in ['images', 'data', 'train', 'test', 'val']:
                dog_name = potential_name
        
        # Create dog folder
        dog_folder = organized_path / dog_name
        dog_folder.mkdir(exist_ok=True)
        
        # Copy image
        new_name = f"{dog_name}_{len(list(dog_folder.glob('*')))}.jpg"
        new_path = dog_folder / new_name
        
        shutil.copy2(img_path, new_path)
        
        if dog_name not in dog_folders:
            dog_folders[dog_name] = 0
        dog_folders[dog_name] += 1
    
    print(f"\n📊 Organized Dataset:")
    for dog_name, count in dog_folders.items():
        print(f"   • {dog_name}: {count} images")
    
    # Create metadata
    metadata = {
        "dataset_name": dataset_path.name,
        "total_dogs": len(dog_folders),
        "total_images": len(all_images),
        "organization": "organized",
        "dogs": [
            {"name": name, "image_count": count}
            for name, count in dog_folders.items()
        ]
    }
    
    metadata_path = organized_path / "dataset_metadata.json"
    with open(metadata_path, 'w') as f:
        json.dump(metadata, f, indent=2)
    
    print(f"✅ Dataset organized in: {organized_path}")
    return organized_path

def setup_training_environment():
    """Set up training environment using reference projects"""
    print(f"\n🔧 Setting Up Training Environment")
    print("=" * 40)
    
    # Check if reference projects exist
    dogfacenet_path = Path("DogFaceNet")
    pets_recognition_path = Path("Pets-Face-Recognition")
    
    if not dogfacenet_path.exists():
        print("❌ DogFaceNet project not found")
        print("   Please ensure the reference project is available")
        return False
    
    if not pets_recognition_path.exists():
        print("❌ Pets-Face-Recognition project not found")
        print("   Please ensure the reference project is available")
        return False
    
    print("✅ Reference projects found")
    
    # Create training script
    training_script = """
# Dog Face Recognition Training Script
# This script uses the downloaded dataset to train models

import sys
import os
from pathlib import Path

# Add reference projects to path
sys.path.append(str(Path("DogFaceNet").absolute()))
sys.path.append(str(Path("Pets-Face-Recognition").absolute()))

def train_with_dataset(dataset_path):
    \"\"\"
    Train dog face recognition models using the provided dataset
    \"\"\"
    print("🐕 Starting Dog Face Recognition Training")
    print("=" * 50)
    
    # Method 1: Use Pets-Face-Recognition training
    try:
        from engine.trainer import Trainer
        from engine.controller import Controller
        from configs.config import Config
        
        print("📊 Using Pets-Face-Recognition training pipeline")
        
        # Configure training
        config = Config()
        config.dataset_path = str(dataset_path)
        config.output_dir = "Models/trained"
        
        # Create controller
        controller = Controller(config)
        
        # Create trainer
        trainer = Trainer(
            max_epochs=50,
            devices=1,
            accelerator='gpu' if torch.cuda.is_available() else 'cpu'
        )
        
        # Start training
        trainer.fit(controller)
        
        print("✅ Training completed with Pets-Face-Recognition")
        
    except Exception as e:
        print(f"⚠️ Pets-Face-Recognition training failed: {e}")
        
        # Method 2: Use DogFaceNet training
        try:
            print("📊 Trying DogFaceNet training pipeline")
            
            # Import DogFaceNet training modules
            from dogfacenet import train_dogfacenet
            
            # Train with dataset
            train_dogfacenet(
                dataset_path=str(dataset_path),
                output_path="Models/trained"
            )
            
            print("✅ Training completed with DogFaceNet")
            
        except Exception as e:
            print(f"❌ Both training methods failed: {e}")
            return False
    
    return True

if __name__ == "__main__":
    dataset_path = sys.argv[1] if len(sys.argv) > 1 else "Datasets/custom_dataset/organized"
    
    if not Path(dataset_path).exists():
        print(f"❌ Dataset not found: {dataset_path}")
        sys.exit(1)
    
    success = train_with_dataset(dataset_path)
    
    if success:
        print("🎉 Training completed successfully!")
        print("📁 Check Models/trained/ for trained models")
    else:
        print("❌ Training failed")
        sys.exit(1)
"""
    
    training_script_path = Path("train_custom_dataset.py")
    with open(training_script_path, 'w') as f:
        f.write(training_script)
    
    print(f"✅ Created training script: {training_script_path}")
    
    # Create requirements file
    requirements = """
torch>=1.9.0
torchvision>=0.10.0
pytorch-lightning>=1.4.0
onnx>=1.9.0
onnxruntime>=1.9.0
opencv-python>=4.5.0
pillow>=8.0.0
numpy>=1.21.0
scikit-learn>=1.0.0
matplotlib>=3.3.0
tqdm>=4.62.0
"""
    
    requirements_path = Path("requirements_training.txt")
    with open(requirements_path, 'w') as f:
        f.write(requirements)
    
    print(f"✅ Created requirements file: {requirements_path}")
    
    return True

def main():
    """Main function to download dataset and set up training"""
    print("🐕 Dog Face Recognition - Dataset Download & Training Setup")
    print("=" * 70)
    
    # Get dataset URL from user
    print("📋 Please provide the dataset URL:")
    print("   Examples:")
    print("   • Direct zip file: https://example.com/dataset.zip")
    print("   • Kaggle dataset: https://www.kaggle.com/datasets/...")
    print("   • GitHub release: https://github.com/.../releases/download/...")
    print()
    
    dataset_url = input("Enter dataset URL: ").strip()
    
    if not dataset_url:
        print("❌ No URL provided")
        return
    
    # Download dataset
    dataset_path = download_dataset_from_url(dataset_url, "custom_dataset")
    
    if not dataset_path:
        print("❌ Dataset download failed")
        return
    
    # Organize dataset
    organized_path = organize_dataset_for_training(dataset_path)
    
    if not organized_path:
        print("❌ Dataset organization failed")
        return
    
    # Set up training environment
    if setup_training_environment():
        print(f"\n🎉 Dataset Download & Training Setup Complete!")
        print(f"📊 Dataset: {organized_path}")
        print(f"🔧 Training script: train_custom_dataset.py")
        print(f"📋 Requirements: requirements_training.txt")
        
        print(f"\n🚀 Next Steps:")
        print(f"   1. Install training requirements: pip install -r requirements_training.txt")
        print(f"   2. Run training: python train_custom_dataset.py {organized_path}")
        print(f"   3. Convert to ONNX: python convert_models.py")
        print(f"   4. Test with console app: dotnet run --project DogFaceNet.Console")
        
        print(f"\n✅ Ready to train with your custom dataset!")
    else:
        print("❌ Training setup failed")

if __name__ == "__main__":
    main()


