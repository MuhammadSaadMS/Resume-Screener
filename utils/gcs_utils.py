"""
Utility functions for Google Cloud Storage operations
"""
import os
import pandas as pd
from google.cloud import storage
from pathlib import Path
from typing import Optional, Union
from loguru import logger
import config.config as cfg


class GCSClient:
    """Client for Google Cloud Storage operations"""
    
    def __init__(self, bucket_name: Optional[str] = None, project_id: Optional[str] = None):
        """
        Initialize GCS client
        
        Args:
            bucket_name: GCS bucket name
            project_id: GCP project ID
        """
        self.bucket_name = bucket_name or cfg.GCS_BUCKET_NAME
        self.project_id = project_id or cfg.GCS_PROJECT_ID
        
        # Initialize client
        if cfg.GOOGLE_APPLICATION_CREDENTIALS:
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = cfg.GOOGLE_APPLICATION_CREDENTIALS
        
        self.client = storage.Client(project=self.project_id)
        self.bucket = self.client.bucket(self.bucket_name)
        logger.info(f"Initialized GCS client for bucket: {self.bucket_name}")
    
    def upload_file(self, local_path: Union[str, Path], gcs_path: str) -> str:
        """
        Upload file to GCS
        
        Args:
            local_path: Local file path
            gcs_path: Destination path in GCS
            
        Returns:
            GCS URI of uploaded file
        """
        local_path = Path(local_path)
        blob = self.bucket.blob(gcs_path)
        
        logger.info(f"Uploading {local_path} to gs://{self.bucket_name}/{gcs_path}")
        blob.upload_from_filename(str(local_path))
        
        gcs_uri = f"gs://{self.bucket_name}/{gcs_path}"
        logger.success(f"Successfully uploaded to {gcs_uri}")
        return gcs_uri
    
    def download_file(self, gcs_path: str, local_path: Union[str, Path]) -> Path:
        """
        Download file from GCS
        
        Args:
            gcs_path: Source path in GCS
            local_path: Destination local path
            
        Returns:
            Path to downloaded file
        """
        local_path = Path(local_path)
        local_path.parent.mkdir(parents=True, exist_ok=True)
        
        blob = self.bucket.blob(gcs_path)
        
        logger.info(f"Downloading gs://{self.bucket_name}/{gcs_path} to {local_path}")
        blob.download_to_filename(str(local_path))
        
        logger.success(f"Successfully downloaded to {local_path}")
        return local_path
    
    def upload_directory(self, local_dir: Union[str, Path], gcs_prefix: str):
        """
        Upload entire directory to GCS
        
        Args:
            local_dir: Local directory path
            gcs_prefix: Destination prefix in GCS
        """
        local_dir = Path(local_dir)
        
        for file_path in local_dir.rglob("*"):
            if file_path.is_file():
                relative_path = file_path.relative_to(local_dir)
                gcs_path = f"{gcs_prefix}/{relative_path}".replace("\\", "/")
                self.upload_file(file_path, gcs_path)
    
    def list_blobs(self, prefix: str = "") -> list:
        """
        List all blobs with given prefix
        
        Args:
            prefix: Blob prefix to filter
            
        Returns:
            List of blob names
        """
        blobs = self.client.list_blobs(self.bucket_name, prefix=prefix)
        return [blob.name for blob in blobs]
    
    def blob_exists(self, gcs_path: str) -> bool:
        """
        Check if blob exists in GCS
        
        Args:
            gcs_path: Path in GCS
            
        Returns:
            True if blob exists
        """
        blob = self.bucket.blob(gcs_path)
        return blob.exists()


def load_parquet_from_gcs(gcs_uri: str) -> pd.DataFrame:
    """
    Load parquet file from GCS
    
    Args:
        gcs_uri: GCS URI (gs://bucket/path/to/file.parquet)
        
    Returns:
        Pandas DataFrame
    """
    logger.info(f"Loading parquet from {gcs_uri}")
    
    try:
        # Read directly from GCS using pandas with fsspec
        df = pd.read_parquet(gcs_uri, engine='pyarrow')
        logger.success(f"Loaded {len(df)} rows from {gcs_uri}")
        return df
    except Exception as e:
        logger.error(f"Error loading parquet from GCS: {e}")
        raise


def save_parquet_to_gcs(df: pd.DataFrame, gcs_uri: str):
    """
    Save DataFrame as parquet to GCS
    
    Args:
        df: Pandas DataFrame
        gcs_uri: GCS URI (gs://bucket/path/to/file.parquet)
    """
    logger.info(f"Saving {len(df)} rows to {gcs_uri}")
    
    try:
        df.to_parquet(gcs_uri, engine='pyarrow', index=False)
        logger.success(f"Successfully saved to {gcs_uri}")
    except Exception as e:
        logger.error(f"Error saving parquet to GCS: {e}")
        raise


def parse_gcs_uri(gcs_uri: str) -> tuple:
    """
    Parse GCS URI into bucket and path
    
    Args:
        gcs_uri: GCS URI (gs://bucket/path/to/file)
        
    Returns:
        Tuple of (bucket_name, path)
    """
    if not gcs_uri.startswith("gs://"):
        raise ValueError(f"Invalid GCS URI: {gcs_uri}")
    
    parts = gcs_uri[5:].split("/", 1)
    bucket_name = parts[0]
    path = parts[1] if len(parts) > 1 else ""
    
    return bucket_name, path
