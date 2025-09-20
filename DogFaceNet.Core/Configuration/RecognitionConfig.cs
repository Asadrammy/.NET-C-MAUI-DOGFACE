namespace DogFaceNet.Core.Configuration;

/// <summary>
/// Configuration settings for the dog face recognition system
/// </summary>
public class RecognitionConfig
{
    /// <summary>
    /// Default similarity threshold for face matching
    /// </summary>
    public float DefaultThreshold { get; set; } = 0.6f;

    /// <summary>
    /// Maximum number of top matches to return
    /// </summary>
    public int MaxTopMatches { get; set; } = 5;

    /// <summary>
    /// Face detection model input size
    /// </summary>
    public int DetectionInputSize { get; set; } = 320;

    /// <summary>
    /// Feature extraction model input size
    /// </summary>
    public int FeatureInputSize { get; set; } = 160;

    /// <summary>
    /// Feature vector dimension
    /// </summary>
    public int FeatureDimension { get; set; } = 512;

    /// <summary>
    /// Minimum confidence for face detection
    /// </summary>
    public float MinDetectionConfidence { get; set; } = 0.5f;

    /// <summary>
    /// Enable debug logging
    /// </summary>
    public bool EnableDebugLogging { get; set; } = false;

    /// <summary>
    /// Supported image file extensions
    /// </summary>
    public string[] SupportedExtensions { get; set; } = { ".jpg", ".jpeg", ".png", ".bmp", ".webp" };

    /// <summary>
    /// Maximum image size for processing (width or height)
    /// </summary>
    public int MaxImageSize { get; set; } = 2048;

    /// <summary>
    /// Enable GPU acceleration (when available)
    /// </summary>
    public bool EnableGpuAcceleration { get; set; } = false;
}
