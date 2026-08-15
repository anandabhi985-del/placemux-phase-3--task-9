import os
import sqlite3
import numpy as np
import pandas as pd
from scipy import stats

def analyze_experiment(df_exp, exp_name):
    control = df_exp[df_exp['variant'] == 'control']
    treatment = df_exp[df_exp['variant'] == 'treatment']
    
    n_c, n_t = len(control), len(treatment)
    conv_c, conv_t = control['converted'].sum(), treatment['converted'].sum()
    
    p_c = conv_c / n_c
    p_t = conv_t / n_t
    
    # 1. Sample Ratio Mismatch (SRM) Test (Chi-Square Goodness of Fit)
    observed = [n_c, n_t]
    expected = [(n_c + n_t) / 2, (n_c + n_t) / 2]
    chi2_stat, srm_p_value = stats.chisquare(observed, f_exp=expected)
    srm_flag = srm_p_value < 0.01
    
    # 2. Two-Proportion Z-Test for Conversion Lift
    p_pooled = (conv_c + conv_t) / (n_c + n_t)
    se_diff = np.sqrt(p_pooled * (1 - p_pooled) * (1/n_c + 1/n_t))
    z_stat = (p_t - p_c) / se_diff if se_diff > 0 else 0
    p_value = 2 * (1 - stats.norm.cdf(abs(z_stat)))
    
    # 3. Relative Lift & 95% Confidence Interval
    relative_lift = ((p_t - p_c) / p_c) * 100 if p_c > 0 else 0
    se_rel = (se_diff / p_c) * 100 if p_c > 0 else 0
    ci_lower = relative_lift - (1.96 * se_rel)
    ci_upper = relative_lift + (1.96 * se_rel)
    
    # 4. Guardrail Verification (Latency & Server Error Rate)
    p95_latency = treatment['latency_ms'].quantile(0.95)
    error_rate = (treatment['http_status'] == 500).mean() * 100
    guardrails_passed = (p95_latency < 800) and (error_rate < 1.0)
    
    # Decision Protocol Logic
    if srm_flag:
        verdict = "REJECT / INVALID: Sample Ratio Mismatch (SRM) detected"
    elif p_value < 0.05 and relative_lift > 0 and guardrails_passed:
        verdict = "SHIP: Statistically significant lift with healthy guardrails"
    elif not guardrails_passed:
        verdict = "BLOCK: Guardrail degradation breach"
    else:
        verdict = "NO SHIP: Inconclusive / No significant lift"
        
    return {
        'Experiment': exp_name,
        'Control_Size': n_c,
        'Treatment_Size': n_t,
        'SRM_P_Value': round(srm_p_value, 4),
        'SRM_Status': 'FAILED (SRM)' if srm_flag else 'PASSED',
        'Control_Conv_Pct': round(p_c * 100, 2),
        'Treatment_Conv_Pct': round(p_t * 100, 2),
        'Relative_Lift_Pct': round(relative_lift, 2),
        '95pct_CI': f"[{round(ci_lower, 2)}%, {round(ci_upper, 2)}%]",
        'P_Value': round(p_value, 4),
        'Guardrails_Status': 'PASSED' if guardrails_passed else 'FAILED',
        'Decision': verdict
    }

def run_experiment_suite():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.abspath(os.path.join(script_dir, '..', 'data', 'experiment_logs.csv'))
    
    df = pd.read_csv(data_path)
    experiments = df['experiment_id'].unique()
    
    summary_results = []
    for exp in experiments:
        exp_data = df[df['experiment_id'] == exp]
        summary_results.append(analyze_experiment(exp_data, exp))
        
    res_df = pd.DataFrame(summary_results)
    
    # Save formatted readout to reports/
    reports_dir = os.path.abspath(os.path.join(script_dir, '..', 'reports'))
    os.makedirs(reports_dir, exist_ok=True)
    report_file = os.path.join(reports_dir, 'experiment_readout_summary.txt')
    
    with open(report_file, 'w') as f:
        f.write("=== TASK 9: AUTOMATED EXPERIMENT READOUTS & STATISTICAL AUDIT ===\n\n")
        f.write(res_df.to_string(index=False))
        
    return res_df, report_file

if __name__ == "__main__":
    df_readout, out_file = run_experiment_suite()
    print("=== AUTOMATED EXPERIMENT READOUT OUTPUT ===")
    print(df_readout.to_string(index=False))
    print(f"\nReport successfully saved to: {out_file}")