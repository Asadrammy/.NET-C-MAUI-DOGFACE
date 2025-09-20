using DogFaceNet.Core.Interfaces;
using DogFaceNet.Core.Models;
using System.Numerics;

namespace DogFaceNet.Core.Services;

/// <summary>
/// Face matcher that compares feature vectors to find the best matches
/// </summary>
public class FaceMatcher : IFaceMatcher
{
    private readonly IDatabaseManager _databaseManager;

    public FaceMatcher(IDatabaseManager databaseManager)
    {
        _databaseManager = databaseManager ?? throw new ArgumentNullException(nameof(databaseManager));
    }

    public async Task<FaceMatchResult> MatchAsync(Vector<float> features, float threshold = 0.6f, int topK = 5)
    {
        var startTime = DateTime.UtcNow;
        
        var knownDogs = await _databaseManager.LoadAllDogsAsync();
        var matches = new List<(DogFace Dog, float Similarity)>();

        // Calculate similarity with all known dogs
        foreach (var dog in knownDogs)
        {
            if (dog.Features != Vector<float>.Zero)
            {
                var similarity = CalculateSimilarity(features, dog.Features);
                matches.Add((dog, similarity));
            }
        }

        // Sort by similarity (descending)
        matches = matches.OrderByDescending(m => m.Similarity).ToList();

        var topMatches = matches.Take(topK).ToList();
        var bestMatch = topMatches.FirstOrDefault();

        var result = new FaceMatchResult
        {
            MatchedDog = bestMatch.Dog,
            Similarity = bestMatch.Similarity,
            Confidence = CalculateConfidence(bestMatch.Similarity, threshold),
            IsMatch = bestMatch.Similarity >= threshold,
            Threshold = threshold,
            ProcessingTime = DateTime.UtcNow - startTime
        };

        // Add top matches to result
        result.TopMatches = topMatches.Select(m => new FaceMatchResult
        {
            MatchedDog = m.Dog,
            Similarity = m.Similarity,
            Confidence = CalculateConfidence(m.Similarity, threshold),
            IsMatch = m.Similarity >= threshold,
            Threshold = threshold
        }).ToList();

        return result;
    }

    public float CalculateSimilarity(Vector<float> features1, Vector<float> features2)
    {
        // Convert Vector<float> to float[] for calculation
        var f1 = new float[Vector<float>.Count];
        var f2 = new float[Vector<float>.Count];
        
        for (int i = 0; i < Vector<float>.Count; i++)
        {
            f1[i] = features1[i];
            f2[i] = features2[i];
        }

        if (f1.Length != f2.Length)
        {
            throw new ArgumentException("Feature vectors must have the same length");
        }

        // Calculate cosine similarity
        float dotProduct = 0;
        float magnitude1 = 0;
        float magnitude2 = 0;

        for (int i = 0; i < f1.Length; i++)
        {
            dotProduct += f1[i] * f2[i];
            magnitude1 += f1[i] * f1[i];
            magnitude2 += f2[i] * f2[i];
        }

        if (magnitude1 == 0 || magnitude2 == 0)
            return 0;

        var similarity = dotProduct / (Math.Sqrt(magnitude1) * Math.Sqrt(magnitude2));
        
        // Convert to [0, 1] range (cosine similarity is [-1, 1])
        return (float)((similarity + 1) / 2);
    }

    private float CalculateConfidence(float similarity, float threshold)
    {
        if (similarity < threshold)
            return 0;

        // Confidence is how much above the threshold the similarity is
        var confidence = (similarity - threshold) / (1 - threshold);
        return Math.Min(1, Math.Max(0, confidence));
    }

    /// <summary>
    /// Calculates Euclidean distance between two feature vectors (alternative similarity measure)
    /// </summary>
    public float CalculateEuclideanDistance(Vector<float> features1, Vector<float> features2)
    {
        // Convert Vector<float> to float[] for calculation
        var f1 = new float[Vector<float>.Count];
        var f2 = new float[Vector<float>.Count];
        
        for (int i = 0; i < Vector<float>.Count; i++)
        {
            f1[i] = features1[i];
            f2[i] = features2[i];
        }

        if (f1.Length != f2.Length)
        {
            throw new ArgumentException("Feature vectors must have the same length");
        }

        float sum = 0;
        for (int i = 0; i < f1.Length; i++)
        {
            var diff = f1[i] - f2[i];
            sum += diff * diff;
        }

        return (float)Math.Sqrt(sum);
    }

    /// <summary>
    /// Converts Euclidean distance to similarity score (0-1, higher is more similar)
    /// </summary>
    public float EuclideanDistanceToSimilarity(float distance, float maxDistance = 2.0f)
    {
        var similarity = 1 - (distance / maxDistance);
        return Math.Min(1, Math.Max(0, similarity));
    }
}