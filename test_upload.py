import requests
import os

# 测试文件路径
file_path = 'minimax/user_input_files/原料药CDE260116（19284）.xlsx'

# 检查文件是否存在
if not os.path.exists(file_path):
    print(f"文件不存在: {file_path}")
    exit(1)

# 构建请求
url = 'http://127.0.0.1:8000/api/v1/analyze/excel'
files = {'file': open(file_path, 'rb')}

print("正在上传文件...")
try:
    response = requests.post(url, files=files)
    print(f"响应状态码: {response.status_code}")
    print(f"响应内容: {response.text}")
except Exception as e:
    print(f"请求失败: {str(e)}")
finally:
    files['file'].close()
