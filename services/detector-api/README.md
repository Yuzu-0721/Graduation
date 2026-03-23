# Detector API (C#)

This service wraps the existing `PaperFormatDetection.exe` as an HTTP API.

## Endpoints

- `GET /health`
- `POST /detect`
- `POST /rules/reload` (hook for future hot-rule reload)

## detect payload

```json
{
  "filePath": "E:\\Graduation\\Papers\\sample.docx",
  "masterType": 1
}
```

- `masterType`: `0` = 学术型硕士, `1` = 专业学位硕士

## Run

1. Install .NET SDK 8+
2. From this folder run:

```bash
dotnet restore
dotnet run --project DetectorApi.csproj --urls http://127.0.0.1:5205
```

## Config

`appsettings.json`:

- `Detector:ExecutablePath`
- `Detector:WorkingDirectory`
- `Detector:TimeoutSeconds`

Both paths are resolved from the API runtime folder.
