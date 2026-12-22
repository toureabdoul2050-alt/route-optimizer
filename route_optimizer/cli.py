"""Command line: python -m route_optimizer.cli stops.csv --drivers 3 --capacity 40"""
from __future__ import annotations

import argparse
import csv

from .core import Stop, plan_routes, route_distance


def load_csv(path: str) -> tuple[Stop, list[Stop]]:
    with open(path, newline="", encoding="utf-8") as f:
        rows = [Stop(r["id"], float(r["lat"]), float(r["lon"]), int(r.get("demand") or 1)) for r in csv.DictReader(f)]
    return rows[0], rows[1:]  # first row is the depot


def naive_distance(depot: Stop, stops: list[Stop], drivers: int) -> float:
    """Baseline: stops split in file order, visited in file order."""
    size = -(-len(stops) // drivers)
    return sum(route_distance(depot, stops[i : i + size]) for i in range(0, len(stops), size))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv")
    p.add_argument("--drivers", type=int, default=2)
    p.add_argument("--capacity", type=int, default=10**9)
    a = p.parse_args()
    depot, stops = load_csv(a.csv)
    routes = plan_routes(depot, stops, a.drivers, a.capacity)
    total = 0.0
    for i, r in enumerate(routes, 1):
        d = route_distance(depot, r)
        total += d
        print(f"Driver {i}: {' -> '.join(s.id for s in r)}  ({d:.1f} km, {sum(s.demand for s in r)} units)")
    base = naive_distance(depot, stops, a.drivers)
    print(f"Total: {total:.1f} km  vs  {base:.1f} km in file order ({(1 - total / base) * 100:.0f}% shorter)")


if __name__ == "__main__":
    main()
