from __future__ import annotations

from collections import deque
import random
from typing import Optional

from models.Graph import Graph
from models.PathfindingResult import PathfindingResult
from pathfinding.astar_pathfinder import find_path_astar

MAX_ITERATIONS = 500
SAMPLED_PAIRS_PER_ITERATION = 15

def measure_route(
        route: list[str],
        start_time: int,
        graph: Graph,
        cache: dict,
        optimization: str,
) -> tuple[int, int, list[PathfindingResult]]:
    current_time = start_time
    path_results: list[PathfindingResult] = []
    criterion = 'transfers' if optimization == 'p' else 'stops' if optimization == 's' else 'time'

    for i in range(1, len(route)):
        from_stop = route[i - 1]
        to_stop = route[i]
        cache_key = (from_stop, to_stop, current_time, criterion)
        if cache_key in cache:
            res = cache[cache_key]
        else:
            res = find_path_astar(graph, from_stop, to_stop, current_time, criterion)
            cache[cache_key] = res
        if res is None:
            return 10 ** 12, 10 ** 12, []
        current_time = res.arrival_time
        path_results.append(res)

    if optimization == 't':
        route_score = current_time - start_time
    else:
        route_score = sum(result.result_val for result in path_results)

    return current_time, route_score, path_results


def find_path_with_stops(
        graph: Graph,
        start_stop_id: str,
        via_stops: list[str],
        start_time: int,
        algorithm: str,
        optimization: str,
):
    cache: dict[tuple[str, str, int, str], Optional[PathfindingResult]] = {}
    current_route = [start_stop_id] + via_stops
    best_all_time, best_all_score, best_all_path = measure_route(current_route, start_time, graph, cache, optimization)

    l_length = len(via_stops)
    t_size = max(1, l_length // 2)
    tabu_list = deque(maxlen=t_size)

    n_stops = len(current_route)

    for _ in range(MAX_ITERATIONS):
        best_neighbor_route = None
        best_neighbor_score = 10 ** 12
        best_neighbor_time = 10 ** 12
        best_neighbor_paths = []
        best_move = None

        all_pairs = [(i, j) for i in range(1, n_stops) for j in range(i + 1, n_stops)]
        if not all_pairs:
            break

        sampled_pairs = random.sample(all_pairs, k=min(SAMPLED_PAIRS_PER_ITERATION, len(all_pairs)))

        for i, j in sampled_pairs:
            neighbor_route = current_route.copy()
            neighbor_route[i], neighbor_route[j] = neighbor_route[j], neighbor_route[i]

            move = tuple(sorted([current_route[i], current_route[j]]))
            time, score, paths = measure_route(neighbor_route, start_time, graph, cache, optimization)

            if not paths:
                continue

            is_aspiration = score < best_all_score or (score == best_all_score and time < best_all_time)
            if move in tabu_list and not is_aspiration:
                continue

            if score < best_neighbor_score or (score == best_neighbor_score and time < best_neighbor_time):
                best_neighbor_score = score
                best_neighbor_time = time
                best_neighbor_paths = paths
                best_neighbor_route = neighbor_route
                best_move = move

        if best_neighbor_route is None:
            break

        current_route = best_neighbor_route
        tabu_list.append(best_move)

        if best_neighbor_score < best_all_score or (
                best_neighbor_score == best_all_score and best_neighbor_time < best_all_time):
            best_all_score = best_neighbor_score
            best_all_time = best_neighbor_time
            best_all_path = best_neighbor_paths

    return best_all_path
