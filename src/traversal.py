# traversal.py
# BFS and DFS implementations for graph exploration
# Used to verify connectivity and demonstrate traversal concepts

from collections import deque


# ─────────────────────────────────────────────
# BFS — Breadth-First Search
# ─────────────────────────────────────────────

def bfs(G, start, target=None):
    """
    Breadth-First Search (BFS) on graph G.
    Explores neighbours level by level.
    Time Complexity: O(V + E)
    Space Complexity: O(V)

    Returns:
    - visited order (list of nodes)
    - path to target (if target given)
    """
    visited = []
    parent = {start: None}
    queue = deque([start])
    seen = {start}

    while queue:
        node = queue.popleft()
        visited.append(node)

        if node == target:
            # Reconstruct path
            path = []
            cur = target
            while cur is not None:
                path.append(cur)
                cur = parent[cur]
            return visited, list(reversed(path))

        for neighbor in G.successors(node):
            if neighbor not in seen:
                seen.add(neighbor)
                parent[neighbor] = node
                queue.append(neighbor)

    return visited, []


# ─────────────────────────────────────────────
# DFS — Depth-First Search
# ─────────────────────────────────────────────

def dfs(G, start, target=None, _visited=None, _path=None):
    """
    Depth-First Search (DFS) on graph G (recursive).
    Explores as deep as possible before backtracking.
    Time Complexity: O(V + E)
    Space Complexity: O(V) (call stack)

    Returns:
    - visited order (list of nodes)
    - path to target (if target given and reachable)
    """
    if _visited is None:
        _visited = []
    if _path is None:
        _path = []

    _visited.append(start)
    _path = _path + [start]

    if start == target:
        return _visited, _path

    for neighbor in G.successors(start):
        if neighbor not in _visited:
            result_visited, result_path = dfs(G, neighbor, target, _visited, _path)
            if result_path and result_path[-1] == target:
                return result_visited, result_path

    return _visited, []


# ─────────────────────────────────────────────
# UTILITY: check connectivity
# ─────────────────────────────────────────────

def is_reachable(G, src, dst):
    """Returns True if dst is reachable from src via BFS."""
    _, path = bfs(G, src, target=dst)
    return len(path) > 0
