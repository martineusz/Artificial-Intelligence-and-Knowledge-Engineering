from __future__ import annotations

from datetime import datetime

from models.Graph import Graph
from utils.cli_config import collect_cli_config
from pathfinding.dijkstra_pathfinder import PathfindingResult
from pathfinding.with_stops_pathfinder import find_path_with_stops


def main():
    graph = Graph.build_graph_from_db(service_date_yyyymmdd=datetime.now().strftime("%Y%m%d"))

    config = collect_cli_config(graph)
    res: PathfindingResult | list[PathfindingResult] | None = None

    print(f"Tryb podrozy: {config.travel_mode}")
    print(f"Start: {config.start_stop_id}")

    if config.travel_mode == "with_stops":
        print(f"Lista przystankow: {'; '.join(config.via_stops)}")
        print(f"Algorytm: {config.algorithm}")
        print(f"Kryterium: {config.optimization}")
        print(f"Czas startu: {config.start_time}")
        res = find_path_with_stops(
            graph,
            config.start_stop_id,
            config.via_stops,
            config.start_time,
            config.algorithm,
            config.optimization,
        )
    else:
        print(f"Koniec: {config.end_stop_id}")
        print(f"Algorytm: {config.algorithm}")
        print(f"Kryterium: {config.optimization}")
        print(f"Czas startu: {config.start_time}")

        if config.algorithm == "dijkstra":
            from pathfinding.dijkstra_pathfinder import find_path_dijkstra
            if config.optimization == 't':
                res = find_path_dijkstra(graph, config.start_stop_id, config.end_stop_id, config.start_time)
            else:
                print("Optymalizacja po przesiadkach nie jest zaimplementowana dla Dijkstry.")
                return
        else:
            from pathfinding.astar_pathfinder import find_path_astar
            if config.optimization == 't':
                res = find_path_astar(graph, config.start_stop_id, config.end_stop_id, config.start_time, criterion='time')
            else:
                res = find_path_astar(graph, config.start_stop_id, config.end_stop_id, config.start_time, criterion='transfers')

    if config.travel_mode == "with_stops":
        segment_results = res if isinstance(res, list) else []
        if segment_results:
            total_lines: list[int] = []
            total_compute = 0
            for idx, segment in enumerate(segment_results, start=1):
                print(f"--- Odcinek {idx} ---")
                print(f"Lines used: {segment.used_lines}")
                print(f"Arrival time: {segment.arrival_time}")
                print(f"Computation time: {segment.computation_time}")
                print(f"{config.optimization}: {segment.result_val}")

                total_compute += segment.computation_time
                for line in segment.used_lines:
                    if line not in total_lines:
                        total_lines.append(line)

            total_result_val = sum(segment.result_val for segment in segment_results)
            final_arrival = segment_results[-1].arrival_time
            print("--- Podsumowanie ---")
            print(f"Lines used: {total_lines}")
            print(f"Arrival time: {final_arrival}")
            print(f"Computation time: {total_compute}")
            print(f"{config.optimization}: {total_result_val}")
        else:
            print("Nie znaleziono trasy dla podanych parametrow.")
    elif res:
        print(f"Lines used: {res.used_lines}")
        print(f"Arrival time: {res.arrival_time}")
        print(f"Computation time: {res.computation_time}")
        print(f"{config.optimization}: {res.result_val}")
    else:
        print("Nie znaleziono trasy dla podanych parametrow.")

if __name__ == "__main__":
    main()
