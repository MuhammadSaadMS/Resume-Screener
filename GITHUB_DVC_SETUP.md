# GitHub & DVC Setup Guide

## 📋 Prerequisites

- GitHub account
- Git installed (check: `git --version`)
- DVC installed (check: `dvc --version`)
- Google Cloud credentials configured

## 🚀 Step-by-Step Guide

### Step 1: Initialize Git Repository

```powershell
cd "c:\Users\DELL\OneDrive\Desktop\New folder (6)\ai-resume-screener"

# Initialize git if not already done
git init

# Check status
git status
```

### Step 2: Create .gitignore File

Create a `.gitignore` file to exclude unnecessary files:

```powershell
# Create .gitignore
@"
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
venv/
env/
ENV/

# IDEs
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Data files (managed by DVC)
*.csv
*.parquet
*.pkl
*.joblib
*.h5
*.hdf5
data/raw/
data/processed/
models/*.pkl
models/*.joblib

# DVC
.dvc/cache
.dvc/tmp

# MLflow
mlruns/
mlartifacts/

# Logs
*.log
logs/

# Environment
.env
credentials.json
service-account-key.json

# Node
node_modules/
npm-debug.log
yarn-error.log
frontend/build/
frontend/.env.local

# Jupyter
.ipynb_checkpoints/

# Large files
*.zip
*.tar.gz
*.model
*.bin
"@ | Out-File -FilePath .gitignore -Encoding utf8
```

### Step 3: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `ai-resume-screener`
3. Description: `AI-Powered Resume Screener with MLOps Pipeline`
4. Choose **Private** or **Public**
5. **DO NOT** initialize with README, .gitignore, or license
6. Click **Create repository**

### Step 4: Configure Git (First Time Only)

```powershell
# Set your name and email
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Check configuration
git config --list
```

### Step 5: Connect to GitHub Repository

Replace `YOUR_USERNAME` with your GitHub username:

```powershell
# Add remote repository
git remote add origin https://github.com/YOUR_USERNAME/ai-resume-screener.git

# Verify remote
git remote -v
```

### Step 6: Stage and Commit All Code

```powershell
# Add all files
git add .

# Check what will be committed
git status

# Commit with message
git commit -m "Initial commit: Complete AI Resume Screener with MLOps pipeline

- Flask REST API with 4 endpoints
- ML models with Sentence-BERT embeddings
- LightGBM and XGBoost classifiers
- MLflow experiment tracking
- DVC data versioning
- Apache Airflow DAG for automation
- React frontend with drag-drop upload
- Docker containerization
- Comprehensive documentation"

# Check commit
git log --oneline -1
```

### Step 7: Push to GitHub

```powershell
# Push to main branch
git branch -M main
git push -u origin main
```

If you get authentication errors, you'll need a **Personal Access Token**:

1. Go to: https://github.com/settings/tokens
2. Click **Generate new token** → **Generate new token (classic)**
3. Select scopes: `repo` (all), `workflow`
4. Copy the token
5. When prompted for password, use the **token** instead

**Alternative - GitHub CLI (Easier):**
```powershell
# Install GitHub CLI
winget install --id GitHub.cli

# Authenticate
gh auth login

# Push
git push -u origin main
```

---

## 📦 DVC Setup for Data Versioning

### Step 1: Initialize DVC

```powershell
# Initialize DVC (if not already done)
dvc init

# Commit DVC config
git add .dvc .dvcignore
git commit -m "Initialize DVC"
```

### Step 2: Configure Google Cloud Storage for DVC

```powershell
# Set GCS bucket as DVC remote storage
dvc remote add -d gcs-storage gs://your-bucket-name/dvc-store

# Configure authentication
dvc remote modify gcs-storage credentialpath "path/to/your/service-account-key.json"

# Check configuration
dvc remote list
dvc config -l
```

### Step 3: Track Data Files with DVC

```powershell
# Track your dataset
dvc add data/resumes.parquet
dvc add data/processed/

# Track trained models
dvc add models/resume_scorer.pkl
dvc add models/embeddings/

# DVC creates .dvc files - add them to git
git add data/resumes.parquet.dvc data/processed.dvc
git add models/resume_scorer.pkl.dvc models/embeddings.dvc
git add .gitignore

# Commit tracking files
git commit -m "Track data and models with DVC"
```

### Step 4: Push Data to DVC Remote Storage

```powershell
# Push all tracked data to GCS
dvc push

# This uploads:
# - Raw data files
# - Processed data
# - Trained models
# to your GCS bucket
```

### Step 5: Push DVC Metadata to GitHub

```powershell
# Push .dvc files to GitHub
git push origin main
```

---

## 🔄 Complete Workflow Summary

### For Code Changes:

```powershell
# 1. Make changes to code
# 2. Stage changes
git add .

# 3. Commit
git commit -m "Your descriptive message"

# 4. Push to GitHub
git push origin main
```

### For Data/Model Changes:

```powershell
# 1. Modify data or retrain models
# 2. Update DVC tracking
dvc add data/resumes.parquet
dvc add models/resume_scorer.pkl

# 3. Push data to GCS
dvc push

# 4. Commit DVC metadata
git add data/resumes.parquet.dvc models/resume_scorer.pkl.dvc
git commit -m "Update dataset/model version"

# 5. Push to GitHub
git push origin main
```

---

## 🔍 Useful Commands

### Git Commands

```powershell
# Check status
git status

# View commit history
git log --oneline

# See changes before committing
git diff

# Undo uncommitted changes
git checkout -- filename.py

# Create new branch
git checkout -b feature-branch

# Switch branches
git checkout main

# Merge branch
git merge feature-branch

# Pull latest changes
git pull origin main
```

### DVC Commands

```powershell
# Check DVC status
dvc status

# Pull data from remote
dvc pull

# List tracked files
dvc list . --dvc-only

# Check data/model changes
dvc diff

# Checkout specific version
git checkout <commit-hash>
dvc checkout

# Show file info
dvc list . --show-json
```

---

## 🚨 Troubleshooting

### Issue: Large Files Rejected by GitHub

**Error:** `remote: error: File XYZ is 123 MB; this exceeds GitHub's file size limit`

**Solution:** Use DVC for large files
```powershell
# Track with DVC instead
dvc add path/to/large-file
git add path/to/large-file.dvc
git commit -m "Track large file with DVC"
dvc push
git push
```

### Issue: Authentication Failed

**Solution 1 - Use Personal Access Token:**
```powershell
# Use token as password when prompted
# Generate at: https://github.com/settings/tokens
```

**Solution 2 - Use GitHub CLI:**
```powershell
gh auth login
# Follow interactive prompts
```

### Issue: DVC Push Fails

**Error:** `ERROR: failed to push data to the cloud`

**Check:**
```powershell
# Verify GCS credentials
dvc remote list
dvc config -l

# Test authentication
gsutil ls gs://your-bucket-name/

# Reconfigure remote
dvc remote modify gcs-storage credentialpath "correct/path/to/key.json"
```

### Issue: Merge Conflicts

**Solution:**
```powershell
# Pull latest changes first
git pull origin main

# Resolve conflicts in files
# Then:
git add .
git commit -m "Resolve merge conflicts"
git push origin main
```

---

## 📁 What Gets Pushed Where

### GitHub (Code Repository)
✅ Python source code (`.py` files)
✅ JavaScript/React code (`.js`, `.jsx` files)
✅ Configuration files (`.json`, `.yaml`, `.env.example`)
✅ Docker files (`Dockerfile`, `docker-compose.yml`)
✅ Documentation (`.md` files)
✅ DVC metadata files (`.dvc` files)
✅ Requirements (`requirements.txt`, `package.json`)
❌ Large data files (tracked by DVC)
❌ Trained models (tracked by DVC)
❌ Virtual environments (`venv/`, `node_modules/`)

### GCS via DVC (Data Storage)
✅ Raw datasets (`.csv`, `.parquet`)
✅ Processed data
✅ Trained models (`.pkl`, `.joblib`)
✅ Model artifacts
✅ Large binary files
❌ Code files (should be in Git)

---

## 🎯 Quick Start Script

Save this as `push-to-cloud.ps1`:

```powershell
# Quick push script
param(
    [string]$message = "Update: $(Get-Date -Format 'yyyy-MM-dd HH:mm')"
)

Write-Host "🚀 Starting push to cloud..." -ForegroundColor Green

# Stage all changes
Write-Host "`n📝 Staging changes..." -ForegroundColor Yellow
git add .

# Commit
Write-Host "`n💾 Committing..." -ForegroundColor Yellow
git commit -m $message

# Push code to GitHub
Write-Host "`n☁️  Pushing to GitHub..." -ForegroundColor Yellow
git push origin main

# Push data to DVC (if any changes)
Write-Host "`n📦 Pushing data to GCS via DVC..." -ForegroundColor Yellow
dvc push

Write-Host "`n✅ All done!" -ForegroundColor Green
```

Usage:
```powershell
# Run with custom message
.\push-to-cloud.ps1 -message "Add new feature"

# Run with default message
.\push-to-cloud.ps1
```

---

## 📚 Additional Resources

- Git Documentation: https://git-scm.com/doc
- GitHub Guides: https://guides.github.com/
- DVC Documentation: https://dvc.org/doc
- DVC with GCS: https://dvc.org/doc/user-guide/data-management/remote-storage/google-cloud-storage

---

**Ready to push!** Follow the steps above to get your project on GitHub and DVC.
