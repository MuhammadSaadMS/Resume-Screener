"""
Data preprocessing module
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from sklearn.preprocessing import StandardScaler
import joblib
from pathlib import Path
from loguru import logger
import config.config as cfg
from utils.text_utils import clean_text, extract_skills, COMMON_TECH_SKILLS


class DataPreprocessor:
    """Preprocess resume and job description data"""
    
    def __init__(self):
        """Initialize preprocessor"""
        self.scaler = StandardScaler()
        self.fitted = False
        logger.info("Initialized DataPreprocessor")
    
    def preprocess_text(self, df: pd.DataFrame, text_columns: List[str]) -> pd.DataFrame:
        """
        Preprocess text columns
        
        Args:
            df: Input DataFrame
            text_columns: List of text column names
            
        Returns:
            DataFrame with cleaned text
        """
        logger.info(f"Preprocessing text columns: {text_columns}")
        df = df.copy()
        
        for col in text_columns:
            if col in df.columns:
                df[f'{col}_clean'] = df[col].apply(
                    lambda x: clean_text(str(x), lowercase=True, remove_punctuation=False)
                )
        
        return df
    
    def extract_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Extract additional features from text
        
        Args:
            df: Input DataFrame
            
        Returns:
            DataFrame with additional features
        """
        logger.info("Extracting features from text")
        df = df.copy()
        
        # Extract skills if text columns exist
        if 'resume_text' in df.columns:
            df['extracted_skills'] = df['resume_text'].apply(
                lambda x: extract_skills(str(x), COMMON_TECH_SKILLS)
            )
            df['num_skills'] = df['extracted_skills'].apply(len)
        
        # Text length features
        for col in ['resume_text', 'job_description']:
            if col in df.columns:
                df[f'{col}_length'] = df[col].astype(str).str.len()
                df[f'{col}_word_count'] = df[col].astype(str).str.split().str.len()
        
        # Fill missing numeric features
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if df[col].isnull().any():
                df[col].fillna(df[col].median(), inplace=True)
        
        return df
    
    def scale_features(
        self,
        df: pd.DataFrame,
        numeric_features: Optional[List[str]] = None,
        fit: bool = False
    ) -> pd.DataFrame:
        """
        Scale numeric features
        
        Args:
            df: Input DataFrame
            numeric_features: List of numeric columns to scale
            fit: Whether to fit the scaler
            
        Returns:
            DataFrame with scaled features
        """
        df = df.copy()
        
        if numeric_features is None:
            # Auto-detect numeric features
            numeric_features = df.select_dtypes(include=[np.number]).columns.tolist()
            # Exclude target variable
            if 'match_score' in numeric_features:
                numeric_features.remove('match_score')
        
        if not numeric_features:
            logger.warning("No numeric features to scale")
            return df
        
        logger.info(f"Scaling {len(numeric_features)} numeric features")
        
        if fit:
            df[numeric_features] = self.scaler.fit_transform(df[numeric_features])
            self.fitted = True
            logger.info("Fitted scaler on data")
        else:
            if not self.fitted:
                logger.warning("Scaler not fitted, fitting now")
                df[numeric_features] = self.scaler.fit_transform(df[numeric_features])
                self.fitted = True
            else:
                df[numeric_features] = self.scaler.transform(df[numeric_features])
        
        return df
    
    def prepare_training_data(
        self,
        df: pd.DataFrame,
        target_col: str = 'match_score',
        feature_cols: Optional[List[str]] = None
    ) -> Dict[str, np.ndarray]:
        """
        Prepare data for training
        
        Args:
            df: Input DataFrame
            target_col: Target column name
            feature_cols: List of feature columns
            
        Returns:
            Dictionary with X and y arrays
        """
        logger.info("Preparing training data")
        
        if feature_cols is None:
            # Use all numeric columns except target
            feature_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            if target_col in feature_cols:
                feature_cols.remove(target_col)
        
        X = df[feature_cols].values
        y = df[target_col].values
        
        logger.info(f"Prepared X: {X.shape}, y: {y.shape}")
        
        return {
            'X': X,
            'y': y,
            'feature_names': feature_cols
        }
    
    def save_preprocessor(self, path: Path):
        """
        Save preprocessor state
        
        Args:
            path: Path to save preprocessor
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        
        joblib.dump({
            'scaler': self.scaler,
            'fitted': self.fitted
        }, path)
        
        logger.info(f"Saved preprocessor to {path}")
    
    def load_preprocessor(self, path: Path):
        """
        Load preprocessor state
        
        Args:
            path: Path to load preprocessor from
        """
        state = joblib.load(path)
        self.scaler = state['scaler']
        self.fitted = state['fitted']
        
        logger.info(f"Loaded preprocessor from {path}")


def create_preprocessor_pipeline(df: pd.DataFrame, fit: bool = True) -> tuple:
    """
    Create and run full preprocessing pipeline
    
    Args:
        df: Input DataFrame
        fit: Whether to fit the preprocessor
        
    Returns:
        Tuple of (processed_df, preprocessor)
    """
    logger.info("Running preprocessing pipeline")
    
    preprocessor = DataPreprocessor()
    
    # Preprocess text
    text_columns = ['resume_text', 'job_description']
    df = preprocessor.preprocess_text(df, text_columns)
    
    # Extract features
    df = preprocessor.extract_features(df)
    
    # Scale features
    df = preprocessor.scale_features(df, fit=fit)
    
    logger.success("Preprocessing pipeline completed")
    
    return df, preprocessor
