import pandas as pd
import json

# 读取Excel文件
file_path = 'user_input_files/原料药CDE260116（19284）.xlsx'
try:
    # 尝试读取所有sheet
    xls = pd.ExcelFile(file_path)
    print("Sheet names:", xls.sheet_names)
    print("\n" + "="*80 + "\n")

    # 读取第一个sheet
    df = pd.read_excel(file_path, sheet_name=0)

    # 显示基本信息
    print(f"数据形状: {df.shape}")
    print(f"\n列名: {list(df.columns)}")
    print(f"\n数据类型:\n{df.dtypes}")
    print(f"\n前5行数据:\n{df.head()}")
    print(f"\n数据统计:\n{df.describe()}")

    # 保存数据概览到JSON
    summary = {
        "shape": df.shape,
        "columns": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "null_counts": df.isnull().sum().to_dict()
    }

    with open('data_summary.json', 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    print("\n数据概览已保存到 data_summary.json")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
