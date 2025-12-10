"""
Complete training pipeline integrating all components
"""
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Any, Optional
from loguru import logger
import config.config as cfg
from data import load_dataset_from_gcs, split_dataset, create_preprocessor_pipeline
from models.embeddings import EmbeddingGenerator
from models.trainer import ResumeScorer
from models.mlflow_tracker import MLflowTracker, save_model_to_gcs


def train_pipeline(
    use_sample_data: bool = False,
    model_type: str = 'lightgbm',
    save_to_gcs: bool = False,
    mlflow_tracking: bool = True
) -> Dict[str, Any]:
    """
    Complete training pipeline
    
    Args:
        use_sample_data: Use sample data instead of GCS
        model_type: 'lightgbm' or 'xgboost'
        save_to_gcs: Save model to GCS after training
        mlflow_tracking: Enable MLflow tracking
        
    Returns:
        Dictionary with training results
    """
    logger.info("=" * 80)
    logger.info("Starting training pipeline")
    logger.info("=" * 80)
    
    # Initialize MLflow tracker
    mlflow_tracker = None
    if mlflow_tracking:
        mlflow_tracker = MLflowTracker()
        mlflow_tracker.start_run(
            run_name=f"resume_screener_{model_type}",
            tags={
                "model_type": model_type,
                "framework": "lightgbm" if model_type == "lightgbm" else "xgboost"
            }
        )
    
    try:
        # Step 1: Load data
        logger.info("Step 1: Loading dataset")
        if use_sample_data:
            from data import create_sample_dataset
            df = create_sample_dataset()
        else:
            df = load_dataset_from_gcs()
        
        logger.info(f"Loaded dataset with shape: {df.shape}")
        
        # Step 2: Split data
        logger.info("Step 2: Splitting dataset")
        train_df, val_df, test_df = split_dataset(df, test_size=0.2, val_size=0.1)
        
        # Step 3: Preprocess data
        logger.info("Step 3: Preprocessing data")
        train_df, preprocessor = create_preprocessor_pipeline(train_df, fit=True)
        val_df, _ = create_preprocessor_pipeline(val_df, fit=False)
        test_df, _ = create_preprocessor_pipeline(test_df, fit=False)
        
        # Step 4: Generate embeddings
        logger.info("Step 4: Generating embeddings")
        embedding_generator = EmbeddingGenerator(
            model_name=cfg.MODEL_NAME,
            use_sentence_transformers=True
        )
        
        # Generate embeddings for resumes and job descriptions
        if 'resume_text_clean' in train_df.columns:
            logger.info("Generating resume embeddings...")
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
            
            logger.info("Generating job description embeddings...")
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
            
            # Combine embeddings with other features
            train_df_embeddings = pd.DataFrame(
                train_resume_emb,
                columns=[f'resume_emb_{i}' for i in range(train_resume_emb.shape[1])]
            )
            train_df_job_embeddings = pd.DataFrame(
                train_job_emb,
                columns=[f'job_emb_{i}' for i in range(train_job_emb.shape[1])]
            )
            train_df = pd.concat([train_df.reset_index(drop=True), train_df_embeddings, train_df_job_embeddings], axis=1)
            
            val_df_embeddings = pd.DataFrame(
                val_resume_emb,
                columns=[f'resume_emb_{i}' for i in range(val_resume_emb.shape[1])]
            )
            val_df_job_embeddings = pd.DataFrame(
                val_job_emb,
                columns=[f'job_emb_{i}' for i in range(val_job_emb.shape[1])]
            )
            val_df = pd.concat([val_df.reset_index(drop=True), val_df_embeddings, val_df_job_embeddings], axis=1)
            
            test_df_embeddings = pd.DataFrame(
                test_resume_emb,
                columns=[f'resume_emb_{i}' for i in range(test_resume_emb.shape[1])]
            )
            test_df_job_embeddings = pd.DataFrame(
                test_job_emb,
                columns=[f'job_emb_{i}' for i in range(test_job_emb.shape[1])]
            )
            test_df = pd.concat([test_df.reset_index(drop=True), test_df_embeddings, test_df_job_embeddings], axis=1)
        
        # Step 5: Prepare features
        logger.info("Step 5: Preparing features")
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
        
        logger.info(f"Training features shape: {X_train.shape}")
        
        # Step 6: Train model
        logger.info(f"Step 6: Training {model_type} model")
        scorer = ResumeScorer(model_type=model_type)
        
        training_history = scorer.train(
            X_train, y_train,
            X_val, y_val,
            feature_names=feature_cols,
            num_iterations=100,
            early_stopping_rounds=10
        )
        
        # Step 7: Evaluate model
        logger.info("Step 7: Evaluating model")
        train_metrics = scorer.evaluate(X_train, y_train)
        val_metrics = scorer.evaluate(X_val, y_val)
        test_metrics = scorer.evaluate(X_test, y_test)
        
        logger.info(f"Train metrics: {train_metrics}")
        logger.info(f"Val metrics: {val_metrics}")
        logger.info(f"Test metrics: {test_metrics}")
        
        # Step 8: Save model
        logger.info("Step 8: Saving model")
        model_dir = cfg.MODELS_DIR / "saved_models"
        model_dir.mkdir(parents=True, exist_ok=True)
        model_path = model_dir / f"resume_scorer_{model_type}.txt"
        
        scorer.save_model(model_path)
        
        # Save preprocessor
        preprocessor_path = model_dir / "preprocessor.pkl"
        preprocessor.save_preprocessor(preprocessor_path)
        
        # Get feature importance
        feature_importance = scorer.get_feature_importance()
        importance_path = model_dir / "feature_importance.csv"
        feature_importance.to_csv(importance_path, index=False)
        
        # Step 9: MLflow logging
        if mlflow_tracking and mlflow_tracker:
            logger.info("Step 9: Logging to MLflow")
            
            # Log parameters
            params = {
                **scorer.params,
                'model_type': model_type,
                'train_size': len(train_df),
                'val_size': len(val_df),
                'test_size': len(test_df),
                'num_features': len(feature_cols),
                'embedding_model': cfg.MODEL_NAME
            }
            mlflow_tracker.log_params(params)
            
            # Log metrics
            metrics = {
                'train_rmse': train_metrics['rmse'],
                'train_mae': train_metrics['mae'],
                'train_r2': train_metrics['r2'],
                'val_rmse': val_metrics['rmse'],
                'val_mae': val_metrics['mae'],
                'val_r2': val_metrics['r2'],
                'test_rmse': test_metrics['rmse'],
                'test_mae': test_metrics['mae'],
                'test_r2': test_metrics['r2']
            }
            mlflow_tracker.log_metrics(metrics)
            
            # Log model
            mlflow_tracker.log_model(
                scorer.model,
                "model",
                model_type=model_type
            )
            
            # Log artifacts
            mlflow_tracker.log_artifact(str(importance_path), "feature_importance")
            mlflow_tracker.log_artifact(str(preprocessor_path), "preprocessor")
        
        # Step 10: Save to GCS (optional)
        if save_to_gcs:
            logger.info("Step 10: Saving model to GCS")
            save_model_to_gcs(
                model_path,
                "models/production",
                f"resume_scorer_{model_type}.txt"
            )
        
        results = {
            'model': scorer,
            'preprocessor': preprocessor,
            'embedding_generator': embedding_generator,
            'train_metrics': train_metrics,
            'val_metrics': val_metrics,
            'test_metrics': test_metrics,
            'feature_importance': feature_importance,
            'model_path': model_path
        }
        
        logger.info("=" * 80)
        logger.success("Training pipeline completed successfully!")
        logger.info("=" * 80)
        
        return results
    
    finally:
        if mlflow_tracking and mlflow_tracker:
            mlflow_tracker.end_run()


if __name__ == "__main__":
    # Run training pipeline with sample data
    results = train_pipeline(
        use_sample_data=True,
        model_type='lightgbm',
        save_to_gcs=False,
        mlflow_tracking=True
    )
