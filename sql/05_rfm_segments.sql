-- Q5 客户 RFM 分层：Recency / Frequency / Monetary 各打 1-5 分
WITH snapshot AS (
    SELECT DATE(MAX(order_date)) AS as_of
    FROM orders
),
customer_metrics AS (
    SELECT
        customer_id,
        MAX(DATE(order_date))       AS last_order_date,
        COUNT(DISTINCT order_id)    AS frequency,
        ROUND(SUM(sales), 2)        AS monetary
    FROM orders
    GROUP BY customer_id
),
scored AS (
    SELECT
        m.customer_id,
        CAST(julianday(s.as_of) - julianday(m.last_order_date) AS INTEGER) AS recency_days,
        m.frequency,
        m.monetary,
        NTILE(5) OVER (ORDER BY m.last_order_date ASC) AS r_score,
        NTILE(5) OVER (ORDER BY m.frequency ASC)       AS f_score,
        NTILE(5) OVER (ORDER BY m.monetary ASC)        AS m_score
    FROM customer_metrics m
    CROSS JOIN snapshot s
),
labelled AS (
    SELECT
        *,
        CASE
            WHEN r_score >= 4 AND f_score >= 4 THEN '重要价值客户'
            WHEN r_score >= 4 AND f_score < 4  THEN '新近客户'
            WHEN r_score <= 2 AND f_score >= 4 THEN '高价值流失风险'
            WHEN r_score <= 2 AND f_score < 4  THEN '流失客户'
            ELSE '一般客户'
        END AS segment
    FROM scored
)
SELECT
    segment,
    COUNT(*)                                         AS customers,
    ROUND(AVG(recency_days), 0)                      AS avg_recency_days,
    ROUND(AVG(frequency), 1)                         AS avg_orders,
    ROUND(AVG(monetary), 1)                          AS avg_revenue,
    ROUND(SUM(monetary), 1)                          AS total_revenue,
    ROUND(SUM(monetary) * 100.0
          / (SELECT SUM(monetary) FROM scored), 1)   AS revenue_share_pct
FROM labelled
GROUP BY segment
ORDER BY total_revenue DESC;
