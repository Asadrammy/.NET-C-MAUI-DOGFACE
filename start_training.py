#!/usr/bin/env python3
"""
Start Training Process - Complete Solution
"""

import os
import sys
from pathlib import Path

def check_environment():
    """Check if the training environment is ready"""
    print("🔍 Checking Training Environment...")
    print("=" * 50)
    
    # Check Python version
    python_version = sys.version_info
    print(f"🐍 Python version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    if python_version < (3, 8):
        print("❌ Python 3.8+ required")
        return False
    
    # Check if PyTorch is installed
    try:
        import torch
        print(f"✅ PyTorch: {torch.__version__}")
    except ImportError:
        print("❌ PyTorch not installed")
        print("💡 Install with: pip install torch torchvision")
        return False
    
    # Check if ONNX is installed
    try:
        import onnx
        print(f"✅ ONNX: {onnx.__version__}")
    except ImportError:
        print("❌ ONNX not installed")
        print("💡 Install with: pip install onnx onnxruntime")
        return False
    
    # Check dataset availability
    dataset_paths = [
        "Database_Complete_8363",
        "Database_Comprehensive", 
        "Database"
    ]
    
    available_datasets = []
    for path in dataset_paths:
        if Path(path).exists():
            # Count images
            total_images = 0
            for folder in Path(path).iterdir():
                if folder.is_dir():
                    images = list(folder.glob("*.jpg"))
                    total_images += len(images)
            
            available_datasets.append((path, total_images))
            print(f"✅ Dataset: {path} ({total_images} images)")
    
    if not available_datasets:
        print("❌ No datasets found")
        return False
    
    # Find best dataset
    best_dataset = max(available_datasets, key=lambda x: x[1])
    print(f"🎯 Best dataset: {best_dataset[0]} ({best_dataset[1]} images)")
    
    return True, best_dataset

def install_requirements():
    """Install required packages"""
    print("\n📦 Installing Training Requirements...")
    print("=" * 50)
    
    requirements_file = Path("training_requirements.txt")
    if requirements_file.exists():
        print("📄 Found requirements.txt")
        print("🔧 Installing packages...")
        
        import subprocess
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "training_requirements.txt"])
            print("✅ Requirements installed successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install requirements: {e}")
            return False
    else:
        print("❌ training_requirements.txt not found")
        return False

def start_training_process():
    """Start the complete training process"""
    print("🎯 DogFaceNet Training Process")
    print("=" * 60)
    print("This will fine-tune the DogFaceNet model with your dataset")
    print()
    
    # Check environment
    env_check = check_environment()
    
    if isinstance(env_check, tuple):
        env_ready, best_dataset = env_check
    else:
        env_ready = env_check
        best_dataset = None
    
    if not env_ready:
        print("\n🔧 Setting up environment...")
        
        # Try to install requirements
        if install_requirements():
            print("✅ Environment setup complete")
            print("🔄 Please run this script again to start training")
            return
        else:
            print("❌ Environment setup failed")
            print("\n💡 Manual setup:")
            print("1. pip install torch torchvision")
            print("2. pip install onnx onnxruntime")
            print("3. pip install opencv-python Pillow tqdm")
            return
    
    if not best_dataset:
        print("❌ No suitable dataset found")
        return
    
    print(f"\n🎯 Starting training with dataset: {best_dataset[0]}")
    print(f"📊 Images: {best_dataset[1]}")
    
    # Import and run training
    try:
        from fine_tune_models import fine_tune_dogfacenet, convert_to_onnx
        
        print("\n🚀 Starting fine-tuning...")
        model, label_mapping = fine_tune_dogfacenet(
            best_dataset[0],
            epochs=5,
            batch_size=16,
            learning_rate=0.001
        )
        
        if model is None:
            print("❌ Training failed")
            return
        
        print("\n🔄 Converting to ONNX...")
        success = convert_to_onnx(model, label_mapping)
        
        if success:
            print("\n🎉 Training completed successfully!")
            print("\n📋 Next steps:")
            print("1. Backup current model: copy Models/dogfacenet.onnx Models/dogfacenet_backup.onnx")
            print("2. Replace with new model: copy fine_tuned_dogfacenet.onnx Models/dogfacenet.onnx")
            print("3. Test the improved model in your C# application")
            
        else:
            print("\n⚠️ Training completed but ONNX conversion failed")
            print("💡 You can still use the PyTorch model")
            
    except ImportError as e:
        print(f"❌ Failed to import training modules: {e}")
        print("💡 Make sure fine_tune_models.py is in the same directory")
    except Exception as e:
        print(f"❌ Training failed: {e}")

def main():
    """Main function"""
    print("🎯 DogFaceNet Training Starter")
    print("=" * 60)
    print("This script will help you fine-tune the DogFaceNet model")
    print("with your comprehensive dataset.")
    print()
    
    print("📋 Available options:")
    print("1. Start training process")
    print("2. Check environment only")
    print("3. Install requirements only")
    print("4. Exit")
    
    try:
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == "1":
            start_training_process()
        elif choice == "2":
            check_environment()
        elif choice == "3":
            install_requirements()
        elif choice == "4":
            print("👋 Goodbye!")
        else:
            print("❌ Invalid choice")
            
    except KeyboardInterrupt:
        print("\n👋 Training cancelled by user")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()


