# router.py
# Core routing engine using Dijkstra's algorithm and A* heuristic
# Supports pluggable objectives: time, distance, money (toll), eco

import heapq
import math
import networkx as nx

from graph_loader import time_cost, distance_cost, money_cost, eco_cost


# ─────────────────────────────────────────────
# MANUAL DIJKSTRA (from scratch — shows DSA)
# ─────────────────────────────────────────────

def dijkstra(G, src, dst, cost_fn=time_cost):
    """
    Dijkstra's Shortest Path Algorithm.
    Uses a Min-Heap (Priority Queue) to always expand the cheapest node first.

    Data Structures Used:
    - dist{}   : best known cost to each node (like a distance table)
    - prev{}   : tracks parent node for path reconstruction
    - heap     : min-heap priority queue → always pop the smallest

    Time Complexity: O((V + E) log V)
    Space Complexity: O(V)

    Args:
        G        : directed graph (DiGraph)
        src      : source node name (string)
        dst      : destination node name (string)
        cost_fn  : function(edge_attrs) → float cost

    Returns:
        path (list of nodes), total_cost (float)
    """
    # Step 1: Initialize distances to infinity for all nodes
    dist = {node: float('inf') for node in G.nodes()}
    dist[src] = 0.0

    # Step 2: Track parent for path reconstruction
    prev = {node: None for node in G.nodes()}

    # Step 3: Min-heap → (cost_so_far, node)
    heap = [(0.0, src)]

    visited = set()

    while heap:
        # Step 4: Pop node with smallest cost
        curr_cost, curr_node = heapq.heappop(heap)

        if curr_node in visited:
            continue
        visited.add(curr_node)

        # Early exit if we reached destination
        if curr_node == dst:
            break

        # Step 5: Relax all outgoing edges
        for neighbor in G.successors(curr_node):
            edge_attrs = G[curr_node][neighbor]
            edge_cost = cost_fn(edge_attrs)
            new_cost = curr_cost + edge_cost

            if new_cost < dist[neighbor]:
                dist[neighbor] = new_cost
                prev[neighbor] = curr_node
                heapq.heappush(heap, (new_cost, neighbor))

    # Step 6: Reconstruct path by tracing prev[] backwards
    if dist[dst] == float('inf'):
        return [], float('inf')  # No path found

    path = []
    cur = dst
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()

    return path, dist[dst]


# ─────────────────────────────────────────────
# A* HEURISTIC — straight-line distance
# ─────────────────────────────────────────────

def haversine_m(lat1, lon1, lat2, lon2):
    """
    Calculates straight-line distance between two lat/lon points (metres).
    Used as an admissible heuristic for A* (never overestimates).
    """
    R = 6_371_000  # Earth radius in metres
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    return 2 * R * math.asin(math.sqrt(a))


def astar(G, src, dst, cost_fn=time_cost, max_speed_kph=80):
    """
    A* Shortest Path Algorithm.
    Faster than Dijkstra on spatial graphs because it uses a heuristic
    to prioritise nodes geometrically closer to the destination.

    f(n) = g(n) + h(n)
    - g(n): actual cost from src to n (same as Dijkstra)
    - h(n): estimated cost from n to dst (heuristic — straight-line)

    Args:
        G             : directed graph
        src, dst      : source and destination node names
        cost_fn       : pluggable cost function
        max_speed_kph : for time heuristic (assume max possible speed)

    Returns:
        path (list), total_cost (float)
    """
    max_mps = max_speed_kph * 1000 / 3600  # convert to m/s

    def get_coords(node):
        """Get lat/lon for a node from one of its edges."""
        for u, v, attrs in G.out_edges(node, data=True):
            return attrs["lat_u"], attrs["lon_u"]
        for u, v, attrs in G.in_edges(node, data=True):
            return attrs["lat_v"], attrs["lon_v"]
        return (0, 0)

    def heuristic(n):
        lat_n, lon_n = get_coords(n)
        lat_d, lon_d = get_coords(dst)
        straight_dist = haversine_m(lat_n, lon_n, lat_d, lon_d)
        return straight_dist / max_mps  # optimistic time estimate

    g = {node: float('inf') for node in G.nodes()}
    g[src] = 0.0
    prev = {node: None for node in G.nodes()}
    heap = [(heuristic(src), 0.0, src)]
    visited = set()

    while heap:
        f, curr_g, curr_node = heapq.heappop(heap)
        if curr_node in visited:
            continue
        visited.add(curr_node)
        if curr_node == dst:
            break
        for neighbor in G.successors(curr_node):
            edge_attrs = G[curr_node][neighbor]
            new_g = curr_g + cost_fn(edge_attrs)
            if new_g < g[neighbor]:
                g[neighbor] = new_g
                prev[neighbor] = curr_node
                f_new = new_g + heuristic(neighbor)
                heapq.heappush(heap, (f_new, new_g, neighbor))

    if g[dst] == float('inf'):
        return [], float('inf')

    path = []
    cur = dst
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return path, g[dst]


# ─────────────────────────────────────────────
# OBJECTIVE SELECTOR
# ─────────────────────────────────────────────

def shortest_path(G, src, dst, objective="time"):
    """
    Selects the appropriate cost function for the requested objective
    and runs Dijkstra (or A* for time).

    Objectives:
    - "time"     → fastest (A* with time heuristic)
    - "distance" → shortest (Dijkstra on distance_m)
    - "money"    → cheapest toll (Dijkstra on toll count)
    - "eco"      → eco-friendly (Dijkstra on eco cost)
    """
    cost_map = {
        "time":     time_cost,
        "distance": distance_cost,
        "money":    money_cost,
        "eco":      eco_cost,
    }

    if objective not in cost_map:
        raise ValueError(f"Unknown objective '{objective}'. Choose: {list(cost_map.keys())}")

    cfn = cost_map[objective]

    if objective == "time":
        return astar(G, src, dst, cost_fn=cfn)
    else:
        return dijkstra(G, src, dst, cost_fn=cfn)


# ─────────────────────────────────────────────
# PATH COST CALCULATOR
# ─────────────────────────────────────────────

def path_cost(G, path, cost_fn):
    """Sums the cost of all edges along a path."""
    return sum(cost_fn(G[u][v]) for u, v in zip(path[:-1], path[1:]))
