import unittest
from itertools import combinations
import networkx as nx
from routing import build_graph, shortest_path, optimize_route


class RoutingTests(unittest.TestCase):
    def test_known_shortest_path(self):
        path, distance = shortest_path(build_graph(), 'Depot', 'G')
        self.assertEqual(path, ['Depot', 'A', 'B', 'G'])
        self.assertEqual(distance, 12)

    def test_every_stop_subset(self):
        graph = build_graph()
        locations = list('ABCDEFG')
        for count in range(8):
            for stops in combinations(locations, count):
                for closed in (False, True):
                    route, total, legs = optimize_route(graph, 'Depot', stops, closed)
                    self.assertEqual(total, sum(graph[a][b]['weight'] for a, b in zip(route, route[1:])))
                    deliveries = [leg['To'] for leg in legs if leg['To'] != 'Depot']
                    self.assertCountEqual(deliveries, stops)
                    self.assertEqual(len(deliveries), len(set(deliveries)))
                    for leg in legs:
                        self.assertEqual(leg['Distance (km)'], nx.shortest_path_length(graph, leg['From'], leg['To'], weight='weight'))
                    if closed:
                        self.assertEqual(route[-1], 'Depot')

    def test_ties_are_deterministic(self):
        graph = build_graph()
        self.assertEqual(optimize_route(graph, 'Depot', ['E', 'C', 'A']),
                         optimize_route(graph, 'Depot', ['A', 'C', 'E']))

    def test_depot_is_not_a_delivery(self):
        self.assertEqual(optimize_route(build_graph(), 'Depot', ['Depot']), (['Depot'], 0, []))


if __name__ == '__main__':
    unittest.main()
