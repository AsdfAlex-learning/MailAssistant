"""
数据库服务层 - CSV存储版本
"""
import csv
import os
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import List, Optional, Tuple
from pathlib import Path

from backend.config import BASE_DIR


# 数据目录和CSV文件路径
DATA_DIR = BASE_DIR / "data"
CSV_FILE = DATA_DIR / "mail_records.csv"

# CSV字段定义
CSV_FIELDS = ["id", "content", "summary", "phishing_prob", "is_spam", "create_time"]


@dataclass
class MailRecord:
    """邮件检测记录数据类"""
    id: int
    content: str
    summary: str
    phishing_prob: float
    is_spam: bool
    create_time: datetime
    
    def to_dict(self) -> dict:
        """转换为字典（用于CSV写入）"""
        return {
            "id": self.id,
            "content": self.content,
            "summary": self.summary,
            "phishing_prob": self.phishing_prob,
            "is_spam": self.is_spam,
            "create_time": self.create_time.strftime("%Y-%m-%d %H:%M:%S")
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> "MailRecord":
        """从字典创建记录"""
        return cls(
            id=int(data["id"]),
            content=data["content"],
            summary=data["summary"],
            phishing_prob=float(data["phishing_prob"]),
            is_spam=data["is_spam"].lower() == "true",
            create_time=datetime.strptime(data["create_time"], "%Y-%m-%d %H:%M:%S")
        )


class DBService:
    """数据库操作服务 - CSV存储"""
    
    def __init__(self):
        """初始化，确保数据目录和文件存在"""
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        if not CSV_FILE.exists():
            self._create_csv_file()
    
    def _create_csv_file(self):
        """创建CSV文件并写入表头"""
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
            writer.writeheader()
    
    def _read_all_records(self) -> List[MailRecord]:
        """读取所有记录"""
        if not CSV_FILE.exists():
            return []
        
        records = []
        with open(CSV_FILE, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    records.append(MailRecord.from_dict(row))
                except (ValueError, KeyError):
                    continue  # 跳过损坏的行
        return records
    
    def _write_all_records(self, records: List[MailRecord]):
        """写入所有记录"""
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
            writer.writeheader()
            for record in records:
                writer.writerow(record.to_dict())
    
    def _get_next_id(self, records: List[MailRecord]) -> int:
        """获取下一个ID"""
        if not records:
            return 1
        return max(r.id for r in records) + 1
    
    async def save_record(
        self,
        content: str,
        summary: str,
        phishing_prob: float,
        is_spam: bool
    ) -> int:
        """
        保存检测记录
        
        Returns:
            记录ID
        """
        records = self._read_all_records()
        new_id = self._get_next_id(records)
        
        new_record = MailRecord(
            id=new_id,
            content=content,
            summary=summary,
            phishing_prob=phishing_prob,
            is_spam=is_spam,
            create_time=datetime.now()
        )
        
        # 追加写入（更高效）
        with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDS)
            writer.writerow(new_record.to_dict())
        
        return new_id
    
    async def get_records(
        self,
        page: int = 1,
        page_size: int = 10,
        is_spam: Optional[bool] = None
    ) -> Tuple[List[MailRecord], int]:
        """
        获取记录列表（分页）
        
        Returns:
            (记录列表, 总数)
        """
        records = self._read_all_records()
        
        # 筛选
        if is_spam is not None:
            records = [r for r in records if r.is_spam == is_spam]
        
        # 按时间倒序排列
        records.sort(key=lambda r: r.create_time, reverse=True)
        
        total = len(records)
        
        # 分页
        start = (page - 1) * page_size
        end = start + page_size
        paginated = records[start:end]
        
        return paginated, total
    
    async def get_record_by_id(self, record_id: int) -> Optional[MailRecord]:
        """根据ID获取记录"""
        records = self._read_all_records()
        for record in records:
            if record.id == record_id:
                return record
        return None
    
    async def delete_record(self, record_id: int) -> bool:
        """删除单条记录"""
        records = self._read_all_records()
        original_count = len(records)
        
        records = [r for r in records if r.id != record_id]
        
        if len(records) < original_count:
            self._write_all_records(records)
            return True
        return False
    
    async def clear_all_records(self) -> int:
        """清空所有记录"""
        records = self._read_all_records()
        count = len(records)
        
        # 重新创建空文件
        self._create_csv_file()
        
        return count
