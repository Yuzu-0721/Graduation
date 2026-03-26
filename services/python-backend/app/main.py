import os
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from sqlalchemy import inspect, text
from werkzeug.utils import secure_filename

from app.ai_punctuation import DeepSeekPunctuationReviewer
from app.auth import (
    current_user,
    default_secret_key,
    hash_password,
    issue_token,
    require_auth,
    verify_password,
)
from app.db import db
from app.models import DetectionTask, User
from app.parsers.detection_output_parser import parse_detection_output
from app.task_worker import submit_detection_task
from client.detector_client import DetectorClient

UNDERGRADUATE_MODE_MASTER_TYPE = 1


def _build_db_uri() -> str:
    direct = os.getenv("DATABASE_URL")
    if direct:
        return direct

    host = os.getenv("MYSQL_HOST", "127.0.0.1")
    port = os.getenv("MYSQL_PORT", "3306")
    user = os.getenv("MYSQL_USER", "root")
    password = os.getenv("MYSQL_PASSWORD", "")
    database = os.getenv("MYSQL_DATABASE", "paper_detect")
    safe_user = quote_plus(user)
    safe_password = quote_plus(password)
    return f"mysql+pymysql://{safe_user}:{safe_password}@{host}:{port}/{database}?charset=utf8mb4"


def _to_bool(raw: str | None, default: bool = False) -> bool:
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _ensure_schema() -> None:
    inspector = inspect(db.engine)
    tables = set(inspector.get_table_names())

    if "users" not in tables:
        User.__table__.create(bind=db.engine)

    inspector = inspect(db.engine)
    tables = set(inspector.get_table_names())
    if "detection_tasks" in tables:
        columns = {col["name"] for col in inspector.get_columns("detection_tasks")}
        if "user_id" not in columns:
            db.session.execute(text("ALTER TABLE detection_tasks ADD COLUMN user_id INT NULL"))
            db.session.commit()


def _seed_default_users() -> None:
    defaults = [
        {
            "username": os.getenv("DEFAULT_TEACHER_USERNAME", "teacher"),
            "password": os.getenv("DEFAULT_TEACHER_PASSWORD", "teacher123"),
            "real_name": os.getenv("DEFAULT_TEACHER_REAL_NAME", "示例教师"),
            "role": "teacher",
        },
        {
            "username": os.getenv("DEFAULT_STUDENT_USERNAME", "student"),
            "password": os.getenv("DEFAULT_STUDENT_PASSWORD", "student123"),
            "real_name": os.getenv("DEFAULT_STUDENT_REAL_NAME", "示例学生"),
            "role": "student",
        },
    ]

    existing_usernames = {item[0] for item in db.session.query(User.username).all()}
    pending = []
    for item in defaults:
        if item["username"] in existing_usernames:
            continue
        pending.append(
            User(
                username=item["username"],
                password_hash=hash_password(item["password"]),
                real_name=item["real_name"],
                role=item["role"],
            )
        )

    if pending:
        db.session.add_all(pending)
        db.session.commit()


def create_app() -> Flask:
    load_dotenv()

    app = Flask(__name__)
    app.config["SECRET_KEY"] = default_secret_key()
    app.config["AUTH_SALT"] = os.getenv("AUTH_SALT", "paper-detect-auth")
    app.config["AUTH_TOKEN_MAX_AGE_SECONDS"] = int(os.getenv("AUTH_TOKEN_MAX_AGE_SECONDS", "604800"))
    app.config["SQLALCHEMY_DATABASE_URI"] = _build_db_uri()
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    upload_dir = os.getenv("UPLOAD_DIR", r"E:\\Graduation\\Papers")
    app.config["UPLOAD_DIR"] = upload_dir

    detector_client = DetectorClient.from_env()
    punctuation_reviewer = DeepSeekPunctuationReviewer.from_env()

    db.init_app(app)
    with app.app_context():
        db.create_all()
        _ensure_schema()
        _seed_default_users()

    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "service": "python-backend"})

    @app.get("/health/detector")
    def detector_health():
        try:
            data = detector_client.health()
            return jsonify({"connected": True, "detector": data})
        except Exception as exc:
            return jsonify({"connected": False, "error": str(exc)}), 502

    @app.get("/health/db")
    def db_health():
        try:
            db.session.execute(text("SELECT 1"))
            return jsonify({"connected": True, "db": "mysql"})
        except Exception as exc:
            return jsonify({"connected": False, "error": str(exc)}), 502

    @app.get("/health/ai")
    def ai_health():
        enabled = _to_bool(os.getenv("ENABLE_AI_PUNCT_REVIEW"), default=False)
        has_key = bool(os.getenv("DEEPSEEK_API_KEY", "").strip())
        return jsonify(
            {
                "enabled": enabled,
                "has_api_key": has_key,
                "active": punctuation_reviewer is not None,
                "model": os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
                "apply_result": _to_bool(os.getenv("AI_PUNCT_APPLY_RESULT"), default=False),
            }
        )

    @app.post("/api/auth/login")
    def login():
        payload = request.get_json(silent=True) or {}
        username = str(payload.get("username", "")).strip()
        password = str(payload.get("password", ""))
        if not username or not password:
            return jsonify({"success": False, "error": "username and password are required"}), 400

        user = User.query.filter_by(username=username).first()
        if user is None or not verify_password(user, password):
            return jsonify({"success": False, "error": "invalid username or password"}), 401

        token = issue_token(user)
        return jsonify({"success": True, "token": token, "user": user.to_dict()})

    @app.get("/api/auth/me")
    @require_auth()
    def auth_me():
        user = current_user()
        return jsonify({"success": True, "user": user.to_dict()})

    @app.post("/api/upload")
    @require_auth()
    def upload_file():
        if "file" not in request.files:
            return jsonify({"success": False, "error": "file is required"}), 400

        uploaded = request.files["file"]
        if uploaded.filename == "":
            return jsonify({"success": False, "error": "empty filename"}), 400

        filename = secure_filename(uploaded.filename)
        target_dir = Path(app.config["UPLOAD_DIR"])
        target_dir.mkdir(parents=True, exist_ok=True)
        target_path = target_dir / filename

        uploaded.save(target_path)
        return jsonify({"success": True, "file_path": str(target_path)})

    @app.post("/api/tasks")
    @require_auth()
    def create_task():
        payload = request.get_json(silent=True) or {}
        file_path = payload.get("file_path")
        auto_start = payload.get("auto_start", True)
        user = current_user()

        if not file_path:
            return jsonify({"success": False, "error": "file_path is required"}), 400

        task = DetectionTask(
            user_id=user.id if user else None,
            file_path=file_path,
            master_type=UNDERGRADUATE_MODE_MASTER_TYPE,
            status="queued",
        )
        db.session.add(task)
        db.session.commit()

        if auto_start:
            submit_detection_task(app, detector_client, task.id, punctuation_reviewer)

        return jsonify({"success": True, "task": task.to_dict()})

    @app.post("/api/tasks/<task_id>/run")
    @require_auth()
    def run_task(task_id: str):
        task = db.session.get(DetectionTask, task_id)
        user = current_user()
        if task is None:
            return jsonify({"success": False, "error": "task not found"}), 404
        if user is not None and user.role != "teacher" and task.user_id != user.id:
            return jsonify({"success": False, "error": "permission denied"}), 403
        if task.status == "running":
            return jsonify({"success": False, "error": "task is already running"}), 409

        task.status = "queued"
        task.error_message = None
        db.session.commit()

        submit_detection_task(app, detector_client, task.id, punctuation_reviewer)
        return jsonify({"success": True, "task": task.to_dict()})

    @app.get("/api/tasks/<task_id>")
    @require_auth()
    def get_task(task_id: str):
        task = db.session.get(DetectionTask, task_id)
        user = current_user()
        if task is None:
            return jsonify({"success": False, "error": "task not found"}), 404
        if user is not None and user.role != "teacher" and task.user_id != user.id:
            return jsonify({"success": False, "error": "permission denied"}), 403

        return jsonify({"success": True, "task": task.to_dict()})

    @app.get("/api/tasks")
    @require_auth()
    def list_tasks():
        limit = request.args.get("limit", default=20, type=int)
        limit = max(1, min(limit, 200))
        user = current_user()

        query = DetectionTask.query.order_by(DetectionTask.created_at.desc())
        if user is not None and user.role != "teacher":
            query = query.filter(DetectionTask.user_id == user.id)
        rows = query.limit(limit).all()
        return jsonify({"success": True, "tasks": [item.to_dict() for item in rows]})

    @app.post("/api/detect")
    @require_auth()
    def detect():
        payload = request.get_json(silent=True) or {}
        file_path = payload.get("file_path")

        if not file_path:
            return jsonify({"error": "file_path is required"}), 400

        try:
            result = detector_client.detect(
                file_path=file_path,
                master_type=UNDERGRADUATE_MODE_MASTER_TYPE,
            )
            structured = parse_detection_output(result.get("stdOut", ""))
            if punctuation_reviewer is not None:
                structured = punctuation_reviewer.enhance_structured(structured)
            return jsonify({"success": True, "result": result, "structured": structured})
        except Exception as exc:
            return jsonify({"success": False, "error": str(exc)}), 502

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="0.0.0.0", port=8000, debug=True)
