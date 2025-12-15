
from dataclasses import dataclass
from shapely.geometry import Polygon

@dataclass(frozen=True)
class Room:
    room_id: str
    name: str
    polygon: Polygon
    meta: dict | None = None
