# API documentation

## Base URL

Local development: `http://localhost:8000/api/v1` (configurable with `API_V1_PREFIX`). FastAPI's generated interactive docs are served at `/docs`.

## Health

`GET /health`

Returns HTTP 200 when the API process is responding:

```json
{"status":"ok","service":"workforceai-api"}
```

This is a process health check only; it does not check a database because database functionality is not part of Milestone 1.
