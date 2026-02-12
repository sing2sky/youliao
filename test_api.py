import requests

# 测试KPI摘要API
try:
    response = requests.get('http://localhost:8000/api/v1/dashboard/summary')
    print('KPI摘要API测试结果:')
    print('Status code:', response.status_code)
    print('Response:', response.json())
except Exception as e:
    print('KPI摘要API测试失败:', e)

# 测试转A详情API
try:
    response = requests.get('http://localhost:8000/api/v1/dashboard/transfers')
    print('\n转A详情API测试结果:')
    print('Status code:', response.status_code)
    print('Response:', response.json())
except Exception as e:
    print('\n转A详情API测试失败:', e)
