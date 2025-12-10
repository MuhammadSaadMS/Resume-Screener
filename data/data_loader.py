"""
Data loading module - Load datasets from GCS
"""
import pandas as pd
from pathlib import Path
from typing import Optional, Tuple
from loguru import logger
import config.config as cfg
from utils.gcs_utils import load_parquet_from_gcs, GCSClient


def load_dataset_from_gcs(
    gcs_uri: Optional[str] = None,
    local_cache: bool = True
) -> pd.DataFrame:
    """
    Load resume dataset from GCS
    
    Args:
        gcs_uri: GCS URI to parquet file
        local_cache: Cache dataset locally
        
    Returns:
        Pandas DataFrame
    """
    gcs_uri = gcs_uri or cfg.GCS_DATASET_PATH
    logger.info(f"Loading dataset from {gcs_uri}")
    
    # Check local cache
    if local_cache:
        cache_path = cfg.DATA_DIR / "raw" / "dataset.parquet"
        if cache_path.exists():
            logger.info(f"Loading from local cache: {cache_path}")
            return pd.read_parquet(cache_path)
    
    # Load from GCS
    df = load_parquet_from_gcs(gcs_uri)
    
    # Save to local cache
    if local_cache:
        cache_path = cfg.DATA_DIR / "raw" / "dataset.parquet"
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(cache_path, index=False)
        logger.info(f"Cached dataset locally at {cache_path}")
    
    return df


def create_sample_dataset() -> pd.DataFrame:
    """
    Create a sample dataset for testing
    
    Returns:
        Sample DataFrame
    """
    logger.info("Creating sample dataset")
    
    data = {
        'resume_id': [f'R{i:04d}' for i in range(1, 101)],
        'resume_text': [
            'Python developer with 5 years experience in machine learning and data science. '
            'Skilled in TensorFlow, PyTorch, scikit-learn. Built production ML models.' 
            for _ in range(100)
        ],
        'job_description': [
            'Looking for Python developer with ML experience. Must know TensorFlow and PyTorch. '
            'Data science background required.'
            for _ in range(100)
        ],
        'years_experience': [i % 10 + 1 for i in range(100)],
        'education_level': [3 if i % 3 == 0 else 2 for i in range(100)],  # 2=Bachelor, 3=Master
        'skills_match': [0.7 + (i % 30) / 100 for i in range(100)],
        'match_score': [0.6 + (i % 40) / 100 for i in range(100)]
    }
    
    df = pd.DataFrame(data)
    logger.success(f"Created sample dataset with {len(df)} rows")
    return df


def save_dataset_to_gcs(df: pd.DataFrame, gcs_path: str):
    """
    Save dataset to GCS
    
    Args:
        df: DataFrame to save
        gcs_path: GCS path (without gs:// prefix)
    """
    gcs_client = GCSClient()
    
    # Save locally first
    local_path = cfg.DATA_DIR / "temp_upload.parquet"
    df.to_parquet(local_path, index=False)
    
    # Upload to GCS
    gcs_client.upload_file(local_path, gcs_path)
    
    # Clean up
    local_path.unlink()
    logger.success(f"Dataset saved to gs://{gcs_client.bucket_name}/{gcs_path}")


def split_dataset(
    df: pd.DataFrame,
    test_size: float = 0.2,
    val_size: float = 0.1,
    random_state: int = 42
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Split dataset into train, validation, and test sets
    
    Args:
        df: Input DataFrame
        test_size: Test set proportion
        val_size: Validation set proportion
        random_state: Random seed
        
    Returns:
        Tuple of (train_df, val_df, test_df)
    """
    from sklearn.model_selection import train_test_split
    
    logger.info(f"Splitting dataset: train/val/test")
    
    # First split: train+val and test
    train_val_df, test_df = train_test_split(
        df, test_size=test_size, random_state=random_state
    )
    
    # Second split: train and val
    val_ratio = val_size / (1 - test_size)
    train_df, val_df = train_test_split(
        train_val_df, test_size=val_ratio, random_state=random_state
    )
    
    logger.info(f"Train: {len(train_df)}, Val: {len(val_df)}, Test: {len(test_df)}")
    
    return train_df, val_df, test_df


def validate_dataset(df: pd.DataFrame) -> bool:
    """
    Validate dataset schema and content
    
    Args:
        df: DataFrame to validate
        
    Returns:
        True if valid
    """
    required_columns = ['resume_text', 'job_description', 'match_score']
    
    # Check required columns
    missing_cols = [col for col in required_columns if col not in df.columns]
    if missing_cols:
        logger.error(f"Missing required columns: {missing_cols}")
        return False
    
    # Check for nulls
    null_counts = df[required_columns].isnull().sum()
    if null_counts.any():
        logger.warning(f"Null values found:\n{null_counts[null_counts > 0]}")
    
    # Check target range
    if not df['match_score'].between(0, 1).all():
        logger.error("match_score should be between 0 and 1")
        return False
    
    logger.success("Dataset validation passed")
    return True
