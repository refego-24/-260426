import pandas as pd
import numpy as np

# 文件路径
excel_file = r"e:\2-苗苗的事\100_论文\101_可视化论文写作\251205我的初稿\印媒会议论文\地图显示\dei_overflow_matrix_python_260328.xlsx"
output_csv = r"e:\2-苗苗的事\100_论文\101_可视化论文写作\251205我的初稿\印媒会议论文\地图显示\processed_data\dei_overflow_heatmap.csv"

# 读取Excel文件
df = pd.read_excel(excel_file)

# 设置第一列为索引（目标省份）
df = df.set_index('Unnamed: 0')

# 获取省份列表
# 列名代表源省份(source_province)
source_provinces = df.columns.tolist()
# 索引代表目标省份(target_province)
target_provinces = df.index.tolist()

print(f"源省份(列): {source_provinces}")
print(f"目标省份(行): {target_provinces}")

# 创建热力图数据
heatmap_data = []
for source_province in source_provinces:
    for target_province in target_provinces:
        value = df.loc[target_province, source_province]
        
        # 处理可能的空值或异常数据
        if pd.isna(value):
            value = 0.0
        elif not isinstance(value, (int, float)):
            try:
                value = float(value)
            except:
                value = 0.0
        
        heatmap_data.append({
            'source_province': source_province,
            'target_province': target_province,
            'value': value
        })

# 转换为DataFrame并保存为CSV
heatmap_df = pd.DataFrame(heatmap_data)
heatmap_df.to_csv(output_csv, index=False, encoding='utf-8-sig')

print(f"\n热力图数据已保存到: {output_csv}")
print(f"数据行数: {len(heatmap_df)}")
print(f"源省份数量: {len(source_provinces)}")
print(f"目标省份数量: {len(target_provinces)}")
print(f"预期数据行数: {len(source_provinces) * len(target_provinces)}")