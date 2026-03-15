from typing import Optional


class StopNode:
    def __init__(self, stop_id: str, name: str, lat: float, lon: float, location_type: int,
                 parent_station: Optional[str] = None) -> None:
        self.stop_id: str = stop_id
        self.name: str = name
        self.lat: float = lat
        self.lon: float = lon
        self.parent_station: Optional[str] = parent_station
        self.location_type: int = location_type
