# Initial Setup Script for GitHub and DVC
# Run this once to set up your repository

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  🎯 Initial Git & DVC Setup" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Check prerequisites
Write-Host "🔍 Checking prerequisites..." -ForegroundColor Yellow

# Check Git
try {
    $gitVersion = git --version
    Write-Host "✅ Git installed: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Git not found. Install from: https://git-scm.com/download/win" -ForegroundColor Red
    exit 1
}

# Check DVC
try {
    $dvcVersion = dvc --version
    Write-Host "✅ DVC installed: $dvcVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ DVC not found. Install with: pip install dvc[gs]" -ForegroundColor Red
    exit 1
}

# Initialize Git (if not already)
if (-not (Test-Path ".git")) {
    Write-Host "`n📁 Initializing Git repository..." -ForegroundColor Yellow
    git init
    Write-Host "✅ Git initialized" -ForegroundColor Green
} else {
    Write-Host "`n✅ Git already initialized" -ForegroundColor Green
}

# Configure Git user (if not set)
$userName = git config user.name
$userEmail = git config user.email

if (-not $userName) {
    Write-Host "`n👤 Git user not configured. Please enter your details:" -ForegroundColor Yellow
    $name = Read-Host "Your Name"
    $email = Read-Host "Your Email"
    
    git config --global user.name $name
    git config --global user.email $email
    
    Write-Host "✅ Git user configured" -ForegroundColor Green
} else {
    Write-Host "✅ Git user: $userName <$userEmail>" -ForegroundColor Green
}

# Initialize DVC (if not already)
if (-not (Test-Path ".dvc")) {
    Write-Host "`n📦 Initializing DVC..." -ForegroundColor Yellow
    dvc init
    Write-Host "✅ DVC initialized" -ForegroundColor Green
} else {
    Write-Host "✅ DVC already initialized" -ForegroundColor Green
}

# Add GitHub remote
Write-Host "`n🔗 GitHub Repository Setup" -ForegroundColor Cyan
Write-Host "Please enter your GitHub username and repository name" -ForegroundColor Yellow
$githubUser = Read-Host "GitHub Username"
$repoName = Read-Host "Repository Name (default: ai-resume-screener)"

if (-not $repoName) {
    $repoName = "ai-resume-screener"
}

$remoteUrl = "https://github.com/$githubUser/$repoName.git"

# Check if remote exists
$existingRemote = git remote get-url origin 2>$null

if ($existingRemote) {
    Write-Host "ℹ️  Remote already exists: $existingRemote" -ForegroundColor Gray
    $changeRemote = Read-Host "Change remote? (y/N)"
    
    if ($changeRemote -eq 'y' -or $changeRemote -eq 'Y') {
        git remote set-url origin $remoteUrl
        Write-Host "✅ Remote updated to: $remoteUrl" -ForegroundColor Green
    }
} else {
    git remote add origin $remoteUrl
    Write-Host "✅ Remote added: $remoteUrl" -ForegroundColor Green
}

# Configure DVC remote for GCS
Write-Host "`n☁️  DVC Remote Storage Setup (Google Cloud Storage)" -ForegroundColor Cyan
$setupDvc = Read-Host "Configure DVC with GCS? (Y/n)"

if ($setupDvc -ne 'n' -and $setupDvc -ne 'N') {
    $bucketName = Read-Host "GCS Bucket Name (e.g., my-bucket)"
    $credPath = Read-Host "Path to service account key JSON"
    
    if ($bucketName -and $credPath) {
        dvc remote add -d gcs-storage "gs://$bucketName/dvc-store"
        dvc remote modify gcs-storage credentialpath $credPath
        
        Write-Host "✅ DVC remote configured" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Skipped DVC remote setup. You can configure later with:" -ForegroundColor Yellow
        Write-Host "   dvc remote add -d gcs-storage gs://your-bucket/dvc-store" -ForegroundColor Gray
        Write-Host "   dvc remote modify gcs-storage credentialpath path/to/key.json" -ForegroundColor Gray
    }
}

# Initial commit
Write-Host "`n💾 Creating initial commit..." -ForegroundColor Yellow
git add .
git commit -m "Initial commit: AI-Powered Resume Screener with MLOps pipeline

Features:
- Flask REST API with ML predictions
- React frontend with drag-drop upload
- Sentence-BERT embeddings
- LightGBM/XGBoost models
- MLflow experiment tracking
- DVC data versioning
- Airflow automation
- Docker containerization
- Comprehensive documentation"

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Initial commit created" -ForegroundColor Green
} else {
    Write-Host "ℹ️  Commit skipped (may already exist)" -ForegroundColor Gray
}

# Summary
Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  ✅ Setup Complete!" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Cyan

Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Create repository on GitHub: https://github.com/new" -ForegroundColor White
Write-Host "2. Push code: git push -u origin main" -ForegroundColor White
Write-Host "3. Or use the quick script: .\push-to-cloud.ps1" -ForegroundColor White
Write-Host "`n📚 Full guide: GITHUB_DVC_SETUP.md`n" -ForegroundColor Cyan
