import networkx as nx

# Road network: edge weights represent distance in kilometres.
COORDS = {
    "Depot": (0, 0), "A": (2, 1), "B": (4, 0), "C": (6, 2),
    "D": (2, 4), "E": (5, 5), "F": (8, 4), "G": (9, 0)
}
ROADS = [
    ("Depot", "A", 3), ("Depot", "D", 5), ("A", "B", 3),
    ("A", "D", 3), ("B", "C", 3), ("B", "G", 6),
    ("C", "E", 4), ("C", "F", 3), ("D", "E", 4),
    ("E", "F", 3), ("F", "G", 5), ("B", "E", 5),
    ("A", "C", 6), ("D", "B", 4)
]

def build_graph():
    graph = nx.Graph()
    for node, pos in COORDS.items():
        graph.add_node(node, pos=pos)
    for u, v, distance in ROADS:
        graph.add_edge(u, v, weight=distance)
    return graph

def shortest_path(graph, source, target):
    path = nx.dijkstra_path(graph, source, target, weight="weight")
    distance = nx.dijkstra_path_length(graph, source, target, weight="weight")
    return path, distance

def optimize_route(graph, depot, stops, return_to_depot=False):
    """Greedy nearest-neighbour scheduling using shortest-road distances."""
    remaining = set(stops) - {depot}
    current = depot
    order = [depot]
    total_distance = 0
    legs = []
    while remaining:
        next_stop = min(
            remaining,
            key=lambda stop: (nx.shortest_path_length(
                graph, current, stop, weight="weight"
            ), str(stop))
        )
        path, distance = shortest_path(graph, current, next_stop)
        legs.append({"From": current, "To": next_stop,
                     "Road path": " → ".join(path), "Distance (km)": distance})
        order.extend(path[1:])
        total_distance += distance
        current = next_stop
        remaining.remove(next_stop)
    if return_to_depot and current != depot:
        path, distance = shortest_path(graph, current, depot)
        legs.append({"From": current, "To": depot,
                     "Road path": " → ".join(path), "Distance (km)": distance})
        order.extend(path[1:])
        total_distance += distance
    return order, total_distance, legs

def route_distance(graph, route):
    total = 0
    for a, b in zip(route, route[1:]):
        total += nx.shortest_path_length(graph, a, b, weight="weight")
    return total

