# visualizer.py
# Generates graph visualizations of the city road network and routes
# Uses matplotlib + networkx for rendering

import os
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend (safe for all terminals)
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import networkx as nx


# ─────────────────────────────────────────────
# COLOR PALETTE
# ─────────────────────────────────────────────

COLORS = {
    "bg":          "#0d1117",
    "node":        "#21262d",
    "node_border": "#58a6ff",
    "src_node":    "#3fb950",   # green
    "dst_node":    "#f85149",   # red
    "path_node":   "#d29922",   # yellow
    "residential": "#30363d",
    "primary":     "#1f6feb",
    "link":        "#8957e5",
    "route":       "#f0883e",
    "text":        "#e6edf3",
    "text_dim":    "#8b949e",
    "toll":        "#f85149",
}


# ─────────────────────────────────────────────
# LAYOUT: use lat/lon for grid positions
# ─────────────────────────────────────────────

def build_pos(G):
    """
    Creates a position dictionary {node: (x, y)} from lat/lon coords.
    Since all nodes are on a grid, this places them correctly.
    """
    pos = {}
    for node in G.nodes():
        try:
            parts = node.replace("N", "").split("_")
            row, col = int(parts[0]), int(parts[1])
            pos[node] = (col, -row)  # x=col, y=-row (so N0_0 is top-left)
        except Exception:
            pos[node] = (0, 0)
    return pos


# ─────────────────────────────────────────────
# DRAW FULL GRAPH
# ─────────────────────────────────────────────

def draw_graph(G, path=None, src=None, dst=None,
               title="City Road Network",
               output_path="outputs/graph.png"):
    """
    Draws the full road network with optional route overlay.

    Args:
        G          : directed graph
        path       : list of nodes forming the optimal route
        src, dst   : source and destination node names
        title      : plot title
        output_path: where to save the PNG
    """
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)

    fig, ax = plt.subplots(figsize=(12, 10))
    fig.patch.set_facecolor(COLORS["bg"])
    ax.set_facecolor(COLORS["bg"])

    pos = build_pos(G)

    # ── Edge colours by road class ──
    edge_colors = []
    edge_widths = []
    for u, v, attrs in G.edges(data=True):
        cls = attrs.get("road_class", "residential")
        if cls == "primary":
            edge_colors.append(COLORS["primary"])
            edge_widths.append(2.5)
        elif cls == "link":
            edge_colors.append(COLORS["link"])
            edge_widths.append(1.8)
        else:
            edge_colors.append(COLORS["residential"])
            edge_widths.append(1.0)

    # ── Draw all edges ──
    nx.draw_networkx_edges(
        G, pos, ax=ax,
        edge_color=edge_colors,
        width=edge_widths,
        alpha=0.6,
        arrows=True,
        arrowsize=10,
        connectionstyle="arc3,rad=0.05"
    )

    # ── Highlight route edges ──
    if path and len(path) >= 2:
        route_edges = list(zip(path[:-1], path[1:]))
        nx.draw_networkx_edges(
            G, pos, edgelist=route_edges, ax=ax,
            edge_color=COLORS["route"],
            width=4.0,
            alpha=0.95,
            arrows=True,
            arrowsize=18,
            connectionstyle="arc3,rad=0.05"
        )

    # ── Node colours ──
    path_set = set(path) if path else set()
    node_colors = []
    node_sizes  = []
    for node in G.nodes():
        if node == src:
            node_colors.append(COLORS["src_node"])
            node_sizes.append(600)
        elif node == dst:
            node_colors.append(COLORS["dst_node"])
            node_sizes.append(600)
        elif node in path_set:
            node_colors.append(COLORS["path_node"])
            node_sizes.append(400)
        else:
            node_colors.append(COLORS["node"])
            node_sizes.append(250)

    nx.draw_networkx_nodes(
        G, pos, ax=ax,
        node_color=node_colors,
        node_size=node_sizes,
        linewidths=1.5,
        edgecolors=COLORS["node_border"]
    )

    # ── Node labels ──
    nx.draw_networkx_labels(
        G, pos, ax=ax,
        font_size=7,
        font_color=COLORS["text"],
        font_weight="bold"
    )

    # ── Toll markers ──
    for u, v, attrs in G.edges(data=True):
        if attrs.get("toll", 0) == 1 and u in pos and v in pos:
            mid_x = (pos[u][0] + pos[v][0]) / 2
            mid_y = (pos[u][1] + pos[v][1]) / 2
            ax.text(mid_x, mid_y, "₹", fontsize=8,
                    color=COLORS["toll"], ha="center", va="center",
                    fontweight="bold")

    # ── Legend ──
    legend_items = [
        mpatches.Patch(color=COLORS["primary"],     label="Primary Road (Fast, Toll)"),
        mpatches.Patch(color=COLORS["residential"], label="Residential Road"),
        mpatches.Patch(color=COLORS["link"],        label="One-way Shortcut"),
        mpatches.Patch(color=COLORS["route"],       label="Optimal Route"),
        mpatches.Patch(color=COLORS["src_node"],    label=f"Source: {src}"),
        mpatches.Patch(color=COLORS["dst_node"],    label=f"Destination: {dst}"),
    ]
    ax.legend(handles=legend_items, loc="upper right",
              facecolor="#161b22", edgecolor="#30363d",
              labelcolor=COLORS["text"], fontsize=8)

    ax.set_title(title, color=COLORS["text"], fontsize=14, fontweight="bold", pad=15)
    ax.axis("off")

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches="tight",
                facecolor=COLORS["bg"])
    plt.close()
    print(f"📊 Graph saved → {output_path}")
    return output_path


# ─────────────────────────────────────────────
# DRAW COMPARISON: multiple routes
# ─────────────────────────────────────────────

def draw_comparison(G, routes_dict, src, dst,
                    output_path="outputs/comparison.png"):
    """
    Draws side-by-side panels showing different routing objectives.

    Args:
        routes_dict: {"time": path1, "distance": path2, ...}
    """
    objectives = list(routes_dict.keys())
    n_plots = len(objectives)
    cols = min(n_plots, 2)
    rows = (n_plots + 1) // 2

    fig, axes = plt.subplots(rows, cols, figsize=(14, 7 * rows))
    fig.patch.set_facecolor(COLORS["bg"])

    if n_plots == 1:
        axes = [[axes]]
    elif rows == 1:
        axes = [axes]

    pos = build_pos(G)

    for idx, obj in enumerate(objectives):
        r, c = divmod(idx, cols)
        ax = axes[r][c]
        ax.set_facecolor(COLORS["bg"])
        path = routes_dict[obj]

        # edges
        for u, v, attrs in G.edges(data=True):
            cls = attrs.get("road_class", "residential")
            color = COLORS["primary"] if cls == "primary" else COLORS["residential"]
            nx.draw_networkx_edges(G, pos, edgelist=[(u, v)], ax=ax,
                                   edge_color=[color], width=0.8, alpha=0.4,
                                   arrows=False)

        # route overlay
        if path and len(path) >= 2:
            route_edges = list(zip(path[:-1], path[1:]))
            nx.draw_networkx_edges(G, pos, edgelist=route_edges, ax=ax,
                                   edge_color=COLORS["route"], width=3.5,
                                   alpha=0.9, arrows=True, arrowsize=14,
                                   connectionstyle="arc3,rad=0.05")

        # nodes
        node_colors = []
        for node in G.nodes():
            if node == src:    node_colors.append(COLORS["src_node"])
            elif node == dst:  node_colors.append(COLORS["dst_node"])
            elif node in set(path or []):
                               node_colors.append(COLORS["path_node"])
            else:              node_colors.append(COLORS["node"])

        nx.draw_networkx_nodes(G, pos, ax=ax, node_color=node_colors,
                               node_size=200, edgecolors=COLORS["node_border"],
                               linewidths=1.0)
        nx.draw_networkx_labels(G, pos, ax=ax, font_size=6,
                                font_color=COLORS["text"])

        titles = {"time": "⏱️  Fastest", "distance": "📏 Shortest",
                  "money": "💰 Cheapest", "eco": "🌿 Eco-Friendly"}
        ax.set_title(titles.get(obj, obj), color=COLORS["text"],
                     fontsize=11, fontweight="bold")
        ax.axis("off")

    # Hide unused subplots
    for idx in range(n_plots, rows * cols):
        r, c = divmod(idx, cols)
        axes[r][c].set_visible(False)

    plt.suptitle(f"Route Comparison: {src} → {dst}",
                 color=COLORS["text"], fontsize=14, fontweight="bold", y=1.01)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches="tight",
                facecolor=COLORS["bg"])
    plt.close()
    print(f"📊 Comparison chart saved → {output_path}")
    return output_path
