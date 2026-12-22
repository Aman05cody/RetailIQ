-- Read-only analyst examples. All views are created by views.sql.
-- 1) Executive KPI overview. Values in BRL cents; divide by 100.0 if displaying BRL.
SELECT placed_orders,delivered_orders,merchandise_cents/100.0 AS merchandise_brl,
 aov_cents/100.0 AS aov_brl,repeat_rate,on_time_rate FROM retailiq.v_executive;

-- 2) Monthly trends, only screened comparable months. LAG and rolling windows are inside view.
SELECT month_start,merchandise_cents/100.0 AS merchandise_brl,mom_growth,yoy_growth,
 moving_avg_3m_cents/100.0 AS moving_avg_brl FROM retailiq.v_monthly_sales
WHERE complete_month ORDER BY month_start;

-- 3) Top categories, rank and Pareto cumulative contribution.
SELECT category_name,sales_rank,merchandise_cents/100.0 AS merchandise_brl,cumulative_sales_share
FROM retailiq.v_category_performance WHERE sales_rank<=10 ORDER BY sales_rank;

-- 4) States below national on-time rate (scalar subquery; association, not causation).
SELECT customer_state,delivered_orders,on_time_rate FROM retailiq.v_region_performance
WHERE on_time_rate < (SELECT on_time_rate FROM retailiq.v_executive)
ORDER BY delivered_orders DESC;

-- 5) Month-offset matrix in long form with explicit censoring and cohort coverage flags.
SELECT first_month,offset_month,cohort_size,active_customers,retention_rate
FROM retailiq.v_cohort_retention WHERE complete_cohort AND comparable_activity_month AND observed
ORDER BY first_month,offset_month;

-- 6) Highest-spending active product IDs, revenue at item grain only.
SELECT product_id,category_name,items,merchandise_cents/100.0 AS merchandise_brl
FROM retailiq.v_product_performance ORDER BY merchandise_cents DESC,product_id LIMIT 10;

-- 7) Segment distribution and review group comparison.
SELECT * FROM retailiq.v_rfm_segments ORDER BY customers DESC;
SELECT * FROM retailiq.v_delivery_satisfaction ORDER BY delivered_orders DESC;
