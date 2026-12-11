select order_id, sum(cast(payment_value as decimal(18,2))) as total_payment_value,
       count(*) as payment_count, max(cast(payment_installments as integer)) as max_installments
from {{ source('raw','order_payments') }}
group by order_id
