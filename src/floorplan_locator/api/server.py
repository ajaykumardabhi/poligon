
from fastapi import FastAPI
from ..io.loaders import load_rooms_from_json
from ..geometry.locator import FloorPlanLocator

app = FastAPI()

rooms = load_rooms_from_json("examples/sample_rooms.json")
locator = FloorPlanLocator(rooms)

@app.post("/locate")
def locate(payload: dict):
    hit = locator.locate(payload["x"], payload["y"], payload.get("snap_tolerance", 0))
    if not hit:
        return {"hit": False}
    room, reason, dist = hit
    return {
        "hit": True,
        "room_id": room.room_id,
        "room_name": room.name,
        "reason": reason,
        "distance": dist
    }
