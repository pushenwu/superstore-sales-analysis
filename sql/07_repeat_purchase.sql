-- Q7 复购情况：不同购买次数的客户贡献了多少收入
WITH per_customer AS (
    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS orders,
        ROUND(SUM(sales), 2)     AS revenue
    FROM orders
    GROUP BY customer_id
)
SELECT
    CASE
        WHEN orders = 1          THEN '一次购买'
        WHEN orders BETWEEN 2 AND 4 THEN '2-4次'
        ELSE '5次以上'
    END                                                 AS purchase_band,
    COUNT(*)                                            AS customers,
    ROUND(SUM(revenue), 2)                              AS revenue,
    ROUND(SUM(revenue) * 100.0
          / (SELECT SUM(revenue) FROM per_customer), 1) AS revenue_share_pct,
    ROUND(AVG(revenue), 1)                              AS avg_revenue
FROM per_customer
GROUP BY purchase_band
ORDER BY MIN(orders);
