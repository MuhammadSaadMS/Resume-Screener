# Project Summary: AI-Powered Resume Screener

## Overview
A complete, production-ready MLOps-enabled web application for automated resume screening using state-of-the-art NLP and machine learning techniques.

## Technology Stack

### Machine Learning
- **Embeddings**: Transformer models (DistilBERT/Sentence-BERT) for semantic text understanding
- **Scoring Models**: LightGBM and XGBoost for accurate match prediction
- **Libraries**: PyTorch, Transformers, Scikit-learn

### MLOps
- **Experiment Tracking**: MLflow for logging experiments, metrics, and models
- **Data Versioning**: DVC (Data Version Control) for datasets and model versioning
- **Orchestration**: Apache Airflow for automated ML pipelines
- **Model Registry**: MLflow Model Registry for model lifecycle management

### Cloud & Storage
- **Cloud Platform**: Google Cloud Platform (GCP)
- **Storage**: Google Cloud Storage (GCS) for datasets and model artifacts
- **Authentication**: GCP Service Account credentials

### Backend & API
- **Framework**: Flask for REST API
- **Server**: Gunicorn for production deployment
- **CORS**: Flask-CORS for cross-origin requests
- **PDF Processing**: PyPDF2 and pdfplumber for resume parsing

### DevOps
- **Containerization**: Docker for consistent environments
- **Orchestration**: Docker Compose for multi-container setup
- **Version Control**: Git for code versioning

## Key Features

### 1. Data Pipeline
- Load datasets from GCS using pandas and pyarrow
- Automated data validation and quality checks
- Text preprocessing and feature engineering
- Train/validation/test splitting with stratification

### 2. Model Training
- Generate semantic embeddings using transformer models
- Train gradient boosting models (LightGBM/XGBoost)
- Hyperparameter tuning support
- Feature importance analysis
- Model evaluation with multiple metrics (RMSE, MAE, R2)

### 3. MLflow Integration
- Automatic experiment tracking
- Parameter and metric logging
- Model artifact storage on GCS
- Model versioning and registry
- Visualization of training metrics

### 4. DVC Workflow
- Dataset version control
- Model artifact versioning
- GCS remote storage integration
- Reproducible pipeline stages
- Collaboration-friendly workflows

### 5. Flask API
**Endpoints:**
- `GET /health` - Health check
- `POST /api/screen-resume` - Screen single resume (PDF/text)
- `POST /api/predict` - Predict with text inputs
- `POST /api/batch-screen` - Batch screening of multiple resumes

**Features:**
- File upload support (PDF and text)
- Real-time predictions
- Match score and feedback generation
- Batch processing capability

### 6. Airflow DAG
**Pipeline Steps:**
1. Load and validate data from GCS
2. Preprocess and feature engineering
3. Train model with MLflow tracking
4. Evaluate model performance
5. Deploy model if metrics meet threshold
6. Send completion notification

**Scheduling:** Weekly automated runs with configurable schedule

### 7. Docker Deployment
**Services:**
- Flask API (port 5001)
- MLflow server (port 5000)
- Airflow webserver (port 8080)
- Airflow scheduler

**Features:**
- One-command deployment
- Volume mounts for persistence
- Health checks
- Automatic restart policies

## Project Structure

```
ai-resume-screener/
├── api/                      # Flask REST API
├── data/                     # Data loading & preprocessing
├── models/                   # ML models & training
├── utils/                    # Utility functions
├── config/                   # Configuration
├── airflow/dags/            # Airflow workflows
├── tests/                    # Unit tests
├── notebooks/               # Jupyter notebooks
├── Dockerfile              # Container definition
├── docker-compose.yml      # Multi-service orchestration
├── requirements.txt        # Python dependencies
└── README.md              # Documentation
```

## Modular Design

### Data Module (`data/`)
- `data_loader.py`: GCS integration, dataset loading
- `preprocessing.py`: Text cleaning, feature engineering, scaling

### Models Module (`models/`)
- `embeddings.py`: Transformer-based embedding generation
- `trainer.py`: LightGBM/XGBoost model training
- `mlflow_tracker.py`: MLflow experiment tracking
- `train_model.py`: End-to-end training pipeline

### Utils Module (`utils/`)
- `gcs_utils.py`: Google Cloud Storage operations
- `text_utils.py`: NLP and text processing
- `logger.py`: Structured logging setup

### API Module (`api/`)
- `app.py`: Flask application with endpoints

### Config Module (`config/`)
- `config.py`: Centralized configuration management

## Usage Examples

### 1. Quick Start
```bash
# Setup
python init_project.py

# Train model with sample data
python example.py

# Start API
python api/app.py
```

### 2. Training with Custom Data
```python
from models import train_pipeline

results = train_pipeline(
    use_sample_data=False,
    model_type='lightgbm',
    save_to_gcs=True,
    mlflow_tracking=True
)
```

### 3. Making Predictions
```python
from models import EmbeddingGenerator, ResumeScorer

# Generate embeddings
generator = EmbeddingGenerator()
resume_emb = generator.encode(resume_text)
job_emb = generator.encode(job_description)

# Score
scorer = ResumeScorer()
scorer.load_model("models/saved_models/model.txt")
score = scorer.predict(features)
```

### 4. API Usage
```bash
# Screen resume
curl -X POST http://localhost:5001/api/screen-resume \
  -F "resume_file=@resume.pdf" \
  -F "job_description=Python developer..."

# Batch screening
curl -X POST http://localhost:5001/api/batch-screen \
  -F "resume_files=@resume1.pdf" \
  -F "resume_files=@resume2.pdf" \
  -F "job_description=..."
```

### 5. DVC Workflow
```bash
# Initialize
dvc init
dvc remote add -d gcs_storage gs://bucket/dvc-storage

# Track data
dvc add data/raw/dataset.parquet
git add data/raw/dataset.parquet.dvc
git commit -m "Add dataset"
dvc push

# Pull data
dvc pull
```

### 6. Docker Deployment
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

## Testing

```bash
# Run all tests
pytest tests/

# With coverage
pytest --cov=. tests/

# Specific test
pytest tests/test_models.py
```

## Configuration

Key settings in `.env`:
- GCS credentials and bucket configuration
- MLflow tracking URI and experiment name
- Model parameters (embedding dimension, batch size)
- Flask configuration (port, debug mode)
- Airflow settings

## Best Practices Implemented

1. **Modular Architecture**: Separation of concerns across modules
2. **Configuration Management**: Centralized config with environment variables
3. **Logging**: Structured logging with loguru
4. **Error Handling**: Comprehensive exception handling
5. **Type Hints**: Type annotations for better code quality
6. **Documentation**: Inline docstrings and comprehensive README
7. **Testing**: Unit tests for core functionality
8. **Version Control**: Git for code, DVC for data/models
9. **Containerization**: Docker for reproducibility
10. **CI/CD Ready**: Structured for easy integration with CI/CD pipelines

## Performance Considerations

- **Batch Processing**: Efficient batch inference for multiple resumes
- **Caching**: Local caching of datasets to reduce GCS calls
- **Model Optimization**: Feature selection and model compression
- **API Performance**: Gunicorn with multiple workers
- **Resource Management**: Configurable batch sizes and memory limits

## Security

- Environment variable management for sensitive credentials
- GCS authentication via service accounts
- API input validation and sanitization
- File size limits for uploads
- Docker security best practices

## Scalability

- **Horizontal Scaling**: Multiple API workers with Gunicorn
- **Cloud Storage**: Scalable GCS for data and models
- **Batch Processing**: Efficient handling of multiple resumes
- **Caching Strategy**: Reduce redundant operations
- **Async Support**: Ready for async task queues (Celery)

## Future Enhancements

1. **Web Interface**: React/Vue.js frontend
2. **Advanced NLP**: Fine-tuning transformers on domain data
3. **Real-time Monitoring**: Prometheus + Grafana
4. **A/B Testing**: Model comparison framework
5. **Feedback Loop**: Active learning from user feedback
6. **Multi-language Support**: International resume screening
7. **Skills Extraction**: NER for automated skill detection
8. **Candidate Ranking**: Advanced ranking algorithms

## Documentation

- `README.md`: Comprehensive project documentation
- `QUICKSTART.md`: Quick setup guide
- Inline code documentation with docstrings
- API endpoint documentation
- DVC pipeline documentation
- Airflow DAG documentation

## Support & Maintenance

- Unit tests for core functionality
- Integration tests for API endpoints
- Logging for debugging and monitoring
- Health checks for service monitoring
- Automated pipeline for continuous improvement

---

**Status**: Production-ready with complete MLOps implementation
**License**: MIT
**Contributors**: Open for contributions
