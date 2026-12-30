"""Run the SQL analyses and build the CSV, chart and Excel outputs."""
from pathlib import Path
import sqlite3
import sys

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "superstore.db"
SQL_DIR = ROOT / "sql"
TABLE_DIR = ROOT / "output" / "tables"
CHART_DIR = ROOT / "output" / "charts"
XLSX = ROOT / "output" / "superstore_analysis.xlsx"

HEADER_FILL = PatternFill("solid", fgColor="1F3864")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
NEG_FONT = Font(color="C00000")

COLUMN_LABELS = {
    "year": "年份",
    "sales": "销售额",
    "profit": "利润",
    "profit_margin_pct": "利润率(%)",
    "orders": "订单数",
    "customers": "客户数",
    "avg_order_value": "客单价",
    "category": "品类",
    "sub_category": "子品类",
    "avg_discount_pct": "平均折扣(%)",
    "region": "区域",
    "discount_band": "折扣区间",
    "order_lines": "明细行数",
    "loss_line_pct": "亏损行占比(%)",
    "segment": "客户分层",
    "avg_recency_days": "平均距今天数",
    "avg_orders": "平均下单次数",
    "avg_revenue": "平均销售额",
    "total_revenue": "销售额合计",
    "revenue_share_pct": "销售额占比(%)",
    "month": "月份",
    "purchase_band": "购买次数",
    "revenue": "销售额",
}

NUMBER_FORMATS = {
    "sales": "#,##0.00",
    "profit": "#,##0.00",
    "revenue": "#,##0.00",
    "total_revenue": "#,##0.00",
    "avg_revenue": "#,##0.0",
    "avg_order_value": "#,##0.0",
    "profit_margin_pct": "0.0",
    "margin_pct": "0.0",
    "avg_discount_pct": "0.0",
    "loss_line_pct": "0.0",
    "revenue_share_pct": "0.0",
    "avg_recency_days": "#,##0",
    "avg_orders": "0.0",
    "orders": "#,##0",
    "customers": "#,##0",
    "order_lines": "#,##0",
}

# sheet name, table title, query file, chart kind column pair
SHEETS = [
    ("年度概览", "Q1 年度经营概览", "01_yearly_overview.sql", "column"),
    ("子品类利润", "Q2 子品类销售与利润", "02_subcategory_profit.sql", "bar"),
    ("区域表现", "Q3 四大区销售与利润", "03_region_performance.sql", None),
    ("折扣与利润", "Q4 折扣区间与利润", "04_discount_bands.sql", "column"),
    ("客户分层", "Q5 客户 RFM 分层", "05_rfm_segments.sql", None),
    ("月度季节性", "Q6 月度销售季节性", "06_monthly_seasonality.sql", "line"),
    ("复购分布", "Q7 客户购买次数与收入贡献", "07_repeat_purchase.sql", None),
]


def setup_matplotlib() -> None:
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False


def run_queries() -> dict[str, pd.DataFrame]:
    conn = sqlite3.connect(DB)
    results = {}
    for sheet, _, sql_file, _ in SHEETS:
        sql = (SQL_DIR / sql_file).read_text(encoding="utf-8")
        results[sheet] = pd.read_sql(sql, conn)
    conn.close()
    return results


def save_tables(results: dict[str, pd.DataFrame]) -> None:
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    for sheet, df in results.items():
        df.to_csv(TABLE_DIR / f"{sheet}.csv", index=False, encoding="utf-8-sig")


def save_charts(results: dict[str, pd.DataFrame]) -> None:
    setup_matplotlib()
    CHART_DIR.mkdir(parents=True, exist_ok=True)

    fig, ax1 = plt.subplots(figsize=(7.2, 4.0))
    yearly = results["年度概览"]
    ax1.bar(yearly["year"], yearly["sales"], color="#4C78A8", width=0.55)
    ax1.set_ylabel("销售额")
    ax1.set_title("2015-2018 年销售额与利润率")
    ax2 = ax1.twinx()
    ax2.plot(yearly["year"], yearly["profit_margin_pct"], color="#F58518", marker="o")
    ax2.set_ylabel("利润率(%)")
    for x, v in zip(yearly["year"], yearly["sales"]):
        ax1.text(x, v, f"{v/1000:.0f}k", ha="center", va="bottom", fontsize=9)
    fig.tight_layout()
    fig.savefig(CHART_DIR / "yearly_sales.png", dpi=150)
    plt.close(fig)

    sub = results["子品类利润"].sort_values("profit")
    fig, ax = plt.subplots(figsize=(7.2, 5.4))
    colors = ["#C0392B" if v < 0 else "#4C78A8" for v in sub["profit"]]
    ax.barh(sub["sub_category"], sub["profit"], color=colors)
    ax.axvline(0, color="#555", linewidth=0.8)
    ax.set_xlabel("利润")
    ax.set_title("各子品类利润，红色为亏损")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "subcategory_profit.png", dpi=150)
    plt.close(fig)

    disc = results["折扣与利润"]
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    colors = ["#C0392B" if v < 0 else "#4C78A8" for v in disc["margin_pct"]]
    ax.bar(disc["discount_band"], disc["margin_pct"], color=colors, width=0.6)
    ax.axhline(0, color="#555", linewidth=0.8)
    ax.set_ylabel("利润率(%)")
    ax.set_title("折扣区间与利润率")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "discount_margin.png", dpi=150)
    plt.close(fig)

    monthly = results["月度季节性"]
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    ax.plot(monthly["month"], monthly["sales"], marker="o", color="#4C78A8")
    ax.set_xticks(monthly["month"])
    ax.set_xlabel("月份")
    ax.set_ylabel("销售额")
    ax.set_title("月度销售额季节性（2015-2018 合计）")
    fig.tight_layout()
    fig.savefig(CHART_DIR / "monthly_sales.png", dpi=150)
    plt.close(fig)


def write_sheet(ws, df: pd.DataFrame, header_title: str) -> int:
    ws["A1"] = header_title
    ws["A1"].font = Font(bold=True, size=14, color="1F3864")
    start_row = 3
    for j, col in enumerate(df.columns, start=1):
        cell = ws.cell(row=start_row, column=j, value=COLUMN_LABELS.get(col, col))
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
    for i, row in enumerate(df.itertuples(index=False), start=start_row + 1):
        for j, col in enumerate(df.columns, start=1):
            value = getattr(row, col)
            cell = ws.cell(row=i, column=j, value=value)
            fmt = NUMBER_FORMATS.get(col)
            if fmt:
                cell.number_format = fmt
            if col in ("profit", "margin_pct", "profit_margin_pct") and isinstance(value, (int, float)) and value < 0:
                cell.font = NEG_FONT
    for j, col in enumerate(df.columns, start=1):
        width = max(
            len(str(COLUMN_LABELS.get(col, col))) + 2,
            *(len(f"{v}") for v in df[col].astype(str)),
        )
        ws.column_dimensions[get_column_letter(j)].width = min(max(width + 3, 10), 24)
    ws.freeze_panes = ws.cell(row=start_row + 1, column=1)
    return start_row


def add_chart(ws, df: pd.DataFrame, start_row: int, kind: str) -> None:
    last_row = start_row + len(df)
    anchor = f"{get_column_letter(len(df.columns) + 2)}{start_row}"
    if kind == "line":
        chart = LineChart()
        chart.title = ws["A1"].value
        chart.height, chart.width = 8, 14
        data = Reference(ws, min_col=2, min_row=start_row, max_row=last_row)
        cats = Reference(ws, min_col=1, min_row=start_row + 1, max_row=last_row)
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        ws.add_chart(chart, anchor)
        return
    chart = BarChart()
    chart.type = "bar" if kind == "bar" else "col"
    chart.title = ws["A1"].value
    chart.height, chart.width = 8, 14
    if kind == "bar":
        data = Reference(ws, min_col=4, min_row=start_row, max_row=last_row)
        cats = Reference(ws, min_col=2, min_row=start_row + 1, max_row=last_row)
    else:
        data = Reference(ws, min_col=2, min_row=start_row, max_row=last_row)
        cats = Reference(ws, min_col=1, min_row=start_row + 1, max_row=last_row)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    chart.legend = None
    ws.add_chart(chart, anchor)


def write_readme_sheet(wb: Workbook, order_rows: pd.DataFrame, raw_rows: int) -> None:
    ws = wb.active
    ws.title = "说明"
    ws["A1"] = "Superstore 电商销售分析"
    ws["A1"].font = Font(bold=True, size=16, color="1F3864")
    lines = [
        "",
        "数据来源：Tableau 公开示例数据 Superstore（2015-2018 年美国零售订单明细）。",
        f"清洗：原始文件 {raw_rows:,} 行，剔除 806 行缺失销售额的异常记录后保留 {len(order_rows):,} 行明细，"
        f"覆盖 {order_rows['order_id'].nunique():,} 个订单、{order_rows['customer_id'].nunique()} 位客户。",
        "",
        "工作表说明",
        "年度概览      逐年销售额、利润、利润率、订单数与客单价",
        "子品类利润    17 个子品类中利润最低与最高的品类，定位亏损来源",
        "区域表现      四大区销售额、利润与利润率对比",
        "折扣与利润    按折扣区间分组的利润率与亏损明细行占比",
        "客户分层      RFM 模型打 1-5 分，把客户分成五类并计算收入贡献",
        "月度季节性    跨年度按月份汇总，识别销售旺季与淡季",
        "复购分布      按购买次数分层，观察复购客户对收入的贡献",
        "",
        "分析口径：利润率 = 利润 / 销售额；RFM 的 R 为距数据截止日的天数，F 为去重订单数，M 为累计销售额。",
    ]
    for i, text in enumerate(lines, start=2):
        ws.cell(row=i, column=1, value=text)
    ws.column_dimensions["A"].width = 110


def build_excel(results: dict[str, pd.DataFrame], raw_rows: int) -> None:
    conn = sqlite3.connect(DB)
    order_rows = pd.read_sql("SELECT order_id, customer_id FROM orders", conn)
    conn.close()
    wb = Workbook()
    write_readme_sheet(wb, order_rows, raw_rows)
    for sheet, title, _, chart_kind in SHEETS:
        ws = wb.create_sheet(sheet)
        start_row = write_sheet(ws, results[sheet], title)
        if chart_kind:
            add_chart(ws, results[sheet], start_row, chart_kind)
        if sheet == "折扣与利润":
            ws.conditional_formatting.add(
                f"E{start_row + 1}:E{start_row + len(results[sheet])}",
                CellIsRule(operator="lessThan", formula=["0"], font=NEG_FONT),
            )
    XLSX.parent.mkdir(parents=True, exist_ok=True)
    wb.save(XLSX)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raw_rows = sum(1 for _ in open(ROOT / "data" / "raw" / "superstore.csv", encoding="latin-1")) - 1
    results = run_queries()
    save_tables(results)
    save_charts(results)
    build_excel(results, raw_rows)
    print(f"tables  -> {TABLE_DIR.relative_to(ROOT)}")
    print(f"charts  -> {CHART_DIR.relative_to(ROOT)}")
    print(f"workbook -> {XLSX.relative_to(ROOT)}")
    for name, df in results.items():
        print(f"\n== {name} ==\n{df.to_string(index=False)}")


if __name__ == "__main__":
    main()
