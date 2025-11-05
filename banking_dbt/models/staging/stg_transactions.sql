{{
    config(
        materialized='view',
        tags=['staging', 'transactions']
    )
}}

WITH source_data AS (
    SELECT
        transaction_id,
        account_id,
        transaction_type,
        amount,
        currency,
        transaction_date,
        created_at,
        updated_at,
        status
    FROM {{ source('banking', 'transactions') }}
    WHERE status != 'cancelled'
)

SELECT
    transaction_id,
    account_id,
    transaction_type,
    CAST(amount AS DECIMAL(15, 2)) AS amount,
    UPPER(currency) AS currency,
    transaction_date,
    created_at,
    updated_at,
    status,
    -- Add derived fields
    CASE
        WHEN amount > 0 THEN 'credit'
        WHEN amount < 0 THEN 'debit'
        ELSE 'zero'
    END AS transaction_direction,
    DATE_TRUNC('day', transaction_date) AS transaction_day,
    DATE_TRUNC('month', transaction_date) AS transaction_month
FROM source_data
