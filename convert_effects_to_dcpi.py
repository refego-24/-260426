import pandas as pd

# 定义文件路径
input_file = r"e:\2-苗苗的事\100_论文\101_可视化论文写作\251205我的初稿\印媒会议论文\地图显示\processed_data\combined_effects_by_province_year.csv"
output_file = input_file

# 已知的pcdi标准差
pcdi_std = 12523.44

# 读取数据
print("正在读取数据文件...")
df = pd.read_csv(input_file)
print(f"数据读取成功，形状: {df.shape}")
print(f"数据列名: {list(df.columns)}")

# 计算dcpi的直接效应值
df['dcpi_direct_effect'] = df['direct_effect'] * pcdi_std

# 计算dcpi的总溢出效应值
df['dcpi_total_spillover_effect'] = df['total_spillover_effect'] * pcdi_std

# 保存结果
print("正在保存计算结果...")
df.to_csv(output_file, index=False, encoding='utf-8-sig')
print(f"计算结果已保存至: {output_file}")

# 显示前几行数据
print("\n计算结果预览:")
print(df.head())

# 显示基本统计信息
print("\n基本统计信息:")
print(df[['dcpi_direct_effect', 'dcpi_total_spillover_effect']].describe())
