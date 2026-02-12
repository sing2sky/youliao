import re

test_text = "申请备案事宜：进口原料药盐酸曲马多的注册代理机构申请变更为：永裕（中国）医药企业管理有限公司。"

# 测试正则表达式
match = re.search(r'：([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))', test_text)
if match:
    print(f"匹配结果: {match.group(1)}")
else:
    print("未匹配到")

# 测试另一个正则表达式
match2 = re.search(r'为：([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))', test_text)
if match2:
    print(f"匹配结果2: {match2.group(1)}")
else:
    print("未匹配到2")

# 测试完整的正则表达式
pattern = r'([一-龥]+(?:药业|制药|医药|生物|科技|股份|有限|公司|厂|集团|实业|发展|投资|贸易|进出口|国际|控股))'
match3 = re.search(pattern, test_text)
if match3:
    print(f"匹配结果3: {match3.group(1)}")
else:
    print("未匹配到3")
