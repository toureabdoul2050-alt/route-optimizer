import pytest

from route_optimizer import Stop, plan_routes, route_distance

DEPOT = Stop("D", 46.81, -71.21, 0)
STOPS = [Stop(f"S{i}", 46.81 + 0.02 * (i % 4), -71.21 + 0.03 * (i // 4), 1) for i in range(1, 13)]


def test_every_stop_visited_once():
    routes = plan_routes(DEPOT, STOPS, drivers=3)
    visited = [s.id for r in routes for s in r]
    assert sorted(visited) == sorted(s.id for s in STOPS)


def test_capacity_respected():
    routes = plan_routes(DEPOT, STOPS, drivers=3, capacity=4)
    assert all(sum(s.demand for s in r) <= 4 for r in routes)


def test_capacity_too_small_raises():
    with pytest.raises(ValueError):
        plan_routes(DEPOT, STOPS, drivers=2, capacity=3)


def test_two_opt_not_worse_than_file_order():
    route = plan_routes(DEPOT, STOPS, drivers=1)[0]
    assert route_distance(DEPOT, route) <= route_distance(DEPOT, STOPS) + 1e-9
