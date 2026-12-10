-- Latest known location; historical analyses use the state on the order.
select customer_unique_id, customer_city, customer_state
from {{ ref('stg_customers') }} c
left join {{ ref('stg_orders') }} o on c.customer_id=o.customer_id
qualify row_number() over (
    partition by c.customer_unique_id
    order by o.order_purchase_timestamp desc nulls last, c.customer_id desc, o.order_id desc
) = 1
