# multicriteria.py
# Advanced routing: weighted combination of objectives
# Also handles dynamic constraints: traffic, road closures

import networkx as nx
from graph_loader import time_cost, distance_cost, money_cost


# ─────────────────────────────────────────────
# WEIGHTED MULTI-CRITERIA ROUTING
# ─────────────────────────────────────────────

def weighted_cost(attrs, alpha=1.0, beta=0.0, gamma=0.0):
    """
    Combined cost function:
    cost = α * time + β * distance_km + γ * tolls

    Args:
        alpha : weight for time (seconds)
        beta  : weight for distance (kilometres)
        gamma : weight for toll gates
    """
    t = time_cost(attrs)
    d = distance_cost(attrs) / 1000.0  # convert metres → km
    m = money_cost(attrs)
    return alpha * t + beta * d + gamma * m


def route_weighted(G, src, dst, alpha=1.0, beta=0.2, gamma=5.0):
    """
    Finds a balanced route using a weighted combination of time, distance, and tolls.
    Good for users who want "fast but not too expensive."
    """
    import heapq

    dist = {n: float('inf') for n in G.nodes()}
    dist[src] = 0.0
    prev = {n: None for n in G.nodes()}
    heap = [(0.0, src)]
    visited = set()

    while heap:
        c, n = heapq.heappop(heap)
        if n in visited:
            continue
        visited.add(n)
        if n == dst:
            break
        for nb in G.successors(n):
            ec = weighted_cost(G[n][nb], alpha, beta, gamma)
            nc = c + ec
            if nc < dist[nb]:
                dist[nb] = nc
                prev[nb] = n
                heapq.heappush(heap, (nc, nb))

    if dist[dst] == float('inf'):
        return [], float('inf')

    path = []
    cur = dst
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return path, dist[dst]


# ─────────────────────────────────────────────
# K-SHORTEST PATHS
# ─────────────────────────────────────────────

def k_shortest_paths(G, src, dst, k=5):
    """
    Returns up to k different paths from src to dst ordered by travel time.
    Uses NetworkX's Yen's k-shortest simple paths algorithm.
    Useful for showing alternative route options.
    """
    try:
        paths = list(nx.shortest_simple_paths(
            G, src, dst,
            weight=lambda u, v, attrs: time_cost(attrs)
        ))[:k]
        return paths
    except nx.NetworkXNoPath:
        return []


# ─────────────────────────────────────────────
# PARETO OPTIMAL ROUTES
# ─────────────────────────────────────────────

def pareto_routes(G, src, dst, k=8):
    """
    Returns Pareto-optimal routes — i.e., no route is dominated on ALL criteria.
    A route is Pareto-optimal if no other route is strictly better in every objective.

    Objectives: (time, distance, tolls)
    """
    paths = k_shortest_paths(G, src, dst, k=k)
    if not paths:
        return []

    scored = []
    for path in paths:
        t = sum(time_cost(G[u][v])     for u, v in zip(path[:-1], path[1:]))
        d = sum(distance_cost(G[u][v]) for u, v in zip(path[:-1], path[1:]))
        m = sum(money_cost(G[u][v])    for u, v in zip(path[:-1], path[1:]))
        scored.append((path, (t, d, m)))

    # Pareto filter: remove routes dominated by another
    pareto = []
    for path, vec in scored:
        dominated = any(
            path2 != path and
            all(v2 <= v for v2, v in zip(vec2, vec)) and
            any(v2 < v  for v2, v in zip(vec2, vec))
            for path2, vec2 in scored
        )
        if not dominated:
            pareto.append((path, vec))

    return pareto


# ─────────────────────────────────────────────
# DYNAMIC CONSTRAINTS
# ─────────────────────────────────────────────

def apply_traffic(G, factor=1.4, road_class=None):
    """
    Simulates traffic by increasing traffic_factor on edges.
    Higher factor = slower travel time.

    Args:
        factor      : congestion multiplier (1.0 = normal, 1.5 = heavy)
        road_class  : only affect this road type, or None for all
    """
    count = 0
    for u, v, attrs in G.edges(data=True):
        if road_class is None or attrs.get("road_class") == road_class:
            G[u][v]["traffic_factor"] = factor
            count += 1
    print(f"🚦 Traffic applied (factor={factor}) to {count} edges"
          + (f" [{road_class}]" if road_class else " [all roads]"))


def close_road(G, u, v):
    """
    Simulates a road closure by removing an edge.
    (e.g., accident, construction, flood)
    """
    if G.has_edge(u, v):
        G.remove_edge(u, v)
        print(f"🚧 Road closed: {u} → {v}")
    else:
        print(f"⚠️  Edge {u}→{v} not found (already removed or doesn't exist)")


def reset_traffic(G):
    """Resets all traffic factors to 1.0 (no congestion)."""
    for u, v, attrs in G.edges(data=True):
        G[u][v]["traffic_factor"] = 1.0
    print("✅ Traffic reset to normal (factor=1.0)")
