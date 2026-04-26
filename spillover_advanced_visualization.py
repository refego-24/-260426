import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import json

class AdvancedSpilloverVisualization:
    def __init__(self):
        self.region_names = ["北京", "天津", "河北", "山西", "内蒙古", "辽宁", "吉林", "黑龙江", 
                          "上海", "江苏", "浙江", "安徽", "福建", "江西", "山东", "河南", 
                          "湖北", "湖南", "广东", "广西", "海南", "重庆", "四川", "贵州", 
                          "云南", "西藏", "陕西", "甘肃", "青海", "宁夏", "新疆"]
    
    def load_data(self):
        """加载溢出效应数据"""
        try:
            annual_data = pd.read_excel('dei_agg_overflow_annual_data_python_260328.xlsx', 
                                      sheet_name='Annual Spillover Effects')
            spillover_matrix = pd.read_excel('dei_overflow_matrix_python_260328.xlsx', 
                                           sheet_name='Spillover Matrix', index_col=0)
            
            return annual_data, spillover_matrix
            
        except Exception as e:
            print(f"数据加载失败: {e}")
            return None, None
    
    def load_china_geojson(self):
        """加载中国省份GeoJSON数据"""
        # 这里使用在线GeoJSON数据
        geojson_url = "https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json"
        
        # 为了离线使用，这里提供一个简化版本的省份映射
        province_mapping = {
            "北京": "北京市", "天津": "天津市", "河北": "河北省", "山西": "山西省", "内蒙古": "内蒙古自治区",
            "辽宁": "辽宁省", "吉林": "吉林省", "黑龙江": "黑龙江省", "上海": "上海市", "江苏": "江苏省",
            "浙江": "浙江省", "安徽": "安徽省", "福建": "福建省", "江西": "江西省", "山东": "山东省",
            "河南": "河南省", "湖北": "湖北省", "湖南": "湖南省", "广东": "广东省", "广西": "广西壮族自治区",
            "海南": "海南省", "重庆": "重庆市", "四川": "四川省", "贵州": "贵州省", "云南": "云南省",
            "西藏": "西藏自治区", "陕西": "陕西省", "甘肃": "甘肃省", "青海": "青海省", "宁夏": "宁夏回族自治区",
            "新疆": "新疆维吾尔自治区"
        }
        
        return province_mapping
    
    def create_dynamic_map(self, annual_data, output_path):
        """创建动态变化地图"""
        province_mapping = self.load_china_geojson()
        
        # 计算各省份年度溢出效应总和
        province_yearly_spillover = annual_data.groupby(['source_province', 'year'])['dei_overflow'].sum().reset_index()
        
        # 添加省份全称
        province_yearly_spillover['province_full'] = province_yearly_spillover['source_province'].map(province_mapping)
        
        # 创建动态地图
        fig = px.choropleth(
            province_yearly_spillover,
            locations='province_full',
            locationmode='geojson-id',
            geojson="https://geo.datav.aliyun.com/areas_v3/bound/100000_full.json",
            color='dei_overflow',
            hover_name='source_province',
            hover_data={'dei_overflow': ':,.6f', 'year': True},
            animation_frame='year',
            color_continuous_scale='RdYlBu_r',
            title='中国数字经济溢出效应空间分布（2011-2022）',
            labels={'dei_overflow': '溢出效应值'}
        )
        
        fig.update_layout(
            title={'text': '中国数字经济溢出效应空间分布（2011-2022）', 'font': {'size': 20}},
            geo={
                'scope': 'asia',
                'center': {'lat': 35, 'lon': 105},
                'projection': {'type': 'mercator'},
                'showcountries': False,
                'showcoastlines': False,
                'showland': True,
                'landcolor': 'rgb(243, 243, 243)',
                'subunitcolor': 'rgb(255, 255, 255)',
                'countrycolor': 'rgb(255, 255, 255)'
            }
        )
        
        fig.write_html(output_path)
        print(f"动态变化地图已保存至: {output_path}")
    
    def create_sankey_diagram(self, spillover_matrix, output_path):
        """创建桑基图"""
        # 选择主要省份（前10个）
        top_provinces = spillover_matrix.sum(axis=1).sort_values(ascending=False).head(10).index
        
        # 创建节点列表
        nodes = list(top_provinces)
        node_indices = {province: i for i, province in enumerate(nodes)}
        
        # 创建边数据
        links = []
        for source in top_provinces:
            for target in top_provinces:
                if source != target:
                    value = spillover_matrix.loc[source, target]
                    if value > 0:
                        links.append({
                            'source': node_indices[source],
                            'target': node_indices[target],
                            'value': value
                        })
        
        # 创建桑基图
        fig = go.Figure(data=[go.Sankey(
            node=dict(
                pad=15,
                thickness=20,
                line=dict(color="black", width=0.5),
                label=nodes,
                color="#1f77b4"
            ),
            link=dict(
                source=[link['source'] for link in links],
                target=[link['target'] for link in links],
                value=[link['value'] for link in links],
                color="rgba(31, 119, 180, 0.5)"
            )
        )])
        
        fig.update_layout(
            title_text="数字经济溢出效应桑基图",
            font_size=12,
            width=1200,
            height=800
        )
        
        fig.write_html(output_path)
        print(f"桑基图已保存至: {output_path}")
    
    def create_all_advanced_visualizations(self):
        """创建所有高级可视化图表"""
        print("=== 开始生成高级可视化图表 ===")
        
        # 加载数据
        annual_data, spillover_matrix = self.load_data()
        if annual_data is None:
            print("数据加载失败，退出程序")
            return
        
        # 创建输出目录（如果不存在）
        import os
        output_dir = 'visualizations'
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # 生成高级图表
        self.create_dynamic_map(annual_data, f'{output_dir}/dynamic_map.html')
        self.create_sankey_diagram(spillover_matrix, f'{output_dir}/sankey_diagram.html')
        
        print("=== 所有高级可视化图表生成完成 ===")
        print(f"图表已保存至: {output_dir}/")

if __name__ == "__main__":
    advanced_visualizer = AdvancedSpilloverVisualization()
    advanced_visualizer.create_all_advanced_visualizations()
