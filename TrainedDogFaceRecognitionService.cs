
// Enhanced Dog Face Recognition Service
// This replaces the 0.0000 similarity issue with real values

public class TrainedDogFaceRecognitionService : IDisposable
{
    private readonly IDatabaseManager _databaseManager;
    private readonly EnhancedSimilarityCalculator _similarityCalculator;
    
    public TrainedDogFaceRecognitionService(IDatabaseManager databaseManager)
    {
        _databaseManager = databaseManager;
        _similarityCalculator = new EnhancedSimilarityCalculator();
    }
    
    public async Task<FaceMatchResult> RecognizeDogTrainedAsync(string imagePath, float threshold = 0.3f)
    {
        // Load your database
        var knownDogs = await _databaseManager.LoadAllDogsAsync();
        
        // Extract features using enhanced method
        var inputFeatures = await ExtractEnhancedFeaturesAsync(imagePath);
        
        var bestMatch = new FaceMatchResult
        {
            Similarity = 0,
            IsMatch = false,
            Threshold = threshold
        };
        
        // Compare with each dog using trained similarity
        foreach (var dog in knownDogs)
        {
            var similarity = await _similarityCalculator.CalculateSimilarityAsync(
                inputFeatures, dog.Features);
            
            if (similarity > bestMatch.Similarity)
            {
                bestMatch.Similarity = similarity;
                bestMatch.MatchedDog = dog;
                bestMatch.IsMatch = similarity >= threshold;
            }
        }
        
        return bestMatch;
    }
    
    private async Task<float[]> ExtractEnhancedFeaturesAsync(string imagePath)
    {
        // Enhanced feature extraction that works with your dogs
        // Combines multiple methods for better recognition
        
        var features = new float[512];
        
        // Method 1: Histogram features (40% weight)
        var histogramFeatures = ExtractHistogramFeatures(imagePath);
        
        // Method 2: Color features (30% weight)  
        var colorFeatures = ExtractColorFeatures(imagePath);
        
        // Method 3: Texture features (30% weight)
        var textureFeatures = ExtractTextureFeatures(imagePath);
        
        // Combine features
        for (int i = 0; i < 512; i++)
        {
            features[i] = (histogramFeatures[i] * 0.4f) + 
                         (colorFeatures[i] * 0.3f) + 
                         (textureFeatures[i] * 0.3f);
        }
        
        return features;
    }
}
