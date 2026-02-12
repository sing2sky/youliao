import pandas as pd
import os
from datetime import datetime

# 将Excel文件转换为CSV文件
def excel_to_csv(excel_file, output_dir='history_snapshots'):
    """
    将Excel文件转换为CSV文件
    
    Args:
        excel_file: Excel文件路径
        output_dir: 输出CSV文件的目录
    
    Returns:
        csv_file: 生成的CSV文件路径
    """
    try:
        # 读取Excel文件
        df = pd.read_excel(excel_file)
        
        # 提取文件名（不含扩展名）
        base_name = os.path.basename(excel_file)
        name_without_ext = os.path.splitext(base_name)[0]
        
        # 生成CSV文件名
        csv_file = os.path.join(output_dir, f"{name_without_ext}.csv")
        
        # 保存为CSV文件
        df.to_csv(csv_file, index=False, encoding='utf-8-sig')
        
        print(f"✅ 成功将 {excel_file} 转换为 {csv_file}")
        print(f"转换后的数据行数: {len(df)}")
        
        return csv_file
        
    except Exception as e:
        print(f"❌ 转换失败: {e}")
        return None

# 批量转换Excel文件
def batch_convert_excel_files(excel_files):
    """
    批量转换Excel文件为CSV文件
    
    Args:
        excel_files: Excel文件路径列表
    
    Returns:
        csv_files: 生成的CSV文件路径列表
    """
    csv_files = []
    
    for excel_file in excel_files:
        csv_file = excel_to_csv(excel_file)
        if csv_file:
            csv_files.append(csv_file)
    
    return csv_files

# 主函数
def main():
    # 获取最新的后羿采集器Excel文件
    history_dir = 'history_snapshots'
    excel_files = [f for f in os.listdir(history_dir) if f.endswith('.xlsx') and '后羿采集器' in f]
    
    if not excel_files:
        print("❌ 没有找到后羿采集器Excel文件")
        return
    
    # 按修改时间排序，获取最新的文件
    excel_files.sort(key=lambda x: os.path.getmtime(os.path.join(history_dir, x)), reverse=True)
    latest_excel_file = os.path.join(history_dir, excel_files[0])
    
    print(f"最新的后羿采集器Excel文件: {latest_excel_file}")
    
    # 转换为CSV文件
    csv_file = excel_to_csv(latest_excel_file)
    
    if csv_file:
        # 调用智能导入程序导入数据
        print("\n--- 开始导入数据 ---")
        import subprocess
        result = subprocess.run(['python', 'intelligent_import.py', csv_file], capture_output=True, text=True)
        
        print("导入结果:")
        print(result.stdout)
        if result.stderr:
            print("错误输出:")
            print(result.stderr)

if __name__ == "__main__":
    main()