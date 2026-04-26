
import pandas as pd
import numpy as np

def check_data():
    """检查数据相关性和基本统计"""
    print("=== 数据质量检查 ===")
    
    # 加载数据
    df = pd.read_excel("251228data.xlsx")
    
    # 选择相关变量
    vars_to_check = ['pcdi', 'dei', 'theil', 'urban', 'agg', 'inRD', 'pgdp']
    
    print("\n1. 基本统计描述:")
    print(df[vars_to_check].describe())
    
    print("\n2. 变量相关性矩阵:")
    corr_matrix = df[vars_to_check].corr()
    print(corr_matrix)
    
    # 检查urban和pcdi的相关性
    urban_pcdi_corr = df['urban'].corr(df['pcdi'])
    print(f"\n3. urban与pcdi的相关系数: {urban_pcdi_corr:.4f}")
    
    # 检查异常值
    print("\n4. 异常值检查:")
    for var in vars_to_check:
        q1 = df[var].quantile(0.25)
        q3 = df[var].quantile(0.75)
        iqr = q3 - q1
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        outliers = df[(df[var] < lower_bound) | (df[var] > upper_bound)]
        print(f"{var}: {len(outliers)}个异常值")
    
    # 检查时间趋势
    print("\n5. 时间趋势分析:")
    yearly_avg = df.groupby('year')[vars_to_check].mean()
    print(yearly_avg)
    
    return df

if __name__ == "__main__":
    df = check_data()
