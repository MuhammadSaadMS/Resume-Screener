# 🎯 Google Colab Setup Guide for AI Resume Screener

## 📋 Project Overview

This is an **AI-Powered Resume Screening System** that uses:
- **Transformer Models** (DistilBERT/Sentence-BERT) for semantic text understanding
- **Gradient Boosting** (LightGBM/XGBoost) for match score prediction
- **MLOps Tools** (MLflow, DVC, Airflow) for production deployment
- **Flask API** for serving predictions
- **React Frontend** for user interface

**Current Status**: This is a **skeleton project** - models need to be trained, API needs to be tested, and components need to be integrated.

---

## 🚀 Step-by-Step Colab Setup

### **Step 1: Create New Colab Notebook**

1. Go to [Google Colab](https://colab.research.google.com/)
2. Click **File → New Notebook**
3. Rename it to `AI_Resume_Screener_Training.ipynb`
4. Enable GPU: **Runtime → Change runtime type → GPU → Save**

---

### **Step 2: Clone or Upload Project**

#### Option A: Clone from GitHub (if you've pushed it)

```python
# Cell 1: Clone repository
!git clone https://github.com/YOUR_USERNAME/ai-resume-screener.git
%cd ai-resume-screener
```

#### Option B: Upload Project Files

```python
# Cell 1: Upload project as ZIP
from google.colab import files
import zipfile
import os

# Upload the ZIP file
uploaded = files.upload()

# Extract
for filename in uploaded.keys():
    with zipfile.ZipFile(filename, 'r') as zip_ref:
        zip_ref.extractall('.')

# Navigate to project folder
%cd ai-resume-screener
```

#### Option C: Mount Google Drive

```python
# Cell 1: Mount Google Drive
from google.colab import drive
drive.mount('/content/drive')

# Navigate to your project
%cd /content/drive/MyDrive/ai-resume-screener
```

---

### **Step 3: Install Dependencies**

```python
# Cell 2: Install required packages
!pip install -q numpy pandas scikit-learn scipy
!pip install -q transformers torch sentence-transformers tokenizers
!pip install -q lightgbm xgboost
!pip install -q loguru python-dotenv joblib
!pip install -q PyPDF2 pdfplumber

# Verify installations
import torch
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'None'}")
```

**Note**: We skip MLflow, DVC, Airflow, Flask for initial training - add them later for production.

---

### **Step 4: Set Up Project Structure**

```python
# Cell 3: Verify project structure
!ls -la

# Check if all folders exist
import os
required_dirs = ['api', 'data', 'models', 'utils', 'config', 'logs']
for dir_name in required_dirs:
    if os.path.exists(dir_name):
        print(f"✅ {dir_name}/ exists")
    else:
        print(f"❌ {dir_name}/ missing - creating...")
        os.makedirs(dir_name, exist_ok=True)
```

---

### **Step 5: Configure Environment**

```python
# Cell 4: Set up environment variables
import os

# Set basic configs (no GCS needed for initial training)
os.environ['FLASK_PORT'] = '5001'
os.environ['FLASK_DEBUG'] = '0'
os.environ['MODEL_NAME'] = 'sentence-transformers/all-MiniLM-L6-v2'
os.environ['EMBEDDING_DIM'] = '384'
os.environ['MAX_SEQUENCE_LENGTH'] = '512'
os.environ['TRAIN_BATCH_SIZE'] = '16'  # Smaller for Colab
os.environ['EVAL_BATCH_SIZE'] = '32'
os.environ['RANDOM_SEED'] = '42'

# Create .env file
with open('.env', 'w') as f:
    f.write("""
# Model Configuration
MODEL_NAME=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DIM=384
MAX_SEQUENCE_LENGTH=512

# Training Configuration
TRAIN_BATCH_SIZE=16
EVAL_BATCH_SIZE=32
RANDOM_SEED=42

# Flask Configuration
FLASK_PORT=5001
FLASK_DEBUG=0
""")

print("✅ Environment configured")
```

---

### **Step 6: Create Sample Dataset**

```python
# Cell 5: Generate sample training data
import sys
sys.path.insert(0, '/content/ai-resume-screener')

from data.data_loader import create_sample_dataset
import pandas as pd

# Create sample data
df = create_sample_dataset()

print(f"Dataset shape: {df.shape}")
print(f"\nColumns: {df.columns.tolist()}")
print(f"\nFirst few rows:")
print(df.head())

# Save to local
df.to_parquet('data/raw/dataset.parquet', index=False)
print("\n✅ Sample dataset created and saved")
```

**Note**: This creates 100 synthetic resume-job pairs. For real training, you'll need actual data.

---

### **Step 7: Preprocess Data**

```python
# Cell 6: Preprocess the dataset
from data.preprocessing import DataPreprocessor, create_preprocessor_pipeline
from data.data_loader import split_dataset

# Load data
df = pd.read_parquet('data/raw/dataset.parquet')

# Split into train/val/test
train_df, val_df, test_df = split_dataset(df, test_size=0.2, val_size=0.1)

print(f"Train: {len(train_df)} samples")
print(f"Val:   {len(val_df)} samples")
print(f"Test:  {len(test_df)} samples")

# Preprocess
train_df, preprocessor = create_preprocessor_pipeline(train_df, fit=True)
val_df, _ = create_preprocessor_pipeline(val_df, fit=False)
test_df, _ = create_preprocessor_pipeline(test_df, fit=False)

print("\n✅ Data preprocessed successfully")
print(f"New columns: {[col for col in train_df.columns if 'clean' in col or 'num_' in col]}")
```

---

### **Step 8: Generate Embeddings**

```python
# Cell 7: Generate semantic embeddings
from models.embeddings import EmbeddingGenerator
import numpy as np

# Initialize embedding generator (will download model first time)
print("Loading embedding model...")
embedding_generator = EmbeddingGenerator(
    model_name='sentence-transformers/all-MiniLM-L6-v2',
    use_sentence_transformers=True
)

# Generate embeddings for resumes
print("\nGenerating resume embeddings...")
train_resume_emb = embedding_generator.encode(
    train_df['resume_text_clean'].tolist(),
    batch_size=16,
    show_progress=True
)

val_resume_emb = embedding_generator.encode(
    val_df['resume_text_clean'].tolist(),
    batch_size=32
)

test_resume_emb = embedding_generator.encode(
    test_df['resume_text_clean'].tolist(),
    batch_size=32
)

# Generate embeddings for job descriptions
print("\nGenerating job description embeddings...")
train_job_emb = embedding_generator.encode(
    train_df['job_description_clean'].tolist(),
    batch_size=16,
    show_progress=True
)

val_job_emb = embedding_generator.encode(
    val_df['job_description_clean'].tolist(),
    batch_size=32
)

test_job_emb = embedding_generator.encode(
    test_df['job_description_clean'].tolist(),
    batch_size=32
)

print(f"\n✅ Embeddings generated!")
print(f"Resume embedding shape: {train_resume_emb.shape}")
print(f"Job embedding shape: {train_job_emb.shape}")
```

---

### **Step 9: Prepare Training Features**

```python
# Cell 8: Combine embeddings with features
# Add resume embeddings
train_df_emb = pd.DataFrame(
    train_resume_emb,
    columns=[f'resume_emb_{i}' for i in range(train_resume_emb.shape[1])]
)
train_df_job_emb = pd.DataFrame(
    train_job_emb,
    columns=[f'job_emb_{i}' for i in range(train_job_emb.shape[1])]
)
train_df = pd.concat([train_df.reset_index(drop=True), train_df_emb, train_df_job_emb], axis=1)

# Validation
val_df_emb = pd.DataFrame(
    val_resume_emb,
    columns=[f'resume_emb_{i}' for i in range(val_resume_emb.shape[1])]
)
val_df_job_emb = pd.DataFrame(
    val_job_emb,
    columns=[f'job_emb_{i}' for i in range(val_job_emb.shape[1])]
)
val_df = pd.concat([val_df.reset_index(drop=True), val_df_emb, val_df_job_emb], axis=1)

# Test
test_df_emb = pd.DataFrame(
    test_resume_emb,
    columns=[f'resume_emb_{i}' for i in range(test_resume_emb.shape[1])]
)
test_df_job_emb = pd.DataFrame(
    test_job_emb,
    columns=[f'job_emb_{i}' for i in range(test_job_emb.shape[1])]
)
test_df = pd.concat([test_df.reset_index(drop=True), test_df_emb, test_df_job_emb], axis=1)

# Prepare features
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

print(f"Training features shape: {X_train.shape}")
print(f"Validation features shape: {X_val.shape}")
print(f"Test features shape: {X_test.shape}")
print(f"\n✅ Features prepared for training")
```

---

### **Step 10: Train the Model**

```python
# Cell 9: Train LightGBM model
from models.trainer import ResumeScorer

# Initialize model
print("Initializing LightGBM model...")
scorer = ResumeScorer(model_type='lightgbm')

# Train
print("\nTraining model...")
training_history = scorer.train(
    X_train, y_train,
    X_val, y_val,
    feature_names=feature_cols,
    num_iterations=100,
    early_stopping_rounds=10
)

print("\n✅ Training completed!")
```

---

### **Step 11: Evaluate Model**

```python
# Cell 10: Evaluate performance
train_metrics = scorer.evaluate(X_train, y_train)
val_metrics = scorer.evaluate(X_val, y_val)
test_metrics = scorer.evaluate(X_test, y_test)

print("=" * 60)
print("MODEL EVALUATION RESULTS")
print("=" * 60)
print(f"\n📊 Train Metrics:")
print(f"   RMSE: {train_metrics['rmse']:.4f}")
print(f"   MAE:  {train_metrics['mae']:.4f}")
print(f"   R²:   {train_metrics['r2']:.4f}")

print(f"\n📊 Validation Metrics:")
print(f"   RMSE: {val_metrics['rmse']:.4f}")
print(f"   MAE:  {val_metrics['mae']:.4f}")
print(f"   R²:   {val_metrics['r2']:.4f}")

print(f"\n📊 Test Metrics:")
print(f"   RMSE: {test_metrics['rmse']:.4f}")
print(f"   MAE:  {test_metrics['mae']:.4f}")
print(f"   R²:   {test_metrics['r2']:.4f}")
print("=" * 60)
```

---

### **Step 12: Analyze Feature Importance**

```python
# Cell 11: Get feature importance
import matplotlib.pyplot as plt

feature_importance = scorer.get_feature_importance()

# Display top 20 features
print("\n🔍 Top 20 Most Important Features:")
print(feature_importance.head(20).to_string(index=False))

# Plot
plt.figure(figsize=(10, 8))
top_features = feature_importance.head(20)
plt.barh(range(len(top_features)), top_features['importance'])
plt.yticks(range(len(top_features)), top_features['feature'])
plt.xlabel('Importance')
plt.title('Top 20 Feature Importance')
plt.gca().invert_yaxis()
plt.tight_layout()
plt.show()
```

---

### **Step 13: Save Model**

```python
# Cell 12: Save trained model and artifacts
import joblib
from pathlib import Path

# Create directories
Path('models/saved_models').mkdir(parents=True, exist_ok=True)

# Save model
model_path = 'models/saved_models/resume_scorer_lightgbm.txt'
scorer.save_model(model_path)
print(f"✅ Model saved: {model_path}")

# Save preprocessor
preprocessor_path = 'models/saved_models/preprocessor.pkl'
joblib.dump(preprocessor, preprocessor_path)
print(f"✅ Preprocessor saved: {preprocessor_path}")

# Save feature importance
importance_path = 'models/saved_models/feature_importance.csv'
feature_importance.to_csv(importance_path, index=False)
print(f"✅ Feature importance saved: {importance_path}")

# Save embedding generator config
config_path = 'models/saved_models/embedding_config.txt'
with open(config_path, 'w') as f:
    f.write(f"model_name: {embedding_generator.model_name}\n")
    f.write(f"device: {embedding_generator.device}\n")
print(f"✅ Embedding config saved: {config_path}")
```

---

### **Step 14: Test Predictions**

```python
# Cell 13: Test with sample inputs
def predict_resume_match(resume_text, job_description):
    """Make a prediction for resume-job pair"""
    
    # Preprocess text
    from utils.text_utils import clean_text
    resume_clean = clean_text(resume_text, lowercase=True, remove_punctuation=False)
    job_clean = clean_text(job_description, lowercase=True, remove_punctuation=False)
    
    # Generate embeddings
    resume_emb = embedding_generator.encode([resume_clean], batch_size=1)
    job_emb = embedding_generator.encode([job_clean], batch_size=1)
    
    # Combine features (simplified - you'd extract all features in production)
    features = np.concatenate([resume_emb[0], job_emb[0]])
    
    # Pad/truncate to match training feature count
    if len(features) < X_train.shape[1]:
        features = np.pad(features, (0, X_train.shape[1] - len(features)))
    else:
        features = features[:X_train.shape[1]]
    
    # Predict
    score = scorer.predict(features.reshape(1, -1))[0]
    
    # Generate feedback
    if score >= 0.85:
        feedback = "Excellent Match! Highly recommended candidate."
    elif score >= 0.70:
        feedback = "Good Match. Strong candidate worth interviewing."
    elif score >= 0.50:
        feedback = "Fair Match. Consider for entry-level positions."
    else:
        feedback = "Poor Match. Skills don't align well with requirements."
    
    return score, feedback

# Test examples
test_cases = [
    {
        'resume': 'Python developer with 5 years ML experience. Expert in TensorFlow, PyTorch, scikit-learn.',
        'job': 'Looking for Python developer with ML experience. TensorFlow and PyTorch required.'
    },
    {
        'resume': 'Frontend developer with React and JavaScript. 3 years experience building web apps.',
        'job': 'Backend Python developer needed. Must know Django, PostgreSQL, APIs.'
    }
]

print("=" * 80)
print("TESTING PREDICTIONS")
print("=" * 80)

for i, test in enumerate(test_cases, 1):
    score, feedback = predict_resume_match(test['resume'], test['job'])
    print(f"\n📄 Test Case {i}:")
    print(f"Resume: {test['resume'][:60]}...")
    print(f"Job: {test['job'][:60]}...")
    print(f"Match Score: {score:.3f}")
    print(f"Feedback: {feedback}")
    print("-" * 80)
```

---

### **Step 15: Download Trained Model**

```python
# Cell 14: Compress and download model files
import shutil

# Create archive
shutil.make_archive('trained_models', 'zip', 'models/saved_models')

# Download
from google.colab import files
files.download('trained_models.zip')

print("✅ Model files downloaded!")
print("\nDownloaded files include:")
print("  - resume_scorer_lightgbm.txt (trained model)")
print("  - preprocessor.pkl (data preprocessor)")
print("  - feature_importance.csv (feature rankings)")
print("  - embedding_config.txt (model configuration)")
```

---

## 🎯 Next Steps After Training

### 1. **Test the Flask API Locally**

After downloading the trained model:

1. Extract `trained_models.zip` to your local `models/saved_models/` folder
2. Run API: `python api/app.py`
3. Test endpoints:
   ```bash
   curl http://localhost:5001/health
   curl -X POST http://localhost:5001/api/predict \
     -H "Content-Type: application/json" \
     -d '{"resume_text": "...", "job_description": "..."}'
   ```

### 2. **Set Up Frontend**

```bash
cd frontend
npm install
npm start
```

Visit http://localhost:3000

### 3. **Deploy with Docker**

```bash
docker-compose up -d
```

### 4. **Enable MLOps (Optional)**

Once basic system works:

```bash
# Install MLOps tools
pip install mlflow dvc apache-airflow

# Start MLflow
mlflow server --host 0.0.0.0 --port 5000

# Configure DVC with GCS
dvc init
dvc remote add -d gcs_storage gs://your-bucket/dvc-storage
```

---

## 🐛 Troubleshooting

### Issue: Out of Memory in Colab

**Solution**: Reduce batch size
```python
os.environ['TRAIN_BATCH_SIZE'] = '8'
os.environ['EVAL_BATCH_SIZE'] = '16'
```

### Issue: Model download fails

**Solution**: Use alternate model
```python
embedding_generator = EmbeddingGenerator(
    model_name='sentence-transformers/paraphrase-MiniLM-L6-v2'
)
```

### Issue: Import errors

**Solution**: Restart runtime and reinstall
```python
!pip install --upgrade --force-reinstall <package>
```

---

## 📊 Expected Results

With sample data (100 synthetic samples):
- **Training Time**: 2-3 minutes
- **RMSE**: 0.04-0.06
- **R² Score**: 0.85-0.92
- **Inference Time**: <200ms per resume

**Note**: Real-world performance depends on:
1. Dataset size and quality
2. Feature engineering
3. Hyperparameter tuning
4. Model selection

---

## 🔄 Complete Training Pipeline (All-in-One)

```python
# Cell 15: Run complete pipeline end-to-end
# This combines all steps above into one execution

import sys
sys.path.insert(0, '/content/ai-resume-screener')

from models.train_model import train_pipeline

# Run full training pipeline
results = train_pipeline(
    use_sample_data=True,       # Use synthetic data
    model_type='lightgbm',      # LightGBM or XGBoost
    save_to_gcs=False,          # Don't upload to cloud yet
    mlflow_tracking=False       # Skip MLflow for now
)

print("\n" + "=" * 80)
print("✅ TRAINING PIPELINE COMPLETED!")
print("=" * 80)
print(f"\n📊 Final Test Metrics:")
print(f"   RMSE: {results['test_metrics']['rmse']:.4f}")
print(f"   R²:   {results['test_metrics']['r2']:.4f}")
print(f"\n💾 Model saved to: {results['model_path']}")
print("=" * 80)
```

---

## 📚 Additional Resources

- **Documentation**: See `README.md`, `PROJECT_SUMMARY.md`
- **API Guide**: See `api/app.py` for endpoint details
- **Frontend**: See `FRONTEND_GUIDE.md`
- **Deployment**: See `docker-compose.yml`

---

## 🎓 Learning Notes

This project demonstrates:

1. **NLP Pipeline**: Text preprocessing → Embeddings → Feature engineering
2. **ML Training**: Data splitting → Model training → Evaluation → Tuning
3. **MLOps**: Experiment tracking → Model versioning → Automated workflows
4. **Production**: API development → Containerization → Cloud deployment

**Perfect for**: Machine Learning portfolio, MLOps learning, Resume screening automation

---

## ⚠️ Important Notes

- **Current State**: Skeleton project with sample data
- **Production Ready**: NO - needs real data, testing, optimization
- **Cloud Dependencies**: Optional (GCS, MLflow, DVC can be added later)
- **GPU Recommended**: For faster embedding generation
- **Dataset**: Sample data is synthetic - replace with real resumes

---

**Happy Training! 🚀**

For issues or questions, check the project documentation or create an issue on GitHub.
