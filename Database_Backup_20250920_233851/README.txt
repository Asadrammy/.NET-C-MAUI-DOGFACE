Dog Face Recognition Database
============================

This database contains the official DogFaceNet dataset for testing the Dog Face Recognition system.

Dataset Information:
- Source: https://zenodo.org/records/12578449
- Dogs loaded: 20 (subset of 1,393 total)
- Total images: 114
- Image resolution: 224x224 pixels
- Format: Pre-aligned dog faces

Dogs in Database:
- Dog_0: 5 images
- Dog_1: 5 images
- Dog_100: 8 images
- Dog_1000: 6 images
- Dog_1001: 4 images
- Dog_1002: 6 images
- Dog_1003: 6 images
- Dog_1004: 4 images
- Dog_1005: 7 images
- Dog_1006: 5 images
- Dog_1007: 5 images
- Dog_1008: 6 images
- Dog_1009: 4 images
- Dog_101: 11 images
- Dog_1010: 4 images
- Dog_1011: 5 images
- Dog_1012: 6 images
- Dog_1013: 5 images
- Dog_1014: 6 images
- Dog_1015: 6 images

Usage:
1. Run: dotnet run --project DogFaceNet.Console
2. Try: stats (to see database statistics)
3. Try: recognize Database\<DogName>\<image>.jpg

This is the same dataset used in the DogFaceNet research paper!
