-- Q4 折扣区间与利润：折扣越深，利润是否被吃掉
SELECT
    CASE
        WHEN discount = 0               THEN '0%'
        WHEN discount <= 0.10           THEN '1%-10%'
        WHEN discount <= 0.20           THEN '11%-20%'
        WHEN discount <= 0.30           THEN '21%-30%'
        WHEN discount <= 0.50           THEN '31%-50%'
        ELSE '50%以上'
    END                                                AS discount_band,
    COUNT(*)                                           AS order_lines,
    ROUND(SUM(sales), 2)                               AS sales,
    ROUND(SUM(profit), 2)                              AS profit,
    ROUND(SUM(profit) / SUM(sales) * 100, 1)           AS margin_pct,
    ROUND(SUM(CASE WHEN profit < 0 THEN 1.0 ELSE 0 END) / COUNT(*) * 100, 1) AS loss_line_pct
FROM orders
GROUP BY discount_band
ORDER BY MIN(discount);
