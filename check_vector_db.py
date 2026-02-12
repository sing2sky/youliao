import chromadb
import os

# 检查向量数据库目录
vector_db_path = './vector_db'
print(f'向量数据库路径: {vector_db_path}')
print(f'目录存在: {os.path.exists(vector_db_path)}')

if os.path.exists(vector_db_path):
    print(f'目录内容: {os.listdir(vector_db_path)}')

# 尝试连接向量数据库
try:
    client = chromadb.PersistentClient(path=vector_db_path)
    print('\n成功连接向量数据库')
    
    # 获取所有集合
    collections = client.list_collections()
    print(f'\n向量数据库中的集合:')
    for collection in collections:
        print(f'- {collection.name}')
        
        # 获取集合中的文档数量
        try:
            count = collection.count()
            print(f'  文档数量: {count}')
            
            # 获取前3个文档
            if count > 0:
                results = collection.query(
                    query_texts=["阿莫西林"],
                    n_results=3,
                    include=['metadatas']
                )
                print(f'  前3个文档的元数据:')
                if results['metadatas'] and results['metadatas'][0]:
                    for i, metadata in enumerate(results['metadatas'][0]):
                        print(f'  - 文档 {i+1}: {metadata}')
        except Exception as e:
            print(f'  无法获取集合信息: {e}')
    
    
    # 尝试获取一个分片集合
    print('\n=== 尝试获取分片集合 ===')
    shard_names = [chr(i) for i in range(ord('A'), ord('Z')+1)] + ['other']
    
    for shard in shard_names[:5]:  # 只检查前5个分片
        try:
            collection_name = f"pharma_supply_chain_{shard}"
            collection = client.get_collection(collection_name)
            count = collection.count()
            print(f'集合 {collection_name}: {count} 个文档')
        except Exception as e:
            print(f'集合 {collection_name}: 不存在')
        
    
except Exception as e:
    print(f'连接向量数据库失败: {e}')

print('\n向量数据库检查完成')
