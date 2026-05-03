import math

R = 6371.0
def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    dlon = math.radians(lon2 - lon1)
    dlat = math.radians(lat2 - lat1)
    a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def get_heuristic_time(lat1: float, lon1: float, lat2: float, lon2: float, max_speed_kmh: float = 100.0) -> float:
    distance_km = haversine_distance(lat1, lon1, lat2, lon2)
    time_hours = distance_km / max_speed_kmh
    return time_hours * 60.0