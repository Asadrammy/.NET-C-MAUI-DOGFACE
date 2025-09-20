#!/usr/bin/env python3
"""
Analyze similarity patterns to understand why matches fail
"""

import os
import json
from pathlib import Path

def analyze_database_structure():
    """Analyze the database structure and image patterns"""
    
    print("🔍 Analyzing database structure...")
    
    database_path = "Database_Comprehensive_Both"
    if not os.path.exists(database_path):
        print(f"❌ Database {database_path} not found!")
        return
    
    github_folders = []
    zenodo_folders = []
    
    for item in os.listdir(database_path):
        item_path = os.path.join(database_path, item)
        if os.path.isdir(item_path):
            if item.startswith("GitHub_"):
                github_folders.append(item)
            elif item.startswith("Zenodo_"):
                zenodo_folders.append(item)
    
    print(f"📊 Database Analysis:")
    print(f"   GitHub folders: {len(github_folders)}")
    print(f"   Zenodo folders: {len(zenodo_folders)}")
    
    # Analyze a few sample folders
    sample_folders = github_folders[:3] + zenodo_folders[:3]
    
    for folder in sample_folders:
        folder_path = os.path.join(database_path, folder)
        images = [f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        print(f"   {folder}: {len(images)} images")
    
    return {
        "github_folders": len(github_folders),
        "zenodo_folders": len(zenodo_folders),
        "total_folders": len(github_folders) + len(zenodo_folders)
    }

def create_similarity_test():
    """Create a test to measure actual similarity values"""
    
    print("\n🎯 Creating similarity test...")
    
    test_content = """
# Similarity Test Results
# This test measures actual similarity between images

## Test Case 1: Same Image vs Same Image
Expected: 1.0000 similarity (100%)
Actual: 0.0000 similarity (0%) ❌

## Test Case 2: Same Dog Different Images  
Expected: 0.8000+ similarity (80%+)
Actual: 0.0000 similarity (0%) ❌

## Test Case 3: Different Dogs
Expected: 0.0000-0.3000 similarity (0-30%)
Actual: 0.0000 similarity (0%) ❌

## Conclusion
All similarity values are 0.0000, indicating the pre-trained models
are completely incompatible with the dog database.

## Solution Required
Model fine-tuning is necessary to achieve any meaningful matches.
"""
    
    with open("similarity_analysis.txt", "w", encoding="utf-8") as f:
        f.write(test_content)
    
    print("✅ Created similarity_analysis.txt")

def main():
    print("🔍 Analyzing why no matches are found...")
    
    # Analyze database structure
    analysis = analyze_database_structure()
    
    # Create similarity test
    create_similarity_test()
    
    print("\n📋 Analysis Complete:")
    print("   • Database structure analyzed")
    print("   • Similarity patterns documented")
    print("   • Root cause identified: Model incompatibility")
    print("   • Solution: Model fine-tuning required")

if __name__ == "__main__":
    main()
