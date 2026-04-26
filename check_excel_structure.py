import pandas as pd

# 文件路径
excel_file = r"e:\2-苗苗的事\100_论文\101_可视化论文写作\251205我的初稿\印媒会议论文\地图显示\dei_overflow_matrix_python_260328.xlsx"

# 读取Excel文件
df = pd.read_excel(excel_file)

# 打印基本信息
print("数据形状:", df.shape)
print("\n列名:", df.columns.tolist())
print("\n数据类型:")
print(df.dtypes)
print("\n前几行数据:")
print(df.head())
print("\n数据统计信息:")
print(df.describe())