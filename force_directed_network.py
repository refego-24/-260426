import pandas as pd
import numpy as np
import plotly.graph_objects as go
import networkx as nx

class ForceDirectedNetwork:
    def __init__(self):
        self.region_names = ["北京", "天津", "河北", "山西", "内蒙古", "辽宁", "吉林", "黑龙江", 
                          "上海", "江苏", "浙江", "安徽", "福建", "江西", "山东", "河南", 
                          "湖北", "湖南", "广东", "广西", "海南", "重庆", "四川", "贵州", 
                          "云南", "西藏", "陕西", "甘肃", "青海", "宁夏", "新疆"]
    
    def load_data(self):
        """加载数据"""
        try:
            # 加载溢出效应矩阵
            spillover_matrix = pd.read_excel('dei_overflow_matrix_python_260328.xlsx', 
                                           sheet_name='Spillover Matrix', index_col=0)
            
            # 加载原始数据获取数字经济值
            original_df = pd.read_excel('251228data.xlsx')
            
            # 计算各省份平均数字经济值
            avg_dei = original_df.groupby('province')['dei'].mean()
            
            return spillover_matrix, avg_dei
            
        except Exception as e:
            print(f"数据加载失败: {e}")
            return None, None
    
    def create_force_directed_graph(self, spillover_matrix, avg_dei):
        """创建力导向图"""
        # 创建网络
        G = nx.DiGraph()
        
        # 添加节点
        for province in self.region_names:
            if province in avg_dei.index:
                G.add_node(province, avg_dei=avg_dei[province])
        
        # 找出每个省份溢出强度最强的5个关联省份
        for source in self.region_names:
            if source in spillover_matrix.index:
                # 获取该省份对其他省份的溢出值
                spillover_values = spillover_matrix.loc[source]
                
                # 排除自身
                spillover_values = spillover_values.drop(source, errors='ignore')
                
                # 选择前5个最强关联
                top_targets = spillover_values.sort_values(ascending=False).head(5)
                
                for target, weight in top_targets.items():
                    if weight > 0:
                        G.add_edge(source, target, weight=weight)
        
        # 准备节点数据
        nodes = []
        node_sizes = []
        node_texts = []
        node_colors = []
        
        for node in G.nodes():
            dei_value = G.nodes[node]['avg_dei']
            nodes.append(node)
            # 节点大小与数字经济值成比例（放大10000倍）
            node_sizes.append(dei_value * 10000)
            # 节点悬停文本
            node_texts.append(f"{node}<br>平均数字经济值: {dei_value:.4f}")
            # 节点颜色根据数字经济值（蓝色到红色）
            node_colors.append(dei_value)
        
        # 准备边数据
        edges_x = []
        edges_y = []
        edge_weights = []
        edge_texts = []
        edge_colors = []
        
        for edge in G.edges(data=True):
            edges_x.extend([None])
            edges_y.extend([None])
            edge_weights.append(edge[2]['weight'])
            edge_texts.append(f"{edge[0]} → {edge[1]}<br>溢出强度: {edge[2]['weight']:.6f}")
            edge_colors.append(edge[2]['weight'])
        
        # 使用networkx的力导向布局
        pos = nx.spring_layout(G, k=0.15, iterations=50)
        
        # 准备节点位置数据
        node_x = []
        node_y = []
        
        for node in nodes:
            if node in pos:
                node_x.append(pos[node][0])
                node_y.append(pos[node][1])
        
        # 创建力导向图
        fig = go.Figure()
        
        # 添加边
        fig.add_trace(go.Scatter(
            x=[], y=[],
            line=dict(width=0.5, color='#888'),
            hoverinfo='text',
            mode='lines',
            name='溢出关系'
        ))
        
        # 添加节点
        fig.add_trace(go.Scatter(
            x=node_x, y=node_y,
            mode='markers',
            hoverinfo='text',
            marker=dict(
                showscale=True,
                colorscale='YlOrRd',
                size=node_sizes,
                color=node_colors,
                colorbar=dict(
                    thickness=15,
                    title='数字经济值',
                    xanchor='left',
                    titleside='right'
                ),
                line=dict(width=2, color='black')
            ),
            text=node_texts,
            name='省份'
        ))
        
        # 更新边数据
        edge_traces = []
        for edge in G.edges(data=True):
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_traces.append(go.Scatter(
                x=[x0, x1, None],
                y=[y0, y1, None],
                line=dict(width=edge[2]['weight'] * 50, color=f'rgba(136, 136, 136, {edge[2]["weight"] * 5})'),
                hoverinfo='text',
                text=f"{edge[0]} → {edge[1]}<br>溢出强度: {edge[2]['weight']:.6f}",
                mode='lines'
            ))
        
        # 添加所有边
        for trace in edge_traces:
            fig.add_trace(trace)
        
        # 更新布局
        fig.update_layout(
            title='中国数字经济溢出效应力导向图（各省份最强5个关联）',
            titlefont_size=16,
            showlegend=False,
            hovermode='closest',
            margin=dict(b=20, l=5, r=5, t=40),
            annotations=[dict(
                text="数据来源：空间杜宾模型溢出效应分析",
                showarrow=False,
                xref="paper", yref="paper",
                x=0.005, y=-0.002
            )],
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
        )
        
        return fig
    
    def save_visualization(self):
        """保存可视化结果"""
        print("=== 开始生成力导向图 ===")
        
        # 加载数据
        spillover_matrix, avg_dei = self.load_data()
        if spillover_matrix is None:
            print("数据加载失败，退出程序")
            return
        
        # 创建力导向图
        fig = self.create_force_directed_graph(spillover_matrix, avg_dei)
        
        # 保存为HTML文件
        import os
        output_dir = 'visualizations'
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        output_path = f'{output_dir}/force_directed_network.html'
        fig.write_html(output_path)
        
        print(f"力导向图已保存至: {output_path}")
        print("=== 力导向图生成完成 ===")

if __name__ == "__main__":
    visualizer = ForceDirectedNetwork()
    visualizer.save_visualization()
