from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from proxmoxer import ProxmoxAPI
import os
from dotenv import load_dotenv
import uvicorn


app = FastAPI(title="Beelink S12 Monitor API")

# prevent blockege by browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- CONFIGURATION ---
load_dotenv()
PVE_IP = os.getenv("PVE_IP")
USER_ID = os.getenv("PVE_USER")
TOKEN_ID = os.getenv("PVE_TOKEN_ID")
TOKEN_SECRET = os.getenv("PVE_TOKEN_SECRET")

proxmox = ProxmoxAPI(
    PVE_IP, 
    user=USER_ID, 
    token_name=TOKEN_ID, 
    token_value=TOKEN_SECRET, 
    verify_ssl=False
)



class ServerData(BaseModel):
    cpu: float
    ram_percent: float
    storage: float
    uptime_hours: float


@app.get("/stats")
async def get_stats():
    try:
        node_status = proxmox.nodes("pve").status.get()
        
        uptime_val = round(node_status['uptime'] / 3600, 1)
        cpu_val = round(node_status['cpu'] * 100, 1)

        mem_used = node_status['memory']['used']
        mem_total = node_status['memory']['total']
        ram_val = round((mem_used / mem_total) * 100, 1)
        
        return {
            "cpu": cpu_val,
            "ram_percent": ram_val,
            "uptime_hours": uptime_val
        }

    except Exception as e:
        return {
            "error_type": type(e).__name__,
            "error_message": str(e),
            "hint": "Check if IP and API Token are 100% correct."
        }