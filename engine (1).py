"""
Core rescue intelligence: priority scoring, asset assignment, and the
simulation step that moves assets, drains battery, and completes missions.
"""
import math, random
from datetime import datetime
from database import get_db

# ---------- Priority scoring (Phase 4) ----------
def compute_priority(severity, risk, isolation, waiting_time, distance):
    """Weighted score -> CRITICAL/HIGH/MEDIUM/LOW"""
    score = (severity * 0.35 + risk * 0.25 + isolation * 0.2 +
             waiting_time * 0.1 + (10 - min(distance, 10)) * 0.1)
    score = round(score, 2)
    if score >= 8:
        level = "CRITICAL"
    elif score >= 6:
        level = "HIGH"
    elif score >= 4:
        level = "MEDIUM"
    else:
        level = "LOW"
    return score, level

def haversine(lat1, lng1, lat2, lng2):
    R = 6371
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dphi/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * R * math.asin(math.sqrt(a))

# ---------- Asset assignment (Phase 6) ----------
def assign_best_asset(survivor_id, lat, lng):
    with get_db() as db:
        assets = db.execute(
            "SELECT * FROM assets WHERE status='idle' AND battery > 15"
        ).fetchall()
        if not assets:
            return None
        best = min(assets, key=lambda a: haversine(lat, lng, a["lat"], a["lng"]))
        dist = haversine(lat, lng, best["lat"], best["lng"])
        db.execute(
            "UPDATE assets SET status='enroute', assigned_survivor_id=? WHERE id=?",
            (survivor_id, best["id"])
        )
        db.execute(
            "UPDATE survivors SET status='assigned' WHERE id=?", (survivor_id,)
        )
        db.execute(
            "INSERT INTO missions (survivor_id, asset_id, distance) VALUES (?,?,?)",
            (survivor_id, best["id"], round(dist, 3))
        )
        return best["id"]

# ---------- Simulation step (Phase 5) ----------
def simulation_step():
    """Moves every enroute asset a step closer to its survivor; completes missions on arrival."""
    events = []
    with get_db() as db:
        assets = db.execute("SELECT * FROM assets WHERE status='enroute'").fetchall()
        for a in assets:
            survivor = db.execute(
                "SELECT * FROM survivors WHERE id=?", (a["assigned_survivor_id"],)
            ).fetchone()
            if not survivor:
                continue
            dlat, dlng = survivor["lat"] - a["lat"], survivor["lng"] - a["lng"]
            dist = math.hypot(dlat, dlng)
            step = a["speed"]
            new_battery = max(a["battery"] - random.uniform(0.5, 1.5), 0)

            if dist <= step or new_battery <= 0:
                # arrived (or battery died -> mission failed)
                outcome = "success" if new_battery > 0 else "failed"
                mission = db.execute(
                    "SELECT * FROM missions WHERE asset_id=? AND status='active'", (a["id"],)
                ).fetchone()
                if mission:
                    start = datetime.fromisoformat(mission["start_time"])
                    resp_time = (datetime.utcnow() - start).total_seconds()
                    db.execute(
                        "UPDATE missions SET status='completed', end_time=datetime('now'), response_time=?, outcome=? WHERE id=?",
                        (round(resp_time, 1), outcome, mission["id"])
                    )
                db.execute(
                    "UPDATE survivors SET status=? WHERE id=?",
                    ("rescued" if outcome == "success" else "waiting", survivor["id"])
                )
                db.execute(
                    "UPDATE assets SET lat=?, lng=?, battery=?, status='idle', assigned_survivor_id=NULL WHERE id=?",
                    (survivor["lat"], survivor["lng"], new_battery, a["id"])
                )
                events.append({"type": "mission_complete", "asset_id": a["id"],
                                "survivor_id": survivor["id"], "outcome": outcome})
            else:
                ratio = step / dist
                new_lat = a["lat"] + dlat * ratio
                new_lng = a["lng"] + dlng * ratio
                db.execute(
                    "UPDATE assets SET lat=?, lng=?, battery=? WHERE id=?",
                    (new_lat, new_lng, new_battery, a["id"])
                )
                events.append({"type": "asset_moved", "asset_id": a["id"],
                                "lat": new_lat, "lng": new_lng, "battery": round(new_battery, 1)})
    return events
