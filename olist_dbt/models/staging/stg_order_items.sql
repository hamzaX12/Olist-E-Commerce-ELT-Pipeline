select
    order_id,
    order_item_id::int                          as order_item_number,
    product_id,
    seller_id,
    try_to_timestamp(shipping_limit_date)       as shipping_limit_at,
    try_cast(price as number(10, 2))            as price,
    try_cast(freight_value as number(10, 2))    as freight_value
from {{ source('olist', 'order_items') }}   