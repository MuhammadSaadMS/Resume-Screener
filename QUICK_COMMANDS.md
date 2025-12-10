# 🚀 Quick Command Reference

## Initial Setup (One Time)

### 1. Run Setup Script
```powershell
.\setup-git-dvc.ps1
```

### 2. Create GitHub Repository
Go to: https://github.com/new
- Name: `ai-resume-screener`
- Visibility: Public or Private
- **Don't initialize** with README

### 3. First Push
```powershell
git push -u origin main
```

---

## Daily Workflow

### Push All Changes (Code + Data)
```powershell
.\push-to-cloud.ps1 -message "Your commit message"
```

### Push Only Code (Skip DVC)
```powershell
.\push-to-cloud.ps1 -message "Your commit message" -skipDvc
```

---

## Manual Commands

### Git Operations

```powershell
# Check status
git status

# Add specific files
git add file.py

# Add all files
git add .

# Commit
git commit -m "Your message"

# Push to GitHub
git push origin main

# Pull latest changes
git pull origin main

# View history
git log --oneline -10

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Discard local changes
git checkout -- filename.py
```

### DVC Operations

```powershell
# Track data file
dvc add data/resumes.parquet

# Track model
dvc add models/resume_scorer.pkl

# Push data to GCS
dvc push

# Pull data from GCS
dvc pull

# Check DVC status
dvc status

# List DVC-tracked files
dvc list . --dvc-only

# Compare versions
dvc diff
```

### Combined Git + DVC Workflow

```powershell
# After modifying data/models:

# 1. Update DVC tracking
dvc add data/resumes.parquet

# 2. Commit DVC metadata
git add data/resumes.parquet.dvc .gitignore
git commit -m "Update dataset version"

# 3. Push data to GCS
dvc push

# 4. Push metadata to GitHub
git push origin main
```

---

## Authentication

### GitHub Personal Access Token

1. Generate: https://github.com/settings/tokens
2. Scopes: `repo`, `workflow`
3. Copy token
4. Use as password when pushing

### GitHub CLI (Easier)

```powershell
# Install
winget install --id GitHub.cli

# Login
gh auth login

# Push (no password needed)
git push origin main
```

---

## Troubleshooting

### Large File Error
```powershell
# Track with DVC instead of Git
dvc add large-file.pkl
git add large-file.pkl.dvc
dvc push
git commit -m "Track large file with DVC"
git push
```

### DVC Authentication Error
```powershell
# Check configuration
dvc remote list
dvc config -l

# Reconfigure credentials
dvc remote modify gcs-storage credentialpath "path/to/key.json"

# Test GCS access
gsutil ls gs://your-bucket/
```

### Merge Conflicts
```powershell
# Pull first
git pull origin main

# Fix conflicts in files
# Then:
git add .
git commit -m "Resolve conflicts"
git push
```

### Reset Remote URL
```powershell
git remote set-url origin https://github.com/USERNAME/REPO.git
```

---

## What Goes Where?

### GitHub (via Git)
✅ Code (`.py`, `.js`, `.jsx`)
✅ Configs (`.json`, `.yaml`, `.env.example`)
✅ Docs (`.md`)
✅ Docker files
✅ DVC metadata (`.dvc` files)
❌ Large data files
❌ Trained models
❌ Virtual environments

### GCS (via DVC)
✅ Datasets (`.csv`, `.parquet`)
✅ Models (`.pkl`, `.joblib`)
✅ Large binaries
❌ Code files

---

## Quick Scripts

### Check Everything
```powershell
Write-Host "=== Git Status ===" -ForegroundColor Cyan
git status
Write-Host "`n=== DVC Status ===" -ForegroundColor Cyan
dvc status
Write-Host "`n=== Remotes ===" -ForegroundColor Cyan
git remote -v
dvc remote list
```

### Full Status
```powershell
git status; git log --oneline -5; dvc status
```

---

**Need Help?** Read the full guide: `GITHUB_DVC_SETUP.md`
