# Quick Push to GitHub and DVC
# Usage: .\push-to-cloud.ps1 -message "Your commit message"

param(
    [string]$message = "Update: $(Get-Date -Format 'yyyy-MM-dd HH:mm')",
    [switch]$skipDvc = $false
)

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  🚀 Push to Cloud (GitHub + DVC)" -ForegroundColor Cyan
Write-Host "========================================`n" -ForegroundColor Cyan

# Check if git is initialized
if (-not (Test-Path ".git")) {
    Write-Host "❌ Git not initialized. Run 'git init' first." -ForegroundColor Red
    exit 1
}

# Stage all changes
Write-Host "📝 Staging changes..." -ForegroundColor Yellow
git add .

# Show what's being committed
Write-Host "`n📋 Files to commit:" -ForegroundColor Yellow
git status --short

# Commit
Write-Host "`n💾 Committing with message: '$message'" -ForegroundColor Yellow
git commit -m $message

if ($LASTEXITCODE -ne 0) {
    Write-Host "ℹ️  Nothing to commit or commit failed" -ForegroundColor Gray
}

# Push code to GitHub
Write-Host "`n☁️  Pushing to GitHub..." -ForegroundColor Yellow
git push origin main

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ GitHub push failed. Check your connection and credentials." -ForegroundColor Red
    Write-Host "💡 Tip: Use 'gh auth login' or generate a Personal Access Token" -ForegroundColor Cyan
    exit 1
}

Write-Host "✅ GitHub push successful!" -ForegroundColor Green

# Push data to DVC (if enabled)
if (-not $skipDvc) {
    Write-Host "`n📦 Pushing data to GCS via DVC..." -ForegroundColor Yellow
    
    # Check if DVC is initialized
    if (Test-Path ".dvc") {
        dvc status
        
        if ($LASTEXITCODE -eq 0) {
            dvc push
            
            if ($LASTEXITCODE -eq 0) {
                Write-Host "✅ DVC push successful!" -ForegroundColor Green
            } else {
                Write-Host "⚠️  DVC push failed. Check your GCS credentials." -ForegroundColor Yellow
                Write-Host "💡 Tip: Verify 'dvc remote list' and credentials path" -ForegroundColor Cyan
            }
        } else {
            Write-Host "ℹ️  No DVC changes detected" -ForegroundColor Gray
        }
    } else {
        Write-Host "ℹ️  DVC not initialized. Skipping data push." -ForegroundColor Gray
    }
}

Write-Host "`n========================================" -ForegroundColor Cyan
Write-Host "  ✅ All done!" -ForegroundColor Green
Write-Host "========================================`n" -ForegroundColor Cyan
