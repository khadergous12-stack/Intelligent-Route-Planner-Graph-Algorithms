# data_builder.py
# Builds a synthetic city road network CSV for the Route Planner
# Represents a 5x5 grid of city intersections (nodes) connected by roads (edges)

import csv
import math

def write_grid(n=5, spacing_m=300):
    """
    Creates an n x n grid of city nodes.
    Each node is named N{row}_{col}.
    Edges represent roads between adjacent nodes.
    Includes:
    - Standard residential roads (both directions)
    - A fast toll avenue across row 2
    - A one-way shortcut diagonal
    """
    rows = []

    # Helper to generate node name
    node_id = lambda i, j: f"N{i}_{j}"

    # Assign fake lat/lon coordinates (Bangalore area approximation)
    coords = {}
    for i in range(n):
        for j in range(n):
            lat = 12.90 + i * 0.002
            lon = 77.50 + j * 0.002
            coords[node_id(i, j)] = (lat, lon)

    def add(u, v, dist, speed, toll, one_way, cls):
        lat_u, lon_u = coords[u]
        lat_v, lon_v = coords[v]
        rows.append([u, v, lat_u, lon_u, lat_v, lon_v, dist, speed, toll, one_way, cls])

    # Standard bi-directional residential roads
    for i in range(n):
        for j in range(n):
            if j + 1 < n:
                u = node_id(i, j); v = node_id(i, j + 1)
                add(u, v, spacing_m, 40, 0, 0, "residential")
                add(v, u, spacing_m, 40, 0, 0, "residential")
            if i + 1 < n:
                u = node_id(i, j); v = node_id(i + 1, j)
                add(u, v, spacing_m, 35, 0, 0, "residential")
                add(v, u, spacing_m, 35, 0, 0, "residential")

    # Fast primary avenue with toll across row 2 (like a highway)
    for j in range(n - 1):
        u = node_id(2, j); v = node_id(2, j + 1)
        add(u, v, spacing_m, 70, 1, 0, "primary")
        add(v, u, spacing_m, 70, 1, 0, "primary")

    # One-way diagonal shortcut (like a flyover or underpass)
    add(node_id(0, 0), node_id(1, 1), int(spacing_m * 1.4), 50, 0, 1, "link")

    # Write to CSV
    with open("roads.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["u", "v", "lat_u", "lon_u", "lat_v", "lon_v",
                    "distance_m", "speed_kph", "toll", "one_way", "road_class"])
        w.writerows(rows)

    print(f"✅ roads.csv created with {len(rows)} edges and {n*n} nodes.")
    print(f"   Nodes: N0_0 to N{n-1}_{n-1}")
    print(f"   Includes: residential roads, toll primary avenue, one-way shortcut")

if __name__ == "__main__":
    write_grid()
