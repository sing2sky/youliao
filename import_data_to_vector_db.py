import sqlite3
import chromadb
import os
from tqdm import tqdm
from datetime import datetime

# 配置
SQL_DB_PATH = 'd:\\youliaotest\\data\\youliao_main.db'
VECTOR_DB_PATH = './vector_db'
BATCH_SIZE = 500  # 减小批次大小以避免内存问题

print('=== 数据导入脚本 ===')
print(f'SQL数据库路径: {SQL_DB_PATH}')
print(f'向量数据库路径: {VECTOR_DB_PATH}')

# 确保向量数据库目录存在
os.makedirs(VECTOR_DB_PATH, exist_ok=True)

# 连接SQL数据库
sql_conn = sqlite3.connect(SQL_DB_PATH)
sql_cursor = sql_conn.cursor()

# 连接向量数据库
vector_client = chromadb.PersistentClient(path=VECTOR_DB_PATH)

# 创建或获取集合
collection = vector_client.get_or_create_collection(
    name="pharma_supply_chain",
    metadata={"description": "原料产品供应链数据"}
)

print('\n=== 开始数据导入 ===')

# 获取总记录数
sql_cursor.execute("SELECT COUNT(*) FROM registrations;")
total_records = sql_cursor.fetchone()[0]
print(f'总记录数: {total_records}')

# 分批次导入数据
for offset in tqdm(range(0, total_records, BATCH_SIZE), desc="导入进度"):
    # 查询批次数据
    sql_cursor.execute(f"""
        SELECT registration_number, variety_name, company_name, company_address, 
               product_source, package_specification, strength_specification, 
               update_date, review_result, remarks
        FROM registrations 
        LIMIT ? OFFSET ?
    """, (BATCH_SIZE, offset))
    
    batch_data = sql_cursor.fetchall()
    
    # 准备向量数据库数据
    ids = []
    documents = []
    metadatas = []
    
    for row in batch_data:
        # 解包数据并处理None值
        registration_number = row[0] or ""
        variety_name = row[1] or ""
        company_name = row[2] or ""
        company_address = row[3] or ""
        product_source = row[4] or ""
        package_specification = row[5] or ""
        strength_specification = row[6] or ""
        update_date = row[7] or ""
        review_result = row[8] or ""
        remarks = row[9] or ""
        
        # 生成文档内容
        document = f"原料品种: {variety_name}\n"
        document += f"药厂: {company_name}\n"
        document += f"地址: {company_address}\n"
        document += f"备案号: {registration_number}\n"
        document += f"产品来源: {product_source}\n"
        document += f"包装规格: {package_specification}\n"
        document += f"strength规格: {strength_specification}\n"
        document += f"更新日期: {update_date}\n"
        document += f"审查结果: {review_result}\n"
        document += f"备注: {remarks}\n"
        
        # 生成元数据，确保所有字段都有值
        metadata = {
            "registration_number": registration_number,
            "variety_name": variety_name,
            "company_name": company_name,
            "company_address": company_address,
            "product_source": product_source,
            "package_specification": package_specification,
            "strength_specification": strength_specification,
            "update_date": update_date,
            "review_result": review_result,
            "remarks": remarks,
            "import_date": datetime.now().isoformat()
        }
        
        # 添加到批次
        ids.append(registration_number)
        documents.append(document)
        metadatas.append(metadata)
    
    # 批量添加到向量数据库
    if ids:
        try:
            collection.add(
                ids=ids,
                documents=documents,
                metadatas=metadatas
            )
        except Exception as e:
            print(f"\n添加批次数据失败: {e}")
            print(f"批次大小: {len(ids)}")
            # 尝试逐个添加，找出有问题的记录
            for i, (id_val, doc, meta) in enumerate(zip(ids, documents, metadatas)):
                try:
                    collection.add(
                        ids=[id_val],
                        documents=[doc],
                        metadatas=[meta]
                    )
                except Exception as e2:
                    print(f"  记录 {i} 失败: {e2}")
                    print(f"  ID: {id_val}")
                    print(f"  元数据: {meta}")
                    break
            break

print('\n=== 数据导入完成 ===')
print(f'向量数据库中文档数量: {collection.count()}')

# 关闭连接
sql_conn.close()
print('\n所有操作完成')
