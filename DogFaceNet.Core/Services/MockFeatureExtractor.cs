using DogFaceNet.Core.Interfaces;
using DogFaceNet.Core.Models;
using SkiaSharp;
using System.Numerics;

namespace DogFaceNet.Core.Services;

/// <summary>
/// Mock feature extractor for demonstration purposes
/// In production, replace with actual DogFaceNet ONNX model
/// </summary>
public class MockFeatureExtractor : IFeatureExtractor
{
    private readonly Random _random = new();

    public async Task<Vector<float>> ExtractFeaturesAsync(SKBitmap faceImage)
    {
        return await Task.Run(() =>
        {
            // Mock implementation - generates random feature vector
            // In production, this would use the actual DogFaceNet ONNX model
            var features = new float[512]; // Typical embedding size for face recognition
            
            for (int i = 0; i < features.Length; i++)
            {
                features[i] = (float)(_random.NextDouble() * 2 - 1); // Random values between -1 and 1
            }
            
            // Normalize the vector
            var magnitude = Math.Sqrt(features.Sum(f => f * f));
            if (magnitude > 0)
            {
                for (int i = 0; i < features.Length; i++)
                {
                    features[i] /= (float)magnitude;
                }
            }
            
            return new Vector<float>(features);
        });
    }

    public async Task<Vector<float>> ExtractFeaturesAsync(SKBitmap image, FaceBoundingBox boundingBox)
    {
        // Crop the face from the image
        var faceImage = CropFaceFromImage(image, boundingBox);
        return await ExtractFeaturesAsync(faceImage);
    }

    private SKBitmap CropFaceFromImage(SKBitmap image, FaceBoundingBox boundingBox)
    {
        var x = Math.Max(0, (int)boundingBox.X);
        var y = Math.Max(0, (int)boundingBox.Y);
        var width = Math.Min(image.Width - x, (int)boundingBox.Width);
        var height = Math.Min(image.Height - y, (int)boundingBox.Height);

        var cropped = new SKBitmap(width, height);
        var sourceRect = new SKRectI(x, y, x + width, y + height);
        var destRect = new SKRectI(0, 0, width, height);
        
        using var canvas = new SKCanvas(cropped);
        canvas.DrawBitmap(image, sourceRect, destRect);

        return cropped;
    }
}
