import bisect
import heapq
from time import perf_counter
from typing import Optional

from models.Graph import Graph
from models.PathfindingResult import PathfindingResult
from utils.astar_utils import get_heuristic_time


def find_path_astar(graph: Graph, start_node_id: str, end_node_id: str, start_time: int,
                    criterion: str = 'time') -> Optional[PathfindingResult]:
    started_at = perf_counter()
    end_node = graph.nodes[end_node_id]
    inf_time = 10 ** 12

    times = {node: inf_time for node in graph.nodes}
    transfers = {node: inf_time for node in graph.nodes}

    times[start_node_id] = start_time
    transfers[start_node_id] = 0

    came_from: dict[str, tuple[str, str | None] | None] = {start_node_id: None}
    start_node = graph.nodes[start_node_id]

    use_time = criterion == 'time'

    h_cache: dict[str, float] = {}

    def get_h(stop_id: str) -> float:
        if stop_id not in h_cache:
            node = graph.nodes[stop_id]
            h_cache[stop_id] = get_heuristic_time(node.lat, node.lon, end_node.lat, end_node.lon)
        return h_cache[stop_id]

    if use_time:
        f_start = start_time + get_h(start_node_id)
    else:
        f_start = 0

    pq = [(f_start, start_time, 0, start_node_id, None)]

    while pq:
        _, current_time, current_transfers, current_node, last_used_line = heapq.heappop(pq)

        if use_time and current_time > times[current_node]:
            continue
        if not use_time and current_transfers > transfers[current_node]:
            continue

        if current_node == end_node_id:
            break

        ride_edges, dep_times, transfer_edges = graph.ride_index[current_node]

        first_idx = bisect.bisect_left(dep_times, current_time)

        for edge in ride_edges[first_idx:]:
            new_time = edge.arr_time_min

            new_transfers = current_transfers
            new_last_line = last_used_line

            if last_used_line is not None and last_used_line != edge.route_name:
                new_transfers += 1
            new_last_line = edge.route_name

            is_better_path = False
            if use_time:
                if new_time < times[edge.target_stop_id]:
                    is_better_path = True
            else:
                if new_transfers < transfers[edge.target_stop_id] or (
                        new_transfers == transfers[edge.target_stop_id] and new_time < times[edge.target_stop_id]):
                    is_better_path = True

            if is_better_path:
                times[edge.target_stop_id] = new_time
                transfers[edge.target_stop_id] = new_transfers
                came_from[edge.target_stop_id] = (current_node, edge.route_name)

                if use_time:
                    f_score = new_time + get_h(edge.target_stop_id)
                else:
                    f_score = new_transfers

                heapq.heappush(pq, (f_score, new_time, new_transfers, edge.target_stop_id, new_last_line))

        for edge in transfer_edges:
            new_time = current_time + edge.travel_time_min

            new_transfers = current_transfers
            new_last_line = last_used_line

            is_better_path = False
            if use_time:
                if new_time < times[edge.target_stop_id]:
                    is_better_path = True
            else:
                if new_transfers < transfers[edge.target_stop_id] or (
                        new_transfers == transfers[edge.target_stop_id] and new_time < times[edge.target_stop_id]):
                    is_better_path = True

            if is_better_path:
                times[edge.target_stop_id] = new_time
                transfers[edge.target_stop_id] = new_transfers
                came_from[edge.target_stop_id] = (current_node, edge.route_name)

                if use_time:
                    f_score = new_time + get_h(edge.target_stop_id)
                else:
                    f_score = new_transfers

                heapq.heappush(pq, (f_score, new_time, new_transfers, edge.target_stop_id, new_last_line))

    if times[end_node_id] == inf_time:
        return None

    used_lines = []
    curr = end_node_id
    while curr != start_node_id:
        step = came_from.get(curr)
        if step is None:
            return None
        if step[1] is not None and step[1] not in used_lines:
            used_lines.append(step[1])
        curr = step[0]
    used_lines.reverse()

    if use_time:
        result_val = times[end_node_id] - start_time
    else:
        result_val = transfers[end_node_id]

    arrival_time = times[end_node_id]
    elapsed_ms = int((perf_counter() - started_at) * 1000)

    return PathfindingResult(arrival_time, used_lines, result_val, elapsed_ms)