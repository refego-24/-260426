import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import networkx as nx
import plotly.graph_objects as go
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib
import warnings

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

# 忽略警告
warnings.filterwarnings('ignore')

# 设置高质量输出
matplotlib.rcParams['figure.dpi'] = 300
matplotlib.rcParams['savefig.dpi'] = 300

class SpilloverVisualization:
    def __init__(self):
        self.region_names = ["北京", "天津", "河北", "山西", "内蒙古", "辽宁", "吉林", "黑龙江", 
                          "上海", "江苏", "浙江", "安徽", "福建", "江西", "山东", "河南", 
                          "湖北", "湖南", "广东", "广西", "海南", "重庆", "四川", "贵州", 
                          "云南", "西藏", "陕西", "甘肃", "青海", "宁夏", "新疆"]
    
    def load_data(self):
        """加载溢出效应数据"""
        try:
            # 加载年度溢出效应数据
            annual_data = pd.read_excel('dei_agg_overflow_annual_data_python_260328.xlsx', 
                                      sheet_name='Annual Spillover Effects')
            
            # 加载溢出效应矩阵
            spillover_matrix = pd.read_excel('dei_overflow_matrix_python_260328.xlsx', 
                                           sheet_name='Spillover Matrix', index_col=0)
            
            # 加载效应分解结果
            effect_decomposition = pd.read_excel('SDM_effect_decomposition_python_260328.xlsx',
                                              sheet_name='Effect Decomposition')
            
            return annual_data, spillover_matrix, effect_decomposition
            
        except Exception as e:
            print(f"数据加载失败: {e}")
            return None, None, None
    
    def plot_time_series(self, annual_data, output_path):
        """生成时间序列折线图"""
        plt.figure(figsize=(12, 8))
        
        # 计算整体年度溢出效应趋势
        yearly_avg = annual_data.groupby('year')['dei_overflow'].mean()
        
        # 计算主要省份的年度溢出效应趋势（选择前5个）
        top_sources = annual_data.groupby('source_province')['dei_overflow'].mean().sort_values(ascending=False).head(5).index
        
        plt.plot(yearly_avg.index, yearly_avg.values, linewidth=3, color='#1f77b4', label='全国平均')
        
        colors = ['#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b']
        for i, province in enumerate(top_sources):
            province_data = annual_data[annual_data['source_province'] == province]
            yearly_trend = province_data.groupby('year')['dei_overflow'].mean()
            plt.plot(yearly_trend.index, yearly_trend.values, linewidth=2, color=colors[i], label=province)
        
        plt.title('数字经济年度溢出效应趋势（2011-2022）', fontsize=16, fontweight='bold')
        plt.xlabel('年份', fontsize=12)
        plt.ylabel('溢出效应值', fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.legend(fontsize=10)
        plt.tight_layout()
        
        plt.savefig(output_path, format='pdf', dpi=300, bbox_inches='tight')
        plt.close()
        print(f"时间序列折线图已保存至: {output_path}")
    
    def plot_heatmap(self, spillover_matrix, output_path):
        """生成溢出效应热力图"""
        plt.figure(figsize=(16, 14))
        
        # 选择主要省份（前15个）
        row_sums = spillover_matrix.sum(axis=1).sort_values(ascending=False).head(15).index
        col_sums = spillover_matrix.sum(axis=0).sort_values(ascending=False).head(15).index
        
        selected_regions = list(set(row_sums) | set(col_sums))[:15]
        matrix_subset = spillover_matrix.loc[selected_regions, selected_regions]
        
        mask = np.triu(np.ones_like(matrix_subset, dtype=bool))
        sns.heatmap(matrix_subset, cmap='RdYlBu_r', annot=False, mask=mask, 
                   xticklabels=selected_regions, yticklabels=selected_regions,
                   cbar_kws={'label': '溢出效应强度'})
        
        plt.title('数字经济溢出效应矩阵热力图', fontsize=16, fontweight='bold')
        plt.xlabel('接收省份', fontsize=12)
        plt.ylabel('溢出省份', fontsize=12)
        plt.tight_layout()
        
        plt.savefig(output_path, format='pdf', dpi=300, bbox_inches='tight')
        plt.close()
        print(f"热力图已保存至: {output_path}")
    
    def plot_network_graph(self, spillover_matrix, output_path):
        """生成网络关系图"""
        G = nx.DiGraph()
        
        # 添加节点
        for province in self.region_names:
            G.add_node(province)
        
        # 添加边（只添加大于阈值的边）
        threshold = spillover_matrix.stack().quantile(0.75)  # 只保留前25%的溢出关系
        for i in range(len(self.region_names)):
            for j in range(len(self.region_names)):
                if i != j:
                    weight = spillover_matrix.iloc[i, j]
                    if weight > threshold:
                        G.add_edge(self.region_names[i], self.region_names[j], weight=weight)
        
        plt.figure(figsize=(16, 14))
        
        # 使用spring布局
        pos = nx.spring_layout(G, k=0.15, iterations=20)
        
        # 节点大小反映溢出总强度
        node_sizes = [spillover_matrix.loc[node].sum() * 1000 for node in G.nodes()]
        
        # 边的粗细反映溢出强度
        edges = G.edges(data=True)
        edge_weights = [d['weight'] * 100 for (u, v, d) in edges]
        
        # 绘制网络
        nx.draw_networkx_nodes(G, pos, node_size=node_sizes, node_color='#1f77b4', alpha=0.8)
        nx.draw_networkx_edges(G, pos, width=edge_weights, alpha=0.6, edge_color='#ff7f0e', arrows=True)
        nx.draw_networkx_labels(G, pos, font_size=8, font_family='SimHei')
        
        plt.title('数字经济溢出效应网络关系图', fontsize=16, fontweight='bold')
        plt.axis('off')
        plt.tight_layout()
        
        plt.savefig(output_path, format='pdf', dpi=300, bbox_inches='tight')
        plt.close()
        print(f"网络关系图已保存至: {output_path}")
    
    def plot_stacked_bar(self, annual_data, output_path):
        """生成堆叠柱状图"""
        # 选择主要省份（前5个）
        top_sources = annual_data.groupby('source_province')['dei_overflow'].mean().sort_values(ascending=False).head(5).index
        
        # 按年度和省份分组计算平均溢出效应
        pivot_data = annual_data[annual_data['source_province'].isin(top_sources)]
        pivot_data = pivot_data.pivot_table(values='dei_overflow', index='year', columns='source_province')
        
        plt.figure(figsize=(14, 10))
        
        years = pivot_data.index
        provinces = pivot_data.columns
        bottom = np.zeros(len(years))
        
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
        
        for i, province in enumerate(provinces):
            values = pivot_data[province].fillna(0)
            plt.bar(years, values, bottom=bottom, color=colors[i], label=province)
            bottom += values
        
        plt.title('主要省份年度溢出效应堆叠图', fontsize=16, fontweight='bold')
        plt.xlabel('年份', fontsize=12)
        plt.ylabel('溢出效应值', fontsize=12)
        plt.legend(fontsize=10)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        plt.savefig(output_path, format='pdf', dpi=300, bbox_inches='tight')
        plt.close()
        print(f"堆叠柱状图已保存至: {output_path}")
    
    def plot_radar_chart(self, effect_decomposition, output_path):
        """生成雷达图"""
        plt.figure(figsize=(12, 10))
        
        # 提取效应数据
        variables = effect_decomposition['explanatory_variable']
        direct_effects = effect_decomposition['direct_effect']
        indirect_effects = effect_decomposition['indirect_effect']
        
        # 雷达图角度
        N = len(variables)
        angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
        angles += angles[:1]
        
        # 数据处理
        direct_values = direct_effects.tolist()
        indirect_values = indirect_effects.tolist()
        direct_values += direct_values[:1]
        indirect_values += indirect_values[:1]
        
        ax = plt.subplot(111, polar=True)
        
        # 绘制雷达图
        ax.plot(angles, direct_values, linewidth=2, linestyle='solid', label='直接效应')
        ax.fill(angles, direct_values, 'b', alpha=0.1)
        
        ax.plot(angles, indirect_values, linewidth=2, linestyle='solid', label='间接效应')
        ax.fill(angles, indirect_values, 'r', alpha=0.1)
        
        # 设置角度标签
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(variables, fontsize=10)
        
        plt.title('各变量效应分解雷达图', fontsize=16, fontweight='bold')
        plt.legend(fontsize=10)
        plt.tight_layout()
        
        plt.savefig(output_path, format='pdf', dpi=300, bbox_inches='tight')
        plt.close()
        print(f"雷达图已保存至: {output_path}")
    
    def plot_bubble_chart(self, annual_data, output_path):
        """生成气泡图"""
        # 按省份分组计算统计量
        province_stats = annual_data.groupby('source_province').agg({
            'dei_overflow': ['mean', 'std'],
            'source_dei': 'mean',
            'target_agg': 'mean'
        }).round(6)
        
        province_stats.columns = ['avg_overflow', 'sd_overflow', 'avg_dei', 'avg_agg']
        
        plt.figure(figsize=(12, 10))
        
        # 气泡图
        sc = plt.scatter(province_stats['avg_dei'], province_stats['avg_agg'],
                       s=province_stats['avg_overflow'] * 10000,
                       c=province_stats['sd_overflow'],
                       cmap='RdYlBu_r', alpha=0.7)
        
        # 添加省份标签
        for i, province in enumerate(province_stats.index):
            plt.annotate(province, 
                        (province_stats['avg_dei'].iloc[i], province_stats['avg_agg'].iloc[i]),
                        fontsize=8)
        
        plt.colorbar(sc, label='溢出效应标准差')
        plt.title('数字经济溢出效应气泡图', fontsize=16, fontweight='bold')
        plt.xlabel('平均数字经济指数', fontsize=12)
        plt.ylabel('平均人口聚集程度', fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        plt.savefig(output_path, format='pdf', dpi=300, bbox_inches='tight')
        plt.close()
        print(f"气泡图已保存至: {output_path}")
    
    def create_all_visualizations(self):
        """创建所有可视化图表"""
        print("=== 开始生成溢出效应可视化图表 ===")
        
        # 加载数据
        annual_data, spillover_matrix, effect_decomposition = self.load_data()
        if annual_data is None:
            print("数据加载失败，退出程序")
            return
        
        # 创建输出目录（如果不存在）
        import os
        output_dir = 'visualizations'
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # 生成各种图表
        self.plot_time_series(annual_data, f'{output_dir}/time_series.pdf')
        self.plot_heatmap(spillover_matrix, f'{output_dir}/heatmap.pdf')
        self.plot_network_graph(spillover_matrix, f'{output_dir}/network_graph.pdf')
        self.plot_stacked_bar(annual_data, f'{output_dir}/stacked_bar.pdf')
        self.plot_radar_chart(effect_decomposition, f'{output_dir}/radar_chart.pdf')
        self.plot_bubble_chart(annual_data, f'{output_dir}/bubble_chart.pdf')
        
        print("=== 所有可视化图表生成完成 ===")
        print(f"图表已保存至: {output_dir}/")

if __name__ == "__main__":
    visualizer = SpilloverVisualization()
    visualizer.create_all_visualizations()
