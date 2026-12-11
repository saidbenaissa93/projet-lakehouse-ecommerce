select
    p.product_id,
    coalesce(t.product_category_name_english, 'unknown') as product_category,
    cast(p.product_weight_g as integer) as product_weight_g,
    cast(p.product_length_cm as integer) as product_length_cm,
    cast(p.product_height_cm as integer) as product_height_cm,
    cast(p.product_width_cm as integer) as product_width_cm
from {{ source('raw', 'products') }} p
left join {{ source('raw', 'product_category_name_translation') }} t
    on p.product_category_name = t.product_category_name
