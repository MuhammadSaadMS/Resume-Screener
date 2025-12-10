"""
Project initialization and validation
"""
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))


def check_dependencies():
    """Check if all required packages are installed"""
    required_packages = [
        'numpy', 'pandas', 'sklearn', 'transformers', 'torch',
        'lightgbm', 'xgboost', 'mlflow', 'dvc', 'flask',
        'google.cloud.storage', 'loguru'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"❌ Missing packages: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    print("✅ All dependencies installed")
    return True


def check_directories():
    """Check if required directories exist"""
    required_dirs = [
        'data', 'data/raw', 'data/processed', 'data/uploads',
        'models', 'models/saved_models', 'models/production',
        'logs', 'notebooks', 'api', 'utils', 'config', 'airflow/dags'
    ]
    
    missing = []
    for dir_path in required_dirs:
        path = Path(dir_path)
        if not path.exists():
            missing.append(dir_path)
            path.mkdir(parents=True, exist_ok=True)
    
    if missing:
        print(f"✅ Created missing directories: {', '.join(missing)}")
    else:
        print("✅ All directories exist")
    
    return True


def check_config():
    """Check if configuration files exist"""
    required_files = ['.env', 'config/config.py', 'requirements.txt']
    
    missing = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing.append(file_path)
    
    if '.env' in missing and Path('.env.example').exists():
        print("⚠️  .env file not found. Copy from .env.example and configure:")
        print("   cp .env.example .env  (Linux/Mac)")
        print("   copy .env.example .env  (Windows)")
        return False
    
    if missing:
        print(f"❌ Missing files: {', '.join(missing)}")
        return False
    
    print("✅ Configuration files exist")
    return True


def check_environment():
    """Check environment variables"""
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    required_vars = [
        'GCS_BUCKET_NAME', 'GCS_PROJECT_ID', 
        'MLFLOW_TRACKING_URI', 'MLFLOW_EXPERIMENT_NAME'
    ]
    
    missing = []
    for var in required_vars:
        if not os.getenv(var):
            missing.append(var)
    
    if missing:
        print(f"⚠️  Missing environment variables: {', '.join(missing)}")
        print("   Update .env file with your configurations")
        return False
    
    print("✅ Environment variables configured")
    return True


def main():
    """Run all checks"""
    print("=" * 80)
    print("AI Resume Screener - Project Initialization")
    print("=" * 80)
    print()
    
    checks = [
        ("Dependencies", check_dependencies),
        ("Directories", check_directories),
        ("Configuration", check_config),
        ("Environment", check_environment),
    ]
    
    all_passed = True
    for name, check_func in checks:
        print(f"Checking {name}...")
        if not check_func():
            all_passed = False
        print()
    
    print("=" * 80)
    if all_passed:
        print("✅ All checks passed! Project is ready.")
        print()
        print("Next steps:")
        print("1. Run: python example.py (train a sample model)")
        print("2. Run: python api/app.py (start the API)")
        print("3. Run: docker-compose up (start all services)")
    else:
        print("⚠️  Some checks failed. Please fix the issues above.")
    print("=" * 80)


if __name__ == "__main__":
    main()
