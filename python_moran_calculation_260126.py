"""
Python版本的多变量全局莫兰指数计算程序
根据Excel文件中的面板数据计算多个变量的全局莫兰指数和Z统计量
"""

import pandas as pd
import numpy as np
from scipy import stats
import os

def calculate_moran_i(x, w):
    """计算全局莫兰指数"""
    n = len(x)
    
    # 标准化变量
    x_mean = np.mean(x)
    x_std = np.std(x)
    
    if x_std == 0:
        return None, None, None, None
    
    # 计算分子：∑∑w_ij(x_i - x̄)(x_j - x̄)
    numerator = 0
    for i in range(n):
        for j in range(n):
            numerator += w[i, j] * (x[i] - x_mean) * (x[j] - x_mean)
    
    # 计算分母：∑(x_i - x̄)²
    denominator = np.sum((x - x_mean) ** 2)
    
    # 计算权重矩阵总和
    total_weights = np.sum(w)
    
    # 计算莫兰指数
    moran_i = (n / total_weights) * (numerator / denominator)
    
    # 计算期望值
    expected_i = -1 / (n - 1)
    
    # 计算方差（简化版）
    variance_i = 1 / (n - 1)
    
    # 计算Z统计量
    z_score = (moran_i - expected_i) / np.sqrt(variance_i)
    
    # 判断显著性
    p_value = 2 * (1 - stats.norm.cdf(abs(z_score)))
    
    return moran_i, expected_i, z_score, p_value

def main():
    # 读取Excel数据
    print("正在读取Excel数据...")
    df = pd.read_excel('251228data.xlsx')
    print(f"数据形状: {df.shape}")
    print(f"列名: {list(df.columns)}")
    
    # 读取权重矩阵
    print("\n正在读取权重矩阵...")
    w_df = pd.read_csv('weight_nested_matrix.csv')
    w_matrix = w_df.values  # 使用所有列
    print(f"权重矩阵形状: {w_matrix.shape}")
    
    # 定义要计算的变量列表
    variables = [
        'dei',
        'theil', 
        'pcdi',
        'agg',
        'urban',
        'inRD',
        'pgdp'
    ]
    
    # 获取年份列表
    years = sorted(df['year'].unique())
    print(f"\n年份范围: {min(years)} - {max(years)}")
    
    # 创建结果存储列表
    results = []
    
    # 循环计算每个年份和每个变量的莫兰指数
    for year in years:
        print(f"\n=== 计算年份 {year} 的莫兰指数 ===")
        
        # 筛选当前年份的数据
        df_year = df[df['year'] == year]
        
        # 检查数据完整性
        if len(df_year) == 0:
            print(f"警告：年份 {year} 没有数据，跳过")
            continue
        
        # 检查地区数量是否与权重矩阵匹配
        if len(df_year) != 31:
            print(f"警告：年份 {year} 只有 {len(df_year)} 个地区数据，与权重矩阵（31个地区）不匹配，跳过")
            continue
        
        # 对每个变量计算莫兰指数
        for var in variables:
            print(f"计算变量: {var}")
            
            # 检查变量是否存在且非缺失
            if var not in df_year.columns:
                print(f"警告：变量 {var} 不存在，跳过")
                continue
            
            # 提取变量数据
            x = df_year[var].values
            
            # 检查数据是否有效
            if np.isnan(x).any() or np.std(x) == 0:
                print(f"警告：变量 {var} 数据缺失或方差为0，跳过")
                continue
            
            # 计算莫兰指数
            moran_i, expected_i, z_score, p_value = calculate_moran_i(x, w_matrix)
            
            if moran_i is None:
                print(f"警告：变量 {var} 计算失败，跳过")
                continue
            
            # 判断显著性
            if p_value < 0.05:
                significance = "5%显著"
            elif p_value < 0.1:
                significance = "10%显著"
            else:
                significance = "不显著"
            
            # 存储结果
            results.append({
                '年份': year,
                '变量': var,
                'Moran_I': moran_i,
                'Expected_I': expected_i,
                'Z_Score': z_score,
                'P_Value': p_value,
                '显著性': significance
            })
            
            # 输出结果
            print(f"  莫兰指数: {moran_i:.4f}")
            print(f"  Z统计量: {z_score:.4f}")
            print(f"  显著性: {significance}")
    
    # 将结果转换为DataFrame并保存
    if results:
        results_df = pd.DataFrame(results)
        
        # 保存结果为CSV文件
        output_file = 'moran_results_seven_variables_python_260321.csv'
        results_df.to_csv(output_file, index=False, encoding='utf-8-sig')
        
        print(f"\n=== 多变量莫兰指数计算结果汇总 ===")
        print(f"结果已保存到: {output_file}")
        print(f"共计算了 {len(results)} 个莫兰指数")
        print(f"文件包含以下列：")
        print("  年份 - 数据年份")
        print("  变量 - 计算莫兰指数的变量")
        print("  Moran_I - 全局莫兰指数")
        print("  Expected_I - 期望值")
        print("  Z_Score - Z统计量")
        print("  P_Value - P值")
        print("  显著性 - 显著性水平")
        
        # 显示前几行结果
        print(f"\n前5行结果：")
        print(results_df.head())
    else:
        print("警告：没有成功计算任何莫兰指数")

if __name__ == "__main__":
    main()