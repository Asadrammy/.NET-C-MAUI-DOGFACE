using DogFaceNet.Core.Interfaces;
using DogFaceNet.Core.Models;
using Microsoft.ML.OnnxRuntime;
using Microsoft.ML.OnnxRuntime.Tensors;
using SkiaSharp;

namespace DogFaceNet.Core.Services;

/// <summary>
/// Dog face detector using ONNX model for face detection
/// </summary>
public class FaceDetector : IFaceDetector, IDisposable
{
    private readonly InferenceSession _session;
    private readonly string[] _outputNames;
    private bool _disposed = false;

    public FaceDetector(string modelPath)
    {
        if (!File.Exists(modelPath))
            throw new FileNotFoundException($"Face detection model not found at: {modelPath}");

        _session = new InferenceSession(modelPath);
        _outputNames = _session.OutputMetadata.Keys.ToArray();
    }

    public async Task<List<FaceBoundingBox>> DetectFacesAsync(SKBitmap image)
    {
        return await Task.Run(() =>
        {
            var input = PreprocessImage(image);
            var inputs = new List<NamedOnnxValue>
            {
                NamedOnnxValue.CreateFromTensor("input", input)
            };

            using var results = _session.Run(inputs);
            return PostprocessResults(results);
        });
    }

    public async Task<FaceBoundingBox?> DetectPrimaryFaceAsync(SKBitmap image)
    {
        var faces = await DetectFacesAsync(image);
        return faces.OrderByDescending(f => f.Confidence * (f.Width * f.Height)).FirstOrDefault();
    }

    private DenseTensor<float> PreprocessImage(SKBitmap image)
    {
        // Resize to model input size (typically 320x320 or 640x640)
        const int inputSize = 320;
        var resized = new SKBitmap(inputSize, inputSize);
        image.ScalePixels(resized, SKFilterQuality.High);

        // Convert to tensor format (NCHW: batch=1, channels=3, height=320, width=320)
        var tensor = new DenseTensor<float>(new[] { 1, 3, inputSize, inputSize });
        
        for (int y = 0; y < inputSize; y++)
        {
            for (int x = 0; x < inputSize; x++)
            {
                var pixel = resized.GetPixel(x, y);
                // Normalize to [0, 1] range and convert to RGB
                tensor[0, 0, y, x] = pixel.Red / 255.0f;   // R channel
                tensor[0, 1, y, x] = pixel.Green / 255.0f; // G channel
                tensor[0, 2, y, x] = pixel.Blue / 255.0f;  // B channel
            }
        }

        return tensor;
    }

    private List<FaceBoundingBox> PostprocessResults(IDisposableReadOnlyCollection<DisposableNamedOnnxValue> results)
    {
        var faces = new List<FaceBoundingBox>();
        
        // This is a simplified postprocessing - in practice, you'd need to implement
        // proper NMS (Non-Maximum Suppression) and handle the specific model output format
        foreach (var result in results)
        {
            if (result.Name == "output" || result.Name == "detections")
            {
                var tensor = result.AsTensor<float>();
                faces.AddRange(ParseDetectionOutput(tensor));
            }
        }

        return faces;
    }

    private List<FaceBoundingBox> ParseDetectionOutput(Tensor<float> tensor)
    {
        var faces = new List<FaceBoundingBox>();
        
        // Simplified parsing - adjust based on your actual model output format
        // Most detection models output [batch, num_detections, 6] where 6 = [x, y, w, h, confidence, class]
        var dimensions = tensor.Dimensions.ToArray();
        
        if (dimensions.Length >= 3)
        {
            var numDetections = dimensions[1];
            var featureSize = dimensions[2];
            
            for (int i = 0; i < numDetections; i++)
            {
                var confidence = tensor[0, i, 4]; // Confidence score
                
                if (confidence > 0.5f) // Confidence threshold
                {
                    var x = tensor[0, i, 0];
                    var y = tensor[0, i, 1];
                    var w = tensor[0, i, 2];
                    var h = tensor[0, i, 3];
                    
                    faces.Add(new FaceBoundingBox
                    {
                        X = x,
                        Y = y,
                        Width = w,
                        Height = h,
                        Confidence = confidence
                    });
                }
            }
        }

        return faces;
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
