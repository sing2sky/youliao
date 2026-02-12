from typing import Dict, List, Any, Optional
import sqlite3
import re
import time
from collections import defaultdict


class VarietyService:
    """
    品种深度穿透分析服务类
    """
    
    def __init__(self):
        import os
        # 使用绝对路径连接数据库
        current_dir = os.path.abspath(__file__)
        backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
        project_root = os.path.dirname(backend_dir)
        self.db_path = os.path.join(project_root, 'data', 'youliao_main.db')
        
        # 缓存字典，格式: {品种名: (缓存时间, 数据)}
        self.cache = {}
        # 热门品种列表
        self.hot_varieties = ['司美格鲁肽', '富马酸伏诺拉生', '盐酸二甲双胍', '阿莫西林', '布洛芬']
        # 缓存过期时间（24小时，单位：秒）
        self.cache_expiry = 24 * 60 * 60
    
    def get_db_connection(self):
        """
        获取数据库连接
        """
        return sqlite3.connect(self.db_path)
    
    def get_variety_analysis(self, name: str) -> Dict[str, Any]:
        """
        获取品种深度分析数据
        
        Args:
            name: 品种名称
        
        Returns:
            Dict[str, Any]: 包含品种深度分析数据的字典
        """
        # 检查缓存
        if name in self.cache:
            cached_time, cached_data = self.cache[name]
            if time.time() - cached_time < self.cache_expiry:
                return cached_data
        
        conn = self.get_db_connection()
        cursor = conn.cursor()
        
        try:
            result = {
                'variety_name': name,
                'status_distribution': {},  # A/I状态统计
                'source_distribution': {},  # 进口/国产比例
                'yearly_distribution': {},  # 按年聚合统计
                'related_records': []  # 关联记录列表
            }
            
            # 1. 逻辑 A (状态)：统计该品种下 review_result 为 'A' 和 'I' 的总数
            cursor.execute('''
                SELECT 
                    review_result,
                    COUNT(*) as count
                FROM registrations r
                WHERE r.variety_name LIKE ?
                GROUP BY review_result
            ''', (f'%{name}%',))
            
            status_results = cursor.fetchall()
            for row in status_results:
                if row[0] in ['A', 'I']:
                    result['status_distribution'][row[0]] = row[1]
            
            # 2. 逻辑 B (血统)：统计进口/国产比例
            cursor.execute('''
                SELECT 
                    company_name,
                    COUNT(*) as count
                FROM registrations r
                WHERE r.variety_name LIKE ?
                GROUP BY company_name
            ''', (f'%{name}%',))
            
            source_results = cursor.fetchall()
            domestic_count = 0
            foreign_count = 0
            
            for row in source_results:
                company_name = row[0] if row[0] else ''
                count = row[1]
                
                # 判断是否为进口企业
                is_foreign = False
                
                # 检查企业名称是否包含特定关键词
                foreign_keywords = ['进口', 'foreign', 'import', '国际', 'global', '海外', '境外']
                for keyword in foreign_keywords:
                    if keyword in company_name.lower():
                        is_foreign = True
                        break
                
                # 检查企业名称是否不包含"公司"（简单判断，实际可能需要更复杂的逻辑）
                if '公司' not in company_name and company_name:
                    is_foreign = True
                
                if is_foreign:
                    foreign_count += count
                else:
                    domestic_count += count
            
            if domestic_count > 0:
                result['source_distribution']['domestic'] = domestic_count
            if foreign_count > 0:
                result['source_distribution']['foreign'] = foreign_count
            
            # 3. 逻辑 C (年份)：按年聚合统计申报数量
            cursor.execute('''
                SELECT 
                    strftime('%Y', first_seen_date) as year,
                    COUNT(*) as count
                FROM registrations r
                WHERE r.variety_name LIKE ? AND first_seen_date IS NOT NULL
                GROUP BY year
            ''', (f'%{name}%',))
            
            year_results = cursor.fetchall()
            yearly_counts = defaultdict(int)
            
            for row in year_results:
                year = row[0]
                count = row[1]
                if year:
                    yearly_counts[year] = count
            
            # 按年份排序
            sorted_years = sorted(yearly_counts.keys())
            for year in sorted_years:
                result['yearly_distribution'][year] = yearly_counts[year]
            
            # 4. 获取关联记录列表（用于底部列表显示）
            cursor.execute('''
                SELECT 
                    registration_number,
                    company_name,
                    review_result,
                    first_seen_date
                FROM registrations r
                WHERE r.variety_name LIKE ?
                LIMIT 50
            ''', (f'%{name}%',))
            
            record_results = cursor.fetchall()
            for row in record_results:
                result['related_records'].append({
                    'registration_number': row[0],
                    'enterprise': row[1],
                    'status': row[2],
                    'date': row[3]
                })
            
            # 缓存热门品种的结果
            if name in self.hot_varieties:
                self.cache[name] = (time.time(), result)
            
            return result
        finally:
            conn.close()
    
    def clear_cache(self):
        """
        清除缓存
        """
        self.cache.clear()
    
    def get_hot_varieties(self) -> List[str]:
        """
        获取热门品种列表
        
        Returns:
            List[str]: 热门品种列表
        """
        return self.hot_varieties
