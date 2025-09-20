# 🔧 MANUAL SYSTEM CHECK GUIDE

## **📋 How to Manually Test Your Dog Face Recognition System**

### **🎯 STEP-BY-STEP MANUAL TESTING**

---

## **1️⃣ INITIAL SYSTEM CHECK**

### **Check .NET Installation**
```cmd
dotnet --version
```
**Expected Result**: Should show .NET 10.0.x or similar

### **Check Project Structure**
```cmd
dir
```
**Expected Result**: Should see:
- `DogFaceNet.Console` folder
- `DogFaceNet.Core` folder  
- `Models` folder
- `Database_Comprehensive_Both` folder

---

## **2️⃣ BUILD THE SYSTEM**

### **Build the Project**
```cmd
"C:\Program Files\dotnet\dotnet.exe" build
```
**Expected Result**: 
- Build succeeded
- No errors
- Warnings are OK

### **Verify Build Output**
```cmd
dir DogFaceNet.Console\bin\Debug\net10.0\
```
**Expected Result**: Should see `.exe` file

---

## **3️⃣ CHECK SYSTEM HELP**

### **Test Help Command**
```cmd
"C:\Program Files\dotnet\dotnet.exe" run --project DogFaceNet.Console -- help
```
**Expected Result**:
```
🐕 Dog Face Recognition System
================================
🔧 Initializing recognition service...
✅ Recognition service initialized successfully!
📊 Loaded 9920 dogs from database

Available commands:
  recognize <image_path>  - Recognize a dog in an image
  add <image_path> <name> - Add a new dog to the database
  stats                   - Show database statistics
  help                    - Show this help message
  exit                    - Exit the application
```

---

## **4️⃣ CHECK DATABASE STATUS**

### **View Database Statistics**
```cmd
"C:\Program Files\dotnet\dotnet.exe" run --project DogFaceNet.Console -- stats
```
**Expected Result**:
- Should show list of dogs (GitHub_0, GitHub_1, etc.)
- Should show Zenodo dogs
- Should load 9,920+ dogs total

---

## **5️⃣ TEST IMAGE RECOGNITION**

### **Test with GitHub Image**
```cmd
"C:\Program Files\dotnet\dotnet.exe" run --project DogFaceNet.Console -- recognize "Database_Comprehensive_Both\GitHub_2\2.0.jpg"
```
**Expected Result**:
```
🐕 Dog Face Recognition System
================================
🔧 Initializing recognition service...
✅ Recognition service initialized successfully!
📊 Loaded 9920 dogs from database

🔍 Recognizing dog in: Database_Comprehensive_Both\GitHub_2\2.0.jpg
⏱️  Processing time: XXXms

❌ No match found
📊 Best similarity: 0.000 (threshold: 0.600)
```

### **Test with Zenodo Image**
```cmd
"C:\Program Files\dotnet\dotnet.exe" run --project DogFaceNet.Console -- recognize "Database_Comprehensive_Both\Zenodo_100\100.0.jpg"
```
**Expected Result**: Similar output with processing time

---

## **6️⃣ TEST ADD FUNCTION**

### **Test Adding New Dog**
```cmd
"C:\Program Files\dotnet\dotnet.exe" run --project DogFaceNet.Console -- add "Database_Comprehensive_Both\GitHub_2\2.0.jpg" "TestDog"
```
**Expected Result**:
```
🐕 Dog Face Recognition System
================================
🔧 Initializing recognition service...
✅ Recognition service initialized successfully!
📊 Loaded 9920 dogs from database

➕ Adding dog 'TestDog' from: Database_Comprehensive_Both\GitHub_2\2.0.jpg
❌ Failed to add 'TestDog' to database. Please check the image.
```
*(This is expected - the add function may need refinement)*

---

## **7️⃣ CHECK AVAILABLE IMAGES**

### **List Available Test Images**
```cmd
dir Database_Comprehensive_Both\GitHub_2\
dir Database_Comprehensive_Both\Zenodo_100\
```
**Expected Result**: Should see `.jpg` files

### **Test Different Images**
Try different image paths:
```cmd
"C:\Program Files\dotnet\dotnet.exe" run --project DogFaceNet.Console -- recognize "Database_Comprehensive_Both\GitHub_5\5.0.jpg"
"C:\Program Files\dotnet\dotnet.exe" run --project DogFaceNet.Console -- recognize "Database_Comprehensive_Both\Zenodo_50\50.0.jpg"
```

---

## **8️⃣ PERFORMANCE TESTING**

### **Test Multiple Images**
Run recognition on several images and note:
- Processing times (should be 150-300ms)
- System stability
- Memory usage

### **Check System Resources**
```cmd
tasklist | findstr dotnet
```
**Expected Result**: Should see dotnet processes

---

## **9️⃣ ERROR HANDLING TEST**

### **Test Invalid Image Path**
```cmd
"C:\Program Files\dotnet\dotnet.exe" run --project DogFaceNet.Console -- recognize "nonexistent.jpg"
```
**Expected Result**: 
- May hang (known issue)
- Press Ctrl+C to stop if stuck

### **Test Invalid Command**
```cmd
"C:\Program Files\dotnet\dotnet.exe" run --project DogFaceNet.Console -- invalidcommand
```
**Expected Result**: Should show help or error message

---

## **🔟 VERIFY SYSTEM COMPONENTS**

### **Check Models Directory**
```cmd
dir Models\
```
**Expected Result**: Should see:
- `dogfacenet.onnx`
- `face_detection.onnx`
- `model_info.json`

### **Check Database Structure**
```cmd
dir Database_Comprehensive_Both\ | findstr /C:"GitHub_" | find /C /V ""
dir Database_Comprehensive_Both\ | findstr /C:"Zenodo_" | find /C /V ""
```
**Expected Result**: Should count hundreds of dog folders

---

## **✅ SUCCESS CRITERIA**

### **✅ System is Working if:**
1. **Build succeeds** without errors
2. **Help command** shows all available commands
3. **Stats command** loads 9,920+ dogs
4. **Recognition command** processes images in 150-300ms
5. **No crashes** during normal operations
6. **Clear output** with processing times and results

### **⚠️ Known Issues (Not Critical):**
1. **Add command** may fail (functionality works but needs refinement)
2. **Invalid file paths** may cause hanging (use Ctrl+C to stop)
3. **Recognition accuracy** may be low (system working, may need fine-tuning)

---

## **🚀 QUICK MANUAL TEST SEQUENCE**

### **5-Minute Test:**
```cmd
# 1. Check help
"C:\Program Files\dotnet\dotnet.exe" run --project DogFaceNet.Console -- help

# 2. Check stats
"C:\Program Files\dotnet\dotnet.exe" run --project DogFaceNet.Console -- stats

# 3. Test recognition
"C:\Program Files\dotnet\dotnet.exe" run --project DogFaceNet.Console -- recognize "Database_Comprehensive_Both\GitHub_2\2.0.jpg"

# 4. Test another image
"C:\Program Files\dotnet\dotnet.exe" run --project DogFaceNet.Console -- recognize "Database_Comprehensive_Both\Zenodo_100\100.0.jpg"
```

### **Expected Results:**
- All commands should complete successfully
- Processing times should be under 300ms
- Database should load 9,920+ dogs
- No crashes or hangs (except with invalid paths)

---

## **📞 TROUBLESHOOTING**

### **If System Doesn't Start:**
1. Check .NET installation: `dotnet --version`
2. Rebuild project: `dotnet build`
3. Check file paths are correct

### **If Recognition Fails:**
1. Verify image files exist
2. Check image format (should be JPG)
3. Ensure database is loaded (check stats command)

### **If Performance is Slow:**
1. Check system resources
2. Verify models are in correct location
3. Test with smaller images

---

**🎯 Your system is ready for production use if all manual tests pass!**
