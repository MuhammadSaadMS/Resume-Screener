import pandas as pd
import random

def convert_kaggle_to_parquet():
    print("🔄 CONVERTING KAGGLE DATASET...")
    
    # 1. Load the CSV you downloaded
    try:
        df = pd.read_csv('UpdatedResumeDataSet.csv')
    except:
        print("❌ Error: Could not find 'UpdatedResumeDataSet.csv'. Please download it from Kaggle.")
        return

    # 2. Define Job Description Templates per Category
    # We create realistic job descriptions based on the resume category
    job_templates = {
        'Data Science': "Looking for a Data Scientist with experience in Python, Pandas, and Machine Learning. Statistics background required.",
        'HR': "Hiring Human Resources Manager. Must manage recruitment, employee relations, and compliance.",
        'Advocate': "Legal Advocate needed. Experience in court proceedings, legal documentation, and client representation.",
        'Arts': "Creative Artist wanted. Skills in visual arts, design tools, and creative direction.",
        'Web Designing': "Web Designer needed. HTML, CSS, JavaScript and UI/UX principles required.",
        'Mechanical Engineer': "Mechanical Engineer required. CAD software, thermodynamics, and manufacturing process knowledge.",
        'Sales': "Sales Executive wanted. Strong communication skills, lead generation, and target achievement.",
        'Health and fitness': "Fitness Trainer needed. Certification in training, nutrition planning, and client wellness.",
        'Civil Engineer': "Civil Engineer required for construction projects. AutoCAD, structural analysis, and site management.",
        'Java Developer': "Java Developer needed. Spring Boot, Hibernate, and Microservices experience required.",
        'Business Analyst': "Hiring Business Analyst. SQL, Tableau, and requirement gathering skills needed.",
        'SAP Developer': "SAP Developer required. ABAP, SAP modules, and enterprise integration experience.",
        'Automation Testing': "QA Automation Engineer. Selenium, Python/Java, and test script writing.",
        'Electrical Engineering': "Electrical Engineer needed. Circuit design, power systems, and electronics.",
        'Operations Manager': "Operations Manager wanted. Supply chain, logistics, and team supervision.",
        'Python Developer': "Python Developer needed. Django/Flask, API development, and scripting.",
        'DevOps Engineer': "DevOps Engineer required. AWS, Docker, Kubernetes, and CI/CD pipelines.",
        'Network Security': "Network Security Analyst. Firewalls, cyber security protocols, and network monitoring.",
        'PMO': "Project Management Officer. Agile, Scrum, and project tracking tools.",
        'Database': "Database Administrator. SQL Server, Oracle, and performance tuning.",
        'Hadoop': "Big Data Engineer. Hadoop, Spark, and distributed computing.",
        'ETL Developer': "ETL Developer needed. Informatica, SQL, and data warehousing.",
        'DotNet Developer': ".NET Developer. C#, ASP.NET, and MVC framework experience.",
        'Blockchain': "Blockchain Developer. Smart contracts, Ethereum, and cryptography.",
        'Testing': "Software Tester. Manual and automated testing methodologies."
    }

    # 3. Create Pairs
    new_data = []
    
    for index, row in df.iterrows():
        category = row['Category']
        resume = row['Resume']
        
        # Positive Match (Same Category)
        if category in job_templates:
            new_data.append({
                'resume_text': resume,
                'job_description': job_templates[category],
                'match_score': 1.0  # It's a match!
            })
            
            # Negative Match (Random Different Category)
            other_cat = random.choice(list(job_templates.keys()))
            while other_cat == category:
                other_cat = random.choice(list(job_templates.keys()))
                
            new_data.append({
                'resume_text': resume,
                'job_description': job_templates[other_cat],
                'match_score': 0.0  # Mismatch!
            })

    # 4. Save as Parquet
    final_df = pd.DataFrame(new_data)
    
    # Shuffle
    final_df = final_df.sample(frac=1).reset_index(drop=True)
    
    # Split
    split_idx = int(len(final_df) * 0.8)
    train_df = final_df.iloc[:split_idx]
    test_df = final_df.iloc[split_idx:]
    
    train_df.to_parquet('train1.parquet')
    test_df.to_parquet('test.parquet')
    test_df.to_parquet('validation.parquet') # Use test for val for simplicity
    
    print(f"✅ SUCCESS! Created {len(final_df)} rows of High-Quality English Data.")
    print("files saved: train1.parquet, test.parquet, validation.parquet")

if __name__ == "__main__":
    convert_kaggle_to_parquet()