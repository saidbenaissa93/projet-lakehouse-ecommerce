select cast(date_trunc('month',order_date) as date) as month_start,
       coalesce(customer_state,'?') as customer_state,
       count(*) as orders_delivered, count(gmv) as orders_priced,
       sum(gmv) as gmv, sum(freight) as freight,
       sum(total_payment_value) as payments, count(total_payment_value) as orders_paid,
       sum(is_late) as late_orders, count(is_late) as dated_orders,
       avg(gmv) as average_basket, avg(cast(is_late as decimal(10,6))) as late_rate
from {{ ref('fact_commandes') }}
where order_status = 'delivered'
group by 1,2
