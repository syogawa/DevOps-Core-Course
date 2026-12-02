import os                                                     # for system
import platform                                               # for system 
from flask import Flask, request, jsonify
import json                 
import socket                                                 # for hostname 
import logging                                                
from datetime import timezone, datetime, timedelta           # for runtime

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)

app = Flask(__name__)

START_TIME = datetime.now(timezone.utc)

SERVICE = {
    "name": "devop",
    "version": "1.0",
    "description": "api with system and runtime info",
    "framework": "flask"
}

SYSTEM = {
    "hostname": socket.gethostname(),
    "platform": platform.system(),
    "platform_version": platform.version(),
    "architecture": platform.machine(),
    "cpu_count": os.cpu_count(),
    "python_version": platform.python_version() 
}

ENDPOINTS =  [
    {
        "path": "/",
        "method": "GET",
        "description": "Returns service, system, runtime, request info, and available endpoints"
    },
    {
        "path": "/health",
        "method": "GET",
        "description": "Returns system's status"
    }
]


# RUNTIME
def get_uptime():
    now = datetime.now(timezone.utc)
    total_seconds = int((now - START_TIME).total_seconds())

    # Разбиваем секунды на часы, минуты и оставшиеся секунды
    minutes, seconds = divmod(total_seconds, 60)
    hours, minutes = divmod(minutes, 60)
    days, hours = divmod(hours, 24)

    parts = []
    if days > 0:
        parts.append(f"{days} day" + ("s" if days != 1 else ""))
    if hours > 0:
        parts.append(f"{hours} hour" + ("s" if hours != 1 else ""))
    if minutes > 0:
        parts.append(f"{minutes} minute" + ("s" if minutes != 1 else ""))
    if seconds > 0 or not parts:  # показываем секунды, если прошло меньше минуты
        parts.append(f"{seconds} second" + ("s" if seconds != 1 else ""))


    return {
        "uptime_seconds": total_seconds,
        "uptime_human": ", ".join(parts),
        "current_time": now.isoformat(),
        "timezone": "UTC"
    }


    

@app.route("/")
def index():
    return jsonify(
        {
            "service": SERVICE,    
            "system": SYSTEM,
            "runtime": get_uptime(),
            "request": {
            "client_ip": request.remote_addr,
            "user_agent": request.headers.get("User-Agent", "Unknown"),
            "method": request.method,
            "path": request.path,
        },
            "endpoints": ENDPOINTS
        }
        ), 200

@app.route("/health")
def health():
    runtime = get_uptime()

    return jsonify(
        {
            "status": "ok",
            "timestamp": runtime["current_time"],
            "uptime_seconds": runtime["uptime_seconds"]
        }
    ), 200

@app.errorhandler(404)
def not_found(error):
    logger.warning("404 not found: %s", error)
    return jsonify(
        {
            "status": 404,
            "error": "not found"
        }
    ), 404

@app.errorhandler(500)
def internal_error(error):
    logger.warning("500 internal error: %s", error)
    return jsonify(
        {
            "status": 500,
            "error": "internal error"
        }
    ), 500

if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 5000))
    debug = os.getenv("DEBUG", "False").lower() == "true"

    app.run(host=host, port=port, debug=debug)