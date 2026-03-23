from __future__ import annotations

import threading
from datetime import datetime

from app.db import db
from app.models import DetectionTask
from app.parsers.detection_output_parser import parse_detection_output


def run_detection_task(app, detector_client, task_id: str, punctuation_reviewer=None) -> None:
    with app.app_context():
        task = db.session.get(DetectionTask, task_id)
        if task is None:
            return

        task.status = "running"
        task.started_at = datetime.utcnow()
        task.error_message = None
        db.session.commit()

        try:
            result = detector_client.detect(file_path=task.file_path, master_type=task.master_type)
            structured = parse_detection_output(result.get("stdOut", ""))
            if punctuation_reviewer is not None:
                structured = punctuation_reviewer.enhance_structured(structured)

            task.status = "succeeded" if result.get("success") else "failed"
            task.duration_ms = result.get("durationMs")
            task.exit_code = result.get("exitCode")
            task.std_err = result.get("stdErr")
            task.std_out = result.get("stdOut")
            task.structured = structured
            task.finished_at = datetime.utcnow()
            db.session.commit()
        except Exception as exc:
            db.session.rollback()
            task = db.session.get(DetectionTask, task_id)
            if task is None:
                return
            task.status = "failed"
            task.error_message = str(exc)
            task.finished_at = datetime.utcnow()
            db.session.commit()


def submit_detection_task(app, detector_client, task_id: str, punctuation_reviewer=None) -> None:
    thread = threading.Thread(
        target=run_detection_task,
        args=(app, detector_client, task_id, punctuation_reviewer),
        daemon=True,
    )
    thread.start()
