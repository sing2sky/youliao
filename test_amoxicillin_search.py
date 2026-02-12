import pandas as pd
from simple_vector_search import SimpleDrugFilingSearch

def test_amoxicillin_search():
    """测试阿莫西林相关备案记录的搜索"""
    
    # 初始化搜索系统
    search_system = SimpleDrugFilingSearch()
    
    # 加载数据
    print("正在加载向量数据...")
    search_system.create_vector_data(force_rebuild=False)
    
    # 测试不同的查询方式
    queries = [
        "阿莫西林",
        "阿莫西林厂家",
        "阿莫西林原料药供应商",
        "阿莫西林原料药来源",
        "阿莫西林生产厂家变更",
        "阿莫西林克拉维酸钾"
    ]
    
    for query in queries:
        print(f"\n{'='*80}")
        print(f"查询: {query}")
        print('='*80)
        
        # 执行搜索
        results = search_system.search_similar(query, top_k=10)
        
        # 打印结果
        print(f"找到 {len(results)} 条相关记录")
        
        for i, result in enumerate(results):
            print(f"\n--- 第 {result['rank']} 条结果 (相似度: {result['similarity']:.4f}) ---")
            print(f"原始内容: {result['original_content'][:150]}...")
            
            # 显示关键信息
            if '清洗后_变更类型' in result:
                print(f"变更类型: {result['清洗后_变更类型']}")
            if '清洗后_原料名称' in result:
                print(f"原料名称: {result['清洗后_原料名称']}")
            if '清洗后_原厂家' in result:
                print(f"原厂家: {result['清洗后_原厂家']}")
            if '清洗后_新厂家' in result:
                print(f"新厂家: {result['清洗后_新厂家']}")
            
            # 如果包含阿莫西林相关关键词，特别标记
            content_lower = result['original_content'].lower()
            if '阿莫西林' in result['original_content']:
                print("🔍 包含'阿莫西林'关键词")
            if 'amoxicillin' in content_lower:
                print("🔍 包含'amoxicillin'关键词")
    
    # 专门搜索供应商变动相关的阿莫西林记录
    print(f"\n{'='*80}")
    print("专门搜索阿莫西林供应商变动相关记录")
    print('='*80)
    
    supplier_results = search_system.search_by_supplier_change("阿莫西林", top_k=10)
    
    print(f"找到 {len(supplier_results)} 条供应商变动相关记录")
    
    for i, result in enumerate(supplier_results):
        print(f"\n--- 第 {result['rank']} 条供应商变动结果 (相似度: {result['similarity']:.4f}) ---")
        print(f"原始内容: {result['original_content'][:150]}...")
        
        # 显示关键信息
        if '清洗后_变更类型' in result:
            print(f"变更类型: {result['清洗后_变更类型']}")
        if '清洗后_原料名称' in result:
            print(f"原料名称: {result['清洗后_原料名称']}")
        if '清洗后_原厂家' in result:
            print(f"原厂家: {result['清洗后_原厂家']}")
        if '清洗后_新厂家' in result:
            print(f"新厂家: {result['清洗后_新厂家']}")

if __name__ == "__main__":
    test_amoxicillin_search()