#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查CDE数据库结构
"""

import sqlite3
import pandas as pd

def check_database_structure(db_path):
    """检查数据库结构和数据"""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 获取所有表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print("数据库中的表:")
        for table in tables:
            print(f"  - {table[0]}")
        
        # 检查每个表的结构和数据
        for table_name, in tables:
            print(f"\n=== 表: {table_name} ===")
            
            # 获取表结构
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            print("表结构:")
            for col in columns:
                print(f"  {col[1]} ({col[2]})")
            
            # 获取前5行数据
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 5")
            rows = cursor.fetchall()
            print("\n前5行数据:")
            for i, row in enumerate(rows):p://127.0.0.1:8000
                print(f"  第{i+1}行: {row}")
            
            # 获取总行数
            cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            total_rows = cursor.fetchone()[0]
            print(f"总行数: {total_rows}")
        
        conn.close()
        
    except Exception as e:
        print(f"检查数据库失败: {e}")

def check_specific_data(db_path):
    """检查特定数据，特别是阿莫西林相关数据"""
    try:
        conn = sqlite3.connect(db_path)
        
        # 检查registrations表中是否有阿莫西林相关数据
        query = """
        SELECT * FROM registrations 
        WHERE variety_name LIKE '%阿莫西林%' OR 
              company_name LIKE '%阿莫西林%'
        LIMIT 10
        """
        
        df = pd.read_sql_query(query, conn)
        print("\n=== 阿莫西林相关数据 ===")
        print(f"找到 {len(df)} 条相关记录")
        if len(df) > 0:
            print("列名:", df.columns.tolist())
            print("数据示例:")
            for i, row in df.iterrows():
                print(f"  记录{i+1}: {dict(row)}")
        
        # 检查表的所有列名，了解数据结构
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(registrations)")
        columns = cursor.fetchall()
        print("\n=== registrations表完整结构 ===")
        for col in columns:
            print(f"  {col[1]} ({col[2]})")
        
        conn.close()
        
    except Exception as e:
        print(f"检查特定数据失败: {e}")

if __name__ == "__main__":
    db_path = "d:\\youliaotest\\data\\youliao_main.db"
    print("开始检查CDE数据库结构...")
    check_database_structure(db_path)
    check_specific_data(db_path)