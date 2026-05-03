import logging
import sqlite3
from datetime import datetime
from typing import List, Dict

from models.Edge import Edge
from models.StopNode import StopNode
from utils.queries import STOPS_QUERY, EDGES_QUERY

logger: logging.Logger = logging.getLogger(__name__)


class Graph:
    def __init__(self) -> None:
        self.nodes: Dict[str, StopNode] = {}
        self.adjacency_list: Dict[str, List[Edge]] = {}
        self.ride_index: Dict[str, tuple] = {}

    def add_stop(self, stop: StopNode) -> None:
        self.nodes[stop.stop_id] = stop
        if stop.stop_id not in self.adjacency_list:
            self.adjacency_list[stop.stop_id] = []

    def add_connection(self, from_stop_id: str, connection: Edge) -> None:
        if from_stop_id in self.adjacency_list:
            self.adjacency_list[from_stop_id].append(connection)

    def get_connections(self, stop_id: str) -> List[Edge]:
        return self.adjacency_list.get(stop_id, [])

    def build_ride_index(self) -> None:
        self.ride_index = {}
        for stop_id, edges in self.adjacency_list.items():
            ride_edges = sorted(
                [e for e in edges if e.edge_type == 'RIDE'],
                key=lambda e: e.dep_time_min,
            )
            dep_times = [e.dep_time_min for e in ride_edges]
            transfer_edges = [e for e in edges if e.edge_type != 'RIDE']
            self.ride_index[stop_id] = (ride_edges, dep_times, transfer_edges)

    @staticmethod
    def build_graph_from_db(
            db_name: str = 'transit.db',
            service_date_yyyymmdd: str | None = None,
            transfer_walk_min: int = 3,
    ) -> 'Graph':
        graph: Graph = Graph()
        if service_date_yyyymmdd is None:
            service_date_yyyymmdd = datetime.now().strftime('%Y%m%d')

        with sqlite3.connect(db_name) as conn:
            conn.row_factory = sqlite3.Row
            cursor: sqlite3.Cursor = conn.cursor()

            cursor.execute(STOPS_QUERY)
            for row in cursor.fetchall():
                graph.add_stop(StopNode(
                    stop_id=str(row["stop_id"]),
                    name=row["stop_name"],
                    lat=float(row["stop_lat"]),
                    lon=float(row["stop_lon"]),
                    location_type=int(row["location_type"] or 0),
                    parent_station=row["parent_station"] or None,
                ))
            logger.info(f"Loaded {len(graph.nodes)} stops")

            cursor.execute(EDGES_QUERY, (service_date_yyyymmdd, transfer_walk_min))
            edge_count: int = 0
            for row in cursor.fetchall():
                graph.add_connection(str(row["from_stop_id"]), Edge(
                    from_stop_id=str(row["from_stop_id"]),
                    target_stop_id=str(row["to_stop_id"]),
                    dep_time_min=int(row["dep_time_min"]),
                    arr_time_min=int(row["arr_time_min"]),
                    trip_id=str(row["trip_id"]),
                    route_name=str(row["route_name"]),
                    edge_type=str(row["edge_type"]),
                    travel_time_min=int(row["travel_time_min"]),
                ))
                edge_count += 1
            logger.info(f"Loaded {edge_count} edges")

        graph.build_ride_index()
        logger.info(f"Graph built: {len(graph.nodes)} stops, {edge_count} edges")
        return graph
