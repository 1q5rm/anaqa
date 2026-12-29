import logging
import os
import secrets
import threading
from datetime import datetime, timezone

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

API_TOKEN = os.environ.get("ANAQA_API_TOKEN", "")
if len(API_TOKEN) < 32:
    raise SystemExit("ANAQA_API_TOKEN مفقود أو أقصر من 32 حرفاً")

app = FastAPI(title="Anaqa AI Trader API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://1q5rm.github.io"],
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)

lock = threading.RLock()
state = {"running": False, "analysis_status": "جاهز", "last_update": None}
engine = None


def authenticate(authorization: str = Header("")):
    # مقارنة ثابتة الزمن لا تكشف الرمز تدريجياً
    if not secrets.compare_digest(authorization.encode(), f"Bearer {API_TOKEN}".encode()):
        raise HTTPException(401, "Unauthorized")


def connect_engine(instance):
    """المحرك كائن فيه start() و stop() و get_status() -> dict"""
    global engine
    engine = instance


def set_running(running: bool):
    with lock:
        if engine is None:
            raise HTTPException(503, "Engine not connected")
        if state["running"] != running:
            try:
                engine.start() if running else engine.stop()
            except Exception:
                logging.exception("engine command failed")
                raise HTTPException(502, "Engine command failed")
            state.update(
                running=running,
                analysis_status="مراقبة السوق" if running else "متوقف",
                last_update=datetime.now(timezone.utc).isoformat(),
            )
        return {"success": True, "running": running}


@app.post("/api/engine/start", dependencies=[Depends(authenticate)])
def start_engine():
    return set_running(True)


@app.post("/api/engine/stop", dependencies=[Depends(authenticate)])
def stop_engine():
    return set_running(False)


@app.get("/api/engine/status", dependencies=[Depends(authenticate)])
def get_status():
    with lock:
        data = engine.get_status() if engine is not None else {}
        return {**data, **state, "engine_connected": engine is not None}


@app.get("/health")
def health():
    return {"service": "Anaqa AI Trader", "online": True}


if __name__ == "__main__":
    # خلف وسيط HTTPS (مثل Caddy أو Nginx) وليس مكشوفاً مباشرة
    uvicorn.run(app, host="127.0.0.1", port=8000)
