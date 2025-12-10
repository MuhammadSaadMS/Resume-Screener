"""
Sample Jupyter notebook for exploring resume screening
"""
# This notebook demonstrates how to use the resume screener

# Import libraries
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd().parent))

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from data import create_sample_dataset, DataPreprocessor
from models import EmbeddingGenerator, ResumeScorer
from utils import setup_logger

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)

# Setup logging
setup_logger()

print("✅ Setup complete! Ready to explore resume screening.")
