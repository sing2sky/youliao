import os
import csv
from datetime import datetime

# 尝试使用不同的库读取Excel文件
def try_import_excel():
    """
    尝试导入不同的Excel库
    """
    try:
        import openpyxl
        return 'openpyxl'
    except ImportError:
        try:
            import xlrd
            return 'xlrd'
        except ImportError:
            return None

# 使用openpyxl读取Excel文件
def read_excel_with_openpyxl(excel_file):
    """
    使用openpyxl读取Excel文件
    
    Args:
        excel_file: Excel文件路径
    
    Returns:
        data: 读取的数据列表
    """
    from openpyxl import load_workbook
    
    try:
        wb = load_workbook(excel_file, data_only=True)
        ws = wb.active
        
        data = []
        headers = []
        
        # 读取表头
        for row in ws.iter_rows(min_row=1, max_row=1, values_only=True):
            headers = [str(cell).strip() if cell is not None else '' for cell in row]
        
        # 读取数据行
        for row in ws.iter_rows(min_row=2, values_only=True):
            row_data = {}
            for i, cell in enumerate(row):
                if i < len(headers):
                    if cell is None:
                        row_data[headers[i]] = ''
                    else:
                        row_data[headers[i]] = str(cell).strip()
            data.append(row_data)
        
        return headers, data
        
    except Exception as e:
        print(f"openpyxl读取失败: {e}")
        return None, None

# 使用xlrd读取Excel文件
def read_excel_with_xlrd(excel_file):
    """
    使用xlrd读取Excel文件
    
    Args:
        excel_file: Excel文件路径
    
    Returns:
        data: 读取的数据列表
    """
    import xlrd
    
    try:
        wb = xlrd.open_workbook(excel_file)
        ws = wb.sheet_by_index(0)
        
        data = []
        headers = []
        
        # 读取表头
        for col in range(ws.ncols):
            headers.append(str(ws.cell_value(0, col)).strip())
        
        # 读取数据行
        for row in range(1, ws.nrows):
            row_data = {}
            for col in range(ws.ncols):
                if col < len(headers):
                    cell_value = ws.cell_value(row, col)
                    if cell_value == '':
                        row_data[headers[col]] = ''
                    else:
                        row_data[headers[col]] = str(cell_value).strip()
            data.append(row_data)
        
        return headers, data
        
    except Exception as e:
        print(f"xlrd读取失败: {e}")
        return None, None

# 将Excel数据保存为CSV文件
def save_to_csv(headers, data, output_file):
    """
    将数据保存为CSV文件
    
    Args:
        headers: 表头列表
        data: 数据列表
        output_file: 输出CSV文件路径
    """
    try:
        with open(output_file, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerows(data)
        
        print(f"✅ 成功保存为 {output_file}")
        print(f"保存的数据行数: {len(data)}")
        return True
        
    except Exception as e:
        print(f"❌ 保存CSV失败: {e}")
        return False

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
    
    # 尝试读取Excel文件
    excel_lib = try_import_excel()
    
    if excel_lib == 'openpyxl':
        headers, data = read_excel_with_openpyxl(latest_excel_file)
    elif excel_lib == 'xlrd':
        headers, data = read_excel_with_xlrd(latest_excel_file)
    else:
        print("❌ 没有安装Excel读取库，请安装openpyxl或xlrd")
        return
    
    if not headers or not data:
        print("❌ 读取Excel文件失败")
        return
    
    # 生成CSV文件名
    base_name = os.path.basename(latest_excel_file)
    name_without_ext = os.path.splitext(base_name)[0]
    csv_file = os.path.join(history_dir, f"{name_without_ext}.csv")
    
    # 保存为CSV文件
    if save_to_csv(headers, data, csv_file):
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