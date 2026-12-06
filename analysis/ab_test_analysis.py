import glob
import os
import pandas as pd
from google.cloud import bigquery
from google.oauth2 import service_account

import numpy as np
from scipy.stats import chisquare
from statsmodels.stats.proportion import proportions_ztest


# ==========================================
# Create BigQuery Client
# ==========================================

# ==========================================
# BigQuery Authentication
# ==========================================

cred_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
if not cred_path:
    credentials_dir = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "credentials")
    )
    default_path = os.path.join(credentials_dir, "service-account.json")
    if os.path.exists(default_path):
        cred_path = default_path
    else:
        json_files = glob.glob(os.path.join(credentials_dir, "*.json"))
        if json_files:
            cred_path = json_files[0]

credentials = service_account.Credentials.from_service_account_file(cred_path)

client = bigquery.Client(
    credentials=credentials,
    project="dark-bit-493307-d3"
)

# ==========================================
# Query Experiment Mart
# ==========================================

query = """

select
    experiment_group,
    total_users,
    purchase_users,
    conversion_rate
from marketing_analytics.mart_ab_test_performance

"""


# ==========================================
# Load Data Into Pandas
# ==========================================

experiment_data = client.query(query).to_dataframe()


print("\n=== Experiment Metrics ===\n")
print(experiment_data)


# ==========================================
# Function To Run Z-Test
# ==========================================

def run_ab_test(control_row, variant_row):

    count = [
        control_row['purchase_users'],
        variant_row['purchase_users']
    ]

    nobs = [
        control_row['total_users'],
        variant_row['total_users']
    ]

    z_score, p_value = proportions_ztest(
        count,
        nobs
    )

    print("\n====================================")
    print(f"Control vs {variant_row['experiment_group']}")
    print("====================================")

    print(f"Control Conversion Rate : {control_row['conversion_rate']:.4f}")

    print(
        f"{variant_row['experiment_group']} Conversion Rate : "
        f"{variant_row['conversion_rate']:.4f}"
    )

    uplift = (
        variant_row['conversion_rate']
        - control_row['conversion_rate']
    )

    p1 = variant_row['purchase_users'] / variant_row['total_users']
    p2 = control_row['purchase_users'] / control_row['total_users']
    se = np.sqrt(p1 * (1 - p1) / variant_row['total_users'] + p2 * (1 - p2) / control_row['total_users'])
    ci_low, ci_high = uplift - 1.96 * se, uplift + 1.96 * se

    print(f"Observed Difference : {uplift:.4f}")
    print(f"95% CI : [{ci_low:.4f}, {ci_high:.4f}]")

    print(f"Z-Score : {z_score:.4f}")
    print(f"P-Value : {p_value:.10f}")

    if p_value < 0.05:
        print("Result : Statistically Significant")
    else:
        print("Result : NOT Statistically Significant")

    if uplift > 0:
        print("Business Outcome : Variant Improved Conversion")
    else:
        print("Business Outcome : Variant Reduced Conversion")


# ==========================================
# Extract Control Group
# ==========================================

# Sample Ratio Mismatch (SRM) Check
chi2_stat, srm_p_value = chisquare(experiment_data['total_users'])
print("\n====================================")
print("Sample Ratio Mismatch (SRM) Check")
print("====================================")
print(f"Chi-Square : {chi2_stat:.4f}")
print(f"SRM P-Value : {srm_p_value:.6e}")
if srm_p_value < 0.01:
    print("SRM Status : FAILED (Unequal group allocation / event-level leakage)")
else:
    print("SRM Status : PASSED")

control_group = experiment_data[
    experiment_data['experiment_group'] == 'Control'
].iloc[0]


# ==========================================
# Run Tests For All Variants
# ==========================================

variants = experiment_data[
    experiment_data['experiment_group'] != 'Control'
]


for _, variant_row in variants.iterrows():

    run_ab_test(
        control_group,
        variant_row
    )
