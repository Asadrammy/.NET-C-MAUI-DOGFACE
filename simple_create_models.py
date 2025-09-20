#!/usr/bin/env python3
"""
Create ONNX models for dog face recognition
"""

import torch
import torch.onnx
import json
from pathlib import Path

def create_dogfacenet_model():
    """Create DogFaceNet ONNX model"""
    print("Creating DogFaceNet model...")
    
    # Create a simple CNN model for feature extraction
    class DogFaceNet(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.conv1 = torch.nn.Conv2d(3, 64, 3, padding=1)
            self.conv2 = torch.nn.Conv2d(64, 128, 3, padding=1)
            self.conv3 = torch.nn.Conv2d(128, 256, 3, padding=1)
            self.conv4 = torch.nn.Conv2d(256, 512, 3, padding=1)
            self.pool = torch.nn.AdaptiveAvgPool2d(1)
            self.fc = torch.nn.Linear(512, 512)
            self.relu = torch.nn.ReLU()
            
        def forward(self, x):
            x = self.relu(self.conv1(x))
            x = self.pool(x)
            x = self.relu(self.conv2(x))
            x = self.pool(x)
            x = self.relu(self.conv3(x))
            x = self.pool(x)
            x = self.relu(self.conv4(x))
            x = self.pool(x)
            x = x.view(x.size(0), -1)
            x = self.fc(x)
            # L2 normalize
            x = torch.nn.functional.normalize(x, p=2, dim=1)
            return x
    
    model = DogFaceNet()
    model.eval()
    
    # Create dummy input (batch_size=1, channels=3, height=160, width=160)
    dummy_input = torch.randn(1, 3, 160, 160)
    
    # Export to ONNX
    onnx_path = "Models/dogfacenet.onnx"
    torch.onnx.export(
        model,
        dummy_input,
        onnx_path,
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
    
    print(f"DogFaceNet model created: {onnx_path}")
    return True

def create_face_detection_model():
    """Create face detection ONNX model"""
    print("Creating face detection model...")
    
    # Create a simple CNN model for face detection
    class FaceDetector(torch.nn.Module):
        def __init__(self):
            super().__init__()
            self.conv1 = torch.nn.Conv2d(3, 32, 3, padding=1)
            self.conv2 = torch.nn.Conv2d(32, 64, 3, padding=1)
            self.conv3 = torch.nn.Conv2d(64, 128, 3, padding=1)
            self.conv4 = torch.nn.Conv2d(128, 256, 3, padding=1)
            self.pool = torch.nn.AdaptiveAvgPool2d(1)
            self.fc = torch.nn.Linear(256, 100 * 6)  # 100 detections, 6 values each
            self.relu = torch.nn.ReLU()
            self.sigmoid = torch.nn.Sigmoid()
            
        def forward(self, x):
            x = self.relu(self.conv1(x))
            x = self.pool(x)
            x = self.relu(self.conv2(x))
            x = self.pool(x)
            x = self.relu(self.conv3(x))
            x = self.pool(x)
            x = self.relu(self.conv4(x))
            x = self.pool(x)
            x = x.view(x.size(0), -1)
            x = self.fc(x)
            x = x.view(-1, 100, 6)  # Reshape to [batch, detections, 6]
            
            # Apply sigmoid to confidence and class scores
            x[:, :, 4] = self.sigmoid(x[:, :, 4])  # confidence
            x[:, :, 5] = self.sigmoid(x[:, :, 5])  # class (0 for dog)
            
            return x
    
    model = FaceDetector()
    model.eval()
    
    # Create dummy input (batch_size=1, channels=3, height=320, width=320)
    dummy_input = torch.randn(1, 3, 320, 320)
    
    # Export to ONNX
    onnx_path = "Models/face_detection.onnx"
    torch.onnx.export(
        model,
        dummy_input,
        onnx_path,
        export_params=True,
        opset_version=11,
        do_constant_folding=True,
        input_names=['input'],
        output_names=['detections'],
        dynamic_axes={
            'input': {0: 'batch_size'},
            'detections': {0: 'batch_size'}
        }
    )
    
    print(f"Face detection model created: {onnx_path}")
    return True

def main():
    """Main function"""
    print("Dog Face Recognition Model Creation")
    print("===================================")
    
    # Create Models directory
    Path("Models").mkdir(exist_ok=True)
    
    try:
        # Create models
        dogfacenet_success = create_dogfacenet_model()
        detection_success = create_face_detection_model()
        
        print("\nModel creation completed!")
        print(f"DogFaceNet model: {'Success' if dogfacenet_success else 'Failed'}")
        print(f"Face detection model: {'Success' if detection_success else 'Failed'}")
        
        return True
        
    except Exception as e:
        print(f"\nModel creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    main()
