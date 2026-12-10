select
    i.order_id || '-' || i.order_item_number   as order_item_key,
    i.order_id,
    i.order_item_number,
    i.product_id                               as product_key,
    i.seller_id                                as seller_key,
    o.purchased_at::date                       as order_date_key,
    i.price,
    i.freight_value
from {{ ref('stg_order_items') }} i
join {{ ref('stg_orders') }} o
    on i.order_id = o.order_id