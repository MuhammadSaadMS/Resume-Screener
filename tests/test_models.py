"""
Unit tests for models
"""
import pytest
import numpy as np
from models import ResumeScorer


def test_resume_scorer_lightgbm():
    """Test LightGBM scorer"""
    # Create dummy data
    X_train = np.random.rand(100, 10)
    y_train = np.random.rand(100)
    X_val = np.random.rand(20, 10)
    y_val = np.random.rand(20)
    
    # Initialize scorer
    scorer = ResumeScorer(model_type='lightgbm')
    
    # Train
    scorer.train(X_train, y_train, X_val, y_val, num_iterations=10)
    
    # Predict
    predictions = scorer.predict(X_val)
    
    assert len(predictions) == len(y_val)
    assert np.all((predictions >= 0) & (predictions <= 1))


def test_resume_scorer_xgboost():
    """Test XGBoost scorer"""
    # Create dummy data
    X_train = np.random.rand(100, 10)
    y_train = np.random.rand(100)
    X_val = np.random.rand(20, 10)
    y_val = np.random.rand(20)
    
    # Initialize scorer
    scorer = ResumeScorer(model_type='xgboost')
    
    # Train
    scorer.train(X_train, y_train, X_val, y_val, num_iterations=10)
    
    # Predict
    predictions = scorer.predict(X_val)
    
    assert len(predictions) == len(y_val)
    assert np.all((predictions >= 0) & (predictions <= 1))


def test_scorer_evaluate():
    """Test model evaluation"""
    X_train = np.random.rand(100, 10)
    y_train = np.random.rand(100)
    X_test = np.random.rand(20, 10)
    y_test = np.random.rand(20)
    
    scorer = ResumeScorer(model_type='lightgbm')
    scorer.train(X_train, y_train, num_iterations=10)
    
    metrics = scorer.evaluate(X_test, y_test)
    
    assert 'rmse' in metrics
    assert 'mae' in metrics
    assert 'r2' in metrics
