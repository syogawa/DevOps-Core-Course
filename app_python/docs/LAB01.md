# Lab 01 — Web Application & Observability

## 1. Framework Comparison

I chose **Flask 3.1** for this service because it provides the lowest overhead and minimal boilerplate for a simple REST API without needing heavy external dependencies.

| Framework | Footprint | Async Support | OpenAPI / Docs | Learning Curve | Verdict |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Flask 3.1** | Minimal (micro-framework) | Optional (via ASGI extensions) | Manual / third-party extensions | Low — simple and explicit | **Chosen** — ideal for a lightweight service |
| **FastAPI 0.136** | Medium (Starlette + Pydantic) | Native (ASGI) | Built-in (Swagger / ReDoc) | Medium — requires type annotations & async | Overkill for basic endpoints |
| **Django 5.2** | Heavy (full-stack batteries) | Partial / hybrid | Third-party (drf-spectacular) | High — rigid project structure | Too heavy for a microservice |

---

## 2. Proof of Work (CLI Captures)

### Main Endpoint (`GET /`)
```bash
$ curl -s http://localhost:5000/ | jq .
{
  "endpoints": [
    {
      "description": "Returns service, system, runtime, request info, and available endpoints",
      "method": "GET",
      "path": "/"
    },
    {
      "description": "Returns system's status",
      "method": "GET",
      "path": "/health"
    }
  ],
  "request": {
    "client_ip": "127.0.0.1",
    "method": "GET",
    "path": "/",
    "user_agent": "curl/8.18.0"
  },
  "runtime": {
    "current_time": "2026-12-02T19:49:10.252958+00:00",
    "timezone": "UTC",
    "uptime_human": "4 minutes, 46 seconds",
    "uptime_seconds": 286
  },
  "service": {
    "description": "api with system and runtime info",
    "framework": "flask",
    "name": "devop",
    "version": "1.0"
  },
  "system": {
    "architecture": "x86_64",
    "cpu_count": 16,
    "hostname": "bihayoa",
    "platform": "Linux",
    "platform_version": "#1 SMP PREEMPT_DYNAMIC Tue Oct  6 19:13:07 UTC 2026",
    "python_version": "3.14.4"
  }
}

$ curl -s http://localhost:5000/health | jq .
{
  "status": "ok",
  "timestamp": "2026-12-02T19:49:40.646034+00:00",
  "uptime_seconds": 317
}


$ curl -s -o /dev/null -w "HTTP %{http_code}\n" http://localhost:5000/nope
HTTP 404


$ PORT=8080 python3 app.py
2026-12-02 22:53:49 - INFO - 127.0.0.1 - - [02/Dec/2026 22:53:49] "GET /health HTTP/1.1" 200 -

$ curl -s http://localhost:8080/health | jq .
{
  "status": "ok",
  "timestamp": "2026-12-02T19:53:49.708554+00:00",
  "uptime_seconds": 32
}

3. Biggest Gotcha & Solution
I got stuck on implementing the system and runtime keys because it was my first time collecting OS-level metadata in Python. I solved this by following the lab hints and using Python's standard library modules (platform, socket, and os) alongside timezone-aware datetime objects (timezone.utc).