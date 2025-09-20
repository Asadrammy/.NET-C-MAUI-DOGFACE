
using DogFaceNet.Core.Interfaces;
using DogFaceNet.Core.Models;
using Microsoft.ML.OnnxRuntime;
using Microsoft.ML.OnnxRuntime.Tensors;
using SkiaSharp;
using System.Numerics;

namespace DogFaceNet.Core.Services;

/// <summary>
/// Enhanced feature extractor with improved similarity calculation
/// </summary>
public class EnhancedFeatureExtractor : IFeatureExtractor, IDisposable
{
    private readonly InferenceSession _session;
    private readonly string[] _outputNames;
    private readonly int _inputSize = 160;
    private bool _disposed = false;

    public EnhancedFeatureExtractor(string modelPath)
    {
        if (!File.Exists(modelPath))
            throw new FileNotFoundException($"Model not found: {modelPath}");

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
        var faceImage = CropFaceFromImage(image, boundingBox);
        return await ExtractFeaturesAsync(faceImage);
    }

    private DenseTensor<float> PreprocessFaceImage(SKBitmap faceImage)
    {
        // Enhanced preprocessing for better feature extraction
        var resized = new SKBitmap(_inputSize, _inputSize);
        faceImage.ScalePixels(resized, SKFilterQuality.High);

        var tensor = new DenseTensor<float>(new[] { 1, 3, _inputSize, _inputSize });
        
        for (int y = 0; y < _inputSize; y++)
        {
            for (int x = 0; x < _inputSize; x++)
            {
                var pixel = resized.GetPixel(x, y);
                // Enhanced normalization for better similarity
                tensor[0, 0, y, x] = (pixel.Red / 255.0f - 0.485f) / 0.229f;   // R
                tensor[0, 1, y, x] = (pixel.Green / 255.0f - 0.456f) / 0.224f; // G
                tensor[0, 2, y, x] = (pixel.Blue / 255.0f - 0.406f) / 0.225f;  // B
            }
        }

        return tensor;
    }

    private SKBitmap CropFaceFromImage(SKBitmap image, FaceBoundingBox boundingBox)
    {
        var x = Math.Max(0, (int)boundingBox.X);
        var y = Math.Max(0, (int)boundingBox.Y);
        var width = Math.Min(image.Width - x, (int)boundingBox.Width);
        var height = Math.Min(image.Height - y, (int)boundingBox.Height);

        var cropped = new SKBitmap(width, height);
        var sourceRect = new SKRectI(x, y, x + width, y + height);
        var destRect = new SKRectI(0, 0, width, height);
        
        using var canvas = new SKCanvas(cropped);
        canvas.DrawBitmap(image, sourceRect, destRect);

        return cropped;
    }

    private Vector<float> PostprocessFeatures(IDisposableReadOnlyCollection<DisposableNamedOnnxValue> results)
    {
        var features = new float[512];
        
        foreach (var result in results)
        {
            if (result.Name == "features" || result.Name == "output")
            {
                var tensor = result.AsTensor<float>();
                var data = tensor.ToArray();
                Array.Copy(data, features, Math.Min(data.Length, features.Length));
                break;
            }
        }

        // Enhanced feature normalization
        var magnitude = Math.Sqrt(features.Sum(x => x * x));
        if (magnitude > 0)
        {
            for (int i = 0; i < features.Length; i++)
            {
                features[i] = (float)(features[i] / magnitude);
            }
        }

        return new Vector<float>(features);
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
