-- Q1 年度经营概览：销售额、利润、利润率与客单价
SELECT
    strftime('%Y', order_date)                  AS year,
    ROUND(SUM(sales), 2)                        AS sales,
    ROUND(SUM(profit), 2)                       AS profit,
    ROUND(SUM(profit) / SUM(sales) * 100, 1)    AS profit_margin_pct,
    COUNT(DISTINCT order_id)                    AS orders,
    COUNT(DISTINCT customer_id)                 AS customers,
    ROUND(SUM(sales) / COUNT(DISTINCT order_id), 1) AS avg_order_value
FROM orders
GROUP BY year
ORDER BY year;
