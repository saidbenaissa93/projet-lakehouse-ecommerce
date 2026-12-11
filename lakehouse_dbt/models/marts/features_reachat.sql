-- One row per eligible first purchase. Labels require 90 days of follow-up.
with purchases as (
    select customer_unique_id, order_id, order_date, customer_state, gmv, freight, item_count,
           max(order_date) over () as last_observed,
           row_number() over (partition by customer_unique_id order by order_date, order_id) as rn,
           lead(order_date) over (partition by customer_unique_id order by order_date, order_id) as next_order
    from {{ ref('fact_commandes') }}
    where order_status = 'delivered' and customer_unique_id is not null
)
select customer_unique_id, order_date as first_date, customer_state, gmv, freight, item_count,
       case when next_order <= order_date + 90 then 1 else 0 end as repeat_90d
from purchases
where rn=1 and order_date + 90 <= last_observed
