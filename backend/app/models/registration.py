from datetime import datetime
from sqlalchemy import Column, Integer, String, Date, DateTime, Text, Boolean, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class Registration(Base):
    """主表：存储现状"""
    __tablename__ = "registrations"
    registration_number = Column(String, primary_key=True, index=True) # 受理号
    variety_name = Column(String) # 品种名称
    company_name = Column(String) # 企业名称
    company_address = Column(Text) # 企业地址
    product_source = Column(String) # 产品来源
    package_specification = Column(Text) # 包装规格
    strength_specification = Column(Text) # 规格
    update_date = Column(Date, nullable=True) # 更新日期
    review_result = Column(String) # 与制剂共同审批审批结果
    remarks = Column(Text) # 备注
    first_seen_date = Column(Date) # 首次发现日期
    sync_batch_id = Column(String) # 同步批次ID
    overseas_manufacturer = Column(String) # 境外生产企业
    domestic_agent = Column(String) # 国内代理商
    # 新增状态字段
    discovery_status = Column(String, default='Active') # 默认为 'Active'
    missing_counter = Column(Integer, default=0) # 默认为 0
    last_seen_date = Column(Date) # 记录最后一次被系统观测到的日期

class StatusAuditLog(Base):
    """流水表：存储历史变动"""
    __tablename__ = "status_audit_logs"
    id = Column(Integer, primary_key=True) # 主键
    registration_number = Column(String, index=True) # 受理号
    old_status = Column(String) # 旧状态
    new_status = Column(String) # 新状态
    event_date = Column(Date) # 变动发生的业务日期
    changed_fields = Column(Text) # 记录多字段变更，存为 JSON 字符串
    captured_at = Column(DateTime, default=datetime.now) # 自动时间戳

# 初始化数据库连接
DATABASE_URL = "sqlite:///./data/youliao_main.db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """初始化数据库，创建所有表"""
    Base.metadata.create_all(bind=engine)
    print("数据库表创建成功")

if __name__ == "__main__":
    # 执行初始化
    init_db()