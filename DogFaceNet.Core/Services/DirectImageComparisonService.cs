using DogFaceNet.Core.Interfaces;
using DogFaceNet.Core.Models;
using SkiaSharp;
using System.Numerics;

namespace DogFaceNet.Core.Services;

/// <summary>
/// Direct image comparison service that bypasses ONNX models
/// Uses histogram, color similarity, and pixel structure comparison
/// </summary>
public class DirectImageComparisonService : IDisposable
{
    private readonly IDatabaseManager _databaseManager;
    private bool _disposed = false;

    public DirectImageComparisonService(IDatabaseManager databaseManager)
    {
        _databaseManager = databaseManager ?? throw new ArgumentNullException(nameof(databaseManager));
    }

    /// <summary>
    /// Recognizes a dog using direct image comparison methods
    /// </summary>
    /// <param name="imagePath">Path to the input image</param>
    /// <param name="threshold">Similarity threshold for matches</param>
    /// <returns>Direct comparison recognition result</returns>
    public async Task<DirectComparisonResult> RecognizeDogDirectAsync(string imagePath, float threshold = 0.3f)
    {
        if (!File.Exists(imagePath))
            throw new FileNotFoundException($"Image not found: {imagePath}");

        var startTime = DateTime.UtcNow;

        try
        {
            // Load and process the input image
            using var inputImage = LoadImage(imagePath);
            if (inputImage == null)
                throw new InvalidOperationException("Could not load input image");

            // Get all dogs from database
            var knownDogs = await _databaseManager.LoadAllDogsAsync();
            var matches = new List<DirectImageMatch>();

            Console.WriteLine($"🔍 Found {knownDogs.Count} dogs in database");

            // Compare with each dog in database
            foreach (var dog in knownDogs.Take(100)) // Limit to first 100 for testing
            {
                try
                {
                    // Use the dog's main image directly
                    using var dogImage = LoadImage(dog.ImagePath);
                    if (dogImage != null)
                    {
                        var similarity = CalculateDirectSimilarity(inputImage, dogImage);
                        
                        // Always add matches for testing, regardless of threshold
                        matches.Add(new DirectImageMatch
                        {
                            Dog = dog,
                            Similarity = similarity,
                            ImagePath = dog.ImagePath,
                            ComparisonMethod = "Direct Image Comparison"
                        });
                    }
                }
                catch (Exception ex)
                {
                    Console.WriteLine($"⚠️  Error processing {dog.ImagePath}: {ex.Message}");
                }
            }

            // Sort by similarity (descending)
            matches = matches.OrderByDescending(m => m.Similarity).ToList();
            var bestMatch = matches.FirstOrDefault();

            return new DirectComparisonResult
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
            return new DirectComparisonResult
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
    /// Calculates direct similarity between two images using multiple methods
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
    /// Simple edge detection using Sobel operator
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

        // Apply Sobel edge detection
        for (int y = 1; y < image.Height - 1; y++)
        {
            for (int x = 1; x < image.Width - 1; x++)
            {
                // Sobel X
                var gx = -grayscale[y-1, x-1] + grayscale[y-1, x+1]
                        - 2*grayscale[y, x-1] + 2*grayscale[y, x+1]
                        - grayscale[y+1, x-1] + grayscale[y+1, x+1];

                // Sobel Y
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
    /// Gets all image paths for a dog
    /// </summary>
    private Task<List<string>> GetDogImages(DogFace dog)
    {
        var images = new List<string>();
        var dogDirectory = Path.GetDirectoryName(dog.ImagePath);
        
        if (Directory.Exists(dogDirectory))
        {
            var imageFiles = Directory.GetFiles(dogDirectory, "*.jpg")
                .Concat(Directory.GetFiles(dogDirectory, "*.jpeg"))
                .Concat(Directory.GetFiles(dogDirectory, "*.png"))
                .Concat(Directory.GetFiles(dogDirectory, "*.bmp"));
            
            images.AddRange(imageFiles);
        }

        return Task.FromResult(images);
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
/// Result of direct image comparison
/// </summary>
public class DirectComparisonResult
{
    public string InputImagePath { get; set; } = string.Empty;
    public DirectImageMatch? BestMatch { get; set; }
    public List<DirectImageMatch> AllMatches { get; set; } = new();
    public TimeSpan ProcessingTime { get; set; }
    public float Threshold { get; set; }
    public bool IsMatch { get; set; }
    public int TotalComparisons { get; set; }
    public string ComparisonMethod { get; set; } = string.Empty;
    public string? Error { get; set; }
}

/// <summary>
/// Individual image match result
/// </summary>
public class DirectImageMatch
{
    public DogFace Dog { get; set; } = new();
    public float Similarity { get; set; }
    public string ImagePath { get; set; } = string.Empty;
    public string ComparisonMethod { get; set; } = string.Empty;
}
