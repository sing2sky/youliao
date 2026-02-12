from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta, date
from dateutil.relativedelta import relativedelta
import sqlite3
from collections import defaultdict


class DashboardService:
    """
    仪表盘服务类，提供KPI统计和穿透搜索功能
    """
    
    def __init__(self):
        import os
        # 使用绝对路径连接数据库
        # 从 dashboard_service.py 到项目根目录需要向上三层
        # dashboard_service.py → services → app → backend → 项目根目录
        current_dir = os.path.abspath(__file__)
        # 向上三层：services → app → backend
        backend_dir = os.path.dirname(os.path.dirname(os.path.dirname(current_dir)))
        # 项目根目录是 backend_dir 的父目录
        project_root = os.path.dirname(backend_dir)
        self.db_path = os.path.join(project_root, 'data', 'youliao_main.db')
    
    def get_db_connection(self):
        """
        获取数据库连接
        """
        return sqlite3.connect(self.db_path)
    
    def get_kpi_summary(self) -> Dict[str, Any]:
        """
        统计本月的“本月新增”和“本月转A”两个指标
        
        Returns:
            Dict[str, Any]: 包含本月KPI数据的结果
        """
        today = date.today()
        
        # 计算本月的开始和结束日期
        current_month_start = date(today.year, today.month, 1)
        current_month_end = (current_month_start + relativedelta(months=1)) - timedelta(days=1)
        
        # 计算本月KPI数据
        current_month_data = self._calculate_kpi_for_period(current_month_start, current_month_end)
        
        return {
            'current_month': {
                'period': f'{current_month_start} ~ {current_month_end}',
                'data': current_month_data
            }
        }
    
    def _calculate_kpi_for_period(self, start_date: date, end_date: date) -> Dict[str, int]:
        """
        计算指定时间段内的KPI数据
        
        Args:
            start_date: 开始日期
            end_date: 结束日期
        
        Returns:
            Dict[str, int]: KPI统计数据
        """
        conn = self.get_db_connection()
        cursor = conn.cursor()
        
        try:
            # 统计新增品种（首次出现日期在指定时间段内）
            cursor.execute('''
                SELECT COUNT(*) FROM registrations 
                WHERE first_seen_date BETWEEN ? AND ?
            ''', (start_date, end_date))
            new = cursor.fetchone()[0]
            
            # 统计转A品种（从非A状态转为A状态的记录）
            # 使用子查询实现真正的状态流转监测
            cursor.execute('''
                SELECT COUNT(DISTINCT registration_number) FROM (
                    SELECT 
                        registration_number,
                        review_result as current_status,
                        (SELECT review_result FROM registration_history rh2
                         WHERE rh2.registration_number = rh1.registration_number
                         AND rh2.version_snapshot < rh1.version_snapshot
                         ORDER BY rh2.version_snapshot DESC
                         LIMIT 1) as previous_status,
                        update_date
                    FROM registration_history rh1
                    WHERE 
                        change_type = 'UPDATED'
                        AND review_result = 'A'
                        AND update_date BETWEEN ? AND ?
                    GROUP BY registration_number, recorded_at
                    HAVING COUNT(*) = 1
                )
                WHERE 
                    current_status = 'A'
                    AND previous_status = 'I'
            ''', (start_date, end_date))
            transfer_a = cursor.fetchone()[0]
            
            return {
                'new': new,
                'transfer_a': transfer_a
            }
        finally:
            conn.close()
    
    def search_penetration(self, query: str) -> Dict[str, Any]:
        """
        实现双向穿透搜索
        
        Args:
            query: 查询字符串
        
        Returns:
            Dict[str, Any]: 包含搜索结果的字典
        """
        conn = self.get_db_connection()
        cursor = conn.cursor()
        
        try:
            result = {
                'type': '',  # 'variety' 或 'company'
                'companies': [],  # 品种搜厂家时返回
                'varieties': []  # 厂家搜品种时返回
            }
            
            # 1. 先尝试匹配品种名
            cursor.execute('''
                SELECT DISTINCT 
                    r.variety_name,
                    r.company_name,
                    r.company_address,
                    r.review_result
                FROM registrations r
                WHERE r.variety_name LIKE ?
                LIMIT 20
            ''', (f'%{query}%',))
            
            variety_results = cursor.fetchall()
            
            if variety_results:
                # 品种名匹配成功，返回关联的厂家列表
                result['type'] = 'variety'
                
                # 去重并整理厂家信息
                companies_set = set()
                companies_list = []
                
                for row in variety_results:
                    company_key = (row[1], row[2])  # 厂家名和地址作为唯一标识
                    if company_key not in companies_set:
                        companies_set.add(company_key)
                        companies_list.append({
                            'name': row[1],
                            'location': row[2],
                            'status': self._map_review_result(row[3])['status_label']
                        })
                
                result['companies'] = companies_list
            else:
                # 2. 尝试匹配厂家名
                cursor.execute('''
                    SELECT 
                        r.registration_number,
                        r.variety_name,
                        r.review_result,
                        r.update_date
                    FROM registrations r
                    WHERE r.company_name LIKE ?
                    LIMIT 20
                ''', (f'%{query}%',))
                
                company_results = cursor.fetchall()
                
                if company_results:
                    # 厂家名匹配成功，返回该厂家名下的所有生产品种列表
                    result['type'] = 'company'
                    result['varieties'] = [
                        {
                            'name': row[1],
                            'registration_number': row[0],
                            'status': self._map_review_result(row[2])['status_label'],
                            'update_date': row[3]
                        }
                        for row in company_results
                    ]
            
            return result
        finally:
            conn.close()
    
    def _map_review_result(self, review_result: Optional[str]) -> Dict[str, str]:
        """
        为review_result字段添加语义化标签
        
        Args:
            review_result: 审批结果
        
        Returns:
            Dict[str, str]: 包含语义化标签的字典
        """
        mapping = {
            'A': {
                'status_label': '已获批',
                'status_color': 'gold'
            },
            'I': {
                'status_label': '审批中',
                'status_color': 'blue'
            },
            'N': {
                'status_label': '未通过',
                'status_color': 'red'
            },
            None: {
                'status_label': '未知',
                'status_color': 'gray'
            }
        }
        
        return mapping.get(review_result, mapping[None])
    
    def get_variety_intelligence(self, name: str) -> Dict[str, Any]:
        """
        获取品种深度穿透分析数据
        
        Args:
            name: 品种名称
        
        Returns:
            Dict[str, Any]: 包含品种深度分析数据的字典
        """
        conn = self.get_db_connection()
        cursor = conn.cursor()
        
        try:
            result = {
                'variety_name': name,
                'status_distribution': {},  # A/I状态比例
                'source_distribution': {},  # 境内与境外占比
                'time_distribution': {},  # 时间分布数据
                'related_companies': []  # 关联厂家明细
            }
            
            # 1. 统计该品种的 A/I 状态比例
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
                if row[0]:
                    result['status_distribution'][row[0]] = row[1]
            
            # 2. 统计境内与境外的登记人占比
            cursor.execute('''
                SELECT 
                    CASE 
                        WHEN company_address LIKE '%境外%' OR company_address LIKE '%进口%' OR company_address LIKE '%foreign%' OR company_address LIKE '%import%'
                        THEN '境外'
                        ELSE '境内'
                    END as source,
                    COUNT(*) as count
                FROM registrations r
                WHERE r.variety_name LIKE ?
                GROUP BY source
            ''', (f'%{name}%',))
            
            source_results = cursor.fetchall()
            for row in source_results:
                result['source_distribution'][row[0]] = row[1]
            
            # 3. 按月/年聚合申报数量，生成时间分布数据
            cursor.execute('''
                SELECT 
                    strftime('%Y-%m', first_seen_date) as month,
                    COUNT(*) as count
                FROM registrations r
                WHERE r.variety_name LIKE ? AND first_seen_date IS NOT NULL
                GROUP BY month
                ORDER BY month
            ''', (f'%{name}%',))
            
            time_results = cursor.fetchall()
            for row in time_results:
                result['time_distribution'][row[0]] = row[1]
            
            # 4. 获取关联的厂家明细列表
            cursor.execute('''
                SELECT DISTINCT 
                    r.company_name,
                    r.company_address,
                    r.review_result,
                    r.registration_number,
                    r.update_date
                FROM registrations r
                WHERE r.variety_name LIKE ?
                LIMIT 20
            ''', (f'%{name}%',))
            
            company_results = cursor.fetchall()
            for row in company_results:
                result['related_companies'].append({
                    'name': row[0],
                    'location': row[1],
                    'status': self._map_review_result(row[2])['status_label'],
                    'registration_number': row[3],
                    'update_date': row[4]
                })
            
            return result
        finally:
            conn.close()
