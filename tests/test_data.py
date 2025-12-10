"""
Unit tests for data loading and preprocessing
"""
import pytest
import pandas as pd
import numpy as np
from data import create_sample_dataset, split_dataset, DataPreprocessor


def test_create_sample_dataset():
    """Test sample dataset creation"""
    df = create_sample_dataset()
    
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 100
    assert 'resume_text' in df.columns
    assert 'job_description' in df.columns
    assert 'match_score' in df.columns


def test_split_dataset():
    """Test dataset splitting"""
    df = create_sample_dataset()
    train_df, val_df, test_df = split_dataset(df, test_size=0.2, val_size=0.1)
    
    # Check splits
    assert len(train_df) > 0
    assert len(val_df) > 0
    assert len(test_df) > 0
    
    # Check total
    total = len(train_df) + len(val_df) + len(test_df)
    assert total == len(df)


def test_data_preprocessor():
    """Test data preprocessor"""
    df = create_sample_dataset()
    
    preprocessor = DataPreprocessor()
    
    # Test text preprocessing
    df_processed = preprocessor.preprocess_text(df, ['resume_text', 'job_description'])
    assert 'resume_text_clean' in df_processed.columns
    assert 'job_description_clean' in df_processed.columns
    
    # Test feature extraction
    df_features = preprocessor.extract_features(df_processed)
    assert 'resume_text_length' in df_features.columns or 'num_skills' in df_features.columns
