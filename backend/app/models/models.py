import json
from datetime import datetime
from sqlalchemy import Column, Integer, String, Date, DateTime, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class Registration(Base):
    """主表：存储现状"""
    __tablename__ = "registrations"
    sn = Column(String, primary_key=True, index=True) # 受理号
    product_name = Column(String)
    company_name = Column(String)
    status = Column(String)      # I 或 A
    last_update = Column(Date, nullable=True)   # CDE更新日期（可为空）
    first_seen_at = Column(Date) # 首次发现日期
    batch_tag = Column(String)   # 用于识别"减少"品种的批次标签

class StatusAuditLog(Base):
    """流水表：存储历史变动"""
    __tablename__ = "status_audit_logs"
    id = Column(Integer, primary_key=True )
    sn = Column(String, index=True )
    old_status = Column(String)
    new_status = Column(String)
    event_date = Column(Date)     # 变动发生的业务日期
    changed_fields = Column(Text) # 记录多字段变更，存为 JSON 字符串
    captured_at = Column(DateTime, default=datetime.now)

# 初始化数据库连接（广州服务器路径）
DATABASE_URL = "sqlite:///./data/youliao_main.db"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)

# 核心逻辑函数
def sync_cde_data(session, new_data_list, current_batch_id):
    stats = {"new": 0, "to_A": 0, "to_I": 0, "updated": 0, "skipped": 0}
    
    for data in new_data_list:
        # 1. 查找主表是否存在
        db_item = session.query(Registration).filter(Registration.sn == data['sn']).first()
        
        if not db_item:
            # 【逻辑：新增品种】
            new_reg = Registration(
                **data,
                first_seen_at=data['last_update'],
                batch_tag=current_batch_id
            )
            session.add(new_reg)
            # 记录流水：首次登记
            log = StatusAuditLog(sn=data['sn'], new_status=data['status'],
                               event_date=data['last_update'], changed_fields="Initial Entry")
            session.add(log)
            stats["new"] += 1
        
        elif data['last_update'] is not None and (db_item.last_update is None or data['last_update'] > db_item.last_update):
            # 【逻辑：版本更新】
            # 检查状态跳变
            if db_item.status == 'I' and data['status'] == 'A':
                stats["to_A"] += 1
            elif db_item.status == 'A' and data['status'] == 'I':
                stats["to_I"] += 1
            
            # 记录流水：状态与多字段变更
            diff = {"old_update": str(db_item.last_update), "new_update": str(data['last_update'])}
            log = StatusAuditLog(
                sn=data['sn'], old_status=db_item.status, new_status=data['status'],
                event_date=data['last_update'], changed_fields=json.dumps(diff)
            )
            session.add(log)
            
            # 更新主表信息
            for key, value in data.items():
                setattr(db_item, key, value)
            db_item.batch_tag = current_batch_id
            stats["updated"] += 1
        else:
            # 旧数据，仅更新批次标签（代表该品种依然存在，未减少）
            db_item.batch_tag = current_batch_id
            stats["skipped"] += 1
            
    session.commit()
    return stats

def get_removed_count(session, current_batch_id):
    """【逻辑：减少品种统计】
    查询那些在本次导入中没有出现（标签还是旧的）的品种
    """
    removed = session.query(Registration).filter(Registration.batch_tag != current_batch_id).all()
    return len(removed)