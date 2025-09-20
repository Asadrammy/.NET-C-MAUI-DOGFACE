using DogFaceNet.Core.Interfaces;
using DogFaceNet.Core.Models;
using SkiaSharp;

namespace DogFaceNet.Core.Services;

/// <summary>
/// Mock face detector for demonstration purposes
/// In production, replace with actual ONNX-based face detector
/// </summary>
public class MockFaceDetector : IFaceDetector
{
    public async Task<List<FaceBoundingBox>> DetectFacesAsync(SKBitmap image)
    {
        return await Task.Run(() =>
        {
            // Mock implementation - assumes the entire image is a face
            // In production, this would use an actual face detection ONNX model
            return new List<FaceBoundingBox>
            {
                new FaceBoundingBox
                {
                    X = 0,
                    Y = 0,
                    Width = image.Width,
                    Height = image.Height,
                    Confidence = 0.95f
                }
            };
        });
    }

    public async Task<FaceBoundingBox?> DetectPrimaryFaceAsync(SKBitmap image)
    {
        var faces = await DetectFacesAsync(image);
        return faces.FirstOrDefault();
    }
}
