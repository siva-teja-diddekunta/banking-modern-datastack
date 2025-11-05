{{
    config(
        materialized='view',
        tags=['analytics', 'accounts']
    )
}}

WITH account_txn_summary AS (
    SELECT
        account_id,
        COUNT(*) AS total_transactions,
        SUM(CASE WHEN transaction_direction = 'credit' THEN amount ELSE 0 END) AS total_credits,
        SUM(CASE WHEN transaction_direction = 'debit' THEN ABS(amount) ELSE 0 END) AS total_debits,
        MAX(transaction_date) AS last_transaction_date,
        MIN(transaction_date) AS first_transaction_date
    FROM {{ ref('stg_transactions') }}
    GROUP BY account_id
)

SELECT
    a.account_id,
    a.customer_id,
    a.account_type,
    a.balance,
    a.currency,
    a.status,
    a.is_active,
    a.account_age_days,
    COALESCE(t.total_transactions, 0) AS total_transactions,
    COALESCE(ROUND(t.total_credits, 2), 0) AS total_credits,
    COALESCE(ROUND(t.total_debits, 2), 0) AS total_debits,
    t.last_transaction_date,
    t.first_transaction_date,
    DATEDIFF('day', t.last_transaction_date, CURRENT_DATE) AS days_since_last_transaction
FROM {{ ref('stg_accounts') }} a
LEFT JOIN account_txn_summary t
    ON a.account_id = t.account_id
