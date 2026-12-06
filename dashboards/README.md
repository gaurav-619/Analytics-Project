# Dashboard Assets

This folder contains the Looker Studio dashboard exports, architecture diagrams, and dbt lineage visuals for the Marketing Analytics Platform.

## Dashboards

| Dashboard | File | Source Mart | Key Highlights |
| --- | --- | --- | --- |
| **Marketing & Sales Performance** | `sales_dashboard.jpg` | `mart_sales_summary` | 92.7K transactions, $8.63M gross / $8.37M net revenue (post-fix), $91.3 AOV, 2.7K refunds |
| **Marketing Campaign Performance** | `market_campaign.jpg` | `mart_campaign_performance` | $6.9M campaign revenue, 8.67% avg expected uplift (dataset field), Affiliate top channel ($1.65M) |
| **Customer Conversion Funnel** | `Customer.jpg` | `mart_conversion_funnel` | 99,997 entrants, 64,035 purchases, 64.04% conversion, 35.96% drop-off at purchase |
| **A/B Testing & Experimentation** | `ab_testing.jpg` | `mart_ab_test_performance` | 2.0M events, Control leads at 43.07% conversion vs Variant_B (22.65%) & Variant_A (19.28%) |

## Additional Assets

* `Marketing_&_Sales_Performance_Dashboard.pdf` — PDF export of the Marketing & Sales Performance dashboard
* `Architecture.png` & `Flow.png` — Platform architecture and data flow diagrams
* `dbt-dag.png` — dbt lineage graph

For full metric breakdowns and insights, see the root [README.md](../README.md).