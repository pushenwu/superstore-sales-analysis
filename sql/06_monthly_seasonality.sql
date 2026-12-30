-- Q6 月度季节性：按月份汇总 2015-2018 年的销售额与利润率
SELECT
    CAST(strftime('%m', order_date) AS INTEGER) AS month,
    ROUND(SUM(sales), 2)                        AS sales,
    ROUND(SUM(profit), 2)                       AS profit,
    ROUND(SUM(profit) / SUM(sales) * 100, 1)    AS margin_pct,
    COUNT(DISTINCT order_id)                    AS orders
FROM orders
GROUP BY month
ORDER BY month;
