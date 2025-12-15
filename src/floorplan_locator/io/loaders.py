
import json
from shapely.geometry import Polygon
from ..models.room import Room

def load_rooms_from_json(path):
    data = json.load(open(path))
    rooms = []
    for r in data:
        rooms.append(Room(r["room_id"], r["name"], Polygon(r["polygon"]), r.get("meta")))
    return rooms
