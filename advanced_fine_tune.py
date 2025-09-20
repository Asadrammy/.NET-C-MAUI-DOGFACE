#!/usr/bin/env python3
"""
Advanced Fine-tuning with Real Training
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
import numpy as np
from pathlib import Path
import cv2
from PIL import Image
import torchvision.transforms as transforms
import onnx
import json
from tqdm import tqdm
import time

class DogFaceDataset(Dataset):
    """Enhanced dataset for dog face training"""
    
    def __init__(self, dataset_path, transform=None, max_samples_per_dog=10):
        self.dataset_path = Path(dataset_path)
        self.transform = transform
        self.max_samples_per_dog = max_samples_per_dog
        self.images = []
        self.labels = []
        self.label_to_idx = {}
        
        self._load_dataset()
    
    def _load_dataset(self):
        """Load dataset with balanced sampling"""
        print("📂 Loading dataset with balanced sampling...")
        
        label_idx = 0
        dog_counts = {}
        
        # First pass: count images per dog
        for dog_folder in self.dataset_path.iterdir():
            if dog_folder.is_dir():
                dog_name = dog_folder.name
                images = list(dog_folder.glob("*.jpg")) + list(dog_folder.glob("*.jpeg"))
                dog_counts[dog_name] = len(images)
        
        # Second pass: sample images
        for dog_folder in self.dataset_path.iterdir():
            if dog_folder.is_dir():
                dog_name = dog_folder.name
                
                if dog_name not in self.label_to_idx:
                    self.label_to_idx[dog_name] = label_idx
                    label_idx += 1
                
                # Sample images (balanced)
                images = list(dog_folder.glob("*.jpg")) + list(dog_folder.glob("*.jpeg"))
                sample_size = min(len(images), self.max_samples_per_dog)
                
                # Random sampling
                import random
                sampled_images = random.sample(images, sample_size)
                
                for img_path in sampled_images:
                    self.images.append(str(img_path))
                    self.labels.append(self.label_to_idx[dog_name])
        
        print(f"✅ Loaded {len(self.images)} images from {len(self.label_to_idx)} dogs")
    
    def __len__(self):
        return len(self.images)
    
    def __getitem__(self, idx):
        # Load and preprocess image
        img_path = self.images[idx]
        
        try:
            image = Image.open(img_path).convert('RGB')
            
            if self.transform:
                image = self.transform(image)
            
            label = self.labels[idx]
            return image, label
            
        except Exception as e:
            print(f"⚠️ Error loading {img_path}: {e}")
            # Return a dummy image
            dummy_image = Image.new('RGB', (160, 160), color='black')
            if self.transform:
                dummy_image = self.transform(dummy_image)
            return dummy_image, 0

def create_transforms():
    """Create training transforms"""
    return transforms.Compose([
        transforms.Resize((160, 160)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomRotation(5),
        transforms.ColorJitter(brightness=0.1, contrast=0.1),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

class ImprovedDogFaceNet(nn.Module):
    """Improved DogFaceNet model for fine-tuning"""
    
    def __init__(self, num_classes, feature_dim=512):
        super(ImprovedDogFaceNet, self).__init__()
        
        # Feature extraction backbone
        self.backbone = nn.Sequential(
            # Conv Block 1
            nn.Conv2d(3, 32, 3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.MaxPool2d(2),
            
            # Conv Block 2
            nn.Conv2d(32, 64, 3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.MaxPool2d(2),
            
            # Conv Block 3
            nn.Conv2d(64, 128, 3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(),
            nn.MaxPool2d(2),
            
            # Conv Block 4
            nn.Conv2d(128, 256, 3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(),
            nn.AdaptiveAvgPool2d((4, 4))
        )
        
        # Feature extraction head
        self.feature_head = nn.Sequential(
            nn.Flatten(),
            nn.Linear(256 * 4 * 4, feature_dim),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(feature_dim, feature_dim)
        )
        
        # Classification head (for training)
        self.classifier = nn.Sequential(
            nn.Linear(feature_dim, 256),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(256, num_classes)
        )
    
    def forward(self, x, return_features=False):
        features = self.backbone(x)
        features = self.feature_head(features)
        
        if return_features:
            return features
        else:
            return self.classifier(features)

def fine_tune_model(dataset_path, epochs=3, batch_size=16, learning_rate=0.001):
    """Fine-tune the model"""
    print("🚀 Starting Advanced Fine-tuning...")
    print("=" * 60)
    
    # Create dataset
    transform = create_transforms()
    dataset = DogFaceDataset(dataset_path, transform=transform, max_samples_per_dog=5)
    
    if len(dataset) == 0:
        print("❌ No data found")
        return None, None
    
    # Create data loader
    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True, num_workers=0)
    
    print(f"📊 Dataset: {len(dataset)} images, {len(dataset.label_to_idx)} classes")
    print(f"📊 Batches: {len(dataloader)}")
    
    # Create model
    num_classes = len(dataset.label_to_idx)
    model = ImprovedDogFaceNet(num_classes)
    
    # Loss and optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=2, gamma=0.5)
    
    # Training loop
    model.train()
    best_accuracy = 0.0
    
    print(f"\n🎯 Training for {epochs} epochs...")
    
    for epoch in range(epochs):
        running_loss = 0.0
        correct = 0
        total = 0
        
        progress_bar = tqdm(dataloader, desc=f"Epoch {epoch+1}/{epochs}")
        
        for batch_idx, (images, labels) in enumerate(progress_bar):
            optimizer.zero_grad()
            
            # Forward pass
            outputs = model(images)
            loss = criterion(outputs, labels)
            
            # Backward pass
            loss.backward()
            optimizer.step()
            
            # Statistics
            running_loss += loss.item()
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
            
            # Update progress
            accuracy = 100.0 * correct / total
            progress_bar.set_postfix({
                'Loss': f'{loss.item():.4f}',
                'Acc': f'{accuracy:.2f}%'
            })
        
        # Epoch statistics
        epoch_loss = running_loss / len(dataloader)
        epoch_accuracy = 100.0 * correct / total
        
        print(f"Epoch {epoch+1}: Loss={epoch_loss:.4f}, Accuracy={epoch_accuracy:.2f}%")
        
        # Save best model
        if epoch_accuracy > best_accuracy:
            best_accuracy = epoch_accuracy
            torch.save(model.state_dict(), 'best_fine_tuned_model.pth')
            print(f"✅ New best model saved (Accuracy: {best_accuracy:.2f}%)")
        
        scheduler.step()
    
    print(f"\n🎉 Training completed!")
    print(f"📊 Best accuracy: {best_accuracy:.2f}%")
    
    return model, dataset.label_to_idx

def convert_to_onnx(model, label_mapping, output_path="fine_tuned_dogfacenet.onnx"):
    """Convert fine-tuned model to ONNX"""
    print(f"\n🔄 Converting to ONNX...")
    
    try:
        model.eval()
        
        # Create dummy input
        dummy_input = torch.randn(1, 3, 160, 160)
        
        # Export to ONNX
        torch.onnx.export(
            model,
            dummy_input,
            output_path,
            export_params=True,
            opset_version=11,
            do_constant_folding=True,
            input_names=['input'],
            output_names=['output'],
            dynamic_axes={
                'input': {0: 'batch_size'},
                'output': {0: 'batch_size'}
            }
        )
        
        print(f"✅ ONNX model saved: {output_path}")
        
        # Save label mapping
        mapping_path = output_path.replace('.onnx', '_labels.json')
        with open(mapping_path, 'w') as f:
            json.dump(label_mapping, f, indent=2)
        
        print(f"✅ Label mapping saved: {mapping_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ ONNX conversion failed: {e}")
        return False

def main():
    """Main function"""
    print("🎯 Advanced Fine-tuning for Maximum Accuracy")
    print("=" * 60)
    print("This will fine-tune the DogFaceNet model with your dataset")
    print()
    
    # Use the best dataset
    dataset_path = "Datasets/DogFaceNet_GitHub_Release/after_4_bis"
    
    if not Path(dataset_path).exists():
        print(f"❌ Dataset not found: {dataset_path}")
        return
    
    print(f"📂 Using dataset: {dataset_path}")
    
    # Fine-tune the model
    model, label_mapping = fine_tune_model(
        dataset_path,
        epochs=3,  # Reduced for faster training
        batch_size=16,
        learning_rate=0.001
    )
    
    if model is None:
        print("❌ Training failed")
        return
    
    # Convert to ONNX
    success = convert_to_onnx(model, label_mapping)
    
    if success:
        print(f"\n🎉 Fine-tuning completed successfully!")
        print(f"📊 New model: fine_tuned_dogfacenet.onnx")
        print(f"📄 Labels: fine_tuned_dogfacenet_labels.json")
        
        print(f"\n📋 Next steps:")
        print(f"1. Backup current model: copy Models/dogfacenet.onnx Models/dogfacenet_original.onnx")
        print(f"2. Replace with new model: copy fine_tuned_dogfacenet.onnx Models/dogfacenet.onnx")
        print(f"3. Test the improved model in your C# application")
        
        print(f"\n🚀 To test:")
        print(f'   "C:\\Program Files\\dotnet\\dotnet.exe" run --project DogFaceNet.Console -- stats')
        
    else:
        print(f"\n⚠️ Training completed but ONNX conversion failed")
        print(f"💡 You can still use the PyTorch model: best_fine_tuned_model.pth")

if __name__ == "__main__":
    main()


