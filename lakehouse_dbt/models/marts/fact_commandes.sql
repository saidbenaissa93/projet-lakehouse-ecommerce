with items as (
    select order_id, count(*) as item_count, sum(price) as gmv,
           sum(freight_value) as freight
    from {{ ref('fact_ventes') }}
    group by order_id
)
select o.order_id, c.customer_unique_id, c.customer_state,
       cast(o.order_purchase_timestamp as date) as order_date, o.order_status,
       cast(o.order_delivered_customer_date as date) as delivered_date,
       cast(o.order_estimated_delivery_date as date) as estimated_date,
       case when o.order_status = 'delivered' and o.order_delivered_customer_date is not null
                  and o.order_estimated_delivery_date is not null
            then case when cast(o.order_delivered_customer_date as date)
                         > cast(o.order_estimated_delivery_date as date) then 1 else 0 end
       end as is_late,
       coalesce(i.item_count,0) as item_count, i.gmv, i.freight,
       p.total_payment_value, p.payment_count, p.max_installments,
       p.total_payment_value - i.gmv - i.freight as payment_gap
from {{ ref('stg_orders') }} o
left join {{ ref('stg_customers') }} c on o.customer_id=c.customer_id
left join items i on o.order_id=i.order_id
left join {{ ref('stg_payments') }} p on p.order_id=o.order_id
