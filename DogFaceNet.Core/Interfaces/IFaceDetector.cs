using DogFaceNet.Core.Models;
using SkiaSharp;

namespace DogFaceNet.Core.Interfaces;

/// <summary>
/// Interface for detecting dog faces in images
/// </summary>
public interface IFaceDetector
{
    /// <summary>
    /// Detects faces in the given image
    /// </summary>
    /// <param name="image">The image to analyze</param>
    /// <returns>List of detected face bounding boxes</returns>
    Task<List<FaceBoundingBox>> DetectFacesAsync(SKBitmap image);
    
    /// <summary>
    /// Detects the largest/most prominent face in the image
    /// </summary>
    /// <param name="image">The image to analyze</param>
    /// <returns>The most prominent face bounding box, or null if no face found</returns>
    Task<FaceBoundingBox?> DetectPrimaryFaceAsync(SKBitmap image);
}
