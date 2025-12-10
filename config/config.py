"""
Configuration module for AI Resume Screener
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
MODELS_DIR = PROJECT_ROOT / "models"
LOGS_DIR = PROJECT_ROOT / "logs"

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
MODELS_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Google Cloud Configuration
GCS_BUCKET_NAME = os.getenv("GCS_BUCKET_NAME", "your-gcs-bucket-name")
GCS_PROJECT_ID = os.getenv("GCS_PROJECT_ID", "your-gcp-project-id")
GOOGLE_APPLICATION_CREDENTIALS = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
GCS_DATASET_PATH = os.getenv("GCS_DATASET_PATH", f"gs://{GCS_BUCKET_NAME}/data/resumes_dataset.parquet")
GCS_MODEL_PATH = os.getenv("GCS_MODEL_PATH", f"gs://{GCS_BUCKET_NAME}/models/")

# MLflow Configuration
MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000")
MLFLOW_EXPERIMENT_NAME = os.getenv("MLFLOW_EXPERIMENT_NAME", "resume-screener")
MLFLOW_ARTIFACT_LOCATION = os.getenv("MLFLOW_ARTIFACT_LOCATION", f"gs://{GCS_BUCKET_NAME}/mlflow-artifacts/")

# DVC Configuration
DVC_REMOTE_URL = os.getenv("DVC_REMOTE_URL", f"gs://{GCS_BUCKET_NAME}/dvc-storage")

# Model Configuration
MODEL_NAME = os.getenv("MODEL_NAME", "distilbert-base-uncased")
EMBEDDING_DIM = int(os.getenv("EMBEDDING_DIM", "768"))
MAX_SEQUENCE_LENGTH = int(os.getenv("MAX_SEQUENCE_LENGTH", "512"))

# Training Configuration
TRAIN_BATCH_SIZE = int(os.getenv("TRAIN_BATCH_SIZE", "32"))
EVAL_BATCH_SIZE = int(os.getenv("EVAL_BATCH_SIZE", "64"))
LEARNING_RATE = float(os.getenv("LEARNING_RATE", "2e-5"))
NUM_EPOCHS = int(os.getenv("NUM_EPOCHS", "10"))
RANDOM_SEED = int(os.getenv("RANDOM_SEED", "42"))

# Flask Configuration
FLASK_PORT = int(os.getenv("FLASK_PORT", "5001"))
FLASK_DEBUG = os.getenv("FLASK_DEBUG", "1") == "1"

# Feature Configuration
FEATURES = {
    "text_features": ["resume_text", "job_description"],
    "embedding_features": ["resume_embedding", "job_embedding"],
    "numeric_features": ["years_experience", "education_level", "skills_match"],
    "target": "match_score"
}

# Scoring Thresholds
MATCH_THRESHOLDS = {
    "excellent": 0.85,
    "good": 0.70,
    "fair": 0.50,
    "poor": 0.0
}

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
