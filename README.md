# 电商销售数据分析：SQL + Python + Excel 全流程

用 Superstore 公开零售数据集（2015–2018，美国零售订单明细，9,994 条记录）回答一个业务问题：**增长从哪里来，利润又被什么吃掉了**。全程 SQL 取数、Python 清洗与可视化、Excel 交付报表。

![2015-2018 年销售额与利润率](output/charts/yearly_sales.png)

## 三条结论

1. **销售额三年增长 51.4%，利润率没跟上**：2015 年 48.4 万美元做到 2018 年 73.3 万美元，但客单价从 499.7 降到 434.6，利润率在 10.2% 到 13.4% 之间徘徊。规模是用折扣换来的。
2. **折扣越深，利润越薄**：折扣超过 20% 的明细只占 13.9%，却亏掉 13.5 万美元利润；零折扣的明细占 48.0%，贡献了 112.1% 的利润。Tables、Bookcases、Supplies 三个子品类整体亏损，平均折扣分别是 26.1%、21.1% 和 7.7%。
3. **一小群客户扛着大盘**：RFM 分层后，「重要价值客户」162 人贡献 29.7% 销售额；另有 82 位「高价值流失风险」客户，人均消费 4,444 美元为五类中最高，却已有约 200 天没下单，是最该优先召回的一群人。购买 5 次以上的 598 位客户贡献 87.9% 销售额。

## 分析问题与对应 SQL

| # | 业务问题 | 文件 | 输出 |
| --- | --- | --- | --- |
| Q1 | 逐年销售额、利润、利率与客单价怎么变 | `sql/01_yearly_overview.sql` | 年度概览 |
| Q2 | 哪些子品类卖得多却不赚钱 | `sql/02_subcategory_profit.sql` | 子品类利润 |
| Q3 | 四个大区的表现差异 | `sql/03_region_performance.sql` | 区域表现 |
| Q4 | 折扣区间和利润是什么关系 | `sql/04_discount_bands.sql` | 折扣与利润 |
| Q5 | 客户如何按价值分层 | `sql/05_rfm_segments.sql` | 客户分层 |
| Q6 | 一年里哪些月份是旺季 | `sql/06_monthly_seasonality.sql` | 月度季节性 |
| Q7 | 复购客户贡献了多少收入 | `sql/07_repeat_purchase.sql` | 复购分布 |

完整的业务解读见 [reports/analysis_report.md](reports/analysis_report.md)。

## 项目结构

```
ecommerce-sales-analysis/
├── data/raw/superstore.csv        原始数据（公开数据集）
├── sql/                           7 个分析查询，纯 SQL 可单独运行
├── src/load_data.py               清洗（剔除 806 行缺失记录）并写入 SQLite
├── src/run_analysis.py            执行 SQL，输出 CSV、图表和 Excel
├── output/superstore_analysis.xlsx  交付用报表，8 个工作表，含柱状图与折线图
├── output/tables/                 每个查询的结果 CSV（UTF-8-SIG）
├── output/charts/                 4 张 matplotlib 图表
└── reports/analysis_report.md     业务分析报告
```

## 清洗要点

- 原始文件 10,800 行，其中 806 行只有订单号、销售额等字段全部为空，剔除后保留 9,994 行；
- 校验：清洗后无重复行，覆盖 5,009 个订单、793 位客户、1,862 个商品；
- 列名统一为小写下划线风格，日期转为日期类型后写入 SQLite，供 SQL 查询使用。

## 如何运行

```bash
pip install -r requirements.txt
python src/load_data.py      # 清洗 CSV -> SQLite
python src/run_analysis.py   # 跑 SQL，生成 CSV / 图表 / Excel
```

环境：Python 3.10、pandas 2.2、openpyxl 3.1、matplotlib 3.10。

## 输出

![子品类利润](output/charts/subcategory_profit.png)

- **Excel 报表** `output/superstore_analysis.xlsx`：说明页加 7 张分析表，带表头样式、数字格式、冻结窗格、负数标红，并嵌入 4 张原生图表。
- **图表**：年度销售额与利润率双轴图、子品类利润条形图、折扣区间利润率、月度季节性折线图。
- **结果表**：每个查询对应一份 CSV，方便二次使用。

Excel 中的折扣与利润表：

| 折扣区间 | 明细行数 | 销售额 | 利润 | 利润率 | 亏损行占比 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0% | 4,798 | 1,087,908.47 | 320,987.60 | 29.5% | 0.0% |
| 11%-20% | 3,709 | 792,152.89 | 91,756.30 | 11.6% | 14.0% |
| 21%-30% | 227 | 103,226.65 | -10,369.28 | -10.0% | 91.6% |
| 31%-50% | 310 | 195,314.76 | -48,447.73 | -24.8% | 91.6% |
| 50% 以上 | 856 | 64,228.74 | -76,559.05 | -119.2% | 100.0% |

## 简历可以这样写

> **电商销售数据分析｜个人项目**（SQL、Python、Excel）
> - 清洗 10,800 行零售订单数据，用 SQLite 建表后用 SQL 完成 7 组分析，Python 脚本一键生成 Excel 报表与 4 张可视化图表。
> - 用分箱分析发现折扣超过 20% 的明细占 13.9% 却亏损 13.5 万美元，建议对 Tables、Bookcases 两个子品类收紧折扣。
> - 用窗口函数（NTILE）构建 RFM 模型，把 793 位客户分成 5 层，定位出 82 位人均消费 4,444 美元的高价值流失风险客户。

## 数据来源

Tableau 公开示例数据集 Sample - Superstore，仅用于学习与作品展示。
