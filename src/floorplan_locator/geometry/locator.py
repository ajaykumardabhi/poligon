from shapely.geometry import Point
from shapely.prepared import prep
from shapely.strtree import STRtree


class FloorPlanLocator:
    def __init__(self, rooms):
        self.rooms = rooms
        self.geoms = [r.polygon for r in rooms]

        # Build spatial index
        self.tree = STRtree(self.geoms)

        # Prepared geometries (faster contains checks)
        self.prep = [prep(g) for g in self.geoms]
        self.area = [g.area for g in self.geoms]
        self.centroid = [g.centroid for g in self.geoms]

    def _query_indices(self, geom):
        """
        Returns a list of integer indices into self.geoms.
        Works whether STRtree.query returns indices or geometries.
        """
        hits = self.tree.query(geom)

        # Case 1: returns indices (numpy.int64 / int)
        if len(hits) > 0 and isinstance(hits[0], (int,)):
            return [int(x) for x in hits]

        # Case 1b: returns numpy ints (numpy.int64 etc.)
        # numpy ints are not 'int' in isinstance check above, so convert safely:
        try:
            # If it's an array of numbers, this will work
            return [int(x) for x in hits]
        except Exception:
            pass

        # Case 2: returns geometries
        idxs = []
        for h in hits:
            for i, g in enumerate(self.geoms):
                if h.equals(g):
                    idxs.append(i)
                    break
        return idxs


    def locate(self, x, y, snap_tolerance=0.0):
        p = Point(x, y)

        # A) inside polygon
        inside_idxs = []
        for i in self._query_indices(p):
            if self.prep[i].contains(p):
                inside_idxs.append(i)

        if inside_idxs:
            # overlap priority: smallest area
            best = min(inside_idxs, key=lambda i: self.area[i])
            return self.rooms[best], "inside", 0.0

        # B) near edge
        if snap_tolerance and snap_tolerance > 0:
            region = p.buffer(snap_tolerance)
            best_i = None
            best_d = None

            for i in self._query_indices(region):
                d = p.distance(self.geoms[i].boundary)
                if d <= snap_tolerance:
                    if best_d is None or d < best_d:
                        best_d = d
                        best_i = i
                    elif best_d is not None and abs(d - best_d) < 1e-9:
                        # tie-break: smallest area
                        if self.area[i] < self.area[best_i]:
                            best_i = i

            if best_i is not None:
                return self.rooms[best_i], "near_edge", float(best_d)

        return None