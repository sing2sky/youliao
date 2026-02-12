import os
import pandas as pd
import numpy as np
from pathlib import Path

def analyze_vector_db_size():
    """分析向量数据库的大小"""
    
    print("=== 向量数据库大小分析 ===\n")
    
    # 检查相关文件
    files_to_check = [
        '智能清洗后的原料药备案260107.csv',
        'filing_simple_data.pkl',
        'filing_vector_data.pkl'
    ]
    
    total_size = 0
    
    for filename in files_to_check:
        filepath = Path(filename)
        if filepath.exists():
            size_bytes = filepath.stat().st_size
            size_mb = size_bytes / (1024 * 1024)
            total_size += size_bytes
            print(f"📁 {filename}:")
            print(f"   大小: {size_mb:.2f} MB ({size_bytes:,} 字节)")
        else:
            print(f"❌ {filename}: 文件不存在")
    
    print(f"\n📊 总文件大小: {total_size / (1024 * 1024):.2f} MB")
    
    # 分析向量数据的详细构成
    print("\n=== 向量数据详细分析 ===")
    
    if Path('filing_simple_data.pkl').exists():
        import pickle
        
        with open('filing_simple_data.pkl', 'rb') as f:
            data = pickle.load(f)
        
        # 分析数据内容
        df = data['data']
        embeddings = data['embeddings']
        
        print(f"📈 数据记录数: {len(df):,} 条")
        print(f"🔢 向量维度: {embeddings.shape[1]} 维")
        print(f"📏 向量数量: {embeddings.shape[0]:,} 个")
        
        # 计算向量数据的内存大小
        vector_memory_size = embeddings.nbytes / (1024 * 1024)
        print(f"💾 向量数据内存大小: {vector_memory_size:.2f} MB")
        
        # 分析文本数据大小
        content_column = data.get('content_column', '变更内容')
        if content_column in df.columns:
            text_data_size = df[content_column].astype(str).str.len().sum() / (1024 * 1024)
            print(f"📝 文本数据大小: {text_data_size:.2f} MB")
        
        # 分析数据类型分布
        print("\n📋 数据类型分布:")
        print(f"   数值型列: {len(df.select_dtypes(include=[np.number]).columns)} 个")
        print(f"   文本型列: {len(df.select_dtypes(include=['object']).columns)} 个")
        
        # 计算压缩率
        original_csv_size = 0
        if Path('智能清洗后的原料药备案260107.csv').exists():
            original_csv_size = Path('智能清洗后的原料药备案260107.csv').stat().st_size
            compression_ratio = original_csv_size / Path('filing_simple_data.pkl').stat().st_size
            print(f"\n📦 数据压缩率: {compression_ratio:.2f}x")
    
    # 估算内存使用量
    print("\n=== 内存使用估算 ===")
    
    # 假设每条记录的平均内存使用
    avg_record_size_kb = 2  # 估计每条记录约2KB
    total_records = 36416  # 根据之前的数据
    estimated_memory_mb = (avg_record_size_kb * total_records) / 1024
    
    print(f"💻 预估内存使用: {estimated_memory_mb:.1f} MB")
    print(f"📱 适合部署在: {'云服务器/物理服务器' if estimated_memory_mb > 1000 else '普通服务器/容器'}")
    
    # 性能优化建议
    print("\n=== 性能优化建议 ===")
    
    if total_size > 100 * 1024 * 1024:  # 大于100MB
        print("🔧 建议使用专用向量数据库（如Pinecone、Weaviate）")
        print("🔧 考虑分布式部署")
        print("🔧 使用内存映射文件减少内存占用")
    else:
        print("✅ 当前大小适合单机部署")
        print("✅ 可以考虑使用FAISS等轻量级向量索引")
        print("✅ 内存占用在可接受范围内")

def check_system_resources():
    """检查系统资源情况"""
    
    print("\n=== 系统资源检查 ===")
    
    try:
        import psutil
        
        # 内存信息
        memory = psutil.virtual_memory()
        print(f"🖥️  总内存: {memory.total / (1024**3):.1f} GB")
        print(f"📊 可用内存: {memory.available / (1024**3):.1f} GB")
        print(f"📈 内存使用率: {memory.percent}%")
        
        # 磁盘信息
        disk = psutil.disk_usage('.')
        print(f"💾 磁盘总空间: {disk.total / (1024**3):.1f} GB")
        print(f"📁 磁盘可用空间: {disk.free / (1024**3):.1f} GB")
        
    except ImportError:
        print("⚠️  未安装psutil，无法获取系统资源信息")
        print("💡 安装命令: pip install psutil")

if __name__ == "__main__":
    analyze_vector_db_size()
    check_system_resources()