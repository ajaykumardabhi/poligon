
from floorplan_locator.io.loaders import load_rooms_from_json
from floorplan_locator.geometry.locator import FloorPlanLocator

rooms = load_rooms_from_json("examples/sample_rooms.json")
locator = FloorPlanLocator(rooms)

points = [(50,30),(100,30),(95,30),(500,500)]
for p in points:
    print(p, locator.locate(p[0],p[1],10))
