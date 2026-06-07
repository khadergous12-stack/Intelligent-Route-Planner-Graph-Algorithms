# test_routing.py
# pytest test suite for the Intelligent Route Planner
# Run: pytest test_routing.py -v

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "data"))

import pytest
from data_builder import write_grid
from graph_loader import load_graph, time_cost, distance_cost, money_cost
from traversal import bfs, dfs, is_reachable
from router import dijkstra, astar, shortest_path, path_cost
from multicriteria import route_weighted, pareto_routes


# ─────────────────────────────────────────────
# FIXTURES
# ─────────────────────────────────────────────

@pytest.fixture(scope="module")
def graph():
    """Build roads.csv and load graph once for all tests."""
    os.chdir(os.path.join(os.path.dirname(__file__), "data"))
    write_grid()
    os.chdir(os.path.dirname(__file__))
    G = load_graph(os.path.join("data", "roads.csv"))
    return G


# ─────────────────────────────────────────────
# TEST: GRAPH STRUCTURE
# ─────────────────────────────────────────────

def test_graph_has_nodes(graph):
    """Graph should have 25 nodes for a 5x5 grid."""
    assert graph.number_of_nodes() == 25

def test_graph_has_edges(graph):
    """Graph should have edges for roads."""
    assert graph.number_of_edges() > 40

def test_all_nodes_named_correctly(graph):
    """All nodes should follow the N{i}_{j} naming convention."""
    for node in graph.nodes():
        assert node.startswith("N"), f"Unexpected node name: {node}"


# ─────────────────────────────────────────────
# TEST: BFS / DFS
# ─────────────────────────────────────────────

def test_bfs_finds_path(graph):
    """BFS should find a path from N0_0 to N4_4."""
    visited, path = bfs(graph, "N0_0", "N4_4")
    assert len(path) > 0
    assert path[0] == "N0_0"
    assert path[-1] == "N4_4"

def test_dfs_finds_path(graph):
    """DFS should also find a path."""
    visited, path = dfs(graph, "N0_0", "N4_4")
    assert len(path) > 0
    assert path[-1] == "N4_4"

def test_bfs_visits_start(graph):
    """BFS visited list should include the start node."""
    visited, _ = bfs(graph, "N0_0")
    assert "N0_0" in visited

def test_reachability(graph):
    """All grid nodes should be reachable from N0_0."""
    assert is_reachable(graph, "N0_0", "N4_4")
    assert is_reachable(graph, "N0_0", "N2_2")


# ─────────────────────────────────────────────
# TEST: DIJKSTRA
# ─────────────────────────────────────────────

def test_dijkstra_returns_valid_path(graph):
    """Dijkstra should return a non-empty path."""
    path, cost = dijkstra(graph, "N0_0", "N4_4", cost_fn=time_cost)
    assert isinstance(path, list)
    assert len(path) >= 2
    assert path[0] == "N0_0"
    assert path[-1] == "N4_4"

def test_dijkstra_positive_cost(graph):
    """Total route cost must be positive."""
    path, cost = dijkstra(graph, "N0_0", "N4_4", cost_fn=distance_cost)
    assert cost > 0

def test_dijkstra_path_connected(graph):
    """Every consecutive pair in the path must be a valid edge."""
    path, _ = dijkstra(graph, "N0_0", "N4_4", cost_fn=time_cost)
    for u, v in zip(path[:-1], path[1:]):
        assert graph.has_edge(u, v), f"Missing edge {u}→{v} in path"


# ─────────────────────────────────────────────
# TEST: A* SEARCH
# ─────────────────────────────────────────────

def test_astar_finds_path(graph):
    """A* should find a path at least as good as Dijkstra."""
    path_a, cost_a = astar(graph, "N0_0", "N4_4", cost_fn=time_cost)
    path_d, cost_d = dijkstra(graph, "N0_0", "N4_4", cost_fn=time_cost)
    assert len(path_a) >= 2
    # A* cost should be within 1% of Dijkstra (both are optimal)
    assert abs(cost_a - cost_d) / max(cost_d, 1) < 0.01


# ─────────────────────────────────────────────
# TEST: OBJECTIVE ROUTING
# ─────────────────────────────────────────────

def test_fastest_vs_shortest(graph):
    """Fastest route should not be significantly longer in distance than shortest."""
    p_fast, _ = shortest_path(graph, "N0_0", "N4_4", objective="time")
    p_dist, _ = shortest_path(graph, "N0_0", "N4_4", objective="distance")
    fast_dist = path_cost(graph, p_fast, distance_cost)
    opt_dist  = path_cost(graph, p_dist, distance_cost)
    # Fastest route may be longer in distance, but not by more than 50%
    assert fast_dist <= opt_dist * 1.5

def test_cheapest_route_has_fewer_tolls(graph):
    """Cheapest route (money) should have ≤ tolls of fastest route."""
    p_cheap, _ = shortest_path(graph, "N0_0", "N4_4", objective="money")
    p_fast,  _ = shortest_path(graph, "N0_0", "N4_4", objective="time")
    tolls_cheap = path_cost(graph, p_cheap, money_cost)
    tolls_fast  = path_cost(graph, p_fast,  money_cost)
    assert tolls_cheap <= tolls_fast

def test_eco_route_exists(graph):
    """Eco route should return a valid path."""
    path, cost = shortest_path(graph, "N0_0", "N4_4", objective="eco")
    assert len(path) >= 2


# ─────────────────────────────────────────────
# TEST: MULTI-CRITERIA
# ─────────────────────────────────────────────

def test_weighted_route_is_valid(graph):
    """Weighted route should return a valid path."""
    path, cost = route_weighted(graph, "N0_0", "N4_4", alpha=1.0, beta=0.2, gamma=5.0)
    assert isinstance(path, list)
    assert len(path) >= 2

def test_pareto_routes_non_empty(graph):
    """Pareto-optimal routes should return at least one option."""
    pareto = pareto_routes(graph, "N0_0", "N4_4", k=5)
    assert len(pareto) >= 1

def test_pareto_routes_structure(graph):
    """Each Pareto result should be (path, (time, dist, toll))."""
    pareto = pareto_routes(graph, "N0_0", "N4_4", k=5)
    for path, (t, d, m) in pareto:
        assert isinstance(path, list)
        assert t >= 0 and d >= 0 and m >= 0


# ─────────────────────────────────────────────
# TEST: EDGE CASES
# ─────────────────────────────────────────────

def test_same_src_dst(graph):
    """Route from a node to itself should return single-node path."""
    path, cost = dijkstra(graph, "N2_2", "N2_2", cost_fn=time_cost)
    assert path == ["N2_2"] or cost == 0

def test_invalid_objective_raises(graph):
    """Invalid objective should raise ValueError."""
    with pytest.raises(ValueError):
        shortest_path(graph, "N0_0", "N4_4", objective="teleport")
