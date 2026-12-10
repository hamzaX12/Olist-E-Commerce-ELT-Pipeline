select 
    order_id,
    payment_sequential::int as payment_number,
    try_cast(payment_type as varchar(50)) as payment_type,
    try_cast(payment_installments as int) as payment_installments,
    try_cast(payment_value as number(10, 2)) as payment_value
from {{ source('olist', 'order_payments') }}