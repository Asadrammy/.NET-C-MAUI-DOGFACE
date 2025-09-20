using DogFaceNet.Core.Interfaces;
using DogFaceNet.Core.Models;
using SkiaSharp;
using System.Numerics;

namespace DogFaceNet.Core.Services;

/// <summary>
/// Simple direct image comparison service that scans database directly
/// </summary>
public class SimpleDirectComparisonService : IDisposable
{
    private readonly string _databasePath;
    private bool _disposed = false;

    public SimpleDirectComparisonService(string databasePath)
    {
        _databasePath = databasePath ?? throw new ArgumentNullException(nameof(databasePath));
    }

    /// <summary>
    /// Recognizes a dog using direct image comparison
    /// </summary>
    public async Task<SimpleDirectComparisonResult> RecognizeDogDirectAsync(string imagePath, float threshold = 0.3f)
    {
        if (!File.Exists(imagePath))
            throw new FileNotFoundException($"Image not found: {imagePath}");

        var startTime = DateTime.UtcNow;

        try
        {
            // Load input image
            using var inputImage = LoadImage(imagePath);
            if (inputImage == null)
                throw new InvalidOperationException("Could not load input image");

            var matches = new List<SimpleDirectImageMatch>();

            // Scan database directory directly
            var databaseDir = new DirectoryInfo(_databasePath);
            if (!databaseDir.Exists)
            {
                throw new DirectoryNotFoundException($"Database directory not found: {_databasePath}");
            }

            Console.WriteLine($"🔍 Scanning database directory: {_databasePath}");

            // Get all dog directories
            var dogDirectories = databaseDir.GetDirectories().Take(50); // Limit for testing
            int processedCount = 0;

            foreach (var dogDir in dogDirectories)
            {
                try
                {
                    // Get first image from each dog directory
                    var imageFiles = dogDir.GetFiles("*.jpg").Concat(dogDir.GetFiles("*.jpeg"))
                        .Concat(dogDir.GetFiles("*.png")).Concat(dogDir.GetFiles("*.bmp"));
                    
                    var firstImage = imageFiles.FirstOrDefault();
                    if (firstImage != null)
                    {
                        using var dogImage = LoadImage(firstImage.FullName);
                        if (dogImage != null)
                        {
                            var similarity = CalculateDirectSimilarity(inputImage, dogImage);
                            
                            matches.Add(new SimpleDirectImageMatch
                            {
                                DogName = dogDir.Name,
                                ImagePath = firstImage.FullName,
                                Similarity = similarity,
                                ComparisonMethod = "Direct Image Analysis"
                            });
                            
                            processedCount++;
                        }
                    }
                }
                catch (Exception ex)
                {
                    Console.WriteLine($"⚠️  Error processing {dogDir.Name}: {ex.Message}");
                }
            }

            Console.WriteLine($"✅ Processed {processedCount} dog images");

            // Sort by similarity (descending)
            matches = matches.OrderByDescending(m => m.Similarity).ToList();
            var bestMatch = matches.FirstOrDefault();

            return new SimpleDirectComparisonResult
            {
                InputImagePath = imagePath,
                BestMatch = bestMatch,
                AllMatches = matches,
                ProcessingTime = DateTime.UtcNow - startTime,
                Threshold = threshold,
                IsMatch = bestMatch != null ? bestMatch.Similarity >= threshold : false,
                TotalComparisons = matches.Count,
                ComparisonMethod = "Direct Image Analysis (Histogram + Color + Pixel Structure)"
            };
        }
        catch (Exception ex)
        {
            return new SimpleDirectComparisonResult
            {
                InputImagePath = imagePath,
                ProcessingTime = DateTime.UtcNow - startTime,
                Threshold = threshold,
                IsMatch = false,
                Error = ex.Message,
                ComparisonMethod = "Direct Image Analysis (Failed)"
            };
        }
    }

    /// <summary>
    /// Calculates direct similarity between two images
    /// </summary>
    private float CalculateDirectSimilarity(SKBitmap image1, SKBitmap image2)
    {
        // Resize both images to same size for comparison
        const int comparisonSize = 128;
        using var resized1 = ResizeImage(image1, comparisonSize, comparisonSize);
        using var resized2 = ResizeImage(image2, comparisonSize, comparisonSize);

        // Method 1: Histogram similarity (color distribution patterns)
        var histogramSimilarity = CalculateHistogramSimilarity(resized1, resized2);

        // Method 2: Average color similarity
        var colorSimilarity = CalculateColorSimilarity(resized1, resized2);

        // Method 3: Pixel structure similarity
        var structureSimilarity = CalculatePixelStructureSimilarity(resized1, resized2);

        // Combine similarities with weighted average
        var combinedSimilarity = (histogramSimilarity * 0.4f) + 
                                (colorSimilarity * 0.3f) + 
                                (structureSimilarity * 0.3f);

        return Math.Min(1.0f, Math.Max(0.0f, combinedSimilarity));
    }

    /// <summary>
    /// Calculates histogram similarity for color distribution patterns
    /// </summary>
    private float CalculateHistogramSimilarity(SKBitmap image1, SKBitmap image2)
    {
        var histogram1 = CalculateHistogram(image1);
        var histogram2 = CalculateHistogram(image2);

        // Calculate histogram intersection
        float intersection = 0;
        float total = 0;

        for (int i = 0; i < histogram1.Length; i++)
        {
            intersection += Math.Min(histogram1[i], histogram2[i]);
            total += Math.Max(histogram1[i], histogram2[i]);
        }

        return total > 0 ? intersection / total : 0;
    }

    /// <summary>
    /// Calculates color histogram for an image
    /// </summary>
    private float[] CalculateHistogram(SKBitmap image)
    {
        var histogram = new float[256]; // 256 bins for each color channel
        int totalPixels = image.Width * image.Height;

        for (int y = 0; y < image.Height; y++)
        {
            for (int x = 0; x < image.Width; x++)
            {
                var pixel = image.GetPixel(x, y);
                // Use grayscale value for histogram
                var grayscale = (pixel.Red + pixel.Green + pixel.Blue) / 3;
                histogram[grayscale]++;
            }
        }

        // Normalize histogram
        for (int i = 0; i < histogram.Length; i++)
        {
            histogram[i] /= totalPixels;
        }

        return histogram;
    }

    /// <summary>
    /// Calculates average color similarity
    /// </summary>
    private float CalculateColorSimilarity(SKBitmap image1, SKBitmap image2)
    {
        var avgColor1 = CalculateAverageColor(image1);
        var avgColor2 = CalculateAverageColor(image2);

        // Calculate Euclidean distance between average colors
        var distance = Math.Sqrt(
            Math.Pow(avgColor1.Red - avgColor2.Red, 2) +
            Math.Pow(avgColor1.Green - avgColor2.Green, 2) +
            Math.Pow(avgColor1.Blue - avgColor2.Blue, 2)
        );

        // Convert distance to similarity (0-1, higher is more similar)
        var maxDistance = Math.Sqrt(3 * 255 * 255); // Maximum possible distance
        return 1.0f - (float)(distance / maxDistance);
    }

    /// <summary>
    /// Calculates average color of an image
    /// </summary>
    private SKColor CalculateAverageColor(SKBitmap image)
    {
        long totalR = 0, totalG = 0, totalB = 0;
        int pixelCount = image.Width * image.Height;

        for (int y = 0; y < image.Height; y++)
        {
            for (int x = 0; x < image.Width; x++)
            {
                var pixel = image.GetPixel(x, y);
                totalR += pixel.Red;
                totalG += pixel.Green;
                totalB += pixel.Blue;
            }
        }

        return new SKColor(
            (byte)(totalR / pixelCount),
            (byte)(totalG / pixelCount),
            (byte)(totalB / pixelCount)
        );
    }

    /// <summary>
    /// Calculates pixel structure similarity using edge detection
    /// </summary>
    private float CalculatePixelStructureSimilarity(SKBitmap image1, SKBitmap image2)
    {
        var edges1 = CalculateEdges(image1);
        var edges2 = CalculateEdges(image2);

        // Compare edge patterns
        int matchingEdges = 0;
        int totalEdges = 0;

        for (int y = 0; y < edges1.GetLength(0); y++)
        {
            for (int x = 0; x < edges1.GetLength(1); x++)
            {
                if (edges1[y, x] || edges2[y, x])
                {
                    totalEdges++;
                    if (edges1[y, x] == edges2[y, x])
                    {
                        matchingEdges++;
                    }
                }
            }
        }

        return totalEdges > 0 ? (float)matchingEdges / totalEdges : 0;
    }

    /// <summary>
    /// Simple edge detection
    /// </summary>
    private bool[,] CalculateEdges(SKBitmap image)
    {
        var edges = new bool[image.Height, image.Width];
        
        // Convert to grayscale first
        var grayscale = new float[image.Height, image.Width];
        for (int y = 0; y < image.Height; y++)
        {
            for (int x = 0; x < image.Width; x++)
            {
                var pixel = image.GetPixel(x, y);
                grayscale[y, x] = (pixel.Red + pixel.Green + pixel.Blue) / 3.0f;
            }
        }

        // Simple edge detection
        for (int y = 1; y < image.Height - 1; y++)
        {
            for (int x = 1; x < image.Width - 1; x++)
            {
                var gx = -grayscale[y-1, x-1] + grayscale[y-1, x+1]
                        - 2*grayscale[y, x-1] + 2*grayscale[y, x+1]
                        - grayscale[y+1, x-1] + grayscale[y+1, x+1];

                var gy = -grayscale[y-1, x-1] - 2*grayscale[y-1, x] - grayscale[y-1, x+1]
                        + grayscale[y+1, x-1] + 2*grayscale[y+1, x] + grayscale[y+1, x+1];

                var magnitude = Math.Sqrt(gx*gx + gy*gy);
                edges[y, x] = magnitude > 50; // Threshold for edge detection
            }
        }

        return edges;
    }

    /// <summary>
    /// Resizes an image to specified dimensions
    /// </summary>
    private SKBitmap ResizeImage(SKBitmap original, int width, int height)
    {
        var resized = new SKBitmap(width, height);
        original.ScalePixels(resized, SKFilterQuality.High);
        return resized;
    }

    /// <summary>
    /// Loads an image from file path
    /// </summary>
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
            _disposed = true;
        }
    }
}

/// <summary>
/// Result of simple direct image comparison
/// </summary>
public class SimpleDirectComparisonResult
{
    public string InputImagePath { get; set; } = string.Empty;
    public SimpleDirectImageMatch? BestMatch { get; set; }
    public List<SimpleDirectImageMatch> AllMatches { get; set; } = new();
    public TimeSpan ProcessingTime { get; set; }
    public float Threshold { get; set; }
    public bool IsMatch { get; set; }
    public int TotalComparisons { get; set; }
    public string ComparisonMethod { get; set; } = string.Empty;
    public string? Error { get; set; }
}

/// <summary>
/// Individual simple image match result
/// </summary>
public class SimpleDirectImageMatch
{
    public string DogName { get; set; } = string.Empty;
    public float Similarity { get; set; }
    public string ImagePath { get; set; } = string.Empty;
    public string ComparisonMethod { get; set; } = string.Empty;
}
