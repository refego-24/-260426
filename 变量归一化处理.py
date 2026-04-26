# 读取251228data.csv文件,对dei、theil、pcdi、urban、agg、inRD、pgdp变量进行归一化处理
import pandas as pd
df = pd.read_csv('251228data.csv')
df['dei'] = (df['dei'] - df['dei'].min()) / (df['dei'].max() - df['dei'].min())
df['theil'] = (df['theil'] - df['theil'].min()) / (df['theil'].max() - df['theil'].min())
df['pcdi'] = (df['pcdi'] - df['pcdi'].min()) / (df['pcdi'].max() - df['pcdi'].min())
df['urban'] = (df['urban'] - df['urban'].min()) / (df['urban'].max() - df['urban'].min())
df['agg'] = (df['agg'] - df['agg'].min()) / (df['agg'].max() - df['agg'].min())
df['inRD'] = (df['inRD'] - df['inRD'].min()) / (df['inRD'].max() - df['inRD'].min())
df['pgdp'] = (df['pgdp'] - df['pgdp'].min()) / (df['pgdp'].max() - df['pgdp'].min())
# 对归一化后的“theil"数据进行逆向处理
df['theil'] = 1-df['theil']

# 保存处理后的数据到新的CSV文件
df.to_csv('251228data_normalized.csv', index=False)
