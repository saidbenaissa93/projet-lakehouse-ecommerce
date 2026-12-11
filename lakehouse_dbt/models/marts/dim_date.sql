with recursive calendar(date_id, last_date) as (
    select min(order_date), max(order_date) from {{ ref('fact_commandes') }}
    union all
    select cast(date_id + 1 as date), last_date from calendar where date_id < last_date
)
select date_id, extract(year from date_id) as year, extract(month from date_id) as month,
       extract(day from date_id) as day,
       {% if target.type == 'snowflake' %} dayofweekiso(date_id)
       {% else %} isodow(date_id) {% endif %} as day_of_week
from calendar where date_id is not null
