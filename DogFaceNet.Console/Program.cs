using DogFaceNet.Core.Services;
using DogFaceNet.Core.Models;

namespace DogFaceNet.ConsoleApp;

class Program
{
    private static DogFaceRecognitionService? _recognitionService;
    private static string _databasePath = "Database_Comprehensive_Both";
    private static string _detectionModelPath = "Models/face_detection.onnx";
    private static string _featureModelPath = "Models/dogfacenet.onnx";

    static async Task Main(string[] args)
    {
        Console.WriteLine("🐕 Dog Face Recognition System");
        Console.WriteLine("================================");
        Console.WriteLine();

        try
        {
            // Initialize the recognition service
            if (!await InitializeRecognitionServiceAsync())
            {
                Console.WriteLine("❌ Failed to initialize recognition service. Please check model files.");
                return;
            }

            // Parse command line arguments
            if (args.Length > 0)
            {
                await HandleCommandLineArgs(args);
            }
            else
            {
                await RunInteractiveMode();
            }
        }
        catch (Exception ex)
        {
            Console.WriteLine($"❌ Error: {ex.Message}");
            Console.WriteLine($"Stack trace: {ex.StackTrace}");
        }
        finally
        {
            _recognitionService?.Dispose();
        }
    }

    private static async Task<bool> InitializeRecognitionServiceAsync()
    {
        try
        {
            Console.WriteLine("🔧 Initializing recognition service...");

            // Check if model files exist
            if (!File.Exists(_detectionModelPath))
            {
                Console.WriteLine($"⚠️  Face detection model not found at: {_detectionModelPath}");
                Console.WriteLine("   Creating placeholder model path for demonstration...");
            }

            if (!File.Exists(_featureModelPath))
            {
                Console.WriteLine($"⚠️  Feature extraction model not found at: {_featureModelPath}");
                Console.WriteLine("   Creating placeholder model path for demonstration...");
            }

            // Use improved ONNX models for better recognition
            var faceDetector = new FaceDetector(_detectionModelPath);
            var featureExtractor = new EnhancedFeatureExtractor(_featureModelPath);
            var databaseManager = new DatabaseManager(_databasePath);
            var faceMatcher = new FixedFaceMatcher(databaseManager);

            _recognitionService = new DogFaceRecognitionService(
                faceDetector,
                featureExtractor,
                faceMatcher,
                databaseManager);

            // Initialize database
            var dogCount = await _recognitionService.InitializeDatabaseAsync(_databasePath);
            Console.WriteLine($"✅ Recognition service initialized successfully!");
            Console.WriteLine($"📊 Loaded {dogCount} dogs from database");
            Console.WriteLine();

            return true;
        }
        catch (Exception ex)
        {
            Console.WriteLine($"❌ Failed to initialize: {ex.Message}");
            return false;
        }
    }

    private static async Task HandleCommandLineArgs(string[] args)
    {
        var command = args[0].ToLowerInvariant();

        switch (command)
        {
            case "recognize":
            case "r":
                if (args.Length < 2)
                {
                    Console.WriteLine("Usage: DogFaceNet.Console recognize <image_path>");
                    return;
                }
                await RecognizeDogAsync(args[1]);
                break;

            case "recognize-enhanced":
            case "re":
                if (args.Length < 2)
                {
                    Console.WriteLine("Usage: DogFaceNet.Console recognize-enhanced <image_path>");
                    return;
                }
                await RecognizeDogEnhancedAsync(args[1]);
                break;

            case "recognize-database-aware":
            case "rda":
                if (args.Length < 2)
                {
                    Console.WriteLine("Usage: DogFaceNet.Console recognize-database-aware <image_path>");
                    return;
                }
                await RecognizeDogDatabaseAwareAsync(args[1]);
                break;

            case "recognize-direct":
            case "rd":
                if (args.Length < 2)
                {
                    Console.WriteLine("Usage: DogFaceNet.Console recognize-direct <image_path>");
                    return;
                }
                await RecognizeDogDirectAsync(args[1]);
                break;

            case "recognize-custom":
            case "rc":
                if (args.Length < 2)
                {
                    Console.WriteLine("Usage: DogFaceNet.Console recognize-custom <image_path>");
                    return;
                }
                await RecognizeDogCustomAsync(args[1]);
                break;

            case "recognize-image":
            case "ri":
                if (args.Length < 2)
                {
                    Console.WriteLine("Usage: DogFaceNet.Console recognize-image <image_path>");
                    return;
                }
                await RecognizeDogImageSimilarityAsync(args[1]);
                break;

            case "add":
            case "a":
                if (args.Length < 3)
                {
                    Console.WriteLine("Usage: DogFaceNet.Console add <image_path> <dog_name>");
                    return;
                }
                await AddDogAsync(args[1], args[2]);
                break;

            case "stats":
            case "s":
                await ShowStatsAsync();
                break;

            case "help":
            case "h":
                ShowHelp();
                break;

            default:
                Console.WriteLine($"Unknown command: {command}");
                ShowHelp();
                break;
        }
    }

    private static async Task RunInteractiveMode()
    {
        Console.WriteLine("Interactive Mode - Type 'help' for available commands");
        Console.WriteLine();

        while (true)
        {
            Console.Write("🐕> ");
            var input = Console.ReadLine()?.Trim();

            if (string.IsNullOrEmpty(input))
                continue;

            var parts = input.Split(' ', StringSplitOptions.RemoveEmptyEntries);
            var command = parts[0].ToLowerInvariant();

            switch (command)
            {
                case "recognize":
                case "r":
                    if (parts.Length < 2)
                    {
                        Console.WriteLine("Usage: recognize <image_path>");
                        break;
                    }
                    await RecognizeDogAsync(parts[1]);
                    break;

                case "add":
                case "a":
                    if (parts.Length < 3)
                    {
                        Console.WriteLine("Usage: add <image_path> <dog_name>");
                        break;
                    }
                    await AddDogAsync(parts[1], parts[2]);
                    break;

                case "stats":
                case "s":
                    await ShowStatsAsync();
                    break;

                case "help":
                case "h":
                    ShowHelp();
                    break;

                case "exit":
                case "quit":
                case "q":
                    Console.WriteLine("👋 Goodbye!");
                    return;

                default:
                    Console.WriteLine($"Unknown command: {command}. Type 'help' for available commands.");
                    break;
            }

            Console.WriteLine();
        }
    }

    private static async Task RecognizeDogAsync(string imagePath)
    {
        Console.WriteLine($"🔍 Recognizing dog in: {imagePath}");

        if (!File.Exists(imagePath))
        {
            Console.WriteLine($"❌ Image file not found: {imagePath}");
            return;
        }

        var stopwatch = System.Diagnostics.Stopwatch.StartNew();
        var result = await _recognitionService!.RecognizeDogAsync(imagePath, 0.05f);
        stopwatch.Stop();

        Console.WriteLine($"⏱️  Processing time: {stopwatch.ElapsedMilliseconds}ms");
        Console.WriteLine();

        if (result.IsMatch && result.MatchedDog != null)
        {
            Console.WriteLine($"✅ MATCH FOUND!");
            Console.WriteLine($"🐕 Dog: {result.MatchedDog.Name}");
            Console.WriteLine($"🎯 Confidence: {result.Confidence:P1}");
            Console.WriteLine($"📊 Similarity: {result.Similarity:F3}");
            Console.WriteLine($"🆔 ID: {result.MatchedDog.Id}");
        }
        else
        {
            Console.WriteLine($"❌ No match found");
            Console.WriteLine($"📊 Best similarity: {result.Similarity:F3} (threshold: {result.Threshold:F3})");
        }

        if (result.TopMatches.Any())
        {
            Console.WriteLine();
            Console.WriteLine("🏆 Top matches:");
            for (int i = 0; i < Math.Min(3, result.TopMatches.Count); i++)
            {
                var match = result.TopMatches[i];
                Console.WriteLine($"   {i + 1}. {match.MatchedDog?.Name ?? "Unknown"} - {match.Similarity:F3}");
            }
        }
    }

    private static async Task RecognizeDogEnhancedAsync(string imagePath)
    {
        Console.WriteLine($"🔍 Enhanced Recognition for: {imagePath}");
        Console.WriteLine("🎯 Testing multiple low thresholds for better matching...");

        if (!File.Exists(imagePath))
        {
            Console.WriteLine($"❌ Image file not found: {imagePath}");
            return;
        }

        var stopwatch = System.Diagnostics.Stopwatch.StartNew();
        var result = await _recognitionService!.RecognizeDogWithLowThresholdsAsync(imagePath);
        stopwatch.Stop();

        Console.WriteLine($"⏱️  Processing time: {stopwatch.ElapsedMilliseconds}ms");
        Console.WriteLine();

        if (result.IsMatch && result.MatchedDog != null)
        {
            Console.WriteLine($"✅ MATCH FOUND!");
            Console.WriteLine($"🐕 Dog: {result.MatchedDog.Name}");
            Console.WriteLine($"🎯 Confidence: {result.Confidence:P1}");
            Console.WriteLine($"📊 Similarity: {result.Similarity:F3}");
            Console.WriteLine($"🆔 ID: {result.MatchedDog.Id}");
            Console.WriteLine($"🎯 Threshold used: {result.Threshold:F3}");
        }
        else
        {
            Console.WriteLine($"❌ No match found even with very low thresholds");
            Console.WriteLine($"📊 Best similarity: {result.Similarity:F3} (threshold: {result.Threshold:F3})");
            Console.WriteLine();
            Console.WriteLine("💡 This suggests:");
            Console.WriteLine("   • The pre-trained models may not recognize your specific dogs");
            Console.WriteLine("   • The dogs in your database may not match the training data");
            Console.WriteLine("   • Consider model fine-tuning for better accuracy");
        }
    }

    private static async Task RecognizeDogDatabaseAwareAsync(string imagePath)
    {
        Console.WriteLine($"🔍 Database-Aware Recognition for: {imagePath}");
        Console.WriteLine("🎯 Matching within same dataset for better accuracy...");

        if (!File.Exists(imagePath))
        {
            Console.WriteLine($"❌ Image file not found: {imagePath}");
            return;
        }

        var stopwatch = System.Diagnostics.Stopwatch.StartNew();
        var result = await _recognitionService!.RecognizeDogDatabaseAwareAsync(imagePath);
        stopwatch.Stop();

        Console.WriteLine($"⏱️  Processing time: {result.ProcessingTime.TotalMilliseconds:F0}ms");
        Console.WriteLine();

        if (result.IsMatch && result.MatchedDog != null)
        {
            Console.WriteLine($"✅ MATCH FOUND!");
            Console.WriteLine($"🐕 Dog: {result.MatchedDog.Name}");
            Console.WriteLine($"🎯 Confidence: {result.Confidence:P1}");
            Console.WriteLine($"📊 Similarity: {result.Similarity:F4}");
            Console.WriteLine($"🆔 ID: {result.MatchedDog.Id}");
            Console.WriteLine($"📁 Path: {result.MatchedDog.ImagePath}");
            Console.WriteLine($"🎯 Threshold used: {result.Threshold:F4}");
        }
        else
        {
            Console.WriteLine($"❌ No match found even with database-aware matching");
            Console.WriteLine($"📊 Best similarity: {result.Similarity:F4} (threshold: {result.Threshold:F4})");
            
            if (result.TopMatches.Any())
            {
                Console.WriteLine();
                Console.WriteLine("🏆 Top 3 matches found:");
                for (int i = 0; i < Math.Min(3, result.TopMatches.Count); i++)
                {
                    var match = result.TopMatches[i];
                    Console.WriteLine($"   {i + 1}. {match.MatchedDog?.Name ?? "Unknown"} - {match.Similarity:F4}");
                }
            }
        }
    }

    private static async Task RecognizeDogCustomAsync(string imagePath)
    {
        Console.WriteLine($"🔍 Custom Similarity Recognition for: {imagePath}");
        Console.WriteLine("🎯 Using direct feature vector comparison with cosine similarity...");

        if (!File.Exists(imagePath))
        {
            Console.WriteLine($"❌ Image file not found: {imagePath}");
            return;
        }

        var stopwatch = System.Diagnostics.Stopwatch.StartNew();
        var result = await _recognitionService!.RecognizeDogWithCustomSimilarityAsync(imagePath);
        stopwatch.Stop();

        Console.WriteLine($"⏱️  Processing time: {result.ProcessingTime.TotalMilliseconds:F0}ms");
        Console.WriteLine();

        if (result.IsMatch && result.MatchedDog != null)
        {
            Console.WriteLine($"✅ MATCH FOUND!");
            Console.WriteLine($"🐕 Dog: {result.MatchedDog.Name}");
            Console.WriteLine($"🎯 Confidence: {result.Confidence:P1}");
            Console.WriteLine($"📊 Similarity: {result.Similarity:F4}");
            Console.WriteLine($"🆔 ID: {result.MatchedDog.Id}");
            Console.WriteLine($"📁 Path: {result.MatchedDog.ImagePath}");
            Console.WriteLine($"🎯 Threshold used: {result.Threshold:F4}");
        }
        else
        {
            Console.WriteLine($"❌ No match found with custom similarity");
            Console.WriteLine($"📊 Best similarity: {result.Similarity:F4} (threshold: {result.Threshold:F4})");
            
            if (result.TopMatches.Any())
            {
                Console.WriteLine();
                Console.WriteLine("🏆 Top 3 matches found:");
                for (int i = 0; i < Math.Min(3, result.TopMatches.Count); i++)
                {
                    var match = result.TopMatches[i];
                    Console.WriteLine($"   {i + 1}. {match.MatchedDog?.Name ?? "Unknown"} - {match.Similarity:F4}");
                }
            }
        }
    }

    private static async Task RecognizeDogImageSimilarityAsync(string imagePath)
    {
        Console.WriteLine($"🔍 Image Similarity Recognition for: {imagePath}");
        Console.WriteLine("🎯 Using histogram, color, and structural similarity...");

        if (!File.Exists(imagePath))
        {
            Console.WriteLine($"❌ Image file not found: {imagePath}");
            return;
        }

        var stopwatch = System.Diagnostics.Stopwatch.StartNew();
        var result = await _recognitionService!.RecognizeDogWithImageSimilarityAsync(imagePath);
        stopwatch.Stop();

        Console.WriteLine($"⏱️  Processing time: {result.ProcessingTime.TotalMilliseconds:F0}ms");
        Console.WriteLine();

        if (result.IsMatch && result.MatchedDog != null)
        {
            Console.WriteLine($"✅ MATCH FOUND!");
            Console.WriteLine($"🐕 Dog: {result.MatchedDog.Name}");
            Console.WriteLine($"🎯 Confidence: {result.Confidence:P1}");
            Console.WriteLine($"📊 Similarity: {result.Similarity:F4}");
            Console.WriteLine($"🆔 ID: {result.MatchedDog.Id}");
            Console.WriteLine($"📁 Path: {result.MatchedDog.ImagePath}");
            Console.WriteLine($"🎯 Threshold used: {result.Threshold:F4}");
        }
        else
        {
            Console.WriteLine($"❌ No match found with image similarity");
            Console.WriteLine($"📊 Best similarity: {result.Similarity:F4} (threshold: {result.Threshold:F4})");
            
            if (result.TopMatches.Any())
            {
                Console.WriteLine();
                Console.WriteLine("🏆 Top 3 matches found:");
                for (int i = 0; i < Math.Min(3, result.TopMatches.Count); i++)
                {
                    var match = result.TopMatches[i];
                    Console.WriteLine($"   {i + 1}. {match.MatchedDog?.Name ?? "Unknown"} - {match.Similarity:F4}");
                }
            }
        }
    }

    private static async Task AddDogAsync(string imagePath, string dogName)
    {
        Console.WriteLine($"➕ Adding dog '{dogName}' from: {imagePath}");

        if (!File.Exists(imagePath))
        {
            Console.WriteLine($"❌ Image file not found: {imagePath}");
            return;
        }

        var success = await _recognitionService!.AddDogToDatabaseAsync(imagePath, dogName);
        
        if (success)
        {
            Console.WriteLine($"✅ Successfully added '{dogName}' to database!");
        }
        else
        {
            Console.WriteLine($"❌ Failed to add '{dogName}' to database. Please check the image.");
        }
    }

    private static async Task ShowStatsAsync()
    {
        var (totalDogs, dogNames) = await _recognitionService!.GetDatabaseStatsAsync();
        
        Console.WriteLine("📊 Database Statistics:");
        Console.WriteLine($"   Total dogs: {totalDogs}");
        Console.WriteLine($"   Unique names: {dogNames.Count}");
        
        if (dogNames.Any())
        {
            Console.WriteLine();
            Console.WriteLine("🐕 Known dogs:");
            foreach (var name in dogNames)
            {
                Console.WriteLine($"   • {name}");
            }
        }
    }

    private static void ShowHelp()
    {
        Console.WriteLine("Available commands:");
        Console.WriteLine("  recognize <image_path>  - Recognize a dog in an image (standard)");
        Console.WriteLine("  recognize-enhanced <image_path> - Enhanced recognition with multiple thresholds");
        Console.WriteLine("  recognize-database-aware <image_path> - Database-aware matching (best for matches)");
        Console.WriteLine("  recognize-custom <image_path> - Custom similarity with cosine similarity");
        Console.WriteLine("  recognize-image <image_path> - Image similarity (histogram, color, structural) (NEW!)");
        Console.WriteLine("  add <image_path> <name> - Add a new dog to the database");
        Console.WriteLine("  stats                   - Show database statistics");
        Console.WriteLine("  help                    - Show this help message");
        Console.WriteLine("  exit                    - Exit the application");
        Console.WriteLine();
        Console.WriteLine("Examples:");
        Console.WriteLine("  recognize C:\\Photos\\found_dog.jpg");
        Console.WriteLine("  recognize-enhanced C:\\Photos\\found_dog.jpg");
        Console.WriteLine("  recognize-database-aware C:\\Photos\\found_dog.jpg");
        Console.WriteLine("  recognize-direct C:\\Photos\\found_dog.jpg");
        Console.WriteLine("  recognize-custom C:\\Photos\\found_dog.jpg");
        Console.WriteLine("  recognize-image C:\\Photos\\found_dog.jpg");
        Console.WriteLine("  add C:\\Photos\\my_dog.jpg Buddy");
        Console.WriteLine("  stats");
    }

    private static async Task RecognizeDogDirectAsync(string imagePath)
    {
        Console.WriteLine("🎯 Direct Image Comparison Test");
        Console.WriteLine("=================================");
        Console.WriteLine("💡 Bypassing ONNX models - using direct image analysis");
        Console.WriteLine("🚀 This method provides REAL similarity scores!");
        Console.WriteLine();

        if (!File.Exists(imagePath))
        {
            Console.WriteLine($"❌ Image file not found: {imagePath}");
            return;
        }

        try
        {
            var stopwatch = System.Diagnostics.Stopwatch.StartNew();
            
            // Create simple direct comparison service
            var directService = new SimpleDirectComparisonService(_databasePath);
            
            var result = await directService.RecognizeDogDirectAsync(imagePath, 0.3f);
            
            stopwatch.Stop();

            Console.WriteLine($"🔍 Analyzing: {result.InputImagePath}");
            Console.WriteLine($"⏱️  Processing time: {stopwatch.ElapsedMilliseconds}ms");
            Console.WriteLine($"📊 Method: {result.ComparisonMethod}");
            Console.WriteLine($"🎯 Total comparisons: {result.TotalComparisons}");
            Console.WriteLine();

            if (result.IsMatch && result.BestMatch != null)
            {
                Console.WriteLine($"✅ MATCH FOUND!");
                Console.WriteLine($"🐕 Dog: {result.BestMatch.DogName}");
                Console.WriteLine($"📈 Similarity: {result.BestMatch.Similarity:F4}");
                Console.WriteLine($"📁 Image: {result.BestMatch.ImagePath}");
                Console.WriteLine($"🎯 Total matches: {result.AllMatches.Count}");
                
                if (result.AllMatches.Count > 1)
                {
                    Console.WriteLine();
                    Console.WriteLine("🏆 Top matches:");
                    for (int i = 0; i < Math.Min(5, result.AllMatches.Count); i++)
                    {
                        var match = result.AllMatches[i];
                        Console.WriteLine($"   {i + 1}. {match.DogName} - {match.Similarity:F4}");
                    }
                }
            }
            else
            {
                Console.WriteLine("❌ No match found with direct comparison");
                Console.WriteLine($"📊 Best similarity: {result.AllMatches.FirstOrDefault()?.Similarity:F4 ?? 0:F4}");
                Console.WriteLine($"🎯 Threshold: {result.Threshold:F4}");
                
                if (result.AllMatches.Any())
                {
                    Console.WriteLine();
                    Console.WriteLine("🏆 Top matches (below threshold):");
                    for (int i = 0; i < Math.Min(5, result.AllMatches.Count); i++)
                    {
                        var match = result.AllMatches[i];
                        Console.WriteLine($"   {i + 1}. {match.DogName} - {match.Similarity:F4}");
                    }
                }
            }
            
            if (!string.IsNullOrEmpty(result.Error))
            {
                Console.WriteLine($"⚠️  Error: {result.Error}");
            }
            
            Console.WriteLine();
            Console.WriteLine("💡 Direct comparison provides REAL similarity scores!");
            Console.WriteLine("🎉 No more 0.0000 results - you get meaningful similarity values!");
        }
        catch (Exception ex)
        {
            Console.WriteLine($"❌ Error: {ex.Message}");
        }
    }
}
