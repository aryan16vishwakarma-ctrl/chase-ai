"""
Persistent Memory and Database Backup & Restore Service for CHASE.
"""
import shutil
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database.models import Memory, Conversation, Message, ActivityLog, Setting
from app.database.storage import BASE_DATA_DIR, DB_PATH

class MemoryService:
    @staticmethod
    def create_memory(db: Session, key: str, value: str, category: str = "preference", importance: int = 3) -> Memory:
        mem = Memory(
            key=key,
            value=value,
            category=category,
            importance=importance
        )
        db.add(mem)
        db.commit()
        db.refresh(mem)
        return mem

    @staticmethod
    def get_memories(db: Session, search: Optional[str] = None, category: Optional[str] = None) -> List[Memory]:
        query = db.query(Memory)
        if category:
            query = query.filter(Memory.category == category)
        if search:
            s = f"%{search}%"
            query = query.filter(or_(Memory.key.ilike(s), Memory.value.ilike(s)))
        return query.order_by(Memory.importance.desc(), Memory.updated_at.desc()).all()

    @staticmethod
    def update_memory(db: Session, memory_id: int, key: str, value: str, category: str, importance: int) -> Optional[Memory]:
        mem = db.query(Memory).filter(Memory.id == memory_id).first()
        if mem:
            mem.key = key
            mem.value = value
            mem.category = category
            mem.importance = importance
            mem.updated_at = datetime.utcnow()
            db.commit()
            db.refresh(mem)
        return mem

    @staticmethod
    def delete_memory(db: Session, memory_id: int) -> bool:
        mem = db.query(Memory).filter(Memory.id == memory_id).first()
        if mem:
            db.delete(mem)
            db.commit()
            return True
        return False

    @staticmethod
    def export_memories_json(db: Session) -> str:
        memories = db.query(Memory).all()
        data = [
            {
                "id": m.id,
                "key": m.key,
                "value": m.value,
                "category": m.category,
                "importance": m.importance,
                "created_at": m.created_at.isoformat() if m.created_at else None,
                "updated_at": m.updated_at.isoformat() if m.updated_at else None
            }
            for m in memories
        ]
        return json.dumps(data, indent=2)

    @staticmethod
    def create_database_backup() -> Dict[str, Any]:
        """Creates a timestamped snapshot of chase.db in ChaseAI/backups/."""
        backups_dir = BASE_DATA_DIR / "backups"
        backups_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"chase_backup_{timestamp}.db"
        dest_path = backups_dir / backup_filename
        
        shutil.copy2(str(DB_PATH), str(dest_path))
        
        return {
            "success": True,
            "filename": backup_filename,
            "filepath": str(dest_path),
            "size_kb": round(dest_path.stat().st_size / 1024, 2),
            "timestamp": timestamp,
            "message": f"Backup created successfully: {backup_filename}"
        }

    @staticmethod
    def list_backups() -> List[Dict[str, Any]]:
        backups_dir = BASE_DATA_DIR / "backups"
        if not backups_dir.exists():
            return []
        
        backups = []
        for f in backups_dir.glob("*.db"):
            stat = f.stat()
            backups.append({
                "filename": f.name,
                "filepath": str(f),
                "size_kb": round(stat.st_size / 1024, 2),
                "created_at": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            })
        return sorted(backups, key=lambda x: x["created_at"], reverse=True)

    @staticmethod
    def restore_database_backup(backup_filename: str) -> Dict[str, Any]:
        backups_dir = BASE_DATA_DIR / "backups"
        src_path = backups_dir / backup_filename
        if not src_path.exists():
            return {"success": False, "message": f"Backup file '{backup_filename}' does not exist."}

        # Create temporary pre-restore snapshot
        pre_restore = backups_dir / f"pre_restore_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        shutil.copy2(str(DB_PATH), str(pre_restore))

        # Restore
        shutil.copy2(str(src_path), str(DB_PATH))
        return {
            "success": True,
            "message": f"Database successfully restored from {backup_filename}"
        }

