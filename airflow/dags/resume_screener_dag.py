"""
Airflow DAG for Resume Screener ML Pipeline
Automates data preprocessing, model training, evaluation, and deployment
"""
import sys
from pathlib import Path
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.providers.google.cloud.operators.gcs import GCSCreateBucketOperator
from airflow.utils.dates import days_ago

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import config.config as cfg
from data import load_dataset_from_gcs, split_dataset, create_preprocessor_pipeline, save_dataset_to_gcs
from models import train_pipeline
from utils import setup_logger

# Setup logging
setup_logger(cfg.LOGS_DIR / 'airflow_dag.log')

# Default arguments
default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}


def load_and_validate_data(**context):
    """Task 1: Load dataset from GCS and validate"""
    from loguru import logger
    
    logger.info("Loading dataset from GCS")
    
    try:
        df = load_dataset_from_gcs(local_cache=True)
        logger.info(f"Loaded dataset with shape: {df.shape}")
        
        # Validate dataset
        from data import validate_dataset
        is_valid = validate_dataset(df)
        
        if not is_valid:
            raise ValueError("Dataset validation failed")
        
        # Push metadata to XCom
        context['task_instance'].xcom_push(key='dataset_shape', value=df.shape)
        context['task_instance'].xcom_push(key='num_rows', value=len(df))
        
        logger.success("Dataset loaded and validated successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error loading data: {e}")
        raise


def preprocess_data(**context):
    """Task 2: Preprocess data and split into train/val/test"""
    from loguru import logger
    
    logger.info("Preprocessing data")
    
    try:
        # Load data
        df = load_dataset_from_gcs(local_cache=True)
        
        # Split dataset
        train_df, val_df, test_df = split_dataset(df, test_size=0.2, val_size=0.1)
        
        # Preprocess
        train_df, preprocessor = create_preprocessor_pipeline(train_df, fit=True)
        val_df, _ = create_preprocessor_pipeline(val_df, fit=False)
        test_df, _ = create_preprocessor_pipeline(test_df, fit=False)
        
        # Save preprocessed data locally
        processed_dir = cfg.DATA_DIR / "processed"
        processed_dir.mkdir(parents=True, exist_ok=True)
        
        train_df.to_parquet(processed_dir / "train.parquet", index=False)
        val_df.to_parquet(processed_dir / "val.parquet", index=False)
        test_df.to_parquet(processed_dir / "test.parquet", index=False)
        
        # Save preprocessor
        preprocessor_path = cfg.MODELS_DIR / "preprocessor.pkl"
        preprocessor.save_preprocessor(preprocessor_path)
        
        # Push metadata
        context['task_instance'].xcom_push(key='train_size', value=len(train_df))
        context['task_instance'].xcom_push(key='val_size', value=len(val_df))
        context['task_instance'].xcom_push(key='test_size', value=len(test_df))
        
        logger.success("Data preprocessing completed")
        return True
        
    except Exception as e:
        logger.error(f"Error preprocessing data: {e}")
        raise


def train_model(**context):
    """Task 3: Train model"""
    from loguru import logger
    
    logger.info("Training model")
    
    try:
        # Train model with MLflow tracking
        results = train_pipeline(
            use_sample_data=False,
            model_type='lightgbm',
            save_to_gcs=True,
            mlflow_tracking=True
        )
        
        # Push metrics to XCom
        context['task_instance'].xcom_push(key='test_rmse', value=results['test_metrics']['rmse'])
        context['task_instance'].xcom_push(key='test_mae', value=results['test_metrics']['mae'])
        context['task_instance'].xcom_push(key='test_r2', value=results['test_metrics']['r2'])
        
        logger.success("Model training completed")
        return True
        
    except Exception as e:
        logger.error(f"Error training model: {e}")
        raise


def evaluate_model(**context):
    """Task 4: Evaluate model and generate reports"""
    from loguru import logger
    import pandas as pd
    import json
    
    logger.info("Evaluating model")
    
    try:
        # Get metrics from XCom
        test_rmse = context['task_instance'].xcom_pull(key='test_rmse', task_ids='train_model')
        test_mae = context['task_instance'].xcom_pull(key='test_mae', task_ids='train_model')
        test_r2 = context['task_instance'].xcom_pull(key='test_r2', task_ids='train_model')
        
        # Create evaluation report
        report = {
            'timestamp': datetime.now().isoformat(),
            'metrics': {
                'rmse': test_rmse,
                'mae': test_mae,
                'r2': test_r2
            },
            'status': 'success' if test_r2 > 0.5 else 'needs_improvement'
        }
        
        # Save report
        reports_dir = cfg.MODELS_DIR / "reports"
        reports_dir.mkdir(parents=True, exist_ok=True)
        
        report_path = reports_dir / f"evaluation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_path, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"Evaluation report: {report}")
        logger.success("Model evaluation completed")
        
        return True
        
    except Exception as e:
        logger.error(f"Error evaluating model: {e}")
        raise


def deploy_model(**context):
    """Task 5: Deploy model (copy to production location)"""
    from loguru import logger
    import shutil
    
    logger.info("Deploying model")
    
    try:
        # Get metrics to check if model is good enough
        test_r2 = context['task_instance'].xcom_pull(key='test_r2', task_ids='train_model')
        
        if test_r2 < 0.5:
            logger.warning(f"Model R2 ({test_r2:.3f}) is below threshold. Skipping deployment.")
            return False
        
        # Copy model to production directory
        source_model = cfg.MODELS_DIR / "saved_models" / "resume_scorer_lightgbm.txt"
        prod_dir = cfg.MODELS_DIR / "production"
        prod_dir.mkdir(parents=True, exist_ok=True)
        
        prod_model = prod_dir / "resume_scorer_lightgbm.txt"
        shutil.copy(source_model, prod_model)
        
        # Copy metadata
        source_metadata = cfg.MODELS_DIR / "saved_models" / "resume_scorer_lightgbm_metadata.pkl"
        if source_metadata.exists():
            shutil.copy(source_metadata, prod_dir / "resume_scorer_lightgbm_metadata.pkl")
        
        # Copy preprocessor
        source_preprocessor = cfg.MODELS_DIR / "saved_models" / "preprocessor.pkl"
        if source_preprocessor.exists():
            shutil.copy(source_preprocessor, prod_dir / "preprocessor.pkl")
        
        logger.success(f"Model deployed to {prod_dir}")
        return True
        
    except Exception as e:
        logger.error(f"Error deploying model: {e}")
        raise


def send_notification(**context):
    """Task 6: Send notification (placeholder)"""
    from loguru import logger
    
    logger.info("Sending notification")
    
    # Get run metadata
    test_r2 = context['task_instance'].xcom_pull(key='test_r2', task_ids='train_model')
    
    message = f"""
    Resume Screener ML Pipeline Completed
    
    Timestamp: {datetime.now().isoformat()}
    Test R2 Score: {test_r2:.4f}
    
    Pipeline executed successfully!
    """
    
    logger.info(message)
    # In production, send email or Slack notification here
    
    return True


# Define DAG
dag = DAG(
    'resume_screener_pipeline',
    default_args=default_args,
    description='ML pipeline for resume screening',
    schedule_interval='@weekly',  # Run weekly
    start_date=days_ago(1),
    catchup=False,
    tags=['ml', 'resume-screener'],
)

# Task 1: Load and validate data
task_load_data = PythonOperator(
    task_id='load_and_validate_data',
    python_callable=load_and_validate_data,
    dag=dag,
)

# Task 2: Preprocess data
task_preprocess = PythonOperator(
    task_id='preprocess_data',
    python_callable=preprocess_data,
    dag=dag,
)

# Task 3: Train model
task_train = PythonOperator(
    task_id='train_model',
    python_callable=train_model,
    dag=dag,
)

# Task 4: Evaluate model
task_evaluate = PythonOperator(
    task_id='evaluate_model',
    python_callable=evaluate_model,
    dag=dag,
)

# Task 5: Deploy model
task_deploy = PythonOperator(
    task_id='deploy_model',
    python_callable=deploy_model,
    dag=dag,
)

# Task 6: Send notification
task_notify = PythonOperator(
    task_id='send_notification',
    python_callable=send_notification,
    dag=dag,
)

# Define task dependencies
task_load_data >> task_preprocess >> task_train >> task_evaluate >> task_deploy >> task_notify
