# ONNX Model Acquisition Guide

## 🎯 **How to Get ONNX Models for Dog Face Recognition**

### **Method 1: Convert Reference Projects (Recommended)**

#### **Step 1: Clone Reference Projects**
```bash
# Clone DogFaceNet project
git clone https://github.com/GuillaumeMougeot/DogFaceNet.git
cd DogFaceNet

# Clone Pets Face Recognition project  
git clone https://github.com/MarQuisCheshire/Pets-Face-Recognition.git
cd Pets-Face-Recognition
```

#### **Step 2: Extract Models**
```bash
# In DogFaceNet directory
python scripts/export_model.py --model dogfacenet --format onnx

# In Pets-Face-Recognition directory
python scripts/convert_models.py --output onnx
```

#### **Step 3: Copy to Project**
```bash
# Copy converted models to your project
cp DogFaceNet/models/dogfacenet.onnx Models/
cp Pets-Face-Recognition/models/face_detection.onnx Models/
```

### **Method 2: Download Pre-trained Models**

#### **Available Sources:**
- **Hugging Face Models**: https://huggingface.co/models?other=onnx
- **ONNX Model Zoo**: https://github.com/onnx/models
- **Custom Trained Models**: Contact model providers

#### **Example Downloads:**
```bash
# Download face detection model
wget https://github.com/onnx/models/raw/main/vision/object_detection_segmentation/ssd/model/ssd-10.onnx -O Models/face_detection.onnx

# Download feature extraction model (if available)
wget https://example.com/dogfacenet.onnx -O Models/dogfacenet.onnx
```

### **Method 3: Create from Scratch**

#### **Dataset Requirements:**
- **DogFaceNet Dataset**: 8,363 images of 1,393 dogs
- **PetFace Dataset**: 257,484 unique individuals
- **Custom Dataset**: Your own dog images

#### **Training Process:**
```python
# 1. Prepare dataset
python prepare_dataset.py --dataset dogfacenet --output processed_data/

# 2. Train face detection model
python train_detector.py --data processed_data/ --output detector.onnx

# 3. Train feature extraction model  
python train_extractor.py --data processed_data/ --output extractor.onnx

# 4. Convert to ONNX
python convert_to_onnx.py --pytorch detector.pth --onnx detector.onnx
```

## 🔧 **Model Requirements**

### **Face Detection Model:**
- **Input**: RGB image (320x320 or 640x640)
- **Output**: Bounding boxes with confidence scores
- **Format**: ONNX
- **Framework**: Compatible with ONNX Runtime

### **Feature Extraction Model:**
- **Input**: Cropped face image (160x160)
- **Output**: Feature vector (512 dimensions)
- **Format**: ONNX
- **Framework**: Compatible with ONNX Runtime

## 📁 **File Structure After Setup**

```
DogFaceNet/
├── Models/
│   ├── face_detection.onnx     # Face detection model
│   ├── dogfacenet.onnx        # Feature extraction model
│   └── README.txt             # Model information
├── DogFaceNet/                # Cloned reference project
├── Pets-Face-Recognition/     # Cloned reference project
└── get_models.py              # Setup script
```

## 🚀 **Quick Start (Automated)**

Run the setup script:
```bash
python get_models.py
```

This will:
1. Clone reference repositories
2. Download available pre-trained models
3. Set up the directory structure
4. Provide instructions for manual conversion

## ⚠️ **Important Notes**

### **Model Compatibility:**
- Ensure models are compatible with ONNX Runtime 1.16.3
- Check input/output tensor shapes match expected format
- Verify model performance on your target hardware

### **Legal Considerations:**
- Check model licenses before use
- Ensure compliance with dataset usage terms
- Consider model attribution requirements

### **Performance Optimization:**
- Use quantization for faster inference
- Enable GPU acceleration if available
- Optimize batch sizes for your use case

## 🔍 **Troubleshooting**

### **Common Issues:**

1. **Model not found**
   - Check file paths in configuration
   - Verify ONNX model format
   - Ensure model files are not corrupted

2. **Inference errors**
   - Check input tensor shapes
   - Verify model compatibility with ONNX Runtime version
   - Check for missing dependencies

3. **Poor accuracy**
   - Verify model was trained on similar data
   - Check preprocessing steps match training
   - Consider fine-tuning on your specific dataset

## 📞 **Support**

If you encounter issues:
1. Check the reference project documentation
2. Review ONNX Runtime documentation
3. Test with sample models first
4. Consider using mock services for development

## 🎯 **Next Steps**

After obtaining models:
1. Update `FaceDetector.cs` to use real ONNX model
2. Update `FeatureExtractor.cs` to use real ONNX model
3. Test with sample images
4. Validate accuracy and performance
5. Deploy to production environment
