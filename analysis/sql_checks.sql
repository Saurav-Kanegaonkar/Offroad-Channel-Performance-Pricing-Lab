-- SQL-style checks for the synthetic pricing operating model.

-- 1. Find price changes that would violate MAP.
select action_id, entity_id, proposed_price, map_floor
from pricefx_execution_queue
where proposed_price < map_floor;

-- 2. Confirm each opportunity has a recent performance history.
select entity_id, count(*) as weekly_rows
from weekly_channel_metrics
group by entity_id
having count(*) < 20;

-- 3. Review high-revenue segments with low gross margin rate.
select entity_id, product_name, channel, six_week_revenue, margin_rate
from opportunity_queue
where six_week_revenue > 50000 and margin_rate < 0.32
order by six_week_revenue desc;
