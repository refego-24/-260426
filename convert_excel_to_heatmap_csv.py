import pandas as pd

# 文件路径
excel_file = r"e:\2-苗苗的事\100_论文\101_可视化论文写作\251205我的初稿\印媒会议论文\地图显示\dei_overflow_matrix_python_260328.xlsx"
output_csv = r"e:\2-苗苗的事\100_论文\101_可视化论文写作\251205我的初稿\印媒会议论文\地图显示\processed_data\dei_overflow_heatmap.csv"

# 读取Excel文件
df = pd.read_excel(excel_file)

# 设置第一列为索引（源省份）
df = df.set_index('Unnamed: 0')

# 获取省份列表
provinces = df.index.tolist()

# 创建热力图数据
heatmap_data = []
for source_province in provinces:
    for target_province in provinces:
        value = df.loc[source_province, target_province]
        heatmap_data.append({
            'source_province': source_province,
            'target_province': target_province,
            'value': value
        })

# 转换为DataFrame并保存为CSV
heatmap_df = pd.DataFrame(heatmap_data)
heatmap_df.to_csv(output_csv, index=False, encoding='utf-8-sig')

print(f"热力图数据已保存到: {output_csv}")
print(f"数据行数: {len(heatmap_df)}")