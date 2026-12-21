"""
Person 2 - Main Decision Engine

Runs continuously: reads Person 1's freshest data, classifies flood risk,
updates road status, and recomputes route recommendations.

    New data (Person 1)
          |
    Recalculate flood risk        <- risk_engine.py
          |
    Update road status            <- writer.py
          |
    Update recommended route      <- routing_engine.py
          |
    Wait 10 seconds
          |
    Repeat
"""
import time

from db import get_connection
from risk_engine import classify_risk, road_status_from_risk
import data_access as da
import writer as wr
from routing_engine import build_road_graph, direct_alternative

REFRESH_SECONDS = 10


def compute_area_risks(cursor):
    """Part A: classify every area from the latest weather/report/drain data."""
    areas = da.get_all_areas(cursor)
    area_risk = {}

    for area in areas:
        weather = da.get_latest_weather(cursor, area)
        drain = da.get_latest_drain(cursor, area)
        water_level, report_count = da.get_latest_report(cursor, area)

        risk = classify_risk(weather["precipitation_probability"], water_level, drain)

        wr.upsert_area_risk(
            cursor, area, risk,
            weather["precipitation_probability"], drain,
            water_level, report_count,
        )
        area_risk[area] = risk

    return area_risk


def compute_road_status(cursor, area_risk):
    """Part B: every road inherits the risk of the area it passes through."""
    cursor.execute("SELECT road_id, road_name, area_name FROM roads")
    for road_id, road_name, area_name in cursor.fetchall():
        risk = area_risk.get(area_name, "LOW")
        status = road_status_from_risk(risk)
        wr.upsert_road_status(cursor, road_id, road_name, area_name, risk, status)


def compute_all_routes(cursor):
    """Part C: for every at-risk road, find and store the safest alternative."""
    roads, adjacency = build_road_graph(cursor)

    for road_id, info in roads.items():
        if info["risk"] not in ("HIGH", "MEDIUM"):
            continue

        alt_id = direct_alternative(roads, adjacency, road_id)
        if alt_id:
            wr.upsert_route(
                cursor, road_id, alt_id, roads[alt_id]["name"],
                reason=f"{info['name']} is {info['risk']} risk; rerouted via lower-risk connected road",
            )
        else:
            wr.upsert_route(
                cursor, road_id, None, None,
                reason=f"No safe alternative currently connected to {info['name']}",
            )


def run_cycle():
    conn = get_connection()
    cursor = conn.cursor()
    try:
        area_risk = compute_area_risks(cursor)
        compute_road_status(cursor, area_risk)
        compute_all_routes(cursor)
        conn.commit()
        print(f"[OK] Cycle complete. Areas processed: {len(area_risk)} -> {area_risk}")
    except Exception as e:
        conn.rollback()
        print(f"[ERROR] {e}")
    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    print(f"Person 2 decision engine started. Updating every {REFRESH_SECONDS} seconds...")
    while True:
        run_cycle()
        time.sleep(REFRESH_SECONDS)
