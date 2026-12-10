select
    product_id,
    product_category_name                          as category_name,
    try_cast(product_name_lenght as int)           as name_length,
    try_cast(product_description_lenght as int)    as description_length,
    try_cast(product_photos_qty as int)            as photos_qty,
    try_cast(product_weight_g as number(10, 2))    as weight_g,
    try_cast(product_length_cm as number(10, 2))   as length_cm,
    try_cast(product_height_cm as number(10, 2))   as height_cm,
    try_cast(product_width_cm as number(10, 2))    as width_cm
from {{ source('olist', 'products') }}