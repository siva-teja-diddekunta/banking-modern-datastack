{{
    config(
        materialized='view',
        tags=['staging', 'accounts']
    )
}}

WITH source_data AS (
    SELECT
        account_id,
        customer_id,
        account_type,
        account_number,
        balance,
        currency,
        status,
        opened_date,
        closed_date,
        created_at,
        updated_at
    FROM {{ source('banking', 'accounts') }}
)

SELECT
    account_id,
    customer_id,
    account_type,
    account_number,
    CAST(balance AS DECIMAL(15, 2)) AS balance,
    UPPER(currency) AS currency,
    status,
    opened_date,
    closed_date,
    created_at,
    updated_at,
    -- Add derived fields
    CASE
        WHEN closed_date IS NULL THEN TRUE
        ELSE FALSE
    END AS is_active,
    DATEDIFF('day', opened_date, COALESCE(closed_date, CURRENT_DATE)) AS account_age_days
FROM source_data
