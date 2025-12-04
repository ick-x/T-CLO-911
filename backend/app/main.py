from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import pathlib, time

BASE = pathlib.Path(__file__).resolve().parent
STATIC_DIR = BASE / "static"
LOG_STORE = BASE / "logs.json"

app = FastAPI(title="Micro-Honeypot Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure logs file exists
if not LOG_STORE.exists():
    LOG_STORE.write_text("[]", encoding="utf-8")

# Serve static dashboard
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

def append_log(entry: dict):
    import json
    logs = json.loads(LOG_STORE.read_text(encoding="utf-8"))
    logs.append(entry)
    # keep last 500 entries
    logs = logs[-500:]
    LOG_STORE.write_text(json.dumps(logs, indent=2), encoding="utf-8")

@app.post("/logs")
async def receive_logs(request: Request):
    payload = await request.json()
    payload.setdefault("received_at", time.time())
    append_log(payload)
    return {"status": "ok"}

@app.get("/stats")
async def stats():
    import json, collections
    logs = json.loads(LOG_STORE.read_text(encoding="utf-8"))
    total = len(logs)
    top_ips = collections.Counter([l.get("ip") for l in logs]).most_common(10)
    top_services = collections.Counter([l.get("service") for l in logs]).most_common()
    sample = logs[-50:]
    return {"total": total, "top_ips": top_ips, "top_services": top_services, "recent": sample}

@app.get("/")
async def index():
    html = (STATIC_DIR / "index.html").read_text(encoding="utf-8")
    return HTMLResponse(html)
