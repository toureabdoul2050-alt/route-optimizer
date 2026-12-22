# route-optimizer

Plan delivery routes for a small fleet: split the day's stops between drivers, respect vehicle capacity, and order each route so drivers stop zig-zagging across the city.

I built this as a learning project after redesigning route planning in a real delivery operation, to understand the algorithms behind it.

## What it does

1. **Assigns stops to drivers** with a sweep around the depot, filling each driver up to capacity.
2. **Orders each route** with nearest neighbour, then improves it with 2-opt (removes crossings).
3. **Compares** the result with the naive plan (stops in file order).

On the sample of 12 stops around Québec City with 3 drivers:

```
Driver 1: Saint-Romuald -> Sainte-Foy -> Cap-Rouge -> L-Ancienne-Lorette  (34.7 km, 11 units)
Driver 2: Limoilou -> Beauport -> Montmorency -> Levis  (23.2 km, 13 units)
Driver 3: Vanier -> Lebourgneuf -> Val-Belair -> Charlesbourg  (37.8 km, 12 units)
Total: 95.7 km  vs  136.7 km in file order (30% shorter)
```

## Usage

```bash
python -m route_optimizer.cli examples/quebec_stops.csv --drivers 3 --capacity 14
```

CSV format: `id,lat,lon,demand`. The first row is the depot.

```python
from route_optimizer import Stop, plan_routes

depot = Stop("DEPOT", 46.81, -71.21)
routes = plan_routes(depot, stops, drivers=3, capacity=14)
```

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Limits and next steps

- Distances are straight-line (haversine), so a river or highway is ignored. Next: real road distances from OpenStreetMap (OSRM).
- No delivery time windows yet.
- Heuristics, not an exact solver: good routes fast, not guaranteed optimal. Next: compare with Google OR-Tools.

Pure Python, no dependencies.
