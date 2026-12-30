-- Q2 子品类利润排行：找出卖得多但不赚钱的子品类
SELECT
    category,
    sub_category,
    ROUND(SUM(sales), 2)                        AS sales,
    ROUND(SUM(profit), 2)                       AS profit,
    ROUND(SUM(profit) / SUM(sales) * 100, 1)    AS margin_pct,
    ROUND(AVG(discount) * 100, 1)               AS avg_discount_pct,
    COUNT(DISTINCT order_id)                    AS orders
FROM orders
GROUP BY category, sub_category
HAVING SUM(sales) > 10000
ORDER BY profit;
