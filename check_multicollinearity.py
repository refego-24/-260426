
import pandas as pd
import numpy as np
import statsmodels.api as sm
from statsmodels.regression.linear_model import OLS
from statsmodels.tools.tools import add_constant

def load_data():
    df = pd.read_excel("251228data.xlsx")
    required_cols = ['province', 'year', 'pcdi', 'dei', 'theil', 'urban', 'agg', 'inRD', 'pgdp']
    df = df.dropna(subset=required_cols)
    return df

def standardize_variables(df):
    vars_to_standardize = ['pcdi', 'dei', 'theil', 'urban', 'agg', 'inRD', 'pgdp']
    
    for var in vars_to_standardize:
        mean_val = df[var].mean()
        std_val = df[var].std()
        df[var] = (df[var] - mean_val) / std_val
    
    return df

def regression_without_pgdp(df):
    """不包含pgdp的回归"""
    print("=== 不包含pgdp的回归 ===")
    
    y = df['pcdi']
    X_vars = ['dei', 'theil', 'urban', 'agg', 'inRD']
    
    X = df[X_vars].copy()
    
    # 添加个体和年份固定效应
    province_dummies = pd.get_dummies(df['province'], prefix='province', drop_first=True)
    X = pd.concat([X, province_dummies], axis=1)
    
    year_dummies = pd.get_dummies(df['year'], prefix='year', drop_first=True)
    X = pd.concat([X, year_dummies], axis=1)
    
    X = add_constant(X)
    
    model = OLS(y, X)
    results = model.fit(cov_type='HC3')
    
    print("\n回归结果:")
    print(results.summary())
    
    print("\n主要变量系数:")
    main_coefs = {}
    for var in X_vars + ['const']:
        if var in results.params:
            main_coefs[var] = {
                'coef': results.params[var],
                'std_err': results.bse[var],
                'p_value': results.pvalues[var]
            }
    
    for var, values in main_coefs.items():
        print(f"{var}: coef={values['coef']:.4f}, p-value={values['p_value']:.4f}")

def regression_without_urban(df):
    """不包含urban的回归"""
    print("\n\n=== 不包含urban的回归 ===")
    
    y = df['pcdi']
    X_vars = ['dei', 'theil', 'agg', 'inRD', 'pgdp']
    
    X = df[X_vars].copy()
    
    # 添加个体和年份固定效应
    province_dummies = pd.get_dummies(df['province'], prefix='province', drop_first=True)
    X = pd.concat([X, province_dummies], axis=1)
    
    year_dummies = pd.get_dummies(df['year'], prefix='year', drop_first=True)
    X = pd.concat([X, year_dummies], axis=1)
    
    X = add_constant(X)
    
    model = OLS(y, X)
    results = model.fit(cov_type='HC3')
    
    print("\n回归结果:")
    print(results.summary())
    
    print("\n主要变量系数:")
    main_coefs = {}
    for var in X_vars + ['const']:
        if var in results.params:
            main_coefs[var] = {
                'coef': results.params[var],
                'std_err': results.bse[var],
                'p_value': results.pvalues[var]
            }
    
    for var, values in main_coefs.items():
        print(f"{var}: coef={values['coef']:.4f}, p-value={values['p_value']:.4f}")

if __name__ == "__main__":
    df = load_data()
    df = standardize_variables(df)
    regression_without_pgdp(df)
    regression_without_urban(df)
