import sys
import os
from pathlib import Path
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename
import numpy as np
import joblib
from loguru import logger
from sklearn.metrics.pairwise import cosine_similarity

# Add project root to path so imports work
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

# Import your modules
from models.trainer import ResumeScorer
from models.embeddings import EmbeddingGenerator
from utils.text_utils import extract_text_from_pdf, clean_text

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
feature_names = []

def load_models():
    global scorer, embedder, scaler, feature_names
    logger.info("⏳ Loading Production Models...")
    
    try:
        # 1. Load LightGBM
        model_path = project_root / "models" / "saved_models" / "resume_scorer_lightgbm.txt"
        scorer = ResumeScorer(model_type='lightgbm')
        scorer.load_model(model_path)
        
        # 2. Load Preprocessor (Scaler + Feature Names)
        prep_path = project_root / "models" / "saved_models" / "preprocessor.pkl"
        state = joblib.load(prep_path)
        scaler = state['scaler']
        feature_names = state.get('features', ['cosine_sim', 'resume_len', 'job_len'])
        
        # 3. Load Embedder
        embedder = EmbeddingGenerator(use_sentence_transformers=True)
        
        logger.success("✅ System Ready! Models loaded successfully.")
    except Exception as e:
        logger.error(f"❌ CRITICAL ERROR loading models: {e}")
        logger.error("Did you run 'verify_local.py' successfully first?")
        sys.exit(1)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "healthy", "mode": "Production (Feature Eng)"})

@app.route('/api/screen-resume', methods=['POST'])
def screen_resume():
    try:
        # 1. Validation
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
            # Clean up temp file immediately
            if filepath.exists(): filepath.unlink()

        # 3. FEATURE ENGINEERING (The Magic Step)
        # A. Clean
        res_clean = clean_text(resume_text)
        job_clean = clean_text(job_description)
        
        # B. Embed
        # Note: We pass lists to encode()
        r_emb = embedder.encode([res_clean], show_progress=False)
        j_emb = embedder.encode([job_clean], show_progress=False)
        
        # C. Calculate Features [cosine_sim, resume_len, job_len]
        # Must match training order exactly!
        sim = cosine_similarity(r_emb, j_emb)[0][0]
        r_len = len(res_clean)
        j_len = len(job_clean)
        
        features = np.array([[sim, r_len, j_len]])
        
        # D. Scale
        features_scaled = scaler.transform(features)
        
        # E. Predict
        raw_score = scorer.predict(features_scaled)[0]
        
        # Handle 0-100 vs 0-1 scale automatically
        final_score = raw_score / 100.0 if raw_score > 1.0 else raw_score
        final_score = float(np.clip(final_score, 0, 1))

        # 4. Generate Response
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