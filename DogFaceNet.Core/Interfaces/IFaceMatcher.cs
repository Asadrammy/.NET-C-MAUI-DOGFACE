using DogFaceNet.Core.Models;
using System.Numerics;

namespace DogFaceNet.Core.Interfaces;

/// <summary>
/// Interface for matching faces against the database
/// </summary>
public interface IFaceMatcher
{
    /// <summary>
    /// Matches a feature vector against all known dogs
    /// </summary>
    /// <param name="features">The feature vector to match</param>
    /// <param name="threshold">Similarity threshold for matches</param>
    /// <param name="topK">Number of top matches to return</param>
    /// <returns>Match result with best match and top matches</returns>
    Task<FaceMatchResult> MatchAsync(Vector<float> features, float threshold = 0.6f, int topK = 5);
    
    /// <summary>
    /// Calculates similarity between two feature vectors
    /// </summary>
    /// <param name="features1">First feature vector</param>
    /// <param name="features2">Second feature vector</param>
    /// <returns>Similarity score (0-1, higher is more similar)</returns>
    float CalculateSimilarity(Vector<float> features1, Vector<float> features2);
}
