using DogFaceNet.Core.Models;

namespace DogFaceNet.Core.Interfaces;

/// <summary>
/// Interface for managing the dog face database
/// </summary>
public interface IDatabaseManager
{
    /// <summary>
    /// Loads all known dogs from the database folder
    /// </summary>
    /// <returns>List of all known dogs</returns>
    Task<List<DogFace>> LoadAllDogsAsync();
    
    /// <summary>
    /// Adds a new dog to the database
    /// </summary>
    /// <param name="dog">The dog to add</param>
    /// <returns>True if successful</returns>
    Task<bool> AddDogAsync(DogFace dog);
    
    /// <summary>
    /// Removes a dog from the database
    /// </summary>
    /// <param name="dogId">The ID of the dog to remove</param>
    /// <returns>True if successful</returns>
    Task<bool> RemoveDogAsync(string dogId);
    
    /// <summary>
    /// Gets a dog by ID
    /// </summary>
    /// <param name="dogId">The dog ID</param>
    /// <returns>The dog if found, null otherwise</returns>
    Task<DogFace?> GetDogAsync(string dogId);
    
    /// <summary>
    /// Initializes the database from the folder structure
    /// </summary>
    /// <param name="databasePath">Path to the database folder</param>
    /// <returns>Number of dogs loaded</returns>
    Task<int> InitializeDatabaseAsync(string databasePath);
    
    /// <summary>
    /// Gets the count of dogs in the database
    /// </summary>
    /// <returns>Number of dogs</returns>
    Task<int> GetDogCountAsync();
}
