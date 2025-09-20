using DogFaceNet.Core.Interfaces;
using DogFaceNet.Core.Models;
using Microsoft.ML.OnnxRuntime;
using Microsoft.ML.OnnxRuntime.Tensors;
using SkiaSharp;
using System.Numerics;

namespace DogFaceNet.Core.Services;

/// <summary>
/// Feature extractor using DogFaceNet ONNX model for face recognition
/// </summary>
public class FeatureExtractor : IFeatureExtractor, IDisposable
{
    private readonly InferenceSession _session;
    private readonly string[] _outputNames;
    private readonly int _inputSize = 160; // DogFaceNet standard input size
    private bool _disposed = false;

    public FeatureExtractor(string modelPath)
    {
        if (!File.Exists(modelPath))
            throw new FileNotFoundException($"Feature extraction model not found at: {modelPath}");

        _session = new InferenceSession(modelPath);
        _outputNames = _session.OutputMetadata.Keys.ToArray();
    }

    public async Task<Vector<float>> ExtractFeaturesAsync(SKBitmap faceImage)
    {
        return await Task.Run(() =>
        {
            var input = PreprocessFaceImage(faceImage);
            var inputs = new List<NamedOnnxValue>
            {
                NamedOnnxValue.CreateFromTensor("input", input)
            };

            using var results = _session.Run(inputs);
            return PostprocessFeatures(results);
        });
    }

    public async Task<Vector<float>> ExtractFeaturesAsync(SKBitmap image, FaceBoundingBox boundingBox)
    {
        // Crop the face from the image
        var faceImage = CropFaceFromImage(image, boundingBox);
        return await ExtractFeaturesAsync(faceImage);
    }

    private DenseTensor<float> PreprocessFaceImage(SKBitmap faceImage)
    {
        // Resize to model input size (160x160 for DogFaceNet)
        var resized = new SKBitmap(_inputSize, _inputSize);
        faceImage.ScalePixels(resized, SKFilterQuality.High);

        // Convert to tensor format (NCHW: batch=1, channels=3, height=160, width=160)
        var tensor = new DenseTensor<float>(new[] { 1, 3, _inputSize, _inputSize });
        
        for (int y = 0; y < _inputSize; y++)
        {
            for (int x = 0; x < _inputSize; x++)
            {
                var pixel = resized.GetPixel(x, y);
                // Normalize to [-1, 1] range (common for face recognition models)
                tensor[0, 0, y, x] = (pixel.Red / 255.0f) * 2.0f - 1.0f;   // R channel
                tensor[0, 1, y, x] = (pixel.Green / 255.0f) * 2.0f - 1.0f; // G channel
                tensor[0, 2, y, x] = (pixel.Blue / 255.0f) * 2.0f - 1.0f;  // B channel
            }
        }

        return tensor;
    }

    private SKBitmap CropFaceFromImage(SKBitmap image, FaceBoundingBox boundingBox)
    {
        // Ensure bounding box is within image bounds
        var x = Math.Max(0, (int)boundingBox.X);
        var y = Math.Max(0, (int)boundingBox.Y);
        var width = Math.Min(image.Width - x, (int)boundingBox.Width);
        var height = Math.Min(image.Height - y, (int)boundingBox.Height);

        // Create cropped image
        var cropped = new SKBitmap(width, height);
        var sourceRect = new SKRectI(x, y, x + width, y + height);
        var destRect = new SKRectI(0, 0, width, height);
        
        using var canvas = new SKCanvas(cropped);
        canvas.DrawBitmap(image, sourceRect, destRect);

        return cropped;
    }

    private Vector<float> PostprocessFeatures(IDisposableReadOnlyCollection<DisposableNamedOnnxValue> results)
    {
        foreach (var result in results)
        {
            if (result.Name == "output" || result.Name == "features" || result.Name == "embeddings")
            {
                var tensor = result.AsTensor<float>();
                var features = tensor.ToArray();
                
                // Normalize the feature vector (L2 normalization)
                var magnitude = Math.Sqrt(features.Sum(f => f * f));
                if (magnitude > 0)
                {
                    for (int i = 0; i < features.Length; i++)
                    {
                        features[i] = (float)(features[i] / magnitude);
                    }
                }
                
                return new Vector<float>(features);
            }
        }

        throw new InvalidOperationException("No valid output found in model results");
    }

    public void Dispose()
    {
        if (!_disposed)
        {
            _session?.Dispose();
            _disposed = true;
        }
    }
}
