import chromadb

# 连接向量数据库
client = chromadb.PersistentClient(path='./vector_db')

print('=== 向量数据库状态检查 ===')

# 列出所有集合
collections = client.list_collections()
print('\n向量数据库中的集合:')
for collection in collections:
    print(f'- {collection.name}')
    print(f'  文档数量: {collection.count()}')

# 如果有集合，尝试查询数据
if collections:
    print('\n=== 尝试查询数据 ===')
    collection = collections[0]
    
    # 查询阿莫西林相关数据
    results = collection.query(
        query_texts=['阿莫西林'],
        n_results=3,
        include=['metadatas']
    )
    
    print('\n查询结果:')
    print(f'返回的文档数量: {len(results["ids"][0]) if results["ids"] else 0}')
    
    if results['metadatas'] and results['metadatas'][0]:
        print('\n前3个文档的元数据:')
        for i, metadata in enumerate(results['metadatas'][0]):
            print(f'\n文档 {i+1}:')
            print(f'  原料品种: {metadata.get("variety_name", "")}')
            print(f'  药厂: {metadata.get("company_name", "")}')
            print(f'  备案号: {metadata.get("registration_number", "")}')
            print(f'  更新日期: {metadata.get("update_date", "")}')

print('\n检查完成')
