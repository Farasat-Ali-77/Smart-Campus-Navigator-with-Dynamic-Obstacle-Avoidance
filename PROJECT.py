from __future__ import annotations
import argparse
import heapq
import math
import random
import time
from typing import Callable


Point = tuple[int, int]
FloatPoint = tuple[float, float]
RectTuple = tuple[int, int, int, int]
Heuristic = Callable[[Point, Point], float]

CAMPUS_WIDTH = 120
CAMPUS_HEIGHT = 90
GRID_STEP = 2
ROBOT_CLEARANCE = 1.35

SCREEN_WIDTH = 1160
SCREEN_HEIGHT = 790
MAP_AREA = (72, 54, 760, 630)
PANEL_AREA = (860, 54, 260, 670)


def configure_fullscreen_layout(screen_size: tuple[int, int]) -> None:
    global MAP_AREA, PANEL_AREA

    screen_width, screen_height = screen_size
    margin = 32
    gap = 28
    panel_width = 330
    map_width = max(760, screen_width - panel_width - gap - 2 * margin)
    map_height = max(630, screen_height - 2 * margin)

    MAP_AREA = (margin, margin, map_width, map_height)
    PANEL_AREA = (margin + map_width + gap, margin, panel_width, map_height)


def make_campus() -> dict:
  
    buildings = [
        {"name": "Liaquat Block", "label": ["Liaquat Block"], "x": 14, "y": 78, "w": 54, "h": 8, "color": (214, 198, 205)},
        {"name": "Mosque", "label": ["Mosque"], "x": 84, "y": 82, "w": 6, "h": 7, "color": (175, 207, 201)},
        {"name": "Futsal Court", "label": ["Futsal", "Court"], "x": 96, "y": 75, "w": 16, "h": 11, "color": (193, 215, 186)},

        {"name": "Wow Fries", "label": ["Wow Fries"], "x": 14, "y": 52, "w": 20, "h": 16, "color": (225, 211, 182)},
        {"name": "Al Beruni Auditorium", "label": ["Al-Beruni", "Auditorium"], "x": 50, "y": 60, "w": 14, "h": 9, "color": (212, 196, 220)},
        {"name": "Cafeteria", "label": ["Cafeteria"], "x": 50, "y": 52, "w": 14, "h": 8, "color": (227, 214, 186)},
        {"name": "Iqbal Block Library", "label": ["Iqbal Block", "", "Library"], "x": 74, "y": 48, "w": 30, "h": 20, "color": (216, 207, 189)},

        {"name": "Quaid Block Reception", "label": ["Quaid Block", "Reception"], "x": 22, "y": 28, "w": 46, "h": 11, "color": (188, 206, 196)},

        {"name": "Sir Syed Block", "label": ["Sir Syed Block"], "x": 80, "y": 26, "w": 24, "h": 9, "color": (180, 197, 214)},
        {"name": "Fatima Jinnah Auditorium", "label": ["Fatima Jinnah", "Auditorium"], "x": 80, "y": 10, "w": 24, "h": 16, "color": (206, 194, 216)},
    ]

    zones = [
        {"name": "Garden", "x": 8, "y": 8, "w": 12, "h": 10, "color": (200, 220, 190), "blocks_path": True},
        {"name": "Garden", "x": 54, "y": 8, "w": 14, "h": 10, "color": (200, 220, 190), "blocks_path": True},
        # BB Court (small circle/oval in sketch, here a small rectangle)
        {"name": "BB Court", "x": 40, "y": 46, "w": 8, "h": 18, "color": (214, 220, 228)},
        # Tennis court (right side)
        {"name": "Tennis", "x": 108, "y": 42, "w": 8, "h": 10, "color": (214, 220, 228)},
    ]

    locations = {
        "Main Gate": {"point": (44, 2), "kind": "entry", "label_offset": (-3, -18)},
        "Liaquat Block": {"point": (40, 76), "kind": "entry", "label_offset": (-4, -16)},
        "Wow Fries": {"point": (36, 60), "kind": "entry", "label_offset": (1, -1)},
        "Quaid Block": {"point": (46, 26), "kind": "entry", "label_offset": (-3, -18)},
        "Reception": {"point": (46, 26), "kind": "alias"},
        "Iqbal Block": {"point": (88, 46), "kind": "entry", "label_offset": (-8, -1)},
        "Library": {"point": (88, 46), "kind": "alias"},
        "Sir Syed Block": {"point": (86, 38), "kind": "entry", "label_offset": (1, -16)},
        "Fatima Jinnah Auditorium": {"point": (78, 14), "kind": "entry", "label_offset": (-5, -18)},
        "Al Beruni Auditorium": {"point": (66, 64), "kind": "entry", "label_offset": (1, -1)},
        "Cafeteria": {"point": (56, 50), "kind": "entry", "label_offset": (1, -1)},
        "Mosque": {"point": (82, 84), "kind": "entry", "label_offset": (-5, -2)},
        "Futsal Court": {"point": (94, 78), "kind": "entry", "label_offset": (-1, -3)},
        "BB Court": {"point": (44, 48), "kind": "entry", "label_offset": (1, -1)},
        "Tennis": {"point": (106, 44), "kind": "entry", "label_offset": (1, -1)},
        "Garden West": {"point": (12, 20), "kind": "entry", "label_offset": (-10, -15)},
        "Garden Center": {"point": (62, 20), "kind": "entry", "label_offset": (-7, -15)},

        "J Main":        {"point": (44, 8),  "kind": "path"},
        "J SE":          {"point": (74, 8),  "kind": "path"},
        "J E Lower":     {"point": (74, 22), "kind": "path"},
        "J E Mid":       {"point": (74, 40), "kind": "path"},
        "J E Upper":     {"point": (70, 70), "kind": "path"},
        "J Top Right":   {"point": (82, 76), "kind": "path"},
        "J Top Mid":     {"point": (70, 82), "kind": "path"},
        "J Top Left":    {"point": (10, 82), "kind": "path"},
        "J W Upper":     {"point": (10, 60), "kind": "path"},
        "J W Mid":       {"point": (10, 44), "kind": "path"},
        "J W Lower":     {"point": (10, 22), "kind": "path"},
        "J SW":          {"point": (18, 8),  "kind": "path"},
        "J Center":      {"point": (44, 44), "kind": "path"},
        "J Cafe South":  {"point": (45, 50), "kind": "path"},
        "J BB South":    {"point": (44, 50), "kind": "path"},
    }

    location_order = [
        "Main Gate",
        "Liaquat Block",
        "Wow Fries",
        "Quaid Block",
        "Reception",
        "Iqbal Block",
        "Sir Syed Block",
        "Fatima Jinnah Auditorium",
        "Al Beruni Auditorium",
        "Cafeteria",
        "Mosque",
        "Futsal Court",
        "BB Court",
        "Tennis",
        "Garden West",
        "Garden Center",
    ]

    walkways = [
        ("Main Gate", "J Main"),
        ("J Main", "J SE"),
        ("J Main", "J SW"),

        ("J SE", "Fatima Jinnah Auditorium"),
        ("Fatima Jinnah Auditorium", "J E Lower"),
        ("J E Lower", "Sir Syed Block"),
        ("Sir Syed Block", "J E Mid"),
        ("J E Mid", "Tennis"),
        ("J E Mid", "Iqbal Block"),
        ("Iqbal Block", "J E Upper"),
        ("J E Upper", "J Top Right"),
        ("J Top Right", "Futsal Court"),
        ("J Top Right", "Mosque"),
        ("J Top Right", "J Top Mid"),

        ("J Top Mid", "Liaquat Block"),
        ("Liaquat Block", "J Top Left"),

        ("J Top Left", "J W Upper"),
        ("J W Upper", "Wow Fries"),
        ("J W Upper", "J W Mid"),
        ("J W Mid", "Garden West"),
        ("J W Mid", "J W Lower"),
        ("J W Lower", "J SW"),

        ("J SW", "Garden West"),
        ("J SW", "Quaid Block"),
        ("Quaid Block", "Garden Center"),
        ("Garden Center", "J SE"),
        ("Quaid Block", "J Center"),
        ("J Center", "Reception"),
        ("Reception", "J BB South"),
        ("J BB South", "BB Court"),
        ("BB Court", "Wow Fries"),
        ("BB Court", "Cafeteria"),
        ("Cafeteria", "Al Beruni Auditorium"),
        ("Al Beruni Auditorium", "J E Upper"),
        ("Cafeteria", "Library"),
        ("J Center", "J E Mid"),
    ]

    moving_obstacles = [
        {"name": "Students", "x": 45.0, "y": 22.0, "radius": 2.6, "color": (24, 84, 205)},
        {"name": "Blocked Path", "x": 72.0, "y": 30.0, "radius": 2.8, "color": (24, 84, 205)},
        {"name": "Cart", "x": 12.0, "y": 32.0, "radius": 2.4, "color": (24, 84, 205)},
    ]


    return {
        "width": CAMPUS_WIDTH,
        "height": CAMPUS_HEIGHT,
        "step": GRID_STEP,
        "clearance": ROBOT_CLEARANCE,
        "buildings": buildings,
        "zones": zones,
        "locations": locations,
        "location_order": location_order,
        "walkways": walkways,
        "moving_obstacles": moving_obstacles,
    }


def rect_right(rect: dict) -> float:
    return rect["x"] + rect["w"]


def rect_top(rect: dict) -> float:
    return rect["y"] + rect["h"]


def point_in_rect(rect: dict, point: FloatPoint, clearance: float = 0.0) -> bool:
    x, y = point
    return (
        rect["x"] - clearance <= x <= rect_right(rect) + clearance
        and rect["y"] - clearance <= y <= rect_top(rect) + clearance
    )


def point_in_circle(circle: dict, point: FloatPoint, clearance: float = 0.0) -> bool:
    x, y = point
    return math.hypot(x - circle["x"], y - circle["y"]) <= circle["radius"] + clearance


def distance_to_rect(rect: dict, point: FloatPoint) -> float:
    x, y = point
    dx = max(rect["x"] - x, 0.0, x - rect_right(rect))
    dy = max(rect["y"] - y, 0.0, y - rect_top(rect))
    return math.hypot(dx, dy)


def distance_to_circle(circle: dict, point: FloatPoint) -> float:
    x, y = point
    return max(0.0, math.hypot(x - circle["x"], y - circle["y"]) - circle["radius"])


def in_bounds(campus: dict, point: FloatPoint) -> bool:
    x, y = point
    return 0 <= x <= campus["width"] and 0 <= y <= campus["height"]


def is_blocked(campus: dict, point: FloatPoint) -> bool:
    if not in_bounds(campus, point):
        return True

    for building in campus["buildings"]:
        if point_in_rect(building, point, campus["clearance"]):
            return True

    for zone in campus["zones"]:
        if zone.get("blocks_path") and point_in_rect(zone, point, campus["clearance"]):
            return True

    for obstacle in campus["moving_obstacles"]:
        if point_in_circle(obstacle, point, campus["clearance"]):
            return True

    return False


def next_obstacle_name(campus: dict, base_name: str) -> str:
    same_type_count = sum(
        1
        for obstacle in campus["moving_obstacles"]
        if obstacle["name"] == base_name or obstacle["name"].startswith(f"{base_name} ")
    )
    return base_name if same_type_count == 0 else f"{base_name} {same_type_count + 1}"


def make_moving_obstacle(campus: dict, obstacle_type: str) -> dict:
    obstacle_templates = {
        "Students": {"radius": 2.6, "color": (24, 84, 205)},
        "Cart": {"radius": 2.4, "color": (24, 84, 205)},
        "Blocked Path": {"radius": 2.8, "color": (24, 84, 205)},
    }
    template = obstacle_templates.get(obstacle_type, obstacle_templates["Blocked Path"])
    candidate_points = [
        (28, 42),
        (36, 44),
        (52, 44),
        (66, 44),
        (76, 38),
        (96, 42),
        (24, 22),
        (48, 20),
        (72, 52),
        (12, 48),
    ]
    start_index = len(campus["moving_obstacles"]) % len(candidate_points)

    for offset in range(len(candidate_points)):
        point = candidate_points[(start_index + offset) % len(candidate_points)]
        if not is_blocked(campus, point):
            return {
                "name": next_obstacle_name(campus, obstacle_type),
                "x": float(point[0]),
                "y": float(point[1]),
                "radius": template["radius"],
                "color": template["color"],
            }

    return {
        "name": next_obstacle_name(campus, obstacle_type),
        "x": 20.0,
        "y": 40.0,
        "radius": template["radius"],
        "color": template["color"],
    }


def segment_clear(campus: dict, start: FloatPoint, end: FloatPoint) -> bool:
    distance = euclidean(start, end)
    samples = max(2, int(distance / (campus["step"] * 0.45)))

    for index in range(samples + 1):
        t = index / samples
        point = (
            start[0] + (end[0] - start[0]) * t,
            start[1] + (end[1] - start[1]) * t,
        )
        if is_blocked(campus, point):
            return False
    return True


def neighbors(campus: dict, point: Point) -> list[tuple[Point, float]]:
    output = []
    step = campus["step"]
    x, y = point

    for dx in (-step, 0, step):
        for dy in (-step, 0, step):
            if dx == 0 and dy == 0:
                continue

            neighbor = (x + dx, y + dy)
            if is_blocked(campus, neighbor):
                continue
            if not segment_clear(campus, point, neighbor):
                continue
            output.append((neighbor, math.hypot(dx, dy)))

    return output


def euclidean(a: Point | FloatPoint, b: Point | FloatPoint) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def octile_distance(a: Point, b: Point) -> float:
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])
    return max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)


def distance_to_nearest_obstacle(campus: dict, point: FloatPoint) -> float:
    distances = [distance_to_rect(building, point) for building in campus["buildings"]]
    distances.extend(distance_to_rect(zone, point) for zone in campus["zones"] if zone.get("blocks_path"))
    distances.extend(distance_to_circle(obstacle, point) for obstacle in campus["moving_obstacles"])
    return min(distances)


def risk_at(campus: dict, point: FloatPoint, safety_radius: float = 12.0) -> float:
    clearance = distance_to_nearest_obstacle(campus, point)
    return max(0.0, (safety_radius - clearance) / safety_radius)


def make_heuristic(campus: dict, weights: dict) -> Heuristic:
    def heuristic(node: Point, goal: Point) -> float:
        distance = euclidean(node, goal)
        diagonal = octile_distance(node, goal)
        obstacle_pressure = risk_at(campus, node) * distance
        return (
            weights["euclidean"] * distance
            + weights["diagonal"] * diagonal
            + weights["obstacle"] * obstacle_pressure
        )

    return heuristic


def reconstruct_path(came_from: dict[Point, Point], current: Point) -> list[Point]:
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path


def astar(campus: dict, start: Point, goal: Point, heuristic: Heuristic) -> dict:
    begin = time.perf_counter()

    if is_blocked(campus, start) or is_blocked(campus, goal):
        return {"path": [], "cost": math.inf, "expanded": 0, "runtime": 0.0}

    open_heap = [(heuristic(start, goal), 0, start)]
    came_from: dict[Point, Point] = {}
    g_score = {start: 0.0}
    closed: set[Point] = set()
    counter = 0
    expanded = 0

    while open_heap:
        _, _, current = heapq.heappop(open_heap)
        if current in closed:
            continue

        if current == goal:
            runtime = time.perf_counter() - begin
            return {
                "path": reconstruct_path(came_from, current),
                "cost": g_score[current],
                "expanded": expanded,
                "runtime": runtime,
            }

        closed.add(current)
        expanded += 1

        for neighbor, step_cost in neighbors(campus, current):
            tentative_cost = g_score[current] + step_cost
            if tentative_cost >= g_score.get(neighbor, math.inf):
                continue

            came_from[neighbor] = current
            g_score[neighbor] = tentative_cost
            counter += 1
            priority = tentative_cost + heuristic(neighbor, goal)
            heapq.heappush(open_heap, (priority, counter, neighbor))

    return {
        "path": [],
        "cost": math.inf,
        "expanded": expanded,
        "runtime": time.perf_counter() - begin,
    }


def path_turn_score(path: list[Point]) -> float:
    if len(path) < 3:
        return 0.0

    total = 0.0
    for left, middle, right in zip(path, path[1:], path[2:]):
        ax, ay = middle[0] - left[0], middle[1] - left[1]
        bx, by = right[0] - middle[0], right[1] - middle[1]
        a_length = math.hypot(ax, ay)
        b_length = math.hypot(bx, by)
        if a_length == 0 or b_length == 0:
            continue

        dot = max(-1.0, min(1.0, (ax * bx + ay * by) / (a_length * b_length)))
        total += abs(math.acos(dot))
    return total


def score_candidate(campus: dict, start: Point, goal: Point, weights: dict) -> tuple[float, dict]:
    result = astar(campus, start, goal, make_heuristic(campus, weights))
    if not result["path"]:
        return math.inf, result

    average_risk = sum(risk_at(campus, point) for point in result["path"]) / len(result["path"])
    score = (
        result["cost"]
        + 0.028 * result["expanded"]
        + 16.0 * average_risk
        + 1.15 * path_turn_score(result["path"])
    )
    return score, result


def random_weights(rng: random.Random) -> dict:
    return {
        "euclidean": rng.uniform(0.7, 1.85),
        "diagonal": rng.uniform(0.0, 0.7),
        "obstacle": rng.uniform(0.0, 1.35),
    }


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def mutate(weights: dict, rng: random.Random, mutation_rate: float) -> dict:
    if rng.random() > mutation_rate:
        return dict(weights)

    return {
        "euclidean": clamp(weights["euclidean"] + rng.gauss(0.0, 0.16), 0.45, 2.15),
        "diagonal": clamp(weights["diagonal"] + rng.gauss(0.0, 0.12), 0.0, 0.9),
        "obstacle": clamp(weights["obstacle"] + rng.gauss(0.0, 0.18), 0.0, 1.8),
    }


def crossover(parent_a: dict, parent_b: dict, rng: random.Random) -> dict:
    blend = rng.random()
    return {
        "euclidean": blend * parent_a["euclidean"] + (1.0 - blend) * parent_b["euclidean"],
        "diagonal": blend * parent_a["diagonal"] + (1.0 - blend) * parent_b["diagonal"],
        "obstacle": blend * parent_a["obstacle"] + (1.0 - blend) * parent_b["obstacle"],
    }


def tournament_select(ranked: list[tuple[float, dict, dict]], rng: random.Random) -> dict:
    pool = ranked[: max(5, len(ranked) // 2)]
    contestants = rng.sample(pool, 3)
    return dict(min(contestants, key=lambda item: item[0])[1])


def optimize_heuristic_with_ga(campus: dict, start: Point, goal: Point, seed: int) -> tuple[dict, dict, list[float]]:
    rng = random.Random(seed)
    population_size = 16
    generations = 9
    elite_count = 3
    mutation_rate = 0.24

    population = [random_weights(rng) for _ in range(population_size)]
    best_weights = dict(population[0])
    best_result = {"path": [], "cost": math.inf, "expanded": 0, "runtime": 0.0}
    best_score = math.inf
    history = []

    for _ in range(generations):
        ranked = []
        for weights in population:
            score, result = score_candidate(campus, start, goal, weights)
            ranked.append((score, weights, result))

        ranked.sort(key=lambda item: item[0])
        history.append(ranked[0][0])

        if ranked[0][0] < best_score:
            best_score = ranked[0][0]
            best_weights = dict(ranked[0][1])
            best_result = ranked[0][2]

        next_population = [dict(item[1]) for item in ranked[:elite_count]]
        while len(next_population) < population_size:
            parent_a = tournament_select(ranked, rng)
            parent_b = tournament_select(ranked, rng)
            child = crossover(parent_a, parent_b, rng)
            next_population.append(mutate(child, rng, mutation_rate))

        population = next_population

    final_result = astar(campus, start, goal, make_heuristic(campus, best_weights))
    if final_result["path"]:
        best_result = final_result

    return best_weights, best_result, history


def line_of_sight_smooth(campus: dict, path: list[Point]) -> list[Point]:
    if len(path) <= 2:
        return path[:]

    smoothed = [path[0]]
    index = 0

    while index < len(path) - 1:
        next_index = len(path) - 1
        while next_index > index + 1:
            if segment_clear(campus, path[index], path[next_index]):
                break
            next_index -= 1

        smoothed.append(path[next_index])
        index = next_index

    return smoothed


def extrapolated_endpoints(points: list[FloatPoint]) -> list[FloatPoint]:
    if len(points) < 2:
        return points

    first = (2 * points[0][0] - points[1][0], 2 * points[0][1] - points[1][1])
    last = (2 * points[-1][0] - points[-2][0], 2 * points[-1][1] - points[-2][1])
    return [first, *points, last]


def catmull_rom_curve(points: list[Point], samples_per_segment: int = 8) -> list[FloatPoint]:
    if len(points) < 3:
        return [(float(x), float(y)) for x, y in points]

    control_points = extrapolated_endpoints([(float(x), float(y)) for x, y in points])
    curve = []

    for i in range(1, len(control_points) - 2):
        p0 = control_points[i - 1]
        p1 = control_points[i]
        p2 = control_points[i + 1]
        p3 = control_points[i + 2]

        for sample in range(samples_per_segment):
            t = sample / samples_per_segment
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (
                2 * p1[0]
                + (-p0[0] + p2[0]) * t
                + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                2 * p1[1]
                + (-p0[1] + p2[1]) * t
                + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3
            )
            curve.append((x, y))

    curve.append((float(points[-1][0]), float(points[-1][1])))
    return curve


def curve_is_safe(campus: dict, curve: list[FloatPoint]) -> bool:
    if any(is_blocked(campus, point) for point in curve):
        return False
    return all(segment_clear(campus, a, b) for a, b in zip(curve, curve[1:]))


def densify_polyline(points: list[Point], samples_per_segment: int = 8) -> list[FloatPoint]:
    if not points:
        return []

    dense = []
    for start, end in zip(points, points[1:]):
        for sample in range(samples_per_segment):
            t = sample / samples_per_segment
            dense.append(
                (
                    start[0] + (end[0] - start[0]) * t,
                    start[1] + (end[1] - start[1]) * t,
                )
            )
    dense.append((float(points[-1][0]), float(points[-1][1])))
    return dense


def make_display_path(campus: dict, path: list[Point]) -> list[FloatPoint]:
    raw_curve = catmull_rom_curve(path, samples_per_segment=4)
    if curve_is_safe(campus, raw_curve):
        return raw_curve

    waypoints = line_of_sight_smooth(campus, path)
    curve = catmull_rom_curve(waypoints, samples_per_segment=10)
    if curve_is_safe(campus, curve):
        return curve

    return densify_polyline(waypoints)


def snap_to_grid(campus: dict, point: FloatPoint) -> Point:
    x = int(round(point[0] / campus["step"]) * campus["step"])
    y = int(round(point[1] / campus["step"]) * campus["step"])
    return (
        max(0, min(campus["width"], x)),
        max(0, min(campus["height"], y)),
    )


def campus_to_screen(campus: dict, point: Point | FloatPoint) -> tuple[int, int]:
    left, top, width, height = MAP_AREA
    x = left + (point[0] / campus["width"]) * width
    y = top + height - (point[1] / campus["height"]) * height
    return int(x), int(y)


def screen_to_campus(campus: dict, position: tuple[int, int]) -> FloatPoint:
    left, top, width, height = MAP_AREA
    x = ((position[0] - left) / width) * campus["width"]
    y = ((top + height - position[1]) / height) * campus["height"]
    return (
        max(0.0, min(float(campus["width"]), x)),
        max(0.0, min(float(campus["height"]), y)),
    )


def tuple_rect_contains(rect: RectTuple, position: tuple[int, int]) -> bool:
    x, y, width, height = rect
    return x <= position[0] <= x + width and y <= position[1] <= y + height


def draw_text(surface, font, text: str, position: tuple[int, int], color: tuple[int, int, int]) -> None:
    rendered = font.render(text, True, color)
    surface.blit(rendered, position)


def draw_centered_text(
    surface,
    font,
    text: str,
    rect: RectTuple,
    color: tuple[int, int, int],
) -> None:
    rendered = font.render(text, True, color)
    x, y, width, height = rect
    surface.blit(rendered, (x + (width - rendered.get_width()) // 2, y + (height - rendered.get_height()) // 2))


def draw_dashed_line(
    surface,
    color: tuple[int, int, int],
    start: tuple[int, int],
    end: tuple[int, int],
    width: int,
    dash_length: int = 10,
    gap_length: int = 7,
) -> None:
    import pygame

    distance = euclidean(start, end)
    if distance == 0:
        return

    dx = (end[0] - start[0]) / distance
    dy = (end[1] - start[1]) / distance
    current = 0.0

    while current < distance:
        dash_end = min(current + dash_length, distance)
        pygame.draw.line(
            surface,
            color,
            (start[0] + dx * current, start[1] + dy * current),
            (start[0] + dx * dash_end, start[1] + dy * dash_end),
            width,
        )
        current += dash_length + gap_length


def make_sidebar_buttons(campus: dict, selection_mode: str) -> list[dict]:
    x, y, width, height = PANEL_AREA
    buttons = [
        {"rect": (x + 16, y + 92, 108, 34), "kind": "mode", "value": "start", "label": "Set Start"},
        {"rect": (x + 136, y + 92, 108, 34), "kind": "mode", "value": "goal", "label": "Set Goal"},
    ]

    row_y = y + 138
    for name in campus["location_order"]:
        buttons.append(
            {
                "rect": (x + 16, row_y, width - 32, 20),
                "kind": "location",
                "value": name,
                "label": name,
            }
        )
        row_y += 23

    action_y = y + height - 134
    buttons.append({"rect": (x + 16, action_y, width - 32, 30), "kind": "ga", "value": None, "label": "Optimize GA"})
    buttons.append({"rect": (x + 16, action_y + 38, width - 32, 28), "kind": "add_obstacle", "value": "Students", "label": "Add Student"})
    buttons.append({"rect": (x + 16, action_y + 72, width - 32, 28), "kind": "add_obstacle", "value": "Cart", "label": "Add Cart"})
    buttons.append({"rect": (x + 16, action_y + 106, width - 32, 28), "kind": "add_obstacle", "value": "Blocked Path", "label": "Add Blocked Path"})

    for button in buttons:
        button["active"] = button["kind"] == "mode" and button["value"] == selection_mode

    return buttons


def draw_campus_map(
    surface,
    fonts: dict,
    campus: dict,
    start: Point,
    goal: Point,
    start_name: str,
    goal_name: str,
    route: dict,
    display_path: list[FloatPoint],
    selected_obstacle: int | None,
) -> None:
    import pygame

    left, top, width, height = MAP_AREA
    pygame.draw.rect(surface, (250, 251, 252), MAP_AREA, border_radius=8)
    pygame.draw.rect(surface, (38, 47, 62), MAP_AREA, width=2, border_radius=8)

    for coord in range(0, campus["width"] + 1, 10):
        x, _ = campus_to_screen(campus, (coord, 0))
        pygame.draw.line(surface, (225, 229, 235), (x, top), (x, top + height), 1)

    for coord in range(0, campus["height"] + 1, 10):
        _, y = campus_to_screen(campus, (0, coord))
        pygame.draw.line(surface, (225, 229, 235), (left, y), (left + width, y), 1)

    for zone in campus["zones"]:
        zone_left, zone_top = campus_to_screen(campus, (zone["x"], zone["y"] + zone["h"]))
        zone_right, zone_bottom = campus_to_screen(campus, (zone["x"] + zone["w"], zone["y"]))
        rect = (zone_left, zone_top, zone_right - zone_left, zone_bottom - zone_top)
        pygame.draw.rect(surface, zone["color"], rect, border_radius=8)
        draw_centered_text(surface, fonts["tiny"], zone["name"], rect, (70, 86, 74))

    for building in campus["buildings"]:
        building_left, building_top = campus_to_screen(campus, (building["x"], rect_top(building)))
        building_right, building_bottom = campus_to_screen(campus, (rect_right(building), building["y"]))
        rect = (building_left, building_top, building_right - building_left, building_bottom - building_top)
        pygame.draw.rect(surface, building["color"], rect, border_radius=4)
        pygame.draw.rect(surface, (56, 65, 78), rect, width=2, border_radius=4)

        label_y = building_top + 7
        for line in building["label"]:
            rendered = fonts["tiny"].render(line, True, (31, 39, 50))
            surface.blit(rendered, (building_left + (building_right - building_left - rendered.get_width()) // 2, label_y))
            label_y += 16

    if route["path"]:
        raw_points = [campus_to_screen(campus, point) for point in route["path"]]
        for a, b in zip(raw_points, raw_points[1:]):
            draw_dashed_line(surface, (242, 170, 81), a, b, 2)

        display_points = [campus_to_screen(campus, point) for point in display_path]
        if len(display_points) >= 2:
            pygame.draw.lines(surface, (239, 143, 36), False, display_points, 5)

    for name, data in campus["locations"].items():
        if data.get("kind") in {"path", "alias"}:
            continue

        point = data["point"]
        screen_point = campus_to_screen(campus, point)
        kind = data.get("kind", "")

        # Default marker
        color = (255, 255, 255)
        outline = (77, 91, 110)
        radius = 5

        # Special markers: start, goal, and entry points
        if name == start_name:
            color = (24, 154, 78)
            outline = (255, 255, 255)
            radius = 9
        elif name == goal_name:
            color = (220, 42, 42)
            outline = (255, 255, 255)
            radius = 9
        elif kind == "entry":
            # Small blue marker for entries
            color = (24, 84, 205)
            outline = (255, 255, 255)
            radius = 4

        pygame.draw.circle(surface, color, screen_point, radius)
        pygame.draw.circle(surface, outline, screen_point, radius, width=1)

        if kind == "entry":
            offset_x, offset_y = data.get("label_offset", (6, -7))
            label = fonts["tiny"].render(name, True, (73, 83, 98))
            surface.blit(label, (screen_point[0] + offset_x, screen_point[1] + offset_y))

    pygame.draw.circle(surface, (18, 150, 72), campus_to_screen(campus, start), 9)
    pygame.draw.circle(surface, (255, 255, 255), campus_to_screen(campus, start), 9, width=2)
    pygame.draw.circle(surface, (222, 45, 45), campus_to_screen(campus, goal), 9)
    pygame.draw.circle(surface, (255, 255, 255), campus_to_screen(campus, goal), 9, width=2)

    draw_text(surface, fonts["tiny"], "Start", (campus_to_screen(campus, start)[0] + 10, campus_to_screen(campus, start)[1] - 10), (28, 92, 55))
    draw_text(surface, fonts["tiny"], "Goal", (campus_to_screen(campus, goal)[0] + 10, campus_to_screen(campus, goal)[1] - 10), (148, 30, 30))

    for index, obstacle in enumerate(campus["moving_obstacles"]):
        center = campus_to_screen(campus, (obstacle["x"], obstacle["y"]))
        # scale circle radius from campus units to screen pixels for consistent sizing
        pixels_per_unit = MAP_AREA[2] / campus["width"]
        radius = max(8, int(obstacle.get("radius", 2.5) * pixels_per_unit))
        pygame.draw.circle(surface, obstacle["color"], center, radius)
        pygame.draw.circle(surface, (255, 255, 255), center, radius, width=2)
        if selected_obstacle == index:
            pygame.draw.circle(surface, (255, 185, 48), center, radius + 6, width=3)
        label = fonts["tiny"].render(obstacle["name"], True, (28, 45, 76))
        surface.blit(label, (center[0] - label.get_width() // 2, center[1] + radius + 6))

    if display_path:
        ticks = pygame.time.get_ticks() / 1000.0
        agent_index = int((ticks * 20) % len(display_path))
        pygame.draw.circle(surface, (126, 57, 190), campus_to_screen(campus, display_path[agent_index]), 7)
        pygame.draw.circle(surface, (255, 255, 255), campus_to_screen(campus, display_path[agent_index]), 7, width=2)

    result_rect = (left + 12, top + 12, 188, 82)
    pygame.draw.rect(surface, (255, 255, 255), result_rect, border_radius=6)
    pygame.draw.rect(surface, (207, 215, 228), result_rect, width=1, border_radius=6)
    cost = "No path" if not route["path"] else f"{route['cost']:.1f}"
    result_lines = [
        f"Start: {start_name}",
        f"Goal: {goal_name}",
        f"Cost: {cost}",
        f"Expanded: {route['expanded']}",
        f"Time: {route['runtime'] * 1000:.2f} ms",
    ]
    for index, line in enumerate(result_lines):
        draw_text(surface, fonts["tiny"], line, (result_rect[0] + 8, result_rect[1] + 7 + index * 14), (56, 66, 82))


def draw_sidebar(
    surface,
    fonts: dict,
    campus: dict,
    buttons: list[dict],
    selection_mode: str,
    start_name: str,
    goal_name: str,
    route: dict,
    weights: dict,
    status: str,
) -> None:
    import pygame

    x, y, width, height = PANEL_AREA
    pygame.draw.rect(surface, (255, 255, 255), PANEL_AREA, border_radius=10)
    pygame.draw.rect(surface, (213, 220, 230), PANEL_AREA, width=1, border_radius=10)

    draw_text(surface, fonts["title"], "SmartCampus Navigator", (x + 16, y + 16), (28, 35, 47))
    draw_text(surface, fonts["small"], "A* + GA heuristic", (x + 16, y + 48), (75, 86, 103))

    for button in buttons:
        bx, by, bw, bh = button["rect"]
        background = (246, 248, 251)
        border = (207, 215, 228)
        text_color = (43, 52, 68)

        if button["kind"] == "mode" and button["value"] == selection_mode:
            background = (224, 239, 255) if button["value"] == "goal" else (223, 242, 229)
            border = (82, 142, 218) if button["value"] == "goal" else (72, 162, 101)
        elif button["kind"] == "ga":
            background = (239, 235, 250)
            border = (164, 143, 207)
        elif button["kind"] == "add_obstacle":
            background = (232, 242, 255)
            border = (122, 158, 210)

        pygame.draw.rect(surface, background, button["rect"], border_radius=5)
        pygame.draw.rect(surface, border, button["rect"], width=1, border_radius=5)

        if button["kind"] == "location":
            name = button["value"]
            if name == start_name:
                pygame.draw.rect(surface, (26, 150, 77), (bx, by, 5, bh), border_radius=3)
            elif name == goal_name:
                pygame.draw.rect(surface, (222, 48, 48), (bx, by, 5, bh), border_radius=3)
            draw_text(surface, fonts["tiny"], button["label"], (bx + 10, by + 3), text_color)
        else:
            draw_centered_text(surface, fonts["small"], button["label"], button["rect"], text_color)

    draw_text(surface, fonts["tiny"], status, (72, 22), (46, 57, 75))


def run_interactive(seed: int) -> None:
    import pygame

    pygame.init()
    pygame.display.set_caption("Smart Campus Navigation - A* + Genetic Algorithm")

    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    configure_fullscreen_layout(screen.get_size())
    clock = pygame.time.Clock()
    fonts = {
        "title": pygame.font.SysFont("Segoe UI", 24, bold=True),
        "small": pygame.font.SysFont("Segoe UI", 15),
        "tiny": pygame.font.SysFont("Segoe UI", 12),
    }

    campus = make_campus()
    selection_mode = "goal"
    start_name = "Main Gate"
    goal_name = "Wow Fries"

    # Validate start/goal names against campus locations and pick safe defaults
    if start_name not in campus["locations"]:
        start_name = campus["location_order"][0] if campus.get("location_order") else next(iter(campus["locations"]))
    if goal_name not in campus["locations"]:
        # prefer the first ordered location that's not the start, otherwise pick any available
        goal_name = next((name for name in campus.get("location_order", []) if name != start_name), None)
        if goal_name is None:
            # fallback to the first defined location
            goal_name = next(iter(campus["locations"]))

    start = campus["locations"][start_name]["point"]
    goal = campus["locations"][goal_name]["point"]

    print("Optimizing A* heuristic with Genetic Algorithm...")
    weights, route, history = optimize_heuristic_with_ga(campus, start, goal, seed)
    display_path = make_display_path(campus, route["path"]) if route["path"] else []

    dragging: tuple[str, int | None] | None = None
    selected_obstacle: int | None = None
    needs_recalc = False
    last_recalc = 0.0
    status = "Campus loaded"

    def recalculate(reoptimize: bool = False) -> None:
        nonlocal weights, route, history, display_path, status, last_recalc

        if reoptimize:
            status = "Running GA optimization"
            draw_everything()
            pygame.display.flip()
            weights, route, history = optimize_heuristic_with_ga(campus, start, goal, seed)
        else:
            route = astar(campus, start, goal, make_heuristic(campus, weights))

        display_path = make_display_path(campus, route["path"]) if route["path"] else []
        status = "Route updated" if route["path"] else "No safe route found"
        last_recalc = time.perf_counter()

    def reset_map() -> None:
        nonlocal campus, start_name, goal_name, start, goal, selection_mode, selected_obstacle, dragging, status
        campus = make_campus()
        selection_mode = "goal"
        start_name = "Main Gate"
        goal_name = "Wow Fries"

        # Validate start/goal after recreating the campus
        if start_name not in campus["locations"]:
            start_name = campus["location_order"][0] if campus.get("location_order") else next(iter(campus["locations"]))
        if goal_name not in campus["locations"]:
            goal_name = next((name for name in campus.get("location_order", []) if name != start_name), None)
            if goal_name is None:
                goal_name = next(iter(campus["locations"]))

        start = campus["locations"][start_name]["point"]
        goal = campus["locations"][goal_name]["point"]
        selected_obstacle = None
        dragging = None
        status = "Map reset"
        recalculate(reoptimize=True)

    def draw_everything() -> list[dict]:
        buttons = make_sidebar_buttons(campus, selection_mode)
        screen.fill((238, 242, 247))
        draw_campus_map(
            screen,
            fonts,
            campus,
            start,
            goal,
            start_name,
            goal_name,
            route,
            display_path,
            selected_obstacle,
        )
        draw_sidebar(
            screen,
            fonts,
            campus,
            buttons,
            selection_mode,
            start_name,
            goal_name,
            route,
            weights,
            status,
        )
        return buttons

    running = True
    sidebar_buttons = draw_everything()

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_g:
                    recalculate(reoptimize=True)
                elif event.key == pygame.K_r:
                    reset_map()

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse = event.pos
                dragging = None
                selected_obstacle = None

                for index, obstacle in enumerate(campus["moving_obstacles"]):
                    if euclidean(mouse, campus_to_screen(campus, (obstacle["x"], obstacle["y"]))) <= 18:
                        dragging = ("obstacle", index)
                        selected_obstacle = index
                        break

                if dragging is None and euclidean(mouse, campus_to_screen(campus, start)) <= 14:
                    dragging = ("start", None)
                elif dragging is None and euclidean(mouse, campus_to_screen(campus, goal)) <= 14:
                    dragging = ("goal", None)

                if dragging is None:
                    for button in sidebar_buttons:
                        if not tuple_rect_contains(button["rect"], mouse):
                            continue

                        if button["kind"] == "mode":
                            selection_mode = button["value"]
                        elif button["kind"] == "location":
                            selected_name = button["value"]
                            selected_point = campus["locations"][selected_name]["point"]
                            if selection_mode == "start":
                                start_name = selected_name
                                start = selected_point
                            else:
                                goal_name = selected_name
                                goal = selected_point
                            recalculate()
                        elif button["kind"] == "ga":
                            recalculate(reoptimize=True)
                        elif button["kind"] == "add_obstacle":
                            campus["moving_obstacles"].append(make_moving_obstacle(campus, button["value"]))
                            selected_obstacle = len(campus["moving_obstacles"]) - 1
                            status = f"Added {button['value']}"
                            recalculate()
                        break

            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging = None
                selected_obstacle = None
                needs_recalc = True

            elif event.type == pygame.MOUSEMOTION and dragging is not None:
                campus_point = screen_to_campus(campus, event.pos)
                drag_kind, obstacle_index = dragging

                if drag_kind == "obstacle" and obstacle_index is not None:
                    obstacle = campus["moving_obstacles"][obstacle_index]
                    obstacle["x"] = campus_point[0]
                    obstacle["y"] = campus_point[1]
                    selected_obstacle = obstacle_index
                elif drag_kind == "start":
                    start = snap_to_grid(campus, campus_point)
                    start_name = "Custom Start"
                elif drag_kind == "goal":
                    goal = snap_to_grid(campus, campus_point)
                    goal_name = "Custom Goal"

                needs_recalc = True

        if needs_recalc and time.perf_counter() - last_recalc > 0.07:
            recalculate()
            needs_recalc = False

        sidebar_buttons = draw_everything()
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Procedural campus navigation using A* and GA.")
    parser.add_argument("--seed", type=int, default=11, help="Random seed for the Genetic Algorithm.")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_interactive(seed=args.seed)
