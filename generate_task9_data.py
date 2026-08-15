import os
import pandas as pd
import numpy as np
import uuid
from datetime import datetime, timedelta

np.random.seed(909)
start_date = datetime(2026, 8, 10, 8, 0, 0)

# ----------------------------------------------------
# 1. Experiment 1: Assessment Card Redesign (Healthy Split)
# ----------------------------------------------------
exp1_users = 2000
exp1_rows = []

for i in range(exp1_users):
    user_id = f"usr_{uuid.uuid4().hex[:8]}"
    variant = np.random.choice(['control', 'treatment'], p=[0.50, 0.50])
    ts = start_date + timedelta(minutes=int(np.random.randint(0, 1440)))
    
    # Baseline conversion: Control 8.0%, Treatment 11.5%
    conv_prob = 0.115 if variant == 'treatment' else 0.080
    converted = 1 if np.random.rand() < conv_prob else 0
    revenue = float(np.random.choice([49.99, 99.99])) if converted else 0.0
    latency = int(np.random.normal(320, 50))
    status = 500 if np.random.rand() < 0.005 else 200 # Guardrail metric
    
    exp1_rows.append(['EXP_ASSESSMENT_V2', user_id, variant, ts, converted, revenue, latency, status])

# ----------------------------------------------------
# 2. Experiment 2: Broken Routing Experiment (SRM Trigger)
# ----------------------------------------------------
exp2_users = 1500
exp2_rows = []

for i in range(exp2_users):
    user_id = f"usr_{uuid.uuid4().hex[:8]}"
    # Assignment bug: 43% vs 57% allocation despite 50/50 config
    variant = np.random.choice(['control', 'treatment'], p=[0.43, 0.57])
    ts = start_date + timedelta(minutes=int(np.random.randint(0, 1440)))
    
    converted = 1 if np.random.rand() < 0.09 else 0
    revenue = float(np.random.choice([49.99, 99.99])) if converted else 0.0
    latency = int(np.random.normal(350, 60))
    status = 200
    
    exp2_rows.append(['EXP_ROUTING_SRM_BUG', user_id, variant, ts, converted, revenue, latency, status])

df = pd.DataFrame(exp1_rows + exp2_rows, columns=[
    'experiment_id', 'user_id', 'variant', 'timestamp', 
    'converted', 'revenue', 'latency_ms', 'http_status'
])

output_dir = os.path.dirname(os.path.abspath(__file__))
output_file = os.path.join(output_dir, 'experiment_logs.csv')
df.to_csv(output_file, index=False)

print(f"Task 9 experiment logs generated: {len(df)} records saved to '{output_file}'.")