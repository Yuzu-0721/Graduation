# Python Backend (Flask)

This service orchestrates detection and calls the C# Detector API.
It now supports:

- `POST /api/upload` (upload file)
- `POST /api/tasks` (create async task)
- `POST /api/tasks/{id}/run` (rerun task)
- `GET /api/tasks/{id}` (task detail)
- `GET /api/tasks?limit=20` (task list)
- `POST /api/detect` (sync detect, legacy)
- `GET /health`
- `GET /health/detector`
- `GET /health/db`

## 1) Install deps

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
```

## 2) Configure env

```bash
copy .env.example .env
```

Edit `.env` with your VM MySQL settings.

## 3) Prepare MySQL in VM (run in Xshell)

```sql
CREATE DATABASE IF NOT EXISTS paper_detect CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'paper'@'%' IDENTIFIED BY 'paper123';
GRANT ALL PRIVILEGES ON paper_detect.* TO 'paper'@'%';
FLUSH PRIVILEGES;
```

Also ensure MySQL allows remote access:
- `bind-address = 0.0.0.0`
- VM firewall opens `3306`

## 4) Start Flask

```bash
flask --app app.main:create_app run --host 0.0.0.0 --port 8000
```

## 5) Test DB and detector

```bash
curl http://127.0.0.1:8000/health/db
curl http://127.0.0.1:8000/health/detector
```

## 6) Create task (Windows PowerShell)

```powershell
$body = @{
  file_path = "E:\Graduation\Papers\test.docx"
  master_type = 1
  auto_start = $true
} | ConvertTo-Json

Invoke-RestMethod -Uri http://127.0.0.1:8000/api/tasks -Method Post -ContentType "application/json" -Body $body
```

## 7) Query task by id (Windows PowerShell)

```powershell
$taskId = "replace-with-task-id"
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/tasks/$taskId" -Method Get
```
