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
    
    # Rename columns to match expected names
    # Actual columns: jobpost, resume, selfintro, total_score, resume_score, etc.
    # Expected: job_description, resume_text, match_score
    column_mapping = {
        'jobpost': 'job_description',
        'resume': 'resume_text',
        'total_score': 'match_score'
    }
    
    train_df = train_df.rename(columns=column_mapping)
    val_df = val_df.rename(columns=column_mapping)
    test_df = test_df.rename(columns=column_mapping)
    
    # Normalize match_score to 0-1 range (currently 0-100)
    for df in [train_df, val_df, test_df]:
        if df['match_score'].max() > 1:
            df['match_score'] = df['match_score'] / 100.0
    
    logger.info(f"Columns after mapping: {train_df.columns.tolist()}")
    logger.info(f"Match score range: {train_df['match_score'].min():.2f} - {train_df['match_score'].max():.2f}")
    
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
        
        # Debug: Check columns
        logger.info(f"Columns after preprocessing: {train_df.columns.tolist()}")
        
        # Verify required columns exist
        required_cols = ['resume_text_clean', 'job_description_clean']
        missing_cols = [col for col in required_cols if col not in train_df.columns]
        if missing_cols:
            logger.error(f"Missing columns after preprocessing: {missing_cols}")
            logger.info("Available columns: " + ", ".join(train_df.columns.tolist()))
            raise ValueError(f"Preprocessing did not create required columns: {missing_cols}")
        
        # Step 3: Generate embeddings and engineer features
        logger.info("Step 3: Feature Engineering - Computing embeddings and similarity")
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
        
        # Step 4: Calculate cosine similarity (CRITICAL FEATURE)
        logger.info("Step 4: Calculating cosine similarity between resume and job embeddings")
        from sklearn.metrics.pairwise import cosine_similarity
        
        train_cosine_sim = np.array([
            cosine_similarity([train_resume_emb[i]], [train_job_emb[i]])[0][0]
            for i in range(len(train_resume_emb))
        ])
        val_cosine_sim = np.array([
            cosine_similarity([val_resume_emb[i]], [val_job_emb[i]])[0][0]
            for i in range(len(val_resume_emb))
        ])
        test_cosine_sim = np.array([
            cosine_similarity([test_resume_emb[i]], [test_job_emb[i]])[0][0]
            for i in range(len(test_resume_emb))
        ])
        
        # Step 5: Calculate text lengths
        logger.info("Step 5: Calculating text lengths")
        train_df['resume_len'] = train_df['resume_text'].str.len()
        train_df['job_len'] = train_df['job_description'].str.len()
        
        val_df['resume_len'] = val_df['resume_text'].str.len()
        val_df['job_len'] = val_df['job_description'].str.len()
        
        test_df['resume_len'] = test_df['resume_text'].str.len()
        test_df['job_len'] = test_df['job_description'].str.len()
        
        # Step 6: Create 3-feature matrix
        logger.info("Step 6: Creating 3-feature matrix [cosine_sim, resume_len, job_len]")
        
        X_train = np.column_stack([
            train_cosine_sim,
            train_df['resume_len'].values,
            train_df['job_len'].values
        ])
        
        X_val = np.column_stack([
            val_cosine_sim,
            val_df['resume_len'].values,
            val_df['job_len'].values
        ])
        
        X_test = np.column_stack([
            test_cosine_sim,
            test_df['resume_len'].values,
            test_df['job_len'].values
        ])
        
        # Feature names for tracking
        feature_cols = ['cosine_sim', 'resume_len', 'job_len']
        
        logger.info(f"Feature matrix shape: {X_train.shape} (3 features as expected)")
        logger.info(f"Cosine sim range: [{train_cosine_sim.min():.3f}, {train_cosine_sim.max():.3f}]")
        
        # Step 7: Scale features using StandardScaler
        logger.info("Step 7: Scaling features with StandardScaler")
        from sklearn.preprocessing import StandardScaler
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_val_scaled = scaler.transform(X_val)
        X_test_scaled = scaler.transform(X_test)
        
        # Target variables
        y_train = train_df['match_score'].values
        y_val = val_df['match_score'].values
        y_test = test_df['match_score'].values
        
        # Log model parameters
        mlflow_tracker.log_params({
            'num_features': 3,
            'features': str(feature_cols),
            'embedding_model': cfg.MODEL_NAME,
            'architecture': 'feature_engineering',
            'feature_1': 'cosine_similarity',
            'feature_2': 'resume_length',
            'feature_3': 'job_length',
            'scaler': 'StandardScaler',
            'batch_size': cfg.TRAIN_BATCH_SIZE
        })
        
        # Log cosine similarity as a metric
        mlflow_tracker.log_metrics({
            'avg_cosine_sim_train': float(train_cosine_sim.mean()),
            'avg_cosine_sim_val': float(val_cosine_sim.mean()),
            'avg_cosine_sim_test': float(test_cosine_sim.mean())
        })
        
        # Step 8: Train LightGBM model on scaled 3-feature data
        logger.info("Step 8: Training LightGBM model on 3 engineered features")
        scorer = ResumeScorer(model_type='lightgbm')
        
        training_history = scorer.train(
            X_train_scaled, y_train,
            X_val_scaled, y_val,
            feature_names=feature_cols,
            num_iterations=100,
            early_stopping_rounds=10
        )
        
        # Step 9: Evaluate
        logger.info("Step 9: Evaluating model on scaled features")
        train_metrics = scorer.evaluate(X_train_scaled, y_train)
        val_metrics = scorer.evaluate(X_val_scaled, y_val)
        test_metrics = scorer.evaluate(X_test_scaled, y_test)
        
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
        
        # Step 10: Save model and preprocessor with scaler
        logger.info("Step 10: Saving model artifacts (model + scaler + features)")
        model_dir = Path('models/saved_models')
        model_dir.mkdir(parents=True, exist_ok=True)
        
        model_path = model_dir / 'resume_scorer_lightgbm.txt'
        scorer.save_model(model_path)
        
        # Save scaler and feature list in preprocessor
        preprocessor_path = model_dir / 'preprocessor.pkl'
        import joblib
        preprocessor_state = {
            'scaler': scaler,
            'features': feature_cols,  # ['cosine_sim', 'resume_len', 'job_len']
            'embedding_model': cfg.MODEL_NAME,
            'architecture': 'feature_engineering'
        }
        joblib.dump(preprocessor_state, preprocessor_path)
        logger.success(f"Saved preprocessor with scaler and feature list to {preprocessor_path}")
        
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
