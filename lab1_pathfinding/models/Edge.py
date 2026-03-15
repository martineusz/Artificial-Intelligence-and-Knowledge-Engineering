class Edge:
    def __init__(
            self,
            target_stop_id: str,
            dep_time_min: int,
            arr_time_min: int,
            trip_id: str,
            route_name: str,
            edge_type: str,
            travel_time_min: int,
            from_stop_id: str | None = None,
    ) -> None:
        self.from_stop_id: str | None = from_stop_id
        self.target_stop_id: str = target_stop_id
        self.dep_time_min: int = dep_time_min
        self.arr_time_min: int = arr_time_min
        self.trip_id: str = trip_id
        self.route_name: str = route_name
        self.edge_type: str = edge_type
        self.travel_time_min: int = travel_time_min
