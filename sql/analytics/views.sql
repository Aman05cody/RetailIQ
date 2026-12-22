-- All currency values are integer BRL cents unless explicitly named as a ratio.
-- Only delivered orders contribute to merchandise, customer and tender analytics.
CREATE OR REPLACE VIEW retailiq.v_order_base AS
SELECT o.*, c.customer_unique_id, c.customer_state, d.month_start, d.year, d.is_complete_purchase_month
FROM retailiq.fact_order o JOIN retailiq.dim_customer c USING(customer_id)
JOIN retailiq.dim_date d ON o.purchase_date_key=d.date_key;

-- Dataset-specific screened window. Raw September 2018 has 16 placed orders;
-- 2016 is sparse, so use Jan 2017 through Aug 2018 as comparable, not proof of coverage.
CREATE OR REPLACE VIEW retailiq.v_analysis_window AS
SELECT DATE '2017-01-01' AS first_comparable_month, DATE '2018-08-01' AS last_comparable_month;

CREATE OR REPLACE VIEW retailiq.v_customer_first_purchase AS
SELECT customer_unique_id, min(month_start) AS first_month
FROM retailiq.v_order_base WHERE is_delivered GROUP BY customer_unique_id;

CREATE OR REPLACE VIEW retailiq.v_executive AS
WITH repeat_counts AS (
 SELECT customer_unique_id,count(*) AS n FROM retailiq.v_order_base WHERE is_delivered GROUP BY 1
), aggregate AS (
 SELECT count(*) AS placed_orders, count(*) FILTER(WHERE is_delivered) AS delivered_orders,
 count(*) FILTER(WHERE order_status='canceled') AS canceled_orders,
 count(*) FILTER(WHERE order_status='unavailable') AS unavailable_orders,
 coalesce(sum(merchandise_cents) FILTER(WHERE is_delivered),0) AS merchandise_cents,
 coalesce(sum(freight_cents) FILTER(WHERE is_delivered),0) AS freight_cents,
 coalesce(sum(payment_cents) FILTER(WHERE is_delivered),0) AS payment_cents,
 count(merchandise_cents) FILTER(WHERE is_delivered) AS aov_eligible_orders,
 count(on_time) FILTER(WHERE is_delivered) AS on_time_eligible_orders,
 count(*) FILTER(WHERE is_delivered AND on_time) AS on_time_orders,
 count(delivery_days) FILTER(WHERE is_delivered) AS delivery_eligible_orders,
 avg(delivery_days) FILTER(WHERE is_delivered) AS avg_delivery_days,
 count(review_score) FILTER(WHERE is_delivered) AS reviewed_orders,
 avg(review_score) FILTER(WHERE is_delivered) AS avg_review_score
 FROM retailiq.v_order_base
), customers AS (
 SELECT count(*) AS purchasing_customers,count(*) FILTER(WHERE n>=2) AS repeat_customers FROM repeat_counts
)
SELECT a.*,c.*, a.merchandise_cents/nullif(a.aov_eligible_orders,0) AS aov_cents,
 c.repeat_customers::numeric/nullif(c.purchasing_customers,0) AS repeat_rate,
 a.canceled_orders::numeric/nullif(a.placed_orders,0) AS cancellation_rate,
 a.on_time_orders::numeric/nullif(a.on_time_eligible_orders,0) AS on_time_rate
FROM aggregate a CROSS JOIN customers c;

CREATE OR REPLACE VIEW retailiq.v_monthly_sales AS
WITH bounds AS (SELECT min(month_start) AS start_month,max(month_start) AS end_month FROM retailiq.v_order_base),
months AS (
 SELECT DISTINCT month_start,(is_complete_purchase_month AND month_start BETWEEN first_comparable_month AND last_comparable_month) AS complete_month
 FROM retailiq.dim_date CROSS JOIN bounds CROSS JOIN retailiq.v_analysis_window WHERE month_start BETWEEN start_month AND end_month
), cm AS (
 SELECT month_start,customer_unique_id,count(*) AS n FROM retailiq.v_order_base WHERE is_delivered GROUP BY 1,2
), customer_month AS (
 SELECT cm.month_start,count(*) AS purchasing_customers,count(*) FILTER(WHERE n>=2) AS repeat_customers,
 count(*) FILTER(WHERE f.first_month=cm.month_start) AS new_customers
 FROM cm JOIN retailiq.v_customer_first_purchase f USING(customer_unique_id) GROUP BY 1
), sales AS (
 SELECT month_start,count(*) AS placed_orders,count(*) FILTER(WHERE is_delivered) AS delivered_orders,
 count(*) FILTER(WHERE order_status='canceled') AS canceled_orders,
 coalesce(sum(merchandise_cents) FILTER(WHERE is_delivered),0) AS merchandise_cents,
 count(merchandise_cents) FILTER(WHERE is_delivered) AS aov_eligible_orders
 FROM retailiq.v_order_base GROUP BY 1
), base AS (
 SELECT m.month_start,m.complete_month,coalesce(s.placed_orders,0) AS placed_orders,
 coalesce(s.delivered_orders,0) AS delivered_orders,coalesce(s.canceled_orders,0) AS canceled_orders,
 coalesce(s.merchandise_cents,0) AS merchandise_cents,coalesce(s.aov_eligible_orders,0) AS aov_eligible_orders,
 coalesce(c.purchasing_customers,0) AS purchasing_customers,coalesce(c.repeat_customers,0) AS repeat_customers,
 coalesce(c.new_customers,0) AS new_customers
 FROM months m LEFT JOIN sales s USING(month_start) LEFT JOIN customer_month c USING(month_start)
), windows AS (
 SELECT *,lag(merchandise_cents) OVER(ORDER BY month_start) AS prev_sales,
 lag(complete_month) OVER(ORDER BY month_start) AS prev_complete,
 lag(merchandise_cents,12) OVER(ORDER BY month_start) AS prev_year_sales,
 lag(complete_month,12) OVER(ORDER BY month_start) AS prev_year_complete,
 count(*) FILTER(WHERE complete_month) OVER(ORDER BY month_start ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS complete_window,
 avg(merchandise_cents) OVER(ORDER BY month_start ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS moving_avg
 FROM base
)
SELECT month_start,complete_month,placed_orders,delivered_orders,canceled_orders,merchandise_cents,aov_eligible_orders,
 purchasing_customers,repeat_customers,new_customers,
 merchandise_cents/nullif(aov_eligible_orders,0) AS aov_cents,
 repeat_customers::numeric/nullif(purchasing_customers,0) AS repeat_rate,
 canceled_orders::numeric/nullif(placed_orders,0) AS cancellation_rate,
 CASE WHEN complete_month AND prev_complete THEN (merchandise_cents-prev_sales)/nullif(prev_sales,0) END AS mom_growth,
 CASE WHEN complete_month AND prev_year_complete THEN (merchandise_cents-prev_year_sales)/nullif(prev_year_sales,0) END AS yoy_growth,
 CASE WHEN complete_window=3 THEN moving_avg END AS moving_avg_3m_cents
FROM windows;

CREATE OR REPLACE VIEW retailiq.v_annual_sales AS
WITH summary AS (
 SELECT extract(year FROM month_start)::integer AS year,count(*) FILTER(WHERE complete_month) AS complete_months,
 sum(placed_orders) AS placed_orders,sum(delivered_orders) AS delivered_orders,
 sum(merchandise_cents) AS merchandise_cents
 FROM retailiq.v_monthly_sales GROUP BY 1
), prior AS (
 SELECT *,lag(merchandise_cents) OVER(ORDER BY year) AS prev_sales,lag(complete_months) OVER(ORDER BY year) AS prev_complete_months FROM summary
)
SELECT year,complete_months,placed_orders,delivered_orders,merchandise_cents,
 CASE WHEN complete_months=12 AND prev_complete_months=12 THEN (merchandise_cents-prev_sales)/nullif(prev_sales,0) END AS yoy_growth
FROM prior;

CREATE OR REPLACE VIEW retailiq.v_customer_rfm AS
WITH snapshot AS (
 SELECT (last_comparable_month+interval '1 month')::date AS as_of_date FROM retailiq.v_analysis_window
), raw AS (
 SELECT o.customer_unique_id,s.as_of_date,s.as_of_date-max(o.order_purchase_timestamp::date) AS recency_days,
 count(*) AS frequency,coalesce(sum(o.merchandise_cents),0) AS monetary_cents
 FROM retailiq.v_order_base o CROSS JOIN snapshot s
 WHERE o.is_delivered AND o.order_purchase_timestamp<s.as_of_date GROUP BY 1,2
), ranked AS (
 SELECT *,percent_rank() OVER(ORDER BY recency_days DESC) AS rp,
 percent_rank() OVER(ORDER BY frequency) AS fp,percent_rank() OVER(ORDER BY monetary_cents) AS mp,
 min(recency_days) OVER()=max(recency_days) OVER() AS r_degenerate,
 min(frequency) OVER()=max(frequency) OVER() AS f_degenerate,
 min(monetary_cents) OVER()=max(monetary_cents) OVER() AS m_degenerate
 FROM raw
), scored AS (
 SELECT customer_unique_id,as_of_date,recency_days,frequency,monetary_cents,
 CASE WHEN r_degenerate THEN 3 ELSE least(5,1+floor(rp*5)::int) END AS r_score,
 CASE WHEN f_degenerate THEN 3 ELSE least(5,1+floor(fp*5)::int) END AS f_score,
 CASE WHEN m_degenerate THEN 3 ELSE least(5,1+floor(mp*5)::int) END AS m_score
 FROM ranked
)
SELECT *,CASE WHEN r_score>=4 AND f_score>=4 AND m_score>=4 THEN 'Champions'
 WHEN f_score>=4 AND r_score>=3 THEN 'Loyal'
 WHEN f_score>=4 AND r_score<=2 THEN 'At risk repeat'
 WHEN r_score>=4 AND frequency=1 THEN 'Recent one-time'
 WHEN r_score<=2 AND frequency=1 THEN 'Dormant one-time'
 ELSE 'Developing' END AS segment
FROM scored;

CREATE OR REPLACE VIEW retailiq.v_rfm_segments AS
SELECT segment,count(*) AS customers,sum(frequency) AS orders,sum(monetary_cents) AS merchandise_cents,
 avg(recency_days) AS avg_recency_days FROM retailiq.v_customer_rfm GROUP BY segment;

CREATE OR REPLACE VIEW retailiq.v_cohort_retention AS
WITH bounds AS (
 SELECT max(month_start) FILTER(WHERE complete_month) AS last_full_month FROM retailiq.v_monthly_sales
), firsts AS (
 SELECT f.* FROM retailiq.v_customer_first_purchase f CROSS JOIN bounds WHERE f.first_month<=last_full_month
), visits AS (
 SELECT DISTINCT o.customer_unique_id,o.month_start FROM retailiq.v_order_base o CROSS JOIN bounds
 WHERE o.is_delivered AND o.month_start<=last_full_month
), sizes AS (
 SELECT first_month,count(*) AS cohort_size FROM firsts GROUP BY 1
), counts AS (
 SELECT f.first_month,v.month_start,count(*) AS active_customers
 FROM firsts f JOIN visits v USING(customer_unique_id) GROUP BY 1,2
), grid AS (
 SELECT s.first_month,s.cohort_size,offset_month,
 (s.first_month+make_interval(months=>offset_month))::date AS activity_month,b.last_full_month
 FROM sizes s CROSS JOIN bounds b CROSS JOIN generate_series(0,23) AS offset_month
)
SELECT g.first_month,g.offset_month,g.activity_month,g.cohort_size,m.complete_month AS complete_cohort,
 g.activity_month<=g.last_full_month AS observed,
 (g.activity_month BETWEEN w.first_comparable_month AND w.last_comparable_month) AS comparable_activity_month,
 CASE WHEN g.activity_month<=g.last_full_month THEN coalesce(c.active_customers,0) END AS active_customers,
 CASE WHEN g.activity_month<=g.last_full_month THEN coalesce(c.active_customers,0)::numeric/nullif(g.cohort_size,0) END AS retention_rate
FROM grid g LEFT JOIN counts c ON c.first_month=g.first_month AND c.month_start=g.activity_month
JOIN retailiq.v_monthly_sales m ON m.month_start=g.first_month CROSS JOIN retailiq.v_analysis_window w;

CREATE OR REPLACE VIEW retailiq.v_category_performance AS
WITH sales AS (
 SELECT p.category_name,count(*) AS items,count(DISTINCT i.order_id) AS delivered_orders,
 sum(i.price_cents) AS merchandise_cents,sum(i.freight_value_cents) AS freight_cents
 FROM retailiq.fact_item i JOIN retailiq.dim_product p USING(product_id) WHERE i.is_delivered GROUP BY 1
)
SELECT *,row_number() OVER(ORDER BY merchandise_cents DESC,category_name COLLATE "C") AS sales_rank,
 merchandise_cents/nullif(sum(merchandise_cents) OVER(),0) AS sales_share,
 sum(merchandise_cents) OVER(ORDER BY merchandise_cents DESC,category_name COLLATE "C" ROWS UNBOUNDED PRECEDING)
 /nullif(sum(merchandise_cents) OVER(),0) AS cumulative_sales_share FROM sales;

CREATE OR REPLACE VIEW retailiq.v_product_performance AS
SELECT i.product_id,p.category_name,count(*) AS items,count(DISTINCT i.order_id) AS delivered_orders,
 sum(i.price_cents) AS merchandise_cents FROM retailiq.fact_item i JOIN retailiq.dim_product p USING(product_id)
WHERE i.is_delivered GROUP BY 1,2;

CREATE OR REPLACE VIEW retailiq.v_region_performance AS
SELECT customer_state,count(*) AS delivered_orders,count(DISTINCT customer_unique_id) AS purchasing_customers,
 coalesce(sum(merchandise_cents),0) AS merchandise_cents,
 count(on_time) AS on_time_eligible_orders,count(*) FILTER(WHERE on_time) AS on_time_orders,
 count(*) FILTER(WHERE on_time)::numeric/nullif(count(on_time),0) AS on_time_rate
FROM retailiq.v_order_base WHERE is_delivered GROUP BY 1;

CREATE OR REPLACE VIEW retailiq.v_delivery_satisfaction AS
WITH orders AS (
 SELECT CASE WHEN on_time THEN 'On time' WHEN NOT on_time THEN 'Late' ELSE 'Unknown delivery' END AS delivery_group,
 delivery_days,review_score FROM retailiq.v_order_base WHERE is_delivered
)
SELECT delivery_group,count(*) AS delivered_orders,count(delivery_days) AS duration_eligible_orders,
 avg(delivery_days) AS avg_delivery_days,count(review_score) AS reviewed_orders,
 avg(review_score) AS avg_review_score,count(*) FILTER(WHERE review_score<=2) AS low_reviews,
 count(*) FILTER(WHERE review_score<=2)::numeric/nullif(count(review_score),0) AS low_review_rate
FROM orders GROUP BY 1;

CREATE OR REPLACE VIEW retailiq.v_review_delay_correlation AS
SELECT count(*) AS paired_orders,
 corr((order_delivered_customer_date::date-order_estimated_delivery_date::date)::float8,review_score::float8) AS pearson_r
FROM retailiq.v_order_base WHERE is_delivered AND on_time IS NOT NULL AND review_score IS NOT NULL;

CREATE OR REPLACE VIEW retailiq.v_payment_mix AS
SELECT payment_type,count(*) AS payment_rows,count(DISTINCT order_id) AS orders_using_method,
 sum(payment_value_cents) AS payment_cents,
 sum(payment_value_cents)/nullif(sum(sum(payment_value_cents)) OVER(),0) AS tender_share
FROM retailiq.fact_payment WHERE is_delivered GROUP BY 1;

CREATE OR REPLACE VIEW retailiq.v_order_status AS
SELECT order_status,count(*) AS orders,count(*)::numeric/nullif(sum(count(*)) OVER(),0) AS order_share
FROM retailiq.fact_order GROUP BY 1;
