# AI-Powered Resume Screener

A complete MLOps-enabled web application for automated resume screening using transformer-based embeddings, gradient boosting models, and modern DevOps practices.

## 🚀 Features

- **AI-Powered Matching**: Uses DistilBERT/Sentence-BERT for semantic understanding
- **Gradient Boosting Models**: LightGBM/XGBoost for accurate scoring
- **MLOps Pipeline**: Complete experiment tracking and model versioning
- **Cloud Storage**: GCS integration for datasets and model artifacts
- **Automated Workflows**: Airflow DAG for end-to-end ML pipeline
- **REST API**: Flask-based API for resume screening
- **Containerized**: Docker & Docker Compose for easy deployment

## 📁 Project Structure

```
ai-resume-screener/
├── api/                    # Flask API
│   ├── app.py             # Main API endpoints
│   └── __init__.py
├── data/                   # Data loading & preprocessing
│   ├── data_loader.py     # GCS data loading
│   ├── preprocessing.py   # Data preprocessing pipeline
│   └── __init__.py
├── models/                 # ML models
│   ├── embeddings.py      # Transformer embeddings
│   ├── trainer.py         # LightGBM/XGBoost trainer
│   ├── mlflow_tracker.py  # MLflow integration
│   ├── train_model.py     # Complete training pipeline
│   └── __init__.py
├── utils/                  # Utilities
│   ├── gcs_utils.py       # Google Cloud Storage helpers
│   ├── text_utils.py      # Text processing utilities
│   ├── logger.py          # Logging configuration
│   └── __init__.py
├── config/                 # Configuration
│   └── config.py          # Central configuration
├── airflow/               # Airflow orchestration
│   └── dags/
│       └── resume_screener_dag.py  # ML pipeline DAG
├── notebooks/             # Jupyter notebooks for exploration
├── tests/                 # Unit tests
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Multi-container setup
├── requirements.txt      # Python dependencies
├── .env.example         # Environment variables template
├── .gitignore           # Git ignore rules
├── .dvcignore          # DVC ignore rules
└── README.md           # This file
```

## 🛠️ Setup Instructions

### Prerequisites

- Python 3.9+
- Docker & Docker Compose
- Google Cloud Platform account
- GCS bucket for data and models

### 1. Clone the Repository

```bash
git clone <repository-url>
cd ai-resume-screener
```

### 2. Environment Setup

Copy the environment template and configure:

```bash
cp .env.example .env
```

Edit `.env` with your configurations:

```env
# GCS Configuration
GCS_BUCKET_NAME=your-bucket-name
GCS_PROJECT_ID=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=path/to/service-account-key.json
GCS_DATASET_PATH=gs://your-bucket/data/resumes.parquet

# MLflow
MLFLOW_TRACKING_URI=http://localhost:5000
MLFLOW_EXPERIMENT_NAME=resume-screener
MLFLOW_ARTIFACT_LOCATION=gs://your-bucket/mlflow-artifacts/

# DVC
DVC_REMOTE_URL=gs://your-bucket/dvc-storage
```

### 3. Local Installation

Create virtual environment and install dependencies:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Google Cloud Setup

```bash
# Authenticate with GCP
gcloud auth login
gcloud config set project YOUR_PROJECT_ID

# Create GCS bucket
gsutil mb gs://your-bucket-name

# Upload your dataset
gsutil cp local_data.parquet gs://your-bucket-name/data/resumes.parquet
```

## 🎯 Usage

### Training the Model

#### Option 1: Run training script directly

```bash
python models/train_model.py
```

#### Option 2: Use sample data for testing

```python
from models import train_pipeline

# Train with sample data
results = train_pipeline(
    use_sample_data=True,
    model_type='lightgbm',
    mlflow_tracking=True
)
```

### Running the API

#### Local Development

```bash
python api/app.py
```

The API will be available at `http://localhost:5001`

#### API Endpoints

**Health Check:**
```bash
curl http://localhost:5001/health
```

**Screen Resume:**
```bash
curl -X POST http://localhost:5001/api/screen-resume \
  -F "resume_file=@resume.pdf" \
  -F "job_description=Python developer with ML experience..."
```

**Batch Screening:**
```bash
curl -X POST http://localhost:5001/api/batch-screen \
  -F "resume_files=@resume1.pdf" \
  -F "resume_files=@resume2.pdf" \
  -F "job_description=Looking for experienced developers..."
```

**Text-based Prediction:**
```bash
curl -X POST http://localhost:5001/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "resume_text": "Python developer with 5 years experience...",
    "job_description": "Looking for Python developer..."
  }'
```

## 🐳 Docker Deployment

### Build and Run with Docker Compose

```bash
# Build images
docker-compose build

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Services

After running `docker-compose up`, the following services will be available:

- **Flask API**: http://localhost:5001
- **MLflow UI**: http://localhost:5000
- **Airflow UI**: http://localhost:8080 (username: admin, password: admin)

### Running Individual Containers

```bash
# Build Docker image
docker build -t resume-screener .

# Run Flask API
docker run -p 5001:5001 --env-file .env resume-screener

# Run MLflow server
docker run -p 5000:5000 resume-screener \
  mlflow server --host 0.0.0.0 --port 5000
```

## 📊 MLflow Experiment Tracking

### Start MLflow Server

```bash
mlflow server \
  --host 0.0.0.0 \
  --port 5000 \
  --backend-store-uri sqlite:///mlflow.db \
  --default-artifact-root gs://your-bucket/mlflow-artifacts/
```

### Access MLflow UI

Navigate to http://localhost:5000 to:
- View experiment runs
- Compare model metrics
- Visualize training curves
- Download model artifacts

### Logging Experiments

```python
from models import MLflowTracker

# Initialize tracker
tracker = MLflowTracker()

# Start run
with tracker.start_run(run_name="my_experiment"):
    # Log parameters
    tracker.log_params({"learning_rate": 0.01, "n_estimators": 100})
    
    # Log metrics
    tracker.log_metrics({"rmse": 0.15, "r2": 0.85})
    
    # Log model
    tracker.log_model(model, "model", model_type="lightgbm")
```

## 📦 DVC for Data & Model Versioning

### Initialize DVC

```bash
# Initialize DVC
dvc init

# Configure GCS remote
dvc remote add -d gcs_storage gs://your-bucket/dvc-storage
dvc remote modify gcs_storage projectname your-project-id
```

### Track Data with DVC

```bash
# Add dataset to DVC
dvc add data/raw/resumes.parquet

# Commit DVC files
git add data/raw/resumes.parquet.dvc data/.gitignore
git commit -m "Add dataset to DVC"

# Push data to remote
dvc push
```

### Track Models with DVC

```bash
# Add model to DVC
dvc add models/saved_models/resume_scorer_lightgbm.txt

# Commit and push
git add models/saved_models/resume_scorer_lightgbm.txt.dvc
git commit -m "Add trained model"
dvc push
```

### Pull Data/Models

```bash
# Pull latest data and models
dvc pull
```

### Versioning Workflow

```bash
# Make changes to data or retrain model
python models/train_model.py

# Add changes to DVC
dvc add data/processed/train.parquet
dvc add models/saved_models/resume_scorer_lightgbm.txt

# Commit to git
git add .
git commit -m "Updated model v2"

# Push data to DVC remote
dvc push

# Push code to git
git push
```

## ✈️ Airflow DAG

### Setup Airflow

```bash
# Set Airflow home
export AIRFLOW_HOME=$(pwd)/airflow

# Initialize database
airflow db init

# Create admin user
airflow users create \
  --username admin \
  --password admin \
  --firstname Admin \
  --lastname User \
  --role Admin \
  --email admin@example.com
```

### Run Airflow

```bash
# Start webserver
airflow webserver --port 8080

# Start scheduler (in another terminal)
airflow scheduler
```

### Access Airflow UI

Navigate to http://localhost:8080 (username: admin, password: admin)

### DAG Overview

The `resume_screener_pipeline` DAG automates:

1. **Load & Validate Data**: Load dataset from GCS and validate schema
2. **Preprocess Data**: Clean text, generate features, split data
3. **Train Model**: Train LightGBM model with embeddings
4. **Evaluate Model**: Calculate metrics and generate reports
5. **Deploy Model**: Copy model to production if metrics meet threshold
6. **Send Notification**: Notify about pipeline completion

### Trigger DAG Manually

```bash
# Trigger DAG
airflow dags trigger resume_screener_pipeline

# View DAG runs
airflow dags list-runs -d resume_screener_pipeline
```

## 📈 Model Architecture

### 1. Embedding Generation

```python
from models import EmbeddingGenerator

# Initialize generator
generator = EmbeddingGenerator(model_name="distilbert-base-uncased")

# Generate embeddings
resume_embedding = generator.encode("Python developer with ML experience...")
job_embedding = generator.encode("Looking for Python developer...")

# Compute similarity
similarity = generator.compute_similarity(resume_embedding, job_embedding)
```

### 2. Model Training

```python
from models import ResumeScorer

# Initialize scorer
scorer = ResumeScorer(model_type='lightgbm')

# Train
scorer.train(X_train, y_train, X_val, y_val)

# Evaluate
metrics = scorer.evaluate(X_test, y_test)

# Predict
predictions = scorer.predict(X_new)
```

## 🧪 Testing

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=. tests/

# Run specific test file
pytest tests/test_models.py
```

## 📝 Example Workflow

### End-to-End Example

```python
# 1. Load data from GCS
from data import load_dataset_from_gcs
df = load_dataset_from_gcs()

# 2. Preprocess
from data import create_preprocessor_pipeline
df_processed, preprocessor = create_preprocessor_pipeline(df)

# 3. Generate embeddings
from models import EmbeddingGenerator
generator = EmbeddingGenerator()
embeddings = generator.encode(df['resume_text'].tolist())

# 4. Train model
from models import train_pipeline
results = train_pipeline(use_sample_data=False, mlflow_tracking=True)

# 5. Make predictions via API
import requests
response = requests.post(
    'http://localhost:5001/api/predict',
    json={
        'resume_text': 'Python developer...',
        'job_description': 'Looking for...'
    }
)
print(response.json())
```

## 🔧 Configuration

Key configuration options in `config/config.py`:

- **MODEL_NAME**: Transformer model (default: distilbert-base-uncased)
- **EMBEDDING_DIM**: Embedding dimension (default: 768)
- **MAX_SEQUENCE_LENGTH**: Max tokens (default: 512)
- **TRAIN_BATCH_SIZE**: Training batch size (default: 32)
- **MATCH_THRESHOLDS**: Scoring thresholds

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- Hugging Face Transformers
- LightGBM & XGBoost
- MLflow
- DVC
- Apache Airflow
- Flask

## 📞 Support

For issues and questions, please open an issue on GitHub.

---

**Built with ❤️ for better hiring decisions**
