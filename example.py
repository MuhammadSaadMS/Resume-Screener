"""
Example usage of the Resume Screener
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from models import train_pipeline
from utils import setup_logger
import config.config as cfg


def main():
    """Run example training pipeline"""
    
    # Setup logging
    setup_logger(cfg.LOGS_DIR / "example.log")
    
    print("=" * 80)
    print("AI-Powered Resume Screener - Example")
    print("=" * 80)
    print()
    
    # Run training pipeline with sample data
    print("Training model with sample data...")
    print()
    
    results = train_pipeline(
        use_sample_data=True,
        model_type='lightgbm',
        save_to_gcs=False,
        mlflow_tracking=False  # Set to True if MLflow server is running
    )
    
    print()
    print("Training completed!")
    print()
    print("Metrics:")
    print(f"  Train RMSE: {results['train_metrics']['rmse']:.4f}")
    print(f"  Train R2:   {results['train_metrics']['r2']:.4f}")
    print(f"  Test RMSE:  {results['test_metrics']['rmse']:.4f}")
    print(f"  Test R2:    {results['test_metrics']['r2']:.4f}")
    print()
    print(f"Model saved to: {results['model_path']}")
    print()
    print("Feature Importance (Top 10):")
    print(results['feature_importance'].head(10).to_string(index=False))
    print()
    print("=" * 80)
    print("Next steps:")
    print("1. Start the API: python api/app.py")
    print("2. Test the API: curl http://localhost:5001/health")
    print("3. Screen a resume using the /api/screen-resume endpoint")
    print("=" * 80)


if __name__ == "__main__":
    main()
