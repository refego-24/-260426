import csv

# 读取矩阵格式的CSV文件
with open('dei_overflow_matrix_python_260328.csv', 'r', encoding='gbk') as f:
    reader = csv.reader(f)
    lines = list(reader)

# 提取省份列表（第一行的列名）
provinces = lines[0][1:]  # 跳过第一个空值

# 创建三列格式的数据
triple_data = []
for i, row in enumerate(lines[1:]):
    source_province = row[0]
    for j, value in enumerate(row[1:]):
        target_province = provinces[j]
        triple_data.append([source_province, target_province, value])

# 写入新的CSV文件
with open('dei_overflow_matrix_triple.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow(['source_province', 'target_province', 'value'])
    writer.writerows(triple_data)

print("转换完成！新文件：dei_overflow_matrix_triple.csv")
