"""
双固定效应空间杜宾模型回归 - Python实现
实现与t1.do相同的功能
"""

import pandas as pd
import numpy as np
import statsmodels.api as sm
from statsmodels.regression.linear_model import OLS
from statsmodels.tools.tools import add_constant
import warnings
warnings.filterwarnings('ignore')

def load_and_prepare_data():
    """加载数据并进行预处理"""
    print("=== 1. 环境准备与数据导入 ===")
    
    # 1.1 导入Excel面板数据
    df = pd.read_excel("251228data.xlsx")
    
    # 删除缺失值
    required_cols = ['province', 'year', 'pcdi', 'dei', 'theil', 'agg', 'is', 'inv', 'gov']
    df = df.dropna(subset=required_cols)
    
    print(f"数据形状: {df.shape}")
    print(f"年份范围: {df['year'].min()} - {df['year'].max()}")
    print(f"省份数量: {df['province'].nunique()}")
    
    return df

def load_weight_matrix():
    """加载并标准化空间权重矩阵"""
    print("\n=== 2. 空间权重矩阵处理 ===")
    
    # 2.1 导入CSV格式的嵌套权重矩阵
    weight_df = pd.read_csv("weight_nested_matrix.csv")
    
    # 提取数值部分（跳过第一列，假设第一列是地区名称）
    if weight_df.columns[0] == 'Unnamed: 0':
        # 如果第一列是索引，则从第二列开始
        w_matrix = weight_df.iloc[:, 1:].values
    else:
        # 否则从第一列开始
        w_matrix = weight_df.values
    
    # 确保矩阵是31x31
    n_regions = 31
    if w_matrix.shape != (n_regions, n_regions):
        # 如果矩阵大小不对，尝试截取或调整
        w_matrix = w_matrix[:n_regions, :n_regions]
    
    # 2.2 手动实现行标准化
    w_norm = np.zeros_like(w_matrix)
    for i in range(n_regions):
        row_sum = np.sum(w_matrix[i, :])
        if row_sum > 0:
            w_norm[i, :] = w_matrix[i, :] / row_sum
    
    # 设置行列名
    region_names = ["北京", "天津", "河北", "山西", "内蒙古", "辽宁", "吉林", "黑龙江", 
                   "上海", "江苏", "浙江", "安徽", "福建", "江西", "山东", "河南", 
                   "湖北", "湖南", "广东", "广西", "海南", "重庆", "四川", "贵州", 
                   "云南", "西藏", "陕西", "甘肃", "青海", "宁夏", "新疆"]
    
    print(f"权重矩阵形状: {w_norm.shape}")
    print(f"行标准化检查 - 每行和应为1: {np.sum(w_norm, axis=1)[:5]}")
    
    return w_norm, region_names

def standardize_variables(df):
    """变量Z-score标准化"""
    print("\n=== 3. 变量标准化 ===")
    
    vars_to_standardize = ['pcdi', 'dei', 'theil', 'agg', 'is', 'inv', 'gov']
    
    print("标准化前统计量:")
    print(df[vars_to_standardize].describe())
    
    # Z-score标准化
    for var in vars_to_standardize:
        mean_val = df[var].mean()
        std_val = df[var].std()
        df[f'{var}_std'] = (df[var] - mean_val) / std_val
    
    # 替换原始变量
    for var in vars_to_standardize:
        df[var] = df[f'{var}_std']
        df.drop(f'{var}_std', axis=1, inplace=True)
    
    # 数据检验：验证标准化是否正确
    print("\n标准化后统计量:")
    print(df[vars_to_standardize].describe())
    
    # 验证均值是否接近0，标准差是否接近1
    print("\n标准化验证:")
    for var in vars_to_standardize:
        mean_after = df[var].mean()
        std_after = df[var].std()
        print(f"{var}: 均值={mean_after:.6f}, 标准差={std_after:.6f}")
    
    return df

def calculate_spatial_lags(df, w_norm, region_names):
    """计算空间滞后变量"""
    print("\n=== 4. 计算空间滞后变量 ===")
    
    # 确保地区顺序与权重矩阵一致
    df_sorted = df.copy()
    
    # 创建地区编码映射
    region_mapping = {name: idx for idx, name in enumerate(region_names)}
    df_sorted['region_idx'] = df_sorted['province'].map(region_mapping)
    
    # 按年份和地区排序
    df_sorted = df_sorted.sort_values(['year', 'region_idx'])
    
    # 定义变量列表
    vars_list = ['pcdi', 'dei', 'theil', 'agg', 'is', 'inv', 'gov']
    
    # 计算空间滞后
    for year in df_sorted['year'].unique():
        print(f"正在处理年份: {year}")
        
        year_data = df_sorted[df_sorted['year'] == year]
        
        # 确保地区顺序正确
        year_data = year_data.sort_values('region_idx')
        
        # 计算每个变量的空间滞后
        for var in vars_list:
            var_values = year_data[var].values.reshape(-1, 1)
            w_var_values = w_norm @ var_values
            
            # 将结果保存回数据
            for idx, region_idx in enumerate(year_data['region_idx']):
                mask = (df_sorted['year'] == year) & (df_sorted['region_idx'] == region_idx)
                df_sorted.loc[mask, f'W_{var}'] = w_var_values[idx, 0]
    
    # 检查空间滞后变量
    print("空间滞后变量统计量:")
    w_vars = [f'W_{var}' for var in vars_list]
    print(df_sorted[w_vars].describe())
    
    return df_sorted

def spatial_durbin_regression(df):
    """执行空间杜宾模型回归"""
    print("\n=== 5. 空间杜宾模型回归 ===")
    
    # 定义解释变量：主解释变量dei + 控制变量theil、agg、is、inv、gov
    # 注意：inv和gov不添加空间滞后项，其他变量包含空间滞后项
    main_vars_with_lag = ['dei', 'theil', 'agg', 'is']  # 需要空间滞后的变量
    main_vars_no_lag = ['inv', 'gov']  # 不需要空间滞后的变量
    
    # 空间滞后变量（仅对需要空间滞后的变量）
    w_main_vars = [f'W_{var}' for var in main_vars_with_lag]
    
    # 被解释变量
    y = df['pcdi']
    
    # 空间杜宾模型变量列表
    X_vars = ['W_pcdi'] + main_vars_with_lag + main_vars_no_lag + w_main_vars
    
    # 添加个体和年份固定效应
    X = df[X_vars].copy()
    
    # 添加个体固定效应（省份虚拟变量）
    province_dummies = pd.get_dummies(df['province'], prefix='province', drop_first=True)
    X = pd.concat([X, province_dummies], axis=1)
    
    # 添加年份固定效应
    year_dummies = pd.get_dummies(df['year'], prefix='year', drop_first=True)
    X = pd.concat([X, year_dummies], axis=1)
    
    # 添加常数项
    X = add_constant(X)
    
    print(f"回归模型变量数量: {X.shape[1]}")
    print(f"样本数量: {X.shape[0]}")
    
    # 执行OLS回归（使用稳健标准误）
    model = OLS(y, X)
    results = model.fit(cov_type='HC3')  # 使用稳健标准误
    
    print("\n回归结果:")
    print(results.summary())
    
    return results, X_vars

def export_results(results, X_vars):
    """导出回归结果到Excel"""
    print("\n=== 6. 结果导出 ===")
    
    # 构建结果表
    results_data = []
    
    # 添加所有变量（包括常数项）
    all_vars = X_vars + ['_const']
    
    for var in all_vars:
        if var == '_const':
            coef_name = 'const'
            coef_value = results.params.get('const', 0)
            std_err = results.bse.get('const', 0)
        else:
            coef_name = var
            coef_value = results.params.get(var, 0)
            std_err = results.bse.get(var, 0)
        
        t_value = coef_value / std_err if std_err != 0 else 0
        
        # 计算p值（近似计算）
        if std_err != 0:
            from scipy import stats
            p_value = 2 * (1 - stats.t.cdf(abs(t_value), results.df_resid))
        else:
            p_value = 1.0
        
        results_data.append({
            'variable_name': coef_name,
            'coefficient': coef_value,
            'std_error': std_err,
            't_value': t_value,
            'p_value': p_value
        })
    
    # 创建DataFrame并导出
    results_df = pd.DataFrame(results_data)
    filename = "SDM_regression_coefficients_python_260325_new_vars.xlsx"
    results_df.to_excel(filename, index=False)
    
    print(f"结果已保存到: {filename}")
    print("\n主要系数结果:")
    print(results_df.head(15))  # 显示前15个变量
    
    return results_df

def main():
    """主函数"""
    try:
        # 1. 加载数据
        df = load_and_prepare_data()
        
        # 2. 加载权重矩阵
        w_norm, region_names = load_weight_matrix()
        
        # 3. 变量标准化
        df = standardize_variables(df)
        
        # 4. 计算空间滞后变量
        df_sdm = calculate_spatial_lags(df, w_norm, region_names)
        
        # 5. 执行回归
        results, X_vars = spatial_durbin_regression(df_sdm)
        
        # 6. 导出结果
        results_df = export_results(results, X_vars)
        
        print("\n=== 程序执行完成 ===")
        
        return results, results_df
        
    except Exception as e:
        print(f"程序执行出错: {e}")
        import traceback
        traceback.print_exc()
        return None, None

if __name__ == "__main__":
    main()