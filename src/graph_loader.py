# graph_loader.py
# Loads the CSV road network into a directed graph
# Defines pluggable cost functions for different routing objectives

import csv
import math
import networkx as nx


# ─────────────────────────────────────────────
# GRAPH LOADER
# ─────────────────────────────────────────────

def load_graph(csv_path="roads.csv"):
    """
    Reads roads.csv and builds a directed graph (DiGraph).
    Each edge stores: distance_m, speed_kph, toll, one_way,
    road_class, lat/lon, base_sec (travel time), traffic_factor.

    Data Structure: Adjacency List (via NetworkX DiGraph)
    """
    G = nx.DiGraph()

    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            u, v = row["u"], row["v"]
            attrs = {
                "lat_u": float(row["lat_u"]),
                "lon_u": float(row["lon_u"]),
                "lat_v": float(row["lat_v"]),
                "lon_v": float(row["lon_v"]),
                "distance_m":  float(row["distance_m"]),
                "speed_kph":   float(row["speed_kph"]),
                "toll":        int(row["toll"]),
                "one_way":     int(row["one_way"]),
                "road_class":  row["road_class"],
                "traffic_factor": 1.0  # dynamic: 1.0 = no congestion
            }
            # Pre-compute base travel time (seconds)
            attrs["base_sec"] = attrs["distance_m"] / (attrs["speed_kph"] * 1000 / 3600)
            G.add_edge(u, v, **attrs)

    return G


# ─────────────────────────────────────────────
# COST FUNCTIONS (pluggable objectives)
# ─────────────────────────────────────────────

def time_cost(e):
    """Fastest route: travel time adjusted by traffic factor."""
    return e["base_sec"] * e.get("traffic_factor", 1.0)

def distance_cost(e):
    """Shortest route: raw road distance in metres."""
    return e["distance_m"]

def money_cost(e):
    """Cheapest route: count of toll gates crossed."""
    return e["toll"]

def eco_cost(e):
    """
    Eco-friendly route: penalizes stop-start residential roads,
    favours primary roads (smoother flow = lower emissions).
    """
    cls = e["road_class"]
    factor = 0.85 if cls == "primary" else 1.0
    return time_cost(e) * factor


# ─────────────────────────────────────────────
# UTILITY: print adjacency list
# ─────────────────────────────────────────────

def print_adjacency_list(G, limit=8):
    """Prints a readable adjacency list of the first `limit` nodes."""
    print("\n📋 ADJACENCY LIST (sample):")
    print("-" * 60)
    for i, node in enumerate(list(G.nodes())[:limit]):
        neighbors = list(G.successors(node))
        print(f"  {node:10s} → {neighbors}")
    print(f"  ... ({G.number_of_nodes()} nodes, {G.number_of_edges()} edges total)")
    print("-" * 60)
