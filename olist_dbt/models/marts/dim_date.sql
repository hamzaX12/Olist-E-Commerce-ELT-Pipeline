with dates as (
    select dateadd(day, seq4(), '2016-01-01'::date) as date_day
    from table(generator(rowcount => 1500))
)

select
    date_day                          as date_key,
    year(date_day)                    as year,
    quarter(date_day)                 as quarter,
    month(date_day)                   as month,
    monthname(date_day)               as month_name,
    dayofweek(date_day)               as day_of_week,
    dayname(date_day)                 as day_name,
    dayofweek(date_day) in (0, 6)     as is_weekend
from dates