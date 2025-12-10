import pandas as pd

def check_quality():
    print("🕵️ INSPECTING DATA QUALITY...")
    try:
        # Load just 10 rows
        df = pd.read_parquet('train1.parquet')
        
        # Handle column naming again just in case
        cols = df.columns
        res_col = 'resume' if 'resume' in cols else 'resume_text'
        job_col = 'jobpost' if 'jobpost' in cols else 'job_description'
        
        print(f"\n--- SAMPLE RESUME (First 500 chars) ---")
        print(df[res_col].iloc[0][:500])
        
        print(f"\n--- SAMPLE JOB (First 500 chars) ---")
        print(df[job_col].iloc[0][:500])
        
        print("\n--- STATISTICS ---")
        print(f"Total Rows: {len(df)}")
        print(f"Empty Resumes: {df[res_col].isnull().sum()}")
        print(f"Empty Jobs: {df[job_col].isnull().sum()}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    check_quality()