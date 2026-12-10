select
    customer_unique_id as customer_key,
    zip_code_prefix,
    city,
    state
from {{ ref('stg_customers') }}
qualify row_number() over (
    partition by customer_unique_id
    order by customer_id
) = 1