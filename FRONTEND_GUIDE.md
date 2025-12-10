# 🚀 How to Run the Frontend and Backend

## ✅ Complete Setup Guide

### **Prerequisites**

Before starting, make sure you have:
- **Python 3.9+** installed
- **Node.js 16+** and npm installed
- Git (optional, for version control)

---

## 📋 **Step-by-Step Instructions**

### **Step 1: Setup Backend (Flask API)**

#### 1.1 Navigate to project root
```bash
cd "c:\Users\DELL\OneDrive\Desktop\New folder (6)\ai-resume-screener"
```

#### 1.2 Create Python virtual environment
```bash
python -m venv venv
```

#### 1.3 Activate virtual environment
```bash
# Windows:
venv\Scripts\activate

# You should see (venv) in your terminal
```

#### 1.4 Install Python dependencies
```bash
pip install --upgrade pip
pip install flask flask-cors numpy pandas scikit-learn transformers torch sentence-transformers lightgbm xgboost loguru python-dotenv PyPDF2 pdfplumber
```

**Note:** This installs only the essential packages needed for the API.

#### 1.5 Create .env file (optional)
```bash
# Copy the example
copy .env.example .env
```

Edit `.env` if needed (defaults work fine for local testing):
```env
FLASK_PORT=5001
FLASK_DEBUG=1
MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2
```

---

### **Step 2: Setup Frontend (React)**

#### 2.1 Navigate to frontend directory
```bash
cd frontend
```

#### 2.2 Install Node.js dependencies
```bash
npm install
```

This will install:
- React and React DOM
- Axios (for API calls)
- React Dropzone (for file uploads)
- React Icons (for UI icons)

**Wait for installation to complete** (may take 2-3 minutes)

---

### **Step 3: Start the Backend**

#### 3.1 Open a new terminal/command prompt

#### 3.2 Navigate to project root
```bash
cd "c:\Users\DELL\OneDrive\Desktop\New folder (6)\ai-resume-screener"
```

#### 3.3 Activate virtual environment
```bash
venv\Scripts\activate
```

#### 3.4 Start Flask API
```bash
python api/app.py
```

You should see:
```
INFO     Loaded model: sentence-transformers/all-MiniLM-L6-v2
 * Running on http://0.0.0.0:5001
 * Restarting with stat
```

✅ **Backend is now running on http://localhost:5001**

**Keep this terminal open!**

---

### **Step 4: Start the Frontend**

#### 4.1 Open a NEW terminal/command prompt (separate from backend)

#### 4.2 Navigate to frontend directory
```bash
cd "c:\Users\DELL\OneDrive\Desktop\New folder (6)\ai-resume-screener\frontend"
```

#### 4.3 Start React development server
```bash
npm start
```

You should see:
```
Compiled successfully!

You can now view resume-screener-frontend in the browser.

  Local:            http://localhost:3000
  On Your Network:  http://192.168.x.x:3000
```

✅ **Frontend is now running on http://localhost:3000**

**Your browser should automatically open!**

---

## 🎉 **Access the Application**

Once both servers are running:

1. **Open your browser** to: **http://localhost:3000**

2. You'll see the Resume Screener interface with two tabs:
   - **Single Resume**: Upload one resume at a time
   - **Batch Screening**: Upload multiple resumes

3. **Test it:**
   - Click "Single Resume" tab
   - Drag & drop a PDF or TXT resume file
   - Enter a job description
   - Click "Screen Resume"
   - See the results!

---

## 🔧 **Quick Test Without Files**

If you don't have a resume file ready:

### Create a test resume (test_resume.txt):
```
John Doe
Senior Python Developer

EXPERIENCE:
- 5 years experience in Python development
- Built machine learning models using TensorFlow and PyTorch
- Deployed production ML systems
- Strong background in data science and analytics

SKILLS:
Python, TensorFlow, PyTorch, scikit-learn, pandas, SQL, Docker, AWS
```

### Use this job description:
```
Looking for a Senior Python Developer with 5+ years of experience.
Must have strong skills in machine learning, TensorFlow, and PyTorch.
Experience with production ML deployment is required.
Data science background is a plus.
```

---

## 🛠️ **Troubleshooting**

### **Issue 1: Backend won't start**

**Error:** `ModuleNotFoundError: No module named 'flask'`

**Solution:**
```bash
# Make sure virtual environment is activated
venv\Scripts\activate

# Reinstall dependencies
pip install flask flask-cors transformers torch sentence-transformers
```

---

### **Issue 2: Frontend won't start**

**Error:** `'react-scripts' is not recognized`

**Solution:**
```bash
# Delete node_modules and reinstall
cd frontend
rmdir /s /q node_modules
npm install
npm start
```

---

### **Issue 3: API calls fail from frontend**

**Error in browser console:** `Network Error` or `Failed to fetch`

**Solution:**
1. Make sure backend is running on port 5001
2. Check if you can access: http://localhost:5001/health
3. Restart both servers

---

### **Issue 4: Port already in use**

**Error:** `Address already in use: 5001` or `Port 3000 is already in use`

**Solution for Backend:**
```bash
# Change port in .env
FLASK_PORT=5002
```

**Solution for Frontend:**
```bash
# Set port before starting
set PORT=3001
npm start
```

---

### **Issue 5: Model download is slow**

The first time you run the backend, it will download the transformer model (~80MB). This is normal and only happens once.

**Wait time:** 2-5 minutes depending on internet speed

**Cache location:** `~/.cache/torch/sentence_transformers/`

---

## 📱 **Terminal Layout**

You should have **TWO terminals running**:

### Terminal 1 (Backend):
```
(venv) C:\...\ai-resume-screener> python api/app.py
INFO     Loaded model: sentence-transformers/all-MiniLM-L6-v2
 * Running on http://0.0.0.0:5001
```

### Terminal 2 (Frontend):
```
C:\...\frontend> npm start
Compiled successfully!
Local:            http://localhost:3000
```

---

## ⚡ **Quick Commands Cheat Sheet**

### Start Backend:
```bash
cd "c:\Users\DELL\OneDrive\Desktop\New folder (6)\ai-resume-screener"
venv\Scripts\activate
python api/app.py
```

### Start Frontend:
```bash
cd "c:\Users\DELL\OneDrive\Desktop\New folder (6)\ai-resume-screener\frontend"
npm start
```

### Stop Servers:
- Press `Ctrl+C` in each terminal

---

## 🎨 **What You'll See**

### Frontend Interface:
- **Modern gradient UI** with purple/blue theme
- **Drag & drop file upload** area
- **Real-time processing** with loading spinner
- **Beautiful results display** with:
  - Match score percentage
  - Confidence level (High/Medium/Low)
  - Detailed feedback
  - Resume preview

### Batch Screening:
- Upload multiple resumes
- See ranked results in a table
- View statistics (average score, strong matches, etc.)

---

## 📊 **API Endpoints Being Used**

The frontend communicates with these backend endpoints:

- `GET /health` - Check if backend is running
- `POST /api/screen-resume` - Screen single resume
- `POST /api/batch-screen` - Screen multiple resumes

---

## 💾 **File Structure After Setup**

```
ai-resume-screener/
├── venv/                    # Python virtual environment
├── api/
│   └── app.py              # Flask backend (RUNNING on :5001)
├── frontend/
│   ├── node_modules/       # React dependencies (installed)
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ResumeUploader.js
│   │   │   ├── BatchScreener.js
│   │   │   └── Results.js
│   │   ├── App.js
│   │   └── index.js
│   └── package.json        # (RUNNING on :3000)
├── models/
├── data/
└── utils/
```

---

## 🚀 **Next Steps After Setup**

1. **Test with sample data** (create test files)
2. **Upload real resumes** (PDF or TXT)
3. **Try batch screening** (multiple files)
4. **Check the console logs** to see what's happening
5. **Modify job descriptions** to see different results

---

## 🔍 **Checking if Everything Works**

### Test Backend Health:
Open browser: http://localhost:5001/health

Should show:
```json
{
  "status": "healthy",
  "models_loaded": true
}
```

### Test Frontend:
Open browser: http://localhost:3000

Should show the Resume Screener UI

---

## 🎓 **Tips for Best Results**

1. **Keep both terminals open** while using the app
2. **Use detailed job descriptions** for better matching
3. **PDF files work best** (but TXT also supported)
4. **Wait for model to load** on first startup (1-2 minutes)
5. **Check browser console** (F12) for any errors

---

## 🛑 **To Stop the Application**

1. Press `Ctrl+C` in Backend terminal
2. Press `Ctrl+C` in Frontend terminal
3. Close terminals

---

## 📞 **Still Having Issues?**

Check these:
- [ ] Python 3.9+ installed: `python --version`
- [ ] Node.js installed: `node --version`
- [ ] npm installed: `npm --version`
- [ ] Virtual environment activated (see `(venv)` in terminal)
- [ ] Both servers running (two terminals)
- [ ] No firewall blocking ports 3000 and 5001

---

**That's it! You're all set! 🎉**

Open http://localhost:3000 and start screening resumes!
