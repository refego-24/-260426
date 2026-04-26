
import pandas as pd
import numpy as np

def load_data():
    """加载数据"""
    df = pd.read_excel("251228data.xlsx")
    required_cols = ['province', 'year', 'pcdi', 'dei', 'theil', 'pgdp', 'agg', 'inRD', 'is', 'inv', 'gov', 'urban']
    df = df.dropna(subset=required_cols)
    return df

def urban_analysis():
    """分析urban变量的统计特征和相关性"""
    df = load_data()
    
    print("=== 城镇化率urban变量分析 ===")
    
    # 描述性统计
    print("\n1. urban变量描述性统计:")
    print(df['urban'].describe())
    
    # 与被解释变量pcdi的相关性
    print("\n2. 相关性分析:")
    print(f"urban与pcdi的相关系数: {df['urban'].corr(df['pcdi']):.4f}")
    print(f"urban与dei的相关系数: {df['urban'].corr(df['dei']):.4f}")
    
    # 与其他控制变量的相关性
    control_vars = ['theil', 'pgdp', 'agg', 'inRD', 'is', 'inv', 'gov']
    for var in control_vars:
        corr = df['urban'].corr(df[var])
        print(f"urban与{var}的相关系数: {corr:.4f}")
    
    # 多重共线性检测（VIF）
    print("\n3. 多重共线性检测:")
    from statsmodels.stats.outliers_influence import variance_inflation_factor
    
    # 包含urban的变量集
    vars_with_urban = ['pcdi', 'dei', 'theil', 'pgdp', 'agg', 'inRD', 'is', 'inv', 'gov', 'urban']
    X_with_urban = df[vars_with_urban]
    
    vif_data = pd.DataFrame()
    vif_data["变量"] = X_with_urban.columns
    vif_data["VIF值"] = [variance_inflation_factor(X_with_urban.values, i) for i in range(X_with_urban.shape[1])]
    print(vif_data)
    
    # 不包含urban的变量集（当前模型）
    vars_without_urban = ['pcdi', 'dei', 'theil', 'pgdp', 'agg', 'inRD', 'is', 'inv', 'gov']
    X_without_urban = df[vars_without_urban]
    
    vif_data_no_urban = pd.DataFrame()
    vif_data_no_urban["变量"] = X_without_urban.columns
    vif_data_no_urban["VIF值"] = [variance_inflation_factor(X_without_urban.values, i) for i in range(X_without_urban.shape[1])]
    
    print("\n4. 不包含urban的VIF值:")
    print(vif_data_no_urban)
    
    # 比较两种情况下的多重共线性差异
    print("\n5. 多重共线性差异:")
    for var in ['pcdi', 'dei', 'theil', 'pgdp']:
        vif_with = vif_data[vif_data['变量'] == var]['VIF值'].iloc[0]
        vif_without = vif_data_no_urban[vif_data_no_urban['变量'] == var]['VIF值'].iloc[0]
        diff = vif_with - vif_without
        print(f"{var}: 包含urban时VIF={vif_with:.2f}, 不包含urban时VIF={vif_without:.2f}, 差异={diff:.2f}")

if __name__ == "__main__":
    urban_analysis()
