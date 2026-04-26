import pandas as pd
import numpy as np

class SpilloverDataProcessor:
    def __init__(self):
        self.input_file = 'dei_agg_overflow_annual_data_python_260328.xlsx'
        self.output_dir = 'processed_data'
    
    def load_data(self):
        """加载溢出效应数据"""
        try:
            df = pd.read_excel(self.input_file, sheet_name='Annual Spillover Effects')
            print(f"成功加载数据，形状: {df.shape}")
            print(f"数据字段: {list(df.columns)}")
            return df
        except Exception as e:
            print(f"数据加载失败: {e}")
            return None
    
    def calculate_direct_effects(self, df):
        """计算直接影响（本地效应）"""
        # 筛选本地效应：源省份等于目标省份
        direct_effects = df[df['source_province'] == df['target_province']].copy()
        
        # 重命名并选择需要的列
        direct_effects = direct_effects[['source_province', 'year', 'dei_overflow']].copy()
        direct_effects = direct_effects.rename(columns={
            'source_province': 'province',
            'dei_overflow': 'direct_effect'
        })
        
        print(f"直接影响数据形状: {direct_effects.shape}")
        return direct_effects
    
    def calculate_total_spillover(self, df):
        """计算总外溢作用"""
        # 筛选外溢效应：源省份不等于目标省份
        spillover_effects = df[df['source_province'] != df['target_province']].copy()
        
        # 按源省份和年份分组，计算总外溢作用
        total_spillover = spillover_effects.groupby(['source_province', 'year'])['dei_overflow'].sum().reset_index()
        
        # 重命名列
        total_spillover = total_spillover.rename(columns={
            'source_province': 'province',
            'dei_overflow': 'total_spillover_effect'
        })
        
        print(f"总外溢作用数据形状: {total_spillover.shape}")
        return total_spillover
    
    def get_province_order(self):
        """获取按id_var排序的省份顺序"""
        try:
            # 读取原始数据文件获取省份顺序
            original_df = pd.read_csv('251228data.csv')
            
            # 获取唯一的省份及其id_var
            province_id = original_df[['id_var', 'province']].drop_duplicates()
            
            # 按id_var排序
            province_id = province_id.sort_values('id_var')
            
            # 返回按id_var排序的省份列表
            province_order = province_id['province'].tolist()
            
            print(f"省份顺序（按id_var）: {province_order}")
            return province_order
            
        except Exception as e:
            print(f"获取省份顺序失败: {e}")
            return None
    
    def merge_results(self, direct_effects, total_spillover):
        """合并直接影响和总外溢作用"""
        # 合并两个数据框
        merged_data = pd.merge(
            direct_effects,
            total_spillover,
            on=['province', 'year'],
            how='outer'
        )
        
        # 获取按id_var排序的省份顺序
        province_order = self.get_province_order()
        
        if province_order:
            # 创建省份的分类数据类型，按照指定顺序排序
            merged_data['province'] = pd.Categorical(
                merged_data['province'],
                categories=province_order,
                ordered=True
            )
        
        # 按省份（按id_var顺序）和年份排序
        merged_data = merged_data.sort_values(['province', 'year']).reset_index(drop=True)
        
        print(f"合并后数据形状: {merged_data.shape}")
        return merged_data
    
    def export_results(self, merged_data):
        """导出CSV格式文件"""
        import os
        
        # 创建输出目录
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        
        # 导出直接影响数据
        direct_effects_path = f"{self.output_dir}/direct_effects_by_province_year.csv"
        merged_data[['province', 'year', 'direct_effect']].to_csv(direct_effects_path, index=False, encoding='utf-8-sig')
        print(f"直接影响数据已导出至: {direct_effects_path}")
        
        # 导出总外溢作用数据
        spillover_path = f"{self.output_dir}/total_spillover_by_province_year.csv"
        merged_data[['province', 'year', 'total_spillover_effect']].to_csv(spillover_path, index=False, encoding='utf-8-sig')
        print(f"总外溢作用数据已导出至: {spillover_path}")
        
        # 导出合并数据
        merged_path = f"{self.output_dir}/combined_effects_by_province_year.csv"
        merged_data.to_csv(merged_path, index=False, encoding='utf-8-sig')
        print(f"合并数据已导出至: {merged_path}")
    
    def process_data(self):
        """处理数据并导出结果"""
        print("=== 开始处理溢出效应数据 ===")
        
        # 1. 加载数据
        df = self.load_data()
        if df is None:
            print("数据加载失败，退出程序")
            return
        
        # 2. 计算直接影响
        direct_effects = self.calculate_direct_effects(df)
        
        # 3. 计算总外溢作用
        total_spillover = self.calculate_total_spillover(df)
        
        # 4. 合并结果
        merged_data = self.merge_results(direct_effects, total_spillover)
        
        # 5. 导出结果
        self.export_results(merged_data)
        
        print("=== 数据处理完成 ===")
        
        # 显示前几行数据
        print("\n数据预览:")
        print(merged_data.head())
        
        # 显示统计信息
        print("\n统计信息:")
        print(f"直接影响统计:")
        print(direct_effects['direct_effect'].describe())
        print(f"\n总外溢作用统计:")
        print(total_spillover['total_spillover_effect'].describe())

if __name__ == "__main__":
    processor = SpilloverDataProcessor()
    processor.process_data()
