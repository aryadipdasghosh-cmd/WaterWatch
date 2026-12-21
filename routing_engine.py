"""
Person 2 - Part C: Dynamic Routing

Builds a graph of roads (nodes) connected via road_connections (edges),
each carrying the risk level of the area it passes through, and finds
the safest practical alternative to a blocked road.
"""
import heapq

# Cost multiplier applied per unit distance, based on risk of the road entered.
# HIGH is intentionally huge so Dijkstra avoids it unless there's truly no other way.
RISK_PENALTY = {"LOW": 1, "MEDIUM": 25, "HIGH": 1000}


def build_road_graph(cursor):
    """
    Returns:
      roads: {road_id: {"name": str, "area": str, "distance": float, "risk": str}}
      adjacency: {road_id: [connected_road_id, ...]}
    """
    cursor.execute(
        """
        SELECT r.road_id, r.road_name, r.area_name, r.distance_km,
               COALESCE(rs.risk_level, 'LOW') AS risk_level
        FROM roads r
        LEFT JOIN road_status rs ON r.road_id = rs.road_id
        """
    )
    roads = {}
    for road_id, name, area, distance, risk in cursor.fetchall():
        roads[road_id] = {
            "name": name,
            "area": area,
            "distance": distance or 1.0,
            "risk": risk,
        }

    cursor.execute("SELECT road_id, connected_road_id FROM road_connections")
    adjacency = {rid: [] for rid in roads}
    for road_id, connected_id in cursor.fetchall():
        adjacency.setdefault(road_id, []).append(connected_id)
        adjacency.setdefault(connected_id, []).append(road_id)

    return roads, adjacency


def direct_alternative(roads, adjacency, blocked_road_id):
    """
    The simple case from the brief: look at roads directly connected to the
    blocked one, exclude anything still HIGH risk, and pick the lowest-risk
    then shortest-distance option. Returns a road_id or None.
    """
    neighbors = adjacency.get(blocked_road_id, [])
    candidates = [
        (roads[n]["risk"], roads[n]["distance"], n)
        for n in neighbors
        if n in roads and roads[n]["risk"] != "HIGH"
    ]
    if not candidates:
        return None
    candidates.sort(key=lambda c: (RISK_PENALTY[c[0]], c[1]))
    return candidates[0][2]


def safest_path(roads, adjacency, start_road_id, destination_road_id):
    """
    Dijkstra over the road graph, weighting each edge by distance * risk
    penalty of the road being entered. Use this if you want multi-hop
    routing to a specific destination road rather than just the nearest
    direct alternative.

    Returns a list of road_ids from start to destination, or None if
    unreachable.
    """
    dist = {rid: float("inf") for rid in roads}
    prev = {}
    dist[start_road_id] = 0
    pq = [(0, start_road_id)]
    visited = set()

    while pq:
        cost, current = heapq.heappop(pq)
        if current in visited:
            continue
        visited.add(current)
        if current == destination_road_id:
            break

        for neighbor in adjacency.get(current, []):
            if neighbor not in roads:
                continue
            risk = roads[neighbor]["risk"]
            edge_cost = roads[neighbor]["distance"] * RISK_PENALTY.get(risk, 1000)
            new_cost = cost + edge_cost
            if new_cost < dist[neighbor]:
                dist[neighbor] = new_cost
                prev[neighbor] = current
                heapq.heappush(pq, (new_cost, neighbor))

    if dist.get(destination_road_id, float("inf")) == float("inf"):
        return None

    path = [destination_road_id]
    while path[-1] != start_road_id:
        path.append(prev[path[-1]])
    path.reverse()
    return path
