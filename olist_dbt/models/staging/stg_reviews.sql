select
    review_id,
    order_id,
    review_score::int                              as review_score,
    review_comment_title                           as comment_title,
    review_comment_message                         as comment_message,
    try_to_timestamp(review_creation_date)         as created_at,
    try_to_timestamp(review_answer_timestamp)      as answered_at
from {{ source('olist', 'order_reviews') }}