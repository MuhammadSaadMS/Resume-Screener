import sys
import os
from pathlib import Path
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
import numpy as np
import joblib
import lightgbm as lgb
import re
from loguru import logger
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Import PDF util only
from utils.text_utils import extract_text_from_pdf

app = Flask(__name__)
CORS(app)

# --- CONFIGURATION ---
UPLOAD_FOLDER = project_root / 'data' / 'uploads'
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB limit

# --- GLOBAL MODELS ---
scorer = None
embedder = None
scaler = None

def clean_text(text):
    text = str(text).lower()
    return re.sub(r'[^\w\s]', '', text)

@app.route('/', methods=['GET'])
def index():
    return "<h1>🚀 AI Resume Screener API is Running!</h1><p>Use POST /api/screen-resume to test.</p>"
    
def load_models():
    global scorer, embedder, scaler
    logger.info("⏳ Loading Production Models...")
    
    try:
        MODELS_DIR = project_root / "models" / "saved_models"
        
        # 1. Load LightGBM
        model_path = MODELS_DIR / "resume_scorer_lightgbm.txt"
        if not model_path.exists():
            raise FileNotFoundError(f"Model not found at {model_path}")
            
        scorer = lgb.Booster(model_file=str(model_path))
        
        # 2. Load Preprocessor
        prep_path = MODELS_DIR / "preprocessor.pkl"
        if not prep_path.exists():
            raise FileNotFoundError(f"Preprocessor not found at {prep_path}")
            
        state = joblib.load(prep_path)
        scaler = state['scaler']
        
        # 3. Load Embedder
        embedder = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        
        logger.success("✅ System Ready! Models loaded successfully.")
    except Exception as e:
        logger.error(f"❌ CRITICAL ERROR loading models: {e}")

@app.route('/health', methods=['GET'])
def health():
    status = "healthy" if scorer else "degraded"
    return jsonify({"status": status, "mode": "Production (Feature Eng)"})

@app.route('/api/screen-resume', methods=['POST'])
def screen_resume():
    try:
        # 1. Validation
        if not scorer:
            return jsonify({'error': 'Models not loaded.'}), 500
            
        if 'resume_file' not in request.files:
            return jsonify({'error': 'No resume_file provided'}), 400
        if 'job_description' not in request.form:
            return jsonify({'error': 'No job_description provided'}), 400
            
        file = request.files['resume_file']
        job_desc = request.form['job_description']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        # 2. Save & Read File
        filename = secure_filename(file.filename)
        filepath = app.config['UPLOAD_FOLDER'] / filename
        file.save(filepath)
        
        try:
            if filename.lower().endswith('.pdf'):
                resume_text = extract_text_from_pdf(str(filepath))
            else:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    resume_text = f.read()
        finally:
            if filepath.exists(): filepath.unlink()

        # 3. FEATURE ENGINEERING
        res_clean = clean_text(resume_text)
        job_clean = clean_text(job_desc)
        
        # FIX IS HERE: use show_progress_bar instead of show_progress
        r_emb = embedder.encode([res_clean], show_progress_bar=False)
        j_emb = embedder.encode([job_clean], show_progress_bar=False)
        
        sim = cosine_similarity(r_emb, j_emb)[0][0]
        r_len = len(res_clean)
        j_len = len(job_clean)
        
        features = np.array([[sim, r_len, j_len]])
        features_scaled = scaler.transform(features)
        
        raw_score = scorer.predict(features_scaled)[0]
        final_score = float(np.clip(raw_score, 0, 1))

        return jsonify({
            "match_score": final_score,
            "match_percentage": round(final_score * 100, 1),
            "details": {
                "ai_similarity_score": float(sim),
                "resume_length": r_len,
                "status": "High Match" if final_score > 0.7 else "Low Match"
            }
        })

    except Exception as e:
        logger.error(f"API Error: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    load_models()
    app.run(port=5001, debug=True)