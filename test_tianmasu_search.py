import pandas as pd
from simple_vector_search import SimpleDrugFilingSearch

def test_tianmasu_search():
    """测试天麻素和浙江诚意相关的备案记录搜索"""
    
    # 初始化搜索系统
    search_system = SimpleDrugFilingSearch()
    
    # 加载数据
    print("正在加载向量数据...")
    search_system.create_vector_data(force_rebuild=False)
    
    # 测试不同的查询方式
    queries = [
        "天麻素",
        "天麻素 浙江诚意",
        "天麻素原料药",
        "浙江诚意药业",
        "天麻素注射液",
        "诚意药业 天麻素"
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
            
            # 如果包含天麻素或诚意相关关键词，特别标记
            content = result['original_content']
            if '天麻素' in content:
                print("🔍 包含'天麻素'关键词")
            if '诚意' in content:
                print("🔍 包含'诚意'关键词")
            if '浙江' in content:
                print("🔍 包含'浙江'关键词")
    
    # 专门搜索供应商变动相关的天麻素记录
    print(f"\n{'='*80}")
    print("专门搜索天麻素供应商变动相关记录")
    print('='*80)
    
    supplier_results = search_system.search_by_supplier_change("天麻素", top_k=10)
    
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
        
        # 标记关键词
        content = result['original_content']
        if '天麻素' in content:
            print("🔍 包含'天麻素'关键词")
        if '诚意' in content:
            print("🔍 包含'诚意'关键词")

if __name__ == "__main__":
    test_tianmasu_search()