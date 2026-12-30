-- Q3 区域表现：四大区销售额、利润与利润率
SELECT
    region,
    ROUND(SUM(sales), 2)                        AS sales,
    ROUND(SUM(profit), 2)                       AS profit,
    ROUND(SUM(profit) / SUM(sales) * 100, 1)    AS margin_pct,
    COUNT(DISTINCT order_id)                    AS orders,
    COUNT(DISTINCT customer_id)                 AS customers
FROM orders
GROUP BY region
ORDER BY sales DESC;
