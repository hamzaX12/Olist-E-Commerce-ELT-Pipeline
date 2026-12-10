select
    customer_id,
    customer_unique_id,--this is the unique key for the customer, we will use it to create a dimension table
    customer_zip_code_prefix as zip_code_prefix,
    customer_city            as city,
    customer_state           as state
from {{ source('olist', 'customers') }}