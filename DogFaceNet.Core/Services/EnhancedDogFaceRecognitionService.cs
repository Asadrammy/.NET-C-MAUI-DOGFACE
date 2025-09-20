using DogFaceNet.Core.Interfaces;
using DogFaceNet.Core.Models;
using SkiaSharp;
using System.Numerics;

namespace DogFaceNet.Core.Services;

/// <summary>
/// Enhanced dog face recognition service with improved matching algorithms
/// </summary>
public class EnhancedDogFaceRecognitionService : IDisposable
{
    private readonly IFaceDetector _faceDetector;
    private readonly IFeatureExtractor _featureExtractor;
    private readonly IFaceMatcher _faceMatcher;
    private readonly IDatabaseManager _databaseManager;
    private bool _disposed = false;

    // Multiple threshold levels for better matching
    private readonly float[] _thresholdLevels = { 0.3f, 0.4f, 0.5f, 0.6f, 0.7f };

    public EnhancedDogFaceRecognitionService(
        IFaceDetector faceDetector,
        IFeatureExtractor featureExtractor,
        IFaceMatcher faceMatcher,
        IDatabaseManager databaseManager)
    {
        _faceDetector = faceDetector ?? throw new ArgumentNullException(nameof(faceDetector));
        _featureExtractor = featureExtractor ?? throw new ArgumentNullException(nameof(featureExtractor));
        _faceMatcher = faceMatcher ?? throw new ArgumentNullException(nameof(faceMatcher));
        _databaseManager = databaseManager ?? throw new ArgumentNullException(nameof(databaseManager));
    }

    /// <summary>
    /// Enhanced recognition with multiple threshold levels and better matching
    /// </summary>
    /// <param name="imagePath">Path to the input image</param>
    /// <returns>Enhanced recognition result with multiple confidence levels</returns>
    public async Task<EnhancedFaceMatchResult> RecognizeDogEnhancedAsync(string imagePath)
    {
        if (!File.Exists(imagePath))
            throw new FileNotFoundException($"Image not found: {imagePath}");

        var startTime = DateTime.UtcNow;

        try
        {
            // Load and process the image
            using var image = LoadImage(imagePath);
            if (image == null)
                throw new InvalidOperationException("Could not load image");

            // Detect faces in the image
            var faces = await _faceDetector.DetectFacesAsync(image);
            if (!faces.Any())
                return new EnhancedFaceMatchResult
                {
                    Confidence = 0,
                    Similarity = 0,
                    IsMatch = false,
                    Threshold = 0.4f,
                    ProcessingTime = DateTime.UtcNow - startTime,
                    MatchLevel = "No Face Detected",
                    Suggestions = new List<string> { "Ensure the image contains a clear dog face" }
                };

            // Use the most prominent face
            var primaryFace = faces.OrderByDescending(f => f.Confidence * (f.Width * f.Height)).First();
            
            // Extract features from the face
            var features = await _featureExtractor.ExtractFeaturesAsync(image, primaryFace);
            
            // Test multiple threshold levels
            var results = new List<FaceMatchResult>();
            foreach (var threshold in _thresholdLevels)
            {
                var result = await _faceMatcher.MatchAsync(features, threshold);
                result.ProcessingTime = DateTime.UtcNow - startTime;
                results.Add(result);
            }

            // Find the best match across all thresholds
            var bestMatch = results.Where(r => r.IsMatch).OrderByDescending(r => r.Similarity).FirstOrDefault();
            var bestSimilarity = results.Max(r => r.Similarity);

            // Determine match level and suggestions
            var (matchLevel, suggestions) = DetermineMatchLevel(bestSimilarity, bestMatch);

            return new EnhancedFaceMatchResult
            {
                Confidence = bestMatch?.Confidence ?? 0,
                Similarity = bestSimilarity,
                IsMatch = bestMatch?.IsMatch ?? false,
                Threshold = bestMatch?.Threshold ?? 0.4f,
                ProcessingTime = DateTime.UtcNow - startTime,
                MatchLevel = matchLevel,
                Suggestions = suggestions,
                AllThresholdResults = results,
                BestMatch = bestMatch
            };
        }
        catch (Exception ex)
        {
            return new EnhancedFaceMatchResult
            {
                Confidence = 0,
                Similarity = 0,
                IsMatch = false,
                Threshold = 0.4f,
                ProcessingTime = DateTime.UtcNow - startTime,
                MatchLevel = "Error",
                Suggestions = new List<string> { $"Processing error: {ex.Message}" }
            };
        }
    }

    /// <summary>
    /// Standard recognition with improved default threshold
    /// </summary>
    public async Task<FaceMatchResult> RecognizeDogAsync(string imagePath, float threshold = 0.4f)
    {
        var enhancedResult = await RecognizeDogEnhancedAsync(imagePath);
        
        // Return standard result with the best threshold that found a match
        var bestMatch = enhancedResult.AllThresholdResults
            .Where(r => r.Similarity >= threshold)
            .OrderByDescending(r => r.Similarity)
            .FirstOrDefault();

        return bestMatch ?? new FaceMatchResult
        {
            Confidence = 0,
            Similarity = enhancedResult.Similarity,
            IsMatch = false,
            Threshold = threshold,
            ProcessingTime = enhancedResult.ProcessingTime
        };
    }

    private (string matchLevel, List<string> suggestions) DetermineMatchLevel(float similarity, FaceMatchResult? match)
    {
        if (match?.IsMatch == true)
        {
            if (similarity >= 0.7f)
                return ("High Confidence Match", new List<string> { "This is likely the correct dog", "High similarity score indicates strong match" });
            else if (similarity >= 0.5f)
                return ("Good Match", new List<string> { "Good similarity score", "Consider verifying with additional images" });
            else
                return ("Possible Match", new List<string> { "Low similarity score", "Manual verification recommended" });
        }
        else
        {
            if (similarity >= 0.3f)
                return ("Close But No Match", new List<string> { "Similar features detected but below threshold", "Dog may not be in database", "Consider adding this dog to database" });
            else if (similarity >= 0.1f)
                return ("Weak Similarity", new List<string> { "Some similar features detected", "Dog likely not in database", "Check image quality" });
            else
                return ("No Similarity", new List<string> { "Very different from database dogs", "Ensure image shows clear dog face", "Check image quality and lighting" });
        }
    }

    /// <summary>
    /// Gets detailed matching statistics for debugging
    /// </summary>
    public async Task<MatchingStatistics> GetMatchingStatisticsAsync(string imagePath)
    {
        var result = await RecognizeDogEnhancedAsync(imagePath);
        
        return new MatchingStatistics
        {
            TotalDogsInDatabase = (await _databaseManager.LoadAllDogsAsync()).Count,
            SimilarityScore = result.Similarity,
            BestThreshold = result.Threshold,
            ProcessingTime = result.ProcessingTime,
            MatchFound = result.IsMatch,
            AllThresholdResults = result.AllThresholdResults
        };
    }

    // Delegate other methods to the original service
    public async Task<bool> AddDogToDatabaseAsync(string imagePath, string dogName)
    {
        var originalService = new DogFaceRecognitionService(_faceDetector, _featureExtractor, _faceMatcher, _databaseManager);
        return await originalService.AddDogToDatabaseAsync(imagePath, dogName);
    }

    public async Task<int> InitializeDatabaseAsync(string databasePath)
    {
        return await _databaseManager.InitializeDatabaseAsync(databasePath);
    }

    public async Task<(int TotalDogs, List<string> DogNames)> GetDatabaseStatsAsync()
    {
        var dogs = await _databaseManager.LoadAllDogsAsync();
        var dogNames = dogs.Select(d => d.Name).Distinct().OrderBy(n => n).ToList();
        return (dogs.Count, dogNames);
    }

    private SKBitmap? LoadImage(string imagePath)
    {
        try
        {
            using var stream = File.OpenRead(imagePath);
            return SKBitmap.Decode(stream);
        }
        catch
        {
            return null;
        }
    }

    public void Dispose()
    {
        if (!_disposed)
        {
            (_faceDetector as IDisposable)?.Dispose();
            (_featureExtractor as IDisposable)?.Dispose();
            _disposed = true;
        }
    }
}

/// <summary>
/// Enhanced face match result with additional information
/// </summary>
public class EnhancedFaceMatchResult
{
    public float Confidence { get; set; }
    public float Similarity { get; set; }
    public bool IsMatch { get; set; }
    public float Threshold { get; set; }
    public TimeSpan ProcessingTime { get; set; }
    public string MatchLevel { get; set; } = string.Empty;
    public List<string> Suggestions { get; set; } = new();
    public List<FaceMatchResult> AllThresholdResults { get; set; } = new();
    public FaceMatchResult? BestMatch { get; set; }
}

/// <summary>
/// Matching statistics for analysis
/// </summary>
public class MatchingStatistics
{
    public int TotalDogsInDatabase { get; set; }
    public float SimilarityScore { get; set; }
    public float BestThreshold { get; set; }
    public TimeSpan ProcessingTime { get; set; }
    public bool MatchFound { get; set; }
    public List<FaceMatchResult> AllThresholdResults { get; set; } = new();
}
