# Marketing Analytics Platform

## Overview

The Marketing Analytics Platform is an end-to-end Analytics Engineering project built using Google BigQuery, dbt, Python, and AI-powered reporting.

The project transforms raw marketing, customer, campaign, product, and transaction data into trusted business-ready datasets that support reporting, experimentation analysis, customer analytics, and executive decision-making.

The platform demonstrates modern Analytics Engineering practices including:

- Data Warehousing with Google BigQuery
- Dimensional Modeling using Star Schema principles
- dbt Transformations and Modular Data Modeling
- Incremental Data Processing
- Historical Tracking with dbt Snapshots
- Automated Data Quality Validation using dbt Tests
- Business Intelligence and Reporting
- AI-Powered Executive Insight Generation

> **Dataset Source & Disclosure:** Built on a public Kaggle retail & marketing dataset (see the Kaggle dataset page for its license). The dataset appears synthetic—for example, `expected_uplift` is a preset metadata field in `data/campaigns.csv` rather than a measured lift, `gross_revenue` encodes refunds as negative values, and `experiment_group` is assigned at the event level rather than the user level.

---

## Business Problem

Marketing and business teams often struggle to answer important questions because data is fragmented across multiple sources and lacks a governed analytics layer.

This platform was designed to answer questions such as:

* Which campaigns generate the highest revenue?
* Which marketing channels perform best?
* Where do customers drop off in the conversion funnel?
* Which customer segments are most valuable?
* How effective are A/B test variations?
* How can analytical pipelines scale efficiently as data volume grows?

---

## Architecture

![Architecture Diagram](dashboards/Flow.png)

### High-Level Data Flow

```text
Raw Marketing Data
        │
        ▼
Google BigQuery
        │
        ▼
dbt Transformation Layer
 ├── Staging Models
 ├── Dimension Models
 ├── Fact Models
 ├── Incremental Models
 └── Snapshots
        │
        ▼
Business Analytics Marts
        │
 ┌──────┴──────────────┐
 │                     │
 ▼                     ▼

Dashboards      AI Executive Reporting
```

---

## Technology Stack

| Layer                  | Technology             |
| ---------------------- | ---------------------- |
| Data Warehouse         | Google BigQuery        |
| Analytics Engineering  | dbt                    |
| Data Modeling          | Star Schema            |
| Data Quality           | dbt Tests              |
| Historical Tracking    | dbt Snapshots          |
| Incremental Processing | dbt Incremental Models |
| Programming            | Python                 |
| Dashboarding           | Looker Studio          |
| AI Reporting           | OpenRouter + Llama     |
| Version Control        | Git & GitHub           |

---

## Data Model

### Dimensions

* dim_customers
* dim_products
* dim_campaigns

### Facts

* fct_transactions
* fct_events

### Advanced Models

* fct_transactions_incremental
* customer_snapshot

---

## dbt Lineage

The lineage graph below demonstrates how source tables flow through staging, dimensions, facts, snapshots, and business marts.

![dbt Lineage](dashboards/dbt-dag.png)

---

## Analytics Engineering Implementation

### Staging Models

Raw source data is standardized and cleaned through dedicated staging models.

* stg_transactions
* stg_customers
* stg_products
* stg_campaigns
* stg_events

### Dimension Models

Business entities are modeled using dimension tables.

* dim_customers
* dim_products
* dim_campaigns

### Fact Models

Business events are modeled using fact tables.

* fct_transactions
* fct_events

### Business Marts

The platform provides business-ready marts for reporting and analytics.

* mart_sales_summary
* mart_campaign_performance
* mart_customer_analytics
* mart_conversion_funnel
* mart_ab_test_performance
* mart_customer_cohort_retention

---

## Incremental Processing

A dedicated incremental model was implemented to process only newly arrived transaction data rather than rebuilding the full dataset.

### Benefits

* Faster execution
* Reduced BigQuery processing costs
* Improved scalability
* Production-oriented architecture

### Example

```sql
{{ config(
    materialized='incremental',
    unique_key='transaction_id'
) }}

SELECT *
FROM {{ source('marketing_analytics', 'raw_transactions_incremental') }}

{% if is_incremental() %}

WHERE timestamp >
(
    SELECT MAX(timestamp)
    FROM {{ this }}
)

{% endif %}
```

---

## Historical Snapshots

A dbt snapshot was implemented to preserve historical customer state.

Snapshot:

```text
customer_snapshot
```

This enables:

* Historical customer analysis
* Change tracking
* Slowly Changing Dimension (SCD Type 2) style reporting

### Snapshot Example

```sql
{% snapshot customer_snapshot %}

{{
config(
    unique_key='customer_id',
    strategy='check',
    check_cols='all'
)
}}

SELECT *
FROM {{ ref('dim_customers') }}

{% endsnapshot %}
```

---

## Data Quality & Governance

Automated data quality checks were implemented using dbt tests.

### Implemented Tests

* not_null
* unique
* accepted_values
* relationships

These tests help ensure data reliability and analytical trustworthiness.

---

## Dashboard Examples

### 1. Marketing & Sales Performance Dashboard

![Sales Dashboard](dashboards/sales_performance_dashboard.jpg)

**Source Mart:** `mart_sales_summary`

**Key Metrics:**
* **Transactions:** 92.7K (92,678)
* **Refunds:** 2.7K (2,704; ~2.92% refund rate; -$256,302.95 refunded)
* **Units Sold:** 128.0K (128,048)
* **Gross Revenue (Pre-Refund):** $8.63M ($8,630,269.31)
* **Net Revenue (Post-Refund):** $8.37M ($8,373,966.36)
* **Average Order Value:** $90.36 net / $93.12 gross weighted AOV (Looker Studio's $88.6 card is an unweighted average across mart rows)
* **Revenue by Channel (Pre-Refund):** Unattributed ($1.74M), Affiliate ($1.65M), Paid Search ($1.58M), Email ($1.40M), Display ($1.25M), Social ($1.00M)
* **Revenue by Loyalty Tier:** Bronze (53.5%), Silver (27.5%), Gold (15.2%), Platinum (3.8%)
* **Revenue by Product Category:** Electronics ($3.55M), Home ($2.05M), Fashion ($1.34M), Sports ($1.00M), Beauty ($381K), Grocery ($301K)

**Key Insights:**
* **Attribution Opportunity:** `Unattributed` is the largest revenue ($1.74M) and refund (550) bucket, indicating a need to tighten campaign/UTM tracking.
* **Category & Tier Concentration:** Electronics and Home drive ~65% of revenue, while Bronze and Silver tiers contribute 81% of revenue—highlighting upsell potential to Gold/Platinum.
* **Net vs. Gross Revenue Fix:** In the raw CSV, refunded rows (`refund_flag = 1`) are encoded as negative `gross_revenue` (-$256,302.95). `dbt/models/staging/stg_transactions.sql` separates pre-refund gross sales (**$8.63M**) from post-refund net revenue (**$8.37M**) so Gross > Net.

---

### 2. Marketing Campaign Performance Dashboard

![Campaign Dashboard](dashboards/market_campaign.jpg)

**Source Mart:** `mart_campaign_performance`

**Key Metrics:**
* **Total Campaign Revenue (Post-Refund):** $6.7M ($6,683,846.32)
* **Avg Expected Uplift *(source dataset field)*:** 8.67% (`expected_uplift` is a pre-configured campaign target in `data/campaigns.csv`, not a measured causal lift)
* **Total Refunds:** 2.2K (2,154)
* **Distinct Users:** ~100K (99,998 distinct customers across campaigns; Looker Studio's 906.3K scorecard sums per-campaign unique counts across 50 campaigns)
* **Revenue by Channel (Post-Refund):** Affiliate ($1.61M), Paid Search ($1.53M), Email ($1.36M), Display ($1.21M), Social ($973K)
* **Revenue by Objective (Post-Refund):** Reactivation ($1.96M / 29.3%), Retention ($1.82M / 27.2%), Cross-sell ($1.60M / 24.0%), Acquisition ($1.31M / 19.6%)
* **Revenue by Target Segment (Post-Refund):** New Customers ($1.70M), Deal Seekers ($1.32M), Churn Risk ($1.30M), High Value ($1.23M), All ($1.13M)

**Key Insights:**
* **Top Performing Channel:** Affiliate leads all marketing channels in both post-refund revenue ($1.61M) and average expected uplift (0.099), followed by Paid Search ($1.53M).
* **Lifecycle Marketing Drives Majority of Revenue:** Reactivation and Retention together account for 56.4% ($3.77M) of campaign-attributed net revenue.
* **Strongest Segment:** `New Customers` ($1.70M) outperforms all other target segments.

---

### 3. Customer Conversion Funnel Dashboard

![Funnel Dashboard](dashboards/Customer.jpg)

**Source Mart:** `mart_conversion_funnel`

**Key Metrics:**
* **Total Funnel Entrants (`view`):** 99,997
* **Total Purchases (`purchase`):** 64,035
* **Overall Conversion Rate:** 64.04%
* **Largest Drop-Off Rate:** 35.96% (at `purchase`)
* **Stage Breakdown:**
  * `view`: 99,997 users (100.00% conversion | 0.00% drop-off)
  * `click`: 97,725 users (97.73% conversion | 2.27% drop-off)
  * `add_to_cart`: 94,228 users (94.23% conversion | 5.77% drop-off)
  * `purchase`: 64,035 users (64.04% conversion | 35.96% drop-off)

**Key Insights:**
* **High Top-of-Funnel Engagement:** 94.23% of viewers progress to `add_to_cart`, showing low friction in discovery and product selection.
* **Checkout Bottleneck:** 30,193 users who added items to their cart did not complete a purchase (a 30.19 percentage-point drop from `add_to_cart` to `purchase`), making checkout optimization the highest-leverage conversion opportunity.

---

### 4. A/B Testing & Experimentation Dashboard

![A/B Test Dashboard](dashboards/ab_testing.jpg)

**Source Mart:** `mart_ab_test_performance`

**Key Metrics:**
* **Distinct Users:** ~100K (100,000 distinct customers in `events.csv`; Looker Studio's 296.3K scorecard sums per-group counts)
* **Total Events:** 2.0M (2,000,000)
* **Highest Conversion Rate:** 43.1% (43.07%, Control)
* **Avg Session Duration:** 2.2 min (2.18 min Control / Variant_A, 2.17 min Variant_B)
* **Group Breakdown & Statistical Tests (`analysis/ab_test_analysis.py`):**
  * **Control:** 100,000 users, 43,069 purchase users, **43.07%** conversion rate, 2.18 min avg session (1,198,404 events)
  * **Variant_B:** 98,116 users, 22,221 purchase users, **22.65%** conversion rate (**-20.42 pp** vs. Control, 95% CI: `[-20.82 pp, -20.02 pp]`, $z = -96.68$, $p < 0.0001$), 2.17 min avg session (400,183 events)
  * **Variant_A:** 98,199 users, 18,928 purchase users, **19.28%** conversion rate (**-23.79 pp** vs. Control, 95% CI: `[-24.19 pp, -23.40 pp]`, $z = -114.23$, $p < 0.0001$), 2.18 min avg session (401,413 events)
* **Sample Ratio Mismatch (SRM) Check:** $\chi^2 = 22.95$, $p = 1.04 \times 10^{-5}$ (**SRM failed**)

**Key Insights:**
* **Do Not Ship Test Variants:** `Control` (43.07%) significantly outperforms `Variant_B` (-20.42 pp, $p < 0.0001$) and `Variant_A` (-23.79 pp, $p < 0.0001$), while session duration remains flat (~2.18 min) across all groups.
* **Experimentation Validity Finding (SRM & Leakage):** The experiment fails the SRM check ($p = 1.04 \times 10^{-5}$), `Control` receives ~60% of all events (1.20M of 2.00M), and the same ~100K users appear across multiple experiment groups due to event-level rather than user-level randomization. Because two-proportion z-tests assume independent groups, the z-tests and 95% confidence intervals above should be interpreted as **descriptive** rather than strictly causal; enforcing mutually exclusive user-level assignment is required for valid future experiments.

---

## AI Executive Reporting

An AI reporting layer was built using Python and OpenRouter.

The workflow:

1. Query business marts from BigQuery
2. Aggregate business KPIs
3. Build structured business context
4. Send context to an LLM
5. Generate executive-level business insights

Generated reports include:

* Executive Summary
* Sales Performance Analysis
* Marketing Analysis
* Funnel Analysis
* Experiment Evaluation
* Strategic Recommendations
* Risks & Opportunities

The generated report is available at `ai/executive_report.md`.

### Example Executive Summary

- Total gross revenue (pre-refund): $8,630,269.31 (net post-refund: $8,373,966.36)
- Total transactions: 92,678
- Top marketing channel: Affiliate
- Best A/B test variant: Control

[View the full executive report](ai/executive_report.md)

This demonstrates how traditional analytics platforms can be enhanced using Generative AI.

---

## Repository Structure

```text
marketing-analytics-platform/
├── README.md
├── requirements.txt
├── .gitignore
├── ai/
│   ├── generate_insights.py
│   ├── executive_report.py
│   ├── executive_report.md
│   └── prompts/
├── analysis/
│   └── ab_test_analysis.py
├── credentials/
│   ├── .gitkeep
│   └── README.md
├── dashboards/
│   ├── README.md
│   ├── sales_performance_dashboard.jpg
│   ├── market_campaign.jpg
│   ├── Customer.jpg
│   ├── ab_testing.jpg
│   ├── Architecture.png
│   ├── Flow.png
│   └── dbt-dag.png
├── data/
├── dbt/
├── docs/
└── python/
```

---

## How to Run

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Credentials

Place your Google Cloud service account file in:

```text
credentials/service-account.json
```

### Execute dbt

```bash
cd dbt

dbt deps
dbt run
dbt test
dbt snapshot
```

### Generate Documentation

```bash
dbt docs generate
dbt docs serve
```

---

## Business Impact

* **Governed Revenue & Scale:** Centralized **$8.63M** in gross sales (**$8.37M** net of **$256.3K** refunds) across **92,678** transactions, **~100K** distinct users, and **2.0M** behavioral events into BigQuery star-schema marts.
* **Attribution Gap Identified:** Flagged **$1.74M** in pre-refund revenue (20.2% of gross sales) and **550** refunds as `Unattributed`, highlighting a clear target for UTM/campaign tracking remediation.
* **Checkout Conversion Opportunity:** Isolated the primary funnel bottleneck at `add_to_cart` → `purchase`, where **30,193** of **94,228** carted users dropped off (**32.0%** cart-to-purchase drop, contributing to a **35.96%** overall view-to-purchase loss).
* **Experimentation Findings & Hygiene:** Showed that `Variant_A` and `Variant_B` trailed `Control` by **20.4–23.8 pp** ($p < 0.0001$, descriptive), and surfaced an SRM failure ($\chi^2 = 22.95, p = 1.04 \times 10^{-5}$) caused by event-level rather than user-level randomization.
* **Automated Executive Reporting:** Built an LLM-powered pipeline (`ai/generate_insights.py`) that queries BigQuery marts to generate structured executive briefings.

---

## Key Learnings

This project demonstrates practical experience with:

* Analytics Engineering
* Data Warehousing
* Dimensional Modeling
* Incremental Data Processing
* Historical Snapshots
* Data Quality Testing
* Business Intelligence
* AI-Augmented Analytics
* End-to-End Data Platform Design

---

## Future Enhancements

Potential future improvements include:

* Real-time streaming ingestion
* Workflow orchestration with Airflow
* Marketing attribution modeling
* Customer lifetime value prediction
* Forecasting and predictive analytics
* Natural language analytics assistant
