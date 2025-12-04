Micro-Honeypot Cloud - POC
==========================

What is included
- backend/: FastAPI backend serving a tiny dashboard and receiving logs
- honeypot/: minimal honeypot (SSH fake + HTTP fake) that forwards events to backend
- docker-compose.yml to run both services

Quick start (Linux / macOS / WSL)
1) Build and run:
   docker compose up --build

2) Open the dashboard:
   http://localhost:8000/

3) Interact with the honeypot:
   - HTTP: curl http://localhost:8080/
   - SSH: try connecting to port 2222 (will not authenticate, only logs): ssh -p 2222 127.0.0.1

Notes
- For the hackathon demo, ports are mapped to host 2222 (SSH) and 8080 (HTTP).
- Logs are stored in backend/logs.json and displayed on the dashboard.
- This POC is intentionally minimal and intended for demonstration/education only. Do not use as production honeypot.
