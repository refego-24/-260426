import pandas as pd

# 文件路径
excel_file = r"e:\2-苗苗的事\100_论文\101_可视化论文写作\251205我的初稿\印媒会议论文\地图显示\dei_overflow_matrix_python_260328.xlsx"
csv_file = r"e:\2-苗苗的事\100_论文\101_可视化论文写作\251205我的初稿\印媒会议论文\地图显示\processed_data\dei_overflow_heatmap.csv"

# 读取Excel文件
df_excel = pd.read_excel(excel_file)
df_excel = df_excel.set_index('Unnamed: 0')

# 读取CSV文件
df_csv = pd.read_csv(csv_file)

print("Excel数据形状:", df_excel.shape)
print("CSV数据行数:", len(df_csv))

# 验证几个关键数据点（列=源省份，行=目标省份）
test_cases = [
    ('北京', '北京'),   # 北京列，北京行
    ('北京', '天津'),   # 北京列，天津行
    ('天津', '北京'),   # 天津列，北京行
    ('上海', '广东')    # 上海列，广东行
]

print("\n数据验证（列=源省份，行=目标省份）:")
for source, target in test_cases:
    # 从Excel获取值：列=源省份，行=目标省份
    excel_value = df_excel.loc[target, source]
    
    # 从CSV获取值
    csv_row = df_csv[(df_csv['source_province'] == source) & (df_csv['target_province'] == target)]
    csv_value = csv_row['value'].iloc[0] if not csv_row.empty else None
    
    print(f"源省份={source}（列）→ 目标省份={target}（行）:")
    print(f"  Excel值: {excel_value}")
    print(f"  CSV值: {csv_value}")
    print(f"  是否相等: {abs(excel_value - csv_value) < 1e-10}")
    print()

# 检查所有省份是否都被正确转换
excel_columns = df_excel.columns.tolist()
excel_index = df_excel.index.tolist()
csv_sources = df_csv['source_province'].unique().tolist()
csv_targets = df_csv['target_province'].unique().tolist()

print("省份完整性验证:")
print(f"Excel中列数(源省份): {len(excel_columns)}")
print(f"Excel中行数(目标省份): {len(excel_index)}")
print(f"CSV中源省份数量: {len(csv_sources)}")
print(f"CSV中目标省份数量: {len(csv_targets)}")
print(f"源省份集合是否匹配: {set(excel_columns) == set(csv_sources)}")
print(f"目标省份集合是否匹配: {set(excel_index) == set(csv_targets)}")