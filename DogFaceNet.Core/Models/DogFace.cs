using System.Numerics;

namespace DogFaceNet.Core.Models;

/// <summary>
/// Represents a dog face with its extracted features and metadata
/// </summary>
public class DogFace
{
    public string Id { get; set; } = string.Empty;
    public string Name { get; set; } = string.Empty;
    public string ImagePath { get; set; } = string.Empty;
    public Vector<float> Features { get; set; }
    public DateTime CreatedAt { get; set; } = DateTime.UtcNow;
    
    /// <summary>
    /// Bounding box of the detected face in the original image
    /// </summary>
    public FaceBoundingBox BoundingBox { get; set; } = new();
}

/// <summary>
/// Represents the bounding box of a detected face
/// </summary>
public class FaceBoundingBox
{
    public float X { get; set; }
    public float Y { get; set; }
    public float Width { get; set; }
    public float Height { get; set; }
    public float Confidence { get; set; }
}

/// <summary>
/// Represents the result of a face recognition match
/// </summary>
public class FaceMatchResult
{
    public DogFace? MatchedDog { get; set; }
    public float Confidence { get; set; }
    public float Similarity { get; set; }
    public bool IsMatch { get; set; }
    public float Threshold { get; set; } = 0.6f; // Default threshold for match
    public List<FaceMatchResult> TopMatches { get; set; } = new();
    public TimeSpan ProcessingTime { get; set; }
    
    public override string ToString()
    {
        if (MatchedDog == null)
            return $"No match found (Confidence: {Confidence:P2}, Similarity: {Similarity:F3})";
            
        return $"Match: {MatchedDog.Name} (Confidence: {Confidence:P2}, Similarity: {Similarity:F3})";
    }
}
