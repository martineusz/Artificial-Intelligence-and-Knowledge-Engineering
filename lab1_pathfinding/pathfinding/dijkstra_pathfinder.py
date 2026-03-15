import bisect
import heapq
from time import perf_counter
from typing import Optional

from models.Graph import Graph
from models.PathfindingResult import PathfindingResult


def find_path_dijkstra(graph: Graph, start_node_id: str, end_node_id: str, start_time: int) -> Optional[PathfindingResult]:
    started_at = perf_counter()
    inf_time = 10 ** 12

    times = {node: inf_time for node in graph.nodes}
    times[start_node_id] = start_time

    came_from: dict[str, tuple[str, str | None] | None] = {start_node_id: None}

    pq = [(start_time, start_node_id)]

    while pq:
        current_time, current_node = heapq.heappop(pq)

        if current_time > times[current_node]:
            continue

        if current_node == end_node_id:
            break

        ride_edges, dep_times, transfer_edges = graph.ride_index[current_node]

        first_idx = bisect.bisect_left(dep_times, current_time)

        for edge in ride_edges[first_idx:]:
            new_time = edge.arr_time_min
            if new_time < times[edge.target_stop_id]:
                times[edge.target_stop_id] = new_time
                came_from[edge.target_stop_id] = (current_node, edge.route_name)
                heapq.heappush(pq, (new_time, edge.target_stop_id))

        for edge in transfer_edges:
            new_time = current_time + edge.travel_time_min
            if new_time < times[edge.target_stop_id]:
                times[edge.target_stop_id] = new_time
                came_from[edge.target_stop_id] = (current_node, edge.route_name)

                heapq.heappush(pq, (new_time, edge.target_stop_id))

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

    result_val = times[end_node_id] - start_time
    elapsed_ms = int((perf_counter() - started_at) * 1000)
    return PathfindingResult(times[end_node_id], used_lines, result_val, elapsed_ms)
