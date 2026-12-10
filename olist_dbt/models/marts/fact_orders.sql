with items as (
    select
        order_id,
        count(*)           as items_count,
        sum(price)         as items_revenue,
        sum(freight_value) as freight_value
    from {{ ref('stg_order_items') }}
    group by order_id
),

payments as (
    select
        order_id,
        sum(payment_value) as payment_value
    from {{ ref('stg_payments') }}
    group by order_id
),

reviews as (
    select
        order_id,
        avg(review_score) as review_score
    from {{ ref('stg_reviews') }}
    group by order_id
)

select
    o.order_id,
    c.customer_unique_id                         as customer_key,
    o.purchased_at::date                         as order_date_key,
    o.order_status,
    coalesce(i.items_count, 0)                   as items_count,
    coalesce(i.items_revenue, 0)                 as items_revenue,
    coalesce(i.freight_value, 0)                 as freight_value,
    coalesce(p.payment_value, 0)                 as payment_value,
    r.review_score,
    datediff(day, o.purchased_at, o.delivered_at) as delivery_days,
    o.delivered_at > o.estimated_delivery_at     as is_late
from {{ ref('stg_orders') }} o
join {{ ref('stg_customers') }} c on o.customer_id = c.customer_id
left join items i    on o.order_id = i.order_id
left join payments p on o.order_id = p.order_id
left join reviews r  on o.order_id = r.order_id