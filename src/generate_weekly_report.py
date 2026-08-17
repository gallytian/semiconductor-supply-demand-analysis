"""
DRAM供需分析 - 中文周报生成
生成Excel格式的专业周报，包含多个Sheet、图表、条件格式
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

from openpyxl import Workbook
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side, numbers
)
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.series import DataPoint
from openpyxl.utils import get_column_letter
from openpyxl.utils.dataframe import dataframe_to_rows

BASE = r"D:\Projects\semiconductor-supply-demand-analysis"

# 加载数据
demand_clean = pd.read_csv(f"{BASE}/data/processed/customer_demand_clean.csv", parse_dates=['week'])
supply_clean = pd.read_csv(f"{BASE}/data/processed/supply_output_clean.csv", parse_dates=['week'])
balance = pd.read_csv(f"{BASE}/data/processed/supply_demand_balance.csv", parse_dates=['week'])

# 取最近4周作为"本周"
max_week = demand_clean['week'].max()
recent_weeks = sorted(demand_clean['week'].unique())[-4:]
prev_weeks = sorted(demand_clean['week'].unique())[-8:-4]

report_date = max_week.strftime('%Y-%m-%d')
print(f"Report date: {report_date}")

# ============================================================
# Styles
# ============================================================
HEADER_FILL = PatternFill(start_color='1F4E79', end_color='1F4E79', fill_type='solid')
HEADER_FONT = Font(name='Microsoft YaHei', bold=True, color='FFFFFF', size=11)
TITLE_FONT = Font(name='Microsoft YaHei', bold=True, size=14, color='1F4E79')
SUBTITLE_FONT = Font(name='Microsoft YaHei', bold=True, size=12, color='2E75B6')
NORMAL_FONT = Font(name='Microsoft YaHei', size=10)
SMALL_FONT = Font(name='Microsoft YaHei', size=9)

RED_FILL = PatternFill(start_color='FFC7CE', end_color='FFC7CE', fill_type='solid')
RED_FONT = Font(name='Microsoft YaHei', size=10, color='9C0006')
GREEN_FILL = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
GREEN_FONT = Font(name='Microsoft YaHei', size=10, color='006100')
YELLOW_FILL = PatternFill(start_color='FFEB9C', end_color='FFEB9C', fill_type='solid')
YELLOW_FONT = Font(name='Microsoft YaHei', size=10, color='9C6500')
LIGHT_BLUE_FILL = PatternFill(start_color='D6E4F0', end_color='D6E4F0', fill_type='solid')
LIGHT_GRAY_FILL = PatternFill(start_color='F2F2F2', end_color='F2F2F2', fill_type='solid')

THIN_BORDER = Border(
    left=Side(style='thin', color='D9D9D9'),
    right=Side(style='thin', color='D9D9D9'),
    top=Side(style='thin', color='D9D9D9'),
    bottom=Side(style='thin', color='D9D9D9')
)

def style_header_row(ws, row, max_col):
    for col in range(1, max_col + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = THIN_BORDER

def style_data_cell(ws, row, col, is_alt=False):
    cell = ws.cell(row=row, column=col)
    cell.font = NORMAL_FONT
    cell.border = THIN_BORDER
    cell.alignment = Alignment(horizontal='center', vertical='center')
    if is_alt:
        cell.fill = LIGHT_GRAY_FILL

def auto_width(ws, min_width=10, max_width=25):
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            if cell.value:
                max_len = max(max_len, len(str(cell.value)))
        adjusted = min(max(max_len + 2, min_width), max_width)
        ws.column_dimensions[col_letter].width = adjusted

wb = Workbook()

# ============================================================
# Sheet 1: Summary
# ============================================================
ws1 = wb.active
ws1.title = 'Summary'
ws1.sheet_properties.tabColor = '1F4E79'

ws1.merge_cells('B2:H2')
ws1['B2'] = 'DRAM\u4f9b\u9700\u5206\u6790\u5468\u62a5'
ws1['B2'].font = Font(name='Microsoft YaHei', bold=True, size=18, color='1F4E79')
ws1['B2'].alignment = Alignment(horizontal='center')

ws1.merge_cells('B3:H3')
ws1['B3'] = f'{report_date} | \u4f9b\u5e94\u94fe\u5206\u6790\u56e2\u961f'
ws1['B3'].font = Font(name='Microsoft YaHei', size=12, color='808080')
ws1['B3'].alignment = Alignment(horizontal='center')

# KPI
recent_demand = demand_clean[demand_clean['week'].isin(recent_weeks)]
recent_supply = supply_clean[supply_clean['week'].isin(recent_weeks)]
recent_balance = balance[balance['week'].isin(recent_weeks)]
prev_balance = balance[balance['week'].isin(prev_weeks)]

total_demand = recent_demand['actual_order_qty_k'].sum()
total_output = recent_supply['actual_output_k'].sum()
avg_yield = recent_supply['yield_rate'].mean()
avg_utilization = recent_supply['utilization_pct'].mean()
avg_forecast_accuracy = 1 - recent_demand['forecast_error_pct'].abs().mean() / 100
shortage_count = recent_balance['shortage_risk'].sum()
overstock_count = recent_balance['overstock_risk'].sum()

prev_demand = demand_clean[demand_clean['week'].isin(prev_weeks)]['actual_order_qty_k'].sum()
demand_wow = (total_demand - prev_demand) / prev_demand * 100 if prev_demand > 0 else 0

kpi_data = [
    ['\u6307\u6807', '\u672c\u5468', '\u4e0a\u5468', '\u73af\u6bd4\u53d8\u5316', '\u72b6\u6001'],
    ['\u5ba2\u6237\u9700\u6c42\u603b\u91cf(\u5343\u7247)', f'{total_demand:,.0f}', f'{prev_demand:,.0f}', f'{demand_wow:+.1f}%', '\u6b63\u5e38' if abs(demand_wow) < 10 else '\u9884\u8b66'],
    ['\u4ea7\u51fa\u603b\u91cf(\u5343\u7247)', f'{total_output:,.0f}', '-', '-', '\u6b63\u5e38'],
    ['\u5e73\u5747\u826f\u7387', f'{avg_yield:.1%}', '-', '-', '\u6b63\u5e38' if avg_yield > 0.88 else '\u9884\u8b66'],
    ['\u5e73\u5747\u4ea7\u80fd\u5229\u7528\u7387', f'{avg_utilization:.1f}%', '-', '-', '\u6b63\u5e38' if avg_utilization > 85 else '\u9884\u8b66'],
    ['\u9884\u6d4b\u51c6\u786e\u7387', f'{avg_forecast_accuracy:.1%}', '-', '-', '\u6b63\u5e38' if avg_forecast_accuracy > 0.80 else '\u9884\u8b66'],
    ['\u77ed\u7f3a\u98ce\u9669(\u4ea7\u54c1-\u5468\u6570)', f'{int(shortage_count)}', '-', '-', '\u9884\u8b66' if shortage_count > 10 else '\u6b63\u5e38'],
    ['\u8fc7\u5269\u98ce\u9669(\u4ea7\u54c1-\u5468\u6570)', f'{int(overstock_count)}', '-', '-', '\u9884\u8b66' if overstock_count > 10 else '\u6b63\u5e38'],
]

row_start = 6
ws1.merge_cells('B5:F5')
ws1['B5'] = '\u6838\u5fc3\u6307\u6807\u6982\u89c8'
ws1['B5'].font = SUBTITLE_FONT

for i, row_data in enumerate(kpi_data):
    for j, val in enumerate(row_data):
        cell = ws1.cell(row=row_start + i, column=2 + j, value=val)
        if i == 0:
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
        else:
            cell.font = NORMAL_FONT
            if j == 4:
                if '\u9884\u8b66' in str(val):
                    cell.fill = RED_FILL
                    cell.font = RED_FONT
                else:
                    cell.fill = GREEN_FILL
                    cell.font = GREEN_FONT
        cell.border = THIN_BORDER
        cell.alignment = Alignment(horizontal='center', vertical='center')

# Risk Summary
ws1.merge_cells('B17:F17')
ws1['B17'] = '\u98ce\u9669\u9884\u8b66'
ws1['B17'].font = SUBTITLE_FONT

shortage_products = recent_balance[recent_balance['shortage_risk']].groupby('product_sku')['demand_supply_gap_k'].sum().sort_values()
overstock_products = recent_balance[recent_balance['overstock_risk']].groupby('product_sku')['demand_supply_gap_k'].sum().sort_values(ascending=False)

alert_row = 19
ws1.cell(row=alert_row, column=2, value='\u77ed\u7f3a\u98ce\u9669\u4ea7\u54c1:').font = Font(name='Microsoft YaHei', bold=True, size=10, color='9C0006')
for i, (sku, gap) in enumerate(shortage_products.items()):
    ws1.cell(row=alert_row + 1 + i, column=2, value=f'  - {sku}: \u7f3a\u53e3 {gap:,.0f}K').font = SMALL_FONT

alert_row2 = alert_row + len(shortage_products) + 2
ws1.cell(row=alert_row2, column=2, value='\u8fc7\u5269\u98ce\u9669\u4ea7\u54c1:').font = Font(name='Microsoft YaHei', bold=True, size=10, color='9C6500')
for i, (sku, gap) in enumerate(overstock_products.head(3).items()):
    ws1.cell(row=alert_row2 + 1 + i, column=2, value=f'  - {sku}: \u76c8\u4f59 {gap:,.0f}K').font = SMALL_FONT

auto_width(ws1)

# ============================================================
# Sheet 2: Customer Demand
# ============================================================
ws2 = wb.create_sheet('\u5ba2\u6237\u9700\u6c42')
ws2.sheet_properties.tabColor = '2E75B6'

ws2.merge_cells('A1:J1')
ws2['A1'] = f'\u5ba2\u6237\u9700\u6c42\u5206\u6790 - {report_date}\u5468'
ws2['A1'].font = TITLE_FONT

cust_summary = recent_demand.groupby(['customer_name', 'customer_type', 'product_sku']).agg({
    'forecast_qty_k': 'sum',
    'actual_order_qty_k': 'sum',
    'forecast_error_pct': 'mean'
}).reset_index()
cust_summary.columns = ['\u5ba2\u6237\u540d\u79f0', '\u5ba2\u6237\u7c7b\u578b', '\u4ea7\u54c1\u578b\u53f7', '\u9884\u6d4b\u91cf(K)', '\u5b9e\u9645\u8ba2\u5355(K)', '\u9884\u6d4b\u504f\u5dee%']
cust_summary['\u9884\u6d4b\u51c6\u786e\u7387%'] = (100 - cust_summary['\u9884\u6d4b\u504f\u5dee%'].abs()).round(1)

headers = list(cust_summary.columns)
for j, h in enumerate(headers, 1):
    ws2.cell(row=3, column=j, value=h)
style_header_row(ws2, 3, len(headers))

for i, row in cust_summary.iterrows():
    is_alt = i % 2 == 1
    for j, val in enumerate(row, 1):
        ws2.cell(row=4 + i, column=j, value=val)
        style_data_cell(ws2, 4 + i, j, is_alt)
        if j == 7:
            cell = ws2.cell(row=4 + i, column=j)
            if isinstance(val, (int, float)):
                if val >= 85:
                    cell.fill = GREEN_FILL
                    cell.font = GREEN_FONT
                elif val >= 70:
                    cell.fill = YELLOW_FILL
                    cell.font = YELLOW_FONT
                else:
                    cell.fill = RED_FILL
                    cell.font = RED_FONT

# Chart data
chart_row = 4 + len(cust_summary) + 3
type_demand = recent_demand.groupby('customer_type')['actual_order_qty_k'].sum().reset_index()

# Map customer_type to Chinese
type_map = {'mobile_odm': '\u624b\u673aODM', 'pc_oem': 'PC\u6574\u673a\u5382', 'server_cloud': '\u670d\u52a1\u5668/\u4e91\u8ba1\u7b97', 'iot_consumer': 'IoT/\u6d88\u8d39\u7535\u5b50'}

ws2.cell(row=chart_row, column=1, value='\u5ba2\u6237\u7c7b\u578b').font = HEADER_FONT
ws2.cell(row=chart_row, column=2, value='\u9700\u6c42\u91cf(K)').font = HEADER_FONT
for i, row in type_demand.iterrows():
    type_cn = type_map.get(row['customer_type'], row['customer_type'])
    ws2.cell(row=chart_row + 1 + i, column=1, value=type_cn)
    ws2.cell(row=chart_row + 1 + i, column=2, value=int(row['actual_order_qty_k']))

chart = BarChart()
chart.type = 'col'
chart.title = '\u5404\u5ba2\u6237\u7c7b\u578b\u9700\u6c42\u91cf\u5bf9\u6bd4'
chart.y_axis.title = '\u9700\u6c42\u91cf (\u5343\u7247)'
chart.x_axis.title = '\u5ba2\u6237\u7c7b\u578b'
chart.style = 10
data_ref = Reference(ws2, min_col=2, min_row=chart_row, max_row=chart_row + len(type_demand))
cats_ref = Reference(ws2, min_col=1, min_row=chart_row + 1, max_row=chart_row + len(type_demand))
chart.add_data(data_ref, titles_from_data=True)
chart.set_categories(cats_ref)
chart.shape = 4
chart.width = 18
chart.height = 10
ws2.add_chart(chart, f'D{chart_row}')

auto_width(ws2)

# ============================================================
# Sheet 3: Supply Output
# ============================================================
ws3 = wb.create_sheet('\u4ea7\u51fa\u4f9b\u5e94')
ws3.sheet_properties.tabColor = '548235'

ws3.merge_cells('A1:K1')
ws3['A1'] = f'\u4ea7\u51fa\u4f9b\u5e94\u5206\u6790 - {report_date}\u5468'
ws3['A1'].font = TITLE_FONT

prod_summary = recent_supply.groupby('product_sku').agg({
    'wafer_starts': 'sum',
    'yield_rate': 'mean',
    'actual_output_k': 'sum',
    'planned_output_k': 'sum',
    'inventory_k': 'mean',
    'utilization_pct': 'mean',
    'inventory_days': 'mean',
    'capacity_bottleneck': 'sum'
}).reset_index()
prod_summary['output_gap_pct'] = ((prod_summary['actual_output_k'] - prod_summary['planned_output_k']) / prod_summary['planned_output_k'] * 100).round(1)
prod_summary.columns = ['\u4ea7\u54c1\u578b\u53f7', '\u6295\u7247\u91cf', '\u826f\u7387', '\u5b9e\u9645\u4ea7\u51fa(K)', '\u8ba1\u5212\u4ea7\u51fa(K)',
                         '\u5e73\u5747\u5e93\u5b58(K)', '\u4ea7\u80fd\u5229\u7528\u7387%', '\u5e93\u5b58\u5929\u6570', '\u74f6\u9888\u5468\u6570', '\u4ea7\u51fa\u504f\u5dee%']

headers = list(prod_summary.columns)
for j, h in enumerate(headers, 1):
    ws3.cell(row=3, column=j, value=h)
style_header_row(ws3, 3, len(headers))

for i, row in prod_summary.iterrows():
    is_alt = i % 2 == 1
    for j, val in enumerate(row, 1):
        cell_val = val
        if j == 3:
            cell_val = f'{val:.1%}' if isinstance(val, float) else val
        ws3.cell(row=4 + i, column=j, value=cell_val)
        style_data_cell(ws3, 4 + i, j, is_alt)
        if j == 9 and isinstance(val, (int, float)) and val > 2:
            ws3.cell(row=4 + i, column=j).fill = RED_FILL
            ws3.cell(row=4 + i, column=j).font = RED_FONT
        if j == 3 and isinstance(val, float) and val < 0.88:
            ws3.cell(row=4 + i, column=j).fill = YELLOW_FILL
            ws3.cell(row=4 + i, column=j).font = YELLOW_FONT

chart_row = 4 + len(prod_summary) + 3

ws3.cell(row=chart_row, column=1, value='\u4ea7\u54c1\u578b\u53f7').font = HEADER_FONT
ws3.cell(row=chart_row, column=2, value='\u826f\u7387%').font = HEADER_FONT
ws3.cell(row=chart_row, column=3, value='\u4ea7\u80fd\u5229\u7528\u7387%').font = HEADER_FONT
for i, row in prod_summary.iterrows():
    ws3.cell(row=chart_row + 1 + i, column=1, value=row['\u4ea7\u54c1\u578b\u53f7'])
    ws3.cell(row=chart_row + 1 + i, column=2, value=round(row['\u826f\u7387'] * 100, 1))
    ws3.cell(row=chart_row + 1 + i, column=3, value=round(row['\u4ea7\u80fd\u5229\u7528\u7387%'], 1))

chart2 = BarChart()
chart2.type = 'col'
chart2.title = '\u5404\u4ea7\u54c1\u826f\u7387\u4e0e\u4ea7\u80fd\u5229\u7528\u7387'
chart2.y_axis.title = '\u767e\u5206\u6bd4 (%)'
chart2.style = 10
data_ref2 = Reference(ws3, min_col=2, max_col=3, min_row=chart_row, max_row=chart_row + len(prod_summary))
cats_ref2 = Reference(ws3, min_col=1, min_row=chart_row + 1, max_row=chart_row + len(prod_summary))
chart2.add_data(data_ref2, titles_from_data=True)
chart2.set_categories(cats_ref2)
chart2.width = 20
chart2.height = 12
ws3.add_chart(chart2, f'E{chart_row}')

auto_width(ws3)

# ============================================================
# Sheet 4: Supply-Demand Balance
# ============================================================
ws4 = wb.create_sheet('\u4f9b\u9700\u7f3a\u53e3')
ws4.sheet_properties.tabColor = 'C00000'

ws4.merge_cells('A1:H1')
ws4['A1'] = '\u4f9b\u9700\u7f3a\u53e3\u5206\u6790'
ws4['A1'].font = TITLE_FONT

bal_summary = recent_balance.groupby('product_sku').agg({
    'actual_order_qty_k': 'sum',
    'actual_output_k': 'sum',
    'demand_supply_gap_k': 'sum',
    'gap_pct': 'mean',
    'shortage_risk': 'sum',
    'overstock_risk': 'sum'
}).reset_index()
bal_summary.columns = ['\u4ea7\u54c1\u578b\u53f7', '\u9700\u6c42(K)', '\u4ea7\u51fa(K)', '\u7f3a\u53e3(K)', '\u5e73\u5747\u7f3a\u53e3%', '\u77ed\u7f3a\u5468\u6570', '\u8fc7\u5269\u5468\u6570']
bal_summary['\u98ce\u9669\u7b49\u7ea7'] = bal_summary.apply(
    lambda r: '\u9ad8' if r['\u77ed\u7f3a\u5468\u6570'] >= 3 or r['\u8fc7\u5269\u5468\u6570'] >= 3
    else ('\u4e2d' if r['\u77ed\u7f3a\u5468\u6570'] >= 1 or r['\u8fc7\u5269\u5468\u6570'] >= 1 else '\u4f4e'), axis=1
)

headers = list(bal_summary.columns)
for j, h in enumerate(headers, 1):
    ws4.cell(row=3, column=j, value=h)
style_header_row(ws4, 3, len(headers))

for i, row in bal_summary.iterrows():
    is_alt = i % 2 == 1
    for j, val in enumerate(row, 1):
        ws4.cell(row=4 + i, column=j, value=val)
        style_data_cell(ws4, 4 + i, j, is_alt)
        if j == len(headers):
            cell = ws4.cell(row=4 + i, column=j)
            if val == '\u9ad8':
                cell.fill = RED_FILL
                cell.font = RED_FONT
            elif val == '\u4e2d':
                cell.fill = YELLOW_FILL
                cell.font = YELLOW_FONT
            else:
                cell.fill = GREEN_FILL
                cell.font = GREEN_FONT
        if j == 4 and isinstance(val, (int, float)) and val < 0:
            ws4.cell(row=4 + i, column=j).fill = RED_FILL
            ws4.cell(row=4 + i, column=j).font = RED_FONT

chart_row = 4 + len(bal_summary) + 3

ws4.cell(row=chart_row, column=1, value='\u4ea7\u54c1\u578b\u53f7').font = HEADER_FONT
ws4.cell(row=chart_row, column=2, value='\u9700\u6c42(K)').font = HEADER_FONT
ws4.cell(row=chart_row, column=3, value='\u4ea7\u51fa(K)').font = HEADER_FONT
for i, row in bal_summary.iterrows():
    ws4.cell(row=chart_row + 1 + i, column=1, value=row['\u4ea7\u54c1\u578b\u53f7'])
    ws4.cell(row=chart_row + 1 + i, column=2, value=int(row['\u9700\u6c42(K)']))
    ws4.cell(row=chart_row + 1 + i, column=3, value=int(row['\u4ea7\u51fa(K)']))

chart3 = BarChart()
chart3.type = 'col'
chart3.title = '\u5404\u4ea7\u54c1\u4f9b\u9700\u5bf9\u6bd4'
chart3.y_axis.title = '\u6570\u91cf (\u5343\u7247)'
chart3.style = 10
data_ref3 = Reference(ws4, min_col=2, max_col=3, min_row=chart_row, max_row=chart_row + len(bal_summary))
cats_ref3 = Reference(ws4, min_col=1, min_row=chart_row + 1, max_row=chart_row + len(bal_summary))
chart3.add_data(data_ref3, titles_from_data=True)
chart3.set_categories(cats_ref3)
chart3.width = 20
chart3.height = 12
ws4.add_chart(chart3, f'E{chart_row}')

auto_width(ws4)

# ============================================================
# Sheet 5: Trend
# ============================================================
ws5 = wb.create_sheet('\u8d8b\u52bf\u5206\u6790')
ws5.sheet_properties.tabColor = '7030A0'

ws5.merge_cells('A1:H1')
ws5['A1'] = '18\u5468\u4f9b\u9700\u8d8b\u52bf\u5206\u6790'
ws5['A1'].font = TITLE_FONT

all_weeks = sorted(demand_clean['week'].unique())
weekly_demand = demand_clean.groupby('week')['actual_order_qty_k'].sum().reset_index()
weekly_supply = supply_clean.groupby('week')['actual_output_k'].sum().reset_index()
weekly = weekly_demand.merge(weekly_supply, on='week', how='outer')
weekly['gap'] = weekly['actual_output_k'] - weekly['actual_order_qty_k']
weekly['gap_pct'] = (weekly['gap'] / weekly['actual_order_qty_k'] * 100).round(1)

ws5.cell(row=3, column=1, value='\u5468\u6b21')
ws5.cell(row=3, column=2, value='\u9700\u6c42(K)')
ws5.cell(row=3, column=3, value='\u4ea7\u51fa(K)')
ws5.cell(row=3, column=4, value='\u7f3a\u53e3(K)')
ws5.cell(row=3, column=5, value='\u7f3a\u53e3%')
style_header_row(ws5, 3, 5)

for i, row in weekly.iterrows():
    ws5.cell(row=4 + i, column=1, value=row['week'].strftime('%Y-%m-%d'))
    ws5.cell(row=4 + i, column=2, value=int(row['actual_order_qty_k']))
    ws5.cell(row=4 + i, column=3, value=int(row['actual_output_k']))
    ws5.cell(row=4 + i, column=4, value=int(row['gap']))
    ws5.cell(row=4 + i, column=5, value=row['gap_pct'])
    is_alt = i % 2 == 1
    for j in range(1, 6):
        style_data_cell(ws5, 4 + i, j, is_alt)
    gap_cell = ws5.cell(row=4 + i, column=4)
    if isinstance(row['gap'], (int, float)):
        if row['gap'] < 0:
            gap_cell.fill = RED_FILL
            gap_cell.font = RED_FONT
        elif row['gap'] > 5000:
            gap_cell.fill = YELLOW_FILL
            gap_cell.font = YELLOW_FONT

n_weeks = len(weekly)
chart4 = LineChart()
chart4.title = '\u4f9b\u9700\u8d8b\u52bf\u5bf9\u6bd4 (18\u5468)'
chart4.y_axis.title = '\u6570\u91cf (\u5343\u7247)'
chart4.x_axis.title = '\u5468\u6b21'
chart4.style = 10
chart4.width = 24
chart4.height = 14

data_ref4 = Reference(ws5, min_col=2, max_col=3, min_row=3, max_row=3 + n_weeks)
cats_ref4 = Reference(ws5, min_col=1, min_row=4, max_row=3 + n_weeks)
chart4.add_data(data_ref4, titles_from_data=True)
chart4.set_categories(cats_ref4)
chart4.series[0].graphicalProperties.line.width = 25000
chart4.series[1].graphicalProperties.line.width = 25000

ws5.add_chart(chart4, f'G3')

auto_width(ws5)

# ============================================================
# Sheet 6: Forecast Accuracy
# ============================================================
ws6 = wb.create_sheet('\u9884\u6d4b\u51c6\u786e\u7387')
ws6.sheet_properties.tabColor = 'FFC000'

ws6.merge_cells('A1:F1')
ws6['A1'] = '\u5ba2\u6237\u9884\u6d4b\u51c6\u786e\u7387\u62a5\u544a'
ws6['A1'].font = TITLE_FONT

fc_acc = demand_clean.groupby(['customer_name', 'customer_type']).agg({
    'forecast_error_pct': lambda x: x.abs().mean(),
    'actual_order_qty_k': 'sum',
    'forecast_qty_k': 'sum'
}).reset_index()
fc_acc['MAPE%'] = fc_acc['forecast_error_pct'].round(1)
fc_acc['\u9884\u6d4b\u51c6\u786e\u7387%'] = (100 - fc_acc['MAPE%']).round(1)
fc_acc.columns = ['\u5ba2\u6237\u540d\u79f0', '\u5ba2\u6237\u7c7b\u578b', '\u5e73\u5747\u504f\u5dee%', '\u7d2f\u8ba1\u5b9e\u9645(K)', '\u7d2f\u8ba1\u9884\u6d4b(K)', 'MAPE%', '\u9884\u6d4b\u51c6\u786e\u7387%']
fc_acc = fc_acc.sort_values('MAPE%')

# Map customer_type to Chinese
fc_acc['\u5ba2\u6237\u7c7b\u578b'] = fc_acc['\u5ba2\u6237\u7c7b\u578b'].map(type_map)

headers = list(fc_acc.columns)
for j, h in enumerate(headers, 1):
    ws6.cell(row=3, column=j, value=h)
style_header_row(ws6, 3, len(headers))

for i, (_, row) in enumerate(fc_acc.iterrows()):
    is_alt = i % 2 == 1
    for j, val in enumerate(row, 1):
        ws6.cell(row=4 + i, column=j, value=val)
        style_data_cell(ws6, 4 + i, j, is_alt)
        if j == 7:
            cell = ws6.cell(row=4 + i, column=j)
            if isinstance(val, (int, float)):
                if val >= 85:
                    cell.fill = GREEN_FILL
                    cell.font = GREEN_FONT
                elif val >= 75:
                    cell.fill = YELLOW_FILL
                    cell.font = YELLOW_FONT
                else:
                    cell.fill = RED_FILL
                    cell.font = RED_FONT

auto_width(ws6)

# ============================================================
# Save
# ============================================================
output_path = f"{BASE}/outputs/reports/weekly_report_cn.xlsx"
os.makedirs(os.path.dirname(output_path), exist_ok=True)
wb.save(output_path)
print(f"\n[OK] Weekly report saved: {output_path}")
print(f"  Sheets: {wb.sheetnames}")
