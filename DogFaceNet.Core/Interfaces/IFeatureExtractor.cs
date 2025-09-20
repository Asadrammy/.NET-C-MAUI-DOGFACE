using DogFaceNet.Core.Models;
using SkiaSharp;
using System.Numerics;

namespace DogFaceNet.Core.Interfaces;

/// <summary>
/// Interface for extracting facial features from detected faces
/// </summary>
public interface IFeatureExtractor
{
    /// <summary>
    /// Extracts feature vector from a cropped face image
    /// </summary>
    /// <param name="faceImage">The cropped face image</param>
    /// <returns>Feature vector representing the face</returns>
    Task<Vector<float>> ExtractFeaturesAsync(SKBitmap faceImage);
    
    /// <summary>
    /// Extracts features from an image with a specific face bounding box
    /// </summary>
    /// <param name="image">The full image</param>
    /// <param name="boundingBox">The face bounding box</param>
    /// <returns>Feature vector representing the face</returns>
    Task<Vector<float>> ExtractFeaturesAsync(SKBitmap image, FaceBoundingBox boundingBox);
}
