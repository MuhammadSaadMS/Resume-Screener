"""
Model training module using LightGBM and XGBoost
"""
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional, Tuple
import lightgbm as lgb
import xgboost as xgb
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import joblib
from pathlib import Path
from loguru import logger
import config.config as cfg


class ResumeScorer:
    """Resume scoring model using gradient boosting"""
    
    def __init__(
        self,
        model_type: str = 'lightgbm',
        params: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize resume scorer
        
        Args:
            model_type: 'lightgbm' or 'xgboost'
            params: Model hyperparameters
        """
        self.model_type = model_type
        self.model = None
        self.params = params or self._get_default_params()
        self.feature_names = None
        
        logger.info(f"Initialized ResumeScorer with {model_type}")
    
    def _get_default_params(self) -> Dict[str, Any]:
        """Get default hyperparameters"""
        if self.model_type == 'lightgbm':
            return {
                'objective': 'regression',
                'metric': 'rmse',
                'boosting_type': 'gbdt',
                'num_leaves': 31,
                'learning_rate': 0.05,
                'feature_fraction': 0.9,
                'bagging_fraction': 0.8,
                'bagging_freq': 5,
                'verbose': -1,
                'random_state': cfg.RANDOM_SEED
            }
        else:  # xgboost
            return {
                'objective': 'reg:squarederror',
                'eval_metric': 'rmse',
                'max_depth': 6,
                'learning_rate': 0.05,
                'subsample': 0.8,
                'colsample_bytree': 0.9,
                'random_state': cfg.RANDOM_SEED
            }
    
    def train(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: Optional[np.ndarray] = None,
        y_val: Optional[np.ndarray] = None,
        feature_names: Optional[list] = None,
        num_iterations: int = 100,
        early_stopping_rounds: int = 10
    ) -> Dict[str, Any]:
        """
        Train the model
        
        Args:
            X_train: Training features
            y_train: Training targets
            X_val: Validation features
            y_val: Validation targets
            feature_names: List of feature names
            num_iterations: Number of boosting iterations
            early_stopping_rounds: Early stopping rounds
            
        Returns:
            Training history
        """
        logger.info(f"Training {self.model_type} model")
        
        self.feature_names = feature_names
        
        if self.model_type == 'lightgbm':
            history = self._train_lightgbm(
                X_train, y_train, X_val, y_val,
                num_iterations, early_stopping_rounds
            )
        else:
            history = self._train_xgboost(
                X_train, y_train, X_val, y_val,
                num_iterations, early_stopping_rounds
            )
        
        logger.success("Training completed")
        return history
    
    def _train_lightgbm(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: Optional[np.ndarray],
        y_val: Optional[np.ndarray],
        num_iterations: int,
        early_stopping_rounds: int
    ) -> Dict[str, Any]:
        """Train LightGBM model"""
        # Create datasets
        train_data = lgb.Dataset(
            X_train, label=y_train,
            feature_name=self.feature_names
        )
        
        valid_sets = [train_data]
        valid_names = ['train']
        
        if X_val is not None and y_val is not None:
            val_data = lgb.Dataset(
                X_val, label=y_val,
                feature_name=self.feature_names,
                reference=train_data
            )
            valid_sets.append(val_data)
            valid_names.append('valid')
        
        # Train model
        callbacks = [
            lgb.log_evaluation(period=10),
            lgb.early_stopping(stopping_rounds=early_stopping_rounds)
        ]
        
        self.model = lgb.train(
            self.params,
            train_data,
            num_boost_round=num_iterations,
            valid_sets=valid_sets,
            valid_names=valid_names,
            callbacks=callbacks
        )
        
        return {
            'best_iteration': self.model.best_iteration,
            'best_score': self.model.best_score
        }
    
    def _train_xgboost(
        self,
        X_train: np.ndarray,
        y_train: np.ndarray,
        X_val: Optional[np.ndarray],
        y_val: Optional[np.ndarray],
        num_iterations: int,
        early_stopping_rounds: int
    ) -> Dict[str, Any]:
        """Train XGBoost model"""
        # Create DMatrix
        dtrain = xgb.DMatrix(
            X_train, label=y_train,
            feature_names=self.feature_names
        )
        
        evals = [(dtrain, 'train')]
        
        if X_val is not None and y_val is not None:
            dval = xgb.DMatrix(
                X_val, label=y_val,
                feature_names=self.feature_names
            )
            evals.append((dval, 'valid'))
        
        # Train model
        evals_result = {}
        self.model = xgb.train(
            self.params,
            dtrain,
            num_boost_round=num_iterations,
            evals=evals,
            early_stopping_rounds=early_stopping_rounds,
            verbose_eval=10,
            evals_result=evals_result
        )
        
        return {
            'best_iteration': self.model.best_iteration,
            'evals_result': evals_result
        }
    
    def predict(self, X: np.ndarray) -> np.ndarray:
        """
        Make predictions
        
        Args:
            X: Input features
            
        Returns:
            Predictions
        """
        if self.model is None:
            raise ValueError("Model not trained yet")
        
        if self.model_type == 'lightgbm':
            predictions = self.model.predict(X)
        else:
            dtest = xgb.DMatrix(X, feature_names=self.feature_names)
            predictions = self.model.predict(dtest)
        
        # Clip predictions to [0, 1]
        # predictions = np.clip(predictions, 0, 1)
        
        return predictions
    
    def evaluate(self, X: np.ndarray, y: np.ndarray) -> Dict[str, float]:
        """
        Evaluate model performance
        
        Args:
            X: Input features
            y: True targets
            
        Returns:
            Dictionary of metrics
        """
        predictions = self.predict(X)
        
        metrics = {
            'rmse': np.sqrt(mean_squared_error(y, predictions)),
            'mae': mean_absolute_error(y, predictions),
            'r2': r2_score(y, predictions)
        }
        
        logger.info(f"Evaluation metrics: {metrics}")
        return metrics
    
    def get_feature_importance(self) -> pd.DataFrame:
        """
        Get feature importance
        
        Returns:
            DataFrame with feature importance
        """
        if self.model is None:
            raise ValueError("Model not trained yet")
        
        if self.model_type == 'lightgbm':
            importance = self.model.feature_importance(importance_type='gain')
            feature_names = self.model.feature_name()
        else:
            importance = self.model.get_score(importance_type='gain')
            feature_names = list(importance.keys())
            importance = list(importance.values())
        
        df = pd.DataFrame({
            'feature': feature_names,
            'importance': importance
        }).sort_values('importance', ascending=False)
        
        return df
    
    def save_model(self, path: Path):
        """
        Save model to disk
        
        Args:
            path: Path to save model
        """
        path.parent.mkdir(parents=True, exist_ok=True)
        
        if self.model_type == 'lightgbm':
            self.model.save_model(str(path))
        else:
            self.model.save_model(str(path))
        
        # Save metadata
        metadata_path = path.parent / f"{path.stem}_metadata.pkl"
        joblib.dump({
            'model_type': self.model_type,
            'feature_names': self.feature_names,
            'params': self.params
        }, metadata_path)
        
        logger.info(f"Saved model to {path}")
    
    def load_model(self, path: Path):
        """
        Load model from disk
        
        Args:
            path: Path to load model from
        """
        # Load metadata
        metadata_path = path.parent / f"{path.stem}_metadata.pkl"
        metadata = joblib.load(metadata_path)
        
        self.model_type = metadata['model_type']
        self.feature_names = metadata['feature_names']
        self.params = metadata['params']
        
        # Load model
        if self.model_type == 'lightgbm':
            self.model = lgb.Booster(model_file=str(path))
        else:
            self.model = xgb.Booster()
            self.model.load_model(str(path))
        
        logger.info(f"Loaded model from {path}")
