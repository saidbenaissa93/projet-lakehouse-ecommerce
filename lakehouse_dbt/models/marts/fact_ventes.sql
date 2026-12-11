-- One row per order item. Payment totals belong only to fact_commandes.
select i.order_id, i.order_item_id, o.customer_id, c.customer_unique_id,
       c.customer_state, i.product_id, i.seller_id,
       cast(o.order_purchase_timestamp as date) as order_date,
       o.order_status, cast(i.price as decimal(18,2)) as price,
       cast(i.freight_value as decimal(18,2)) as freight_value
from {{ ref('stg_order_items') }} i
left join {{ ref('stg_orders') }} o on i.order_id = o.order_id
left join {{ ref('stg_customers') }} c on o.customer_id = c.customer_id
