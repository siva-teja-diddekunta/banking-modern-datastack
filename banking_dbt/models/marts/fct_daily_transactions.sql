{{
    config(
        materialized='table',
        tags=['marts', 'transactions', 'daily']
    )
}}

WITH daily_txn AS (
    SELECT
        transaction_day,
        account_id,
        transaction_type,
        currency,
        COUNT(*) AS transaction_count,
        SUM(CASE WHEN transaction_direction = 'credit' THEN amount ELSE 0 END) AS total_credits,
        SUM(CASE WHEN transaction_direction = 'debit' THEN ABS(amount) ELSE 0 END) AS total_debits,
        SUM(amount) AS net_amount,
        AVG(amount) AS avg_transaction_amount,
        MIN(amount) AS min_transaction_amount,
        MAX(amount) AS max_transaction_amount
    FROM {{ ref('stg_transactions') }}
    GROUP BY
        transaction_day,
        account_id,
        transaction_type,
        currency
)

SELECT
    transaction_day,
    account_id,
    transaction_type,
    currency,
    transaction_count,
    ROUND(total_credits, 2) AS total_credits,
    ROUND(total_debits, 2) AS total_debits,
    ROUND(net_amount, 2) AS net_amount,
    ROUND(avg_transaction_amount, 2) AS avg_transaction_amount,
    ROUND(min_transaction_amount, 2) AS min_transaction_amount,
    ROUND(max_transaction_amount, 2) AS max_transaction_amount,
    CURRENT_TIMESTAMP AS created_at
FROM daily_txn
