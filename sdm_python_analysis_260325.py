"""
空间杜宾模型(SDM)效应分解与溢出效应计算Python程序
基于Stata回归结果进行后续计算
"""

import pandas as pd
import numpy as np
import scipy.linalg as la
import os

def load_regression_results(file_path):
    """加载Stata回归系数结果"""
    try:
        df = pd.read_excel(file_path)
        print("成功加载回归系数文件")
        print(f"数据形状: {df.shape}")
        print("变量列表:")
        print(df['variable_name'].tolist())
        return df
    except Exception as e:
        print(f"加载回归系数文件失败: {e}")
        return None

def load_weight_matrix(file_path):
    """加载空间权重矩阵"""
    try:
        # 尝试读取权重矩阵文件
        if file_path.endswith('.csv'):
            w_df = pd.read_csv(file_path, index_col=None)
        else:
            w_df = pd.read_excel(file_path, index_col=None)
        
        # 转换为numpy矩阵
        w_matrix = w_df.values
        print(f"权重矩阵形状: {w_matrix.shape}")
        return w_matrix
    except Exception as e:
        print(f"加载权重矩阵失败: {e}")
        return None

def extract_coefficients(df):
    """从回归结果中提取系数"""
    coefficients = {}
    
    for index, row in df.iterrows():
        var_name = row['variable_name']
        coefficients[var_name] = {
            'coef': row['coefficient'],
            'se': row['std_error'],
            't_value': row['t_value'],
            'p_value': row['p_value']
        }
    
    return coefficients

def calculate_effect_decomposition(coefficients, w_matrix):
    """计算LeSage-Pace效应分解"""
    
    # 提取空间自回归系数rho（应该是W_pcdi，即被解释变量的空间滞后项）
    rho = coefficients.get('W_pcdi', {}).get('coef', 0)
    print(f"空间自回归系数 rho (W_pcdi) = {rho}")
    
    # 验证rho的取值范围
    if abs(rho) >= 1:
        print(f"警告：rho值 {rho} 超出稳定范围(-1, 1)")
    
    # 定义解释变量列表：核心解释变量dei + 控制变量theil、agg、is、inv、gov
    main_vars = ['dei', 'theil', 'agg', 'is', 'inv', 'gov']
    
    # 提取β系数（解释变量本身）
    beta_coefs = {}
    for var in main_vars:
        beta_coefs[var] = coefficients.get(var, {}).get('coef', 0)
    
    # 提取θ系数（解释变量的空间滞后项）
    theta_coefs = {}
    for var in main_vars:
        theta_coefs[var] = coefficients.get(f'W_{var}', {}).get('coef', 0)
    
    # 计算空间乘数矩阵 (I - ρW)^(-1)
    n = w_matrix.shape[0]
    I = np.eye(n)
    A = I - rho * w_matrix
    
    try:
        # 检查矩阵条件数
        cond_num = np.linalg.cond(A)
        if cond_num > 1e6:
            print(f"警告：矩阵条件数 {cond_num} 过大，可能存在数值不稳定")
        
        S = la.inv(A)  # 空间乘数矩阵
        print("空间乘数矩阵计算成功")
    except np.linalg.LinAlgError as e:
        print(f"矩阵求逆失败: {e}")
        return None
    
    # 计算效应分解
    results = []
    
    for var in main_vars:
        beta = beta_coefs[var]
        theta = theta_coefs[var]
        
        # 直接效应：S × (βI + θW) 的对角线平均值
        direct_temp = S @ (beta * I + theta * w_matrix)
        direct_effect = np.mean(np.diag(direct_temp))
        
        # 总效应：所有元素平均值
        total_temp = S * (beta + theta)
        total_effect = np.mean(total_temp)
        
        # 间接效应 = 总效应 - 直接效应
        indirect_effect = total_effect - direct_effect
        
        results.append({
            'explanatory_variable': var,
            'direct_effect': direct_effect,
            'indirect_effect': indirect_effect,
            'total_effect': total_effect
        })
        
        print(f"变量 {var}: 直接效应 = {direct_effect:.6f}, 间接效应 = {indirect_effect:.6f}, 总效应 = {total_effect:.6f}")
    
    return results, S, rho, beta_coefs, theta_coefs

def calculate_spillover_effects(S, w_matrix, beta_coefs, theta_coefs, original_data_path):
    """计算溢出效应矩阵"""
    
    # 提取数字经济系数
    beta_dei = beta_coefs.get('dei', 0)
    theta_dei = theta_coefs.get('dei', 0)
    
    print(f"数字经济系数: beta_dei = {beta_dei}, theta_dei = {theta_dei}")
    
    # 计算溢出效应矩阵：S × (W × β + θ)
    W_beta_dei = beta_dei * w_matrix
    W_beta_plus_theta_dei = W_beta_dei + theta_dei * np.eye(w_matrix.shape[0])
    spillover_matrix = S @ W_beta_plus_theta_dei
    
    print("溢出效应矩阵计算完成")
    print(f"溢出效应矩阵形状: {spillover_matrix.shape}")
    
    return spillover_matrix

def load_original_data(file_path):
    """加载原始数据"""
    try:
        df = pd.read_excel(file_path)
        print(f"原始数据加载成功，形状: {df.shape}")
        return df
    except Exception as e:
        print(f"加载原始数据失败: {e}")
        return None

def calculate_annual_spillover_effects(S, w_matrix, beta_dei, theta_dei, original_df, region_names):
    """计算年度溢出效应数据 - 修复版"""
    
    # 获取唯一年份
    years = sorted(original_df['year'].unique())
    print(f"可计算的年份: {years}")
    
    # 创建单位矩阵
    n = len(region_names)
    I = np.eye(n)
    
    results = []
    
    for year in years:
        print(f"处理年份: {year}")
        
        # 筛选当前年份数据
        year_data = original_df[original_df['year'] == year]
        
        # 按地区顺序提取数字经济值
        dei_values = []
        agg_values = []
        
        for region in region_names:
            region_data = year_data[year_data['province'] == region]
            if len(region_data) > 0:
                dei_values.append(region_data['dei'].iloc[0])
                agg_values.append(region_data['agg'].iloc[0])
            else:
                dei_values.append(0)
                agg_values.append(0)
        
        dei_values = np.array(dei_values)
        
        # 正确的溢出效应矩阵计算
        # spillover_matrix = S × (W × β + θ × I) × dei_values
        spillover_effect_matrix = S @ (beta_dei * w_matrix + theta_dei * I) @ np.diag(dei_values)
        
        print(f"溢出效应矩阵形状: {spillover_effect_matrix.shape}")  # 应该是(31,31)
        
        # 生成年度溢出效应数据
        for i, source_region in enumerate(region_names):
            for j, target_region in enumerate(region_names):
                # if i != j:  # 跳过对角线元素
                    results.append({
                        'source_province': source_region,
                        'target_province': target_region,
                        'year': year,
                        'dei_overflow': spillover_effect_matrix[i, j],
                        'source_dei': dei_values[i],
                        'target_agg': agg_values[j]
                    })
    
    return pd.DataFrame(results)

def save_results(effect_results, spillover_matrix, annual_spillover_df, region_names):
    """保存计算结果"""
    
    try:
        # 保存效应分解结果
        effect_df = pd.DataFrame(effect_results)
        effect_df.to_excel('SDM_effect_decomposition_python_260328.xlsx', 
                          sheet_name='Effect Decomposition', index=False)
        print("效应分解结果已保存成功")
        
        # 保存溢出效应矩阵
        spillover_df = pd.DataFrame(spillover_matrix, 
                                   index=region_names, 
                                   columns=region_names)
        spillover_df.to_excel('dei_overflow_matrix_python_260328.xlsx', 
                             sheet_name='Spillover Matrix')
        print("溢出效应矩阵已保存成功")
        
        # 保存年度溢出效应数据
        annual_spillover_df.to_excel('dei_agg_overflow_annual_data_python_260328.xlsx',
                                    sheet_name='Annual Spillover Effects', index=False)
        print("年度溢出效应数据已保存成功")
        
        # 保存汇总统计
        summary_by_source = annual_spillover_df.groupby('source_province').agg({
            'dei_overflow': ['mean', 'std', 'count']
        }).round(6)
        summary_by_source.columns = ['avg_overflow', 'sd_overflow', 'obs_count']
        summary_by_source.to_excel('dei_agg_overflow_summary_python_260328.xlsx',
                                  sheet_name='Summary by Source')
        print("汇总统计已保存成功")
        
        return True
        
    except PermissionError as e:
        print(f"文件保存权限错误: {e}")
        return False
    except Exception as e:
        print(f"文件保存失败: {e}")
        return False

def main():
    """主函数"""
    print("=== Python空间杜宾模型效应分解与溢出效应计算 ===")
    
    try:
        # 文件路径
        regression_file = "SDM_regression_coefficients_python_260325_new_vars.xlsx"
        weight_file = "weight_nested_matrix.csv"
        original_data_file = "251228data.xlsx"
        
        # 地区名称（与权重矩阵一致）
        region_names = ["北京", "天津", "河北", "山西", "内蒙古", "辽宁", "吉林", "黑龙江", 
                       "上海", "江苏", "浙江", "安徽", "福建", "江西", "山东", "河南", 
                       "湖北", "湖南", "广东", "广西", "海南", "重庆", "四川", "贵州", 
                       "云南", "西藏", "陕西", "甘肃", "青海", "宁夏", "新疆"]
        
        # 1. 加载回归结果
        regression_df = load_regression_results(regression_file)
        if regression_df is None:
            raise ValueError("无法加载回归系数文件")
        
        # 2. 加载权重矩阵
        w_matrix = load_weight_matrix(weight_file)
        if w_matrix is None:
            raise ValueError("无法加载权重矩阵")
        
        # 3. 提取系数
        coefficients = extract_coefficients(regression_df)
        
        # 4. 计算效应分解
        result = calculate_effect_decomposition(coefficients, w_matrix)
        if result is None:
            raise ValueError("效应分解计算失败")
        effect_results, S, rho, beta_coefs, theta_coefs = result
        
        # 5. 计算溢出效应矩阵
        spillover_matrix = calculate_spillover_effects(S, w_matrix, beta_coefs, theta_coefs, original_data_file)
        
        # 6. 加载原始数据
        original_df = load_original_data(original_data_file)
        if original_df is None:
            raise ValueError("无法加载原始数据")
        
        # 7. 计算年度溢出效应
        beta_dei = beta_coefs.get('dei', 0)
        theta_dei = theta_coefs.get('dei', 0)
        annual_spillover_df = calculate_annual_spillover_effects(S, w_matrix, beta_dei, theta_dei, original_df, region_names)
        
        # 8. 保存结果
        success = save_results(effect_results, spillover_matrix, annual_spillover_df, region_names)
        if not success:
            raise ValueError("结果保存失败")
        
        # 9. 输出关键发现
        print("\n=== 关键发现 ===")
        print("1. 效应分解结果显示各变量的直接、间接和总效应")
        print("2. 溢出效应矩阵展示了数字经济对其他省份的影响")
        print("3. 年度溢出效应数据可用于趋势分析")
        
        # 计算总体统计
        avg_spillover = annual_spillover_df['dei_overflow'].mean()
        print(f"总体平均溢出效应: {avg_spillover:.6f}")
        
        # 识别主要溢出省份
        top_source = annual_spillover_df.groupby('source_province')['dei_overflow'].mean().idxmax()
        top_effect = annual_spillover_df.groupby('source_province')['dei_overflow'].mean().max()
        print(f"主要溢出省份: {top_source} (平均溢出效应: {top_effect:.6f})")
        
        print("\n=== 计算完成 ===")
        
    except Exception as e:
        print(f"程序执行出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()