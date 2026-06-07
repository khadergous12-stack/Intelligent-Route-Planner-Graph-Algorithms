# 🗺️ Intelligent Route Planner Using Graph Algorithms

> A production-ready DSA portfolio project implementing Dijkstra's Algorithm, A* Search, BFS/DFS, and Multi-Criteria Routing on a synthetic city road network.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square&logo=python)
![NetworkX](https://img.shields.io/badge/NetworkX-3.1-green?style=flat-square)
![Tests](https://img.shields.io/badge/Tests-19%20Passed-brightgreen?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)

---

## 📌 Project Overview

This project models a city road network as a **weighted directed graph** and computes optimal routes using classical graph algorithms. It supports multiple routing objectives (fastest, shortest, cheapest, eco-friendly) and dynamic constraints like traffic congestion and road closures.

**Relevant for:** Software Developer · DSA Interviews · Backend Developer · Logistics Tech · Maps/Navigation · Coding Interviews

---

## 🧩 Problem Statement

How does Google Maps find the fastest route? How does Swiggy decide which delivery partner takes which route? How does Uber calculate your ETA?

The answer is **Graph Algorithms**. This project demonstrates exactly how those systems work:
- Locations → **Nodes**
- Roads → **Weighted Directed Edges**
- Distance/Time/Toll → **Edge Weights**
- Optimal Path → **Dijkstra / A* Algorithm**

---

## 🔬 DSA Concepts Used

| Concept | Where Used |
|---|---|
| Graph (Directed, Weighted) | Road network representation |
| Adjacency List | Memory-efficient graph storage |
| BFS (Breadth-First Search) | Level-order traversal, connectivity check |
| DFS (Depth-First Search) | Deep exploration traversal |
| Dijkstra's Algorithm | Shortest path (distance, toll, eco) |
| A\* Search | Fastest path with spatial heuristic |
| Min-Heap / Priority Queue | Core data structure for Dijkstra & A\* |
| Path Reconstruction | Backtracking via parent[] array |
| Multi-Criteria Optimization | Weighted sum + Pareto-optimal routes |
| Dynamic Graph Updates | Traffic factors, road closures |

---

## ✨ Features

- **4 Routing Objectives**: Fastest ⏱️ | Shortest 📏 | Cheapest 💰 | Eco-Friendly 🌿
- **Hand-built Dijkstra** from scratch (with full comments explaining each step)
- **A\* with Haversine Heuristic** for geospatial optimization
- **BFS & DFS** traversal with path reconstruction
- **Multi-Criteria Routing**: Weighted sum + Pareto-optimal alternatives
- **Traffic Simulation**: Inject congestion factors at runtime
- **Road Closure**: Remove edges dynamically and reroute
- **Route Comparison Table**: Side-by-side comparison of all objectives
- **Graph Visualization**: Dark-themed network diagram with route overlay
- **Route Summary Report**: Saved as JSON for GitHub proof
- **19 Pytest Cases**: Full test suite with edge case coverage
- **Interactive CLI Menu**: User-friendly terminal interface

---

## 🏗️ Architecture

```
Input (source + destination + objective)
        │
        ▼
City Graph (25 nodes, 81 edges — 5×5 grid)
        │
        ├── Adjacency List (NetworkX DiGraph)
        ├── Edge Weights: distance_m, speed_kph, toll, traffic_factor
        │
        ▼
Algorithm Selection
        │
        ├── time     → A* (Haversine heuristic)
        ├── distance → Dijkstra
        ├── money    → Dijkstra (toll count)
        ├── eco      → Dijkstra (eco cost proxy)
        └── weighted → Custom Dijkstra (α·time + β·dist + γ·toll)
        │
        ▼
Path Reconstruction (trace prev[] array)
        │
        ▼
Output: Route Sequence + Distance + Time + Toll + Visualization
```

---

## 📁 Folder Structure

```
Intelligent-Route-Planner-Graph-Algorithms/
│
├── data/
│   ├── data_builder.py      # Builds the 5×5 city grid CSV
│   └── roads.csv            # Generated road network (89 edges)
│
├── src/
│   ├── graph_loader.py      # Loads CSV → DiGraph, cost functions
│   ├── traversal.py         # BFS and DFS implementations
│   ├── router.py            # Dijkstra + A* algorithms
│   ├── multicriteria.py     # Weighted sum, Pareto, traffic, closures
│   ├── report.py            # Route summary + comparison table
│   └── visualizer.py        # Matplotlib graph visualization
│
├── outputs/                 # Generated PNG charts and JSON reports
├── images/                  # Screenshots for README
├── docs/                    # Additional documentation
│
├── main.py                  # Entry point — interactive CLI
├── test_routing.py          # 19 pytest test cases
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.10 or higher
- pip

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/Intelligent-Route-Planner-Graph-Algorithms.git
cd Intelligent-Route-Planner-Graph-Algorithms

# 2. (Optional) Create a virtual environment
python -m venv venv
source venv/bin/activate      # Linux/Mac
venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Build the city road network
cd data
python data_builder.py
cd ..
```

---

## ▶️ How to Run

### Interactive CLI Mode
```bash
python main.py
```

### Auto Demo Mode (generates all outputs)
```bash
python main.py --demo
```

### Run Tests
```bash
PYTHONPATH=src pytest test_routing.py -v
```

---

## 🖥️ Sample Terminal Output

```
════════════════════════════════════════════════════════════
  🗺️  INTELLIGENT ROUTE PLANNER — ROUTE SUMMARY
════════════════════════════════════════════════════════════
  Objective   : ⏱️  FASTEST ROUTE
  Source      : N0_0
  Destination : N4_4
  Generated   : 2026-06-06 16:35:32
────────────────────────────────────────────────────────────
  📍 ROUTE SEQUENCE (8 stops, 7 road segments):
  N0_0 → N1_1 → N2_1 → N2_2 → N2_3 → N2_4 → N3_4 → N4_4
────────────────────────────────────────────────────────────
  📏 Total Distance  : 2.22 km  (2220.0 m)
  ⏱️  Travel Time     : 2.8 min  (169.1 sec)
  💰 Toll Gates      : 3 gate(s)
  🛣️  Road Breakdown  : 3 primary, 3 residential
════════════════════════════════════════════════════════════
```

### Route Comparison Table
```
Objective      Distance     Time         Tolls    Hops
────────────────────────────────────────────────────────
time           2.220 km     2.8 min      3        7
distance       2.220 km     3.4 min      0        7
money          2.400 km     3.9 min      0        8
eco            2.220 km     2.8 min      3        7
```

---

## 📊 Visualizations

- `outputs/route_fastest.png` — Graph with optimal route highlighted
- `outputs/route_comparison.png` — 4-panel comparison of all objectives

---

## 🧠 Algorithm Explanation

### Dijkstra's Algorithm (O((V+E) log V))
1. Set distance to all nodes = ∞ except source = 0
2. Push source into min-heap
3. Pop minimum cost node from heap
4. Relax all outgoing edges
5. If a shorter path found → update dist[] and prev[]
6. Repeat until destination popped
7. Reconstruct path by tracing prev[] backwards

### A\* Search (Dijkstra + Heuristic)
- Same as Dijkstra but uses `f(n) = g(n) + h(n)`
- `g(n)` = actual cost so far
- `h(n)` = Haversine straight-line distance estimate
- Expands fewer nodes → faster on spatial graphs

---

## 📅 6-Day Build Plan

| Day | Task | Commits |
|---|---|---|
| Day 1 | Setup + data_builder.py + roads.csv | `feat: city road network data` |
| Day 2 | graph_loader.py + adjacency list output | `feat: graph construction and cost functions` |
| Day 3 | traversal.py — BFS/DFS + tests | `feat: BFS DFS traversal with tests` |
| Day 4 | router.py — Dijkstra + A\* + tests | `feat: Dijkstra A* shortest path algorithms` |
| Day 5 | multicriteria.py + visualizer.py + report.py | `feat: multi-criteria routing and visualization` |
| Day 6 | README + GitHub upload + screenshots | `docs: final README and project documentation` |

---

## 🌍 Real-World Applications

- Last-mile delivery routing (Swiggy, Zomato, Amazon)
- Ride-hailing ETA calculation (Uber, Ola)
- Logistics fleet optimization
- EV route planning with charging stations
- Smart city dashboards and public transit

---

## 📚 Learning Outcomes

After building this project you will understand:
- How to model real-world problems as graphs
- How Dijkstra's algorithm works step by step
- How A* improves on Dijkstra with heuristics
- How BFS and DFS differ in exploration strategy
- How priority queues enable efficient shortest-path computation
- How to handle multi-criteria optimization problems

---

*Built as a DSA portfolio project for placement preparation.*
