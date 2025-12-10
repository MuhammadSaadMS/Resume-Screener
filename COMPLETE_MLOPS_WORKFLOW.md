# 🚀 Complete MLOps Workflow: Training to Deployment (Local Storage)

## 📋 Overview

This guide covers the **complete end-to-end workflow** for the AI Resume Screener project using **local storage**, including:

- ✅ Local file system storage (no cloud dependencies)
- ✅ Data Version Control (DVC) with local remote
- ✅ MLflow experiment tracking with local artifacts
- ✅ Model training with your parquet data
- ✅ Model deployment with Flask API
- ✅ Frontend integration
- ✅ Docker containerization
- ✅ Optional: Cloud deployment

**Your Data Files:**
- `train1.parquet`
- `train2.parquet`
- `validation.parquet`
- `test.parquet`

**Storage Approach:** All data, models, and artifacts stored locally on your machine or shared network drive.

---

## 🎯 Phase 1: Local Storage Setup

### Step 1.1: Create Local Storage Structure

Create a dedicated storage directory for all project artifacts:

```powershell
# Navigate to project
cd "d:\Desktop data\New folder (6)\ai-resume-screener"

# Create storage directories
New-Item -ItemType Directory -Force -Path "storage\dvc-storage"
New-Item -ItemType Directory -Force -Path "storage\mlflow-artifacts"
New-Item -ItemType Directory -Force -Path "storage\models\production"
New-Item -ItemType Directory -Force -Path "storage\data\raw"
New-Item -ItemType Directory -Force -Path "storage\data\processed"
New-Item -ItemType Directory -Force -Path "storage\backups"
```

**Storage structure:**
```
storage/
├── dvc-storage/          # DVC cache and remote storage
├── mlflow-artifacts/     # MLflow experiment artifacts
├── models/
│   └── production/       # Production models
├── data/
│   ├── raw/             # Raw data backups
│   └── processed/       # Processed data
└── backups/             # Model and data backups
```

### Step 1.2: Optional - Set Up Network Drive (For Team Collaboration)

If you want to share storage with your team:

```powershell
# Option 1: Use a network drive
# Map network drive (example)
New-PSDrive -Name "Z" -PSProvider FileSystem -Root "\\SERVER\SharedFolder\ai-resume-screener-storage"

# Option 2: Use external drive
# Simply point to your external drive
# E:\ai-resume-screener-storage

# Option 3: Use OneDrive/Dropbox folder (not recommended for large files)
# Sync folder: C:\Users\YourName\OneDrive\ai-resume-screener-storage
```

### Step 1.3: Configure .gitignore for Local Storage

Add storage directory to `.gitignore`:

```powershell
# Add to .gitignore
Add-Content .gitignore "`nstorage/`nmlruns/`nmlflow.db`n*.db`n"
```

---

## 🔧 Phase 2: Local Environment Setup

### Step 2.1: Install Dependencies

**⚠️ Important: Dependency Conflict Resolution**

The original `requirements.txt` has a Flask version conflict between MLflow and Airflow. We'll install dependencies in two steps:

```powershell
# Navigate to project
cd "d:\Desktop data\New folder (6)\ai-resume-screener"

# Create virtual environment
python -m venv venv

# Activate
.\venv\Scripts\activate

# Upgrade pip
python -m pip install --upgrade pip

# Install MINIMAL dependencies (without Airflow)
pip install -r requirements-minimal.txt

# Verify installations
python -c "import mlflow; import dvc; print('✅ MLOps tools installed')"
```

**What's installed:**
- ✅ Core ML libraries (numpy, pandas, scikit-learn)
- ✅ Transformers & NLP (transformers, torch, sentence-transformers)
- ✅ Gradient Boosting (LightGBM, XGBoost)
- ✅ MLOps (MLflow, DVC)
- ✅ Web Framework (Flask, Flask-CORS)
- ✅ PDF Processing (PyPDF2, pdfplumber)
- ✅ Testing & Logging

**Note about Airflow:**
- Airflow has Flask version conflicts with MLflow 2.5.0
- **Solution 1:** Skip Airflow for now (not needed for training/deployment)
- **Solution 2:** Install Airflow in separate virtual environment
- **Solution 3:** Use Docker for Airflow (recommended)

**If you need Airflow (optional):**
```powershell
# Option A: Separate environment
python -m venv venv-airflow
.\venv-airflow\Scripts\activate
pip install apache-airflow==2.6.3

# Option B: Use Docker (recommended)
# See Phase 7 for Docker setup
```

### Step 2.2: Configure Environment Variables

```powershell
# Copy template
Copy-Item .env.example .env

# Edit .env file with your settings
```

**Edit `.env` with local storage paths:**

```env
# Local Storage Configuration
STORAGE_TYPE=local
LOCAL_STORAGE_PATH=d:\Desktop data\New folder (6)\ai-resume-screener\storage

# Data Paths (local parquet files)
LOCAL_TRAIN1_PATH=train1.parquet
LOCAL_TRAIN2_PATH=train2.parquet
LOCAL_VALIDATION_PATH=validation.parquet
LOCAL_TEST_PATH=test.parquet

# Local Storage Paths
LOCAL_MODEL_PATH=storage\models\production
LOCAL_DATA_PATH=storage\data\raw

# MLflow Configuration (Local)
MLFLOW_TRACKING_URI=http://localhost:5000
MLFLOW_EXPERIMENT_NAME=resume-screener
MLFLOW_ARTIFACT_LOCATION=storage\mlflow-artifacts
MLFLOW_BACKEND_STORE=sqlite:///mlflow.db

# DVC Remote (Local)
DVC_REMOTE_URL=storage\dvc-storage

# Model Configuration
MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DIM=384
MAX_SEQUENCE_LENGTH=512

# Training Configuration
TRAIN_BATCH_SIZE=32
EVAL_BATCH_SIZE=64
LEARNING_RATE=2e-5
NUM_EPOCHS=10
RANDOM_SEED=42

# Flask Configuration
FLASK_PORT=5001
FLASK_DEBUG=1
```

### Step 2.3: Verify Storage Paths

```powershell
# Test if directories exist
Test-Path "storage\dvc-storage"
Test-Path "storage\mlflow-artifacts"
Test-Path "models\saved_models"

# Should all return True
```

---

## 📊 Phase 3: Data Management with DVC

### Step 3.1: Initialize DVC with Local Remote

```powershell
# Initialize DVC (if not already done)
dvc init

# Configure local directory as remote storage
$storagePath = Resolve-Path "storage\dvc-storage"
dvc remote add -d local_storage $storagePath

# Verify configuration
dvc remote list
dvc config -l

# Should show:
# local_storage    d:\Desktop data\New folder (6)\ai-resume-screener\storage\dvc-storage
```

**Alternative: Use External Drive or Network Share**

```powershell
# External drive
dvc remote add -d external_storage E:\ai-resume-screener-dvc

# Network share
dvc remote add -d network_storage "\\SERVER\Share\dvc-storage"
```

### Step 3.2: Track Your Parquet Files

```powershell
# Track training data
dvc add train1.parquet
dvc add train2.parquet
dvc add validation.parquet
dvc add test.parquet

# This creates .dvc files
# train1.parquet.dvc
# train2.parquet.dvc
# validation.parquet.dvc
# test.parquet.dvc
```

**What happens:**
- DVC creates metadata files (`.dvc`)
- Adds data files to `.gitignore`
- Data files stay local (not pushed to Git)

### Step 3.3: Push Data to Local Storage

```powershell
# Copy data to local DVC storage
dvc push

# Verify in local storage
Get-ChildItem -Recurse storage\dvc-storage

# You should see hash-based files
```

### Step 3.4: Commit DVC Metadata to Git

```powershell
# Add DVC files to Git
git add train1.parquet.dvc train2.parquet.dvc validation.parquet.dvc test.parquet.dvc
git add .dvc/.gitignore .dvcignore

# Commit
git commit -m "Track training data with DVC"
```

---

## 🔬 Phase 4: Model Training with MLflow

### Step 4.1: Start MLflow Server with Local Storage

```powershell
# Terminal 1: Start MLflow tracking server with local artifact storage
$artifactPath = Resolve-Path "storage\mlflow-artifacts"
mlflow server `
  --host 0.0.0.0 `
  --port 5000 `
  --backend-store-uri sqlite:///mlflow.db `
  --default-artifact-root $artifactPath

# Access UI at: http://localhost:5000
```

**Keep this terminal running**

**Note:** All experiment artifacts will be stored in `storage\mlflow-artifacts\`

### Step 4.2: Prepare Training Script

Create `train_with_parquet.py` in project root:

```python
"""
Training script using local parquet files
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import pandas as pd
import numpy as np
from loguru import logger
import config.config as cfg
from data import split_dataset, create_preprocessor_pipeline
from models.embeddings import EmbeddingGenerator
from models.trainer import ResumeScorer
from models.mlflow_tracker import MLflowTracker

def load_parquet_data():
    """Load and combine parquet files"""
    logger.info("Loading parquet files...")
    
    # Load training data
    train1 = pd.read_parquet('train1.parquet')
    train2 = pd.read_parquet('train2.parquet')
    train_df = pd.concat([train1, train2], ignore_index=True)
    
    # Load validation and test
    val_df = pd.read_parquet('validation.parquet')
    test_df = pd.read_parquet('test.parquet')
    
    logger.info(f"Train: {len(train_df)}, Val: {len(val_df)}, Test: {len(test_df)}")
    
    return train_df, val_df, test_df

def train_with_mlflow():
    """Complete training pipeline with MLflow tracking"""
    
    # Initialize MLflow
    mlflow_tracker = MLflowTracker()
    mlflow_tracker.start_run(
        run_name="resume_screener_training",
        tags={
            "model_type": "lightgbm",
            "data_version": "v1",
            "framework": "lightgbm"
        }
    )
    
    try:
        # Step 1: Load data
        logger.info("=" * 80)
        logger.info("Step 1: Loading data from parquet files")
        train_df, val_df, test_df = load_parquet_data()
        
        # Log dataset sizes
        mlflow_tracker.log_params({
            'train_size': len(train_df),
            'val_size': len(val_df),
            'test_size': len(test_df)
        })
        
        # Step 2: Preprocess
        logger.info("Step 2: Preprocessing data")
        train_df, preprocessor = create_preprocessor_pipeline(train_df, fit=True)
        val_df, _ = create_preprocessor_pipeline(val_df, fit=False)
        test_df, _ = create_preprocessor_pipeline(test_df, fit=False)
        
        # Step 3: Generate embeddings
        logger.info("Step 3: Generating embeddings")
        embedding_generator = EmbeddingGenerator(
            model_name=cfg.MODEL_NAME,
            use_sentence_transformers=True
        )
        
        # Generate embeddings for resumes
        logger.info("Encoding resumes...")
        train_resume_emb = embedding_generator.encode(
            train_df['resume_text_clean'].tolist(),
            batch_size=cfg.TRAIN_BATCH_SIZE,
            show_progress=True
        )
        val_resume_emb = embedding_generator.encode(
            val_df['resume_text_clean'].tolist(),
            batch_size=cfg.EVAL_BATCH_SIZE
        )
        test_resume_emb = embedding_generator.encode(
            test_df['resume_text_clean'].tolist(),
            batch_size=cfg.EVAL_BATCH_SIZE
        )
        
        # Generate embeddings for job descriptions
        logger.info("Encoding job descriptions...")
        train_job_emb = embedding_generator.encode(
            train_df['job_description_clean'].tolist(),
            batch_size=cfg.TRAIN_BATCH_SIZE,
            show_progress=True
        )
        val_job_emb = embedding_generator.encode(
            val_df['job_description_clean'].tolist(),
            batch_size=cfg.EVAL_BATCH_SIZE
        )
        test_job_emb = embedding_generator.encode(
            test_df['job_description_clean'].tolist(),
            batch_size=cfg.EVAL_BATCH_SIZE
        )
        
        # Combine embeddings with dataframes
        logger.info("Combining features...")
        train_df = pd.concat([
            train_df.reset_index(drop=True),
            pd.DataFrame(train_resume_emb, columns=[f'resume_emb_{i}' for i in range(train_resume_emb.shape[1])]),
            pd.DataFrame(train_job_emb, columns=[f'job_emb_{i}' for i in range(train_job_emb.shape[1])])
        ], axis=1)
        
        val_df = pd.concat([
            val_df.reset_index(drop=True),
            pd.DataFrame(val_resume_emb, columns=[f'resume_emb_{i}' for i in range(val_resume_emb.shape[1])]),
            pd.DataFrame(val_job_emb, columns=[f'job_emb_{i}' for i in range(val_job_emb.shape[1])])
        ], axis=1)
        
        test_df = pd.concat([
            test_df.reset_index(drop=True),
            pd.DataFrame(test_resume_emb, columns=[f'resume_emb_{i}' for i in range(test_resume_emb.shape[1])]),
            pd.DataFrame(test_job_emb, columns=[f'job_emb_{i}' for i in range(test_job_emb.shape[1])])
        ], axis=1)
        
        # Step 4: Prepare features
        logger.info("Step 4: Preparing features")
        feature_cols = [col for col in train_df.columns 
                       if col not in ['match_score', 'resume_text', 'job_description', 
                                     'resume_text_clean', 'job_description_clean', 
                                     'resume_id', 'extracted_skills']]
        
        X_train = train_df[feature_cols].values
        y_train = train_df['match_score'].values
        X_val = val_df[feature_cols].values
        y_val = val_df['match_score'].values
        X_test = test_df[feature_cols].values
        y_test = test_df['match_score'].values
        
        logger.info(f"Feature matrix shape: {X_train.shape}")
        
        # Log model parameters
        mlflow_tracker.log_params({
            'num_features': X_train.shape[1],
            'embedding_model': cfg.MODEL_NAME,
            'embedding_dim': cfg.EMBEDDING_DIM,
            'batch_size': cfg.TRAIN_BATCH_SIZE
        })
        
        # Step 5: Train model
        logger.info("Step 5: Training LightGBM model")
        scorer = ResumeScorer(model_type='lightgbm')
        
        training_history = scorer.train(
            X_train, y_train,
            X_val, y_val,
            feature_names=feature_cols,
            num_iterations=100,
            early_stopping_rounds=10
        )
        
        # Step 6: Evaluate
        logger.info("Step 6: Evaluating model")
        train_metrics = scorer.evaluate(X_train, y_train)
        val_metrics = scorer.evaluate(X_val, y_val)
        test_metrics = scorer.evaluate(X_test, y_test)
        
        # Log metrics to MLflow
        mlflow_tracker.log_metrics({
            'train_rmse': train_metrics['rmse'],
            'train_mae': train_metrics['mae'],
            'train_r2': train_metrics['r2'],
            'val_rmse': val_metrics['rmse'],
            'val_mae': val_metrics['mae'],
            'val_r2': val_metrics['r2'],
            'test_rmse': test_metrics['rmse'],
            'test_mae': test_metrics['mae'],
            'test_r2': test_metrics['r2']
        })
        
        # Step 7: Save model
        logger.info("Step 7: Saving model artifacts")
        model_dir = Path('models/saved_models')
        model_dir.mkdir(parents=True, exist_ok=True)
        
        model_path = model_dir / 'resume_scorer_lightgbm.txt'
        scorer.save_model(model_path)
        
        preprocessor_path = model_dir / 'preprocessor.pkl'
        preprocessor.save_preprocessor(preprocessor_path)
        
        # Get feature importance
        feature_importance = scorer.get_feature_importance()
        importance_path = model_dir / 'feature_importance.csv'
        feature_importance.to_csv(importance_path, index=False)
        
        # Log to MLflow (local storage)
        mlflow_tracker.log_model(scorer.model, "model", model_type="lightgbm")
        mlflow_tracker.log_artifact(str(model_path), "model_files")
        mlflow_tracker.log_artifact(str(preprocessor_path), "preprocessor")
        mlflow_tracker.log_artifact(str(importance_path), "feature_importance")
        
        # Backup to storage directory
        import shutil
        backup_dir = Path('storage/models/production')
        backup_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy(model_path, backup_dir / model_path.name)
        shutil.copy(preprocessor_path, backup_dir / preprocessor_path.name)
        logger.info(f"Models backed up to {backup_dir}")
        
        # Print results
        logger.success("=" * 80)
        logger.success("TRAINING COMPLETED SUCCESSFULLY!")
        logger.success("=" * 80)
        logger.info(f"\n📊 Final Metrics:")
        logger.info(f"  Test RMSE: {test_metrics['rmse']:.4f}")
        logger.info(f"  Test MAE:  {test_metrics['mae']:.4f}")
        logger.info(f"  Test R²:   {test_metrics['r2']:.4f}")
        logger.info(f"\n💾 Model saved to: {model_path}")
        logger.info(f"🔗 MLflow UI: http://localhost:5000")
        
        return {
            'model': scorer,
            'metrics': test_metrics,
            'model_path': model_path
        }
        
    finally:
        mlflow_tracker.end_run()

if __name__ == "__main__":
    train_with_mlflow()
```

### Step 4.3: Run Training

```powershell
# Terminal 2: Run training (MLflow must be running)
python train_with_parquet.py
```

**Monitor progress:**
1. Watch console output
2. Open http://localhost:5000 to see MLflow UI
3. View real-time metrics, parameters, and artifacts

### Step 4.4: Track Model in DVC

```powershell
# After training, track the trained model
dvc add models/saved_models/resume_scorer_lightgbm.txt
dvc add models/saved_models/preprocessor.pkl

# Push model to local DVC storage
dvc push

# Verify
Get-ChildItem storage\dvc-storage

# Commit to Git
git add models/saved_models/*.dvc
git commit -m "Track trained model v1 with DVC"
```

---

## 🚀 Phase 5: API Deployment

### Step 5.1: Test API Locally

```powershell
# Terminal 3: Start Flask API
python api/app.py
```

**Expected output:**
```
Loading models...
✅ Loaded scorer model
✅ Loaded preprocessor
* Running on http://localhost:5001
```

### Step 5.2: Test Endpoints

```powershell
# Test health check
curl http://localhost:5001/health

# Test prediction with JSON
curl -X POST http://localhost:5001/api/predict `
  -H "Content-Type: application/json" `
  -d '{
    "resume_text": "Python developer with 5 years ML experience",
    "job_description": "Looking for Python ML engineer"
  }'
```

### Step 5.3: Test with PDF Upload

```powershell
# Test with resume file
curl -X POST http://localhost:5001/api/screen-resume `
  -F "resume_file=@path/to/resume.pdf" `
  -F "job_description=Python developer with ML experience required"
```

---

## 💻 Phase 6: Frontend Setup

### Step 6.1: Install Frontend Dependencies

```powershell
# Navigate to frontend
cd frontend

# Install packages
npm install

# Return to root
cd ..
```

### Step 6.2: Configure Frontend

Edit `frontend/src/App.js` to point to your API:

```javascript
const API_BASE_URL = 'http://localhost:5001';
```

### Step 6.3: Start Frontend

```powershell
# Terminal 4: Start React app
cd frontend
npm start
```

**Access at:** http://localhost:3000

---

## 🐳 Phase 7: Docker Deployment

### Step 7.1: Build Docker Images

```powershell
# Build all services
docker-compose build
```

### Step 7.2: Start All Services

```powershell
# Start containers
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f api
```

**Services running:**
- Flask API: http://localhost:5001
- MLflow: http://localhost:5000
- Frontend: http://localhost:3000
- Airflow: http://localhost:8080

### Step 7.3: Stop Services

```powershell
# Stop all containers
docker-compose down

# Remove volumes (clean slate)
docker-compose down -v
```

---

## 📦 Phase 8: Version Control Workflow

### Step 8.1: Initialize Git & GitHub

```powershell
# Run setup script (does git init, DVC setup)
.\setup-git-dvc.ps1
```

Follow prompts to:
1. Configure Git user
2. Set up DVC remote
3. Create GitHub repository

### Step 8.2: Connect to GitHub

```powershell
# Add remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/ai-resume-screener.git

# Verify
git remote -v
```

### Step 8.3: Push Everything

```powershell
# Push code + data + models
.\push-to-cloud.ps1 -message "Initial commit with trained model"

# Or manually:
git add .
git commit -m "Complete MLOps setup with trained model"
git push -u origin main
dvc push
```

---

## 🔄 Phase 9: Continuous Workflow

### Daily Development Workflow

```powershell
# 1. Pull latest changes
git pull origin main
dvc pull

# 2. Make changes to code
# ... edit files ...

# 3. Retrain model (if needed)
python train_with_parquet.py

# 4. Track new model version
dvc add models/saved_models/resume_scorer_lightgbm.txt

# 5. Push everything
.\push-to-cloud.ps1 -message "Improved model with new features"
```

### Data Update Workflow

```powershell
# 1. Update data files (e.g., new train1.parquet)

# 2. Track updates
dvc add train1.parquet

# 3. Retrain
python train_with_parquet.py

# 4. Commit and push
git add train1.parquet.dvc
git commit -m "Update training data v2"
git push
dvc push
```

### Model Rollback

```powershell
# List model versions
git log --oneline models/saved_models/resume_scorer_lightgbm.txt.dvc

# Checkout previous version
git checkout <commit-hash> models/saved_models/resume_scorer_lightgbm.txt.dvc

# Pull that model version
dvc pull
```

---

## 📊 Phase 10: Experiment Tracking Best Practices

### MLflow Organization

```python
# Compare experiments in MLflow UI
# 1. Go to http://localhost:5000
# 2. Select multiple runs
# 3. Click "Compare"
# 4. View metrics, parameters, and plots side-by-side
```

### Tag Experiments

```python
mlflow_tracker.start_run(
    run_name="experiment_with_new_features",
    tags={
        "model_type": "lightgbm",
        "data_version": "v2",
        "feature_set": "extended",
        "engineer": "your_name"
    }
)
```

### Log Custom Metrics

```python
# During training
for epoch in range(num_epochs):
    train_loss = train_epoch()
    mlflow_tracker.log_metrics({'train_loss': train_loss}, step=epoch)
```

---

## 🎯 Phase 11: Production Deployment (Optional)

### Step 11.1: Deploy to Local Server

```powershell
# Run with production settings
# Use Gunicorn for better performance
pip install gunicorn

# Start API with Gunicorn
gunicorn -w 4 -b 0.0.0.0:5001 api.app:app

# Or use waitress (Windows-friendly)
pip install waitress
waitress-serve --host=0.0.0.0 --port=5001 api.app:app
```

### Step 11.2: Deploy with Docker (Recommended)

```powershell
# Use docker-compose for production
docker-compose -f docker-compose.yml up -d

# Access services:
# API: http://localhost:5001
# MLflow: http://localhost:5000
# Frontend: http://localhost:3000
```

### Step 11.3: Optional - Deploy to Cloud

**If you want cloud deployment later:**

1. **AWS EC2/Lightsail:**
   - Upload project to EC2 instance
   - Run docker-compose
   - Configure security groups

2. **Heroku:**
   - Use Heroku Postgres for MLflow backend
   - Deploy containers with Heroku Container Registry

3. **DigitalOcean Droplet:**
   - Deploy Docker containers
   - Use managed database for MLflow

4. **Azure VMs:**
   - Similar to AWS deployment
   - Use Azure Blob Storage if needed

```powershell
# Example: Deploy to AWS EC2
# 1. SSH into EC2
ssh -i your-key.pem ubuntu@your-ec2-ip

# 2. Copy project files
scp -r -i your-key.pem . ubuntu@your-ec2-ip:/home/ubuntu/ai-resume-screener/

# 3. Run on server
cd ai-resume-screener
docker-compose up -d
```

---

## 🔍 Monitoring & Maintenance

### Check DVC Status

```powershell
# See tracked files
dvc list . --dvc-only

# Check for changes
dvc status

# Diff versions
dvc diff
```

### Monitor MLflow

```powershell
# Query experiments
mlflow experiments search --experiment-names resume-screener

# Get best run
mlflow runs list --experiment-id 0 --max-results 1 --order-by "metrics.test_r2 DESC"
```

### API Health Monitoring

```powershell
# Health check
while ($true) {
    curl http://localhost:5001/health
    Start-Sleep -Seconds 30
}
```

---

## 🐛 Troubleshooting

### DVC Push Fails

```powershell
# Verify remote path exists
Test-Path storage\dvc-storage

# Check remote configuration
dvc remote list
dvc config -l

# Recreate remote if needed
dvc remote remove local_storage
$storagePath = Resolve-Path "storage\dvc-storage"
dvc remote add -d local_storage $storagePath

# Force push
dvc push --force
```

### MLflow Connection Error

```powershell
# Check if server is running
curl http://localhost:5000

# Restart MLflow
mlflow server --host 0.0.0.0 --port 5000
```

### Model Not Loading in API

```powershell
# Check model exists
ls models/saved_models/

# Verify path in config
python -c "import config.config as cfg; print(cfg.MODELS_DIR)"

# Retrain if needed
python train_with_parquet.py
```

### Docker Issues

```powershell
# Clean up containers
docker-compose down -v
docker system prune -a

# Rebuild
docker-compose build --no-cache
docker-compose up -d
```

---

## 📚 Quick Reference

### Essential Commands

```powershell
# Training
python train_with_parquet.py

# Start MLflow
mlflow server --host 0.0.0.0 --port 5000

# Start API
python api/app.py

# Start Frontend
cd frontend; npm start

# Docker (all services)
docker-compose up -d

# Track data
dvc add data_file.parquet
dvc push

# Push everything
.\push-to-cloud.ps1 -message "Your message"

# Pull everything
git pull origin main
dvc pull
```

### File Locations

- **Training Data:** `train1.parquet`, `train2.parquet`, `validation.parquet`, `test.parquet`
- **Trained Model:** `models/saved_models/resume_scorer_lightgbm.txt`
- **Preprocessor:** `models/saved_models/preprocessor.pkl`
- **Local Storage:** `storage/`
- **DVC Cache:** `storage/dvc-storage/`
- **MLflow Artifacts:** `storage/mlflow-artifacts/`
- **MLflow Database:** `mlflow.db`
- **Logs:** `logs/`

### URLs

- **MLflow UI:** http://localhost:5000
- **Flask API:** http://localhost:5001
- **React Frontend:** http://localhost:3000
- **Airflow:** http://localhost:8080

---

## ✅ Complete Checklist

- [ ] Local storage structure created (`storage/` directory)
- [ ] Virtual environment created and activated
- [ ] Dependencies installed (`requirements.txt`)
- [ ] `.env` file configured with local paths
- [ ] DVC initialized with local remote
- [ ] Parquet files tracked with DVC
- [ ] Data pushed to local DVC storage
- [ ] MLflow server started with local artifacts
- [ ] Model trained successfully
- [ ] Model saved to `models/saved_models/`
- [ ] Model backed up to `storage/models/production/`
- [ ] Model tracked with DVC
- [ ] API tested locally
- [ ] Frontend running and connected to API
- [ ] Docker deployment tested (optional)
- [ ] Git repository created on GitHub
- [ ] Code pushed to GitHub (without data/models)
- [ ] Documentation updated

---

## 🎓 What You've Built

✅ **Full MLOps Pipeline (Local):**
- Data versioning with DVC (local storage)
- Experiment tracking with MLflow (local artifacts)
- Local file system storage (no cloud costs)
- Model training and versioning
- REST API for inference
- React frontend
- Docker containerization

✅ **Production-Ready Features:**
- Reproducible training pipeline
- Model versioning and rollback
- Automated workflows
- API deployment
- Monitoring and logging
- Local backups

✅ **Best Practices:**
- Separation of code and data
- Environment management
- Version control for everything
- Experiment tracking
- No cloud dependencies (cost-free)
- Easy migration to cloud if needed later

---

**🎉 Congratulations! Your complete MLOps workflow is now operational!**

For questions or issues, refer to:
- `README.md` - Project overview
- `QUICKSTART.md` - Quick commands
- `GITHUB_DVC_SETUP.md` - Git/DVC details
- MLflow documentation: https://mlflow.org
- DVC documentation: https://dvc.org
