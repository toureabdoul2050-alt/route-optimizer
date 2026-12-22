from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Stop:
    id: str
    lat: float
    lon: float
    demand: int = 1  # parcels or volume units


def haversine_km(a: Stop, b: Stop) -> float:
    """Great-circle distance between two stops, in kilometres."""
    r = 6371.0
    p1, p2 = math.radians(a.lat), math.radians(b.lat)
    dp, dl = p2 - p1, math.radians(b.lon - a.lon)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def route_distance(depot: Stop, route: list[Stop]) -> float:
    """Total distance depot -> stops -> depot."""
    points = [depot, *route, depot]
    return sum(haversine_km(points[i], points[i + 1]) for i in range(len(points) - 1))


def _nearest_neighbour(depot: Stop, stops: list[Stop]) -> list[Stop]:
    remaining, route, current = list(stops), [], depot
    while remaining:
        nxt = min(remaining, key=lambda s: haversine_km(current, s))
        route.append(nxt)
        remaining.remove(nxt)
        current = nxt
    return route


def _two_opt(depot: Stop, route: list[Stop]) -> list[Stop]:
    """Remove crossings: reverse segments while it shortens the route."""
    best, improved = route[:], True
    while improved:
        improved = False
        for i in range(len(best) - 1):
            for j in range(i + 1, len(best)):
                candidate = best[:i] + best[i : j + 1][::-1] + best[j + 1 :]
                if route_distance(depot, candidate) + 1e-9 < route_distance(depot, best):
                    best, improved = candidate, True
    return best


def _assign(depot: Stop, stops: list[Stop], drivers: int, capacity: int) -> list[list[Stop]]:
    """Sweep assignment: sort stops by angle around the depot, fill drivers up to capacity."""
    if sum(s.demand for s in stops) > drivers * capacity:
        raise ValueError("Total demand exceeds fleet capacity")
    by_angle = sorted(stops, key=lambda s: math.atan2(s.lat - depot.lat, s.lon - depot.lon))
    target = math.ceil(len(stops) / drivers)
    groups: list[list[Stop]] = [[] for _ in range(drivers)]
    g, load = 0, 0
    for s in by_angle:
        if groups[g] and (load + s.demand > capacity or len(groups[g]) >= target) and g < drivers - 1:
            g, load = g + 1, 0
        if load + s.demand > capacity:
            raise ValueError(f"Stop {s.id} does not fit any remaining driver")
        groups[g].append(s)
        load += s.demand
    return groups


def plan_routes(depot: Stop, stops: list[Stop], drivers: int, capacity: int = 10**9) -> list[list[Stop]]:
    """Assign stops to drivers, then order each route (nearest neighbour + 2-opt)."""
    if drivers < 1:
        raise ValueError("Need at least one driver")
    groups = _assign(depot, stops, drivers, capacity)
    return [_two_opt(depot, _nearest_neighbour(depot, g)) if g else [] for g in groups]
