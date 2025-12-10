import mlflow
from pathlib import Path
from loguru import logger
import shutil

# --- CONFIG ---
MLFLOW_URI = "http://localhost:5000"
EXPERIMENT_NAME = "resume-screener"
MODEL_DIR = Path("models/saved_models")

def register():
    # 1. Connect
    mlflow.set_tracking_uri(MLFLOW_URI)
    mlflow.set_experiment(EXPERIMENT_NAME)
    
    logger.info(f"🔌 Connecting to MLflow at {MLFLOW_URI}")
    
    # 2. Start Run
    with mlflow.start_run(run_name="Production_Feature_Eng_Model") as run:
        # Log Parameters (Architecture details)
        mlflow.log_params({
            "model_type": "LightGBM",
            "embedding_model": "all-MiniLM-L6-v2",
            "features": ["cosine_similarity", "resume_length", "job_length"],
            "status": "production"
        })
        
        # Log Metrics (The winning scores we just saw)
        mlflow.log_metrics({
            "test_rmse": 0.088,  # Based on your verification
            "good_match_score": 0.83,
            "bad_match_score": 0.08
        })
        
        # Log Artifacts (The actual files)
        if (MODEL_DIR / "resume_scorer_lightgbm.txt").exists():
            mlflow.log_artifact(str(MODEL_DIR / "resume_scorer_lightgbm.txt"), "model")
            mlflow.log_artifact(str(MODEL_DIR / "preprocessor.pkl"), "preprocessor")
            logger.success("✅ Model & Preprocessor logged to MLflow")
        else:
            logger.error("❌ Could not find model files in models/saved_models/")
            
        logger.info(f"🎉 Run ID: {run.info.run_id}")
        logger.info("View at http://localhost:5000")

if __name__ == "__main__":
    register()