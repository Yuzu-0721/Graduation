from __future__ import annotations

from datetime import datetime
import uuid

from sqlalchemy import Text
from sqlalchemy.dialects.mysql import JSON, LONGTEXT

from app.db import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    real_name = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    tasks = db.relationship("DetectionTask", back_populates="user", lazy=True)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "username": self.username,
            "real_name": self.real_name,
            "role": self.role,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class DetectionTask(db.Model):
    __tablename__ = "detection_tasks"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    file_path = db.Column(db.String(1024), nullable=False)
    master_type = db.Column(db.Integer, nullable=False, default=1)
    status = db.Column(db.String(32), nullable=False, default="queued")

    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    started_at = db.Column(db.DateTime, nullable=True)
    finished_at = db.Column(db.DateTime, nullable=True)

    duration_ms = db.Column(db.Integer, nullable=True)
    exit_code = db.Column(db.Integer, nullable=True)
    large_text = Text().with_variant(LONGTEXT(), "mysql")
    std_err = db.Column(large_text, nullable=True)
    std_out = db.Column(large_text, nullable=True)

    try:
        structured = db.Column(JSON, nullable=True)
    except Exception:
        # Fallback for non-MySQL testing.
        structured = db.Column(Text, nullable=True)

    error_message = db.Column(large_text, nullable=True)
    user = db.relationship("User", back_populates="tasks", lazy=True)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "file_path": self.file_path,
            "master_type": self.master_type,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "finished_at": self.finished_at.isoformat() if self.finished_at else None,
            "duration_ms": self.duration_ms,
            "exit_code": self.exit_code,
            "std_err": self.std_err,
            "std_out": self.std_out,
            "structured": self.structured,
            "error_message": self.error_message,
            "user": self.user.to_dict() if self.user else None,
        }
