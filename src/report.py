# report.py
# Generates human-readable route summaries and saves output reports

import os
import json
from datetime import datetime
from graph_loader import time_cost, distance_cost, money_cost


# ─────────────────────────────────────────────
# ROUTE SUMMARY REPORT
# ─────────────────────────────────────────────

def format_time(seconds):
    """Converts seconds to a readable format."""
    if seconds < 60:
        return f"{seconds:.0f} sec"
    elif seconds < 3600:
        return f"{seconds / 60:.1f} min"
    else:
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        return f"{h}h {m}min"


def route_summary(G, path, objective, total_cost):
    """
    Prints a formatted route summary report.
    Shows: source, destination, algorithm, path sequence,
    distance, travel time, toll count, and comparison note.
    """
    if not path or len(path) < 2:
        print("❌ No path found between the given locations.")
        return {}

    # Recalculate all metrics regardless of objective
    total_time_sec  = sum(time_cost(G[u][v])     for u, v in zip(path[:-1], path[1:]))
    total_dist_m    = sum(distance_cost(G[u][v]) for u, v in zip(path[:-1], path[1:]))
    total_tolls     = sum(money_cost(G[u][v])    for u, v in zip(path[:-1], path[1:]))
    road_classes    = [G[u][v]["road_class"]     for u, v in zip(path[:-1], path[1:])]

    primary_count   = road_classes.count("primary")
    residential_count = road_classes.count("residential")

    summary = {
        "source":        path[0],
        "destination":   path[-1],
        "objective":     objective,
        "path":          path,
        "hops":          len(path) - 1,
        "distance_m":    round(total_dist_m, 1),
        "distance_km":   round(total_dist_m / 1000, 3),
        "time_sec":      round(total_time_sec, 1),
        "time_readable": format_time(total_time_sec),
        "tolls":         total_tolls,
        "primary_roads": primary_count,
        "residential_roads": residential_count,
        "optimized_cost": round(total_cost, 2),
    }

    objective_labels = {
        "time":     "⏱️  FASTEST ROUTE",
        "distance": "📏 SHORTEST ROUTE",
        "money":    "💰 CHEAPEST ROUTE (Lowest Toll)",
        "eco":      "🌿 ECO-FRIENDLY ROUTE",
        "weighted": "⚖️  BALANCED ROUTE (Weighted)"
    }

    print("\n" + "═" * 60)
    print(f"  🗺️  INTELLIGENT ROUTE PLANNER — ROUTE SUMMARY")
    print("═" * 60)
    print(f"  Objective   : {objective_labels.get(objective, objective)}")
    print(f"  Source      : {summary['source']}")
    print(f"  Destination : {summary['destination']}")
    print(f"  Generated   : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("─" * 60)
    print(f"  📍 ROUTE SEQUENCE ({len(path)} stops, {len(path)-1} road segments):")
    print(f"  {' → '.join(path)}")
    print("─" * 60)
    print(f"  📏 Total Distance  : {summary['distance_km']} km  ({summary['distance_m']} m)")
    print(f"  ⏱️  Travel Time     : {summary['time_readable']}  ({summary['time_sec']} sec)")
    print(f"  💰 Toll Gates      : {summary['tolls']} gate(s)")
    print(f"  🛣️  Road Breakdown  : {primary_count} primary, {residential_count} residential")
    print(f"  🎯 Optimized Cost  : {summary['optimized_cost']:.2f} (objective units)")
    print("═" * 60)

    return summary


def compare_routes(G, src, dst, paths_dict):
    """
    Compares multiple routes across objectives side by side.

    Args:
        paths_dict: {"time": path1, "distance": path2, ...}
    """
    print("\n" + "═" * 72)
    print("  📊  ROUTE COMPARISON TABLE")
    print("═" * 72)
    print(f"  {'Objective':<14} {'Distance':<12} {'Time':<12} {'Tolls':<8} {'Hops':<6} Path")
    print("─" * 72)

    for obj, (path, cost) in paths_dict.items():
        if not path:
            print(f"  {obj:<14} {'No path'}")
            continue
        t = sum(time_cost(G[u][v])     for u, v in zip(path[:-1], path[1:]))
        d = sum(distance_cost(G[u][v]) for u, v in zip(path[:-1], path[1:]))
        m = sum(money_cost(G[u][v])    for u, v in zip(path[:-1], path[1:]))
        short_path = " → ".join(path) if len(path) <= 6 else f"{path[0]} → ... → {path[-1]}"
        print(f"  {obj:<14} {d/1000:<12.3f} {format_time(t):<12} {int(m):<8} {len(path)-1:<6} {short_path}")

    print("═" * 72)


def save_report(summary, output_dir="outputs"):
    """Saves the route summary to a JSON file for GitHub proof."""
    os.makedirs(output_dir, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{output_dir}/route_{summary['objective']}_{ts}.json"
    with open(filename, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"\n💾 Report saved → {filename}")
    return filename
