"""
长鑫存储风格 - 企业内部供需数据生成
模拟DRAM制造商日常面对的数据场景：
- 客户需求数据（手机/PC/服务器客户的订单与预测）
- 产出供应数据（晶圆投片、良率、库存）
- 数据清洗与标准化（处理缺失值、异常值、格式不一致）
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

np.random.seed(42)
random.seed(42)

BASE = r"D:\Projects\semiconductor-supply-demand-analysis"

# ============================================================
# 1. 客户需求数据（Customer Demand）- 模拟长鑫对接的下游客户订单
# ============================================================
print("=" * 60)
print("生成客户需求数据（模拟DRAM制造商视角）")
print("=" * 60)

# 客户列表（模拟长鑫的主要客户类型）
customers = {
    # 手机客户
    'CUST_MOBILE_001': {'name': '华勤技术', 'type': '手机ODM', 'product': 'LPDDR4X_4Gb'},
    'CUST_MOBILE_002': {'name': '闻泰科技', 'type': '手机ODM', 'product': 'LPDDR4X_6Gb'},
    'CUST_MOBILE_003': {'name': '龙旗科技', 'type': '手机ODM', 'product': 'LPDDR5_8Gb'},
    # PC客户
    'CUST_PC_001': {'name': '联想集团', 'type': 'PC OEM', 'product': 'DDR4_8Gb'},
    'CUST_PC_002': {'name': '惠普(HP)', 'type': 'PC OEM', 'product': 'DDR4_8Gb'},
    'CUST_PC_003': {'name': '戴尔(Dell)', 'type': 'PC OEM', 'product': 'DDR5_16Gb'},
    # 服务器客户
    'CUST_SRV_001': {'name': '浪潮信息', 'type': '服务器', 'product': 'DDR4_16Gb'},
    'CUST_SRV_002': {'name': '中科曙光', 'type': '服务器', 'product': 'DDR5_32Gb'},
    'CUST_SRV_003': {'name': '阿里云', 'type': '云厂商', 'product': 'DDR5_64Gb'},
    # 消费电子
    'CUST_CE_001': {'name': '小米集团', 'type': 'IoT', 'product': 'LPDDR4X_4Gb'},
    'CUST_CE_002': {'name': '海康威视', 'type': '安防', 'product': 'DDR4_4Gb'},
}

# 生成18个月的周度需求数据（2024-W01 至 2025-W26）
weeks = pd.date_range('2024-01-07', '2025-06-29', freq='W-SUN')
n_weeks = len(weeks)

demand_records = []
for cust_id, info in customers.items():
    # 每个客户的基础需求量（千颗/周）
    if 'MOBILE' in cust_id:
        base_demand = random.randint(800, 1500)  # 手机客户量大
    elif 'PC' in cust_id:
        base_demand = random.randint(500, 1000)  # PC客户中等
    elif 'SRV' in cust_id:
        base_demand = random.randint(200, 600)   # 服务器客户量小但单价高
    else:
        base_demand = random.randint(300, 800)   # 消费电子
    
    for i, week in enumerate(weeks):
        # 季节性波动（Q2-Q3旺季，Q1淡季）
        month = week.month
        if month in [4, 5, 6, 7, 8, 9]:
            seasonal = 1.15
        elif month in [1, 2]:
            seasonal = 0.85
        else:
            seasonal = 1.0
        
        # 随机波动
        noise = np.random.normal(0, 0.1)
        
        # 客户需求预测（Forecast）- 提前4周提交
        forecast_qty = int(base_demand * seasonal * (1 + noise))
        
        # 实际订单（Actual Order）- 与预测有偏差
        order_deviation = np.random.normal(0, 0.08)
        actual_qty = int(forecast_qty * (1 + order_deviation))
        actual_qty = max(0, actual_qty)
        
        # 交货日期（客户要求）
        requested_delivery = week + timedelta(weeks=2)
        
        # 模拟数据质量问题（真实场景常见）
        # 1. 部分记录缺失预测值
        if random.random() < 0.05:
            forecast_qty = None
        
        # 2. 部分记录格式不统一（有的用K，有的用具体数字）
        if random.random() < 0.03:
            forecast_qty = f"{forecast_qty/1000:.1f}K" if forecast_qty else None
        
        # 3. 偶尔有异常值（客户误操作）
        if random.random() < 0.02:
            actual_qty = actual_qty * 10  # 多输入一个0
        
        demand_records.append({
            'week': week,
            'week_num': week.isocalendar()[1],
            'customer_id': cust_id,
            'customer_name': info['name'],
            'customer_type': info['type'],
            'product_sku': info['product'],
            'forecast_qty_k': forecast_qty,  # 客户需求预测（千颗）
            'actual_order_qty_k': actual_qty,  # 实际订单（千颗）
            'requested_delivery_date': requested_delivery,
        })

demand_df = pd.DataFrame(demand_records)
print(f"\n客户需求数据: {len(demand_df)} 条记录")
print(f"时间范围: {demand_df['week'].min()} ~ {demand_df['week'].max()}")
print(f"客户数: {demand_df['customer_id'].nunique()}")

# ============================================================
# 2. 产出供应数据（Supply Output）- 模拟Fab厂生产数据
# ============================================================
print("\n" + "=" * 60)
print("生成产出供应数据（模拟Fab厂生产）")
print("=" * 60)

# 产品SKU（长鑫主要产品）
products = [
    'DDR4_4Gb', 'DDR4_8Gb', 'DDR4_16Gb',
    'DDR5_8Gb', 'DDR5_16Gb', 'DDR5_32Gb', 'DDR5_64Gb',
    'LPDDR4X_4Gb', 'LPDDR4X_6Gb', 'LPDDR5_8Gb'
]

supply_records = []
for week in weeks:
    for product in products:
        # 晶圆投片量（片/周）
        if 'DDR4' in product:
            wafer_starts = random.randint(800, 1200)  # DDR4成熟工艺，量大
        elif 'DDR5' in product:
            wafer_starts = random.randint(400, 800)   # DDR5新工艺，爬坡中
        else:
            wafer_starts = random.randint(600, 1000)  # LPDDR中等
        
        # 良率（%）- DDR5良率较低
        if 'DDR4' in product:
            yield_rate = np.random.uniform(0.92, 0.96)
        elif 'DDR5' in product:
            yield_rate = np.random.uniform(0.78, 0.88)  # 新工艺良率低
        else:
            yield_rate = np.random.uniform(0.88, 0.93)
        
        # 每片晶圆的die数量（取决于工艺节点）
        if '4Gb' in product or '6Gb' in product:
            dies_per_wafer = 1200
        elif '8Gb' in product:
            dies_per_wafer = 800
        elif '16Gb' in product:
            dies_per_wafer = 500
        elif '32Gb' in product:
            dies_per_wafer = 300
        else:
            dies_per_wafer = 200
        
        # 实际产出（千颗）= 投片量 × 良率 × die数 / 1000
        actual_output_k = int(wafer_starts * yield_rate * dies_per_wafer / 1000)
        
        # 计划产出（用于对比）
        planned_output_k = int(wafer_starts * 0.95 * dies_per_wafer / 1000)  # 按95%良率计划
        
        # 库存水平（千颗）- 成品库存
        # 模拟库存波动：有时积压，有时紧缺
        week_num = (week - weeks[0]).days // 7
        inventory_cycle = np.sin(week_num * 0.3) * 500 + 2000
        inventory_k = max(0, int(inventory_cycle + np.random.normal(0, 200)))
        
        # 设备利用率（%）
        if 'DDR5' in product:
            utilization = np.random.uniform(0.75, 0.85)  # DDR5产线未满产
        else:
            utilization = np.random.uniform(0.90, 0.98)  # 成熟产品满产
        
        # 模拟数据质量问题
        # 1. 部分记录缺失良率数据
        if random.random() < 0.03:
            yield_rate = None
        
        # 2. 库存数据偶尔异常（系统故障）
        if random.random() < 0.02:
            inventory_k = -100  # 负数异常值
        
        supply_records.append({
            'week': week,
            'week_num': week.isocalendar()[1],
            'product_sku': product,
            'wafer_starts': wafer_starts,  # 晶圆投片量（片）
            'yield_rate': yield_rate,  # 良率
            'actual_output_k': actual_output_k,  # 实际产出（千颗）
            'planned_output_k': planned_output_k,  # 计划产出（千颗）
            'output_gap_pct': round((actual_output_k - planned_output_k) / planned_output_k * 100, 2) if planned_output_k > 0 else None,
            'inventory_k': inventory_k,  # 成品库存（千颗）
            'utilization_pct': round(utilization * 100, 1),  # 设备利用率
        })

supply_df = pd.DataFrame(supply_records)
print(f"\n产出供应数据: {len(supply_df)} 条记录")
print(f"产品SKU数: {supply_df['product_sku'].nunique()}")
print(f"平均良率: {supply_df['yield_rate'].mean():.1%}")

# ============================================================
# 3. 数据清洗与标准化脚本（模拟实际工作中的数据治理）
# ============================================================
print("\n" + "=" * 60)
print("数据清洗与标准化（数据治理流程）")
print("=" * 60)

def clean_demand_data(df):
    """清洗客户需求数据"""
    df_clean = df.copy()
    
    # 1. 统一forecast_qty格式（处理"K"后缀）
    def parse_qty(val):
        if pd.isna(val):
            return np.nan
        if isinstance(val, str) and 'K' in val:
            return float(val.replace('K', '')) * 1000
        return float(val)
    
    df_clean['forecast_qty_k'] = df_clean['forecast_qty_k'].apply(parse_qty)
    
    # 2. 处理异常值（订单量超过预测10倍视为异常）
    mask_outlier = (df_clean['actual_order_qty_k'] > df_clean['forecast_qty_k'] * 5) & \
                   (df_clean['forecast_qty_k'] > 0)
    n_outliers = mask_outlier.sum()
    df_clean.loc[mask_outlier, 'actual_order_qty_k'] = np.nan
    
    # 3. 缺失值填充（用同客户历史均值）
    df_clean['forecast_qty_k'] = df_clean.groupby('customer_id')['forecast_qty_k'].transform(
        lambda x: x.fillna(x.rolling(4, min_periods=1).mean())
    )
    df_clean['actual_order_qty_k'] = df_clean.groupby('customer_id')['actual_order_qty_k'].transform(
        lambda x: x.fillna(x.rolling(4, min_periods=1).mean())
    )
    
    # 4. 计算预测准确率（Forecast Accuracy）
    df_clean['forecast_error_pct'] = ((df_clean['actual_order_qty_k'] - df_clean['forecast_qty_k']) 
                                       / df_clean['forecast_qty_k'] * 100).round(2)
    
    print(f"  需求数据清洗:")
    print(f"    - 处理格式不统一: {df['forecast_qty_k'].apply(lambda x: isinstance(x, str)).sum()} 条")
    print(f"    - 识别异常值: {n_outliers} 条")
    print(f"    - 填充缺失值: {df['forecast_qty_k'].isna().sum()} 条")
    
    return df_clean

def clean_supply_data(df):
    """清洗产出供应数据"""
    df_clean = df.copy()
    
    # 1. 处理良率缺失（用同产品历史均值）
    df_clean['yield_rate'] = df_clean.groupby('product_sku')['yield_rate'].transform(
        lambda x: x.fillna(x.rolling(4, min_periods=1).mean())
    )
    
    # 2. 处理库存异常值（负数）
    mask_negative = df_clean['inventory_k'] < 0
    n_negative = mask_negative.sum()
    df_clean.loc[mask_negative, 'inventory_k'] = np.nan
    df_clean['inventory_k'] = df_clean.groupby('product_sku')['inventory_k'].transform(
        lambda x: x.fillna(x.rolling(4, min_periods=1).mean())
    )
    
    # 3. 计算库存周转天数（Inventory Days of Supply）
    # 假设每周出货量 = actual_output_k
    df_clean['inventory_days'] = (df_clean['inventory_k'] / df_clean['actual_output_k'] * 7).round(1)
    
    # 4. 标记产能瓶颈（利用率>95%）
    df_clean['capacity_bottleneck'] = df_clean['utilization_pct'] > 95
    
    print(f"  供应数据清洗:")
    print(f"    - 填充良率缺失: {df['yield_rate'].isna().sum()} 条")
    print(f"    - 修正库存异常: {n_negative} 条")
    print(f"    - 识别产能瓶颈: {df_clean['capacity_bottleneck'].sum()} 周")
    
    return df_clean

demand_clean = clean_demand_data(demand_df)
supply_clean = clean_supply_data(supply_df)

# ============================================================
# 4. 供需匹配分析（Supply-Demand Balance）
# ============================================================
print("\n" + "=" * 60)
print("供需匹配分析（核心业务逻辑）")
print("=" * 60)

# 按产品+周汇总需求和供应
demand_agg = demand_clean.groupby(['week', 'product_sku']).agg({
    'forecast_qty_k': 'sum',
    'actual_order_qty_k': 'sum',
    'customer_id': 'count'  # 客户数
}).reset_index().rename(columns={'customer_id': 'customer_count'})

supply_agg = supply_clean.groupby(['week', 'product_sku']).agg({
    'actual_output_k': 'sum',
    'inventory_k': 'sum',
    'wafer_starts': 'sum',
    'utilization_pct': 'mean'
}).reset_index()

# 合并供需
balance_df = demand_agg.merge(supply_agg, on=['week', 'product_sku'], how='outer')

# 计算供需缺口
balance_df['demand_supply_gap_k'] = balance_df['actual_output_k'] - balance_df['actual_order_qty_k']
balance_df['gap_pct'] = (balance_df['demand_supply_gap_k'] / balance_df['actual_order_qty_k'] * 100).round(2)

# 标记风险
balance_df['shortage_risk'] = balance_df['gap_pct'] < -10  # 缺口>10%视为短缺风险
balance_df['overstock_risk'] = balance_df['gap_pct'] > 30  # 过剩>30%视为库存风险

print(f"\n供需匹配数据: {len(balance_df)} 条记录")
print(f"  短缺风险周数: {balance_df['shortage_risk'].sum()}")
print(f"  过剩风险周数: {balance_df['overstock_risk'].sum()}")

# 输出风险报告
risk_summary = balance_df.groupby('product_sku').agg({
    'shortage_risk': 'sum',
    'overstock_risk': 'sum',
    'gap_pct': ['mean', 'std']
}).round(2)
print(f"\n产品维度风险统计:")
print(risk_summary)

# ============================================================
# 5. 保存所有数据
# ============================================================
print("\n" + "=" * 60)
print("保存数据文件")
print("=" * 60)

demand_df.to_csv(f"{BASE}/data/raw/customer_demand_raw.csv", index=False)
supply_df.to_csv(f"{BASE}/data/raw/supply_output_raw.csv", index=False)
demand_clean.to_csv(f"{BASE}/data/processed/customer_demand_clean.csv", index=False)
supply_clean.to_csv(f"{BASE}/data/processed/supply_output_clean.csv", index=False)
balance_df.to_csv(f"{BASE}/data/processed/supply_demand_balance.csv", index=False)

print(f"\n✅ 原始数据（含质量问题）:")
print(f"  - customer_demand_raw.csv ({len(demand_df)} 条)")
print(f"  - supply_output_raw.csv ({len(supply_df)} 条)")
print(f"\n✅ 清洗后数据:")
print(f"  - customer_demand_clean.csv ({len(demand_clean)} 条)")
print(f"  - supply_output_clean.csv ({len(supply_clean)} 条)")
print(f"  - supply_demand_balance.csv ({len(balance_df)} 条)")

print("\n" + "=" * 60)
print("数据生成完成！")
print("=" * 60)
