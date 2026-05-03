class PathfindingResult:
    def __init__(self, arrival_time: int, used_lines: list[int], result_val: int, computation_time: int):
        self.arrival_time = arrival_time
        self.used_lines = used_lines
        self.result_val = result_val
        self.computation_time = computation_time
