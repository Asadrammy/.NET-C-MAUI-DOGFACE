ONNX Model Files Directory

This directory should contain the following ONNX model files:

1. face_detection.onnx
   - Purpose: Detects dog faces in images
   - Input: RGB image (320x320 pixels)
   - Output: Bounding boxes with confidence scores
   - Source: Can be adapted from face detection models or trained specifically for dogs

2. dogfacenet.onnx
   - Purpose: Extracts facial features for recognition
   - Input: Cropped face image (160x160 pixels)
   - Output: 512-dimensional feature vector
   - Source: Based on DogFaceNet architecture from the reference project

For demonstration purposes, the system includes mock implementations that work without actual model files.

To use real models:
1. Obtain or train the ONNX models
2. Place them in this directory
3. Update the service initialization to use real models instead of mocks

Reference Projects:
- https://github.com/GuillaumeMougeot/DogFaceNet
- https://github.com/MarQuisCheshire/Pets-Face-Recognition
