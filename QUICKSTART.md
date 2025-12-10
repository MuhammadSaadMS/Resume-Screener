# Quick Start Guide

## 1. Setup

```bash
# Windows
setup.bat

# Linux/Mac
chmod +x setup.sh
./setup.sh
```

## 2. Configure Environment

Edit `.env` file with your GCS credentials:
```
GCS_BUCKET_NAME=your-bucket
GCS_PROJECT_ID=your-project
GOOGLE_APPLICATION_CREDENTIALS=path/to/key.json
```

## 3. Train Model

```bash
python example.py
```

## 4. Start API

```bash
python api/app.py
```

## 5. Test API

```bash
curl http://localhost:5001/health
```

## 6. Docker Deployment

```bash
docker-compose up -d
```

## Key URLs

- **API**: http://localhost:5001
- **MLflow**: http://localhost:5000
- **Airflow**: http://localhost:8080

## Common Commands

```bash
# Train model
python models/train_model.py

# Start API
python api/app.py

# Run tests
pytest tests/

# Start MLflow
mlflow server --host 0.0.0.0 --port 5000

# Start Airflow
airflow webserver --port 8080
airflow scheduler

# DVC commands
dvc add data/raw/dataset.parquet
dvc push
dvc pull
```

## Troubleshooting

**Issue**: Import errors
**Solution**: Activate virtual environment
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

**Issue**: GCS authentication errors
**Solution**: Set credentials
```bash
export GOOGLE_APPLICATION_CREDENTIALS="path/to/key.json"
```

**Issue**: Port already in use
**Solution**: Change port in .env file
```
FLASK_PORT=5002
```
