from dataclasses import dataclass

from models.Graph import Graph
from models.StopNode import StopNode


@dataclass
class SearchConfig:
    travel_mode: str
    start_stop_id: str
    end_stop_id: str
    via_stops: list[str]
    algorithm: str
    optimization: str
    start_time: int


def _prompt_non_empty(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Wartosc nie moze byc pusta. Sprobuj ponownie.")


def _prompt_choice(prompt: str, allowed: set[str]) -> str:
    while True:
        value = input(prompt).strip().lower()
        if value in allowed:
            return value
        allowed_values = ", ".join(sorted(allowed))
        print(f"Niepoprawny wybor. Dozwolone: {allowed_values}")


def _parse_time_to_minutes(value: str) -> int | None:
    try:
        parts = value.split(":")
        if len(parts) not in (2, 3):
            return None

        hours = int(parts[0])
        minutes = int(parts[1])
        seconds = int(parts[2]) if len(parts) == 3 else 0

        if hours < 0 or minutes < 0 or seconds < 0:
            return None
        if minutes >= 60 or seconds >= 60:
            return None

        return hours * 60 + minutes
    except ValueError:
        return None


def _prompt_start_time(label: str) -> int:
    while True:
        raw = input(f"{label} Czas rozpoczecia podrozy (HH:MM lub HH:MM:SS): ").strip()
        value = _parse_time_to_minutes(raw)
        if value is not None:
            return value
        print("Niepoprawny format czasu. Uzyj HH:MM lub HH:MM:SS.")


def _find_stop_candidates(graph: Graph, query: str) -> list[StopNode | None]:
    lowered = query.lower()

    by_id: list[StopNode | None] = []
    for stop in graph.nodes.values():
        if stop.stop_id.lower() == lowered:
            by_id.append(stop)
    if by_id:
        return by_id

    by_exact_name: list[StopNode | None] = []
    for stop in graph.nodes.values():
        if stop.name.lower() == lowered:
            by_exact_name.append(stop)
    if by_exact_name:
        return by_exact_name

    by_partial_name: list[StopNode | None] = []
    for stop in graph.nodes.values():
        if lowered in stop.name.lower():
            by_partial_name.append(stop)

    return by_partial_name[:10]


def _require_stop(stop: StopNode | None) -> StopNode:
    if stop is None:
        raise ValueError("Brak poprawnego przystanku")
    return stop


def _prompt_stop(graph: Graph, label: str) -> StopNode | None:
    while True:
        query = _prompt_non_empty(f"{label} (stop_id lub nazwa): ")
        candidates = [_require_stop(stop) for stop in _find_stop_candidates(graph, query) if stop is not None]

        if not candidates:
            print("Nie znaleziono przystanku. Sprobuj ponownie.")
            continue

        if len(candidates) == 1:
            stop = _require_stop(candidates[0])
            print(f"Wybrano: {stop.name} [{stop.stop_id}]")
            return stop

        print("Znaleziono wiele pasujacych przystankow:")
        for idx, stop in enumerate(candidates, start=1):
            print(f"  {idx}. {stop.name} [{stop.stop_id}]")

        selection = _prompt_choice(
            "Wybierz numer z listy: ",
            {str(i) for i in range(1, len(candidates) + 1)},
        )
        return _require_stop(candidates[int(selection) - 1])


def _prompt_via_stops(label: str) -> list[str]:
    while True:
        raw = _prompt_non_empty(f"{label} Lista przystankow rozdzielona ';' (stop_id lub nazwa): ")
        parts = [part.strip() for part in raw.split(";") if part.strip()]
        if parts:
            return parts
        print("Podaj co najmniej jeden przystanek na liscie.")


def collect_cli_config(graph: Graph) -> SearchConfig:
    print("=== Wyszukiwanie trasy (Dijkstra / A*) ===")
    travel_mode_choice = _prompt_choice(
        "(a) Tryb podrozy [b/w] (b = bezposrednia, w = z lista przystankow): ",
        {"b", "w"},
    )

    start_stop = _require_stop(_prompt_stop(graph, "(b) Przystanek poczatkowy A"))

    if travel_mode_choice == "b":
        end_stop = _require_stop(_prompt_stop(graph, "(c) Przystanek koncowy B"))

        while end_stop.stop_id == start_stop.stop_id:
            print("Przystanek koncowy musi byc inny niz poczatkowy.")
            end_stop = _require_stop(_prompt_stop(graph, "(c) Przystanek koncowy B"))

        travel_mode = "direct"
        via_stops: list[str] = []
        algorithm = _prompt_choice("(d) Algorytm [dijkstra/a*]: ", {"dijkstra", "a*"})
        optimization = _prompt_choice(
            "(e) Kryterium optymalizacji [t/p] (t = czas, p = przesiadki): ",
            {"t", "p"},
        )
        start_time = _prompt_start_time("(f)")
    else:
        end_stop = start_stop
        travel_mode = "with_stops"
        via_stops = _prompt_via_stops("(c)")
        algorithm = "a*"
        optimization = _prompt_choice(
            "(d) Kryterium optymalizacji [t/p] (t = czas, p = przesiadki): ",
            {"t", "p"},
        )
        start_time = _prompt_start_time("(e)")

    return SearchConfig(
        travel_mode=travel_mode,
        start_stop_id=start_stop.stop_id,
        end_stop_id=end_stop.stop_id,
        via_stops=via_stops,
        algorithm=algorithm,
        optimization=optimization,
        start_time=start_time,
    )
