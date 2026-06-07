#!/usr/bin/env python3
# main.py
# Intelligent Route Planner Using Graph Algorithms
# ─────────────────────────────────────────────────
# Entry point with interactive CLI menu
# Run: python main.py

import sys
import os

# Add src/ to path so imports work
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from graph_loader import load_graph, print_adjacency_list
from traversal import bfs, dfs
from router import shortest_path, path_cost
from multicriteria import route_weighted, pareto_routes, apply_traffic, close_road
from report import route_summary, compare_routes, save_report
from visualizer import draw_graph, draw_comparison


# ─────────────────────────────────────────────
# SETUP: build roads.csv if not present
# ─────────────────────────────────────────────

ROADS_CSV = os.path.join(os.path.dirname(__file__), "data", "roads.csv")

def ensure_data():
    if not os.path.exists(ROADS_CSV):
        print("⚙️  Building city road network...")
        sys.path.insert(0, os.path.join(os.path.dirname(__file__), "data"))
        from data_builder import write_grid
        os.chdir(os.path.join(os.path.dirname(__file__), "data"))
        write_grid()
        os.chdir(os.path.dirname(__file__))
    return ROADS_CSV


# ─────────────────────────────────────────────
# BANNER
# ─────────────────────────────────────────────

def print_banner():
    print("""
╔══════════════════════════════════════════════════════════════╗
║       🗺️   INTELLIGENT ROUTE PLANNER v1.0                   ║
║       Graph Algorithms: Dijkstra | A* | Multi-Criteria       ║
║       DSA Portfolio Project — GitHub Ready                   ║
╚══════════════════════════════════════════════════════════════╝
    """)


# ─────────────────────────────────────────────
# DEMO: automatic showcase of all features
# ─────────────────────────────────────────────

def run_demo(G):
    print("\n🚀 RUNNING FULL DEMO...\n")

    SRC = "N0_0"
    DST = "N4_4"
    OUT = "outputs"
    os.makedirs(OUT, exist_ok=True)

    # ── 1. Adjacency List ──
    print_adjacency_list(G)

    # ── 2. BFS Traversal ──
    print(f"\n🔍 BFS Traversal from {SRC} to {DST}:")
    bfs_visited, bfs_path = bfs(G, SRC, DST)
    print(f"   Visited {len(bfs_visited)} nodes")
    print(f"   BFS Path: {' → '.join(bfs_path)}")

    # ── 3. DFS Traversal ──
    print(f"\n🔍 DFS Traversal from {SRC} to {DST}:")
    dfs_visited, dfs_path = dfs(G, SRC, DST)
    print(f"   Visited {len(dfs_visited)} nodes")
    print(f"   DFS Path: {' → '.join(dfs_path) if dfs_path else 'None found'}")

    # ── 4. Dijkstra / A* — all objectives ──
    objectives = ["time", "distance", "money", "eco"]
    all_routes = {}

    for obj in objectives:
        path, cost = shortest_path(G, SRC, DST, objective=obj)
        all_routes[obj] = (path, cost)
        summary = route_summary(G, path, obj, cost)
        save_report(summary, output_dir=OUT)

    # ── 5. Route Comparison Table ──
    compare_routes(G, SRC, DST, all_routes)

    # ── 6. Traffic Simulation ──
    print("\n🚦 Simulating heavy traffic on residential roads...")
    G_traffic = G.copy()
    apply_traffic(G_traffic, factor=1.8, road_class="residential")
    path_t, cost_t = shortest_path(G_traffic, SRC, DST, objective="time")
    print(f"   Route with traffic: {' → '.join(path_t)}")
    summary_t = route_summary(G_traffic, path_t, "time (with traffic)", cost_t)

    # ── 7. Road Closure Simulation ──
    print("\n🚧 Simulating road closure: N2_2 → N2_3...")
    G_closed = G.copy()
    close_road(G_closed, "N2_2", "N2_3")
    path_c, cost_c = shortest_path(G_closed, SRC, DST, objective="time")
    print(f"   Rerouted path: {' → '.join(path_c)}")

    # ── 8. Visualizations ──
    print("\n🎨 Generating visualizations...")

    # Best time route graph
    best_path, best_cost = all_routes["time"]
    draw_graph(G, path=best_path, src=SRC, dst=DST,
               title=f"Optimal Route: {SRC} → {DST} (Fastest)",
               output_path=f"{OUT}/route_fastest.png")

    # Comparison of all objectives
    paths_only = {obj: path for obj, (path, cost) in all_routes.items()}
    draw_comparison(G, paths_only, SRC, DST,
                    output_path=f"{OUT}/route_comparison.png")

    print("\n✅ DEMO COMPLETE!")
    print(f"   📁 Outputs saved in → {OUT}/")
    print(f"   📊 Graphs: route_fastest.png, route_comparison.png")
    print(f"   📄 Reports: route_*.json")


# ─────────────────────────────────────────────
# INTERACTIVE CLI MENU
# ─────────────────────────────────────────────

def interactive_menu(G):
    print(f"\n📌 Available nodes: N0_0 to N4_4  (e.g. N0_0, N2_3, N4_4)")

    while True:
        print("""
┌─────────────────────────────────────────┐
│  MAIN MENU                              │
│  1. Find Optimal Route                  │
│  2. BFS / DFS Traversal                 │
│  3. Compare All Objectives              │
│  4. Simulate Traffic                    │
│  5. Visualize Route                     │
│  6. Show Adjacency List                 │
│  7. Run Full Demo (auto)                │
│  0. Exit                                │
└─────────────────────────────────────────┘""")

        choice = input("Enter choice: ").strip()

        if choice == "0":
            print("👋 Goodbye!")
            break

        elif choice == "1":
            src = input("  Source node (e.g. N0_0): ").strip()
            dst = input("  Destination node (e.g. N4_4): ").strip()
            print("  Objective: [time / distance / money / eco]")
            obj = input("  Enter objective: ").strip() or "time"
            if src not in G.nodes() or dst not in G.nodes():
                print("  ❌ Invalid nodes. Check spelling.")
                continue
            path, cost = shortest_path(G, src, dst, objective=obj)
            route_summary(G, path, obj, cost)

        elif choice == "2":
            src = input("  Source node: ").strip()
            dst = input("  Destination node (or leave blank): ").strip() or None
            if src not in G.nodes():
                print("  ❌ Invalid source node.")
                continue
            target = dst if dst and dst in G.nodes() else None
            bv, bp = bfs(G, src, target)
            dv, dp = dfs(G, src, target)
            print(f"\n  BFS visited {len(bv)} nodes → {bv[:10]}{'...' if len(bv)>10 else ''}")
            if bp: print(f"  BFS path to {target}: {' → '.join(bp)}")
            print(f"\n  DFS visited {len(dv)} nodes → {dv[:10]}{'...' if len(dv)>10 else ''}")
            if dp: print(f"  DFS path to {target}: {' → '.join(dp)}")

        elif choice == "3":
            src = input("  Source node: ").strip()
            dst = input("  Destination node: ").strip()
            if src not in G.nodes() or dst not in G.nodes():
                print("  ❌ Invalid nodes."); continue
            routes = {}
            for obj in ["time", "distance", "money", "eco"]:
                path, cost = shortest_path(G, src, dst, objective=obj)
                routes[obj] = (path, cost)
            compare_routes(G, src, dst, routes)

        elif choice == "4":
            factor = input("  Traffic factor (e.g. 1.5 for medium, 2.0 for heavy): ").strip()
            try:
                factor = float(factor)
                apply_traffic(G, factor=factor)
                print("  ℹ️  Traffic applied. Run route query to see impact.")
            except ValueError:
                print("  ❌ Invalid factor.")

        elif choice == "5":
            src = input("  Source node: ").strip()
            dst = input("  Destination node: ").strip()
            obj = input("  Objective [time/distance/money/eco]: ").strip() or "time"
            if src not in G.nodes() or dst not in G.nodes():
                print("  ❌ Invalid nodes."); continue
            path, cost = shortest_path(G, src, dst, objective=obj)
            out = draw_graph(G, path=path, src=src, dst=dst,
                             title=f"Route {src}→{dst} ({obj})",
                             output_path=f"outputs/route_{obj}.png")
            print(f"  📊 Saved to {out}")

        elif choice == "6":
            print_adjacency_list(G, limit=10)

        elif choice == "7":
            run_demo(G)

        else:
            print("  ⚠️  Invalid choice.")


# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print_banner()

    # Load data
    csv_path = ensure_data()
    print(f"📂 Loading graph from: {csv_path}")
    G = load_graph(csv_path)
    print(f"✅ Graph loaded: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

    # Auto-demo if --demo flag
    if "--demo" in sys.argv:
        run_demo(G)
    else:
        interactive_menu(G)
