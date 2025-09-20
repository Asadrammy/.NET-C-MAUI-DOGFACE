#!/usr/bin/env python3
"""
Simple Training Script for ONNX Models
Fixes the domain mismatch issue by training on your specific dogs
"""

import os
import sys
import torch
import torch.nn as nn
import torch.optim as optim
import torch.onnx
import numpy as np
from pathlib import Path
import json
from PIL import Image
import torchvision.transforms as transforms
from torch.utils.data import Dataset, DataLoader
from tqdm import tqdm

class SimpleDogDataset(Dataset):
    """Simple dataset for your dogs"""
    
    def __init__(self, image_paths, labels, transform=None):
        self.image_paths = image_paths
        self.labels = labels
        self.transform = transform
    
    def __len__(self):
        return len(self.image_paths)
    
    def __getitem__(self, idx):
        try:
            image = Image.open(self.image_paths[idx]).convert('RGB')
            if self.transform:
                image = self.transform(image)
            return image, self.labels[idx]
        except Exception as e:
            # Return a dummy image if loading fails
            dummy_image = Image.new('RGB', (160, 160), color='black')
            if self.transform:
                dummy_image = self.transform(dummy_image)
            return dummy_image, self.labels[idx]

class SimpleDogFaceNet(nn.Module):
    """Simple but effective DogFaceNet"""
    
    def __init__(self, num_classes, feature_dim=512):
        super(SimpleDogFaceNet, self).__init__()
        
        # Simple CNN backbone
        self.features = nn.Sequential(
            nn.Conv2d(3, 64, 3, padding=1),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            
            nn.Conv2d(64, 128, 3, padding=1),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            
            nn.Conv2d(128, 256, 3, padding=1),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            
            nn.Conv2d(256, 512, 3, padding=1),
            nn.ReLU(inplace=True),
            nn.AdaptiveAvgPool2d((4, 4)),
        )
        
        # Feature extraction
        self.feature_head = nn.Sequential(
            nn.Linear(512 * 4 * 4, feature_dim),
            nn.ReLU(inplace=True),
            nn.Linear(feature_dim, feature_dim),
        )
        
        # Classification head
        self.classifier = nn.Linear(feature_dim, num_classes)
    
    def forward(self, x):
        x = self.features(x)
        x = x.view(x.size(0), -1)
        features = self.feature_head(x)
        
        # L2 normalize features
        features = nn.functional.normalize(features, p=2, dim=1)
        
        if self.training:
            logits = self.classifier(features)
            return features, logits
        else:
            return features

def collect_database_images():
    """Collect images from your database"""
    print("🔍 Collecting images from your database...")
    
    image_paths = []
    labels = []
    label_to_id = {}
    current_id = 0
    
    database_path = Path("Database")
    
    if not database_path.exists():
        print("❌ Database folder not found!")
        return [], [], {}
    
    # Process each dog folder
    for dog_folder in database_path.iterdir():
        if dog_folder.is_dir():
            dog_name = dog_folder.name
            
            # Assign unique ID
            if dog_name not in label_to_id:
                label_to_id[dog_name] = current_id
                current_id += 1
            
            # Get images
            for ext in ['*.jpg', '*.jpeg', '*.png']:
                for image_file in dog_folder.glob(ext):
                    image_paths.append(str(image_file))
                    labels.append(label_to_id[dog_name])
    
    print(f"✅ Found {len(image_paths)} images from {len(label_to_id)} dogs")
    return image_paths, labels, label_to_id

def train_simple_model():
    """Train a simple model on your database"""
    print("🚀 Starting simple training...")
    
    # Collect data
    image_paths, labels, label_to_id = collect_database_images()
    
    if len(image_paths) == 0:
        print("❌ No images found! Please check your Database folder.")
        return
    
    # Simple split (80% train, 20% val)
    split_idx = int(0.8 * len(image_paths))
    train_paths = image_paths[:split_idx]
    train_labels = labels[:split_idx]
    val_paths = image_paths[split_idx:]
    val_labels = labels[split_idx:]
    
    # Simple transforms
    train_transform = transforms.Compose([
        transforms.Resize((160, 160)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    val_transform = transforms.Compose([
        transforms.Resize((160, 160)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])
    
    # Create datasets
    train_dataset = SimpleDogDataset(train_paths, train_labels, train_transform)
    val_dataset = SimpleDogDataset(val_paths, val_labels, val_transform)
    
    train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_dataset, batch_size=16, shuffle=False, num_workers=0)
    
    # Create model
    num_classes = len(label_to_id)
    model = SimpleDogFaceNet(num_classes=num_classes)
    
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    model = model.to(device)
    
    # Training setup
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    # Train for a few epochs
    num_epochs = 10
    best_acc = 0
    
    for epoch in range(num_epochs):
        # Training
        model.train()
        train_loss = 0
        train_correct = 0
        train_total = 0
        
        for images, labels in tqdm(train_loader, desc=f'Epoch {epoch+1}/{num_epochs}'):
            images, labels = images.to(device), labels.to(device)
            
            optimizer.zero_grad()
            features, logits = model(images)
            loss = criterion(logits, labels)
            loss.backward()
            optimizer.step()
            
            train_loss += loss.item()
            _, predicted = torch.max(logits.data, 1)
            train_total += labels.size(0)
            train_correct += (predicted == labels).sum().item()
        
        # Validation
        model.eval()
        val_correct = 0
        val_total = 0
        
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                features, logits = model(images)
                _, predicted = torch.max(logits.data, 1)
                val_total += labels.size(0)
                val_correct += (predicted == labels).sum().item()
        
        train_acc = 100. * train_correct / train_total
        val_acc = 100. * val_correct / val_total
        
        print(f'Epoch {epoch+1}: Train Acc: {train_acc:.2f}%, Val Acc: {val_acc:.2f}%')
        
        # Save best model
        if val_acc > best_acc:
            best_acc = val_acc
            torch.save(model.state_dict(), 'Models/best_simple_model.pth')
            print(f'✅ Best model saved! Val Acc: {val_acc:.2f}%')
    
    return model, label_to_id

def export_simple_onnx(model, label_to_id):
    """Export to ONNX"""
    print("📤 Exporting to ONNX...")
    
    model.eval()
    device = next(model.parameters()).device
    
    # Create dummy input
    dummy_input = torch.randn(1, 3, 160, 160).to(device)
    
    # Export
    torch.onnx.export(
        model,
        dummy_input,
        "Models/dogfacenet_trained_simple.onnx",
        export_params=True,
        opset_version=11,
        do_constant_folding=True,
        input_names=['input'],
        output_names=['features'],
        dynamic_axes={
            'input': {0: 'batch_size'},
            'features': {0: 'batch_size'}
        }
    )
    
    # Save metadata
    metadata = {
        "num_classes": len(label_to_id),
        "label_to_id": label_to_id,
        "model_path": "Models/dogfacenet_trained_simple.onnx",
        "training_completed": True
    }
    
    with open("Models/simple_training_metadata.json", "w") as f:
        json.dump(metadata, f, indent=2)
    
    print("✅ ONNX model exported!")

def main():
    """Main function"""
    print("🎯 SIMPLE ONNX MODEL TRAINING")
    print("=" * 50)
    print("💡 Training models on YOUR dogs to fix domain mismatch!")
    print()
    
    try:
        # Train model
        model, label_to_id = train_simple_model()
        
        # Export to ONNX
        export_simple_onnx(model, label_to_id)
        
        print("\n🎉 TRAINING COMPLETED!")
        print("=" * 50)
        print("✅ Files created:")
        print("   📁 Models/dogfacenet_trained_simple.onnx")
        print("   📁 Models/simple_training_metadata.json")
        print()
        print("🚀 Now your ONNX models are trained on YOUR dogs!")
        print("💡 This should fix the 'No match found' issue!")
        
    except Exception as e:
        print(f"❌ Error during training: {e}")
        print("💡 Make sure you have PyTorch installed: pip install torch")

if __name__ == "__main__":
    main()
