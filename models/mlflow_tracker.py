"""
MLflow integration for experiment tracking and model management
"""
import mlflow
import mlflow.sklearn
import mlflow.lightgbm
import mlflow.xgboost
from typing import Dict, Any, Optional
from pathlib import Path
import numpy as np
from loguru import logger
import config.config as cfg
from utils.gcs_utils import GCSClient


class MLflowTracker:
    """MLflow experiment tracker"""
    
    def __init__(
        self,
        experiment_name: Optional[str] = None,
        tracking_uri: Optional[str] = None,
        artifact_location: Optional[str] = None
    ):
        """
        Initialize MLflow tracker
        
        Args:
            experiment_name: Name of the experiment
            tracking_uri: MLflow tracking URI
            artifact_location: Artifact storage location (GCS path)
        """
        self.experiment_name = experiment_name or cfg.MLFLOW_EXPERIMENT_NAME
        self.tracking_uri = tracking_uri or cfg.MLFLOW_TRACKING_URI
        self.artifact_location = artifact_location or cfg.MLFLOW_ARTIFACT_LOCATION
        
        # Set tracking URI
        mlflow.set_tracking_uri(self.tracking_uri)
        logger.info(f"MLflow tracking URI: {self.tracking_uri}")
        
        # Create or get experiment
        experiment = mlflow.get_experiment_by_name(self.experiment_name)
        if experiment is None:
            experiment_id = mlflow.create_experiment(
                self.experiment_name,
                artifact_location=self.artifact_location
            )
            logger.info(f"Created experiment: {self.experiment_name} (ID: {experiment_id})")
        else:
            experiment_id = experiment.experiment_id
            logger.info(f"Using existing experiment: {self.experiment_name} (ID: {experiment_id})")
        
        mlflow.set_experiment(self.experiment_name)
        self.experiment_id = experiment_id
        self.run_id = None
    
    def start_run(self, run_name: Optional[str] = None, tags: Optional[Dict[str, str]] = None):
        """
        Start MLflow run
        
        Args:
            run_name: Name of the run
            tags: Dictionary of tags
        """
        self.run = mlflow.start_run(run_name=run_name, tags=tags)
        self.run_id = self.run.info.run_id
        logger.info(f"Started MLflow run: {self.run_id}")
        return self.run
    
    def log_params(self, params: Dict[str, Any]):
        """
        Log parameters
        
        Args:
            params: Dictionary of parameters
        """
        for key, value in params.items():
            try:
                mlflow.log_param(key, value)
            except Exception as e:
                logger.warning(f"Could not log param {key}: {e}")
        
        logger.info(f"Logged {len(params)} parameters")
    
    def log_metrics(self, metrics: Dict[str, float], step: Optional[int] = None):
        """
        Log metrics
        
        Args:
            metrics: Dictionary of metrics
            step: Step number
        """
        for key, value in metrics.items():
            mlflow.log_metric(key, value, step=step)
        
        logger.info(f"Logged {len(metrics)} metrics")
    
    def log_artifact(self, local_path: str, artifact_path: Optional[str] = None):
        """
        Log artifact
        
        Args:
            local_path: Local path to artifact
            artifact_path: Path within artifact store
        """
        mlflow.log_artifact(local_path, artifact_path)
        logger.info(f"Logged artifact: {local_path}")
    
    def log_dict(self, dictionary: Dict[str, Any], filename: str):
        """
        Log dictionary as JSON artifact
        
        Args:
            dictionary: Dictionary to log
            filename: Name of the file
        """
        mlflow.log_dict(dictionary, filename)
        logger.info(f"Logged dictionary: {filename}")
    
    def log_model(
        self,
        model: Any,
        artifact_path: str,
        model_type: str = 'lightgbm',
        signature: Optional[Any] = None,
        input_example: Optional[np.ndarray] = None
    ):
        """
        Log model to MLflow
        
        Args:
            model: Trained model
            artifact_path: Path within artifact store
            model_type: Type of model ('lightgbm', 'xgboost', 'sklearn')
            signature: Model signature
            input_example: Example input
        """
        logger.info(f"Logging {model_type} model")
        
        if model_type == 'lightgbm':
            mlflow.lightgbm.log_model(
                model,
                artifact_path,
                signature=signature,
                input_example=input_example
            )
        elif model_type == 'xgboost':
            mlflow.xgboost.log_model(
                model,
                artifact_path,
                signature=signature,
                input_example=input_example
            )
        elif model_type == 'sklearn':
            mlflow.sklearn.log_model(
                model,
                artifact_path,
                signature=signature,
                input_example=input_example
            )
        else:
            mlflow.log_artifact(model, artifact_path)
        
        logger.success(f"Model logged to {artifact_path}")
    
    def register_model(
        self,
        model_uri: str,
        model_name: str,
        tags: Optional[Dict[str, str]] = None
    ):
        """
        Register model to MLflow Model Registry
        
        Args:
            model_uri: URI of the model
            model_name: Name for the model
            tags: Dictionary of tags
        """
        result = mlflow.register_model(model_uri, model_name, tags=tags)
        logger.info(f"Registered model: {model_name} (version {result.version})")
        return result
    
    def end_run(self):
        """End MLflow run"""
        mlflow.end_run()
        logger.info("Ended MLflow run")
    
    def log_training_run(
        self,
        model: Any,
        params: Dict[str, Any],
        metrics: Dict[str, float],
        model_type: str = 'lightgbm',
        run_name: Optional[str] = None,
        tags: Optional[Dict[str, str]] = None,
        artifacts: Optional[Dict[str, str]] = None
    ) -> str:
        """
        Complete logging for a training run
        
        Args:
            model: Trained model
            params: Training parameters
            metrics: Evaluation metrics
            model_type: Type of model
            run_name: Name of the run
            tags: Dictionary of tags
            artifacts: Dictionary of artifact paths
            
        Returns:
            Run ID
        """
        with self.start_run(run_name=run_name, tags=tags):
            # Log parameters
            self.log_params(params)
            
            # Log metrics
            self.log_metrics(metrics)
            
            # Log model
            self.log_model(model, "model", model_type=model_type)
            
            # Log additional artifacts
            if artifacts:
                for name, path in artifacts.items():
                    self.log_artifact(path, name)
            
            run_id = self.run_id
        
        logger.success(f"Completed logging for run: {run_id}")
        return run_id


def save_model_to_gcs(
    local_model_path: Path,
    gcs_path: str,
    model_name: str
):
    """
    Save model artifacts to GCS
    
    Args:
        local_model_path: Local path to model file
        gcs_path: GCS destination path (without gs://)
        model_name: Name of the model
    """
    logger.info(f"Saving model {model_name} to GCS")
    
    gcs_client = GCSClient()
    
    # Upload model file
    model_gcs_path = f"{gcs_path}/{model_name}"
    gcs_client.upload_file(local_model_path, model_gcs_path)
    
    # Upload metadata if exists
    metadata_path = local_model_path.parent / f"{local_model_path.stem}_metadata.pkl"
    if metadata_path.exists():
        metadata_gcs_path = f"{gcs_path}/{local_model_path.stem}_metadata.pkl"
        gcs_client.upload_file(metadata_path, metadata_gcs_path)
    
    logger.success(f"Model saved to gs://{gcs_client.bucket_name}/{model_gcs_path}")


def load_model_from_gcs(
    gcs_path: str,
    model_name: str,
    local_dir: Path
) -> Path:
    """
    Load model from GCS
    
    Args:
        gcs_path: GCS path (without gs://)
        model_name: Name of the model
        local_dir: Local directory to download to
        
    Returns:
        Path to downloaded model
    """
    logger.info(f"Loading model {model_name} from GCS")
    
    gcs_client = GCSClient()
    
    # Download model file
    model_gcs_path = f"{gcs_path}/{model_name}"
    local_model_path = local_dir / model_name
    gcs_client.download_file(model_gcs_path, local_model_path)
    
    # Download metadata if exists
    metadata_gcs_path = f"{gcs_path}/{Path(model_name).stem}_metadata.pkl"
    if gcs_client.blob_exists(metadata_gcs_path):
        local_metadata_path = local_dir / f"{Path(model_name).stem}_metadata.pkl"
        gcs_client.download_file(metadata_gcs_path, local_metadata_path)
    
    logger.success(f"Model loaded to {local_model_path}")
    return local_model_path
