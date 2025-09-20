using DogFaceNet.Core.Interfaces;
using DogFaceNet.Core.Models;
using System.Numerics;
using System.Text.Json;

namespace DogFaceNet.Core.Services;

/// <summary>
/// Manages the dog face database using folder-based storage
/// </summary>
public class DatabaseManager : IDatabaseManager
{
    private readonly string _databasePath;
    private readonly string _metadataFile;
    private readonly Dictionary<string, DogFace> _dogs;
    private readonly object _lock = new();

    public DatabaseManager(string databasePath)
    {
        _databasePath = databasePath ?? throw new ArgumentNullException(nameof(databasePath));
        _metadataFile = Path.Combine(_databasePath, "dogs_metadata.json");
        _dogs = new Dictionary<string, DogFace>();
        
        EnsureDatabaseDirectoryExists();
    }

    public async Task<List<DogFace>> LoadAllDogsAsync()
    {
        return await Task.Run(() =>
        {
            lock (_lock)
            {
                return _dogs.Values.ToList();
            }
        });
    }

    public async Task<bool> AddDogAsync(DogFace dog)
    {
        if (dog == null) return false;
        if (string.IsNullOrEmpty(dog.Id)) return false;

        return await Task.Run(() =>
        {
            lock (_lock)
            {
                try
                {
                    _dogs[dog.Id] = dog;
                    SaveMetadata();
                    return true;
                }
                catch
                {
                    return false;
                }
            }
        });
    }

    public async Task<bool> RemoveDogAsync(string dogId)
    {
        if (string.IsNullOrEmpty(dogId)) return false;

        return await Task.Run(() =>
        {
            lock (_lock)
            {
                try
                {
                    if (_dogs.Remove(dogId))
                    {
                        SaveMetadata();
                        return true;
                    }
                    return false;
                }
                catch
                {
                    return false;
                }
            }
        });
    }

    public async Task<DogFace?> GetDogAsync(string dogId)
    {
        if (string.IsNullOrEmpty(dogId)) return null;

        return await Task.Run(() =>
        {
            lock (_lock)
            {
                _dogs.TryGetValue(dogId, out var dog);
                return dog;
            }
        });
    }

    public async Task<int> InitializeDatabaseAsync(string databasePath)
    {
        return await Task.Run(() =>
        {
            lock (_lock)
            {
                _dogs.Clear();
                LoadMetadata();
                
                // Also scan for image files in subdirectories
                if (Directory.Exists(databasePath))
                {
                    var imageExtensions = new[] { ".jpg", ".jpeg", ".png", ".bmp", ".webp" };
                    var directories = Directory.GetDirectories(databasePath);
                    
                    foreach (var dir in directories)
                    {
                        var dogName = Path.GetFileName(dir);
                        var images = Directory.GetFiles(dir)
                            .Where(f => imageExtensions.Contains(Path.GetExtension(f).ToLowerInvariant()))
                            .ToList();
                        
                        foreach (var imagePath in images)
                        {
                            var fileName = Path.GetFileNameWithoutExtension(imagePath);
                            var dogId = $"{dogName}_{fileName}";
                            
                            if (!_dogs.ContainsKey(dogId))
                            {
                                var dog = new DogFace
                                {
                                    Id = dogId,
                                    Name = dogName,
                                    ImagePath = imagePath,
                                    Features = Vector<float>.Zero, // Will be populated when features are extracted
                                    CreatedAt = File.GetCreationTimeUtc(imagePath)
                                };
                                _dogs[dogId] = dog;
                            }
                        }
                    }
                    
                    SaveMetadata();
                }
                
                return _dogs.Count;
            }
        });
    }

    public async Task<int> GetDogCountAsync()
    {
        return await Task.Run(() =>
        {
            lock (_lock)
            {
                return _dogs.Count;
            }
        });
    }

    private void EnsureDatabaseDirectoryExists()
    {
        if (!Directory.Exists(_databasePath))
        {
            Directory.CreateDirectory(_databasePath);
        }
    }

    private void LoadMetadata()
    {
        try
        {
            if (File.Exists(_metadataFile))
            {
                var json = File.ReadAllText(_metadataFile);
                var dogs = JsonSerializer.Deserialize<List<DogFace>>(json);
                
                if (dogs != null)
                {
                    foreach (var dog in dogs)
                    {
                        // Verify the image file still exists
                        if (File.Exists(dog.ImagePath))
                        {
                            _dogs[dog.Id] = dog;
                        }
                    }
                }
            }
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Warning: Could not load metadata: {ex.Message}");
        }
    }

    private void SaveMetadata()
    {
        try
        {
            var dogs = _dogs.Values.ToList();
            var json = JsonSerializer.Serialize(dogs, new JsonSerializerOptions 
            { 
                WriteIndented = true,
                PropertyNamingPolicy = JsonNamingPolicy.CamelCase
            });
            
            File.WriteAllText(_metadataFile, json);
        }
        catch (Exception ex)
        {
            Console.WriteLine($"Warning: Could not save metadata: {ex.Message}");
        }
    }

    /// <summary>
    /// Helper method to create a dog entry from an image file
    /// </summary>
    public async Task<DogFace?> CreateDogFromImageAsync(string imagePath, string dogName, Vector<float> features)
    {
        if (!File.Exists(imagePath)) return null;

        var fileName = Path.GetFileNameWithoutExtension(imagePath);
        var dogId = $"{dogName}_{fileName}_{DateTime.UtcNow:yyyyMMdd_HHmmss}";
        
        var dog = new DogFace
        {
            Id = dogId,
            Name = dogName,
            ImagePath = imagePath,
            Features = features,
            CreatedAt = DateTime.UtcNow
        };

        var success = await AddDogAsync(dog);
        return success ? dog : null;
    }

    /// <summary>
    /// Updates the features for an existing dog
    /// </summary>
    public async Task<bool> UpdateDogFeaturesAsync(string dogId, Vector<float> features)
    {
        return await Task.Run(() =>
        {
            lock (_lock)
            {
                if (_dogs.TryGetValue(dogId, out var dog))
                {
                    dog.Features = features;
                    SaveMetadata();
                    return true;
                }
                return false;
            }
        });
    }
}
