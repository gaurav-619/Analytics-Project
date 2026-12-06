SELECT
    transaction_id,

    CAST(timestamp AS TIMESTAMP) AS timestamp,

    customer_id,

    CAST(product_id AS INT64) AS product_id,

    quantity,
    discount_applied,
    -- Raw gross_revenue encodes refunded rows (refund_flag = 1) as negative amounts (-$256,302.95 total).
    -- Separate pre-refund gross sales ($8.63M) from post-refund net revenue ($8.37M) so Gross >= Net.
    CASE
        WHEN refund_flag = 1 THEN 0
        ELSE gross_revenue
    END AS gross_revenue,

    CASE
        WHEN refund_flag = 1 THEN -ABS(gross_revenue)
        ELSE gross_revenue
    END AS net_revenue,

    NULLIF(campaign_id, 0) AS campaign_id,

    refund_flag

FROM {{ source('marketing_analytics', 'raw_transactions') }}

WHERE NOT (
    product_id IS NULL
    AND gross_revenue IS NULL
)