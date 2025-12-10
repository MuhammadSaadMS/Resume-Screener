import sys
import joblib
import pandas as pd
import numpy as np
import lightgbm as lgb
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import re
import warnings
warnings.filterwarnings("ignore")

def run_check():
    print("🕵️ STARTING FINAL VERIFICATION (Feature Engineering Mode)")
    
    # 1. Load Artifacts
    model = lgb.Booster(model_file="models/saved_models/resume_scorer_lightgbm.txt")
    state = joblib.load("models/saved_models/preprocessor.pkl")
    scaler = state['scaler']
    features = state['features'] # ['cosine_sim', 'resume_len', 'job_len']
    embedder = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    
    # 2. Helper
    def predict(res, job):
        # A. Calculate Similarity
        r_emb = embedder.encode([str(res).lower()])
        j_emb = embedder.encode([str(job).lower()])
        sim = cosine_similarity(r_emb, j_emb)[0][0]
        
        # B. Calculate Lengths
        r_len = len(res)
        j_len = len(job)
        
        # C. Create Feature Vector
        # Must match training order: [cosine_sim, resume_len, job_len]
        feats = np.array([[sim, r_len, j_len]])
        
        # D. Scale
        feats_scaled = scaler.transform(feats)
        
        # E. Predict
        return float(np.clip(model.predict(feats_scaled)[0], 0, 1))

    # 3. Test
    good = "Senior Python Developer. Expert in Machine Learning, Pandas, and MLOps."
    bad = "Head Chef. Expert in pasta, pizza, and Italian cuisine."
    job = "Looking for Python Developer. Must know Machine Learning, Pandas, and MLOps."
    
    print(f"\n✅ Good Score: {predict(good, job):.4f}")
    print(f"❌ Bad Score:  {predict(bad, job):.4f}")

if __name__ == "__main__":
    run_check()