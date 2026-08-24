import random
from fastapi import APIRouter
from database import get_db
from schemas import DetectionIn, SOSIn
from detector import detect_survivors
from engine import compute_priority, assign_best_asset
from ws_manager import manager

router = APIRouter()

# ---------- Survivors / Detection (Phase 3 first-target flow) ----------
@router.post("/detect")
async def detect(payload: DetectionIn):
    detections = detect_survivors()  # mock/YOLO, no image upload wired yet
    severity = payload.severity if payload.severity is not None else round(random.uniform(3, 10), 1)
    risk = payload.risk if payload.risk is not None else round(random.uniform(2, 10), 1)
    isolation = payload.isolation if payload.isolation is not None else round(random.uniform(1, 10), 1)
    waiting_time = payload.waiting_time if payload.waiting_time is not None else round(random.uniform(0, 10), 1)

    with get_db() as db:
        nearest_dist = 5.0  # placeholder until real asset distance is known
        score, level = compute_priority(severity, risk, isolation, waiting_time, nearest_dist)
        cur = db.execute(
            """INSERT INTO survivors (lat,lng,severity,risk,isolation,waiting_time,distance,priority_score,priority_level)
               VALUES (?,?,?,?,?,?,?,?,?)""",
            (payload.lat, payload.lng, severity, risk, isolation, waiting_time, nearest_dist, score, level)
        )
        survivor_id = cur.lastrowid

    asset_id = assign_best_asset(survivor_id, payload.lat, payload.lng)

    result = {
        "survivor_id": survivor_id, "priority_score": score, "priority_level": level,
        "assigned_asset_id": asset_id, "detection_confidence": detections[0]["confidence"]
    }
    await manager.broadcast({"type": "survivor_detected", **result})
    return result

@router.get("/survivors")
def list_survivors():
    with get_db() as db:
        return [dict(r) for r in db.execute("SELECT * FROM survivors ORDER BY priority_score DESC").fetchall()]

# ---------- Assets ----------
@router.get("/assets")
def list_assets():
    with get_db() as db:
        return [dict(r) for r in db.execute("SELECT * FROM assets").fetchall()]

# ---------- Missions ----------
@router.get("/missions")
def list_missions():
    with get_db() as db:
        return [dict(r) for r in db.execute("SELECT * FROM missions ORDER BY id DESC").fetchall()]

@router.get("/missions/history")
def mission_history():
    """Rescue Memory (Phase 8)"""
    with get_db() as db:
        rows = db.execute("SELECT * FROM missions WHERE status='completed' ORDER BY id DESC").fetchall()
        return [dict(r) for r in rows]

# ---------- SOS ----------
@router.post("/sos")
async def create_sos(payload: SOSIn):
    with get_db() as db:
        cur = db.execute(
            "INSERT INTO sos_alerts (lat,lng,message) VALUES (?,?,?)",
            (payload.lat, payload.lng, payload.message)
        )
        sos_id = cur.lastrowid
    await manager.broadcast({"type": "sos_alert", "id": sos_id, "lat": payload.lat, "lng": payload.lng, "message": payload.message})
    return {"id": sos_id, "status": "received"}

@router.get("/sos")
def list_sos():
    with get_db() as db:
        return [dict(r) for r in db.execute("SELECT * FROM sos_alerts ORDER BY id DESC").fetchall()]

# ---------- Dashboard (Phase 7) ----------
@router.get("/dashboard/summary")
def dashboard_summary():
    with get_db() as db:
        survivors = db.execute("SELECT status, COUNT(*) c FROM survivors GROUP BY status").fetchall()
        assets = db.execute("SELECT status, COUNT(*) c FROM assets GROUP BY status").fetchall()
        missions = db.execute("SELECT status, COUNT(*) c FROM missions GROUP BY status").fetchall()
        return {
            "survivors_by_status": {r["status"]: r["c"] for r in survivors},
            "assets_by_status": {r["status"]: r["c"] for r in assets},
            "missions_by_status": {r["status"]: r["c"] for r in missions},
        }
