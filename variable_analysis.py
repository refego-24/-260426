
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from statsmodels.stats.outliers_influence import variance_inflation_factor

def load_data():
    """加载数据"""
    df = pd.read_excel("251228data.xlsx")
    required_cols = ['province', 'year', 'pcdi', 'dei', 'theil', 'pgdp', 'agg', 'inRD', 'is', 'inv', 'gov']
    df = df.dropna(subset=required_cols)
    return df

def variable_description():
    """变量描述性统计"""
    df = load_data()
    
    print("=== 变量描述性统计 ===")
    vars_list = ['pcdi', 'dei', 'theil', 'pgdp', 'agg', 'inRD', 'is', 'inv', 'gov']
    
    # 基本统计量
    print("\n1. 基本统计描述:")
    print(df[vars_list].describe())
    
    # 相关性矩阵
    print("\n2. 变量相关性矩阵:")
    corr_matrix = df[vars_list].corr()
    print(corr_matrix)
    
    # 计算VIF（多重共线性检测）
    print("\n3. 多重共线性检测（VIF值）:")
    X = df[vars_list]
    vif_data = pd.DataFrame()
    vif_data["变量"] = X.columns
    vif_data["VIF值"] = [variance_inflation_factor(X.values, i) for i in range(X.shape[1])]
    print(vif_data)
    
    # 保存相关性矩阵和VIF结果
    corr_matrix.to_excel("variable_correlation_matrix.xlsx")
    vif_data.to_excel("variable_vif_results.xlsx")
    
    print("\n分析结果已保存到文件中。")

if __name__ == "__main__":
    variable_description()
